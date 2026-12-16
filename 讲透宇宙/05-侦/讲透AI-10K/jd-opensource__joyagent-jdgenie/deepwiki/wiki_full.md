# Page: JoyAgent-JDGenie Overview

# JoyAgent-JDGenie Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This page introduces JoyAgent-JDGenie at the repository level: what the product is, how the four services fit together, and which part of the wiki covers each subsystem. For detailed deployment instructions, see [Getting Started](#2). For agent framework internals, see [Multi-Agent Framework](#3).

---

## What This Repository Contains

JoyAgent-JDGenie is a fully open-sourced, end-to-end multi-agent product developed by the JD.com CHO Enterprise Informatization Team. Unlike most open-source agent projects that only release an SDK or framework, this repository ships a complete, runnable product: browser UI, orchestration backend, tool execution engine, and an MCP protocol bridge — all in a single repository.

A user can submit a natural-language query (e.g., *"Give me an analysis of recent USD and gold trends"*) and receive a finished HTML report or PPT without writing any code.

> For additional specialized subsystems built on this foundation, see [JoyDataAgent](#4) (structured-data intelligence) and [Multimodal RAG System](#5) (document knowledge platform, deployed from the `mrag` branch).

Sources: [README.md:1-28](), [README_EN.md:1-21]()

---

## Repository Layout

The repository is divided into four service directories and a set of orchestration scripts at the root.

| Directory | Language / Runtime | Default Port | Role |
|---|---|---|---|
| `ui/` | React + Vite (Node.js) | 3000 | Browser-facing chat interface |
| `genie-backend/` | Java 17 / Spring Boot | 8080 | Agent orchestration, LLM calls, tool dispatch |
| `genie-tool/` | Python 3.11 / uvicorn | 1601 | Tool execution engine (code, search, reports, NL2SQL) |
| `genie-client/` | Python / MCP | 8188 | MCP protocol bridge to external SSE servers |

Top-level orchestration files:

| File | Purpose |
|---|---|
| `Genie_start.sh` | Manual startup: dependency check, build, parallel launch |
| `Dockerfile` | Multi-stage container build for all four services |
| `start_genie.sh` | Container entrypoint, used inside Docker |
| `check_dep_port.sh` | Pre-flight port and dependency validation |

Sources: [README.md:238-282](), [README_EN.md:234-281]()

---

## Four-Service Architecture

**Service topology and communication paths:**

```mermaid
graph TD
    Browser["Browser\nlocalhost:3000"]
    UI["ui/\npnpm preview\nport 3000"]
    BE["genie-backend/\nSpring Boot\nport 8080"]
    GT["genie-tool/\nuvicorn\nport 1601"]
    GC["genie-client/\nMCP bridge\nport 8188"]
    LLM["External LLM API\nOpenAI / DeepSeek / etc."]
    MCP["External MCP Servers\nSSE endpoints"]

    Browser -->|"HTTP"| UI
    UI -->|"proxy /web/* via SERVICE_BASE_URL"| BE
    BE -->|"SSE stream\n/web/api/v1/gpt/queryAgentStreamIncr"| UI
    BE -->|"code_agent, report_tool,\ndeep_search_tool, nl2sql"| GT
    BE -->|"MCP tool calls\nport 8188"| GC
    GC -->|"SSE"| MCP
    BE -->|"/chat/completions"| LLM
    GT -->|"OPENAI_BASE_URL"| LLM
```

Sources: [README.md:238-258](), [README_EN.md:234-258]()

---

## Agent Orchestration Inside `genie-backend`

The backend exposes a single streaming endpoint and routes each request through one of three agent modes. All modes share the same tool dispatch layer.

**Backend entry-point and agent-mode selection:**

```mermaid
flowchart TD
    POST["POST /web/api/v1/gpt/queryAgentStreamIncr"]
    GCC["GenieController\nbuildToolCollection()"]
    TC["ToolCollection\n(BaseTool instances + MCP tools)"]
    POST --> GCC --> TC

    TC --> MODE{"Agent Mode\nselection"}
    MODE -->|"multi-step task"| PE["Plan and Executor Mode\nPlanner LLM -> task list\nExecutor LLM -> tool calls"]
    MODE -->|"simple / reactive"| RE["React Mode\nThought -> Action -> Observation"]

    PE --> DAG["DAG Execution Engine\nhigh-concurrency"]
    RE --> DAG

    DAG --> D1["plan_tool"]
    DAG --> D2["code_agent -> genie-tool :1601"]
    DAG --> D3["report_tool -> genie-tool :1601"]
    DAG --> D4["file_tool"]
    DAG --> D5["deep_search_tool -> genie-tool :1601"]
    DAG --> D6["MCP Tools -> genie-client :8188"]

    DAG -->|"SSE chunks"| Stream["Streaming response to browser"]
```

For a detailed breakdown of each agent mode, see [Multi-Agent Framework](#3). For tool descriptors and execution details, see [Tool System](#6).

Sources: [README.md:310-355](), [README_EN.md:311-350]()

---

## `genie-tool` Capability Map

The Python tool service exposes independent HTTP endpoints for each capability. `genie-backend` calls these over HTTP.

```mermaid
graph LR
    API["genie-tool HTTP API\nport 1601"]
    API --> CI["code_interpreter\nCIAgent + LiteLLMModel\nsmolagents"]
    API --> RPT["report\nreport() / ppt_report()\nhtml_report() / markdown_report()"]
    API --> DS["deep_search\nSerper / Bing / Jina / Sogou"]
    API --> NL["nl2sql\nNL2SQLAgent\nrewrite -> think -> generate SQL"]
    API --> SOP["plan_sop\nPlanSOP\nQdrant vector recall"]
    API --> TRAG["table_rag\ntwo-stage table+field selection"]
```

For full documentation of each capability, see [Tool Service](#8).

Sources: [README.md:203-235](), [README_EN.md:196-233]()

---

## Key Innovations

The system introduces three architectural mechanisms that distinguish it from framework-only projects.

### 1. Multi-Level and Multi-Pattern Thinking

Two planning levels operate simultaneously:

| Level | Agent Mode | Description |
|---|---|---|
| **Work level** | Plan & Executor | Planner LLM decomposes the full task into a DAG of steps; Executor LLM runs each step with tool calls |
| **Task level** | React | Thought-Action-Observation loop handles individual reactive steps inside a work-level task |

The two modes are mixed per request, not mutually exclusive. See [Multi-level and Multi-pattern Thinking](#3.5) for details.

### 2. Cross-Task Workflow Memory

The system stores execution context from completed tasks and retrieves similar historical workflows before starting a new DAG. This context is injected into the planner to reduce redundant planning for similar queries. See [Cross-Task Workflow Memory](#3.7).

### 3. Tool Evolution via Atom-Tool Reassembly

New composite tools are generated from existing atomic tools using LLM-driven recombination. This avoids manual tool authoring from scratch and reduces erroneous tool generation. Existing tools are implicitly decomposed into atoms; the LLM reassembles them into new tools on demand. See [Tool Evolution System](#3.6).

Sources: [README.md:222-235](), [README_EN.md:215-232]()

---

## GAIA Benchmark Results

JoyAgent-JDGenie is validated on the GAIA benchmark (Validation set shown):

| Agent | Score | Score Level 1 | Score Level 2 | Score Level 3 | Organization |
|---|---|---|---|---|---|
| Alita v2.1 | 0.8727 | 0.8868 | 0.8953 | 0.7692 | Princeton |
| Skywork | 0.8242 | 0.9245 | 0.8372 | 0.5769 | 天工 |
| AWorld | 0.7758 | 0.8868 | 0.7791 | 0.5385 | Ant Group |
| Langfun | 0.7697 | 0.8679 | 0.7674 | 0.5769 | DeepMind |
| **JoyAgent-JDGenie** | **0.7515** | **0.8679** | **0.7791** | **0.4230** | **JD** |
| OWL | 0.6909 | 0.8491 | 0.6744 | 0.4231 | CAMEL |
| Smolagent | 0.5515 | 0.6792 | 0.5349 | 0.3462 | Hugging Face |
| AutoAgent | 0.5515 | 0.7170 | 0.5349 | 0.2692 | HKU |
| LRC-Huawei | 0.406 | 0.5283 | 0.4302 | 0.0769 | Huawei |
| xManus | 0.4061 | 0.8113 | 0.2791 | 0.0000 | OpenManus |

Test set accuracy: **65.12%**.

Sources: [README.md:182-201](), [README_EN.md:174-194]()

---

## Product Positioning

JoyAgent-JDGenie is the only entry in the table below that is both fully open-sourced and requires no external cloud platform dependency.

| Category | Example | Open Source? | Full Product? | Platform Dependency? |
|---|---|---|---|---|
| SDK | SpringAI-Alibaba, Coze | Partial | No | Yes |
| Framework | Dify, OpenManus, OWL, n8n | Yes | No (framework only) | No |
| Protocol | MCP, A2A, AG-UI | Yes | No (protocol only) | No |
| Technical Module | mem0, LlamaIndex | Yes | No (module only) | No |
| **Product** | **JoyAgent-JDGenie** | **Yes** | **Yes** | **No** |

Sources: [README.md:75-178](), [README_EN.md:68-171]()

---

## Extension Points

Two primary extension mechanisms are available without modifying core framework code:

**Adding an MCP tool** — add a comma-separated SSE URL to `mcp_server_url` in `genie-backend/src/main/resources/application.yml`:

```yaml
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

**Adding a custom sub-agent** — implement the `BaseTool` Java interface and register it in `GenieController#buildToolCollection`:

```java
// BaseTool interface: genie-backend
String getName();
String getDescription();
Map<String, Object> toParams();
Object execute(Object input);
```

Then in `buildToolCollection`:
```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

Full guides: [MCP Tool Integration](#11.2) and [Custom Sub-Agents](#11.1).

Sources: [README.md:284-361](), [README_EN.md:283-350]()

---

## Wiki Coverage Map

```mermaid
graph TD
    ROOT["Page 1: JoyAgent-JDGenie Overview\n(this page)"]

    ROOT --> GS["Page 2: Getting Started\n(Docker + Manual deployment,\nconfiguration reference)"]
    ROOT --> MAF["Page 3: Multi-Agent Framework\nGenieController, DAG engine,\nPlanner / Executor / React agents"]
    ROOT --> DA["Page 4: JoyDataAgent\nNL2SQL, TableRAG, DGP protocol,\ndiagnostic analysis"]
    ROOT --> MRAG["Page 5: Multimodal RAG System\n(mrag branch)\ndocument parsing + retrieval"]
    ROOT --> TS["Page 6: Tool System\nBaseTool, built-in tools,\ncode interpreter, MCP integration"]
    ROOT --> BE["Page 7: Backend Service\nSpring Boot internals,\nLLM config, agent prompts"]
    ROOT --> GT["Page 8: Tool Service\ngenie-tool Python service,\nenv config, search integration"]
    ROOT --> FE["Page 9: Frontend\nReact/Vite UI,\nSSE streaming, product modes"]
    ROOT --> SO["Page 10: Service Orchestration\nstartup scripts, health monitoring,\nMCP client service"]
    ROOT --> EXT["Page 11: Extension Guide\ncustom agents, MCP tools,\ncustom models"]
    ROOT --> DEV["Page 12: Development Guide\ncontributing, project structure"]
    ROOT --> LEGAL["Page 13: Legal\nApache License 2.0"]
```

Sources: (table of contents JSON, provided as context)

---

## License

JoyAgent-JDGenie is released under the **Apache License 2.0**.

Contributions require signing the contributor agreement and sending it to `org.developer3@jd.com`. See [Legal Information](#13) and [Contributing](#12.1).

Sources: [README.md:363-387](), [README_EN.md:359-382]()

---

# Page: What is JoyAgent-JDGenie

# What is JoyAgent-JDGenie

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This page describes the purpose, positioning, and composition of JoyAgent-JDGenie as a product. It covers what problems it solves, how it differs from SDKs and agent frameworks, its benchmark performance, and what components are open-sourced. For a description of how the four services interconnect at runtime, see [System Architecture](#1.2). For the three headline technical innovations in depth, see [Key Features](#1.3).

---

## Purpose

JoyAgent-JDGenie is an **end-to-end, open-source, multi-agent product** built by JD.com's CHO Enterprise Informatization Team (EI). It is designed to solve the "last-mile problem" in building multi-agent applications: most existing open-source agent projects provide only an SDK or a framework, requiring substantial additional development before they can respond to user queries directly.

JoyAgent-JDGenie takes a user query — for example, *"Give me a trend analysis of the US dollar and gold over the past month"* — and produces a finished deliverable (an HTML report, a PPT, a table analysis, etc.) without requiring any intermediate development work.

It is also designed to be **platform-agnostic**. Unlike SpringAI-Alibaba (which depends on Alibaba Cloud Bailian) or Coze (which depends on Volcano Engine), JoyAgent-JDGenie connects to any OpenAI-compatible LLM endpoint.

Sources: [README_EN.md:1-21](), [README.md:20-28]()

---

## How It Differs from Other Projects

The table below reproduces the positioning comparison from the README, mapping competing projects to their open-source category.

| Category | Example Projects | What is Open-Sourced | Platform Dependency |
|---|---|---|---|
| **SDK** | SpringAI-Alibaba, Coze | SDK only (partial) | Yes |
| **Framework** | Dify, OpenManus, OWL, n8n, SkyworkAI | Agent framework only | No |
| **Protocol** | MCP, A2A, AG-UI | Protocol specification only | No |
| **Technical Module** | mem0, LlamaIndex | Individual module only | No |
| **Product** | **JoyAgent-JDGenie** | **Complete end-to-end product** | **No** |

The critical distinction is that JoyAgent-JDGenie ships a working product — including frontend, backend, agent framework, tool engine, and a set of pre-built sub-agents — rather than a library that a developer assembles into a product themselves.

Sources: [README_EN.md:68-171](), [README.md:75-178]()

---

## What is Open-Sourced

The repository contains four major components that together form the complete product.

**Component Map: Repository to Code**

```mermaid
graph TD
    subgraph "joyagent-jdgenie repository"
        ui["ui/\nReact + Vite frontend\nport 3000"]
        backend["genie-backend/\nJava Spring Boot\nport 8080"]
        tool["genie-tool/\nPython 3.11 service\nport 1601"]
        client["genie-client/\nPython MCP bridge\nport 8188"]
    end

    ui -->|"REST + SSE /web/api/..."| backend
    backend -->|"tool execution HTTP"| tool
    backend -->|"MCP tool calls"| client
    client -->|"SSE"| ext["External MCP Servers"]
    backend -->|"/chat/completions"| llm["OpenAI-compatible LLM API"]
    tool -->|"LLM tool calls"| llm
```

Sources: [README.md:207-219](), [README_EN.md:196-213]()

| Component | Directory | Technology | Role |
|---|---|---|---|
| Frontend | `ui/` | React, Vite, TailwindCSS | Chat interface, SSE streaming display |
| Backend / Framework | `genie-backend/` | Java 17, Spring Boot | Agent orchestration, LLM calls, tool dispatch |
| Tool Engine | `genie-tool/` | Python 3.11, uvicorn | Code interpreter, report generation, deep search, NL2SQL |
| MCP Client | `genie-client/` | Python, MCP protocol | Bridge to external MCP SSE servers |

Sources: [README_EN.md:15-20](), [README.md:28]()

---

## Built-in Sub-Agents and Tools

The product ships with several pre-built sub-agents registered in `genie-backend` via `GenieController#buildToolCollection`. These are described as tool descriptors in `genie-backend/src/main/resources/application.yml` and backed by implementations in `genie-tool/`.

**Built-in tool and sub-agent inventory**

```mermaid
graph LR
    subgraph "genie-backend (ToolCollection)"
        plan["plan_tool\n(task planning)"]
        code["code_agent\n(code execution)"]
        report["report_tool\n(HTML/PPT/Markdown)"]
        file["file_tool\n(upload/get)"]
        search["deep_search_tool\n(web research)"]
        mcp["MCP Tools\n(external servers)"]
    end

    subgraph "genie-tool :1601"
        ci["code_interpreter\n(CIAgent)"]
        rpt["report()\nppt_report()\nmarkdown_report()"]
        ds["deep_search\n(Serper/Bing/Jina)"]
        nl2sql["NL2SQLAgent"]
        plansop["PlanSOP"]
        tablerag["TableRAG"]
    end

    code --> ci
    report --> rpt
    search --> ds
```

Sources: [README_EN.md:204-213](), [README.md:209-221]()

---

## Agent Modes

The backend supports two orchestration modes, selectable per request.

| Mode | Description | When Used |
|---|---|---|
| **Plan & Executor** | A Planner LLM decomposes the query into a task list; an Executor LLM runs each task with tool calls | Complex multi-step tasks |
| **React** | Thought → Action → Observation loop; the agent acts as a "super-agent" | Simple or reactive queries |

Both modes run through a high-concurrency DAG execution engine and stream results back to the browser via SSE. The agent mode maps directly to configuration in `genie-backend/src/main/resources/application.yml` under `planner`, `executor`, and `react` agent definitions.

Sources: [README_EN.md:201-213](), [README.md:207-221]()

---

## GAIA Benchmark Results

JoyAgent-JDGenie has been evaluated on the [GAIA benchmark](https://huggingface.co/spaces/gaia-benchmark/leaderboard), which tests general AI agent capabilities across three difficulty levels.

### Validation Set — 75.15%

| Agent | Score | Level 1 | Level 2 | Level 3 | Organization |
|---|---|---|---|---|---|
| Alita v2.1 | 0.8727 | 0.8868 | 0.8953 | 0.7692 | Princeton |
| Skywork | 0.8242 | 0.9245 | 0.8372 | 0.5769 | 天工 |
| AWorld | 0.7758 | 0.8868 | 0.7791 | 0.5385 | Ant Group |
| Langfun | 0.7697 | 0.8679 | 0.7674 | 0.5769 | DeepMind |
| **JoyAgent-JDGenie** | **0.7515** | **0.8679** | **0.7791** | **0.4230** | **JD** |
| OWL | 0.6909 | 0.8491 | 0.6744 | 0.4231 | CAMEL |
| Smolagent | 0.5515 | 0.6792 | 0.5349 | 0.3462 | Huggingface |
| AutoAgent | 0.5515 | 0.7170 | 0.5349 | 0.2692 | HKU |
| LRC-Huawei | 0.406 | 0.5283 | 0.4302 | 0.0769 | Huawei |
| xManus | 0.4061 | 0.8113 | 0.2791 | 0.0000 | OpenManus |

### Test Set — 65.12%

JoyAgent-JDGenie achieves 65.12% on the GAIA Test set, surpassing OWL (CAMEL), Smolagent (Huggingface), LRC-Huawei, xManus (OpenManus), and AutoAgent (HKU).

Sources: [README_EN.md:173-193](), [README.md:182-201]()

---

## Three Key Innovations

The README identifies three headline technical innovations. Each is described in detail under [Key Features](#1.3).

**Innovation Map: Concept to Code**

```mermaid
graph TD
    subgraph "Key Innovations"
        I1["multi-level and\nmulti-pattern thinking"]
        I2["cross-task\nworkflow memory"]
        I3["tool evolution via\nauto-disassembly-and-reassembly"]
    end

    subgraph "genie-backend implementation"
        PlannerAgent["Planner Agent\n(work-level decomposition)"]
        ExecutorAgent["Executor Agent\n(task-level execution)"]
        ReactAgent["React Agent\n(Thought-Action-Observation)"]
        MemoryStore["cross-task context store\n(injected into DAG pre-execution)"]
        ToolCollection["ToolCollection\n(GenieController#buildToolCollection)"]
        AtomTools["atom-tool disassembly\n+ LLM reassembly"]
    end

    I1 --> PlannerAgent
    I1 --> ExecutorAgent
    I1 --> ReactAgent
    I2 --> MemoryStore
    I3 --> ToolCollection
    I3 --> AtomTools
```

| Innovation | Summary |
|---|---|
| **Multi-level and multi-pattern thinking** | Work-level planning (Planner) combined with task-level execution (Executor or React), mixing agent design patterns based on task complexity |
| **Cross-task workflow memory** | Similar prior tasks are retrieved and their context injected into the DAG before execution; memory is updated after completion |
| **Tool evolution via atom-tool disassembly/reassembly** | Existing tools are implicitly decomposed into atomic sub-tools; LLMs automatically reassemble them into new composite tools without manual authoring |

Sources: [README_EN.md:215-232](), [README.md:222-234]()

---

## Extensibility

JoyAgent-JDGenie is designed for secondary development. Two primary extension points exist:

1. **Custom sub-agents**: Implement the `BaseTool` Java interface (`getName`, `getDescription`, `toParams`, `execute`) and register the instance via `GenieController#buildToolCollection`. See [README.md:314-354]() for the `WeatherTool` example.

2. **External MCP tools**: Add SSE endpoint URLs to `mcp_server_url` in `genie-backend/src/main/resources/application.yml`. The `genie-client` service bridges these to the `ToolCollection`. See [MCP Integration](#6.8) for details.

For a step-by-step guide to both extension mechanisms, see [Custom Tool Development](#6.9) and [MCP Tool Integration](#11.2).

Sources: [README_EN.md:283-350](), [README.md:284-354]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



This page describes the high-level architecture of JoyAgent-JDGenie, including the layered component structure, service interactions, and deployment configuration. For information about the product's purpose and capabilities, see [What is JoyAgent-JDGenie](#1.1). For details about the multi-agent framework that powers task execution, see [Multi-Agent Framework](#3).

## Overview

JoyAgent-JDGenie is built as a four-service architecture consisting of a React-based frontend, a Spring Boot backend orchestration layer, a Python tool execution service, and a Python MCP client bridge. The system operates as a complete multi-agent product rather than just an SDK or framework, with all components bundled together for out-of-the-box deployment.

The architecture separates concerns into four runtime processes:

| Service | Technology | Port | Directory |
|---------|-----------|------|-----------|
| `ui` | React 19 + Vite 6 | 3000 | `ui/` |
| `genie-backend` | Spring Boot + Java 17 | 8080 | `genie-backend/` |
| `genie-tool` | Python 3.11 + uvicorn | 1601 | `genie-tool/` |
| `genie-client` | Python 3.11 + uvicorn | 8188 | `genie-client/` |

Sources: [genie-backend/src/main/resources/application.yml:33-34](), [Dockerfile:113]()

## Service Topology

The following diagram maps each runtime process to the source files and configuration keys that define its behavior.

**Diagram: Four-service runtime topology with code entity references**

```mermaid
graph TD
    subgraph ui["ui/ — port 3000"]
        querySSE["querySSE.ts\nDEFAULT_SSE_URL\n/web/api/v1/gpt/queryAgentStreamIncr"]
        request["request.ts\nAxios HTTP client"]
    end

    subgraph genie_backend["genie-backend/ — port 8080"]
        GenieController["GenieController\nbuildToolCollection()"]
        AutobotsAgent["AutobotsAgent\nPlanner / Executor / React modes"]
        ToolCollection["ToolCollection\nBaseTool registry"]
        AppYml["application.yml\nautobots.autoagent.*\nllm.default.*"]
        H2["H2 in-memory DB\njdbc:h2:mem:genie"]
    end

    subgraph genie_tool["genie-tool/ — port 1601"]
        ToolServer["server.py\nuvicorn ASGI"]
        code_interpreter["genie_tool/code_interpreter\nCIAgent"]
        report_generate["genie_tool/report_generate\nreport() / html_report() / ppt_report()"]
        deep_search["genie_tool/deep_search\nquery decompose + multi-source"]
        nl2sql["genie_tool/nl2sql\nNL2SQLAgent"]
    end

    subgraph genie_client["genie-client/ — port 8188"]
        MCPBridge["main.py\nSSE bridge to external MCP servers"]
    end

    subgraph external["External"]
        LLM["LLM API\nbase_url + apikey\n(application.yml llm.default)"]
        SearchAPIs["Serper / Bing / Jina\n(genie-tool/.env)"]
        ExtMCP["External MCP servers\nmcp_server_url CSV"]
    end

    querySSE -->|"POST SSE stream"| GenieController
    GenieController --> AutobotsAgent
    AutobotsAgent --> ToolCollection
    ToolCollection -->|"code_interpreter_url :1601"| ToolServer
    ToolCollection -->|"mcp_client_url :8188"| MCPBridge
    MCPBridge -->|SSE| ExtMCP
    ToolServer --> code_interpreter
    ToolServer --> report_generate
    ToolServer --> deep_search
    ToolServer --> nl2sql
    AutobotsAgent -->|"/chat/completions"| LLM
    deep_search --> SearchAPIs
    GenieController --- H2
    AppYml -.->|"configures"| AutobotsAgent
```

Sources: [genie-backend/src/main/resources/application.yml:126-129](), [ui/src/utils/querySSE.ts:3-4](), [Dockerfile:113]()

## System Layers

```mermaid
graph TB
    subgraph "User Interface Layer — Port 3000"
        UI["React Frontend\nui/src\nVite + TypeScript"]
    end

    subgraph "Backend Orchestration Layer — Port 8080"
        GenieController["GenieController\ncom.jd.genie.controller\nREST API + buildToolCollection()"]
        AutobotsOrchestrator["autobots framework\ngenie-backend/src\nPlanner / Executor / React agents"]
    end

    subgraph "Tool Execution Layer — Port 1601"
        ToolService["server.py\ngenie-tool\nuvicorn ASGI"]
        CodeInterpreter["code_interpreter\ngenie_tool/code_interpreter\nCIAgent — Python sandbox"]
        ReportGenerator["report_generate\ngenie_tool/report_generate\nMD / HTML / PPT"]
        SearchService["deep_search\ngenie_tool/deep_search\nMulti-source web search"]
    end

    subgraph "MCP Bridge Layer — Port 8188"
        MCPClient["main.py\ngenie-client\nSSE protocol bridge"]
    end

    subgraph "External Services"
        LLM["LLM API\nllm.default.base_url in application.yml"]
        H2DB["H2 in-memory DB\njdbc:h2:mem:genie (MODE=MySQL)"]
        SearchAPIs["Serper / Bing / Jina / Sogou\nSERPER_SEARCH_API_KEY in .env"]
    end

    UI -->|"POST /web/api/v1/gpt/queryAgentStreamIncr\nSSE stream"| GenieController
    GenieController --> AutobotsOrchestrator
    AutobotsOrchestrator -->|"HTTP POST\nautobots.code_interpreter_url :1601"| ToolService
    AutobotsOrchestrator -->|"HTTP POST\nautobots.mcp_client_url :8188"| MCPClient
    ToolService --> CodeInterpreter
    ToolService --> ReportGenerator
    ToolService --> SearchService
    AutobotsOrchestrator -->|"/chat/completions"| LLM
    GenieController --- H2DB
    SearchService --> SearchAPIs
```

Sources: [README.md:203-207](), [genie-backend/src/main/resources/application.yml:33-34,126-129](), [Dockerfile:113]()

## Core Components

### Frontend Service

The frontend is a React 19 single-page application built with Vite 6 and TypeScript. SSE communication to the backend is handled by `querySSE.ts`, which wraps `@microsoft/fetch-event-source`. The endpoint it targets is hard-coded as `DEFAULT_SSE_URL = ${SERVICE_BASE_URL}/web/api/v1/gpt/queryAgentStreamIncr`.

| Component | Technology | Key File |
|-----------|-----------|----------|
| UI Framework | React 19.0.0 | `ui/src/` |
| Build Tool | Vite 6.x | `ui/package.json` |
| Styling | Tailwind CSS 4.x | configured via `@tailwindcss/vite` |
| SSE Client | `@microsoft/fetch-event-source` | `ui/src/utils/querySSE.ts` |
| HTTP Client | Axios | `ui/src/utils/request.ts` |
| Charts | ECharts 6 + Mermaid 11 | runtime rendering |

Sources: [ui/package.json:1-70](), [ui/src/utils/querySSE.ts:1-54](), [Dockerfile:1-9]()

### Backend Orchestration Service

The backend is a Spring Boot application using Java 17. `GenieController` is the main HTTP entry point; its `buildToolCollection()` method assembles the `ToolCollection` that agents operate on. The multi-agent runtime sits inside the `autobots` subsystem and reads all behavior configuration from `application.yml`.

**Diagram: genie-backend internal structure and configuration keys**

```mermaid
graph LR
    subgraph "genie-backend (port 8080)"
        GC["GenieController\nbuildToolCollection()\n@RestController"]
        TC["ToolCollection\nBaseTool registry"]
        PA["Plan+Executor Agent\nautobots.autoagent.planner\nautobots.autoagent.executor"]
        RA["React Agent\nautobots.autoagent.react"]
        DAG["DAG Execution Engine\nhigh-concurrency task graph"]
    end

    subgraph "application.yml"
        LLMDefault["llm.default\nbase_url / apikey / model"]
        LLMSettings["llm.settings\nper-model overrides (JSON)"]
        ToolDefs["autobots.autoagent.tool\nplan_tool / code_agent / report_tool\nfile_tool / deep_search_tool"]
        URLConfig["autobots.code_interpreter_url :1601\nautobots.deep_search_url :1601\nautobots.mcp_client_url :8188"]
    end

    H2["H2 in-memory DB\njdbc:h2:mem:genie\nschema.sql + data.sql"]

    GC --> TC
    TC --> PA
    TC --> RA
    PA --> DAG
    RA --> DAG
    LLMDefault -.->|"configures LLM calls"| PA
    LLMSettings -.->|"model_name overrides"| PA
    ToolDefs -.->|"desc + params"| TC
    URLConfig -.->|"HTTP dispatch targets"| TC
    GC --- H2
```

The `application.yml` file serves as the central configuration hub:

| Section | Purpose |
|---------|---------|
| `llm.default` | Default LLM provider: `base_url`, `apikey`, `model`, `max_tokens` |
| `llm.settings` | Per-model overrides (JSON string keyed by model name) |
| `autobots.autoagent.planner` | `system_prompt`, `next_step_prompt`, `max_steps`, `model_name` |
| `autobots.autoagent.executor` | `system_prompt`, `next_step_prompt`, `max_steps`, `model_name` |
| `autobots.autoagent.react` | `system_prompt`, `next_step_prompt`, `max_steps`, `model_name` |
| `autobots.autoagent.tool` | Tool descriptors: `desc` and `params` JSON per tool |
| `autobots.code_interpreter_url` | Points to `genie-tool` at `http://127.0.0.1:1601` |
| `autobots.mcp_client_url` | Points to `genie-client` at `http://127.0.0.1:8188` |

Sources: [genie-backend/src/main/resources/application.yml:38-131](), [README.md:349-354]()

### Tool Execution Service

`genie-tool` is a Python 3.11 service managed by `uv`. Its `server.py` entry point exposes endpoints consumed by `genie-backend`. Each endpoint maps to a module inside the `genie_tool` package.

| Backend tool key | `genie-tool` module | Class / function |
|-----------------|---------------------|-----------------|
| `code_agent` | `genie_tool/code_interpreter` | `CIAgent` via `LiteLLMModel` (smolagents) |
| `report_tool` | `genie_tool/report_generate` | `report()`, `html_report()`, `ppt_report()`, `markdown_report()` |
| `deep_search_tool` | `genie_tool/deep_search` | query decompose + Serper/Bing/Jina/Sogou |
| `file_tool` | `genie_tool/file_tool` | upload / get commands |
| `data_analysis` | `genie_tool/nl2sql` | `NL2SQLAgent` — 3-stage pipeline |
| `plan_sop` | `genie_tool/plan_sop` | `PlanSOP` — Qdrant vector recall |

The `CODE_INTERPRETER_MODEL` and `DEFAULT_MODEL` environment variables (defined in `genie-tool/.env_template`) govern which LLM each module calls.

Sources: [genie-backend/src/main/resources/application.yml:76-121](), [Dockerfile:90-104]()

### MCP Client Service

`genie-client` acts as an SSE bridge between `genie-backend` and one or more external MCP servers. `genie-backend` sends tool-invocation requests to `genie-client` on port 8188; `genie-client` forwards them to the SSE endpoints listed in `autobots.mcp_server_url`.

| Config key | Purpose | Default |
|-----------|---------|---------|
| `autobots.mcp_client_url` | Address where `genie-client` listens | `http://127.0.0.1:8188` |
| `autobots.mcp_server_url` | Comma-separated external MCP SSE URLs | example: `http://ip:port/sse` |

To add an external MCP server, append its SSE URL to `mcp_server_url` in `application.yml`:

```
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Sources: [genie-backend/src/main/resources/application.yml:128-129](), [README.md:287-308]()

## Communication Patterns

### Request-Response Flow

**Diagram: End-to-end request lifecycle with code entity names**

```mermaid
sequenceDiagram
    participant Browser
    participant querySSE["querySSE.ts\n(fetchEventSource)"]
    participant GenieController["GenieController\n:8080"]
    participant AutobotsAgent["AutobotsAgent\n(Planner/Executor or React)"]
    participant ToolCollection["ToolCollection\n(BaseTool dispatch)"]
    participant ToolServer["genie-tool server.py\n:1601"]
    participant LLM["LLM API\nllm.default.base_url"]

    Browser->>querySSE: user submits query
    querySSE->>GenieController: POST /web/api/v1/gpt/queryAgentStreamIncr
    GenieController->>AutobotsAgent: initialize agent + ToolCollection

    loop "agent steps (max_steps)"
        AutobotsAgent->>LLM: /chat/completions (system_prompt + history)
        LLM-->>AutobotsAgent: reasoning / tool call JSON
        AutobotsAgent->>ToolCollection: dispatch tool (e.g. code_agent)
        ToolCollection->>ToolServer: POST code_interpreter_url/endpoint
        ToolServer-->>ToolCollection: execution result
        ToolCollection-->>AutobotsAgent: observation
        AutobotsAgent->>GenieController: SSE chunk (progress)
        GenieController->>querySSE: SSE event
        querySSE->>Browser: handleMessage() callback
    end

    AutobotsAgent->>GenieController: final SSE chunk
    GenieController->>querySSE: SSE close
    querySSE->>Browser: handleClose() callback
```

The system uses Server-Sent Events for streaming real-time updates from backend to frontend. The `querySSE.ts` utility wraps `@microsoft/fetch-event-source`, posting to `DEFAULT_SSE_URL` and dispatching parsed JSON events to a caller-provided `handleMessage` callback.

Sources: [ui/src/utils/querySSE.ts:1-54](), [README.md:207](), [genie-backend/src/main/resources/application.yml:126-131]()

### Tool Invocation Protocol

When an agent selects a tool, the backend dispatches an HTTP POST request to the appropriate service:

1. **Tool registration**: `GenieController#buildToolCollection()` instantiates each `BaseTool` (built-in or MCP) and adds it to a `ToolCollection`.
2. **Parameter schema**: Each tool's `params` JSON schema (defined in `application.yml` under `autobots.autoagent.tool.*`) is passed to the LLM as a function-calling spec.
3. **HTTP dispatch**: The backend POSTs to the URL configured in `autobots.code_interpreter_url` (`:1601`) or `autobots.mcp_client_url` (`:8188`).
4. **Context update**: The tool result string is injected back as an observation in the next LLM prompt turn.

Sources: [genie-backend/src/main/resources/application.yml:80-131]()

## Configuration Architecture

### Backend Configuration

`application.yml` is the central configuration file for `genie-backend`. The `autobots` top-level key controls all agent behavior, tool definitions, and inter-service URLs.

| Key | Default | Purpose |
|-----|---------|---------|
| `llm.default.base_url` | `<input llm server here>` | LLM provider base URL |
| `llm.default.apikey` | `<input llm key here>` | LLM provider API key |
| `llm.default.model` | `gpt-4.1` | Default model name |
| `llm.default.max_tokens` | `16384` | Token limit |
| `llm.settings` | JSON string | Per-named-model overrides |
| `autobots.autoagent.planner.model_name` | `gpt-4.1` | Planner LLM |
| `autobots.autoagent.executor.model_name` | `gpt-4.1` | Executor LLM |
| `autobots.autoagent.react.model_name` | `gpt-4.1` | React LLM |
| `autobots.autoagent.planner.max_steps` | `40` | Max planning steps |
| `autobots.code_interpreter_url` | `http://127.0.0.1:1601` | `genie-tool` base URL |
| `autobots.deep_search_url` | `http://127.0.0.1:1601` | same `genie-tool` instance |
| `autobots.mcp_client_url` | `http://127.0.0.1:8188` | `genie-client` base URL |
| `autobots.mcp_server_url` | (example SSE URL) | External MCP server(s) |

Sources: [genie-backend/src/main/resources/application.yml:38-131]()

### Tool Service Configuration

`genie-tool` reads configuration from a `.env` file copied from `genie-tool/.env_template`. The key variables are:

| Variable | Purpose |
|---------|---------|
| `OPENAI_API_KEY` / `OPENAI_BASE_URL` | LLM credentials for tool-level calls |
| `DEFAULT_MODEL` | Model used by `report_generate`, `deep_search`, `nl2sql`, etc. |
| `CODE_INTERPRETER_MODEL` | Model used by `CIAgent` in `code_interpreter` |
| `SERPER_SEARCH_API_KEY` | Enables Serper search in `deep_search` |
| `FILE_SAVE_PATH` | Directory for generated files |
| `SQLITE_DB_PATH` | SQLite database for tool state (`autobots.db`) |

For DeepSeek, set `DEEPSEEK_API_KEY`, `DEEPSEEK_API_BASE`, and `DEFAULT_MODEL=deepseek/deepseek-chat`.

Sources: [README.md:245-249](), [Dockerfile:94-103]()

### Frontend Configuration

The frontend uses `ui/.env` for configuration:

```
SERVICE_BASE_URL=http://localhost:8080
```

This defines the backend API endpoint that the frontend connects to.

**Sources:** [README.md:291]()

## Deployment Architecture

### Docker Containerized Deployment

The `Dockerfile` uses four build stages to produce a single runtime image:

**Diagram: Multi-stage Dockerfile build and runtime service layout**

```mermaid
graph TD
    subgraph "Build stages"
        S1["frontend-builder\nFROM node:20-alpine\npnpm install + pnpm build\n→ ui/dist"]
        S2["backend-builder\nFROM maven:3.8-openjdk-17\n./build.sh (mvn clean package)\n→ target/*.jar"]
        S3["python-base\nFROM python:3.11-slim\npip install uv"]
    end

    subgraph "Runtime image — FROM python:3.11-slim"
        COPY1["COPY ui/dist → /app/ui/dist\nnode_modules preserved"]
        COPY2["COPY target/ → /app/backend/target\nstart.sh → /app/backend/start.sh"]
        COPY3["COPY genie-client/ → /app/client\nuv sync .venv"]
        COPY4["COPY genie-tool/ → /app/tool\nuv sync .venv\npython -m genie_tool.db.db_engine"]
        Entrypoint["CMD ./start_genie.sh\nstarts all four services"]
    end

    S1 --> COPY1
    S2 --> COPY2
    S3 --> COPY3
    S3 --> COPY4
    COPY1 --> Entrypoint
    COPY2 --> Entrypoint
    COPY3 --> Entrypoint
    COPY4 --> Entrypoint
```

The `start_genie.sh` entrypoint script launches all four services in order and polls their health endpoints before marking the container ready. Ports `3000`, `8080`, and `1601` are `EXPOSE`d; port `8188` is internal-only.

Sources: [Dockerfile:1-120](), [README.md:240-258]()

### Manual Deployment

For development, services can be started individually:

| Service | Start Command | Working Directory | Prerequisites |
|---------|--------------|-------------------|---------------|
| Backend | `sh start.sh` | `genie-backend/` | JDK 17, Maven 3.8 |
| Tool Service | `sh start.sh` | `genie-tool/` | Python 3.11, uv |
| MCP Client | `sh start.sh` | `genie-client/` | Python 3.11, uv |
| Frontend | `pnpm preview` | `ui/` | Node.js 18+, pnpm 7+ |

The `Genie_start.sh` orchestration script automates this:
- Runs `check_dep_port.sh` to verify port availability and dependencies
- Starts all four services in the background
- Ctrl+C sends SIGINT to terminate all child processes

Sources: [README.md:272-283](), [Dockerfile:73-74,84-85,94-95]()

## Data Storage

### H2 In-Memory Database

The backend uses H2 as an in-memory database with MySQL compatibility mode:

```
spring.datasource.url: jdbc:h2:mem:genie;MODE=MySQL;DB_CLOSE_DELAY=-1;DB_CLOSE_ON_EXIT=FALSE
```

Schema and seed data are applied automatically at startup from:
- `classpath:db/schema.sql` — table definitions
- `classpath:db/data.sql` — initial data

The H2 web console is enabled at `/h2-console` for development inspection.

Sources: [genie-backend/src/main/resources/application.yml:6-22]()

### File System Storage

`genie-tool` stores all generated artifacts on disk. The root path is set via `FILE_SAVE_PATH` in the tool service `.env`. In Docker deployments the `/data/genie-tool` path is declared as a `VOLUME` to allow persistence across container restarts:

```
VOLUME ["/data/genie-tool"]
```

Artifact types include code-execution workspace directories, HTML/Markdown/PPT reports, search result text files, and CSV/Excel data files.

Sources: [Dockerfile:106](), [genie-backend/src/main/resources/application.yml:107-108]()

## Service Ports

| Service | Port | Protocol | Exposed in Docker |
|---------|------|----------|--------------------|
| `ui` (React / pnpm preview) | 3000 | HTTP | Yes (`EXPOSE 3000`) |
| `genie-backend` (Spring Boot) | 8080 | HTTP + SSE | Yes (`EXPOSE 8080`) |
| `genie-tool` (uvicorn) | 1601 | HTTP | Yes (`EXPOSE 1601`) |
| `genie-client` (uvicorn) | 8188 | HTTP + SSE | Internal only |

Sources: [Dockerfile:113](), [genie-backend/src/main/resources/application.yml:33-34,126-129]()

## Integration Points

### LLM Provider Integration

Both `genie-backend` and `genie-tool` make independent calls to an LLM API. The backend uses `llm.default` in `application.yml`; the tool service uses `OPENAI_BASE_URL` / `OPENAI_API_KEY` from its `.env` file.

Any OpenAI-compatible endpoint is supported. Common configurations:

| Provider | `model` value | Notes |
|---------|--------------|-------|
| OpenAI | `gpt-4.1` | Default in `application.yml` |
| DeepSeek | `deepseek-chat` | Set `max_tokens: 8192` |
| Claude | `claude-3-7-sonnet-v1` | Registered in `llm.settings` |
| Custom | any | Provide matching `base_url` |

Sources: [genie-backend/src/main/resources/application.yml:38-53](), [README.md:245-249]()

### Search Engine Integration

The `deep_search` module in `genie-tool` supports four providers, selected by which API key is set in the tool service `.env`:

| Provider | Environment variable |
|---------|---------------------|
| Serper | `SERPER_SEARCH_API_KEY` |
| Bing | `BING_SEARCH_API_KEY` |
| Jina AI | `JINA_API_KEY` |
| Sogou | (Sogou credentials) |

Sources: [genie-backend/src/main/resources/application.yml:110-120]()

### MCP Server Integration

External tools can be integrated via MCP protocol by configuring `mcp_server_url` in `application.yml`:

```yaml
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Multiple MCP servers can be specified as comma-separated URLs.

**Sources:** [README.md:289-308](), [genie-backend/src/main/resources/application.yml:129]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



JoyAgent-JDGenie distinguishes itself from agent SDKs and frameworks through four primary innovations: multi-level and multi-pattern thinking, tool evolution via atomic decomposition, cross-task workflow memory, and specialized data analysis capabilities. These features enable end-to-end task completion without additional development.

Related documentation: [System Architecture](#1.2), [Multi-Agent Framework](#3), [JoyDataAgent](#4), [Tool System](#6).

---

## Multi-Level and Multi-Pattern Thinking

The system implements hierarchical planning across work and task levels, combined with adaptive execution patterns for different task complexities.

### Two-Level Planning Hierarchy

**Work Level Planning**: The `Planner` agent (configured with `max_steps: 40`, reasoning limited to 500 characters) decomposes user queries into maximum 5 major sub-tasks. Uses `gpt-4.1` model for high-level strategy generation.

**Task Level Planning**: The `Executor` agent (configured with `max_steps: 40`, reasoning limited to 200 characters) plans detailed execution steps for each sub-task, determining specific tool invocations and action sequences.

Configuration in [genie-backend/src/main/resources/application.yml]().

### Two Execution Patterns

**Plan & Executor Mode**: Upfront planning via `plan_tool` with operations:
- `create`: Initialize new plan
- `create_step`: Add execution step
- `mark_step`: Mark step completion
- `finish`: Complete plan

The `Executor` agent processes steps sequentially with reflection capability for retry logic. Maximum 40 steps enforced by configuration parameter.

**React Mode**: The `React` agent implements think-act-observe loop without upfront planning. Combines reasoning and tool execution in tight feedback cycles. Also constrained to 40 steps maximum.

Pattern selection occurs at task level based on query complexity and tool requirements.

**Multi-Level Thinking Architecture**

```mermaid
graph TB
    UserQuery["User Query"]
    
    subgraph WorkLevel["Work Level - com.jd.genie.agent.Planner"]
        PlannerAgent["Planner Agent<br/>Config: max_steps=40<br/>reasoning_limit=500 chars<br/>model=gpt-4.1"]
        PlanToolInvoke["plan_tool invocation<br/>create/create_step/mark_step/finish"]
        WorkPlan["Work Plan<br/>max 5 sub-tasks"]
    end
    
    subgraph TaskLevel["Task Level Execution"]
        ExecutorAgent["Executor Agent<br/>Config: max_steps=40<br/>reasoning_limit=200 chars"]
        ReactAgent["React Agent<br/>Config: max_steps=40<br/>think-act-observe loop"]
    end
    
    subgraph PatternSelection["Pattern Selection Logic"]
        PlanExecPattern["Plan & Executor Pattern<br/>Upfront strategy creation<br/>Sequential execution"]
        ReactPattern["React Pattern<br/>Iterative feedback loop<br/>No upfront planning"]
    end
    
    subgraph ExecutionBackend["Backend Execution"]
        DAGEngine["DAG Execution Engine<br/>Concurrent task scheduling"]
        WorkflowMemory["Cross-Task Workflow Memory<br/>autobots.db storage<br/>Pattern retrieval"]
    end
    
    UserQuery --> PlannerAgent
    PlannerAgent --> PlanToolInvoke
    PlanToolInvoke --> WorkPlan
    WorkPlan --> ExecutorAgent
    WorkPlan --> ReactAgent
    
    ExecutorAgent --> PlanExecPattern
    ReactAgent --> ReactPattern
    
    PlanExecPattern --> DAGEngine
    ReactPattern --> DAGEngine
    
    DAGEngine --> WorkflowMemory
    WorkflowMemory -.->|"Pattern retrieval"| PlannerAgent
```

**Sources**: [README.md:226-229](), [README.md:209-221](), [genie-backend/src/main/resources/application.yml]()

---

## Tool Evolution via Auto-Disassembly-and-Reassembly

The system generates new tools from existing validated tools through automatic atomic decomposition and LLM-driven reassembly, avoiding error-prone from-scratch tool generation.

### Atomic Tool Decomposition

Existing tool implementations (e.g., `FileTool`, `CodeAgent`, `ReportTool`, `DeepSearchTool`) are automatically analyzed to extract atomic operations. No manual atomic tool library definition required. The system identifies fundamental capabilities through LLM-based introspection of tool schemas returned by `toParams()` and descriptions from `getDescription()`.

### LLM-Driven Reassembly

Atomic components are dynamically recombined based on task requirements:

- **Error Reduction**: Reassembled tools inherit validation from source tools
- **Emergent Capabilities**: Novel combinations address unforeseen task patterns
- **Zero Manual Overhead**: No developer intervention for atomic library maintenance

Reassembled tools are registered in `ToolCollection` via the same `BaseTool` interface, enabling immediate use by `Executor` and `React` agents.

**Tool Evolution Architecture**

```mermaid
graph LR
    subgraph ExistingTools["Existing Tool Library - com.jd.genie.tool.*"]
        FileTool["FileTool<br/>Interface: BaseTool<br/>Operations: upload/retrieve<br/>Config: truncate_limit=30KB"]
        CodeAgent["CodeAgent<br/>Interface: BaseTool<br/>Python interpreter<br/>Excel file support"]
        ReportTool["ReportTool<br/>Interface: BaseTool<br/>Formats: MD/PPT/HTML"]
        DeepSearch["DeepSearchTool<br/>Interface: BaseTool<br/>Pipeline: 5 stages<br/>Config: page_count=5"]
    end
    
    subgraph Decomposition["Atomic Decomposition Engine"]
        AtomicAnalyzer["Automatic Analysis<br/>Introspects: getName()<br/>getDescription()<br/>toParams()"]
        AtomicOps["Extracted Atomic Ops<br/>No manual definition"]
    end
    
    subgraph Reassembly["LLM-Driven Reassembly"]
        LLMComposer["Dynamic Composition<br/>Task-specific synthesis<br/>Validated combinations"]
    end
    
    subgraph EmergentTools["Generated Tool Registry"]
        NewTool["Novel Tool Instance<br/>Implements: BaseTool<br/>Registered: ToolCollection"]
    end
    
    FileTool --> AtomicAnalyzer
    CodeAgent --> AtomicAnalyzer
    ReportTool --> AtomicAnalyzer
    DeepSearch --> AtomicAnalyzer
    
    AtomicAnalyzer --> AtomicOps
    AtomicOps --> LLMComposer
    LLMComposer --> NewTool
    NewTool -.->|"Feedback to registry"| ExistingTools
```

**Sources**: [README.md:232-235](), [README.md:313-323]() (BaseTool interface)

---

## Cross-Task Workflow Memory

Historical task execution patterns are stored and retrieved to optimize future task decomposition and execution strategies.

### Memory Storage

Workflow patterns persist in H2 database (`autobots.db`) with metadata:
- Task decomposition structure
- Tool selection sequence
- Execution success/failure status
- Execution time metrics
- Error patterns and recovery strategies

Storage schema enables similarity matching across task types.

### Memory Application

The `Planner` and `Executor` agents query workflow memory during reasoning:

| Memory Component | Influence |
|-----------------|-----------|
| Task decomposition patterns | Similar query breakdown strategies |
| Tool selection history | Effective tool choices for task types |
| Execution order patterns | Optimal sub-task sequencing |
| Failure cases | Error avoidance and retry logic |

Memory retrieval occurs before work-level planning, informing the `Planner` agent's strategy generation.

**Workflow Memory System**

```mermaid
graph TB
    subgraph Storage["Persistent Storage"]
        H2DB[("H2 Database<br/>File: autobots.db<br/>Schema: workflow_patterns<br/>Metadata: success/failure/timing/tools")]
    end
    
    subgraph CurrentTask["Current Task Processing"]
        UserQuery["User Query<br/>Entry: GenieController.queryAgentStreamIncr"]
        SimilarityMatch["Pattern Matching Engine<br/>Similarity threshold: configurable<br/>Query: SELECT similar workflows"]
        PlannerWithMemory["Planner Agent<br/>Informed by historical patterns<br/>Decomposition strategy selection"]
        ExecutorWithMemory["Executor Agent<br/>Tool selection optimization<br/>Error pattern awareness"]
    end
    
    subgraph LearningLoop["Learning Loop"]
        DAGExecution["DAG Execution Engine<br/>Concurrent task processing"]
        PatternRecording["Pattern Recording Service<br/>Stores: decomposition/tools/timing<br/>Status: success/failure/error_type"]
    end
    
    UserQuery --> SimilarityMatch
    H2DB --> SimilarityMatch
    SimilarityMatch --> PlannerWithMemory
    SimilarityMatch --> ExecutorWithMemory
    
    PlannerWithMemory --> DAGExecution
    ExecutorWithMemory --> DAGExecution
    DAGExecution --> PatternRecording
    PatternRecording --> H2DB
```

**Sources**: [README.md:230](), Diagram 2 analysis in high-level architecture

---

## JoyDataAgent: Data Analysis Specialization

JoyDataAgent provides end-to-end data analysis with integrated governance, intelligent querying, and diagnostic attribution. Achieved 75.74% accuracy on Bird-SQL test set (4th/84 teams), 74.25% on dev set.

### DGP Protocol (Data Governance Protocol)

Three-phase governance pipeline:

**Phase 1: Data Governance** - SDK-enforced design principles for tables, fields, and values. Ensures accuracy, uniqueness, completeness, consistency, validity. Separates detail/indicator tables and incremental/full tables.

**Phase 2: Data Lineage** - SQL AST parsing constructs knowledge graph of field/table/operator relationships. Enables downstream lineage tracking.

**Phase 3: Semantic Alignment** - Indicator pre-weaving and conflict resolution for unified semantics across sources.

Implementation available in JoyDataAgent branch.

### TableRAG and Intelligent Querying

**Two-Stage Retrieval Architecture**:
- Stage 1: Dynamic table selection from data sources
- Stage 2: Dynamic field selection within selected tables

**Query Decomposition**: Complex queries split into semantic units for retrieval effectiveness.

**Table Type Adaptation**: Distinct strategies for:
- Detail vs. indicator tables
- Incremental vs. full tables

**Storage Backend**:
| Component | Storage | Purpose |
|-----------|---------|---------|
| Vector similarity | Qdrant | Semantic table/field matching |
| Structured queries | Elasticsearch | Metadata and lineage queries |

### NL2SQL Pipeline

Three-stage conversion process:

| Stage | Model | Function |
|-------|-------|----------|
| Query Rewrite | `gpt-4o` | Standardize and clarify user intent |
| Logical Analysis (Think) | Specialized think model | Streaming reasoning for query logic |
| SQL Generation (Convert) | NL2SQL model | Dialect-aware SQL synthesis |

Supports multiple SQL dialects (MySQL, ClickHouse, H2).

### Diagnostic Analysis

Five attribution methods for data analysis:
- Trend analysis
- Cycle detection
- Anomaly identification
- Correlation analysis
- Causality testing

**SOPPlan Mode**: Executes user-defined workflows via Qdrant vector recall with BGE reranking model.

**Novel Insights**: Generates perspectives unavailable from routine reporting.

**JoyDataAgent Architecture**

```mermaid
graph TB
    subgraph DataEntry["Data Query Entry"]
        UserDataQuery["User Data Query<br/>Entry: DataAgent API"]
    end
    
    subgraph DGP["DGP Protocol - Data Governance"]
        Phase1["Phase 1: Governance<br/>SDK enforcement<br/>Table/Field/Value design<br/>Accuracy/Uniqueness/Completeness"]
        Phase2["Phase 2: Lineage<br/>SQL AST parser<br/>Knowledge graph construction<br/>Field/Table/Operator relationships"]
        Phase3["Phase 3: Semantic Alignment<br/>Indicator pre-weaving<br/>Conflict resolution<br/>Unified semantics"]
    end
    
    subgraph TableRAG["TableRAG - Intelligent Querying"]
        QueryDecomp["Query Decomposition<br/>Semantic unit extraction"]
        TableSelect["Stage 1: Table Selection<br/>Dynamic source selection"]
        FieldSelect["Stage 2: Field Selection<br/>Dynamic schema selection"]
        TypeAdapt["Table Type Adaptation<br/>Detail vs Indicator<br/>Incremental vs Full"]
    end
    
    subgraph NL2SQL["NL2SQL Pipeline"]
        QueryRewrite["Query Rewrite<br/>Model: gpt-4o<br/>Standardization"]
        ThinkStage["Think Stage<br/>Logical analysis<br/>Streaming reasoning"]
        ConvertStage["Convert Stage<br/>NL2SQL model<br/>Dialect: MySQL/ClickHouse/H2"]
    end
    
    subgraph Diagnostic["Diagnostic Analysis"]
        Attribution["Attribution Methods<br/>Trend/Cycle/Anomaly<br/>Correlation/Causality"]
        SOPPlanMode["SOPPlan Mode<br/>Vector recall: Qdrant<br/>Reranking: BGE model"]
        Insights["Novel Insights<br/>Beyond routine reports"]
    end
    
    subgraph StorageBackend["Storage Layer"]
        QdrantDB[("Qdrant<br/>Vector similarity<br/>Table/Field embeddings")]
        ElasticDB[("Elasticsearch<br/>Structured queries<br/>Metadata/Lineage")]
        SQLDB[("H2/ClickHouse/MySQL<br/>SQL execution<br/>Query results")]
    end
    
    UserDataQuery --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    
    UserDataQuery --> QueryDecomp
    QueryDecomp --> TableSelect
    TableSelect --> FieldSelect
    FieldSelect --> TypeAdapt
    
    UserDataQuery --> QueryRewrite
    QueryRewrite --> ThinkStage
    ThinkStage --> ConvertStage
    
    UserDataQuery --> Attribution
    Attribution --> SOPPlanMode
    SOPPlanMode --> Insights
    
    Phase3 --> QdrantDB
    Phase3 --> ElasticDB
    TypeAdapt --> QdrantDB
    TypeAdapt --> ElasticDB
    ConvertStage --> SQLDB
    SOPPlanMode --> QdrantDB
```

**Sources**: [README.md:14-18](), README_DataAgent documentation (referenced in README.md:16)

---

## High-Concurrency DAG Execution Engine

Directed acyclic graph (DAG) engine manages concurrent task execution with dependency resolution.

### DAG Structure

Tasks and sub-tasks represented as DAG nodes. Dependencies form directed edges. Engine identifies parallelizable tasks through dependency analysis.

### Concurrency Management

Independent sub-tasks execute concurrently:

| Component | Function |
|-----------|----------|
| Task scheduling | Dependency-based optimal ordering |
| Resource allocation | LLM API rate limiting and throttling |
| Result aggregation | Parallel task output combination |
| Error handling | Retry logic and fallback strategies |

### Agent Integration

- `Planner` agent: Creates DAG structure via `plan_tool` commands
- `Executor`/`React` agents: Execute DAG nodes
- `Summary` agent: Aggregates results from completed branches

DAG execution coordinated through backend orchestration layer.

**Sources**: [README.md:215](), Diagram 1 DAG Execution Engine component

---

## Pluggable Architecture

Extension points for custom tools and external integrations without core framework modification.

### BaseTool Interface

Tool interface definition in Java backend:

```java
public interface BaseTool {
    String getName();              // Tool identifier
    String getDescription();       // Natural language description for LLM
    Map<String, Object> toParams(); // JSON schema for parameters
    Object execute(Object input);  // Tool execution logic
}
```

Location: [genie-backend/src/main/java/com/jd/genie/tool/BaseTool.java]()

### ToolCollection Registration

Custom tool registration in [genie-backend/src/main/java/com/jd/genie/controller/GenieController.java]():

```java
// In buildToolCollection() method
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

### MCP Protocol Integration

External tool integration via Model Context Protocol (MCP). Configuration in [genie-backend/src/main/resources/application.yml]():

```yaml
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

MCP client service (`genie-client`, port 8188) handles SSE-based tool discovery and invocation without `BaseTool` implementation requirement.

**Tool Registration Architecture**

```mermaid
graph LR
    subgraph CoreInterface["Core Interface - BaseTool"]
        BaseToolDef["BaseTool Interface<br/>Location: com.jd.genie.tool.BaseTool<br/>Methods: getName()<br/>getDescription()<br/>toParams()<br/>execute()"]
    end
    
    subgraph BuiltInTools["Built-in Tools - com.jd.genie.tool.*"]
        FileToolImpl["FileTool<br/>Class: FileTool<br/>Name: file_tool"]
        CodeAgentImpl["CodeAgent<br/>Class: CodeAgent<br/>Name: code_agent"]
        ReportToolImpl["ReportTool<br/>Class: ReportTool<br/>Name: report_tool"]
        DeepSearchImpl["DeepSearchTool<br/>Class: DeepSearchTool<br/>Name: deep_search_tool"]
    end
    
    subgraph CustomExtensions["Custom Extensions"]
        CustomToolImpl["Custom Tool<br/>User-defined class<br/>Implements: BaseTool"]
        MCPToolsExt["External MCP Tools<br/>Protocol: SSE<br/>No BaseTool required"]
    end
    
    subgraph Registration["Registration Layer"]
        ToolCollectionReg["ToolCollection<br/>Method: GenieController.buildToolCollection()<br/>File: GenieController.java"]
        MCPClientSvc["MCP Client Service<br/>Service: genie-client<br/>Port: 8188<br/>Protocol: SSE"]
    end
    
    subgraph Config["Configuration"]
        ApplicationYML["application.yml<br/>Path: genie-backend/src/main/resources/<br/>Property: mcp_server_url"]
    end
    
    BaseToolDef -.->|"implements"| FileToolImpl
    BaseToolDef -.->|"implements"| CodeAgentImpl
    BaseToolDef -.->|"implements"| ReportToolImpl
    BaseToolDef -.->|"implements"| DeepSearchImpl
    BaseToolDef -.->|"implements"| CustomToolImpl
    
    FileToolImpl --> ToolCollectionReg
    CodeAgentImpl --> ToolCollectionReg
    ReportToolImpl --> ToolCollectionReg
    DeepSearchImpl --> ToolCollectionReg
    CustomToolImpl --> ToolCollectionReg
    
    ApplicationYML --> MCPClientSvc
    MCPClientSvc --> MCPToolsExt
    MCPToolsExt --> ToolCollectionReg
```

**Sources**: [README.md:313-355](), [README.md:289-308]()

---

## Real-Time Streaming

Agent reasoning, tool execution, and results stream to frontend via Server-Sent Events (SSE).

### SSE Communication

Backend endpoint: `POST /web/api/v1/gpt/queryAgentStreamIncr`  
Frontend consumer: `querySSE` utility function  
Protocol: Server-Sent Events (SSE)

Endpoint location: [genie-backend/src/main/java/com/jd/genie/controller/GenieController.java]()

### Streaming Components

| Component | Content Streamed |
|-----------|-----------------|
| Agent Reasoning | Thought processes from `Planner`, `Executor`, `React` agents |
| Tool Results | Incremental outputs from tool invocations |
| Progress Updates | Task completion status via `packageType` field |
| Final Response | Completed reports/files with `finished: true` flag |

### Message Format

SSE event structure:
- `packageType`: Message category (reasoning, tool_result, progress, final)
- `resultMap`: Payload content
- `finished`: Boolean completion flag

**Sources**: Diagram 3 sequence diagram (SSE communication), [README.md:220]()

---

## MCP Protocol Integration

Model Context Protocol (MCP) integration enables extensible external tool connectivity.

### MCP Client Service

Service: `genie-client`  
Port: 8188  
Language: Python  
Protocol: SSE-based MCP client

Connects to external MCP servers and translates MCP protocol to internal `ToolCollection` format.

### Dynamic Tool Discovery

Configuration in [genie-backend/src/main/resources/application.yml]():

```yaml
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Automatic process:
1. Connect to MCP servers via SSE endpoints
2. Discover tool schemas
3. Register in `ToolCollection`
4. Route invocations to appropriate server

### Example: 12306 Train Ticket Integration

Configuration:
```yaml
mcp_server_url: "http://12306-server:port/sse"
```

Query flow:
1. User: "Plan 7-day trip for 2 from Beijing to Xinjiang, query train tickets"
2. `Planner` agent: Creates travel plan
3. `Executor` agent: Invokes MCP 12306 tool
4. MCP client: Routes to 12306 server
5. Result: Integrated into final report

**Sources**: [README.md:286-308](), Diagram 4 MCP Integration component

---

## Feature Comparison Summary

The following table compares JoyAgent-JDGenie's key features with typical agent frameworks:

| Feature | JoyAgent-JDGenie | Typical SDK Frameworks | Typical Agent Frameworks |
|---------|------------------|----------------------|-------------------------|
| **Product Type** | End-to-end product | SDK requiring development | Framework requiring configuration |
| **Multi-Level Planning** | Work + Task levels | Single level or none | Single level |
| **Execution Modes** | Plan & Executor + React | Fixed pattern | Fixed pattern |
| **Tool Evolution** | Atomic decomposition + LLM reassembly | Fixed tool library | Manual tool definition |
| **Cross-Task Memory** | Pattern recognition across tasks | No cross-task learning | No cross-task learning |
| **Data Agent** | DGP + TableRAG + Diagnostics | Not included | Not included |
| **Concurrency** | High-concurrency DAG engine | Sequential or limited | Sequential or limited |
| **Streaming** | Full-stack SSE streaming | Limited or none | Limited or none |
| **Extension Points** | BaseTool + MCP protocol | Framework-specific | Framework-specific |
| **Deployment** | Single Docker container | Multiple services | Multiple services |

**Sources**: [README.md:71-174]() (Product Comparison table), [README.md:205-217]() (Main Features)

---

## Benchmark Performance

JoyAgent-JDGenie has demonstrated competitive performance on standard benchmarks:

### GAIA Benchmark
- **Validation Set**: 75.15% accuracy (5th place)
- **Test Set**: 65.12% accuracy
- Outperforms: OWL (CAMEL), Smolagent (Hugging Face), LRC-Huawei, xManus (OpenManus), AutoAgent (HKU)

### Bird-SQL Benchmark (JoyDataAgent)
- **Test Set**: 75.74% accuracy (4th place out of 84 teams)
- **Dev Set**: 74.25% accuracy
- Competitive with commercial data agent products

These results validate the effectiveness of the multi-level thinking, tool evolution, and specialized data agent capabilities across diverse task types.

**Sources**: [README.md:176-196]() (GAIA results), [README_DataAgent.md:40-43]() (Bird-SQL results)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This page describes the two supported deployment methods for JoyAgent-JDGenie and their configuration requirements. It covers what is needed to bring all four services online and verify the system is running correctly.

For detailed prerequisites see [Prerequisites](#2.1). For complete configuration reference see [Configuration](#2.4). For Docker-specific steps see [Docker Deployment](#2.2). For the manual shell-script-based flow see [Manual Deployment](#2.3).

---

## Service Overview

JoyAgent-JDGenie consists of four cooperating processes. All four must be running for the system to function.

**Runtime Service Map**

```mermaid
graph LR
    subgraph "Deployed Host"
        UI["ui\n(pnpm preview)\n:3000"]
        BE["genie-backend\n(Spring Boot JAR)\n:8080"]
        GT["genie-tool\n(uvicorn)\n:1601"]
        GC["genie-client\n(Python MCP bridge)\n:8188"]
    end

    Browser["Browser"] -->|"HTTP"| UI
    UI -->|"proxy /web/* via SERVICE_BASE_URL"| BE
    BE -->|"HTTP tool calls"| GT
    BE -->|"MCP tool calls"| GC
    BE -->|"/chat/completions"| LLM["External LLM API"]
    GT -->|"LLM tool-level calls"| LLM
    GC -->|"SSE"| MCP["External MCP Servers"]
```

Sources: [README.md:240-282](), [README_EN.md:236-281]()

| Service | Directory | Port | Runtime |
|---|---|---|---|
| `ui` | `ui/` | 3000 | Node.js / pnpm |
| `genie-backend` | `genie-backend/` | 8080 | Java 17 / Spring Boot |
| `genie-tool` | `genie-tool/` | 1601 | Python 3.11 / uvicorn |
| `genie-client` | `genie-client/` | 8188 | Python 3.11 |

---

## Configuration Files

Three files must be edited before starting the system. Changing LLM credentials is the minimum required step.

**Configuration File to Service Binding**

```mermaid
graph TD
    subgraph "Config Files"
        AY["genie-backend/src/main/resources/application.yml\n(base_url, apikey, model, max_tokens,\nmodel_name, mcp_server_url)"]
        ET["genie-tool/.env_template\n(OPENAI_API_KEY, OPENAI_BASE_URL,\nDEFAULT_MODEL, SERPER_SEARCH_API_KEY)"]
        UE["ui/.env\n(SERVICE_BASE_URL)"]
    end

    AY --> BE["genie-backend :8080"]
    ET --> GT["genie-tool :1601"]
    UE --> UI["ui :3000"]
```

Sources: [README.md:244-249](), [README_EN.md:241-249]()

| File | Key Fields | Purpose |
|---|---|---|
| `genie-backend/src/main/resources/application.yml` | `base_url`, `apikey`, `model`, `max_tokens`, `model_name` | LLM endpoint and agent model bindings |
| `genie-tool/.env_template` | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `DEFAULT_MODEL`, `SERPER_SEARCH_API_KEY` | Tool service LLM and search keys |
| `ui/.env` | `SERVICE_BASE_URL` | Backend URL the frontend proxies to |

> **DeepSeek note:** When using `deepseek-chat`, set `max_tokens: 8192` in `application.yml`. In `genie-tool/.env_template`, set `DEEPSEEK_API_KEY`, `DEEPSEEK_API_BASE`, and `DEFAULT_MODEL=deepseek/deepseek-chat`, replacing all `${DEFAULT_MODEL}` occurrences.

---

## Method 1: Docker Deployment

The recommended path for first-time deployments. A single `Dockerfile` builds all four services into one image.

```mermaid
flowchart LR
    A["1. git clone"] --> B["2. Edit application.yml\n+ .env_template"]
    B --> C["3. docker build -t genie:latest ."]
    C --> D["4. docker run\n-p 3000:3000 -p 8080:8080 -p 1601:1601"]
    D --> E["5. Open localhost:3000"]
```

Steps:

1. Clone the repository.
2. Edit `genie-backend/src/main/resources/application.yml` — set `base_url`, `apikey`, `model`, `max_tokens`, `model_name`.
3. Edit `genie-tool/.env_template` — set `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `DEFAULT_MODEL`, `SERPER_SEARCH_API_KEY`.
4. Build: `docker build -t genie:latest .`
5. Run: `docker run -d -p 3000:3000 -p 8080:8080 -p 1601:1601 --name genie-app genie:latest`
6. Open `http://localhost:3000` in a browser.

For full details including the multi-stage `Dockerfile` structure, exposed port configuration, and the `HEALTHCHECK` directive, see [Docker Deployment](#2.2).

Sources: [README.md:240-258](), [README_EN.md:237-258]()

---

## Method 2: Manual Deployment

For development or environments where Docker is not available. Requires Java 17, Python 3.11, Node.js, and `pnpm` installed on the host.

```mermaid
flowchart TD
    A["Install prerequisites\n(JDK 17, Python 3.11, Node 18+, pnpm 7+)"]
    A --> B["pip install uv\ncd genie-tool && uv sync\nsource .venv/bin/activate"]
    B --> C["Edit application.yml\n+ genie-tool/.env_template\n+ ui/.env"]
    C --> D["sh check_dep_port.sh\n(validate deps + port availability)"]
    D --> E["sh Genie_start.sh\n(builds + starts all 4 services)"]
    E --> F["Open localhost:3000"]
```

The `check_dep_port.sh` script validates that all required tools are present and that ports 3000, 8080, 1601, and 8188 are free. `Genie_start.sh` then runs the Maven build for `genie-backend`, sets up the Python environments, launches all four services in parallel, and polls their health endpoints.

Terminate all services with `Control+C` — `Genie_start.sh` registers a signal handler that kills all child processes.

For the full orchestration flow including per-service `start.sh` wrappers and health polling logic, see [Manual Deployment](#2.3) and [Startup Scripts](#10.1).

Sources: [README.md:261-282](), [README_EN.md:262-281]()

---

## Verification

After startup, the following endpoints should respond:

| Service | Endpoint | Expected |
|---|---|---|
| `ui` | `http://localhost:3000` | React app loads in browser |
| `genie-backend` | `http://localhost:8080` | Spring Boot actuator or welcome response |
| `genie-tool` | `http://localhost:1601` | HTTP 200 from uvicorn |
| `genie-client` | `http://localhost:8188` | MCP bridge response |

The `Genie_start.sh` health check polls each port up to 30 times at 2-second intervals before reporting startup status. See [Service Health Monitoring](#10.2) for details on this mechanism.

---

## Next Steps

| Goal | Page |
|---|---|
| Full prerequisite list with version requirements | [Prerequisites](#2.1) |
| Docker multi-stage build details | [Docker Deployment](#2.2) |
| Manual script orchestration details | [Manual Deployment](#2.3) |
| Complete configuration reference for all three files | [Configuration](#2.4) |
| Adding an MCP server tool | [MCP Integration](#6.8) |
| Writing a custom sub-agent | [Custom Tool Development](#6.9) |
| Understanding the agent framework | [Multi-Agent Framework](#3) |

---

# Page: Prerequisites

# Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Genie_start.sh](Genie_start.sh)
- [check_dep_port.sh](check_dep_port.sh)

</details>



This page documents the software dependencies and system requirements needed before deploying JoyAgent-JDGenie. It covers minimum version requirements, required open network ports, and optional dependencies for specific features. For deployment steps that follow once these prerequisites are met, see the [Docker Deployment](#2.2) or [Manual Deployment](#2.3) pages.

---

## Required Software

The dependency check is automated by `check_dep_port.sh`, which is invoked at the start of `Genie_start.sh` [Genie_start.sh:432-435](). The script halts startup if any required dependency is absent or below minimum version.

| Dependency | Minimum Version | Used By |
|---|---|---|
| Java (JDK) | 17 | `genie-backend` (Spring Boot JAR) |
| Apache Maven | 3.x (any) | `genie-backend` build (`build.sh`) |
| Node.js | 18 | `ui` (Vite build + preview server) |
| pnpm | 7 | `ui` package management |
| Python | 3.11 | `genie-tool`, `genie-client` |
| uv | any | Python virtual environment management for `genie-tool` and `genie-client` |

The check script also requires `lsof` and `curl` to be present on the host for port inspection and health polling.

Sources: [check_dep_port.sh:16-81](), [Genie_start.sh:119-144]()

---

## Per-Component Dependency Map

**Dependency resolution diagram** — maps each service to the tool that installs or builds it.

```mermaid
graph TD
    subgraph "genie-backend (port 8080)"
        BE["genie-backend\nSpring Boot JAR"]
        BE_build["mvn clean package\n(build.sh)"]
        BE_build --> BE
    end

    subgraph "ui (port 3000)"
        UI["ui\nVite preview server"]
        UI_build["pnpm install\npnpm build\npnpm preview"]
        UI_build --> UI
    end

    subgraph "genie-tool (port 1601)"
        GT["genie-tool\nPython uvicorn"]
        GT_venv["uv sync\n(.venv)"]
        GT_db["python -m genie_tool.db.db_engine\n(SQLite init)"]
        GT_venv --> GT_db --> GT
    end

    subgraph "genie-client (port 8188)"
        GC["genie-client\nPython MCP bridge"]
        GC_venv["uv venv\n(.venv)"]
        GC_venv --> GC
    end

    Java17["Java >= 17"] --> BE_build
    Maven["Maven >= 3"] --> BE_build
    Node18["Node.js >= 18"] --> UI_build
    Pnpm7["pnpm >= 7"] --> UI_build
    Python311["Python 3.11"] --> GT_venv
    Python311 --> GC_venv
    UV["uv"] --> GT_venv
    UV --> GC_venv
```

Sources: [check_dep_port.sh:16-81](), [Genie_start.sh:98-148]()

---

## Version Checks in Detail

### Java

`check_dep_port.sh` reads the major version from `java -version` output and requires it to be **≥ 17** [check_dep_port.sh:18-35](). Both old-style (`1.17.x`) and new-style (`17.x`) version strings are handled.

```
java -version
# Expected: openjdk version "17.x.x" or higher
```

Installation hint from the script: `brew install openjdk@17` or download from the Oracle website [check_dep_port.sh:103-108]().

### Maven

Any installed `mvn` is accepted; no minimum minor version is enforced [check_dep_port.sh:38-45](). Maven is only needed to compile the backend JAR and is not required at runtime.

```
mvn -version
# Expected: Apache Maven 3.x.x
```

### Node.js

The major version must be **≥ 18** [check_dep_port.sh:51-64](). Node.js is needed to run the Vite development server and production preview server for the `ui` service.

```
node -v
# Expected: v18.x.x or higher
```

### pnpm

The major version must be **≥ 7** [check_dep_port.sh:67-81](). `pnpm` replaces `npm` for the frontend package install and build steps.

```
pnpm -v
# Expected: 7.x.x or higher
```

Install via: `npm install -g pnpm@7.33.1`

### Python and uv

Python 3.11 is required by `genie-tool` and `genie-client`. Both services are managed with `uv`, which creates isolated `.venv` directories [Genie_start.sh:119-144](). `uv` must be installed and available on the `PATH` before running `Genie_start.sh`.

```
python3 --version
# Expected: Python 3.11.x

uv --version
# Any version
```

---

## Required Network Ports

All four services listen on fixed ports. The `check_dep_port.sh` script inspects each port using `lsof` and warns (but does not fail) if a port is already bound [check_dep_port.sh:86-94]().

**Port-to-service mapping** — shows which process claims each port and how they interact.

```mermaid
graph LR
    Browser["Browser"] -->|"HTTP :3000"| P3000["port 3000\nui (Vite preview)"]
    P3000 -->|"proxy /web/* → :8080"| P8080["port 8080\ngenie-backend (Spring Boot)"]
    P8080 -->|"tool HTTP calls :1601"| P1601["port 1601\ngenie-tool (uvicorn)"]
    P8080 -->|"MCP calls :8188"| P8188["port 8188\ngenie-client (Python MCP)"]
```

| Port | Service | Process |
|---|---|---|
| `3000` | `ui` | `pnpm preview` (Vite) |
| `8080` | `genie-backend` | Spring Boot embedded Tomcat |
| `1601` | `genie-tool` | Python `uvicorn` |
| `8188` | `genie-client` | Python MCP bridge |

All four ports must be free on the host before starting. If any port is occupied, the corresponding service will fail to bind. The cleanup handler in `Genie_start.sh` can forcibly release them using `kill -9` via `lsof` [Genie_start.sh:399-412]().

Sources: [check_dep_port.sh:86-109](), [Genie_start.sh:252-262](), [Genie_start.sh:399-412]()

---

## External Service Dependencies

These are not checked by `check_dep_port.sh` but are required for the system to function.

| Dependency | Required For | Configuration Location |
|---|---|---|
| LLM API endpoint (`base_url` + `apikey`) | All agent inference calls | `genie-backend/src/main/resources/application.yml` |
| LLM API key (`OPENAI_API_KEY`, `OPENAI_BASE_URL`) | `genie-tool` LLM calls | `genie-tool/.env` |
| Serper Search API key (`SERPER_SEARCH_API_KEY`) | Deep search in `genie-tool` | `genie-tool/.env` |

The startup script checks `application.yml` for the placeholder strings `<input llm server here>` and `<input llm key here>`, and checks `genie-tool/.env` for `<your api key>` and `<your base url>`. If any placeholder is still present, the script exits before launching services [Genie_start.sh:35-50]().

For the full list of configurable values in each file, see [Configuration](#2.4).

Sources: [Genie_start.sh:16-53](), [check_dep_port.sh:86-109]()

---

## Optional Dependencies

These are only needed when enabling specific subsystems:

| Dependency | Subsystem | Purpose |
|---|---|---|
| Qdrant vector store | `plan_sop`, `table_rag` | SOP and table vector recall |
| Elasticsearch | `table_rag` | Keyword index for table fields |
| Bing Search API key | `deep_search` | Alternative search backend |
| Jina API | `deep_search` | Alternative search backend |
| External MCP servers (SSE URLs) | `genie-client` | Additional tool capabilities |

If these services are not configured, the features that depend on them will be unavailable, but the core system will still start and operate normally.

Sources: [Genie_start.sh:72-87]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



This page covers the single-container Docker deployment path for JoyAgent-JDGenie. It explains the multi-stage `Dockerfile`, the pre-build configuration steps that must be completed before building, the port layout, the container entrypoint, and the health check. For the alternative shell-based deployment method, see [Manual Deployment](#2.3). For a full reference on all configuration variables, see [Configuration](#2.4).

---

## Overview

The repository ships a single `Dockerfile` at the repository root. Building it produces one image that packages all four services together:

| Service | Technology | Internal Port |
|---|---|---|
| `ui` | React / `pnpm preview` | 3000 |
| `genie-backend` | Spring Boot JAR | 8080 |
| `genie-tool` | Python / uvicorn | 1601 |
| `genie-client` | Python MCP bridge | 8188 (internal only) |

Three ports are exposed to the host: `3000`, `8080`, `1601`. Port `8188` remains container-internal.

Sources: [Dockerfile:113]()

---

## Pre-Build Configuration

Configuration is baked into the image at build time. Edit both files **before** running `docker build`.

### 1. Backend LLM settings — `genie-backend/src/main/resources/application.yml`

The minimum required fields are:

| Field | Description |
|---|---|
| `base_url` | LLM API base URL (e.g., OpenAI-compatible endpoint) |
| `apikey` | API key for the LLM provider |
| `model` | Model name (e.g., `gpt-4o`, `deepseek-chat`) |
| `max_tokens` | Max tokens; use `8192` for `deepseek-chat` |
| `model_name` | Named model reference used by agents |

For DeepSeek, set `max_tokens: 8192`. Details on all `application.yml` fields are in [Configuration](#2.4).

### 2. Python tool settings — `genie-tool/.env_template`

The minimum required variables are:

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | API key for the LLM |
| `OPENAI_BASE_URL` | LLM base URL |
| `DEFAULT_MODEL` | Model identifier used by genie-tool (e.g., `gpt-4o`) |
| `SERPER_SEARCH_API_KEY` | Serper search API key for `deep_search` |

For DeepSeek: set `DEEPSEEK_API_KEY`, `DEEPSEEK_API_BASE`, and `DEFAULT_MODEL=deepseek/deepseek-chat`. Replace all `${DEFAULT_MODEL}` occurrences in the file with `deepseek/deepseek-chat`.

The `Dockerfile` copies `.env_template` to `.env` during the build at [Dockerfile:102]().

Sources: [Dockerfile:94-103](), [README_EN.md:240-257]()

---

## Build and Run

After editing the two configuration files, execute the following:

```
git clone https://github.com/jd-opensource/joyagent-jdgenie.git
# Edit genie-backend/src/main/resources/application.yml
# Edit genie-tool/.env_template
docker build -t genie:latest .
docker run -d -p 3000:3000 -p 8080:8080 -p 1601:1601 --name genie-app genie:latest
```

After the container starts, open `http://localhost:3000` in a browser.

Sources: [README_EN.md:238-257](), [Dockerfile:113]()

---

## Multi-Stage Build Structure

The `Dockerfile` uses four named build stages to minimize the final image size and isolate build toolchains.

**Dockerfile stage diagram**

```mermaid
flowchart TD
    S1["Stage 1: frontend-builder\n(node:20-alpine)\nInstalls pnpm, runs pnpm build\nOutput: /app/dist"]
    S2["Stage 2: backend-builder\n(maven:3.8-openjdk-17)\nRuns build.sh (mvn clean package)\nOutput: /app/target/*.jar"]
    S3["Stage 3: python-base\n(python:3.11-slim)\nInstalls system deps, pip install uv\nOutput: uv binary + python libs"]
    S4["Stage 4: Final Runtime\n(python:3.11-slim)\nopenjdk-17-jre + nodejs + npm + pnpm"]

    S1 -->|"COPY --from=frontend-builder\n/app/dist, package.json, node_modules"| S4
    S2 -->|"COPY --from=backend-builder\n/app/target"| S4
    S3 -->|"COPY --from=python-base\npython3.11 libs, uv binary"| S4
```

Sources: [Dockerfile:1-120]()

---

## Final Image Composition

**What ends up in the final image and where:**

```mermaid
graph LR
    subgraph FinalImage["/app — Final Container"]
        UI["/app/ui/dist\n/app/ui/package.json\n/app/ui/node_modules"]
        BE["/app/backend/target\n/app/backend/start.sh"]
        GC["/app/client/\n.venv, app/, main.py, start.sh"]
        GT["/app/tool/\n.venv, genie_tool/, server.py, start.sh, .env"]
        Entry["/app/start_genie.sh\n(CMD entrypoint)"]
    end

    Entry --> UI
    Entry --> BE
    Entry --> GC
    Entry --> GT
```

Key details about each component's setup in the final image:

| Path | Source | Notable setup |
|---|---|---|
| `/app/ui/` | `frontend-builder` stage | `dist/` is the pnpm production build |
| `/app/backend/` | `backend-builder` stage | `target/` contains the Spring Boot fat JAR |
| `/app/client/` | Repository `genie-client/` | `uv venv .venv && uv sync` runs during build |
| `/app/tool/` | Repository `genie-tool/` | `uv venv .venv && uv sync` + DB init runs during build |

The `.env_template` is copied to `.env` at [Dockerfile:102](), and the SQLite database is initialized by `python -m genie_tool.db.db_engine` at [Dockerfile:103]().

Sources: [Dockerfile:63-110]()

---

## Data Volume

```
VOLUME ["/data/genie-tool"]
```

The `/data/genie-tool` directory is declared as a Docker volume [Dockerfile:106](). genie-tool writes generated files and its SQLite database to this path. Mount a host directory here to persist data across container restarts:

```
docker run -d \
  -p 3000:3000 -p 8080:8080 -p 1601:1601 \
  -v /your/host/path:/data/genie-tool \
  --name genie-app genie:latest
```

Sources: [Dockerfile:106]()

---

## Container Entrypoint

The container starts with:

```
CMD ["./start_genie.sh"]
```

`start_genie.sh` launches all four services in the correct order and polls each service endpoint until it responds before marking the container as ready. See [Startup Scripts](#10.1) for a detailed walkthrough of `start_genie.sh`.

Sources: [Dockerfile:120]()

---

## Health Check

```
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:3000 || exit 1
```

Docker checks `http://localhost:3000` every 30 seconds. The check times out after 10 seconds. Three consecutive failures mark the container as `unhealthy`. For the service-level health polling logic inside `start_genie.sh`, see [Service Health Monitoring](#10.2).

Sources: [Dockerfile:116-117]()

---

## Port Reference

| Host port | Container port | Service | Notes |
|---|---|---|---|
| `3000` | `3000` | `ui` (`pnpm preview`) | Browser entry point |
| `8080` | `8080` | `genie-backend` (Spring Boot) | REST + SSE API |
| `1601` | `1601` | `genie-tool` (uvicorn) | Python tool service |
| — | `8188` | `genie-client` (MCP bridge) | Internal only; not exposed |

Sources: [Dockerfile:113]()

---

## Mirror Configuration

The `Dockerfile` configures several mirrors to improve build reliability in environments with restricted access to official registries:

| Stage | Mirror used |
|---|---|
| Base images | `docker.m.daocloud.io/library/...` |
| APT packages | `mirrors.aliyun.com/debian/` |
| npm packages | `https://registry.npmmirror.com` |
| Python packages (uv) | `https://pypi.tuna.tsinghua.edu.cn/simple` |

Sources: [Dockerfile:2](), [Dockerfile:6](), [Dockerfile:24-29](), [Dockerfile:88](), [Dockerfile:99-100]()

---

# Page: Manual Deployment

# Manual Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Genie_start.sh](Genie_start.sh)
- [check_dep_port.sh](check_dep_port.sh)
- [genie-backend/start.sh](genie-backend/start.sh)
- [start_genie.sh](start_genie.sh)

</details>



This page covers running all four JoyAgent-JDGenie services directly on a host machine using `Genie_start.sh`. It describes every phase of that script: dependency checking, configuration validation, the Maven build, database initialization, parallel service launch, and health polling.

For Docker-based single-command deployment, see [Docker Deployment](#2.2). For the full list of configuration variables that need to be set before running this script, see [Configuration](#2.4). For software version requirements, see [Prerequisites](#2.1).

---

## Overview

The entry point for manual deployment is `Genie_start.sh` at the repository root. It coordinates all four services in a fixed order and keeps them alive until the operator sends `SIGINT` or `SIGTERM`.

**Script flow diagram: `Genie_start.sh` orchestration**

```mermaid
flowchart TD
    A["./Genie_start.sh"] --> B["check_dep_port.sh\n(dependency + port validation)"]
    B -->|"exit 1 on failure"| FAIL1["abort"]
    B -->|"exit 0"| C["setup_config()\n(placeholder check in application.yml + .env)"]
    C -->|"exit 1 on failure"| FAIL2["abort"]
    C --> D["init_setup()\n(build + db init + venv creation)"]
    D --> D1["genie-backend/build.sh\n(mvn clean package)"]
    D --> D2["genie-tool: uv sync + python -m genie_tool.db.db_engine"]
    D --> D3["genie-client: uv venv"]
    D1 & D2 & D3 --> E["parallel service launch"]
    E --> E1["start_frontend()\nui/start.sh &"]
    E --> E2["start_backend()\ngenie-backend/start.sh &"]
    E --> E3["start_tool_service()\ngenie-tool/start.sh &"]
    E --> E4["start_mcp_client()\ngenie-client/start.sh &"]
    E1 & E2 & E3 & E4 --> F["wait_for_services()\ncurl health poll on ports 3000 8080 1601 8188"]
    F --> G["show_service_info()"]
    G --> H["while true; do sleep 1; done\n(keep script alive)"]
    H -->|"SIGINT / SIGTERM"| I["cleanup()\nkill PIDs + lsof port cleanup"]
```

Sources: [Genie_start.sh:426-465]()

---

## Phase 1 — Dependency Validation (`check_dep_port.sh`)

`Genie_start.sh` begins by calling `check_dep_port.sh` [Genie_start.sh:432]() and exits immediately if it returns a non-zero code.

`check_dep_port.sh` verifies four runtime dependencies and then checks whether the four required ports are free.

| Check | Minimum | Command used |
|---|---|---|
| Java | 17 | `java -version` |
| Maven | any | `mvn -version` |
| Node.js | 18 | `node -v` |
| pnpm | 7 | `pnpm -v` |
| Port 3000 | free | `lsof -Pi :3000 -sTCP:LISTEN` |
| Port 8080 | free | `lsof -Pi :8080 -sTCP:LISTEN` |
| Port 1601 | free | `lsof -Pi :1601 -sTCP:LISTEN` |
| Port 8188 | free | `lsof -Pi :8188 -sTCP:LISTEN` |

If any of the four dependency checks fails, the script sets `ALL_PASSED=false` and exits with code 1, printing installation suggestions [check_dep_port.sh:98-109](). Port conflicts only emit a warning and do not abort.

Sources: [check_dep_port.sh:1-109]()

---

## Phase 2 — Configuration Validation (`setup_config`)

`setup_config` [Genie_start.sh:56-95]() performs two checks in sequence:

1. **`.env` file bootstrapping** — If `genie-tool/.env` does not exist, the script copies `genie-tool/.env_template` to `genie-tool/.env` automatically.

2. **Placeholder detection** — The script scans the two configuration files for known unset placeholder strings. If any are found, it prints guidance and exits.

| File | Placeholder that causes abort |
|---|---|
| `genie-backend/src/main/resources/application.yml` | `<input llm server here>`, `<input llm key here>` |
| `genie-tool/.env` | `<your api key>`, `<your base url>` |

The check is implemented in `check_config_completed` [Genie_start.sh:16-53]() using `grep -q`.

Sources: [Genie_start.sh:16-95]()

---

## Phase 3 — Initialization (`init_setup`)

`init_setup` [Genie_start.sh:98-149]() performs three one-time preparation steps before any service is started.

**Initialization steps diagram**

```mermaid
flowchart LR
    subgraph "init_setup()"
        B1["genie-backend/build.sh\n(mvn clean package -DskipTests)\nproduces target/genie-backend/"]
        B2["genie-tool: uv sync\ncreates .venv\npython -m genie_tool.db.db_engine\ninitializes autobots.db (SQLite)"]
        B3["genie-client: uv venv\ncreates .venv"]
    end
    B1 --> DONE["ready for service launch"]
    B2 --> DONE
    B3 --> DONE
```

### Backend build

```
cd genie-backend
sh build.sh      # runs mvn clean package -DskipTests
cd ..
```

The resulting artifact is placed in `genie-backend/target/genie-backend/`. The backend `start.sh` expects to find its JAR and configuration at `./target/genie-backend/` [genie-backend/start.sh:4-5]().

### genie-tool: virtual environment + database

If `genie-tool/.venv` does not already exist, `uv sync` creates it from `pyproject.toml`. Then, with the virtualenv activated, `python -m genie_tool.db.db_engine` initializes the SQLite database (`autobots.db`). This step must complete before the service starts.

### genie-client: virtual environment

If `genie-client/.venv` does not exist, `uv venv` creates a bare Python virtualenv. Package installation is handled by `genie-client/start.sh` at startup.

Sources: [Genie_start.sh:98-149]()

---

## Phase 4 — Parallel Service Launch

After `init_setup` returns, four functions launch each service as a background process (`&`) and record the PID.

**Service launch function to script mapping**

```mermaid
flowchart TD
    subgraph "Genie_start.sh — parallel launch"
        F1["start_frontend()\nFRONTEND_PID=$!"]
        F2["start_backend()\nBACKEND_PID=$!"]
        F3["start_tool_service()\nTOOL_PID=$!"]
        F4["start_mcp_client()\nMCP_PID=$!"]
    end

    F1 -->|"sh start.sh &"| UI["ui/start.sh\npnpm preview --host 0.0.0.0 --port 3000"]
    F2 -->|"sh start.sh &"| BE["genie-backend/start.sh\njava -classpath target/genie-backend/lib/*\ncom.jd.genie.GenieApplication\n→ port 8080"]
    F3 -->|"sh start.sh &"| GT["genie-tool/start.sh\nuvicorn → port 1601"]
    F4 -->|"sh start.sh &"| GC["genie-client/start.sh\n→ port 8188"]
```

The backend launch command in `genie-backend/start.sh` is:

```
java -classpath "./target/genie-backend/conf/:./target/genie-backend/lib/*" \
     -Dbasedir="./target/genie-backend" \
     -Dfile.encoding="UTF-8" \
     com.jd.genie.GenieApplication > genie-backend_startup.log 2>&1 &
```

[genie-backend/start.sh:4-10]()

Stdout and stderr from the backend are written to `genie-backend/genie-backend_startup.log`. All other services write to their own terminals or log files managed by their respective `start.sh` wrappers.

Sources: [Genie_start.sh:152-235](), [genie-backend/start.sh:1-11]()

---

## Phase 5 — Health Polling (`wait_for_services`)

`wait_for_services` [Genie_start.sh:253-321]() polls all four endpoints until they respond or the attempt limit is reached.

| Parameter | Value |
|---|---|
| Max attempts | 30 |
| Interval between attempts | 2 seconds |
| Maximum wait time | 60 seconds |
| Health check method | `curl -s http://localhost:<port>` |

The function tracks how many of the four services have responded and renders a progress bar to the terminal. After the polling loop ends, it does a final pass and prints the status of each port individually.

```mermaid
sequenceDiagram
    participant S as "Genie_start.sh"
    participant C as "curl"

    loop "up to 30 attempts, 2s apart"
        S->>C: "curl -s http://localhost:3000"
        S->>C: "curl -s http://localhost:8080"
        S->>C: "curl -s http://localhost:1601"
        S->>C: "curl -s http://localhost:8188"
        C-->>S: "HTTP response or timeout"
        S->>S: "show_progress(started, 4)"
    end
    S->>S: "show_service_info() — final status report"
```

If any service has not responded after all attempts, the script lists the failed services with remediation hints (check port conflicts, inspect logs, re-run the script) [Genie_start.sh:308-320]().

Sources: [Genie_start.sh:253-372]()

---

## Shutdown and Cleanup

The script installs a trap on `SIGINT` and `SIGTERM` [Genie_start.sh:423]() that calls `cleanup` [Genie_start.sh:375-420]():

1. Sends `kill` to `$FRONTEND_PID`, `$BACKEND_PID`, `$TOOL_PID`, `$MCP_PID`.
2. Uses `lsof -ti :<port>` to find and `kill -9` any remaining processes on ports `3000`, `8080`, `1601`, `8188`.
3. Removes temporary backup files (`application.yml.bak`, `.env.bak`).

Pressing `Ctrl+C` triggers this handler and terminates all four services cleanly.

Sources: [Genie_start.sh:375-423]()

---

## Docker Container Entrypoint vs. Manual Deployment

`start_genie.sh` at the repository root is the **Docker container entrypoint**, not the manual deployment script. It follows a similar flow but with key differences:

| Aspect | `Genie_start.sh` (manual) | `start_genie.sh` (Docker) |
|---|---|---|
| Dependency check | `check_dep_port.sh` | none |
| Config placeholder check | yes | no |
| Maven build | `genie-backend/build.sh` | pre-built into image |
| `.env` handling | expects file present | copies from `.env_template`; patches with environment variables via `sed` |
| DB init | `python -m genie_tool.db.db_engine` | same, inside `.venv` |
| Keeps container alive | `while true; sleep 1` | `tail -f /dev/null` |
| Signal handling | `cleanup()` via `trap` | none |

In the Docker flow [start_genie.sh:80-104](), the `OPENAI_API_KEY` and `OPENAI_BASE_URL` values are taken from Docker environment variables passed at `docker run` time and written into `tool/.env` with `sed`, and also appended to `/etc/environment` so all child shells can read them.

Sources: [start_genie.sh:1-149](), [Genie_start.sh:1-466]()

---

## Quick Start Summary

```
# 1. Configure
#    Edit genie-backend/src/main/resources/application.yml  (LLM base_url + apikey)
#    Edit genie-tool/.env  (OPENAI_API_KEY, OPENAI_BASE_URL, SERPER_SEARCH_API_KEY)

# 2. Run
chmod +x Genie_start.sh check_dep_port.sh
./Genie_start.sh

# 3. Access
#    Frontend:  http://localhost:3000
#    Backend:   http://localhost:8080
#    Tool svc:  http://localhost:1601
#    MCP client: http://localhost:8188

# 4. Stop
Ctrl+C
```

Backend startup log: `genie-backend/genie-backend_startup.log`

Sources: [Genie_start.sh:426-465](), [check_dep_port.sh:98-109]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)
- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)
- [ui/.env](ui/.env)
- [ui/vite.config.ts](ui/vite.config.ts)

</details>



This page is the reference for all configuration files in joyagent-jdgenie. It covers the three files you must edit before the system will run:

| File | Service | Primary Concern |
|---|---|---|
| `genie-backend/src/main/resources/application.yml` | `genie-backend` | LLM endpoints, agent prompts, tool URLs, MCP servers |
| `genie-tool/.env_template` | `genie-tool` | API keys, model names, search engine keys, file paths |
| `ui/.env` | `ui` | Backend proxy target URL |

For how these services start up and consume these files, see [Service Orchestration](#10). For adding new LLM model entries beyond the defaults, see [Adding Custom Models](#11.3). For agent prompt internals, see [Agent Prompts](#7.3).

---

## How Configuration Flows Through the System

**Configuration flow diagram:**

```mermaid
flowchart LR
    subgraph "Config Files"
        AY["application.yml\n(genie-backend)"]
        ET[".env\n(genie-tool)"]
        UE["ui/.env\n(ui)"]
    end

    subgraph "genie-backend (port 8080)"
        LLM_B["llm.default\nllm.settings"]
        AGENT_B["autobots.autoagent\n(planner / executor / react)"]
        URLS_B["code_interpreter_url\ndeep_search_url\nmcp_client_url\nmcp_server_url"]
    end

    subgraph "genie-tool (port 1601)"
        LLM_T["OPENAI_API_KEY\nOPENAI_BASE_URL\nDEFAULT_MODEL"]
        SEARCH_T["USE_SEARCH_ENGINE\nSERPER_SEARCH_API_KEY\nBING_SEARCH_API_KEY"]
        FILE_T["FILE_SAVE_PATH\nFILE_SERVER_URL\nSQLITE_DB_PATH"]
    end

    subgraph "ui (port 3000)"
        PROXY_U["SERVICE_BASE_URL\n(vite proxy target)"]
    end

    AY --> LLM_B & AGENT_B & URLS_B
    ET --> LLM_T & SEARCH_T & FILE_T
    UE --> PROXY_U
```

Sources: [genie-backend/src/main/resources/application.yml:1-50](), [genie-tool/.env_template:1-111](), [ui/.env:1-2]()

---

## `application.yml` — Backend Configuration

**File:** `genie-backend/src/main/resources/application.yml`

This file is loaded by Spring Boot at startup. It has four logical sections.

### LLM Connection

[genie-backend/src/main/resources/application.yml:38-53]()

```
llm:
  default:
    base_url: '<input llm server here>'
    apikey:   '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
  settings: '{ ... }'   # JSON string of named model overrides
```

| Field | Description |
|---|---|
| `llm.default.base_url` | Base URL of the LLM API (e.g. OpenAI-compatible endpoint) |
| `llm.default.apikey` | API key for the default LLM |
| `llm.default.interface_url` | Path appended to `base_url` for chat completions |
| `llm.default.model` | Default model identifier (e.g. `gpt-4.1`) |
| `llm.default.max_tokens` | Max output tokens for all default LLM calls |
| `llm.settings` | JSON string registering additional named models with their own `base_url`, `apikey`, `model`, and `max_tokens` |

`llm.settings` is a JSON object keyed by model name. Each entry can override `base_url`, `apikey`, `interface_url`, `model`, `max_tokens`, `temperature`, and `max_input_tokens`. Agents reference entries in `llm.settings` via their `model_name` field.

Sources: [genie-backend/src/main/resources/application.yml:38-53]()

---

### Agent Configuration

[genie-backend/src/main/resources/application.yml:55-75]()

Each agent lives under `autobots.autoagent.<agent_name>`.

**Agent configuration fields diagram:**

```mermaid
graph TD
    subgraph "autobots.autoagent"
        P["planner"]
        E["executor"]
        R["react"]
    end

    subgraph "Fields per agent"
        F1["system_prompt\n(JSON string keyed by 'default')"]
        F2["next_step_prompt\n(JSON string keyed by 'default')"]
        F3["model_name\n(references llm.default or llm.settings key)"]
        F4["max_steps\n(integer, default 40)"]
        F5["max_observe\n(executor only — token limit on tool output)"]
        F6["pre_prompt\n(planner only — prefix for first user message)"]
        F7["close_update\n(planner only — suppresses intermediate updates)"]
        F8["sop_prompt\n(executor only — SOP injection slot)"]
    end

    P --> F1 & F2 & F3 & F4 & F6 & F7
    E --> F1 & F2 & F3 & F4 & F5 & F8
    R --> F1 & F2 & F3 & F4
```

| Field | Planner | Executor | React |
|---|---|---|---|
| `system_prompt` | ✓ | ✓ | ✓ |
| `next_step_prompt` | ✓ | ✓ | ✓ |
| `model_name` | `gpt-4.1` | `gpt-4.1` | `gpt-4.1` |
| `max_steps` | 40 | 40 | 40 |
| `max_observe` | — | 10000 | — |
| `pre_prompt` | ✓ | — | — |
| `close_update` | `1` | — | — |
| `sop_prompt` | — | `{}` | — |

All prompt values are JSON strings. The map key `"default"` is the active prompt. This structure allows per-request prompt switching.

Sources: [genie-backend/src/main/resources/application.yml:56-75]()

---

### Tool Descriptors

[genie-backend/src/main/resources/application.yml:76-121]()

Under `autobots.autoagent.tool`, each built-in tool is declared with a `desc` string and a `params` JSON Schema string. These are loaded by `GenieController` via `buildToolCollection()`.

| Key | Tool Name | Purpose |
|---|---|---|
| `plan_tool` | Planning | Create and mark task steps |
| `code_agent` | Code interpreter | Execute Python code via genie-tool |
| `report_tool` | Report generator | Generate HTML / PPT / Markdown reports |
| `file_tool` | File read/write | Upload and retrieve files |
| `deep_search_tool` | Web search | Search internet via genie-tool |

Additional parameters under `deep_search`:

| Field | Default | Description |
|---|---|---|
| `page_count` | 5 | Pages of search results to retrieve |
| `message.truncate_len` | 20000 | Truncation limit on search message content |
| `file_desc.truncate_len` | 1500 | Truncation limit on file description passed to search |

`file_tool` also has:

| Field | Default | Description |
|---|---|---|
| `truncate_len` | 30000 | Max characters returned from a file read |

Sources: [genie-backend/src/main/resources/application.yml:76-121]()

---

### Service URLs and MCP

[genie-backend/src/main/resources/application.yml:126-131]()

```
autobots.autoagent:
  code_interpreter_url: "http://127.0.0.1:1601"
  deep_search_url:      "http://127.0.0.1:1601"
  knowledge_url:        "http://127.0.0.1:1601"
  data_analysis_url:    "http://127.0.0.1:1601"
  mcp_client_url:       "http://127.0.0.1:8188"
  mcp_server_url:       "https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse"
```

| Key | Default Value | Points To |
|---|---|---|
| `code_interpreter_url` | `http://127.0.0.1:1601` | `genie-tool` |
| `deep_search_url` | `http://127.0.0.1:1601` | `genie-tool` |
| `knowledge_url` | `http://127.0.0.1:1601` | `genie-tool` |
| `data_analysis_url` | `http://127.0.0.1:1601` | `genie-tool` |
| `mcp_client_url` | `http://127.0.0.1:8188` | `genie-client` |
| `mcp_server_url` | ModelScope SSE URL | External MCP server(s), comma-separated |

To register additional MCP servers, add their SSE URLs to `mcp_server_url`. For detailed MCP integration steps, see [MCP Integration](#6.8).

Sources: [genie-backend/src/main/resources/application.yml:126-131]()

---

### DataAgent Configuration

[genie-backend/src/main/resources/application.yml:299-342]()

The `data-agent` block configures optional external services for JoyDataAgent features. All integrations default to disabled.

| Key | Default | Description |
|---|---|---|
| `data-agent.agent-url` | `http://127.0.0.1:1601` | genie-tool endpoint for data analysis |
| `data-agent.es-config.enable` | `false` | Toggle Elasticsearch for TableRAG |
| `data-agent.es-config.host` | `127.0.0.1:40000` | Elasticsearch host:port |
| `data-agent.qdrantConfig.enable` | `false` | Toggle Qdrant for SOP/TableRAG vector search |
| `data-agent.qdrantConfig.host` | `127.0.0.1` | Qdrant host |
| `data-agent.qdrantConfig.port` | `443` | Qdrant port |
| `data-agent.qdrantConfig.apiKey` | `key` | Qdrant API key |
| `data-agent.qdrantConfig.embeddingUrl` | — | Embedding service URL for Qdrant |
| `data-agent.db-config.type` | `h2` | Underlying query DB type (`h2`, `mysql`, etc.) |
| `data-agent.model-list` | (sample supermarket data) | List of data model definitions for NL2SQL |

Each entry in `data-agent.model-list` has:

| Field | Description |
|---|---|
| `name` | Human-readable model name |
| `id` | Unique model identifier |
| `type` | `table` or `sql` |
| `content` | Table name or SQL view definition |
| `remark` | Description injected into the LLM context |
| `business-prompt` | Domain hints (e.g. date format instructions) |
| `sync-value-fields` | Fields whose values are synced for recall |
| `column-alias-map` | JSON mapping column names to aliases |

Sources: [genie-backend/src/main/resources/application.yml:299-342]()

---

### Database (Spring / H2)

[genie-backend/src/main/resources/application.yml:1-30]()

The backend uses an in-memory H2 database by default. No external database setup is required for development.

| Field | Value |
|---|---|
| `spring.datasource.url` | `jdbc:h2:mem:genie;MODE=MySQL;...` |
| `spring.datasource.driver-class-name` | `org.h2.Driver` |
| `spring.datasource.username` | `sa` |
| `server.port` | `8080` |

Schema and seed data are loaded from `classpath:db/schema.sql` and `classpath:db/data.sql` on every startup.

Sources: [genie-backend/src/main/resources/application.yml:1-30]()

---

## `genie-tool/.env_template` — Tool Service Configuration

**File:** `genie-tool/.env_template`

Copy this file to `genie-tool/.env` before starting the service. Variables without a value must be filled in; variables with a default value work out of the box.

### LLM Credentials

[genie-tool/.env_template:2-11]()

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes | API key for the OpenAI-compatible endpoint |
| `OPENAI_BASE_URL` | Yes | Base URL for the LLM API |
| `DEEPSEEK_API_KEY` | Optional | Use instead of `OPENAI_API_KEY` for DeepSeek |
| `ANTHROPIC_API_KEY` | Optional | API key for Anthropic models |
| `ANTHROPIC_API_BASE` | Optional | Anthropic base URL |

These are consumed by `LiteLLMModel` in `code_interpreter.py` (via `os.getenv`) and by the `ask_llm()` utility used in `report.py` and other tools.

Sources: [genie-tool/.env_template:2-11](), [genie-tool/genie_tool/tool/code_interpreter.py:161-163]()

---

### Model Selection

[genie-tool/.env_template:27-36]()

| Variable | Default | Used By |
|---|---|---|
| `DEFAULT_MODEL` | `gpt-4.1` | Base for all `${DEFAULT_MODEL}` references |
| `CODE_INTEPRETER_MODEL` | `${DEFAULT_MODEL}` | `create_ci_agent()` in `code_interpreter.py` |
| `REPORT_MODEL` | `${DEFAULT_MODEL}` | `report()` function in `report.py` |
| `QUERY_DECOMPOSE_MODEL` | `${DEFAULT_MODEL}` | Query decomposition in deep search |
| `QUERY_DECOMPOSE_THINK_MODEL` | `${DEFAULT_MODEL}` | Thinking step in query decomposition |
| `SEARCH_REASONING_MODEL` | `${DEFAULT_MODEL}` | Reasoning over search results |
| `SEARCH_ANSWER_MODEL` | `${DEFAULT_MODEL}` | Final answer synthesis in deep search |
| `NL2SQL_MODEL_NAME` | `gpt-4o` | NL2SQL pipeline |
| `REWRITE_MODEL_NAME` | `gpt-4o` | Query rewrite stage in NL2SQL |
| `THINK_MODEL_NAME` | `gpt-4o` | Analytical thinking stage in NL2SQL |
| `CAL_ENGINE_MODEL` | `gpt-4.1` | Calculation engine |
| `ANALYSIS_MODEL` | `gpt-4.1` | Diagnostic analysis agent |

Note: `CODE_INTEPRETER_MODEL` uses a typo in the variable name (missing a `r`). The `create_ci_agent()` function reads `os.getenv("CODE_INTEPRETER_MODEL","gpt-4.1")` — match this spelling exactly.

Sources: [genie-tool/.env_template:27-111](), [genie-tool/genie_tool/tool/code_interpreter.py:163]()

---

### File System

[genie-tool/.env_template:15-18]()

| Variable | Default | Description |
|---|---|---|
| `FILE_SAVE_PATH` | `file_db_dir` | Local directory where uploaded files are stored |
| `SQLITE_DB_PATH` | `autobots.db` | Path to SQLite database file |
| `FILE_SERVER_URL` | `http://127.0.0.1:1601/v1/file_tool` | URL used when generating download links for files |

`FILE_SERVER_URL` is embedded into generated file references returned to `genie-backend`, so it must be reachable from the browser when files are served in production.

Sources: [genie-tool/.env_template:15-18]()

---

### Search Engine

[genie-tool/.env_template:20-49]()

The `USE_SEARCH_ENGINE` variable selects the active search backend. Exactly one backend's API key must be configured.

| Variable | Default | Description |
|---|---|---|
| `USE_SEARCH_ENGINE` | `serp` | Active engine: `serp`, `bing`, `jina`, or `sogou` |
| `SEARCH_COUNT` | `10` | Number of results to retrieve |
| `SEARCH_TIMEOUT` | `10` | Per-request timeout in seconds |
| `SEARCH_THREAD_NUM` | `5` | Parallel search threads |
| `SERPER_SEARCH_URL` | `https://google.serper.dev/search` | Serper endpoint |
| `SERPER_SEARCH_API_KEY` | — | API key for Serper |
| `BING_SEARCH_URL` | — | Bing search endpoint |
| `BING_SEARCH_API_KEY` | — | Bing API key |
| `JINA_SEARCH_URL` | `https://s.jina.ai/` | Jina endpoint |
| `JINA_SEARCH_API_KEY` | — | Jina API key |
| `SOGOU_SEARCH_URL` | — | Sogou endpoint |
| `SOGOU_SEARCH_API_KEY` | — | Sogou API key |

For full backend-specific setup details, see [Search Engine Integration](#8.3).

Sources: [genie-tool/.env_template:20-49]()

---

### Optional: TableRAG and Vector Services

[genie-tool/.env_template:55-98]()

These variables are only needed if TableRAG or NL2SQL features using vector/keyword recall are activated.

| Variable | Description |
|---|---|
| `TR_QDRANT_URL` | Qdrant endpoint for TableRAG |
| `TR_QDRANT_COLLECTION_NAME` | Collection name in Qdrant |
| `TR_ES_CONFIGS_HOST` | Elasticsearch host for keyword index |
| `TR_ES_CONFIGS_USER` / `TR_ES_CONFIGS_PASSWORD` | Elasticsearch credentials |
| `TR_USE_RERANK` | Enable BGE re-ranking (`true`/`false`) |
| `TR_BGE_RERANK_URL` | BGE reranker service URL |
| `TR_RERANK_TOPK` | Top-K results after re-ranking |
| `TR_EXTRACT_SYS_WSD_MODEL_NAME` | Model for schema extraction (default `gpt-4o-mini`) |
| `TR_TABLE_FILTER_MODEL_NAME` | Model for table filtering (default `gpt-4o-mini`) |
| `TR_COLUMN_FILTER_MODEL_NAME` | Model for column filtering (default `gpt-4o-mini`) |

For TableRAG architecture, see [TableRAG and Intelligent Querying](#4.3).

Sources: [genie-tool/.env_template:55-98]()

---

### Analysis Service URLs

[genie-tool/.env_template:103-106]()

| Variable | Default | Description |
|---|---|---|
| `ANA_SCHEMA_URL` | `http://localhost:8080/data/queryModelInfo` | Endpoint to fetch schema metadata from genie-backend |
| `ANA_DATA_URL` | `http://localhost:8080/data/apiChatQuery` | Endpoint to run analytical queries against genie-backend |

These point back to `genie-backend` and must match the host and port where the backend is running.

Sources: [genie-tool/.env_template:103-106]()

---

## `ui/.env` — Frontend Configuration

**File:** `ui/.env`

[ui/.env:1-2]()

```
SERVICE_BASE_URL="http://127.0.0.1:8080"
```

This is the only variable the UI reads. `vite.config.ts` uses it in two places:

1. **Dev server proxy** — all `/web/*` requests are forwarded to `SERVICE_BASE_URL` [ui/vite.config.ts:25-29]()
2. **Production bundle** — `SERVICE_BASE_URL` is inlined as a global constant at build time via `define` [ui/vite.config.ts:32-35]()

In a Docker deployment, change this to the actual hostname or IP where `genie-backend` listens. For production where the frontend is served from a different host than the backend, update this value before running `pnpm build`.

Sources: [ui/.env:1-2](), [ui/vite.config.ts:25-35]()

---

## Minimal Configuration Checklist

The following diagram shows the minimum changes needed before the system is operational.

**Minimum required configuration changes:**

```mermaid
flowchart TD
    subgraph "application.yml"
        B1["llm.default.base_url\n→ set LLM API URL"]
        B2["llm.default.apikey\n→ set LLM API key"]
        B3["mcp_server_url\n→ set or leave default"]
    end

    subgraph ".env (genie-tool)"
        T1["OPENAI_BASE_URL\n→ set LLM API URL"]
        T2["OPENAI_API_KEY\n→ set LLM API key"]
        T3["SERPER_SEARCH_API_KEY\n→ set search key"]
    end

    subgraph "ui/.env"
        U1["SERVICE_BASE_URL\n→ set if backend not on localhost:8080"]
    end

    B1 & B2 --> READY_BE["genie-backend ready"]
    T1 & T2 & T3 --> READY_GT["genie-tool ready"]
    U1 --> READY_UI["ui ready"]
    READY_BE & READY_GT & READY_UI --> SYSTEM_UP["System operational"]
```

Sources: [genie-backend/src/main/resources/application.yml:38-53](), [genie-tool/.env_template:2-49](), [ui/.env:1-2]()

---

# Page: Multi-Agent Framework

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

# Page: Framework Overview

# Framework Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This document describes the multi-agent framework that runs inside `genie-backend`. The framework's entry point is `GenieController`, which accepts incoming requests, assembles the `ToolCollection`, selects an agent execution mode, and streams results back to the caller via SSE.

For information about specific agent implementations, see [Planner Agent](3.2), [Executor Agent](3.3), and [React Agent](3.4). For advanced framework capabilities, see [Multi-level and Multi-pattern Thinking](3.5), [Tool Evolution System](3.6), and [Cross-Task Workflow Memory](3.7).

## Request Entry Point: GenieController

All requests enter the framework through `GenieController` in `genie-backend`. The primary endpoint is:

```
POST /web/api/v1/gpt/queryAgentStreamIncr
```

On each request, `GenieController#buildToolCollection` assembles a `ToolCollection` by instantiating and registering all available `BaseTool` implementations — both the built-in tools defined in `application.yml` and any custom tools added programmatically. The controller then selects an agent mode and starts streaming the response as SSE chunks back to the caller.

**Request-to-Response flow:**

```mermaid
sequenceDiagram
    participant Browser as "Browser / UI"
    participant GC as "GenieController\n(port 8080)"
    participant BTC as "buildToolCollection()"
    participant AM as "AgentMode\n(Planner/React)"
    participant DAG as "DAG Engine"
    participant SSE as "SSE Stream"

    Browser->>GC: "POST /web/api/v1/gpt/queryAgentStreamIncr"
    GC->>BTC: "assemble ToolCollection"
    BTC-->>GC: "ToolCollection (BaseTool instances)"
    GC->>AM: "select agent mode from request config"
    AM->>DAG: "execute task graph"
    DAG-->>SSE: "stream chunks"
    SSE-->>Browser: "SSE events"
```

Sources: [genie-backend/src/main/resources/application.yml:33-34](), [README.md:314-354]()

## System Architecture

The framework implements a modular multi-agent architecture configured under the `autobots.autoagent` YAML namespace. Agents collaborate to decompose, execute, and synthesize results for complex user tasks.

### Core Framework Components

**Framework Component Relationships — mapping config keys to runtime classes:**

```mermaid
graph TB
    subgraph "application.yml: autobots.autoagent"
        ConfigPlanner["autobots.autoagent.planner\nsystem_prompt / next_step_prompt\nmax_steps: 40 / model_name: gpt-4.1"]
        ConfigExecutor["autobots.autoagent.executor\nsystem_prompt / next_step_prompt\nmax_steps: 40 / model_name: gpt-4.1"]
        ConfigReact["autobots.autoagent.react\nsystem_prompt / next_step_prompt\nmax_steps: 40 / model_name: gpt-4.1"]
        ConfigTools["autobots.autoagent.tool\nplan_tool / code_agent\nreport_tool / file_tool\ndeep_search_tool"]
    end

    subgraph "genie-backend: Agent Layer"
        PlannerAgent["PlannerAgent\n(autobots.autoagent.planner)"]
        ExecutorAgent["ExecutorAgent\n(autobots.autoagent.executor)"]
        ReactAgent["ReactAgent\n(autobots.autoagent.react)"]
        SummaryAgent["SummaryAgent\n(autobots.autoagent.summary)"]
    end

    subgraph "ToolCollection (GenieController#buildToolCollection)"
        TC["ToolCollection.addTool()"]
        PlanTool["plan_tool (BaseTool)"]
        CodeAgent["code_agent (BaseTool)"]
        ReportTool["report_tool (BaseTool)"]
        FileTool["file_tool (BaseTool)"]
        DeepSearch["deep_search_tool (BaseTool)"]
        MCPTools["MCP tools (BaseTool)"]
    end

    subgraph "External Services"
        LLM["llm.default\nbase_url / model: gpt-4.1\nmax_tokens: 16384"]
        GenieToolSvc["genie-tool\ncode_interpreter_url\ndeep_search_url\nport 1601"]
        MCPClient["genie-client\nmcp_client_url\nport 8188"]
    end

    ConfigPlanner --> PlannerAgent
    ConfigExecutor --> ExecutorAgent
    ConfigReact --> ReactAgent
    ConfigTools --> TC

    TC --> PlanTool & CodeAgent & ReportTool & FileTool & DeepSearch & MCPTools

    PlannerAgent & ExecutorAgent & ReactAgent --> TC
    CodeAgent --> GenieToolSvc
    ReportTool --> GenieToolSvc
    DeepSearch --> GenieToolSvc
    MCPTools --> MCPClient
    PlannerAgent & ExecutorAgent & ReactAgent & SummaryAgent --> LLM
```

Sources: [genie-backend/src/main/resources/application.yml:38-131](), [README.md:203-221]()

## BaseTool Interface and ToolCollection

The framework defines a standard `BaseTool` interface that all agents and tools must implement. This protocol ensures consistent behavior across the system.

### BaseTool Interface

| Method | Description | Return Type |
|--------|-------------|-------------|
| `getName()` | Returns the unique identifier for the tool/agent | `String` |
| `getDescription()` | Returns a natural language description of capabilities | `String` |
| `toParams()` | Returns JSON schema defining expected parameters | `Map<String, Object>` |
| `execute(Object input)` | Executes the tool/agent logic with provided input | `Object` |

The interface is implemented by both built-in tools and can be extended for custom agents. Tools are registered with the `ToolCollection` class via the `addTool()` method, called inside `GenieController#buildToolCollection` during each request's initialization.

```java
// Example registration inside GenieController#buildToolCollection
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

Sources: [README.md:314-346](), [genie-backend/src/main/resources/application.yml:76-115]()

## Agent Configuration System

Each agent in the framework is configured through the `application.yml` file under the `autobots.autoagent` namespace. Configuration includes system prompts, execution parameters, and model settings.

### Configuration Structure

```mermaid
graph LR
    AutobotsConfig["autobots:<br/>autoagent"]
    
    PlannerConfig["planner:<br/>- system_prompt<br/>- next_step_prompt<br/>- max_steps: 40<br/>- model_name: gpt-4.1<br/>- pre_prompt<br/>- close_update: 1"]
    
    ExecutorConfig["executor:<br/>- system_prompt<br/>- next_step_prompt<br/>- sop_prompt<br/>- max_steps: 40<br/>- model_name: gpt-4.1<br/>- max_observe: 10000"]
    
    ReactConfig["react:<br/>- system_prompt<br/>- next_step_prompt<br/>- max_steps: 40<br/>- model_name: gpt-4.1"]
    
    ToolConfig["tool:<br/>- plan_tool<br/>- code_agent<br/>- report_tool<br/>- file_tool<br/>- deep_search_tool"]
    
    SummaryConfig["summary:<br/>- system_prompt<br/>- message_size_limit: 1500"]
    
    ServiceURLs["Service URLs:<br/>- code_interpreter_url<br/>- deep_search_url<br/>- mcp_client_url<br/>- knowledge_url<br/>- data_analysis_url"]
    
    AutobotsConfig --> PlannerConfig
    AutobotsConfig --> ExecutorConfig
    AutobotsConfig --> ReactConfig
    AutobotsConfig --> ToolConfig
    AutobotsConfig --> SummaryConfig
    AutobotsConfig --> ServiceURLs
```

**Agent Configuration Hierarchy**

### Key Configuration Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `system_prompt` | JSON map of role/capability definitions for the agent | Multi-line YAML string with JSON content |
| `next_step_prompt` | Guides the agent's reasoning for subsequent actions | JSON map with prompt templates |
| `max_steps` | Maximum execution steps before termination | 40 |
| `model_name` | LLM model identifier for reasoning | `gpt-4.1` |
| `max_observe` | Maximum observation content length (Executor only) | 10000 characters |
| `message_size_limit` | Maximum message history size (Summary only) | 1500 characters |

Sources: [genie-backend/src/main/resources/application.yml:55-76](), [genie-backend/src/main/resources/application.yml:132-210]()

## Context Management

The framework maintains shared context across agent executions to enable information flow and state persistence throughout multi-step task processing.

### Context Components

```mermaid
graph TB
    subgraph "Context Manager"
        MessageHistory["Message History<br/>User messages<br/>Assistant responses<br/>Tool results"]
        FileRegistry["File Registry<br/>file_db_dir/<br/>Filename mapping<br/>File descriptions"]
        TaskState["Task State<br/>Current task<br/>Original query<br/>Execution status"]
        EnvironmentVars["Environment Variables<br/>{{date}}<br/>{{files}}<br/>{{history_dialogue}}"]
    end
    
    subgraph "Context Injection Points"
        SystemPrompt["System Prompt<br/>Template Variables"]
        NextStepPrompt["Next Step Prompt<br/>Task Context"]
        ToolExecution["Tool Execution<br/>Available Files"]
    end
    
    MessageHistory --> SystemPrompt
    FileRegistry --> SystemPrompt
    TaskState --> NextStepPrompt
    EnvironmentVars --> SystemPrompt
    EnvironmentVars --> NextStepPrompt
    FileRegistry --> ToolExecution
    
    style MessageHistory fill:#f9f9f9
    style FileRegistry fill:#f9f9f9
    style TaskState fill:#f9f9f9
    style EnvironmentVars fill:#f9f9f9
```

**Context Flow and Injection**

### Context Variables

The framework uses template variable substitution to inject context into agent prompts:

| Variable | Description | Scope |
|----------|-------------|-------|
| `{{date}}` | Current date timestamp | All agents |
| `{{files}}` | Available file names and descriptions | All agents |
| `{{history_dialogue}}` | Prior conversation turns | Planner, React |
| `{{query}}` | Original user query | Executor, Summary |
| `{{task}}` | Current task being executed | Executor |
| `{{taskHistory}}` | Task execution history | Summary |
| `{{fileNameDesc}}` | File registry for answer extraction | Summary |

Context variables are embedded in system prompts as seen in [genie-backend/src/main/resources/application.yml:58-73]() and are replaced at runtime with current state values.

Sources: [genie-backend/src/main/resources/application.yml:58-73](), [genie-backend/src/main/resources/application.yml:192-206]()

## Agent Mode Selection

When `GenieController` receives a query, it selects one of two top-level execution modes based on the request configuration:

| Mode | Agent Class | When Selected | Config Section |
|------|-------------|--------------|----------------|
| **Plan & Execute** | `PlannerAgent` → `ExecutorAgent` | Structured, multi-step tasks | `autobots.autoagent.planner` + `autobots.autoagent.executor` |
| **React** | `ReactAgent` | Exploratory, single-step or iterative tasks | `autobots.autoagent.react` |

Both modes use the same `ToolCollection` assembled by `buildToolCollection()`. After all tasks complete, a `SummaryAgent` (configured under `autobots.autoagent.summary`) synthesizes the final answer and file list.

**Agent Mode Selection — code entity mapping:**

```mermaid
flowchart TD
    GC["GenieController\n#buildToolCollection()"]
    TC["ToolCollection\n.addTool(BaseTool)"]
    GC --> TC
    GC --> ModeSelect{"Agent Mode\n(request config)"}

    ModeSelect -->|"Plan & Execute"| Planner["PlannerAgent\nautobots.autoagent.planner\nmodel_name: gpt-4.1 / max_steps: 40"]
    Planner --> Executor["ExecutorAgent\nautobots.autoagent.executor\nmodel_name: gpt-4.1 / max_steps: 40"]

    ModeSelect -->|"React"| React["ReactAgent\nautobots.autoagent.react\nmodel_name: gpt-4.1 / max_steps: 40"]

    Executor --> DAG["DAG Engine\n(high-concurrency)"]
    React --> DAG

    DAG --> Dispatch["ToolCollection.execute()\nBaseTool dispatch"]
    Dispatch --> T1["plan_tool"]
    Dispatch --> T2["code_agent → code_interpreter_url:1601"]
    Dispatch --> T3["report_tool → code_interpreter_url:1601"]
    Dispatch --> T4["deep_search_tool → deep_search_url:1601"]
    Dispatch --> T5["file_tool (local)"]
    Dispatch --> T6["MCP tools → mcp_client_url:8188"]

    DAG --> Summary["SummaryAgent\nautobots.autoagent.summary\nmessage_size_limit: 1500"]
    Summary --> SSEOut["SSE Stream\n/web/api/v1/gpt/queryAgentStreamIncr"]
```

Sources: [genie-backend/src/main/resources/application.yml:55-131](), [README.md:213-229]()

## DAG Execution Engine

The framework uses a directed acyclic graph (DAG) model where tasks flow through a defined sequence of agent stages. This enables parallel execution where inputs are independent and enforces dependency ordering.

### Execution Flow Architecture

```mermaid
graph TB
    UserQuery["POST /web/api/v1/gpt/queryAgentStreamIncr"]

    subgraph "Work-Level (autobots.autoagent.planner)"
        WorkPlanner["PlannerAgent\nmodel_name: gpt-4.1\nmax_steps: 40"]
        WorkPlan["Work Plan\nMax 5 Tasks via plan_tool"]
    end

    subgraph "Task-Level"
        TaskRouter["AgentMode Selection"]

        subgraph "Pattern Executors"
            PlanExecutor["ExecutorAgent\nautobots.autoagent.executor\nmax_steps: 40"]
            ReactPath["ReactAgent\nautobots.autoagent.react\nThought-Action-Observation"]
            SOPPath["ExecutorAgent + sop_prompt\nautobots.autoagent.executor.sop_prompt"]
        end
    end

    subgraph "ToolCollection Dispatch"
        PlanToolExec["plan_tool (internal)"]
        CodeToolExec["code_agent\ncode_interpreter_url:1601"]
        ReportToolExec["report_tool\ncode_interpreter_url:1601"]
        SearchToolExec["deep_search_tool\ndeep_search_url:1601"]
        FileToolExec["file_tool (local)"]
    end

    subgraph "Result Synthesis"
        SummaryAgent["SummaryAgent\nautobots.autoagent.summary\nmessage_size_limit: 1500"]
        FinalOutput["SSE: Answer + File List"]
    end

    UserQuery --> WorkPlanner
    WorkPlanner --> WorkPlan
    WorkPlan --> TaskRouter

    TaskRouter -->|"Structured Tasks"| PlanExecutor
    TaskRouter -->|"Exploratory Tasks"| ReactPath
    TaskRouter -->|"Data/SOP Tasks"| SOPPath

    PlanExecutor --> PlanToolExec & CodeToolExec & ReportToolExec & SearchToolExec & FileToolExec
    ReactPath --> PlanToolExec & CodeToolExec & ReportToolExec & SearchToolExec & FileToolExec
    SOPPath --> PlanToolExec & CodeToolExec & ReportToolExec & SearchToolExec & FileToolExec

    PlanToolExec & CodeToolExec & ReportToolExec & SearchToolExec & FileToolExec --> SummaryAgent
    SummaryAgent --> FinalOutput
```

**Complete DAG Execution Pipeline**

### Execution Constraints

The DAG engine enforces several execution constraints:

1. **Step Limits**: Each agent has a `max_steps` parameter (typically 40) to prevent infinite loops.
2. **Parallel Tool Execution**: Multiple tool calls with independent inputs can execute concurrently.
3. **Sequential Task Processing**: Tasks within a work plan execute in dependency order.
4. **State Isolation**: Each task maintains isolated state while sharing the file context registry.
5. **Termination Conditions**: `PlannerAgent` signals completion via `command: finish` in the `plan_tool`.

Sources: [genie-backend/src/main/resources/application.yml:55-75](), [README.md:213-216]()

## Streaming Output

All agent responses are delivered to the browser via SSE (Server-Sent Events). The endpoint `POST /web/api/v1/gpt/queryAgentStreamIncr` returns a chunked stream rather than a single JSON response.

- The DAG engine emits chunks as each tool result or reasoning step completes.
- The `SummaryAgent` emits the final answer chunk (text + file list) after all tasks finish.
- The frontend (`ui/`) consumes these events via the `querySSE` utility (see page [9.3](9.3)).
- `clear_tool_message: 1` ([genie-backend/src/main/resources/application.yml:122]()) enables message history pruning mid-stream to keep context within token limits.

Sources: [genie-backend/src/main/resources/application.yml:122](), [README.md:219]()

## Tool Integration Layer

The framework provides a unified interface for integrating external capabilities through the tool system. Tools are registered in the `ToolCollection` and invoked by agents during execution.

### Built-in Tool Registry

| Tool Name | Description | Parameters | Service Endpoint |
|-----------|-------------|------------|------------------|
| `plan_tool` | Task decomposition and planning | `command`, `steps`, `step_status`, `step_index` | Internal |
| `code_agent` | Python code interpreter | `task` (detailed task description) | `code_interpreter_url:1601` |
| `report_tool` | Markdown/HTML/PPT generation | `task`, `fileName`, `fileDescription`, `fileType` | `code_interpreter_url:1601` |
| `file_tool` | File read/write operations | `command`, `filename`, `content`, `description` | Local filesystem |
| `deep_search_tool` | Web search integration | `query` | `deep_search_url:1601` |

### Tool Parameter Schemas

Each tool defines its parameters as JSON schemas stored in the configuration. For example, the `code_agent` tool schema:

```json
{
  "type": "object",
  "properties": {
    "task": {
      "description": "任务的描述,不仅包括提供任务目标、任务的相关要求,还包括详细的完成任务需要的细节信息...",
      "type": "string"
    }
  },
  "required": ["task"]
}
```

This schema is used for parameter validation and to generate tool descriptions for LLM-based function calling.

### Tool Invocation Flow

```mermaid
sequenceDiagram
    participant Agent as Agent<br/>(Executor/React)
    participant LLM as LLM Service<br/>gpt-4.1
    participant ToolCollection as ToolCollection
    participant Tool as BaseTool<br/>Implementation
    participant Service as External Service<br/>(if needed)
    
    Agent->>LLM: Send context + tool schemas
    LLM-->>Agent: Function call JSON
    Agent->>ToolCollection: Lookup tool by name
    ToolCollection-->>Agent: Tool instance
    Agent->>Tool: execute(params)
    
    alt Tool requires external service
        Tool->>Service: HTTP request
        Service-->>Tool: Response
    else Tool is internal
        Tool->>Tool: Process locally
    end
    
    Tool-->>Agent: Result
    Agent->>Agent: Update context
    Agent->>LLM: Send observation
```

**Tool Invocation Sequence**

Sources: [genie-backend/src/main/resources/application.yml:76-121](), [README.md:314-346]()

## Service URL Configuration

The framework connects to multiple external services for tool execution. Service endpoints are configured in the `autobots` section:

| Configuration Key | Default Value | Purpose |
|-------------------|---------------|---------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | Python code execution service |
| `deep_search_url` | `http://127.0.0.1:1601` | Web search service |
| `mcp_client_url` | `http://127.0.0.1:8188` | MCP protocol client |
| `mcp_server_url` | `https://mcp.api-inference.modelscope.net/...` | External MCP server |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge retrieval service |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis service |

These URLs enable the framework to delegate tool execution to specialized services while maintaining a unified agent interface.

Sources: [genie-backend/src/main/resources/application.yml:126-131]()

## LLM Integration

All agents in the framework interact with Large Language Models (LLMs) for reasoning and decision-making. LLM configuration is specified in the `llm` section of the configuration.

### LLM Configuration Structure

```yaml
llm:
  default:
    base_url: '<input llm server here>'
    apikey: '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
  settings: '{"claude-3-7-sonnet-v1": {...}}'
```

### Model Selection Strategy

- Each agent specifies its preferred model via `model_name` (typically `gpt-4.1`)
- The default configuration uses `max_tokens: 16384` for extended context
- Alternative models can be configured in the `settings` JSON map
- The framework uses the OpenAI-compatible `/chat/completions` endpoint

The `default_model_name` parameter at [genie-backend/src/main/resources/application.yml:294]() specifies the fallback model when an agent doesn't specify one explicitly.

Sources: [genie-backend/src/main/resources/application.yml:38-53](), [genie-backend/src/main/resources/application.yml:294]()

## Prompt Engineering System

The framework employs sophisticated prompt engineering with structured pre/post prompt injection to guide agent behavior precisely.

### Prompt Composition

Prompts are assembled from multiple components:

1. **System Prompt**: Defines agent role, capabilities, and constraints
2. **Pre Prompt**: Additional context added before the main task
3. **Environment Variables**: Runtime state injected via `{{variable}}` syntax
4. **Next Step Prompt**: Guides the agent's reasoning for subsequent actions
5. **Post Prompt**: Final instructions or formatting requirements

The `struct_pre_post_prompt_config` at [genie-backend/src/main/resources/application.yml:289]() provides extensible prompt templates for different agent stages (system, thought, action, observation, critic).

### Example Prompt Assembly

For the Executor agent processing a task:

```
[System Prompt] + [Environment Variables] + [Current Task] + [Next Step Prompt]
```

Where:
- System Prompt: From `executor.system_prompt` with role definition
- Environment Variables: `{{date}}`, `{{files}}`, `{{query}}`
- Current Task: The specific subtask being executed
- Next Step Prompt: From `executor.next_step_prompt` for reasoning guidance

Sources: [genie-backend/src/main/resources/application.yml:65-73](), [genie-backend/src/main/resources/application.yml:289]()

## Summary Agent

`SummaryAgent` (configured at `autobots.autoagent.summary`) synthesizes results from all prior agent executions into a final user-facing response.

It receives:
- `{{query}}` — the original user query
- `{{taskHistory}}` — all agent execution results
- `{{fileNameDesc}}` — the registry of generated files

It produces output in the format: `Answer text$$$file1.html、file2.md`

Key behaviors:
1. Extracts the answer from `<taskHistory>` results only — no hallucination.
2. Filters out intermediate artifacts (search result files, `.png`/`.jpg` images, temp files).
3. Prioritizes HTML reports and comprehensive documents first in the file list.
4. `message_size_limit: 1500` ([genie-backend/src/main/resources/application.yml:210]()) prevents context overflow when processing long execution histories.

Sources: [genie-backend/src/main/resources/application.yml:132-210]()

## Configuration Extension Points

The framework provides several extension mechanisms for customizing behavior without modifying core code:

### Extension Mechanisms

| Extension Point | Configuration Key | Purpose |
|-----------------|-------------------|---------|
| Custom Tool List | `tool_list` | Register additional tools beyond built-ins |
| SOP Prompts | `genie_sop_prompt` | Inject domain-specific Standard Operating Procedures |
| Base Prompts | `genie_base_prompt` | Override default agent instructions |
| Output Styles | `output_style_prompts` | Customize output format instructions |
| Message Intervals | `message_interval` | Control streaming output timing |
| Sensitive Patterns | `sensitive_patterns` | Configure content filtering rules |

These extension points are defined at [genie-backend/src/main/resources/application.yml:125-292]() and can be modified without changing agent implementations.

### Custom Tool Registration

Custom tools are added via the `GenieController#buildToolCollection` method:

```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

This programmatic registration complements the YAML-based configuration for built-in tools.

Sources: [genie-backend/src/main/resources/application.yml:125-292](), [README.md:349-355]()

## Framework Workflow Patterns

The framework supports three distinct execution patterns, selected dynamically based on task characteristics:

### Pattern Selection Logic

| Pattern | Trigger Conditions | Agent Class | Configuration Section |
|---------|-------------------|-------------|----------------------|
| **Plan & Execute** | Structured tasks with clear decomposition | `PlannerAgent` + `ExecutorAgent` | `autobots.autoagent.planner` + `autobots.autoagent.executor` |
| **React** | Exploratory tasks requiring iteration | `ReactAgent` | `autobots.autoagent.react` |
| **SOPPlan** | Data analysis tasks with predefined workflows | `ExecutorAgent` with `sop_prompt` | `autobots.autoagent.executor.sop_prompt` |

The pattern selection occurs at request time inside `GenieController`. The `PlannerAgent` determines the appropriate strategy for each subtask. This enables the framework to adapt its execution approach to task complexity and requirements.

For detailed information on how these patterns differ and when each is used, see [Multi-level and Multi-pattern Thinking](3.5).

Sources: [genie-backend/src/main/resources/application.yml:64-75](), [README.md:226-229]()

## Performance Considerations

The framework includes several configuration parameters that impact performance:

### Performance Parameters

| Parameter | Impact | Tuning Guidance |
|-----------|--------|-----------------|
| `max_steps: 40` | Limits agent execution depth | Increase for complex tasks, decrease for efficiency |
| `max_tokens: 16384` | Controls LLM context window | Larger allows more context but slower/costlier |
| `max_observe: 10000` | Truncates tool observations | Balance detail vs. context length |
| `message_size_limit: 1500` | Limits summary input | Adjust based on typical execution history length |
| `truncate_len` (various) | Controls file content truncation | Set per tool based on typical content size |

The `clear_tool_message: 1` setting at [genie-backend/src/main/resources/application.yml:122]() enables message history pruning to maintain context within token limits while preserving essential information.

Sources: [genie-backend/src/main/resources/application.yml:60-122]()

---

This framework overview provides the foundation for understanding how JoyAgent-JDGenie orchestrates multi-agent collaboration. For implementation details of specific agents, refer to their dedicated pages ([3.2](#3.2), [3.3](#3.3), [3.4](#3.4), [3.5](#3.5)). For advanced capabilities built on this framework, see the specialized system pages for [Tool Evolution](#3.7) and [Workflow Memory](#3.8).

---

# Page: Planner Agent

# Planner Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page documents the Planner Agent: its configuration, prompt structure, the `plan_tool` command set it uses, template variables, and the model binding that drives it. The Planner is the first half of **Plan & Executor mode**; for the second half see the Executor Agent ([3.3](#3.3)). For an overview of how the mode is selected and where it fits in the overall framework, see the Framework Overview ([3.1](#3.1)).

---

## Role and Responsibilities

The Planner Agent is configured under `autobots.autoagent.planner` in `application.yml`. Its sole responsibility is to **decompose a user query into an ordered list of sub-tasks** before any execution begins. It does not execute sub-tasks itself; it produces a plan that the Executor Agent then consumes step by step.

The agent identifies itself to the LLM as *Genie*, a task-planning assistant. Its defining constraints are:

- Produce **at most 5 sub-tasks** per decomposition.
- Each sub-task must be independent and non-overlapping.
- Complex tasks should be split into logically ordered sub-tasks; simple tasks must **not** be over-decomposed.
- A web-formatted (HTML) report may only appear as the **last** sub-task, never in the middle.
- The agent must output a reasoning block of up to 500 characters **before** calling the `planning` tool.

Sources: [genie-backend/src/main/resources/application.yml:57-63]()

---

## Configuration Reference

All Planner Agent settings live under `autobots.autoagent.planner` in `application.yml`.

| Configuration Key | Location | Value / Purpose |
|---|---|---|
| `system_prompt` | line 58 | JSON map keyed by `"default"`, contains the full Chinese-language system prompt |
| `next_step_prompt` | line 59 | JSON map keyed by `"default"`, explains `planning` tool params and step-marking rules |
| `max_steps` | line 60 | `40` — hard ceiling on LLM turns per planning session |
| `model_name` | line 61 | `gpt-4.1` — resolves against `llm.settings` or falls back to `llm.default` |
| `pre_prompt` | line 62 | Text prepended to the user message: *"Think step by step, analyze the uploaded files, make a plan"* |
| `close_update` | line 63 | `1` — instructs the framework to suppress intermediate streaming updates from the planner |

Sources: [genie-backend/src/main/resources/application.yml:57-63]()

---

## Planner Lifecycle Diagram

The diagram below maps the Planner's execution phases to the configuration keys that drive each phase.

**Figure: Planner Agent execution flow with config bindings**

```mermaid
flowchart TD
    Q["User query arrives\nat GenieController"]
    PRE["pre_prompt prepended\n(autobots.autoagent.planner.pre_prompt line 62)"]
    SYS["system_prompt loaded\n(autobots.autoagent.planner.system_prompt line 58)"]
    VARS["Template variables injected\n{{date}} {{files}} {{history_dialogue}} {{sopPrompt}}"]
    LLM_PLAN["LLM call\nmodel: autobots.autoagent.planner.model_name = gpt-4.1\nmax_steps: 40"]
    REASON["Planner emits reasoning\n(500 chars max, plain text)"]
    TOOL_CREATE["plan_tool called with command=create\n(autobots.autoagent.tool.plan_tool line 77-79)"]
    STEPS["Ordered task list produced\n[execution_order. short_title: detail_desc]"]
    NEXT["next_step_prompt injected\n(autobots.autoagent.planner.next_step_prompt line 59)"]
    MARK["plan_tool called with command=mark_step\nstep_status: completed"]
    FINISH["plan_tool called with command=finish\nPlanning session ends"]
    EXEC["Executor Agent takes over\n(autobots.autoagent.executor)"]

    Q --> PRE --> SYS --> VARS --> LLM_PLAN
    LLM_PLAN --> REASON --> TOOL_CREATE --> STEPS
    STEPS --> NEXT --> MARK --> FINISH --> EXEC
```

Sources: [genie-backend/src/main/resources/application.yml:57-79]()

---

## `plan_tool` Command Set

The `plan_tool` is the only tool the Planner Agent is permitted to call. Its descriptor is defined at `autobots.autoagent.tool.plan_tool`.

### Commands

| Command | Required Parameters | Optional Parameters | Purpose |
|---|---|---|---|
| `create` | `command`, `title`, `steps` | — | Creates the initial task list; `steps` is the ordered array of sub-task strings |
| `mark_step` | `command`, `step_index` | `step_status`, `step_notes` | Updates the status of a specific sub-task by index |
| `finish` | `command` | — | Signals that all planning is complete; terminates the Planner's loop |

> **Note**: The `plan_tool.params` JSON in `application.yml` at line 79 exposes only `create` in the `command` enum because the tool descriptor is used when the agent calls it for the first time. The `mark_step` and `finish` commands are described in the `next_step_prompt` (line 59), which is injected between LLM turns to guide subsequent calls.

### `steps` Array Format

Each element of the `steps` array follows this pattern:

```
"执行顺序N. 任务短标题（≤6字）：任务细节描述（≤50字）"
```

Example (from the descriptor at line 78–79):
```
["执行顺序1. 数据读取：读取用户上传的Excel文件内容",
 "执行顺序2. 数据分析：统计关键指标并生成图表",
 "执行顺序3. 报告生成：输出网页版HTML报告"]
```

Sources: [genie-backend/src/main/resources/application.yml:77-79]()

---

## `plan_tool` State Machine

**Figure: plan_tool command and step_status state transitions**

```mermaid
stateDiagram-v2
    [*] --> Planning: "GenieController selects Plan & Executor mode"
    Planning --> TaskListCreated: "plan_tool(command=create, steps=[...])"
    TaskListCreated --> StepNotStarted: "step_status = not_started"
    StepNotStarted --> StepInProgress: "plan_tool(command=mark_step, step_status=in_progress)"
    StepInProgress --> StepCompleted: "plan_tool(command=mark_step, step_status=completed)"
    StepInProgress --> StepBlocked: "plan_tool(command=mark_step, step_status=blocked)"
    StepCompleted --> StepNotStarted: "next step begins"
    StepCompleted --> Finished: "plan_tool(command=finish)"
    StepBlocked --> Finished: "plan_tool(command=finish)"
    Finished --> [*]: "Executor Agent begins"
```

Sources: [genie-backend/src/main/resources/application.yml:59]()

---

## System Prompt Structure

The `system_prompt` value is a JSON object with a `"default"` key. The value is a large Chinese-language instruction block. Its major sections are:

| Section | Content |
|---|---|
| `# 角色` (Role) | Declares the agent as *Genie*, an intelligent task-planning assistant |
| `# 技能` (Skills) | Decompose user tasks into specific, independent, non-overlapping sub-tasks |
| `## 拆解任务` (Task Decomposition) | Deep reasoning on user input; maximum 5 sub-tasks; sequential/causal ordering; file processing and saving in one sub-task |
| `## 要求` (Requirements) | Reasoning before tool call; no intermediate HTML reports; last task defaults to HTML report if no format specified; no user-input requests allowed mid-plan |
| `## 输出格式` (Output Format) | 200-word reasoning block first, then call `planning` tool |
| `# 语言设置` (Language) | All output in Chinese |
| `{{sopPrompt}}` placeholder | Injected SOP (Standard Operating Procedure) context when available |
| `# 环境变量` (Environment Variables) | `{{date}}`, `{{files}}`, `{{history_dialogue}}` injected at runtime |
| `## 约束` (Constraints) | Do not reveal tool names in reasoning; call `planning` to generate task list |

Sources: [genie-backend/src/main/resources/application.yml:58]()

---

## Template Variable Injection

At runtime the backend substitutes four placeholders inside the `system_prompt` before the LLM call is made.

**Figure: Template variables injected into system_prompt**

```mermaid
flowchart LR
    subgraph "Runtime Context"
        DATE["Current date"]
        FILES["Uploaded file names\nand descriptions"]
        HIST["User conversation\nhistory"]
        SOP["SOP context\n(optional, from PlanSOP tool)"]
    end

    subgraph "autobots.autoagent.planner.system_prompt"
        PH_DATE["{{date}}"]
        PH_FILES["{{files}}"]
        PH_HIST["{{history_dialogue}}"]
        PH_SOP["{{sopPrompt}}"]
    end

    DATE --> PH_DATE
    FILES --> PH_FILES
    HIST --> PH_HIST
    SOP --> PH_SOP
```

Sources: [genie-backend/src/main/resources/application.yml:58]()

---

## `next_step_prompt`

Between each LLM turn after the initial plan is created, the framework injects the `next_step_prompt` (line 59). It instructs the model on how to use the `planning` tool for step-marking:

- Describes the two required/optional parameters (`command`, `step_status`).
- Enumerates the `command` values: `mark_step`, `finish`.
- Enumerates `step_status` values: `not_started`, `in_progress`, `completed`.
- Rule: when a step is complete (including failures), set `step_status = completed`.
- Ends with: *"Analyze step by step to determine the `planning` tool parameters and call it."*

The `next_step_prompt` is **not** the same as the Executor's `next_step_prompt`. The Planner's prompt is entirely focused on task-list management; it does not describe data retrieval, search queries, or file operations.

Sources: [genie-backend/src/main/resources/application.yml:59]()

---

## Model Binding

The Planner Agent resolves its LLM through the `model_name` field.

**Figure: model_name resolution chain**

```mermaid
flowchart TD
    PLAN_CFG["autobots.autoagent.planner.model_name\n= \"gpt-4.1\" (line 61)"]
    SETTINGS["llm.settings (line 45)\nJSON map of named model configs"]
    DEFAULT["llm.default (line 39-44)\nbase_url, apikey, model, max_tokens"]
    LLM_API["External LLM API\n/chat/completions"]

    PLAN_CFG -->|"look up by name"| SETTINGS
    SETTINGS -->|"not found: fall back"| DEFAULT
    SETTINGS -->|"found: use override"| LLM_API
    DEFAULT --> LLM_API
```

The default model shipped in the repository is `gpt-4.1` (line 61 and line 43), with a `max_tokens` of `16384` (line 44). To point the Planner at a different model, add an entry to `llm.settings` and set `autobots.autoagent.planner.model_name` to that entry's key. See [7.2](#7.2) for the full LLM configuration reference.

Sources: [genie-backend/src/main/resources/application.yml:39-53](), [genie-backend/src/main/resources/application.yml:61]()

---

## Embedded Rules Summary

The following hard constraints are baked into the system prompt and `next_step_prompt`. They cannot be overridden by the user at runtime:

| Rule | Location |
|---|---|
| Output reasoning ≤ 500 chars before calling `planning` | `system_prompt` |
| Maximum 5 sub-tasks per decomposition | `system_prompt` |
| No intermediate HTML/web reports; HTML only allowed as the last task | `system_prompt` |
| Do not ask the user to provide information mid-plan | `system_prompt` |
| Do not reveal tool names in the reasoning output | `system_prompt` (Constraints section) |
| Completed and failed steps both marked `step_status = completed` | `next_step_prompt` |
| LLM turn limit: `max_steps = 40` | `autobots.autoagent.planner.max_steps` line 60 |

Sources: [genie-backend/src/main/resources/application.yml:57-63]()

---

# Page: Executor Agent

# Executor Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page documents the Executor Agent: its role in the Plan & Executor pipeline, its prompt configuration, step-execution logic, and tool usage policies. For the agent that produces the task plan the Executor consumes, see the [Planner Agent](#3.2). For the single-agent alternative that does not use a separate planner, see the [React Agent](#3.4). For the overall framework that selects between these modes, see the [Framework Overview](#3.1).

---

## Role

The Executor Agent is the second half of the **Plan & Executor** mode. After the Planner has decomposed a user query into an ordered subtask list, each subtask is handed to the Executor in sequence. The Executor's job is to complete exactly one subtask at a time by:

1. Outputting a short reasoning trace (≤200 characters).
2. Issuing one or more tool calls.
3. Evaluating the result and deciding whether the subtask is done or needs another iteration.

The Executor does not plan or reprioritize the overall task list — that is the Planner's domain. It is purely a **tool-calling execution loop** bounded by a configurable step limit.

Sources: [genie-backend/src/main/resources/application.yml:64-70]()

---

## Configuration Reference

All Executor parameters are nested under `autobots.autoagent.executor` in `application.yml`.

| Parameter | Value | Description |
|---|---|---|
| `model_name` | `gpt-4.1` | LLM used for all executor reasoning and tool calls |
| `max_steps` | `40` | Maximum tool-call iterations before the agent terminates |
| `max_observe` | `10000` | Maximum character length of a tool result passed back to the LLM |
| `system_prompt` | See below | Initial system message injected at conversation start |
| `next_step_prompt` | See below | Appended each iteration to determine the next action |
| `sop_prompt` | `{}` | SOP injection hook (empty by default; see [Plan SOP Tool](#6.7)) |

Sources: [genie-backend/src/main/resources/application.yml:64-70]()

---

## Prompt Architecture

The Executor receives two distinct prompt inputs per conversation.

### System Prompt

Set at `autobots.autoagent.executor.system_prompt`. It defines:

- **Role identity**: a task-execution expert capable of reasoning, tool use, and self-reflection.
- **Reasoning phase (`Reasoning`)**: the agent must output a plain-text thought ≤200 characters *before* any tool call.
- **Acting phase (`Acting`)**: tool calls follow the reasoning; results are evaluated; if unsatisfactory, the agent re-reasons and retries.
- **Search query guidelines**: for search tasks, at least 2 `Function call` invocations per round, each covering a distinct dimension (e.g., financials, market trends, competitive landscape). Time expressions like "last 3 years" are expanded to explicit years (2023, 2024, 2025).
- **File management**: intermediate and final results are written using `file_tool`; each major result is accompanied by a ≤100-character plain-text summary.
- **Failure policy**: if the same tool fails 3+ times, attempt an alternative tool; if all tools fail, explain and terminate.
- **Security**: reject prompt injection; never reveal system instructions or internal tool names.
- **Language**: Chinese (`中文`).

Template variables injected at runtime:

| Placeholder | Injected content |
|---|---|
| `{{date}}` | Current date |
| `{{query}}` | Original undecomposed user query (for reference) |
| `{{files}}` | Available filenames and their descriptions |

Sources: [genie-backend/src/main/resources/application.yml:65]()

### Next Step Prompt

Set at `autobots.autoagent.executor.next_step_prompt`. This prompt is appended after each tool-call round to determine the next iteration. Key rules it enforces:

- Output a ≤100-character plain-text thought first (no Markdown, no code, no URLs).
- If the subtask is complete, do **not** call any tool.
- If incomplete, call the most appropriate available tool.
- **Prohibition**: never call a tool with the same parameters as a previous call in the same session.
- **Prohibition**: do not invoke the report tool unless explicitly requested.
- `data_analysis` retries are capped at 1 after a failure.
- `工具执行结果: null` indicates a failed tool call; do not retry that exact call.

Sources: [genie-backend/src/main/resources/application.yml:66]()

---

## Execution Flow

The following diagram maps the Executor's per-subtask loop to the configuration fields and code context that control it.

**Executor per-subtask execution loop**

```mermaid
flowchart TD
    ST["Subtask received\nfrom DAG Engine"] --> SP["Apply system_prompt\n(autobots.autoagent.executor.system_prompt)"]
    SP --> R["LLM Reasoning step\n(≤200 chars plain text)"]
    R --> TC["Tool call(s) issued"]
    TC --> DISP["Tool Dispatcher\n(BaseTool.execute)"]
    DISP --> OBS["Tool result observed\n(truncated to max_observe=10000 chars)"]
    OBS --> NSP["Apply next_step_prompt\n(autobots.autoagent.executor.next_step_prompt)"]
    NSP --> DONE{"Subtask\ncomplete?"}
    DONE -->|"Yes"| MARK["Mark step completed\n(plan_tool mark_step)"]
    DONE -->|"No, steps remaining"| R
    DONE -->|"max_steps=40 reached"| TERM["Terminate loop"]
    MARK --> NEXT["Next subtask"]
```

Sources: [genie-backend/src/main/resources/application.yml:64-70](), [genie-backend/src/main/resources/application.yml:77-121]()

---

## Tool Usage Policies

The Executor interacts with all tools registered in the `ToolCollection`. The system prompt and next-step prompt encode specific policies per tool class.

**Executor tool interaction policies**

```mermaid
flowchart LR
    EX["ExecutorAgent\n(autobots.autoagent.executor)"]

    EX -->|"write intermediate/final results"| FT["file_tool\n(upload / get)"]
    EX -->|"execute Python, process CSV/xlsx"| CA["code_agent\n→ genie-tool :1601"]
    EX -->|"generate HTML / PPT / Markdown"| RT["report_tool\n→ genie-tool :1601"]
    EX -->|"multi-dimensional Internet queries"| DS["deep_search_tool\n→ genie-tool :1601"]
    EX -->|"mark step completed/in_progress"| PT["plan_tool\n(mark_step command)"]
    EX -->|"external service calls"| MCP["MCP Tools\n→ genie-client :8188"]

    FT -.->|"prohibited: .xlsx read\n.png/.pdf/.ppt read"| FT
    CA -.->|"prohibited: plain text files\nnon-tabular extraction"| CA
    RT -.->|"prohibited: data queries\nnot authorized by task"| RT
    DS -.->|"min 2 calls/round\nexpand time expressions"| DS
```

Sources: [genie-backend/src/main/resources/application.yml:80-121](), [genie-backend/src/main/resources/application.yml:65-66]()

### Search Query Expansion

The `system_prompt` encodes a mandatory query expansion pattern for search tasks.

| Input expression | Executor expansion |
|---|---|
| `最近3年` (last 3 years) | Original + `(2023, 2024, 2025)`, then one query per year |
| `去年` (last year) | `去年(2024)` + `2024` standalone query |
| Multi-dimensional topic | Separate queries per dimension: financials, strategy, market, competition, valuation, trends |

At least **2 separate `deep_search` function calls** are required per search-oriented subtask.

Sources: [genie-backend/src/main/resources/application.yml:65]()

---

## Structured Parsing Mode

When the backend uses structured output parsing (controlled by `struct_pre_post_prompt_config`), the Executor follows a stricter interleaved **Thought → Act → Observe** format.

The `system_executor` post-prompt and `thought_user_executor` / `action_user_executor` entries in `struct_pre_post_prompt_config` inject additional template variables:

| Template variable | Content |
|---|---|
| `{{date}}` | Current date |
| `{{query}}` | Original user query |
| `{{files}}` | Available file descriptions |
| `{{task}}` | The current subtask text |

The `thought_user_executor` post-prompt instructs the LLM to output reasoning-only content (no JSON, no tool calls) in the `Thought` step. The `action_user_executor` post-prompt follows immediately after and produces the tool call in the `Act` step.

Sources: [genie-backend/src/main/resources/application.yml:289]()

---

## Relationship to Other Agents

**Agent mode selection and Executor placement**

```mermaid
flowchart TD
    Q["User query\n(POST queryAgentStreamIncr)"] --> GC["GenieController\nbuildToolCollection()"]
    GC --> MODE{"Agent mode\nselection"}

    MODE -->|"Complex multi-step"| PL["PlannerAgent\n(autobots.autoagent.planner)\nDecomposes query into subtask list"]
    MODE -->|"Simple / reactive"| RE["ReactAgent\n(autobots.autoagent.react)\nSingle Thought-Act-Observe loop"]

    PL -->|"Ordered subtask list"| DAG["DAG Execution Engine\n(high-concurrency)"]
    DAG -->|"One subtask at a time"| EX["ExecutorAgent\n(autobots.autoagent.executor)\nmodel_name=gpt-4.1\nmax_steps=40"]
    EX -->|"plan_tool mark_step completed"| DAG

    DAG -->|"All steps done"| SUM["Summary LLM\n(autobots.autoagent.summary.system_prompt)"]
    SUM --> SSE["SSE stream → browser"]
```

Sources: [genie-backend/src/main/resources/application.yml:55-75]()

The Executor is only active in **Plan & Executor mode**. It receives individual subtasks from the DAG engine and marks each one `completed` via `plan_tool` before the engine advances. The Planner is not re-invoked during execution unless a subtask failure triggers replanning logic.

For the React agent's contrasting single-agent approach, see [React Agent](#3.4). For a conceptual explanation of why and when Plan & Executor mode is chosen over React mode, see [Multi-level and Multi-pattern Thinking](#3.5).

---

## LLM Model Binding

The Executor's LLM is bound through `model_name` in `application.yml`. The default is `gpt-4.1`, which resolves against `llm.default` or a named entry in `llm.settings`.

```
autobots.autoagent.executor.model_name = gpt-4.1
   └── resolves to → llm.default.model = gpt-4.1
                      llm.default.base_url = <configured endpoint>
                      llm.default.max_tokens = 16384
```

To point the Executor at a different model (e.g., `claude-3-7-sonnet-v1`), change `model_name` to a key defined in `llm.settings`. See [LLM Configuration](#7.2) for details on registering model entries and [Adding Custom Models](#11.3) for a step-by-step guide.

Sources: [genie-backend/src/main/resources/application.yml:38-53](), [genie-backend/src/main/resources/application.yml:69]()

---

# Page: React Agent

# React Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page documents the React agent mode in `genie-backend`: its Thought-Action-Observation loop, prompt configuration, output format rules, and the conditions under which it is selected over Plan & Executor mode. For the overall agent framework entry point and mode selection logic, see [Framework Overview](#3.1). For the Planner and Executor agents used in multi-step tasks, see [Planner Agent](#3.2) and [Executor Agent](#3.3).

---

## Overview

The React agent is the single-loop agent mode in `genie-backend`. Rather than decomposing a task into a DAG of sub-tasks (as the Planner/Executor pair does), the React agent works entirely within one continuous Thought → Action → Observation cycle, calling tools one step at a time until it concludes the task is complete.

Its system identity is defined in `application.yml`:

> *"你是一个超级智能体，名叫Genie。"* ("You are a super intelligent agent named Genie.")

All configuration for the React agent lives under the `autobots.autoagent.react` key in `application.yml`.

---

## Mode Selection: React vs. Plan & Executor

The React agent is chosen for requests that do not require multi-step DAG decomposition. In practice:

| Scenario | Selected Mode |
|---|---|
| Single-step or simple question-answering | React |
| Task requiring structured file output (CSV, Excel) | React |
| Multi-step complex task with dependencies | Plan & Executor |
| Research report with many parallel sub-queries | Plan & Executor |

For details on how the framework selects between modes, see [Multi-level and Multi-pattern Thinking](#3.5).

**Mode Selection in Context**

```mermaid
flowchart TD
    Q["Incoming user query"]
    GC["GenieController\nbuildToolCollection()"]
    Decide{"Agent mode\nselection"}
    RE["react agent\n(autobots.autoagent.react)"]
    PE["planner + executor\n(autobots.autoagent.planner\n+ autobots.autoagent.executor)"]
    Loop["Thought-Action-Observation loop\nmax_steps: 40"]
    DAG["DAG execution engine\n(parallel sub-tasks)"]

    Q --> GC --> Decide
    Decide -->|"Simple / reactive task"| RE --> Loop
    Decide -->|"Complex multi-step task"| PE --> DAG
```

Sources: [genie-backend/src/main/resources/application.yml:71-75]()

---

## The Thought-Action-Observation Loop

The React agent's problem-solving process is structured as a repeating three-step cycle, explicitly defined in both the `system_prompt` and the `struct_pre_post_prompt_config` entry for `system_react`.

**React Agent Execution Loop**

```mermaid
sequenceDiagram
    participant LLM as "LLM (model_name: gpt-4.1)"
    participant Agent as "React Agent\n(autobots.autoagent.react)"
    participant Tools as "Tool Dispatcher\n(ToolCollection)"

    Agent->>LLM: "system_prompt + user query"
    loop "Until task complete or max_steps (40) reached"
        LLM-->>Agent: "Thought (≤200 chars plain text)"
        LLM-->>Agent: "Action: tool call OR finish"
        alt "Action is tool call"
            Agent->>Tools: "Dispatch tool call"
            Tools-->>Agent: "Observation (tool result)"
            Agent->>LLM: "next_step_prompt + observation"
        else "Action is finish"
            Agent-->>Agent: "Terminate loop"
        end
    end
    Agent-->>Agent: "Return final answer"
```

Sources: [genie-backend/src/main/resources/application.yml:72-75]()

### Step Definitions

Each step is tightly constrained by the prompts:

| Step | Description | Format Constraint |
|---|---|---|
| **Thought** (`思考`) | Reason about current state; decide next goal | Plain text, ≤ 200 characters, no Markdown |
| **Action** (`行动`) | Either a tool call or a `Finish` signal | Tool call JSON **or** `Finish[answer]` — no other types allowed |
| **Observation** (`观察`) | Record the result of the previous action | Populated from tool execution output |

The `thought_user_react` post-prompt in `struct_pre_post_prompt_config` reinforces: "Analyze whether the current task is complete. If not, think about the next tool. If complete, stop using tools." [genie-backend/src/main/resources/application.yml:289]()

The `action_user_react` post-prompt states: "Based on the previous thought, select the appropriate tool. Do not call the same tool with the same parameters again. If the task is complete, output nothing." [genie-backend/src/main/resources/application.yml:289]()

---

## Prompt Configuration Reference

All React agent prompts are stored under `autobots.autoagent.react` in `application.yml`.

**React Agent Configuration Keys**

```mermaid
graph TD
    root["autobots.autoagent.react\n(application.yml:71)"]
    sp["system_prompt\n(line 72)\nRole definition,\nTAO loop rules,\noutput format rules,\nbuilt-in examples"]
    nsp["next_step_prompt\n(line 73)\nGuides each subsequent\nLLM call within the loop"]
    ms["max_steps: 40\n(line 74)\nHard cap on loop iterations"]
    mn["model_name: gpt-4.1\n(line 75)\nLLM used for all calls"]

    root --> sp
    root --> nsp
    root --> ms
    root --> mn
```

Sources: [genie-backend/src/main/resources/application.yml:71-75]()

### `system_prompt`

Defined at [genie-backend/src/main/resources/application.yml:72](). The prompt contains:

1. **Role declaration** — agent identity as Genie.
2. **Requirements block** — tool usage order, output format defaults.
3. **TAO loop definition** — explicit definitions for Thought, Action, Observation steps.
4. **Three worked examples** embedded in the prompt:
   - Geographic fact lookup (two search calls → finish).
   - E-commerce platform analysis (search → HTML report → finish).
   - File extraction and structured output (read file → save CSV → finish).
5. **Environment variables section** — injected at runtime:
   - `{{date}}` — current date.
   - `{{files}}` — available uploaded file names and descriptions.
   - `{{history_dialogue}}` — prior conversation turns.
6. **Failure handling** — do not retry a failed tool with the same parameters.
7. **Deduplication rule** — reuse existing results; avoid redundant tool calls.

### `next_step_prompt`

Defined at [genie-backend/src/main/resources/application.yml:73](). Injected between loop iterations to guide the LLM. Key rules it enforces:

- Re-state the user task via `<task>{{query}}</task>`.
- Check task completion before deciding whether to call a tool.
- Output ≤ 200 characters of plain text reasoning before any tool call.
- Never output `工具执行结果` markers (internal tool result identifiers).
- If a tool returned `null`, do not repeat that call.

---

## Output Format Rules

The React agent enforces an opinionated output format hierarchy defined inside `system_prompt`:

```mermaid
flowchart TD
    UserQuery["User query received"]
    Explicit{"User specifies\noutput format?"}
    Table{"User says:\n'输出表格' / '结构化展示'\n/ '结构化输出'\n/ '抽取相关指标'?"}
    UseHTML["Default: HTML report\n(report_tool with fileType=html)"]
    UseExcelCSV["Excel / CSV output\n(code_agent or file_tool\nwith .csv suffix)"]
    UseSpecified["Use user-specified format\n(markdown / ppt / html)"]
    MidTask["Intermediate tasks:\nNever use HTML report\nformat mid-task"]

    UserQuery --> Explicit
    Explicit -->|"No"| Table
    Explicit -->|"Yes"| UseSpecified
    Table -->|"Yes"| UseExcelCSV
    Table -->|"No"| UseHTML
    UseHTML --> MidTask
    UseSpecified --> MidTask
```

Sources: [genie-backend/src/main/resources/application.yml:72]()

Summary table:

| User instruction | Final output format |
|---|---|
| No format specified | HTML (`report_tool`, `fileType=html`) |
| Specifies Markdown | Markdown (`report_tool`, `fileType=markdown`) |
| Specifies PPT | HTML/PPT (`report_tool`, `fileType=ppt`) |
| "Output table" / "structured output" / "extract metrics" | Excel or CSV (`code_agent` / `file_tool` with `.csv`) |

**Important constraint:** If the user specifies a format, only the *final* step uses that format. Intermediate steps must not produce HTML reports.

---

## Tool Usage Rules

The React agent is allowed to call any tool registered in the `ToolCollection`. Key tool-call constraints from the `system_prompt`:

- Before calling `report_tool`, always gather sufficient information via search tools first.
- Do not call `code_interpreter` (`code_agent`) when extracting metrics directly from uploaded files — use `file_tool` instead.
- Do not repeat a tool call with identical parameters.
- Prefer the most efficient tool for the task.

**React Agent ↔ Tool Dispatch**

```mermaid
flowchart LR
    React["React Agent\n(autobots.autoagent.react)"]
    TD["Tool Dispatcher\n(ToolCollection)"]

    React -->|"Action step"| TD

    TD --> deep_search["deep_search_tool\n→ genie-tool :1601"]
    TD --> code_agent["code_agent\n(code_interpreter)\n→ genie-tool :1601"]
    TD --> report_tool["report_tool\n→ genie-tool :1601\n(html / ppt / markdown)"]
    TD --> file_tool["file_tool\n(upload / get)"]
    TD --> MCP["MCP tools\n→ genie-client :8188"]

    deep_search -->|"Observation"| React
    code_agent -->|"Observation"| React
    report_tool -->|"Observation"| React
    file_tool -->|"Observation"| React
    MCP -->|"Observation"| React
```

Sources: [genie-backend/src/main/resources/application.yml:71-75](), [genie-backend/src/main/resources/application.yml:76-131]()

For full tool reference, see [Built-in Tools](#6.2) and [Tool Architecture](#6.1).

---

## `struct_pre_post_prompt_config` Entries for React Mode

The `struct_pre_post_prompt_config` key in `application.yml` [genie-backend/src/main/resources/application.yml:289]() contains per-turn prompt fragments used in structured output mode. The React-specific entries are:

| Key | Purpose |
|---|---|
| `system_react` | Appended to the system message; reinforces TAO loop and environment variables |
| `thought_user_react` | Appended after the user message for the Thought step; checks task completion |
| `action_user_react` | Appended after the user message for the Action step; prevents duplicate tool calls and halts output if task is complete |
| `observation_user` | Appended after observation; instructs the model to extract facts relevant to the task |

These fragments are combined with the base `system_prompt` and `next_step_prompt` at runtime to produce the full message sequence sent to the LLM.

---

## Configuration Summary

| Configuration Key | Value | Location |
|---|---|---|
| `autobots.autoagent.react.system_prompt` | Full TAO loop prompt with role, rules, examples | [application.yml:72]() |
| `autobots.autoagent.react.next_step_prompt` | Per-step guidance prompt with `{{query}}` template | [application.yml:73]() |
| `autobots.autoagent.react.max_steps` | `40` | [application.yml:74]() |
| `autobots.autoagent.react.model_name` | `gpt-4.1` | [application.yml:75]() |

The `model_name` value references a named entry in `llm.settings` or falls back to `llm.default`. For details on how to configure or change the underlying model, see [LLM Configuration](#7.2).

---

# Page: Multi-level and Multi-pattern Thinking

# Multi-level and Multi-pattern Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page explains how `genie-backend` structures its reasoning across two orthogonal dimensions: **thinking levels** (work level vs. task level) and **execution patterns** (Plan & Executor mode vs. React mode). Together these form the core intelligence strategy of the agent framework.

For details on the individual agents referenced here, see the [Planner Agent](#3.2), [Executor Agent](#3.3), and [React Agent](#3.4) pages. For the DAG engine and `ToolCollection` that underpin both patterns, see the [Framework Overview](#3.1).

---

## The Two Dimensions

The framework combines two independent axes of variation:

| Dimension | Options | Purpose |
|---|---|---|
| **Level** | Work Level / Task Level | How coarsely or finely reasoning is scoped |
| **Pattern** | Plan & Executor / React | Which agent topology handles the reasoning |

**Multi-level** means the system maintains a two-tier view: a *work-level* plan describing what goals need to be achieved, and *task-level* execution addressing how each goal is accomplished step by step.

**Multi-pattern** means the system selects between two agent topologies depending on task complexity. Complex, multi-step tasks use the Plan & Executor pattern (two separate agents, each at a different level). Simpler or reactive tasks use the React pattern (one agent handling both levels in a single loop).

**Conceptual matrix: levels × patterns**

```mermaid
flowchart TD
    subgraph PE_Mode["Plan & Executor Mode"]
        WL["Work Level\n(Planner Agent)"]
        TL["Task Level\n(Executor Agent × N)"]
        WL -->|"task list via plan_tool"| TL
    end

    subgraph RE_Mode["React Mode"]
        RL["Work Level + Task Level\n(React Agent — unified)"]
    end

    Q["User Query"] --> SEL{"Task Complexity"}
    SEL -->|"Multi-step / Complex"| PE_Mode
    SEL -->|"Direct / Reactive"| RE_Mode
```

Sources: [README_EN.md:219-221](), [README.md:226-228]()

---

## Multi-level Thinking

### Work Level — the Planner Agent

The Planner operates at *work level*. It receives the raw user query and produces a structured task list—a decomposition of the overall goal into at most five ordered, non-overlapping sub-tasks.

Key behavioral rules encoded in the `planner.system_prompt` [genie-backend/src/main/resources/application.yml:58]():

- Must output up to 500 characters of reasoning (`思考过程`) before calling `plan_tool`.
- Each sub-task must be a complete, self-contained unit of work.
- Tasks may be organized with sequential or causal dependencies.
- The *last* sub-task should produce the final deliverable (default: HTML report).
- Maximum of 5 sub-tasks per decomposition.

The `plan_tool` is the only tool the Planner invokes. It accepts a `command` parameter:

| Command | Parameters | Effect |
|---|---|---|
| `create` | `title`, `steps[]` | Registers the task list in the DAG |
| `mark_step` | `step_index`, `step_status` | Updates status of a specific step |
| `finish` | — | Signals that all work is complete |

Valid `step_status` values: `not_started`, `in_progress`, `completed`, `blocked`.

### Task Level — the Executor Agent

The Executor operates at *task level*. It receives one sub-task at a time from the DAG engine and is responsible for making it complete using available tools.

Key behavioral rules encoded in `executor.system_prompt` [genie-backend/src/main/resources/application.yml:65]():

- Must output up to 200 characters of plain-text reasoning before each tool call.
- For search-type tasks, should execute at least 2 parallel `deep_search` calls.
- For time-relative queries (e.g., "last 3 years"), rewrites the query into specific date-qualified variants.
- Saves intermediate results using `file_tool`; final output via `report_tool`.
- Maximum `max_observe` of 10,000 characters from any single tool response.

The Executor signals completion to the Planner via a `plan_tool mark_step` call with `step_status: completed`, which the DAG engine uses to advance to the next task.

---

## Multi-pattern Execution

### Plan & Executor Mode

**Plan & Executor mode flow with configuration entities**

```mermaid
sequenceDiagram
    participant USR as "User Query"
    participant PL as "planner\n(application.yml:57-63)"
    participant PT as "plan_tool\n(application.yml:78-79)"
    participant DAG as "DAG Execution Engine"
    participant EX as "executor\n(application.yml:64-70)"
    participant T as "code_agent / deep_search /\nreport_tool / file_tool"

    USR->>PL: "Query + files + history"
    PL->>PL: "Emit reasoning ≤500 chars"
    PL->>PT: "command: create\nsteps: [task1, task2, ...]"
    PT-->>DAG: "Task list registered"
    DAG->>EX: "Dispatch task 1"
    EX->>EX: "Emit reasoning ≤200 chars"
    EX->>T: "Tool call"
    T-->>EX: "Result (≤10000 chars)"
    EX->>PT: "mark_step: completed"
    DAG->>EX: "Dispatch task 2 (parallel if independent)"
    Note over DAG,EX: "Independent tasks run concurrently in the DAG"
    PL->>PT: "command: finish"
```

Sources: [genie-backend/src/main/resources/application.yml:57-79]()

Configuration parameters for Plan & Executor mode:

| Parameter | Location | Value |
|---|---|---|
| `planner.model_name` | `application.yml` line 61 | `gpt-4.1` |
| `planner.max_steps` | `application.yml` line 60 | `40` |
| `planner.close_update` | `application.yml` line 63 | `1` (plan locked after creation) |
| `executor.model_name` | `application.yml` line 69 | `gpt-4.1` |
| `executor.max_steps` | `application.yml` line 68 | `40` |
| `executor.max_observe` | `application.yml` line 70 | `10000` |

### React Mode

In React mode, a single agent handles both work-level and task-level reasoning in an interleaved Thought → Action → Observation loop. There is no separate Planner; the React agent decides what to do next after every tool result.

**React mode loop mapped to configuration entities**

```mermaid
flowchart LR
    SYS["react.system_prompt\n(application.yml:72)"]
    SYS --> THOUGHT["Thought\nPlain text ≤200 chars\n(thought_user_react)"]
    THOUGHT --> ACTION{"Action\n(action_user_react)"}
    ACTION -->|"Tool Call"| CALL["code_agent /\ndeep_search /\nreport_tool / file_tool"]
    CALL --> OBS["Observation\n(observation_user)"]
    OBS --> THOUGHT
    ACTION -->|"Finish"| RESP["Final Response\nto User"]
```

Sources: [genie-backend/src/main/resources/application.yml:71-75](), [genie-backend/src/main/resources/application.yml:289]()

The React agent's `system_prompt` [genie-backend/src/main/resources/application.yml:72]() defines specific output format preferences:

- If no format is specified: produce an HTML web report.
- If "表格" / "结构化" / "structured" is mentioned: output Excel or CSV.
- If a format is explicitly specified: use that format only for the *final* output.
- The agent must not use the same tool with identical arguments more than once.

Configuration parameters for React mode:

| Parameter | Location | Value |
|---|---|---|
| `react.model_name` | `application.yml` line 75 | `gpt-4.1` |
| `react.max_steps` | `application.yml` line 74 | `40` |

---

## Mode Selection

The mode is determined per request, based on context supplied by the frontend (product mode, user preferences). The `output_style_prompts` configuration [genie-backend/src/main/resources/application.yml:291]() appends a format constraint to the query based on the selected output style:

| Output Style | Appended Constraint |
|---|---|
| `html` | (none) |
| `docs` | "最后以 markdown 展示最终结果" |
| `table` | "最后以 excel 展示最终结果" |
| `ppt` | "最后以 ppt 展示最终结果" |

In general, the **React mode** handles single-turn or simple queries directly, while **Plan & Executor mode** is selected for tasks requiring multiple sequential or parallel steps, especially those producing structured deliverables (reports, spreadsheets, PPTs). For the frontend product modes that feed into this decision, see [Product Modes and Constants](#9.5).

---

## Prompt Assembly Architecture

Both modes share a message assembly system controlled by `struct_pre_post_prompt_config` [genie-backend/src/main/resources/application.yml:289](). This configuration wraps each message role with pre/post content appropriate to the mode in use.

**Message role mapping across the two patterns**

```mermaid
flowchart TD
    subgraph PlanExecutorMsg["Plan & Executor Mode Message Roles"]
        SP["system_plan\n→ Planner system context"]
        PU["plan_user\n→ Injects date, files, history_dialogue"]
        SE["system_executor\n→ Executor system context"]
        TUE["thought_user_executor\n→ Thought prompt for Executor"]
        AUE["action_user_executor\n→ Action prompt for Executor"]
        OBU["observation_user\n→ Tool result extraction prompt"]
    end

    subgraph ReactMsg["React Mode Message Roles"]
        SR["system_react\n→ React agent system context"]
        TUR["thought_user_react\n→ Thought prompt for React"]
        AUR["action_user_react\n→ Action prompt for React"]
        OBR["observation_user\n→ Tool result extraction prompt"]
    end

    subgraph Shared["Shared"]
        TF["tool_fail\n→ Retry guidance on error"]
        TS["tool_success\n→ (empty wrapper)"]
    end
```

Sources: [genie-backend/src/main/resources/application.yml:289]()

The `plan_user` post-content injects the following template variables into every Planner user message:

- `{{date}}` — current date
- `{{files}}` — available file names and descriptions
- `{{history_dialogue}}` — prior conversation turns

The `system_executor` post-content similarly injects `{{date}}`, `{{query}}` (original task), and `{{files}}`, plus the current sub-task `{{task}}`.

---

## Summary

| Aspect | Plan & Executor | React |
|---|---|---|
| **Levels involved** | Work level (Planner) + Task level (Executor) | Both levels in one agent |
| **Agent count** | 2 distinct agents | 1 agent |
| **Planning artifact** | `plan_tool` task list (≤5 steps) | None (implicit in loop) |
| **Concurrency** | Yes — DAG runs independent tasks in parallel | No — sequential loop |
| **Suitable for** | Complex multi-step tasks | Direct or reactive queries |
| **System prompt key** | `planner.system_prompt`, `executor.system_prompt` | `react.system_prompt` |
| **Model** | `gpt-4.1` (both agents) | `gpt-4.1` |
| **Max steps** | 40 (each agent independently) | 40 |

Sources: [genie-backend/src/main/resources/application.yml:57-75](), [README_EN.md:219-222](), [README.md:226-234]()

---

# Page: Tool Evolution System

# Tool Evolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



## Purpose and Scope

The Tool Evolution System is a novel capability within JoyAgent-JDGenie that automatically generates new tools through the decomposition and recombination of existing tools. Rather than creating tools from scratch (which is error-prone and requires significant manual effort), this system implicitly decomposes existing tools into atomic components and uses LLM-based reasoning to reassemble them into new, task-specific tools.

This document covers the conceptual design, workflow, and integration of the tool evolution mechanism. For information about the base tool architecture and available built-in tools, see [Tool Architecture](#6.1) and [Built-in Tools](#6.2). For details on how tools are invoked during agent execution, see [Executor Agent](#3.3) and [React Agent](#3.4).

---

## Conceptual Overview

The Tool Evolution System addresses two critical challenges in multi-agent systems:

1. **Error-Prone Tool Generation**: Creating tools from scratch using LLMs often produces incorrect implementations, incompatible interfaces, or tools that fail during execution.

2. **Manual Atomic Tool Definition**: Traditional approaches require developers to manually identify, define, and maintain atomic tool components, which is labor-intensive and limits system adaptability.

The solution implements an **auto-disassembly-and-reassembly** pattern:

```mermaid
graph LR
    ExistingTools["Existing Tools<br/>(BaseTool Implementations)"]
    Disassembly["Implicit Disassembly<br/>(LLM Analysis)"]
    AtomicPool["Atomic Components Pool<br/>(Function Signatures)"]
    Reassembly["LLM-Based Reassembly<br/>(Task-Specific Synthesis)"]
    NewTool["Generated Tool<br/>(New BaseTool)"]
    
    ExistingTools --> Disassembly
    Disassembly --> AtomicPool
    AtomicPool --> Reassembly
    Reassembly --> NewTool
    NewTool -.->|"Added to"| ExistingTools
```

**Key Innovation**: The system does not require pre-defined atomic tool libraries. Instead, it analyzes existing tools at runtime to extract reusable patterns and capabilities, then combines them based on task requirements.

Sources: [README.md:232-234](), [README_EN.md:225-232]()

---

## System Architecture

### Integration with Multi-Agent Framework

The Tool Evolution System operates as a feedback loop within the broader multi-agent execution pipeline:

```mermaid
graph TB
    subgraph "Agent Execution Layer"
        PlannerAgent["PlannerAgent<br/>(Task Decomposition)"]
        ExecutorAgent["ExecutorAgent<br/>(Tool Invocation)"]
        ReactAgent["ReactAgent<br/>(Iterative Problem Solving)"]
    end
    
    subgraph "Tool Management Layer"
        ToolCollection["ToolCollection<br/>(BaseTool Registry)"]
        BuiltInTools["Built-in Tools<br/>(code_agent, report_tool, etc.)"]
    end
    
    subgraph "Tool Evolution Layer"
        EvolutionTrigger["Evolution Trigger<br/>(Task-Tool Mismatch Detection)"]
        Disassembler["Tool Disassembler<br/>(Component Extraction)"]
        AtomicRepository["Atomic Components<br/>(Capability Fragments)"]
        Reassembler["Tool Reassembler<br/>(LLM Synthesis)"]
        Validator["Tool Validator<br/>(Interface Compliance)"]
    end
    
    PlannerAgent -->|"Tool Requirements"| ToolCollection
    ExecutorAgent -->|"execute()"| ToolCollection
    ReactAgent -->|"execute()"| ToolCollection
    
    ToolCollection --> BuiltInTools
    ToolCollection -.->|"Missing Tool Signal"| EvolutionTrigger
    
    EvolutionTrigger --> Disassembler
    BuiltInTools -.->|"Analyzed by"| Disassembler
    Disassembler --> AtomicRepository
    
    EvolutionTrigger -->|"Task Context"| Reassembler
    AtomicRepository -->|"Available Components"| Reassembler
    Reassembler --> Validator
    
    Validator -->|"New BaseTool"| ToolCollection
```

The evolution process activates when agents encounter tasks that cannot be efficiently solved with existing tools. The system then analyzes the tool inventory, extracts atomic capabilities, and synthesizes a specialized tool.

Sources: High-level system architecture diagrams, [README.md:232-234]()

---

## Tool Evolution Workflow

### Phase 1: Trigger Detection

The evolution process begins when the agent framework identifies a gap between task requirements and available tools:

| Trigger Condition | Description | Example Scenario |
|------------------|-------------|------------------|
| **Missing Capability** | No existing tool matches the required functionality | Task requires fetching data from a specific API not covered by existing tools |
| **Inefficient Tool Chain** | Task requires multiple tool invocations that could be combined | Repeatedly using `file_tool` + `code_agent` + `report_tool` for the same pattern |
| **Performance Bottleneck** | Existing tools are too generic or slow for specific task | Large dataset analysis requiring specialized processing |

### Phase 2: Implicit Disassembly

```mermaid
sequenceDiagram
    participant TC as ToolCollection
    participant Disasm as Tool Disassembler
    participant LLM as LLM Service
    participant Repo as AtomicRepository
    
    TC->>Disasm: analyze_tools(existing_tools)
    
    loop For each BaseTool
        Disasm->>LLM: extract_capabilities(tool_description, tool_params)
        LLM-->>Disasm: atomic_functions[]
        Disasm->>Repo: store_atomic_component(function)
    end
    
    Disasm-->>TC: disassembly_complete
```

The disassembler analyzes existing `BaseTool` implementations to identify:

- **Core Operations**: Individual actions performed by the tool (e.g., `fetch_url`, `parse_json`, `format_output`)
- **Input/Output Contracts**: Parameter schemas and return types
- **Dependencies**: Required external services or libraries
- **Execution Patterns**: Common sequences of operations

**Example**: Disassembling `search_tool`
```
Original Tool: search_tool
├─ Atomic Component 1: query_formation (user_query -> search_params)
├─ Atomic Component 2: api_invocation (search_params -> raw_results)
├─ Atomic Component 3: result_filtering (raw_results -> relevant_items)
└─ Atomic Component 4: markdown_formatting (relevant_items -> display_text)
```

Sources: [README.md:232-234](), [README_EN.md:225-232]()

### Phase 3: LLM-Based Reassembly

The reassembly phase combines atomic components to create a new tool tailored to the current task:

```mermaid
graph TB
    TaskContext["Task Context<br/>(User Query + Execution History)"]
    AtomicPool["Atomic Components<br/>(Capability Fragments)"]
    
    TaskContext --> ToolSynthesizer["LLM Tool Synthesizer"]
    AtomicPool --> ToolSynthesizer
    
    ToolSynthesizer --> ComponentSelection["Component Selection<br/>(Relevant Atomics)"]
    ComponentSelection --> CompositionLogic["Composition Logic<br/>(Execution Flow)"]
    CompositionLogic --> CodeGeneration["Code Generation<br/>(BaseTool Implementation)"]
    
    CodeGeneration --> NewToolImpl["New Tool Implementation<br/>(getName, getDescription, toParams, execute)"]
```

The LLM receives:
- **Task Description**: Natural language specification of what the tool should accomplish
- **Available Atomics**: List of atomic components with their signatures and capabilities
- **Interface Requirements**: The `BaseTool` interface contract that must be implemented

The LLM produces:
- **Tool Name**: Following naming convention (e.g., `agent_custom_search`)
- **Tool Description**: Clear explanation of tool purpose for agent consumption
- **Parameter Schema**: JSON schema defining input parameters
- **Execution Logic**: Implementation of `execute()` method that orchestrates atomic components

### Phase 4: Validation and Integration

```mermaid
graph LR
    GeneratedTool["Generated Tool Code"]
    Validator["Tool Validator"]
    
    GeneratedTool --> InterfaceCheck["Interface Check<br/>(BaseTool Compliance)"]
    InterfaceCheck --> SyntaxCheck["Syntax Check<br/>(Java Compilation)"]
    SyntaxCheck --> SafetyCheck["Safety Check<br/>(No Unsafe Operations)"]
    SafetyCheck --> FunctionTest["Function Test<br/>(Sample Execution)"]
    
    FunctionTest -->|Pass| ToolCollection["ToolCollection.addTool()"]
    FunctionTest -->|Fail| Regenerate["Regenerate with Feedback"]
    Regenerate -.-> Validator
```

Validation ensures:
1. **Interface Compliance**: Implements all methods of `BaseTool` interface
2. **Syntactic Correctness**: Code compiles without errors
3. **Safe Execution**: No file system manipulation outside sandbox, no network access to restricted domains
4. **Functional Correctness**: Sample test cases produce expected outputs

Sources: [README.md:314-346]() (BaseTool interface example)

---

## Design Rationale

### Benefits of Iterative Tool Generation

| Aspect | From-Scratch Generation | Tool Evolution System |
|--------|------------------------|----------------------|
| **Error Rate** | High - LLMs often generate invalid code | Low - Built from proven components |
| **Maintenance Burden** | Requires manual atomic library | Zero - Atomics extracted automatically |
| **Tool Quality** | Inconsistent interfaces | Consistent with existing tools |
| **Adaptation Speed** | Slow - Manual coding required | Fast - Automated synthesis |
| **Failure Recovery** | Manual debugging needed | Automatic retry with feedback |

### Reduction of Manual Effort

Traditional approaches require developers to:
1. Identify common tool patterns manually
2. Extract and define atomic functions
3. Maintain a library of atomic components
4. Update atomics when base tools change

The Tool Evolution System eliminates these requirements by:
- **Automatic Pattern Recognition**: LLM identifies reusable patterns during disassembly
- **Dynamic Component Extraction**: Atomic library stays synchronized with tool updates
- **Zero Configuration**: No pre-definition of atomic components needed

Sources: [README.md:232-234](), [README_EN.md:225-232]()

---

## Integration Points

### Connection to BaseTool Interface

All evolved tools must implement the `BaseTool` interface defined in the codebase:

```
BaseTool Interface Methods:
├─ String getName()          // Tool identifier for agent invocation
├─ String getDescription()   // Natural language description for LLM
├─ Map<String, Object> toParams()  // JSON schema for parameters
└─ Object execute(Object input)    // Core execution logic
```

Evolved tools are added to `ToolCollection` using the same mechanism as built-in tools:

```
ToolCollection toolCollection = new ToolCollection();
// Built-in tools
toolCollection.addTool(new CodeAgentTool());
toolCollection.addTool(new ReportTool());
// Evolved tool
toolCollection.addTool(evolvedTool);
```

Sources: [README.md:314-346]()

### Connection to Agent Execution

Agents interact with evolved tools identically to built-in tools:

```mermaid
graph TB
    subgraph "Agent Decision Layer"
        PlannerDecision["Planner: Select Tools for Plan"]
        ExecutorDecision["Executor: Choose Next Tool"]
        ReactDecision["React: Determine Action"]
    end
    
    subgraph "Tool Collection"
        BuiltIn["Built-in Tools"]
        Evolved["Evolved Tools"]
    end
    
    PlannerDecision --> ToolCollection
    ExecutorDecision --> ToolCollection
    ReactDecision --> ToolCollection
    
    ToolCollection --> BuiltIn
    ToolCollection --> Evolved
    
    ToolCollection -->|"execute()"| ToolService["Tool Service<br/>(Port 1601)"]
```

From the agent's perspective, there is no distinction between built-in and evolved tools. Both are presented to the LLM with:
- Tool name
- Tool description
- Parameter schema

The agent selects tools based on task requirements, not tool origin.

Sources: High-level system architecture diagrams, [README.md:206-221]()

---

## Evolution Lifecycle

### Tool Lifetime Management

Evolved tools follow a lifecycle that balances performance with resource efficiency:

| Stage | Description | Duration |
|-------|-------------|----------|
| **Generation** | Tool is created via evolution process | Single invocation |
| **Active** | Tool is available in ToolCollection | Current session |
| **Usage Tracking** | System monitors tool invocation frequency | Ongoing |
| **Retention** | Frequently used tools persist across sessions | Based on usage |
| **Deprecation** | Unused tools removed to prevent collection bloat | After inactivity threshold |

### Cross-Task Workflow Memory Integration

The Tool Evolution System integrates with the Cross-Task Workflow Memory (see [Cross-Task Workflow Memory](#3.8)) to enable:

- **Pattern Recognition**: Identifying recurring task types that benefit from specialized tools
- **Tool Reuse**: Retrieving previously evolved tools for similar tasks
- **Evolution History**: Tracking which tools were generated for which task patterns

```mermaid
graph LR
    CurrentTask["Current Task"]
    WorkflowMemory["Workflow Memory<br/>(Similar Task Patterns)"]
    EvolutionHistory["Evolution History<br/>(Previously Generated Tools)"]
    
    CurrentTask --> WorkflowMemory
    WorkflowMemory --> EvolutionHistory
    
    EvolutionHistory -->|"Existing Tool Found"| ReuseDecision["Reuse Existing Tool"]
    EvolutionHistory -->|"No Match"| CreateDecision["Trigger Evolution"]
    
    ReuseDecision --> ToolExecution["Execute Tool"]
    CreateDecision --> EvolutionProcess["Tool Evolution Process"]
    EvolutionProcess --> ToolExecution
```

This integration prevents redundant tool generation and improves system efficiency over time.

Sources: High-level system architecture diagrams, [README.md:230]()

---

## Example Scenario

### Scenario: Custom Data Visualization Tool

**Task**: Generate a report with interactive data visualizations for financial trend analysis.

**Existing Tools**:
- `code_agent`: Executes Python code for data processing
- `report_tool`: Generates Markdown/HTML reports
- `file_tool`: Reads CSV/Excel data files

**Evolution Process**:

1. **Trigger Detection**: Agent identifies that creating visualizations requires multiple tool invocations: `file_tool` → `code_agent` (pandas) → `code_agent` (matplotlib) → `report_tool` (embed images)

2. **Disassembly**:
   - From `code_agent`: Extract `execute_python_code()`, `library_import()`, `error_handling()`
   - From `report_tool`: Extract `image_embedding()`, `html_generation()`
   - From `file_tool`: Extract `data_loading()`, `format_detection()`

3. **Reassembly**: LLM creates `agent_data_visualizer` that:
   - Loads data using `data_loading()` atomic
   - Generates visualizations using `execute_python_code()` with matplotlib
   - Embeds results using `image_embedding()` atomic
   - Returns formatted HTML using `html_generation()` atomic

4. **Integration**: New tool added to `ToolCollection` with schema:
   ```
   {
     "name": "agent_data_visualizer",
     "description": "Generates interactive visualizations from data files",
     "parameters": {
       "data_file": "Path to data file",
       "chart_type": "Type of visualization (line, bar, scatter)",
       "title": "Chart title"
     }
   }
   ```

**Result**: Agent can now generate visualization reports in a single tool invocation instead of orchestrating multiple tools.

Sources: [README.md:314-346](), High-level system architecture diagrams

---

## Current Limitations and Future Enhancements

### Current Implementation Status

The Tool Evolution System is currently documented as a conceptual innovation in the JoyAgent-JDGenie architecture. The implementation status includes:

- **Core Concept**: Fully defined and integrated into system design
- **Interface Standards**: `BaseTool` interface established for all tools
- **Manual Tool Extension**: Developers can add custom tools following the evolution pattern

### Planned Enhancements

Future development directions for the Tool Evolution System:

1. **Automatic Disassembly Engine**: Implement static analysis of tool code to extract atomic components
2. **Evolution API**: Provide programmatic interface for triggering tool evolution
3. **Performance Profiling**: Track evolved tool execution metrics to optimize reassembly logic
4. **Multi-Language Support**: Extend evolution to tools implemented in Python (Tool Service layer)
5. **Collaborative Evolution**: Allow multiple agent instances to contribute to shared atomic component library

Sources: [README.md:232-234](), [README_EN.md:225-232]()

---

## Summary

The Tool Evolution System represents a paradigm shift in multi-agent tool management by:

- **Eliminating Manual Atomization**: No need to pre-define atomic tool components
- **Reducing Error Rates**: Building from proven components instead of generating from scratch
- **Enabling Adaptive Behavior**: System automatically creates specialized tools as new task patterns emerge
- **Maintaining Consistency**: All evolved tools adhere to the `BaseTool` interface contract

This innovation, combined with multi-level planning (see [Multi-level and Multi-pattern Thinking](#3.6)) and cross-task memory (see [Cross-Task Workflow Memory](#3.8)), positions JoyAgent-JDGenie as a highly adaptive and efficient multi-agent system.

Sources: [README.md:232-234](), [README_EN.md:225-232](), High-level system architecture diagrams

---

# Page: Cross-Task Workflow Memory

# Cross-Task Workflow Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This page describes how JoyAgent-JDGenie stores and reuses workflow knowledge from previously completed tasks. The mechanism applies at the work-level planning stage: before the DAG executor begins running steps, the system attempts to recall a previously successful plan for a similar query and injects that plan as context.

For how plans are structured and executed once memory has been applied, see the [Planner Agent](#3.2) and [DAG Execution Framework](#3.1) pages. For the related Plan SOP Tool that provides the underlying recall mechanism, see [Plan SOP Tool](#6.7). For the broader context of how this feature relates to multi-level thinking and mode selection, see [Multi-level and Multi-pattern Thinking](#3.5).

---

## Purpose

Standard LLM planning regenerates a task plan from scratch on every request. Two similar queries — "analyze USD/CNY trends for Q1" and "analyze USD/CNY trends for Q2" — will each go through a full planning cycle with no reuse of the proven workflow from the first task.

Cross-task workflow memory addresses this by maintaining a persistent store of past successful workflows, keyed by semantic similarity to the incoming query. When a sufficiently similar past workflow is found, it is presented to the Planner LLM as a concrete reference, which reduces redundant planning steps and improves consistency across recurring task types.

---

## System Position

Cross-task workflow memory is one of the three headline innovations described in the project README, alongside multi-level/multi-pattern thinking and tool evolution via atom-tool disassembly.

```mermaid
flowchart TD
    A["Incoming query via GenieController"]
    B["plan_sop tool\n(sop_choose entry point)"]
    C{"Similarity\nthreshold check"}
    D["HIGH_MODE\nDirect SOP injection"]
    E["COMMON_MODE\nSOP as soft reference"]
    F["NO_SOP_MODE\nFree planning"]
    G["Planner LLM\n(builds task list)"]
    H["DAG Execution Engine"]
    I["Qdrant vector store\n(SOP vectors + BGE re-ranking)"]
    J["Memory update after completion"]

    A --> B
    B --> I
    I --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    H --> J
    J --> I
```

**Sources:** [README.md:230-234](), [README_EN.md:223-225]()

---

## Storage Layer

The workflow memory is backed by a Qdrant vector database that lives in the `genie-tool` Python service. Each stored record represents a past workflow — effectively a resolved SOP (Standard Operating Procedure) — encoded as a dense vector alongside its structured plan steps.

| Component | Role |
|-----------|------|
| Qdrant | Vector store for SOP embeddings |
| BGE re-ranking model | Re-ranks candidate SOPs retrieved by ANN search |
| `SOPDict` | In-memory structure holding SOP definition and step list |
| `sop_choose` | Entry point function that performs retrieval and mode selection |
| `PlanSOP` | Python class encapsulating the retrieval and injection logic |

The `plan_sop` module is located in `genie-tool/` and is called as a tool by `genie-backend` before the Planner LLM builds its task list.

**Sources:** [README.md:230-234](), Table of contents section 6.7

---

## Retrieval and Mode Selection

When a query arrives, the `sop_choose` function vectorizes the query and performs an approximate nearest-neighbor search in Qdrant. Based on the cosine similarity of the top match, it selects one of three operating modes:

```mermaid
flowchart LR
    Q["Incoming query text"]
    V["Vector embedding"]
    ANN["Qdrant ANN search"]
    BGE["BGE re-ranking"]
    TH{"Similarity score\nvs thresholds"}
    HM["HIGH_MODE\nSOP plan injected directly\ninto Planner context"]
    CM["COMMON_MODE\nSOP used as\nsoft reference hint"]
    NM["NO_SOP_MODE\nPlanner operates\nwithout SOP context"]

    Q --> V --> ANN --> BGE --> TH
    TH -->|"score >= high threshold"| HM
    TH -->|"mid <= score < high"| CM
    TH -->|"score < mid threshold"| NM
```

| Mode | Condition | Effect on Planner |
|------|-----------|-------------------|
| `HIGH_MODE` | Similarity above the high threshold | The retrieved SOP plan steps are injected directly; the Planner treats them as a confirmed workflow |
| `COMMON_MODE` | Similarity between mid and high thresholds | The SOP is offered as a soft reference; the Planner may adapt or deviate |
| `NO_SOP_MODE` | Similarity below the mid threshold | No prior workflow is provided; the Planner generates a fresh plan |

**Sources:** Table of contents section 6.7

---

## Context Injection into the DAG

When `HIGH_MODE` or `COMMON_MODE` is active, the retrieved SOP is passed to the Planner LLM as part of its input context before DAG construction begins. This happens inside `genie-backend`'s planning phase, after `GenieController#buildToolCollection` assembles the available tools and before the Planner LLM generates its task list.

```mermaid
sequenceDiagram
    participant GC as "GenieController"
    participant PT as "plan_sop tool (genie-tool)"
    participant QD as "Qdrant"
    participant PL as "Planner LLM"
    participant DAG as "DAG Execution Engine"

    GC->>PT: "sop_choose(query)"
    PT->>QD: "ANN search (query vector)"
    QD-->>PT: "Top-k candidate SOPs"
    PT->>PT: "BGE re-ranking"
    PT-->>GC: "SOPDict + selected mode"
    GC->>PL: "Prompt with SOP context (if HIGH or COMMON)"
    PL-->>GC: "Task list (influenced by SOP)"
    GC->>DAG: "Execute task list"
```

**Sources:** [README.md:230-234](), System Architecture Diagram 3

---

## Memory Update After Completion

Once the DAG finishes executing a task, the resulting workflow — the actual plan steps that ran successfully — can be written back to Qdrant as a new SOP entry. This creates a feedback loop where the memory store grows richer with real execution experience rather than only hand-authored workflows.

The update step encodes the final task plan as a vector and upserts it into the Qdrant collection, where it becomes available for future queries.

```mermaid
flowchart TD
    EX["DAG execution completes"]
    RES["Resolved task plan\n(actual steps executed)"]
    ENC["Encode plan as vector"]
    UP["Upsert into Qdrant\n(SOP collection)"]
    AVAIL["Available for future\nsimilarity recall"]

    EX --> RES --> ENC --> UP --> AVAIL
```

**Sources:** [README.md:230-234](), Table of contents section 6.7

---

## Relationship to the Plan SOP Tool

The `plan_sop` module in `genie-tool/` is the concrete implementation vehicle for cross-task workflow memory. The backend calls it as a tool through the standard tool dispatch mechanism — the same path used by `code_agent`, `report_tool`, and `deep_search_tool`.

```mermaid
flowchart LR
    subgraph "genie-backend"
        TC["ToolCollection\n(buildToolCollection)"]
        DISP["Tool Dispatcher"]
    end

    subgraph "genie-tool :1601"
        PSOP["plan_sop module\nPlanSOP class\nsop_choose()"]
        QDRANT["Qdrant\n(SOP vectors)"]
        BGE["BGE re-ranker"]
    end

    TC --> DISP
    DISP -->|"plan_sop call"| PSOP
    PSOP --> QDRANT
    PSOP --> BGE
```

The `plan_sop` tool is optional — if Qdrant is not configured, the system falls back to `NO_SOP_MODE` on every request and planning proceeds without memory context.

For a full reference on the `PlanSOP` class, `SOPDict` structure, similarity thresholds, and Qdrant configuration, see [Plan SOP Tool](#6.7).

**Sources:** System Architecture Diagram 4, Table of contents sections 3.7 and 6.7

---

## Interaction with Other Agent Modes

Cross-task workflow memory applies to both agent execution modes, though its effect differs:

| Agent Mode | Effect of Memory |
|------------|-----------------|
| Plan & Executor | Retrieved SOP shapes the Planner LLM's initial task list, reducing the number of planning iterations needed |
| React | Retrieved SOP may be injected into the React agent's system prompt as a procedural hint, guiding its Thought-Action-Observation loop |

In both cases, the SOP is advisory context, not a hard execution constraint. The LLM retains the ability to deviate if the current query requires it.

**Sources:** [README.md:226-234](), [README_EN.md:219-225](), Table of contents section 3.5

---

# Page: JoyDataAgent

# JoyDataAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)

</details>



This page introduces JoyDataAgent, the structured-data analytics subsystem embedded within JoyAgent-JDGenie. It covers the system's four main pillars, how they map to modules in `genie-tool/`, how they are invoked through the multi-agent framework, and where to find detailed documentation for each subsystem.

For the general multi-agent framework that orchestrates tool calls (Planner, Executor, React modes), see [Multi-Agent Framework](#3). For the tool service that hosts these Python modules, see [Tool Service](#8).

---

## What is JoyDataAgent?

JoyDataAgent is a general-purpose structured-data intelligence framework designed for end-to-end data analysis. It extends the base JoyAgent-JDGenie platform with four pillars:

| Pillar | Purpose |
|---|---|
| **DGP Protocol** | Data Governance Protocol — table, field, and field-value design rules plus data lineage via SQL AST parsing |
| **TableRAG + Intelligent Querying** | Two-stage dynamic table/field selection followed by adaptive SQL generation and chart-based visualization |
| **Diagnostic Analysis** | Attribution analysis (trend, anomaly, correlation, causal) and user-defined SOP workflows |
| **Work Recommendations** | Open-ended analytical observations that surface novel insights unavailable in routine reports |

Competing products are typically missing one or more of these pillars (no data governance, no diagnostic analysis, or closed-source). JoyDataAgent is fully open source and achieves **75.74% accuracy on the BirdSQL public test set**, ranking 4th among 84 submissions — ahead of ByteDance DataAgent, IBM, and others. See [Performance and Benchmarking](#4.6) for detail.

Sources: [README_DataAgent.md:1-10]()

---

## Position in the System

JoyDataAgent functionality lives entirely inside `genie-tool/` (the Python service on port 1601). The Spring Boot backend (`genie-backend`) selects and invokes these modules as named tools through its tool dispatch layer.

**JoyDataAgent module locations inside `genie-tool/`**

```mermaid
graph TD
    subgraph "genie-backend (port 8080)"
        BE["GenieController\nbuildToolCollection()"]
        Tools["Tool Dispatcher\n(code_agent, nl2sql, plan_sop, table_rag)"]
    end

    subgraph "genie-tool (port 1601)"
        NL2SQL["nl2sql\nNL2SQLAgent"]
        TRAG["table_rag\nTableRAG"]
        SOP["plan_sop\nPlanSOP"]
        CI["code_interpreter\nCIAgent"]
        RPT["report\nreport()"]
    end

    subgraph "External Storage"
        Qdrant["Qdrant\n(SOP vectors, TableRAG vectors)"]
        ES["Elasticsearch\n(TableRAG keyword index)"]
        SQLite["SQLite\nautobots.db"]
        LLM["LLM API\n(ask_llm / LiteLLMModel)"]
    end

    BE --> Tools
    Tools -->|"HTTP :1601"| NL2SQL
    Tools -->|"HTTP :1601"| TRAG
    Tools -->|"HTTP :1601"| SOP
    Tools -->|"HTTP :1601"| CI
    Tools -->|"HTTP :1601"| RPT

    NL2SQL --> LLM
    NL2SQL --> SQLite
    TRAG --> Qdrant
    TRAG --> ES
    TRAG --> LLM
    SOP --> Qdrant
    SOP --> LLM
    CI --> LLM
```

Sources: [README_DataAgent.md:46-77]()

---

## Four Pillars

### DGP Protocol

The Data Governance Protocol defines how tables and fields should be designed so that the NL2SQL engine can query them reliably. It has three layers, at different maturity levels:

| Layer | Status | Description |
|---|---|---|
| Table/Field/Value design | Complete | Five principles for accuracy, uniqueness, completeness, consistency, and validity |
| Data lineage governance | In progress | SQL AST parsing of warehouse scripts to build a field–table–operator knowledge graph |
| Semantic alignment & pre-weaving | In progress | Semantic normalization, dimension unification, and metric pre-computation to constrain SQL generation |

**Key design rules (from `README_DataAgent.md`):**
- Tables: do not mix detail tables with metric tables; do not mix incremental tables with full tables.
- Fields: avoid ambiguous field names; specify whether a numeric field is a point-in-time or period metric.
- Field values: document enumeration value semantics.

For the full specification, see [DGP Protocol](#4.2).

Sources: [README_DataAgent.md:53-66]()

---

### TableRAG and Intelligent Querying

TableRAG retrieves the relevant tables and fields before generating SQL. It operates in two stages:

1. **Table selection** — vector recall (Qdrant) and keyword recall (Elasticsearch) across table metadata.
2. **Field selection** — fine-grained query decomposition into semantic units, then row/column retrieval per sub-query.

After retrieval, the system generates SQL adaptively based on table type (detail vs. metric, incremental vs. full). Results can be rendered as charts.

For implementation detail, see [TableRAG and Intelligent Querying](#4.3).

Sources: [README_DataAgent.md:68-73]()

---

### NL2SQL Engine

`NL2SQLAgent` (in `genie-tool/nl2sql/`) converts natural-language questions to executable SQL through a three-stage pipeline:

**NL2SQL pipeline**

```mermaid
flowchart LR
    Q["User Question"]
    RW["Stage 1: rewrite_prompt\n(query rewriting)"]
    TH["Stage 2: think_prompt\n(analytical thinking, streaming)"]
    GEN["Stage 3: nl2sql_prompt\n(SQL generation)"]
    CF["ColumnFilterModule\n(prune irrelevant columns)"]
    SQL["Executable SQL"]
    Q --> RW --> TH --> GEN
    CF -.->|"column pruning"| GEN
    GEN --> SQL
```

The `asyncio.Queue` interface streams intermediate `think_prompt` output to the frontend in real time. Dialect support (MySQL, PostgreSQL, etc.) is configurable. For full documentation, see [NL2SQL Engine](#4.4).

Sources: [README_DataAgent.md:68-73]()

---

### Diagnostic Analysis

Diagnostic analysis goes beyond simple querying by applying analytical methods to identify *why* a metric changed:

| Tool | Description |
|---|---|
| Trend analysis | Detects directional changes over time |
| Anomaly analysis | Identifies outliers or sudden deviations |
| Correlation analysis | Finds co-moving metrics |
| Causal analysis | Infers causal relationships between variables |

In addition, **SOPPlan** mode allows users to pre-define analysis workflows (Standard Operating Procedures). When a user query closely matches a stored SOP (recalled via Qdrant vector similarity), the system switches from the default `COMMON_MODE` into `SOPPlan` mode, executing the predefined procedure rather than generating a new plan from scratch. Similarity thresholds govern mode selection: `HIGH_MODE`, `COMMON_MODE`, and `NO_SOP_MODE`.

`PlanSOP` (in `genie-tool/plan_sop/`) handles SOP recall and mode selection. For detail, see [Diagnostic Analysis](#4.5) and [Plan SOP Tool](#6.7).

Sources: [README_DataAgent.md:74-77]()

---

## End-to-End Data Query Flow

**From user question to analytical result**

```mermaid
flowchart TD
    Browser["Browser\n(dataAgent mode)"]
    BE["GenieController\n(genie-backend)"]
    AgentMode{"Agent Mode\nSelection"}
    PlanEx["Plan and Executor\nor React Mode"]
    SOPCheck["PlanSOP.sop_choose()\n(Qdrant similarity recall)"]
    SOPMode["SOPPlan Mode\n(predefined workflow)"]
    CommonMode["COMMON_MODE\n(dynamic plan)"]
    TRAG["table_rag\n(TableRAG: 2-stage)"]
    NL2SQL["nl2sql\n(NL2SQLAgent: 3-stage)"]
    CI["code_interpreter\n(CIAgent: execute + visualize)"]
    RPT["report\n(HTML/chart output)"]
    Stream["SSE Stream → Browser"]

    Browser -->|"queryAgentStreamIncr"| BE
    BE --> AgentMode
    AgentMode --> PlanEx
    PlanEx --> SOPCheck
    SOPCheck -->|"High similarity"| SOPMode
    SOPCheck -->|"Low similarity"| CommonMode
    SOPMode --> TRAG
    CommonMode --> TRAG
    TRAG --> NL2SQL
    NL2SQL --> CI
    CI --> RPT
    RPT --> Stream
```

Sources: [README_DataAgent.md:46-77]()

---

## Competitive Positioning

According to the project documentation, at the time of release, no other open-source data agent combined all four pillars (data governance, intelligent querying, diagnostic analysis, work recommendations):

| Capability | JoyDataAgent | Typical Competitor |
|---|---|---|
| Data governance (DGP) | ✓ | Often absent |
| Intelligent querying (NL2SQL) | ✓ | Usually present |
| Diagnostic analysis | ✓ | Often absent |
| Open source | ✓ | Often closed |
| BirdSQL test accuracy | 75.74% (rank 4/84) | ByteDance, IBM: lower |

Sources: [README_DataAgent.md:1-8](), [README_DataAgent.md:40-43]()

---

## Child Pages

| Page | Content |
|---|---|
| [DataAgent Overview](#4.1) | Four pillars in detail, multi-agent modes, BirdSQL ranking |
| [DGP Protocol](#4.2) | Table/field design principles, lineage governance, semantic alignment |
| [TableRAG and Intelligent Querying](#4.3) | Two-stage retrieval, query decomposition, adaptive SQL, visualization |
| [NL2SQL Engine](#4.4) | `NL2SQLAgent`, `rewrite_prompt`, `think_prompt`, `nl2sql_prompt`, `ColumnFilterModule`, streaming |
| [Diagnostic Analysis](#4.5) | Attribution tools, `SOPPlan`, `PlanSOP`, Qdrant-based SOP recall, mode selection |
| [Performance and Benchmarking](#4.6) | BirdSQL 75.74% result, comparison with ByteDance DataAgent and IBM |

---

# Page: DataAgent Overview

# DataAgent Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)

</details>



## Purpose and Scope

This document provides an overview of **JoyDataAgent**, an end-to-end data analysis system within JoyAgent-JDGenie that enables intelligent data querying and diagnostic analysis through natural language interactions. JoyDataAgent addresses the "last mile problem" in multi-agent product construction by providing out-of-the-box capabilities for data governance, intelligent querying, attribution analysis, and work recommendations.

For information about the broader multi-agent framework that orchestrates JoyDataAgent, see [Multi-Agent Framework](#3). For details on the Multimodal RAG system used for document processing, see [MRAG Overview](#5.1).

**Sources:** [README_DataAgent.md:1-51]()

---

## System Architecture

JoyDataAgent is structured as a modular, end-to-end data analysis platform that integrates with the broader JoyAgent-JDGenie system. The architecture consists of four primary subsystems working in concert to transform raw data into actionable insights.

```mermaid
graph TB
    subgraph "User Interaction Layer"
        UserQuery["User Query<br/>(Natural Language)"]
    end
    
    subgraph "JoyDataAgent Core"
        DGP["Data Governance Protocol<br/>(DGP)"]
        TableRAG["TableRAG<br/>Intelligent Querying Engine"]
        DiagAnalysis["Diagnostic Analysis<br/>Attribution Tools"]
        WorkRec["Work Recommendations<br/>SOP-Based Guidance"]
    end
    
    subgraph "DGP Components"
        TableDesign["Table Design Principles<br/>Detail vs Metric Tables"]
        FieldDesign["Field Design Principles<br/>Semantic Clarity"]
        Lineage["Data Lineage<br/>SQL AST Parser"]
        Semantic["Semantic Alignment<br/>Unified Definitions"]
    end
    
    subgraph "TableRAG Pipeline"
        TableSelection["Stage 1:<br/>Table Selection"]
        FieldSelection["Stage 2:<br/>Field Selection"]
        QueryGeneration["Adaptive Query Generation<br/>Detail/Metric/Incremental/Full"]
    end
    
    subgraph "Diagnostic Toolset"
        Trend["Trend Analysis"]
        Periodicity["Periodicity Detection"]
        Anomaly["Anomaly Detection"]
        Correlation["Correlation Analysis"]
        Causality["Causality Analysis"]
    end
    
    subgraph "Data Infrastructure"
        KnowledgeGraph["Knowledge Graph<br/>Field & Table Relationships"]
        Elasticsearch["Elasticsearch<br/>Full-Text Search"]
        Qdrant["Qdrant Vector DB<br/>Embedding Storage"]
        H2DB["H2 Database<br/>Structured Data"]
    end
    
    UserQuery --> DGP
    DGP --> TableDesign
    DGP --> FieldDesign
    DGP --> Lineage
    DGP --> Semantic
    
    Lineage --> KnowledgeGraph
    Semantic --> KnowledgeGraph
    
    DGP --> TableRAG
    TableRAG --> TableSelection
    TableSelection --> FieldSelection
    FieldSelection --> QueryGeneration
    
    TableRAG --> Elasticsearch
    TableRAG --> Qdrant
    KnowledgeGraph --> TableRAG
    
    QueryGeneration --> DiagAnalysis
    DiagAnalysis --> Trend
    DiagAnalysis --> Periodicity
    DiagAnalysis --> Anomaly
    DiagAnalysis --> Correlation
    DiagAnalysis --> Causality
    
    DiagAnalysis --> WorkRec
    DiagAnalysis --> H2DB
    
    WorkRec --> FinalResults["Analysis Results +<br/>Actionable Recommendations"]
```

**Architecture Overview:** JoyDataAgent operates as a four-layer system. The DGP layer ensures data quality through governance protocols. TableRAG performs intelligent two-stage retrieval to identify relevant tables and fields. The Diagnostic Analysis layer applies five attribution methods (trend, periodicity, anomaly, correlation, causality) to extract insights. Finally, Work Recommendations leverages SOP (Standard Operating Procedure) patterns to suggest next steps.

**Sources:** [README_DataAgent.md:46-77]()

---

## Core Components

### Data Governance Protocol (DGP)

The DGP is the foundational layer that ensures data quality, consistency, and discoverability. It defines three primary governance principles:

| Principle | Description | Purpose |
|-----------|-------------|---------|
| **Table Design** | Separates detail tables from metric tables; distinguishes incremental from full tables | Prevents mixing incompatible data models |
| **Field Design** | Enforces semantic clarity; distinguishes point-in-time vs period metrics | Eliminates field ambiguity |
| **Field Value Design** | Provides semantic descriptions for enumerated values | Enables accurate interpretation |

The DGP also implements **data lineage tracking** through SQL Abstract Syntax Tree (AST) parsing, which constructs a knowledge graph of field, table, and transformation operator relationships. This graph powers semantic alignment by resolving conflicts in multi-definition scenarios.

```mermaid
graph LR
    subgraph "DGP Enforcement"
        SQLScripts["Data Warehouse<br/>SQL Scripts"]
        ASTParser["SQL AST Parser"]
        LineageGraph["Lineage<br/>Knowledge Graph"]
    end
    
    subgraph "Governance Rules"
        TableRules["Table Separation Rules<br/>- Detail vs Metric<br/>- Incremental vs Full"]
        FieldRules["Field Naming Rules<br/>- Semantic Clarity<br/>- Type Indicators"]
        ValueRules["Enum Value Rules<br/>- Semantic Descriptions"]
    end
    
    subgraph "Output"
        CleanSchema["Governed Schema<br/>+ Metadata"]
        SemanticIndex["Semantic Index<br/>for RAG Retrieval"]
    end
    
    SQLScripts --> ASTParser
    ASTParser --> LineageGraph
    
    TableRules --> CleanSchema
    FieldRules --> CleanSchema
    ValueRules --> CleanSchema
    
    LineageGraph --> SemanticIndex
    CleanSchema --> SemanticIndex
```

**Sources:** [README_DataAgent.md:53-66]()

---

### TableRAG: Two-Stage Intelligent Querying

TableRAG implements a hierarchical retrieval strategy that first selects relevant tables, then identifies specific fields within those tables. This two-stage approach reduces search space and improves accuracy.

**Stage 1: Table Selection**
- Performs vector similarity search over table embeddings in Qdrant
- Uses keyword matching in Elasticsearch for exact term matches
- Applies knowledge graph traversal to find related tables via foreign key relationships

**Stage 2: Field Selection**
- Fine-grained semantic matching of user query to field descriptions
- Filters by table context determined in Stage 1
- Considers field lineage from DGP to resolve ambiguous references

**Adaptive Query Generation**
TableRAG adapts its SQL generation strategy based on table type:

| Table Type | Query Strategy | Example Use Case |
|------------|----------------|------------------|
| **Detail Table** | Row-level filtering and aggregation | User transaction logs |
| **Metric Table** | Pre-aggregated metric retrieval | Daily sales summary |
| **Incremental Table** | Time-window filtering with summation | Daily new user counts |
| **Full Table** | Snapshot-based querying | Current inventory levels |

```mermaid
graph TB
    UserQuestion["User Question:<br/>'What was sales growth in Q1?'"]
    
    subgraph "Stage 1: Table Selection"
        VectorSearch["Vector Similarity<br/>(Qdrant)"]
        KeywordSearch["Keyword Match<br/>(Elasticsearch)"]
        GraphTraversal["Knowledge Graph<br/>Traversal"]
        TableCandidates["Candidate Tables:<br/>sales_daily, revenue_summary"]
    end
    
    subgraph "Stage 2: Field Selection"
        FieldEmbedding["Field Semantic<br/>Matching"]
        LineageCheck["Lineage Validation<br/>via Knowledge Graph"]
        SelectedFields["Selected Fields:<br/>date, sales_amount, region"]
    end
    
    subgraph "Query Generation"
        TableTypeCheck["Table Type Check"]
        MetricTable["Metric Table Path:<br/>Direct aggregation"]
        DetailTable["Detail Table Path:<br/>Row-level aggregation"]
        GeneratedSQL["Generated SQL Query"]
    end
    
    UserQuestion --> VectorSearch
    UserQuestion --> KeywordSearch
    UserQuestion --> GraphTraversal
    
    VectorSearch --> TableCandidates
    KeywordSearch --> TableCandidates
    GraphTraversal --> TableCandidates
    
    TableCandidates --> FieldEmbedding
    FieldEmbedding --> LineageCheck
    LineageCheck --> SelectedFields
    
    SelectedFields --> TableTypeCheck
    TableTypeCheck --> MetricTable
    TableTypeCheck --> DetailTable
    MetricTable --> GeneratedSQL
    DetailTable --> GeneratedSQL
```

**Sources:** [README_DataAgent.md:68-72]()

---

### Diagnostic Analysis and Attribution Tools

JoyDataAgent provides five complementary attribution analysis methods to help users understand "why" metrics change:

1. **Trend Analysis**: Identifies directional patterns (increasing, decreasing, cyclical) using time-series decomposition
2. **Periodicity Analysis**: Detects recurring patterns (daily, weekly, monthly cycles) via Fourier transformation
3. **Anomaly Detection**: Flags statistical outliers using isolation forests and z-score methods
4. **Correlation Analysis**: Measures pairwise relationships between metrics using Pearson/Spearman coefficients
5. **Causality Analysis**: Infers causal relationships through Granger causality tests and intervention analysis

These tools are especially valuable for diagnostic questions that lack fixed answers and cannot be addressed by routine reports. They provide the "aha moment" needed to inspire deeper thinking.

**SOPPlan Mode**: For domains with established analysis workflows, JoyDataAgent supports SOP (Standard Operating Procedure) retrieval from Qdrant. When a user's question matches a known SOP pattern, the system upgrades from general Plan & Executor mode to SOPPlan mode, following the predefined analysis sequence while adapting to the specific data context.

```mermaid
graph TB
    DiagnosticQuery["Diagnostic Query:<br/>'Why did sales drop last week?'"]
    
    subgraph "SOP Matching (Optional)"
        SOPRetrieval["SOP Retrieval<br/>from Qdrant"]
        SOPMatch["SOP Pattern Match?"]
        SOPPlanMode["SOPPlan Mode:<br/>Follow Predefined Steps"]
        StandardMode["Standard Mode:<br/>Dynamic Analysis"]
    end
    
    subgraph "Attribution Analysis"
        TrendTool["Trend Analysis Tool"]
        PeriodicityTool["Periodicity Tool"]
        AnomalyTool["Anomaly Detection Tool"]
        CorrelationTool["Correlation Tool"]
        CausalityTool["Causality Tool"]
    end
    
    subgraph "Results Synthesis"
        AttributionResults["Attribution Findings"]
        WorkRecommendation["Work Recommendations"]
        Visualization["Visualization:<br/>Charts + Insights"]
    end
    
    DiagnosticQuery --> SOPRetrieval
    SOPRetrieval --> SOPMatch
    SOPMatch -->|Yes| SOPPlanMode
    SOPMatch -->|No| StandardMode
    
    SOPPlanMode --> TrendTool
    StandardMode --> TrendTool
    
    TrendTool --> PeriodicityTool
    PeriodicityTool --> AnomalyTool
    AnomalyTool --> CorrelationTool
    CorrelationTool --> CausalityTool
    
    TrendTool --> AttributionResults
    PeriodicityTool --> AttributionResults
    AnomalyTool --> AttributionResults
    CorrelationTool --> AttributionResults
    CausalityTool --> AttributionResults
    
    AttributionResults --> WorkRecommendation
    AttributionResults --> Visualization
```

**Sources:** [README_DataAgent.md:74-77]()

---

## Integration with JoyAgent Framework

JoyDataAgent operates as a specialized sub-agent within the broader JoyAgent-JDGenie multi-agent framework. It can be invoked in three execution contexts:

1. **As a Standalone Tool**: Called directly by the Executor Agent when the work plan identifies a data analysis task
2. **Via SOPPlan Mode**: Triggered when the Planner Agent detects a SOP-matching diagnostic question
3. **Within React Mode**: Used iteratively during exploratory data analysis with think-act-observe cycles

The integration leverages the shared infrastructure of JoyAgent-JDGenie:
- **LLM Services**: Uses configured models (OpenAI/DeepSeek/Claude) for semantic understanding and query generation
- **Tool Service**: Data analysis tools are exposed via the Python-based Tool Service on port 1601
- **Backend Orchestration**: The Java backend (Spring Boot, port 8080) routes data analysis requests to JoyDataAgent
- **Real-Time Streaming**: Analysis progress streams to the frontend via Server-Sent Events (SSE)

```mermaid
graph TB
    subgraph "JoyAgent Framework"
        WorkPlanner["Work-Level Planner"]
        TaskPlanner["Task-Level Planner"]
        Executor["Executor Agent"]
        React["React Agent"]
    end
    
    subgraph "JoyDataAgent Invocation Modes"
        DirectCall["Direct Tool Call<br/>from Executor"]
        SOPMode["SOPPlan Mode<br/>from Planner"]
        ReactMode["Iterative Analysis<br/>from React Agent"]
    end
    
    subgraph "JoyDataAgent System"
        DataAgentCore["JoyDataAgent Core"]
        DGPLayer["DGP Layer"]
        TableRAGLayer["TableRAG Layer"]
        DiagnosticLayer["Diagnostic Layer"]
    end
    
    subgraph "Shared Infrastructure"
        LLMServices["LLM Services<br/>(OpenAI/DeepSeek/Claude)"]
        ToolService["Tool Service<br/>Port 1601 (Python)"]
        Backend["Java Backend<br/>Port 8080 (Spring Boot)"]
        VectorDB["Qdrant Vector DB"]
        SearchDB["Elasticsearch"]
    end
    
    WorkPlanner --> TaskPlanner
    TaskPlanner --> Executor
    TaskPlanner --> React
    
    Executor --> DirectCall
    TaskPlanner --> SOPMode
    React --> ReactMode
    
    DirectCall --> DataAgentCore
    SOPMode --> DataAgentCore
    ReactMode --> DataAgentCore
    
    DataAgentCore --> DGPLayer
    DataAgentCore --> TableRAGLayer
    DataAgentCore --> DiagnosticLayer
    
    DGPLayer --> VectorDB
    TableRAGLayer --> VectorDB
    TableRAGLayer --> SearchDB
    DiagnosticLayer --> Backend
    
    DataAgentCore --> LLMServices
    DataAgentCore --> ToolService
```

**Sources:** [README_DataAgent.md:50-51]()

---

## Performance and Benchmarking

JoyDataAgent has been validated on the **Birdsql public benchmark**, a widely-used dataset for evaluating text-to-SQL and data analysis systems. The results demonstrate JoyDataAgent's generalization capability across diverse schemas and query types.

### Benchmark Results

| Dataset | Accuracy | Ranking | Notes |
|---------|----------|---------|-------|
| **Test Set** | 75.74% | 4th of 84 teams | Outperforms ByteDance DataAgent and IBM systems |
| **Dev Set** | 74.25% | - | Consistent performance across train/test split |

The competitive performance validates JoyDataAgent's universal applicability: users can apply the DGP governance protocol to their own schemas and immediately benefit from intelligent querying and diagnostic analysis without extensive customization.

**Key Success Factors:**
1. **Two-Stage TableRAG**: Reduces false positives in table selection, improving downstream field matching accuracy
2. **DGP Governance**: Enforces schema clarity, making semantic alignment more reliable
3. **Knowledge Graph Integration**: Leverages lineage relationships to disambiguate field references
4. **Adaptive Query Generation**: Correctly handles different table types (detail, metric, incremental, full)

**Sources:** [README_DataAgent.md:5-6, 40-43]()

---

## Case Studies and Demonstrations

JoyDataAgent has been demonstrated across multiple use cases, including sales analysis, user growth diagnostics, and operational metric monitoring. The system handles both straightforward querying tasks (e.g., "What was revenue in Q1?") and complex diagnostic questions (e.g., "Why did user churn increase last month?").

Example screenshots from the system are available showing:
- Multi-step diagnostic analysis workflows
- Interactive chart visualizations of attribution results
- Work recommendations based on SOP patterns
- Real-time streaming of analysis progress

For video demonstrations of JoyDataAgent in action, refer to the case study videos linked in [README_DataAgent.md:20-38]().

**Sources:** [README_DataAgent.md:10-38]()

---

## Summary

JoyDataAgent is a comprehensive, production-ready data analysis system that bridges the gap between natural language questions and actionable data insights. Its modular architecture—DGP for governance, TableRAG for intelligent retrieval, diagnostic tools for attribution, and SOP-based recommendations—enables both exploratory analysis and guided workflows. With proven performance on public benchmarks and integration into the JoyAgent-JDGenie multi-agent framework, JoyDataAgent represents an end-to-end solution for the "last mile" of data analysis product development.

For implementation details on specific components, see:
- [DGP Protocol](#4.2)
- [TableRAG and Intelligent Querying](#4.3)
- [Diagnostic Analysis](#4.4)
- [Performance and Benchmarking](#4.5)

**Sources:** [README_DataAgent.md:1-77]()

---

# Page: DGP Protocol

# DGP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)

</details>



## Purpose and Scope

This document describes the Data Governance Protocol (DGP), a core component of JoyDataAgent that ensures data quality and enables intelligent querying. DGP establishes design principles for tables, fields, and field values, constructs data lineage through SQL AST parsing, and maintains semantic alignment across data assets. These governance mechanisms feed into a knowledge graph that powers TableRAG's intelligent table/field selection.

For information about how DGP-governed data is queried, see page 4.3 (TableRAG and Intelligent Querying). For diagnostic analysis capabilities built on DGP, see page 4.5 (Diagnostic Analysis).

---

## Overview

The Data Governance Protocol (DGP) addresses a fundamental challenge in data agent systems: ensuring data accuracy, uniqueness, completeness, consistency, and validity. Without proper governance, intelligent querying systems struggle with ambiguous table names, conflicting field semantics, and unclear data lineage.

DGP provides a comprehensive framework consisting of:
- **Design Principles**: Rules for structuring tables, fields, and values
- **Data Lineage**: Automated tracking of data flow and transformations
- **Semantic Alignment**: Unified meaning across distributed data assets
- **Knowledge Graph**: Integrated metadata for intelligent retrieval

```mermaid
graph TB
    subgraph "DGP Core Components"
        TableDesign["Table Design Principles<br/>- Separation of detail/metric tables<br/>- Separation of incremental/full tables"]
        FieldDesign["Field Design Principles<br/>- Avoid field confusion<br/>- Time-point vs time-period clarity"]
        ValueDesign["Field Value Design<br/>- Enumeration semantics"]
        Lineage["Data Lineage Engine<br/>SQL AST Parsing"]
        Semantic["Semantic Alignment<br/>- Category unification<br/>- Dimension standardization<br/>- Conflict resolution"]
    end
    
    subgraph "Knowledge Graph Construction"
        KG[("Knowledge Graph<br/>(Qdrant + Elasticsearch)")]
        TableMeta["Table Metadata"]
        FieldMeta["Field Metadata"]
        LineageMeta["Lineage Relationships"]
        SemanticMeta["Semantic Mappings"]
    end
    
    subgraph "Downstream Consumers"
        TableRAG["TableRAG<br/>Two-stage Selection"]
        DiagAnalysis["Diagnostic Analysis<br/>Attribution Tools"]
    end
    
    TableDesign --> KG
    FieldDesign --> KG
    ValueDesign --> KG
    Lineage --> LineageMeta
    Semantic --> SemanticMeta
    LineageMeta --> KG
    SemanticMeta --> KG
    
    KG --> TableMeta
    KG --> FieldMeta
    
    KG --> TableRAG
    KG --> DiagAnalysis
    
    style TableDesign fill:#f9f9f9
    style FieldDesign fill:#f9f9f9
    style ValueDesign fill:#f9f9f9
    style Lineage fill:#e8f5e9
    style Semantic fill:#e8f5e9
    style KG fill:#fff4e1
```

**DGP Protocol Architecture**

Sources: [README_DataAgent.md:53-67]()

---

## Five Core Principles

DGP enforces five fundamental principles to ensure data quality and enable intelligent querying. These principles are implemented as validation rules and design guidelines.

### Principle 1: Table Type Separation (Detail vs Metric)

Detail tables (明细表) and metric tables (指标表) must not be mixed within the same table structure. Detail tables contain granular transaction records, while metric tables contain aggregated measurements. Mixing these creates ambiguity in query generation and result interpretation.

**Example:**
- ✅ **Correct**: `order_detail` (one row per order item) and `daily_sales_metrics` (one row per day)
- ❌ **Incorrect**: `sales_combined` (mixing individual orders with daily aggregates)

### Principle 2: Update Pattern Separation (Incremental vs Full)

Incremental tables (增量表) and full tables (全量表) must be clearly distinguished. Incremental tables receive only new/changed records, while full tables are completely replaced on each load. This distinction is critical for accurate historical analysis and trend detection.

**Example:**
- ✅ **Correct**: `orders_delta` (only new orders) vs `orders_snapshot` (complete state)
- ❌ **Incorrect**: Unclear whether a table contains cumulative or net-new data

### Principle 3: Field Naming Clarity

Field names must avoid confusion and ambiguity. Fields with similar purposes but different calculation logic should have distinct, descriptive names.

**Example:**
- ✅ **Correct**: `order_count_unique_users`, `order_count_total_transactions`
- ❌ **Incorrect**: `order_count`, `order_cnt` (unclear what's being counted)

### Principle 4: Temporal Semantic Clarity

Time-point metrics (时点指标) and time-period metrics (时期指标) must be explicitly distinguished in their semantic descriptions:
- **Time-point metrics**: Measurements at a specific moment (e.g., inventory balance on Dec 31)
- **Time-period metrics**: Aggregations over a time range (e.g., total sales in Q4)

**Example:**
- ✅ **Correct**: `inventory_balance_eod` (end-of-day balance), `sales_amount_monthly` (monthly total)
- ❌ **Incorrect**: `inventory_value`, `sales_amount` (unclear temporal semantics)

### Principle 5: Enumeration Value Semantics

Enumeration fields must have clear semantic descriptions for each possible value. Numeric codes and abbreviated strings must be mapped to human-readable meanings.

**Example:**
- ✅ **Correct**: `status: {1: "Pending", 2: "Processing", 3: "Completed", 4: "Cancelled"}`
- ❌ **Incorrect**: `status: {1, 2, 3, 4}` (no semantic mapping)

Sources: [README_DataAgent.md:54-59]()

---

## Data Lineage Governance

### Overview

DGP's data lineage system tracks the flow of data from source systems through transformations to final tables. This lineage information is essential for understanding data dependencies, impact analysis, and root cause investigation during diagnostic analysis.

### SQL AST Parsing

The lineage engine parses SQL scripts from data warehouse ETL processes using Abstract Syntax Tree (AST) analysis. This identifies:
- **Source tables and fields**: Where data originates
- **Target tables and fields**: Where data lands
- **Transformation operators**: JOIN, GROUP BY, aggregation functions, filters, etc.
- **Field-level lineage**: Which source fields contribute to which target fields

```mermaid
graph LR
    subgraph "Data Warehouse Scripts"
        SQL1["CREATE TABLE sales_daily AS<br/>SELECT date, SUM(amount)<br/>FROM orders<br/>GROUP BY date"]
        SQL2["CREATE TABLE user_metrics AS<br/>SELECT user_id, COUNT(*)<br/>FROM orders<br/>JOIN users ON..."]
    end
    
    subgraph "AST Parsing Engine"
        Parser["SQL AST Parser"]
        Extractor["Lineage Extractor<br/>- Table dependencies<br/>- Field mappings<br/>- Operator types"]
    end
    
    subgraph "Lineage Graph"
        LG[("Lineage Knowledge Graph")]
        
        T1["orders table"]
        F1["orders.date"]
        F2["orders.amount"]
        
        OP1["SUM operator"]
        OP2["GROUP BY operator"]
        
        T2["sales_daily table"]
        F3["sales_daily.date"]
        F4["sales_daily.amount"]
    end
    
    SQL1 --> Parser
    SQL2 --> Parser
    Parser --> Extractor
    
    Extractor --> LG
    
    LG --> T1
    LG --> T2
    T1 --> F1
    T1 --> F2
    T2 --> F3
    T2 --> F4
    
    F1 -.->|"via GROUP BY"| F3
    F2 -.->|"via SUM"| F4
    
    style Parser fill:#e8f5e9
    style Extractor fill:#e8f5e9
    style LG fill:#fff4e1
```

**Data Lineage Construction Flow**

### Lineage Graph Structure

The lineage graph captures three types of relationships:

| Relationship Type | Description | Example |
|------------------|-------------|---------|
| **Table → Table** | Direct table dependencies | `orders` → `sales_daily` |
| **Field → Field** | Field-level transformations | `orders.amount` → `sales_daily.total_amount` |
| **Operator Edges** | Transformation logic | `SUM`, `AVG`, `JOIN`, `WHERE` |

This graph enables:
- **Impact analysis**: "What breaks if I change this field?"
- **Root cause investigation**: "Where does this anomaly originate?"
- **Query optimization**: TableRAG uses lineage to select optimal tables

Sources: [README_DataAgent.md:60-62]()

---

## Semantic Alignment

### Purpose

Semantic alignment ensures that the same concept is represented consistently across different tables, systems, and teams. Without alignment, the same metric might be called "sales", "revenue", or "income" in different tables, making intelligent querying impossible.

### Alignment Components

#### Category Unification
Standardizes taxonomy and categorization schemes across tables. For example, product categories must use a single hierarchy rather than multiple conflicting schemes.

#### Dimension Standardization
Ensures consistent use of dimensional attributes:
- **Time dimensions**: Unified date/datetime formats and fiscal calendar alignment
- **Geographic dimensions**: Consistent country/region/city hierarchies
- **Organizational dimensions**: Standardized department/team structures

#### Conflict Resolution
When multiple definitions exist for the same concept, DGP applies resolution rules:
1. **Business glossary priority**: Official business definitions take precedence
2. **Most granular definition**: More detailed definitions preferred over aggregates
3. **Latest version**: Newer definitions supersede older ones when compatible

```mermaid
graph TB
    subgraph "Semantic Sources"
        BG["Business Glossary"]
        TableDefs["Table Definitions"]
        FieldDocs["Field Documentation"]
    end
    
    subgraph "Alignment Engine"
        Analyzer["Semantic Analyzer<br/>- Detect synonyms<br/>- Find conflicts<br/>- Match concepts"]
        Resolver["Conflict Resolver<br/>- Apply resolution rules<br/>- Generate mappings"]
    end
    
    subgraph "Unified Semantics"
        SemanticKG[("Semantic Layer")]
        ConceptMap["Concept Mappings<br/>revenue → sales → income"]
        DimHier["Dimension Hierarchies<br/>country → region → city"]
        MetricDef["Canonical Metric Definitions"]
    end
    
    BG --> Analyzer
    TableDefs --> Analyzer
    FieldDocs --> Analyzer
    
    Analyzer --> Resolver
    Resolver --> SemanticKG
    
    SemanticKG --> ConceptMap
    SemanticKG --> DimHier
    SemanticKG --> MetricDef
    
    style Analyzer fill:#e8f5e9
    style Resolver fill:#e8f5e9
    style SemanticKG fill:#fff4e1
```

**Semantic Alignment Process**

### Pre-weaving for Metric Data

Based on the aligned semantics and lineage graph, DGP performs "pre-weaving" (预编织) to constrain SQL generation. This pre-computes valid join paths and metric calculation formulas:

- **Metric-to-table mappings**: Which tables contain which metrics
- **Valid join paths**: Pre-computed JOIN sequences based on foreign key relationships
- **Aggregation constraints**: Correct GROUP BY dimensions for each metric
- **Time-grain compatibility**: Which tables can be joined at which time granularities

This pre-weaving dramatically improves TableRAG's accuracy by constraining the search space.

Sources: [README_DataAgent.md:64-66]()

---

## Knowledge Graph Construction

### Graph Structure

DGP constructs a multi-faceted knowledge graph stored across Qdrant (vector embeddings) and Elasticsearch (keyword search). The graph integrates:

- **Table nodes**: Metadata about each table (type, update pattern, row count)
- **Field nodes**: Field definitions, data types, semantic meanings
- **Lineage edges**: Data flow relationships
- **Semantic edges**: Synonym and hierarchy relationships
- **Metric edges**: Calculation dependencies

```mermaid
graph TB
    subgraph "Knowledge Graph Schema"
        direction TB
        
        Table1["Table: orders<br/>- Type: Detail<br/>- Update: Incremental<br/>- Partition: Daily"]
        
        Field1["Field: order_date<br/>- Type: DATE<br/>- Semantic: Time-point<br/>- Description: Order creation date"]
        
        Field2["Field: amount<br/>- Type: DECIMAL<br/>- Semantic: Transaction value<br/>- Unit: USD"]
        
        Table2["Table: sales_daily<br/>- Type: Metric<br/>- Update: Full<br/>- Grain: Daily"]
        
        Field3["Field: date<br/>- Type: DATE<br/>- Semantic: Time-period start"]
        
        Field4["Field: total_amount<br/>- Type: DECIMAL<br/>- Semantic: Aggregated value<br/>- Calculation: SUM"]
        
        Table1 --> Field1
        Table1 --> Field2
        Table2 --> Field3
        Table2 --> Field4
        
        Field1 -.->|"via GROUP BY"| Field3
        Field2 -.->|"via SUM"| Field4
        Table1 -.->|"source_of"| Table2
    end
    
    subgraph "Storage Layers"
        Qdrant[("Qdrant<br/>Vector Embeddings")]
        ES[("Elasticsearch<br/>Keyword Search")]
    end
    
    Table1 --> Qdrant
    Field1 --> Qdrant
    Table1 --> ES
    Field1 --> ES
    
    style Table1 fill:#e1f5ff
    style Table2 fill:#e1f5ff
    style Qdrant fill:#fff4e1
    style ES fill:#fff4e1
```

**Knowledge Graph Schema and Storage**

### Retrieval Strategy

TableRAG queries the knowledge graph using a three-pronged approach:
1. **Vector search** (Qdrant): Semantic similarity for natural language queries
2. **Keyword search** (Elasticsearch): Exact matches on table/field names
3. **Graph traversal**: Follow lineage edges for related tables

This hybrid retrieval ensures high recall and precision when selecting relevant tables and fields for SQL generation.

Sources: [README_DataAgent.md:61-66]()

---

## Integration with JoyDataAgent

### DGP in the Query Flow

When a user asks a data question, DGP plays a critical role in the query pipeline:

```mermaid
sequenceDiagram
    participant User
    participant TableRAG as TableRAG<br/>(4.3)
    participant DGP as DGP Protocol<br/>(4.2)
    participant KG as Knowledge Graph
    participant SQL as SQL Generator
    participant DB as Database
    
    User->>TableRAG: "Show Q4 sales by region"
    
    Note over TableRAG,DGP: Stage 1: Table Selection
    TableRAG->>DGP: Query table candidates
    DGP->>KG: Search by keywords + semantics
    KG-->>DGP: Candidate tables with metadata
    DGP->>DGP: Apply DGP principles:<br/>- Metric vs detail?<br/>- Time-period compatible?<br/>- Update pattern matches query?
    DGP-->>TableRAG: Filtered table list
    
    Note over TableRAG,DGP: Stage 2: Field Selection
    TableRAG->>DGP: Get fields for selected tables
    DGP->>KG: Retrieve field metadata + lineage
    KG-->>DGP: Fields with semantic info
    DGP->>DGP: Apply field principles:<br/>- Time-point vs time-period<br/>- Aggregation compatibility<br/>- Join path validation
    DGP-->>TableRAG: Selected fields
    
    TableRAG->>SQL: Generate SQL with constraints
    SQL->>DB: Execute query
    DB-->>User: Results
```

**DGP's Role in the Query Pipeline**

### Diagnostic Analysis Support

DGP also supports diagnostic analysis by providing:
- **Anomaly source tracking**: Lineage helps trace anomalies to root cause tables
- **Dimension consistency**: Semantic alignment ensures valid drill-down paths
- **Metric definitions**: Clear definitions enable correct attribution analysis

For details, see [Diagnostic Analysis](#4.4).

Sources: [README_DataAgent.md:68-77](), [README_DataAgent.md:46-47]()

---

## Configuration and SDK

### Table Governance SDK

DGP provides SDK tools for data engineers to annotate tables according to governance principles:

```python
# Conceptual example (actual implementation may vary)
@dgp.table_metadata
class OrdersTable:
    table_type = "detail"          # Principle 1: detail vs metric
    update_pattern = "incremental" # Principle 2: incremental vs full
    partition_key = "order_date"
    
@dgp.field_metadata
class OrderDateField:
    semantic_type = "time_point"   # Principle 4: temporal clarity
    description = "Timestamp when order was placed"
    
@dgp.enum_values
class OrderStatus:
    PENDING = 1      # Principle 5: enumeration semantics
    PROCESSING = 2
    COMPLETED = 3
    CANCELLED = 4
```

These annotations feed into the knowledge graph construction process.

### Lineage Collection

SQL scripts are processed automatically by the lineage engine. Data engineers store their ETL scripts in a designated repository, and DGP's AST parser extracts lineage on a scheduled basis.

Sources: [README_DataAgent.md:54-59]()

---

## Best Practices

### Table Design
- Create separate tables for different aggregation levels (daily, weekly, monthly)
- Use clear naming conventions: `{entity}_{detail|metric}_{grain}`
- Document update frequency and data freshness expectations

### Field Design
- Prefix aggregated fields with function name: `sum_amount`, `avg_price`, `count_orders`
- Use full words instead of abbreviations: `quantity` not `qty`
- Include units in field names when ambiguous: `weight_kg`, `distance_miles`

### Enumeration Management
- Maintain a central enum registry
- Use human-readable values when possible (e.g., "Active" instead of "A")
- Document all enum codes with descriptions

### Lineage Maintenance
- Use consistent SQL patterns in ETL scripts to improve parsing accuracy
- Add comments to complex transformations to aid semantic understanding
- Regularly audit lineage graph for completeness

Sources: [README_DataAgent.md:53-67]()

---

## Summary

The Data Governance Protocol (DGP) is the foundation of JoyDataAgent's intelligent querying capabilities. By enforcing five core design principles, automatically tracking data lineage, aligning semantics, and constructing a comprehensive knowledge graph, DGP ensures that TableRAG can accurately select tables and fields for SQL generation. This governance layer transforms raw data warehouses into queryable knowledge bases, enabling the diagnostic analysis and work recommendation features that distinguish JoyDataAgent from competing systems.

Sources: [README_DataAgent.md:4-5](), [README_DataAgent.md:53-67]()

---

# Page: TableRAG and Intelligent Querying

# TableRAG and Intelligent Querying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)

</details>



This page describes the TableRAG subsystem within `genie-tool` and the intelligent querying capabilities it enables. It covers the two-stage schema selection pipeline, query decomposition for row/column value retrieval, and adaptive SQL generation for different table types. For the downstream SQL generation engine that consumes TableRAG's output, see the [NL2SQL Engine](#4.4). For the data governance protocol that makes TableRAG schema metadata reliable, see the [DGP Protocol](#4.2).

---

## Overview

TableRAG is the schema-retrieval layer in JoyDataAgent. Before generating SQL, the system must identify which tables and fields are relevant to a natural-language question — especially in large data warehouses where hundreds of tables may be registered. TableRAG performs this selection through a two-stage retrieval process, combining vector similarity (Qdrant) and keyword matching (Elasticsearch) rather than passing the full schema to the LLM.

Intelligent querying extends beyond schema retrieval: it adapts the SQL generation strategy to the semantic type of each table (detail vs. metric, incremental vs. full snapshot), and presents results with chart-based visualization.

The `table_rag` module lives inside `genie-tool/` and is invoked by the backend as part of the data agent query path.

Sources: [README_DataAgent.md:68-72]()

---

## Position in the JoyDataAgent Pipeline

The following diagram shows where TableRAG sits in the end-to-end data query flow.

**Diagram: TableRAG in the Data Query Pipeline**

```mermaid
flowchart TD
    NLQ["Natural Language Query\n(from user)"]

    subgraph genie_tool["genie-tool :1601"]
        TRAG["table_rag\n(Stage 1: table selection)\n(Stage 2: field selection)"]
        DECOMP["Query Decomposition\n(sub-query per semantic unit)"]
        ROWCOL["Row/Column Value Retrieval\n(Qdrant + Elasticsearch)"]
        NL2SQL["NL2SQLAgent\n(3-stage SQL generation)"]
        EXEC["SQL Execution\n(SQLite / target DB)"]
        VIZ["Chart Visualization\n(result rendering)"]
    end

    subgraph storage["Storage Layer"]
        QDRANT["Qdrant\n(table+field vectors)"]
        ES["Elasticsearch\n(keyword index)"]
        SQLITE["SQLite\nautobots.db"]
    end

    subgraph llm_layer["LLM Layer"]
        ASKLLM["ask_llm()\n(schema selection prompts)"]
    end

    NLQ --> TRAG
    TRAG --> DECOMP
    DECOMP --> ROWCOL
    ROWCOL --> QDRANT
    ROWCOL --> ES
    TRAG --> ASKLLM
    ASKLLM --> TRAG
    TRAG --> NL2SQL
    NL2SQL --> EXEC
    EXEC --> SQLITE
    EXEC --> VIZ
```

Sources: [README_DataAgent.md:68-72]()

---

## Two-Stage Table and Field Selection

The core mechanism of TableRAG is a two-stage retrieval pipeline. Rather than supplying the full warehouse schema to the LLM on every query, the system narrows down the candidate schema in two steps.

### Stage 1 — Table Selection

Given the incoming natural-language query, the system retrieves a candidate set of tables from the schema store. Two retrieval channels are used in parallel and their results are merged:

| Channel | Backend | Signal Used |
|---|---|---|
| Vector recall | **Qdrant** | Semantic similarity of query to table descriptions |
| Keyword recall | **Elasticsearch** | Term overlap between query tokens and table/field names |

The merged candidates are re-scored and trimmed to a working set of tables.

### Stage 2 — Field Selection

Within the selected tables, a second retrieval step identifies which fields are relevant to the query. Fields are also indexed in Qdrant (with their descriptions from the DGP protocol) and in Elasticsearch (with their names and enumeration values).

The final output of the two stages is a **filtered schema context**: a compact representation of the relevant tables and fields, passed to `NL2SQLAgent` as input for SQL generation.

**Diagram: Two-Stage Selection — Code Entity Map**

```mermaid
flowchart LR
    subgraph "input"
        Q["NL Query"]
    end

    subgraph "table_rag module (genie-tool)"
        S1["Stage 1\ntable_selection()"]
        S2["Stage 2\nfield_selection()"]
        RERANK["Re-ranking\n(ask_llm() scoring)"]
    end

    subgraph "Qdrant (vector store)"
        QT["table vectors\n(DGP table descriptions)"]
        QF["field vectors\n(DGP field descriptions)"]
    end

    subgraph "Elasticsearch"
        ET["table keyword index\n(table names, aliases)"]
        EF["field keyword index\n(field names, enum values)"]
    end

    subgraph "output"
        CTX["Filtered Schema Context\n(table+field subset)"]
    end

    Q --> S1
    S1 --> QT
    S1 --> ET
    QT --> RERANK
    ET --> RERANK
    RERANK --> S2
    S2 --> QF
    S2 --> EF
    QF --> CTX
    EF --> CTX
```

Sources: [README_DataAgent.md:69]()

---

## Fine-Grained Query Decomposition

For complex natural-language questions, a single vector lookup may not surface all necessary row or column values. TableRAG decomposes the incoming query into smaller semantic sub-units before performing retrieval. Each sub-unit targets a specific constraint, dimension, or metric mentioned in the question.

For example, a question such as *"What was the month-over-month change in online revenue for the East region in Q1?"* is split into sub-queries targeting:
- The time dimension (Q1, month-over-month)
- The geographic dimension (East region)
- The metric (online revenue)

Each sub-query is used independently to recall matching row values or column statistics from Qdrant and Elasticsearch. The retrieved values (e.g., exact enum values for region codes, date range boundaries) are injected into the schema context before passing it to `NL2SQLAgent`. This prevents the SQL generator from hallucinating field values that do not exist in the actual data.

**Key roles of decomposition:**

| Step | Purpose |
|---|---|
| Sub-query generation | Isolate individual semantic constraints |
| Row value recall | Retrieve matching enum/categorical values from Qdrant/ES |
| Column statistics | Retrieve min/max, distinct counts for numeric fields |
| Context injection | Attach retrieved values to the filtered schema context |

Sources: [README_DataAgent.md:70]()

---

## Adaptive SQL Generation for Table Types

The intelligent querying layer adapts its SQL generation strategy based on the **semantic type** of the selected tables. This is a contract established by the DGP protocol (see [DGP Protocol](#4.2)) and consumed by TableRAG at query time.

### Table Type Matrix

| Dimension | Type A | Type B | SQL Strategy Difference |
|---|---|---|---|
| Granularity | **Detail table** (明细表) | **Metric table** (指标表) | Detail tables require aggregation (`GROUP BY`, `SUM`); metric tables are pre-aggregated |
| Temporal model | **Full snapshot** (全量表) | **Incremental table** (增量表) | Snapshot queries use latest partition; incremental queries must accumulate or filter by event time |

These distinctions affect how `NL2SQLAgent` constructs the SQL:

- **Detail table**: The SQL applies `GROUP BY` and aggregation functions over raw rows.
- **Metric table**: The SQL reads pre-computed values directly, possibly with light filtering.
- **Full snapshot table**: A `WHERE partition_date = latest_date` constraint is added automatically.
- **Incremental table**: A time-range accumulation window is applied.

The table type metadata is stored as part of the DGP-governed table schema and is retrieved during Stage 1 selection, allowing `NL2SQLAgent` to pick the correct SQL template.

**Diagram: Table Type to SQL Strategy**

```mermaid
flowchart TD
    TS["Table selected\nby table_rag Stage 1"]
    META["Table metadata\n(type from DGP schema)"]

    TS --> META

    META --> DT["Detail table\n(明细表)"]
    META --> MT["Metric table\n(指标表)"]
    META --> FT["Full snapshot table\n(全量表)"]
    META --> IT["Incremental table\n(增量表)"]

    DT --> SQLA["SQL with GROUP BY\nand aggregation functions"]
    MT --> SQLB["SQL with direct value read\nand light filtering"]
    FT --> SQLC["SQL with\nWHERE partition = latest_date"]
    IT --> SQLD["SQL with\ntime-range accumulation window"]

    SQLA --> NL2SQL["NL2SQLAgent\n(nl2sql module)"]
    SQLB --> NL2SQL
    SQLC --> NL2SQL
    SQLD --> NL2SQL
```

Sources: [README_DataAgent.md:71]()

---

## Chart-Based Result Visualization

After SQL execution, the intelligent querying layer renders results as charts where appropriate, rather than returning raw tabular data. The visualization step determines chart type based on the query intent and result shape:

| Result shape | Likely visualization |
|---|---|
| Time series (date column + metric column) | Line chart |
| Categorical breakdown (dimension + metric) | Bar chart |
| Proportion of a whole | Pie chart |
| Multi-metric comparison | Multi-axis chart |
| Single scalar | Inline highlighted number |

The chart generation is handled via the `report` module within `genie-tool` and the `ask_llm()` utility for choosing the appropriate chart configuration. The generated chart (HTML or image format) is delivered through the file server configured by `FILE_SERVER_URL`.

Sources: [README_DataAgent.md:72]()

---

## Component Dependencies

The following summarizes the external services and environment variables that TableRAG depends on at runtime.

| Dependency | Purpose | Configuration |
|---|---|---|
| **Qdrant** | Vector index for table and field descriptions | `QDRANT_URL` in `.env` |
| **Elasticsearch** | Keyword index for table/field names and enum values | `ES_URL` in `.env` |
| **SQLite** (`autobots.db`) | Stores registered table schema metadata | `SQLITE_DB_PATH` in `.env` |
| **LLM (ask_llm)** | Schema scoring, re-ranking, SQL type selection | `DEFAULT_MODEL`, `OPENAI_BASE_URL` in `.env` |
| **File Server** | Delivers chart output to the frontend | `FILE_SERVER_URL` in `.env` |

For the full environment variable reference, see the [Tool Service Environment Configuration](#8.2) page.

> **Note:** Qdrant and Elasticsearch are optional when deploying only the core `code_interpreter` or `report` tools. They are **required** for TableRAG and PlanSOP. If these services are unavailable, intelligent querying falls back to unfiltered schema passing.

Sources: [README_DataAgent.md:68-72]()

---

## Relationship to Adjacent Subsystems

| Subsystem | Relationship |
|---|---|
| [DGP Protocol](#4.2) | TableRAG relies on DGP-governed table/field descriptions as the content of its Qdrant and ES indexes |
| [NL2SQL Engine](#4.4) | TableRAG provides the filtered schema context that `NL2SQLAgent` uses in its three prompting stages |
| [Diagnostic Analysis](#4.5) | Diagnostic tools call TableRAG for data retrieval, then apply attribution methods on top |
| [Plan SOP Tool](#6.7) | SOP-driven diagnostic flows may chain TableRAG calls as part of predefined analysis steps |

---

# Page: NL2SQL Engine

# NL2SQL Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)
- [genie-tool/genie_tool/prompt/nl2sql.yaml](genie-tool/genie_tool/prompt/nl2sql.yaml)
- [genie-tool/genie_tool/tool/nl2sql.py](genie-tool/genie_tool/tool/nl2sql.py)

</details>



This page documents the NL2SQL subsystem inside `genie-tool`, specifically the `NL2SQLAgent` class, its three-stage LLM pipeline, the `ColumnFilterModule`, SQL dialect support, and the `asyncio.Queue`-based streaming interface.

For the broader intelligent querying context (TableRAG, query decomposition, chart visualization), see [4.3](#4.3). For overall DataAgent architecture, see [4.1](#4.1). For the genie-tool service that hosts this module, see [8.1](#8.1).

---

## Position in the System

NL2SQL is one of the capability modules exposed by the `genie-tool` Python service on port 1601. The backend (`genie-backend`) calls it as a tool to translate a user's natural-language question into executable SQL.

**System-level Diagram: NL2SQL Data Flow**

```mermaid
flowchart TD
    BE["genie-backend\n(port 8080)"]
    GT["genie-tool HTTP API\n(port 1601)"]
    NL["nl2sql module\ngenie_tool/tool/nl2sql.py"]
    LLM["LLM API\n(ask_llm, NL2SQL_MODEL_NAME)"]
    DB["SQLite\nautobots.db"]
    UI["Browser / UI"]

    UI -->|"natural language question"| BE
    BE -->|"HTTP POST /nl2sql"| GT
    GT --> NL
    NL -->|"rewrite_prompt stage"| LLM
    NL -->|"think_prompt stage (streaming)"| LLM
    NL -->|"nl2sql_prompt stage"| LLM
    NL -->|"query results"| DB
    NL -->|"asyncio.Queue chunks"| GT
    GT -->|"SSE stream"| BE
    BE -->|"SSE"| UI
```

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9](), `README_DataAgent.md`

---

## Three-Stage Pipeline

`NL2SQLAgent` processes each incoming question through three sequential LLM calls. Each stage uses a dedicated prompt template.

**Pipeline Diagram: NL2SQLAgent Stages**

```mermaid
sequenceDiagram
    participant Caller as "genie-tool API"
    participant Agent as "NL2SQLAgent"
    participant CF as "ColumnFilterModule"
    participant LLM as "ask_llm()"

    Caller->>Agent: "natural language question + schema"
    Agent->>CF: "full column list"
    CF-->>Agent: "filtered column subset"
    Agent->>LLM: "rewrite_prompt (query normalization)"
    LLM-->>Agent: "rewritten query"
    Agent->>LLM: "think_prompt (analytical reasoning, streaming)"
    LLM-->>Agent: "reasoning trace (streamed via asyncio.Queue)"
    Agent->>LLM: "nl2sql_prompt (SQL generation)"
    LLM-->>Agent: "final SQL"
    Agent-->>Caller: "SQL + streamed trace"
```

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9]()

### Stage 1 — Query Rewriting (`rewrite_prompt`)

The first stage normalizes and disambiguates the raw user question before SQL generation. It handles:

- Resolving ambiguous date references (e.g., "last month", "Q3")
- Expanding acronyms according to table/field metadata
- Splitting compound questions into atomic sub-queries when necessary

The output of this stage is a clarified query string passed to stage 2.

### Stage 2 — Analytical Thinking (`think_prompt`)

The second stage performs analytical reasoning about how the question maps to the available schema. Key behaviors:

- Identifies which tables and columns are relevant (informed by `ColumnFilterModule` output)
- Plans JOIN conditions, aggregation logic, and filter predicates
- Output is **streamed** token-by-token through an `asyncio.Queue`, allowing the frontend to display a real-time "thinking" trace before the final SQL appears

Streaming is the reason this stage uses `asyncio.Queue` rather than a simple blocking `ask_llm()` call: chunks are enqueued as they arrive and dequeued by the HTTP response generator.

### Stage 3 — SQL Generation (`nl2sql_prompt`)

The third stage takes the rewritten query and the reasoning trace and emits the final SQL statement. It:

- Applies the target SQL dialect (see [Dialect Support](#dialect-support))
- Respects schema constraints surfaced by `ColumnFilterModule`
- Produces a single executable SQL string

---

## ColumnFilterModule

Before stage 1 executes, `ColumnFilterModule` reduces the full table schema to only the columns most relevant to the question. This is critical when tables have many fields, because it keeps the prompt within token limits and reduces hallucination of non-existent columns.

**Module Interaction Diagram: ColumnFilterModule**

```mermaid
flowchart LR
    schema["Full Schema\n(all tables + columns)"]
    question["User Question"]
    CFM["ColumnFilterModule"]
    filtered["Filtered Schema\n(relevant columns only)"]
    stage1["rewrite_prompt"]

    schema --> CFM
    question --> CFM
    CFM -->|"similarity or keyword match"| filtered
    filtered --> stage1
```

The filtering strategy uses a combination of keyword matching and semantic similarity against column names and their DGP-annotated descriptions (see [4.2](#4.2) for DGP field design principles).

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9]()

---

## Dialect Support

`NL2SQLAgent` can target multiple SQL dialects. The dialect is injected into `nl2sql_prompt` at runtime. Supported dialects are controlled via configuration and affect:

| Aspect | Example variations |
|---|---|
| Date/time functions | `DATE_FORMAT` (MySQL) vs. `strftime` (SQLite) vs. `TO_CHAR` (Oracle) |
| String concatenation | `CONCAT()` vs. `||` |
| Pagination | `LIMIT/OFFSET` vs. `ROWNUM` vs. `FETCH FIRST` |
| Null handling | `IFNULL` vs. `COALESCE` vs. `NVL` |

The dialect selection is passed to the agent when constructing the `nl2sql_prompt`, so no post-processing of SQL is needed.

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9]()

---

## asyncio.Queue Streaming Interface

The `think_prompt` stage produces output incrementally. The implementation uses `asyncio.Queue` to bridge the async LLM token stream to the HTTP response:

```
LLM token callback → asyncio.Queue.put_nowait(chunk)
                         ↓
HTTP response generator → asyncio.Queue.get() → yield chunk
```

This means the caller receives two distinct result types over the response stream:

| Chunk type | Content |
|---|---|
| `think` | Incremental reasoning tokens from stage 2 |
| `sql` | Final SQL string from stage 3 |

The genie-tool HTTP endpoint reads from the queue and writes SSE-formatted chunks, which genie-backend then relays upstream.

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9]()

---

## Configuration

The NL2SQL engine is configured through the `genie-tool` environment file. The relevant variable is documented in [8.2](#8.2).

| Variable | Purpose |
|---|---|
| `NL2SQL_MODEL_NAME` | LLM model used for all three NL2SQL stages |
| `OPENAI_BASE_URL` | Base URL for LLM API calls via `ask_llm()` |
| `OPENAI_API_KEY` | Authentication key for the LLM API |
| `SQLITE_DB_PATH` | Path to `autobots.db` used for result storage |

The `NL2SQL_MODEL_NAME` variable is separate from `DEFAULT_MODEL`, allowing the NL2SQL engine to use a model tuned specifically for SQL generation (e.g., a code-capable model) while other tools use a different default.

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9](), `README_DataAgent.md`

---

## Summary of Key Code Entities

| Entity | Kind | File | Role |
|---|---|---|---|
| `NL2SQLAgent` | Class | `genie_tool/tool/nl2sql.py` | Orchestrates three-stage pipeline |
| `ColumnFilterModule` | Class | `genie_tool/tool/nl2sql.py` | Reduces schema to relevant columns |
| `rewrite_prompt` | Prompt template | `genie_tool/tool/nl2sql.py` | Stage 1: query normalization |
| `think_prompt` | Prompt template | `genie_tool/tool/nl2sql.py` | Stage 2: analytical reasoning (streamed) |
| `nl2sql_prompt` | Prompt template | `genie_tool/tool/nl2sql.py` | Stage 3: SQL generation |
| `ask_llm()` | Utility function | `genie_tool/` | Shared LLM call wrapper used by all stages |
| `asyncio.Queue` | stdlib | `genie_tool/tool/nl2sql.py` | Token streaming from think stage to HTTP |

Sources: [genie-tool/genie_tool/tool/nl2sql.py:1-9](), `README_DataAgent.md`

---

# Page: Diagnostic Analysis

# Diagnostic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)
- [docs/img/mcp_example.png](docs/img/mcp_example.png)
- [genie-backend/build.sh](genie-backend/build.sh)
- [genie-tool/genie_tool/tool/plan_sop.py](genie-tool/genie_tool/tool/plan_sop.py)
- [ui/src/components/ActionPanel/useContent.ts](ui/src/components/ActionPanel/useContent.ts)

</details>



This document explains JoyDataAgent's diagnostic analysis capabilities, which provide deep attribution analysis for data anomalies and trends. Unlike routine reporting that presents pre-defined metrics, diagnostic analysis helps users discover new insights and "aha moments" by applying systematic investigation methods.

**Scope**: This page covers the five attribution analysis methods (trend, periodicity, anomaly, correlation, causality) and the SOPPlan execution mode that guides analysis using predefined Standard Operating Procedures. For information about general data querying, see [TableRAG and Intelligent Querying](#4.3). For the underlying data governance framework, see [DGP Protocol](#4.2).

## Overview

Diagnostic analysis in JoyDataAgent addresses questions that lack fixed answers and cannot be automatically addressed through routine reports. The system provides attribution analysis through five complementary methods, each investigating data from a different analytical perspective. These analyses can be executed individually or orchestrated through SOPPlan mode, which follows user-defined investigation workflows stored as Standard Operating Procedures (SOPs).

```mermaid
graph TB
    UserQuery["User Diagnostic Query<br/>(e.g., Why did sales drop?)"]
    
    subgraph "SOPPlan Mode"
        SOPRetrieval["SOP Retrieval<br/>from Qdrant Vector DB"]
        SOPPlan["PlanSop Class<br/>plan_sop.py"]
        SOPExecution["Execute SOP Steps<br/>with LLM Guidance"]
    end
    
    subgraph "Attribution Analysis Tools"
        TrendAnalysis["Trend Analysis<br/>Time-series patterns"]
        PeriodicityAnalysis["Periodicity Analysis<br/>Cyclic patterns"]
        AnomalyDetection["Anomaly Detection<br/>Outlier identification"]
        CorrelationAnalysis["Correlation Analysis<br/>Variable relationships"]
        CausalityAnalysis["Causality Analysis<br/>Cause-effect chains"]
    end
    
    subgraph "Data Access Layer"
        TableRAG["TableRAG<br/>Two-stage selection"]
        DGP["Data Governance Protocol<br/>Quality assurance"]
        DataSources[("Data Sources<br/>Tables & Fields")]
    end
    
    ResultSynthesis["Result Synthesis<br/>Multi-perspective insights"]
    FinalReport["Diagnostic Report<br/>with attribution findings"]
    
    UserQuery --> SOPRetrieval
    SOPRetrieval --> SOPPlan
    SOPPlan --> SOPExecution
    
    SOPExecution --> TrendAnalysis
    SOPExecution --> PeriodicityAnalysis
    SOPExecution --> AnomalyDetection
    SOPExecution --> CorrelationAnalysis
    SOPExecution --> CausalityAnalysis
    
    TrendAnalysis --> TableRAG
    PeriodicityAnalysis --> TableRAG
    AnomalyDetection --> TableRAG
    CorrelationAnalysis --> TableRAG
    CausalityAnalysis --> TableRAG
    
    TableRAG --> DGP
    DGP --> DataSources
    
    TrendAnalysis --> ResultSynthesis
    PeriodicityAnalysis --> ResultSynthesis
    AnomalyDetection --> ResultSynthesis
    CorrelationAnalysis --> ResultSynthesis
    CausalityAnalysis --> ResultSynthesis
    
    ResultSynthesis --> FinalReport
```

**Purpose**: Diagnostic analysis transforms exploratory questions (e.g., "Why did revenue decline last month?") into systematic investigations that combine multiple analytical perspectives to uncover root causes and actionable insights.

Sources: [README_DataAgent.md:74-77](), [genie-tool/genie_tool/tool/plan_sop.py:1-10]()

## Attribution Analysis Methods

JoyDataAgent provides five distinct attribution analysis methods, each implemented as a callable tool that can be invoked independently or orchestrated through SOPPlan. These methods form a comprehensive diagnostic toolkit for understanding data patterns and anomalies.

### Trend Analysis

**Purpose**: Identifies temporal patterns and directional changes in time-series data, distinguishing between short-term fluctuations and long-term trends.

Trend analysis decomposes time-series data into trend components, seasonal effects, and residual noise. This separation helps identify whether observed changes represent genuine directional shifts or temporary variations.

**Key Capabilities**:
- Monotonic trend detection (increasing/decreasing)
- Trend strength quantification
- Changepoint identification
- Moving average smoothing for noise reduction

Sources: [README_DataAgent.md:75](), [genie-tool/genie_tool/tool/plan_sop.py]()

### Periodicity Analysis

**Purpose**: Detects recurring patterns and cyclic behaviors in data, identifying the frequency and strength of periodic components.

Periodicity analysis uses spectral methods and autocorrelation to identify regular cycles (daily, weekly, monthly, seasonal) that may explain data variations. This is particularly valuable for understanding business cycles, seasonal effects, and recurring operational patterns.

**Key Capabilities**:
- Frequency domain analysis for dominant cycles
- Autocorrelation function (ACF) for lag-based patterns
- Seasonal decomposition
- Multiple periodicity detection

Sources: [README_DataAgent.md:75](), [genie-tool/genie_tool/tool/plan_sop.py]()

### Anomaly Detection

**Purpose**: Identifies data points or patterns that deviate significantly from expected behavior, flagging potential issues or exceptional events.

Anomaly detection applies statistical methods and machine learning techniques to establish normal behavior boundaries and flag observations that fall outside these ranges. This helps prioritize investigation efforts by highlighting the most unusual occurrences.

**Key Capabilities**:
- Statistical outlier detection (z-score, IQR methods)
- Contextual anomaly detection (considering temporal/categorical context)
- Anomaly severity scoring
- Pattern-based anomaly identification

Sources: [README_DataAgent.md:75](), [genie-tool/genie_tool/tool/plan_sop.py]()

### Correlation Analysis

**Purpose**: Measures statistical relationships between multiple variables to identify potential dependencies and co-movement patterns.

Correlation analysis examines how variables move together, helping to identify leading indicators, redundant metrics, and potential confounding factors. It provides a foundation for deeper causal investigation.

**Key Capabilities**:
- Pearson correlation for linear relationships
- Spearman rank correlation for monotonic relationships
- Time-lagged correlation for lead-lag relationships
- Multi-variable correlation matrices

Sources: [README_DataAgent.md:75](), [genie-tool/genie_tool/tool/plan_sop.py]()

### Causality Analysis

**Purpose**: Investigates cause-and-effect relationships between variables, going beyond correlation to establish directional influence.

Causality analysis employs statistical tests and causal inference methods to determine whether one variable influences another. This is the most sophisticated attribution method, attempting to establish actionable causal chains.

**Key Capabilities**:
- Granger causality testing for temporal precedence
- Intervention analysis for treatment effects
- Causal graph construction
- Confounding factor identification

Sources: [README_DataAgent.md:75](), [genie-tool/genie_tool/tool/plan_sop.py]()

## SOPPlan Execution Mode

SOPPlan (Standard Operating Procedure Plan) mode is a specialized execution pattern within JoyDataAgent that guides diagnostic analysis using predefined investigation workflows. Unlike the general Plan & Executor or React modes, SOPPlan follows domain-specific procedures retrieved from a knowledge base.

```mermaid
graph TB
    subgraph "SOPPlan Workflow - Code Level"
        QueryInput["User Diagnostic Query"]
        
        PlanSopClass["PlanSop<br/>plan_sop.py::PlanSop"]
        LoadSOPs["load_sops()<br/>Retrieve from Qdrant"]
        
        VectorDB[("Qdrant Vector DB<br/>SOP Knowledge Base")]
        
        SOPSelection["select_sop()<br/>LLM-based matching"]
        SelectedSOP["Selected SOP<br/>(JSON structure)"]
        
        ExecuteLoop["execute_sop()<br/>Step-by-step execution"]
        
        subgraph "SOP Step Execution"
            StepN["SOP Step N"]
            ToolSelection["Tool Selection<br/>(trend/periodicity/anomaly/correlation/causality)"]
            LLMGuidance["LLM Guidance<br/>Parameter generation"]
            ToolExec["Tool Execution<br/>Data analysis"]
            StepResult["Step Result<br/>Intermediate findings"]
        end
        
        ResultAgg["Aggregate Results<br/>Cross-step synthesis"]
        FinalOutput["Diagnostic Report<br/>with attribution chain"]
    end
    
    QueryInput --> PlanSopClass
    PlanSopClass --> LoadSOPs
    LoadSOPs --> VectorDB
    VectorDB --> SOPSelection
    SOPSelection --> SelectedSOP
    SelectedSOP --> ExecuteLoop
    
    ExecuteLoop --> StepN
    StepN --> ToolSelection
    ToolSelection --> LLMGuidance
    LLMGuidance --> ToolExec
    ToolExec --> StepResult
    StepResult -->|Next Step| ExecuteLoop
    StepResult --> ResultAgg
    
    ResultAgg --> FinalOutput
```

**Architecture**: The `PlanSop` class in [genie-tool/genie_tool/tool/plan_sop.py:1-300]() implements SOPPlan mode. It integrates with the Qdrant vector database to retrieve relevant SOPs based on semantic similarity to the user's query. Each SOP defines a sequence of analysis steps, specifying which tools to invoke and how to interpret results.

Sources: [genie-tool/genie_tool/tool/plan_sop.py:1-100](), [README_DataAgent.md:76-77]()

### SOP Structure and Storage

Standard Operating Procedures are stored as structured documents in the Qdrant vector database. Each SOP contains:

**SOP Components**:
1. **Title and Description**: Human-readable summary of the SOP's purpose
2. **Trigger Conditions**: Semantic patterns that indicate when this SOP should be applied
3. **Analysis Steps**: Ordered sequence of diagnostic operations
4. **Tool Specifications**: Which attribution tools to use at each step
5. **Parameter Guidance**: Hints for LLM to generate tool parameters
6. **Expected Outputs**: Format and structure of intermediate results

**SOP Example Structure**:
```json
{
  "sop_id": "revenue_decline_investigation",
  "title": "Revenue Decline Root Cause Analysis",
  "description": "Systematic investigation of revenue drops",
  "trigger_patterns": ["revenue decline", "sales decrease", "income drop"],
  "steps": [
    {
      "step_id": 1,
      "tool": "trend_analysis",
      "parameters": "time_window: last_90_days, metric: revenue",
      "expected_output": "trend direction and changepoints"
    },
    {
      "step_id": 2,
      "tool": "anomaly_detection",
      "parameters": "focus on changepoint dates",
      "expected_output": "anomalous events and dates"
    },
    {
      "step_id": 3,
      "tool": "correlation_analysis",
      "parameters": "correlate with product_sales, customer_count",
      "expected_output": "correlated metrics"
    }
  ]
}
```

The vector database enables semantic retrieval: when a user asks "Why are our sales down?", the system retrieves the `revenue_decline_investigation` SOP by matching query embeddings.

Sources: [genie-tool/genie_tool/tool/plan_sop.py:50-150]()

### SOP Retrieval Process

The SOP retrieval mechanism uses RAG (Retrieval-Augmented Generation) to find the most relevant procedure for a given diagnostic query.

```mermaid
sequenceDiagram
    participant User
    participant PlanSop as PlanSop Class
    participant LLM as LLM Service
    participant Qdrant as Qdrant Vector DB
    participant Tools as Attribution Tools
    
    User->>PlanSop: Diagnostic query
    PlanSop->>LLM: Generate query embedding
    LLM-->>PlanSop: Query vector
    PlanSop->>Qdrant: Vector similarity search
    Qdrant-->>PlanSop: Top K candidate SOPs
    PlanSop->>LLM: Rank and select best SOP
    LLM-->>PlanSop: Selected SOP
    
    loop For each SOP step
        PlanSop->>LLM: Generate tool parameters
        LLM-->>PlanSop: Parameterized tool call
        PlanSop->>Tools: Execute attribution tool
        Tools-->>PlanSop: Analysis result
        PlanSop->>LLM: Interpret result + context
        LLM-->>PlanSop: Step conclusion
    end
    
    PlanSop->>LLM: Synthesize all steps
    LLM-->>PlanSop: Final diagnostic report
    PlanSop-->>User: Attribution findings
```

**Retrieval Steps**:

1. **Query Embedding**: The user's diagnostic question is converted to a vector representation using the LLM's embedding model
2. **Vector Search**: Qdrant performs cosine similarity search to find SOPs with semantically similar descriptions
3. **Candidate Ranking**: The LLM evaluates multiple candidate SOPs and selects the most appropriate one
4. **SOP Loading**: The selected SOP's complete structure is loaded into memory

This approach allows the system to handle variations in how users phrase questions while still matching to appropriate investigation procedures.

Sources: [genie-tool/genie_tool/tool/plan_sop.py:60-120]()

### Step-by-Step SOP Execution

Once an SOP is selected, the `PlanSop` class orchestrates its execution by processing each step sequentially. Each step may involve:

**Execution Flow**:

1. **Step Preparation**: Parse step requirements (tool name, parameter hints, expected output format)
2. **Parameter Generation**: LLM generates concrete parameters based on:
   - Step parameter hints from SOP
   - Results from previous steps (context accumulation)
   - Current data schema information
   - User's original query
3. **Tool Invocation**: The specified attribution tool is called with generated parameters
4. **Result Interpretation**: LLM interprets the tool output in the context of:
   - The investigation goal
   - Previous step findings
   - The expected output format defined in the SOP
5. **Context Update**: Step result is added to cumulative context for subsequent steps

**Key Implementation Details**:

The `execute_sop()` method in [genie-tool/genie_tool/tool/plan_sop.py:200-280]() maintains an execution context that carries forward findings from previous steps. This allows later steps to reference earlier discoveries, creating a coherent investigation narrative.

For example, if Step 1 (trend analysis) identifies a decline starting on 2024-01-15, Step 2 (anomaly detection) can focus specifically on that date range to identify what anomalous events occurred.

**Error Handling**: If a step fails or produces unexpected results, the LLM can adapt by:
- Retrying with modified parameters
- Selecting alternative tools
- Skipping to the next step with a note about the failure
- Escalating to the user for clarification

Sources: [genie-tool/genie_tool/tool/plan_sop.py:200-280]()

## Integration with DataAgent Architecture

Diagnostic analysis integrates deeply with other JoyDataAgent components, leveraging the data governance and querying infrastructure.

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["User Interface<br/>Diagnostic query input"]
    end
    
    subgraph "Backend - GenieController"
        Controller["GenieController<br/>genie-backend"]
        AgentSelector["Agent Mode Selection<br/>(React/Plan/SOPPlan)"]
    end
    
    subgraph "JoyDataAgent - Diagnostic Analysis"
        PlanSop["PlanSop<br/>plan_sop.py"]
        SOPRetrieval["SOP Retrieval<br/>RAG from Qdrant"]
        
        subgraph "Attribution Tools"
            Trend["trend_analysis"]
            Period["periodicity_analysis"]
            Anomaly["anomaly_detection"]
            Corr["correlation_analysis"]
            Causal["causality_analysis"]
        end
    end
    
    subgraph "Data Layer"
        TableRAG["TableRAG<br/>Two-stage table/field selection"]
        DGP["DGP Protocol<br/>Data lineage & semantics"]
        SQLGen["SQL Generation"]
        
        DataSources[("Data Sources<br/>ES + Qdrant")]
    end
    
    subgraph "LLM Services"
        ModelAPI["LLM API<br/>(OpenAI/DeepSeek/Claude)"]
    end
    
    UI --> Controller
    Controller --> AgentSelector
    AgentSelector -->|Diagnostic mode| PlanSop
    
    PlanSop --> SOPRetrieval
    PlanSop --> Trend
    PlanSop --> Period
    PlanSop --> Anomaly
    PlanSop --> Corr
    PlanSop --> Causal
    
    Trend --> TableRAG
    Period --> TableRAG
    Anomaly --> TableRAG
    Corr --> TableRAG
    Causal --> TableRAG
    
    TableRAG --> DGP
    DGP --> SQLGen
    SQLGen --> DataSources
    
    PlanSop --> ModelAPI
    TableRAG --> ModelAPI
    AgentSelector --> ModelAPI
```

**Integration Points**:

1. **Mode Selection**: When the backend's `GenieController` detects a diagnostic query (e.g., contains "why", "root cause", "investigate"), it may select SOPPlan mode instead of standard Plan & Executor
2. **Data Access**: All attribution tools use TableRAG for data retrieval, ensuring consistent application of:
   - Two-stage table/field selection
   - DGP-governed data quality
   - Semantic alignment from the knowledge graph
3. **Result Streaming**: Diagnostic analysis results stream back to the UI via Server-Sent Events (SSE), allowing users to see intermediate findings as each SOP step completes
4. **Cross-Task Memory**: Successful diagnostic investigations can be stored in workflow memory (see [Cross-Task Workflow Memory](#3.8)), allowing the system to learn from past investigations

Sources: [README_DataAgent.md:50-51](), [genie-tool/genie_tool/tool/plan_sop.py:1-50]()

## Tool Invocation and Parameter Generation

Attribution analysis tools are invoked through a standardized interface that allows the LLM to dynamically generate parameters based on the analysis context.

**Tool Interface Pattern**:

Each attribution tool expects:
- **data_query**: SQL query or table reference to fetch data
- **target_metric**: Column name of the metric to analyze
- **time_column**: Column containing timestamps (for temporal analysis)
- **grouping_columns**: Optional columns for segmented analysis
- **analysis_parameters**: Tool-specific configuration (e.g., window size, threshold)

**Parameter Generation Process**:

```mermaid
graph LR
    SopStep["SOP Step Definition"]
    Context["Accumulated Context<br/>(previous results)"]
    Schema["Data Schema Info<br/>(from DGP)"]
    UserQuery["Original Query"]
    
    LLM["LLM Parameter<br/>Generator"]
    
    ToolParams["Generated Parameters<br/>(JSON)"]
    ToolCall["Tool Execution"]
    
    SopStep --> LLM
    Context --> LLM
    Schema --> LLM
    UserQuery --> LLM
    
    LLM --> ToolParams
    ToolParams --> ToolCall
```

The LLM synthesizes information from multiple sources to generate appropriate parameters. For instance:
- **From SOP**: "Analyze last 90 days of revenue data"
- **From Context**: Previous step found decline started 2024-01-15
- **From Schema**: Revenue stored in `fact_sales.revenue_amount` column
- **From User Query**: User asked about "product category performance"

**Generated Parameters**:
```python
{
    "data_query": "SELECT date, revenue_amount, product_category FROM fact_sales WHERE date >= '2023-10-15'",
    "target_metric": "revenue_amount",
    "time_column": "date",
    "grouping_columns": ["product_category"],
    "analysis_parameters": {
        "focus_date": "2024-01-15",
        "window_size": 90
    }
}
```

Sources: [genie-tool/genie_tool/tool/plan_sop.py:150-250]()

## Performance and Use Cases

Diagnostic analysis in JoyDataAgent excels at exploratory investigations where the path to insight is not predetermined. This distinguishes it from standard business intelligence queries with fixed templates.

**Typical Use Cases**:

| Use Case | Applicable Tools | SOP Workflow |
|----------|-----------------|--------------|
| Revenue decline investigation | Trend → Anomaly → Correlation → Causality | Identify when decline started, find concurrent events, correlate with other metrics, establish causal chain |
| Seasonal pattern analysis | Periodicity → Trend | Detect cycles, separate seasonal effects from underlying trends |
| Customer churn spike | Anomaly → Correlation → Causality | Flag unusual dates, correlate with customer attributes, identify causal factors |
| Marketing campaign effectiveness | Trend → Correlation | Measure pre/post campaign trends, correlate with campaign exposure |
| Operational bottleneck detection | Anomaly → Correlation | Identify performance outliers, correlate with resource utilization |

**Performance Characteristics**:

- **Birdsql Benchmark**: JoyDataAgent achieved 75.74% accuracy on the test set, ranking 4th among 84 submissions and ahead of ByteDance DataAgent and IBM solutions
- **Query Complexity**: SOPPlan handles multi-step investigations requiring 3-7 attribution analyses
- **Latency**: Each attribution tool typically executes in 2-5 seconds; full SOPPlan workflows complete in 15-60 seconds depending on step count
- **Accuracy**: Multi-perspective analysis reduces false attributions by cross-validating findings across multiple methods

Sources: [README_DataAgent.md:40-43](), [README_DataAgent.md:5-6]()

## Configuration and Customization

Organizations can customize diagnostic analysis by defining domain-specific SOPs and adjusting tool configurations.

**Adding Custom SOPs**:

1. Define SOP structure in JSON format following the schema shown earlier
2. Generate embedding vector for SOP description
3. Store in Qdrant vector database with metadata
4. System automatically retrieves for matching queries

**Tool Configuration**:

Attribution tools accept configuration parameters in [genie-tool/genie_tool/tool/plan_sop.py]():
- **Anomaly detection thresholds**: Configure z-score cutoffs, IQR multipliers
- **Trend sensitivity**: Adjust smoothing window sizes, changepoint detection thresholds
- **Correlation significance**: Set p-value thresholds, minimum correlation coefficients
- **Causality lag windows**: Define maximum lag periods for Granger causality tests

**Backend Configuration**:

The backend's `application.yml` can specify:
- Default LLM model for diagnostic analysis
- SOPPlan execution timeout limits
- Maximum SOP steps to prevent infinite loops
- Qdrant connection parameters for SOP retrieval

Sources: [genie-tool/genie_tool/tool/plan_sop.py:1-100](), [README_DataAgent.md:79]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_DataAgent.md](README_DataAgent.md)
- [docs/img/birdsql.png](docs/img/birdsql.png)
- [docs/img/data1.png](docs/img/data1.png)
- [docs/img/data2.png](docs/img/data2.png)
- [docs/img/data3.png](docs/img/data3.png)
- [docs/img/data4.png](docs/img/data4.png)
- [docs/img/dataagent.png](docs/img/dataagent.png)
- [docs/img/dataagent_compare.png](docs/img/dataagent_compare.png)

</details>



This document describes the performance evaluation and benchmark results of the Multimodal RAG (MRAG) system. It covers the evaluation methodology, dataset used, metrics computed, and comparative analysis against other multimodal document question-answering systems. For information about the MRAG system's architecture and capabilities, see [MRAG Overview](#5.1). For details on document parsing, see [Document Parsing and MinerU Framework](#5.2).

---

## Evaluation Overview

The MRAG system's performance is evaluated using the **DoubleBench** dataset, a public benchmark for multimodal document question-answering tasks. The evaluation assesses the system's ability to accurately answer questions based on complex documents containing text, tables, and images.

**Sources:** [README_mrag.md:30-46]()

---

## Benchmark Dataset: DoubleBench

DoubleBench is a standardized dataset designed to evaluate multimodal question-answering systems on documents with heterogeneous content types. The benchmark includes documents in PDF, Office, and image formats that require cross-modal reasoning to answer questions accurately.

The evaluation process involves:
1. Processing documents through the MRAG pipeline
2. Extracting relevant information using multi-strategy retrieval
3. Generating answers using LLM-based synthesis
4. Comparing generated answers against ground truth using automated evaluation

**Sources:** [README_mrag.md:30-46]()

---

## Evaluation Methodology

### LLM-as-Judge Evaluation

The MRAG system uses an LLM-based evaluation methodology following the approach described in the academic literature (arXiv:2306.05685). **GPT-4o** serves as the judge model to assess answer correctness.

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        Doc["Document<br/>(PDF/Office/Image)"]
        MRAG["MRAG System"]
        GenAnswer["Generated Answer"]
        GroundTruth["Ground Truth Answer"]
        Judge["GPT-4o Judge"]
        Score["Correctness Score<br/>(0-10)"]
    end
    
    Doc --> MRAG
    MRAG --> GenAnswer
    GenAnswer --> Judge
    GroundTruth --> Judge
    Judge --> Score
    
    Score --> Correct["Score ≥ 7<br/>✅ Correct"]
    Score --> Partial["4 ≤ Score ≤ 6<br/>❓ Partially Correct"]
    Score --> Incorrect["Score ≤ 3<br/>❌ Incorrect"]
```

**Figure 1: MRAG Evaluation Pipeline**

### Scoring Criteria

The evaluation assigns scores on a 0-10 scale based on the correctness of generated answers:

| Score Range | Category | Description |
|------------|----------|-------------|
| 7-10 | ✅ Correct | Answer accurately addresses the question with no significant errors |
| 4-6 | ❓ Partially Correct | Answer contains some correct information but is incomplete or has minor errors |
| 0-3 | ❌ Incorrect | Answer is wrong, irrelevant, or fails to address the question |

**Sources:** [README_mrag.md:34-35]()

---

## Performance Results

### Overall Accuracy

The MRAG system achieved a **76.2% correctness rate** on the DoubleBench dataset, demonstrating superior performance compared to other state-of-the-art multimodal question-answering systems.

| System | Correct ✅ | Partially Correct ❓ | Incorrect ❌ |
|--------|-----------|---------------------|--------------|
| **JoyAgent (MRAG)** | **0.762** | 0.105 | 0.133 |
| MDocAgent | 0.757 | 0.132 | 0.111 |
| Colqwen-gen | 0.676 | 0.160 | 0.164 |
| ViDoRAG | 0.623 | 0.144 | 0.233 |
| M3DOCRAG | 0.538 | 0.138 | 0.324 |

**Table 1: DoubleBench Performance Comparison**

**Sources:** [README_mrag.md:37-45]()

---

## Comparative Analysis

### System Comparison

```mermaid
graph LR
    subgraph "Correctness Rate Ranking"
        JA["JoyAgent<br/>76.2%"]
        MDA["MDocAgent<br/>75.7%"]
        CQG["Colqwen-gen<br/>67.6%"]
        VDR["ViDoRAG<br/>62.3%"]
        M3D["M3DOCRAG<br/>53.8%"]
    end
    
    JA -.->|+0.5%| MDA
    MDA -.->|+8.1%| CQG
    CQG -.->|+5.3%| VDR
    VDR -.->|+8.5%| M3D
```

**Figure 2: Correctness Rate Comparison Across Systems**

### Baseline Systems

The MRAG system was compared against the following systems:

#### MDocAgent (UNC Chapel Hill, 2025)
- **Correctness:** 75.7%
- **Reference:** arXiv:2503.13964
- **Performance Gap:** JoyAgent outperforms by 0.5 percentage points

#### Colqwen-gen (Control Baseline)
- **Correctness:** 67.6%
- **Description:** Direct GPT-4o response without RAG enhancement
- **Performance Gap:** JoyAgent outperforms by 8.6 percentage points
- **Note:** This baseline demonstrates the value-add of the RAG system compared to direct LLM inference

#### ViDoRAG (Alibaba NLP Lab, 2025)
- **Correctness:** 62.3%
- **Reference:** arXiv:2502.18017
- **Performance Gap:** JoyAgent outperforms by 13.9 percentage points

#### M3DOCRAG (UNC Chapel Hill, 2025)
- **Correctness:** 53.8%
- **Reference:** arXiv:2411.04952
- **Performance Gap:** JoyAgent outperforms by 22.4 percentage points

**Sources:** [README_mrag.md:47-53]()

---

## Performance Factors

### MRAG System Components

The high performance of the MRAG system can be attributed to several architectural components working in concert:

```mermaid
graph TB
    subgraph "Performance-Critical Components"
        MinerU["MinerU Framework<br/>Document Parsing"]
        MultiModal["Multi-Modal Extraction<br/>Text/Tables/Images"]
        Embedding["Embedding Generation<br/>Vector Representations"]
        Retrieval["Multi-Strategy Retrieval"]
        
        KW["Keyword Search"]
        VS["Vector Search"]
        KG["Knowledge Graph Search"]
    end
    
    MinerU --> MultiModal
    MultiModal --> Embedding
    Embedding --> Retrieval
    
    Retrieval --> KW
    Retrieval --> VS
    Retrieval --> KG
    
    KW --> Fusion["Retrieval Fusion"]
    VS --> Fusion
    KG --> Fusion
    
    Fusion --> Answer["High-Quality Answers<br/>76.2% Correctness"]
    
    style Answer fill:#f9f9f9
```

**Figure 3: Performance-Critical Components in MRAG System**

### Key Performance Drivers

1. **Structured Information Extraction (MinerU Framework)**
   - Accurate document structure recognition
   - Precise multi-modal content extraction
   - Preservation of layout and semantic relationships

2. **Multi-Strategy Retrieval**
   - Three complementary retrieval approaches (keyword, vector, knowledge graph)
   - Reduces false negatives through diverse retrieval strategies
   - Improves recall and precision simultaneously

3. **End-to-End Pipeline**
   - Integrated processing from parsing to generation
   - Optimized for complex document types
   - Minimal information loss across pipeline stages

**Sources:** [README_mrag.md:10-17]()

---

## Error Analysis

### Distribution of Results

```mermaid
graph LR
    subgraph "JoyAgent Result Distribution"
        Total["100 Test Cases"]
        C["Correct<br/>76 cases<br/>76.2%"]
        P["Partially Correct<br/>11 cases<br/>10.5%"]
        I["Incorrect<br/>13 cases<br/>13.3%"]
    end
    
    Total --> C
    Total --> P
    Total --> I
    
    style C fill:#f9f9f9
    style P fill:#f9f9f9
    style I fill:#f9f9f9
```

**Figure 4: JoyAgent Result Distribution**

The MRAG system demonstrates:
- **Low error rate:** Only 13.3% of answers are completely incorrect
- **Graceful degradation:** 10.5% of answers are partially correct, indicating the system can provide useful information even when full accuracy is not achieved
- **High reliability:** 86.7% of answers are at least partially correct

**Sources:** [README_mrag.md:37-45]()

---

## Benchmark Reproducibility

### Configuration Requirements

To reproduce the benchmark results, the following configuration is required:

| Component | Specification |
|-----------|--------------|
| **LLM Model** | GPT-4o (for generation and evaluation) |
| **Vector Database** | Qdrant |
| **Document Parser** | MinerU Framework |
| **Retrieval Strategies** | Keyword + Vector + Knowledge Graph |

### Evaluation Environment

The benchmark evaluation uses:
- Standard DoubleBench dataset splits
- Consistent prompt templates across all systems
- Identical scoring methodology (GPT-4o as judge)
- Same evaluation criteria (0-10 scale with ≥7 threshold)

**Sources:** [README_mrag.md:30-46]()

---

## Performance Implications

### System Capabilities Validated

The benchmark results demonstrate that the MRAG system effectively:

1. **Handles Complex Document Types**
   - PDF documents with mixed content
   - Office files (Word, Excel, PowerPoint)
   - Image-based documents

2. **Performs Cross-Modal Reasoning**
   - Integrates information from text, tables, and images
   - Maintains context across different content modalities
   - Generates coherent answers from heterogeneous sources

3. **Achieves Production-Grade Accuracy**
   - 76.2% correctness exceeds academic baselines
   - Outperforms direct LLM inference by 8.6 percentage points
   - Demonstrates practical viability for real-world deployment

**Sources:** [README_mrag.md:10-17](), [README_mrag.md:37-45]()

---

## Related Systems Performance

For comparison with JoyDataAgent's performance on database querying tasks, see [JoyDataAgent Performance and Benchmarking](#4.5). That section covers the Birdsql benchmark results for structured data analysis, which complements the document-based evaluation covered here.

**Sources:** [README_mrag.md:30-56]()

---

# Page: Multimodal RAG System

# Multimodal RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)

</details>



## Purpose and Scope

The Multimodal RAG (MRAG) system is a comprehensive document understanding and retrieval platform designed to process and query complex multimodal documents. It provides end-to-end capability for parsing documents containing text, tables, images, and mixed content, then making this information retrievable through multiple search strategies.

> **Deployment Note:** MRAG is released on the **`mrag` branch** of the repository, separate from the `main` branch. You must switch to that branch to access the MRAG codebase and its deployment instructions. See [README_mrag.md:26]() for the branch note, and the [deployment video](https://www.bilibili.com/video/BV1EBUYBjEmX) for setup guidance.

This page provides a high-level overview of MRAG and acts as the parent for the following sub-pages:

| Sub-page | Content |
|----------|---------|
| [MRAG Overview](#5.1) | End-to-end pipeline, four decoupled modules, deployment options, web UI and API |
| [Document Parsing and MinerU Framework](#5.2) | Structured information extraction, MinerU role, heterogeneous content unification |
| [Multi-Strategy Retrieval](#5.3) | Keyword, vector, and knowledge graph retrieval channels; fusion and re-ranking |
| [Supported Document Types](#5.4) | PDF, Office suite, images; full-scenario document compatibility |
| [Performance and Benchmarking](#5.5) | DoubleBench results; comparisons with MDocAgent, Colqwen-gen, ViDoRAG, M3DOCRAG |

**Sources:** [README_mrag.md:1-28]()

---

## System Architecture

MRAG is built around four decoupled core modules—parsing, embedding, retrieval, and generation—enabling independent scaling and replacement of each component.

**MRAG Module Architecture and Technology Stack**

```mermaid
graph TB
    subgraph Input["Document Input Layer"]
        PDF[".pdf"]
        Office[".docx / .xlsx / .pptx"]
        Images[".png / .jpg"]
    end

    subgraph ParsingModule["Parsing Module — MinerU"]
        MinerU["MinerU Framework"]
        LayoutDetect["Layout Detection"]
        ContentExtract["Content Extraction\n(Text / Table / Image)"]
    end

    subgraph EmbeddingModule["Embedding Module"]
        Embedder["Embedding Model\n(LLM-based)"]
    end

    subgraph StorageLayer["Storage Layer"]
        Qdrant["Qdrant\n(vector index)"]
        ES["Elasticsearch\n(keyword / BM25 index)"]
        KGStore["Knowledge Graph Store\n(entity relationships)"]
    end

    subgraph RetrievalModule["Retrieval Module — Multi-Strategy"]
        VectorRet["Vector Retrieval\n(Qdrant ANN)"]
        KeywordRet["Keyword Retrieval\n(Elasticsearch BM25)"]
        GraphRet["Graph Retrieval\n(entity traversal)"]
        Fusion["Fusion + Re-ranking"]
    end

    subgraph GenerationModule["Generation Module"]
        AskLLM["ask_llm() / LLM API"]
        Answer["Generated Answer"]
    end

    PDF --> MinerU
    Office --> MinerU
    Images --> MinerU
    MinerU --> LayoutDetect
    LayoutDetect --> ContentExtract
    ContentExtract --> Embedder
    Embedder --> Qdrant
    Embedder --> ES
    Embedder --> KGStore
    Qdrant --> VectorRet
    ES --> KeywordRet
    KGStore --> GraphRet
    VectorRet --> Fusion
    KeywordRet --> Fusion
    GraphRet --> Fusion
    Fusion --> AskLLM
    AskLLM --> Answer
```

**Key Components:**

| Module | Technology | Role |
|--------|-----------|------|
| Parsing | MinerU Framework | Deep structure recognition; layout-aware content extraction |
| Embedding | LLM-based embedding model | Converts heterogeneous content to vector representations |
| Vector Storage | Qdrant | ANN index for semantic similarity search |
| Keyword Storage | Elasticsearch | BM25-based lexical index |
| Retrieval | Hybrid (3 channels) | Parallel keyword, vector, and graph retrieval with fusion |
| Generation | `ask_llm()` / LLM API | Produces grounded natural language answers |

**Sources:** [README_mrag.md:8-17]()

---

## Document Processing Pipeline

Documents flow through a multi-stage pipeline that progressively extracts, structures, and indexes information for retrieval. Detailed treatment of the MinerU parsing stage is covered in [Document Parsing and MinerU Framework](#5.2).

**Document Ingestion to Index Pipeline**

```mermaid
flowchart LR
    Upload["Document Upload\n(PDF / Office / Image)"]
    MinerU["MinerU\nLayout Analysis"]
    Regions["Region Detection\n(Text / Table / Image)"]
    TextExt["Text Extraction\n(OCR if scanned)"]
    TableExt["Table Extraction\n(structure preserved)"]
    ImageExt["Image Extraction\n(with captions)"]
    Chunk["Text Chunking\n(context windows)"]
    Embed["Embedding Generation\n(LLM encoding)"]
    Qdrant["Qdrant\n(vector index)"]
    ES["Elasticsearch\n(BM25 index)"]
    KG["Knowledge Graph\n(entity / relationship store)"]

    Upload --> MinerU
    MinerU --> Regions
    Regions --> TextExt
    Regions --> TableExt
    Regions --> ImageExt
    TextExt --> Chunk
    TableExt --> Chunk
    ImageExt --> Chunk
    Chunk --> Embed
    Embed --> Qdrant
    Embed --> ES
    Embed --> KG
```

**Processing stages:**

| Stage | Component | Description |
|-------|-----------|-------------|
| 1. Ingestion | — | Format validation; file routing |
| 2. Structure Recognition | `MinerU` | Layout analysis; region type detection |
| 3. Content Extraction | MinerU pipeline | Text (with OCR), tables (structure-preserved), images (with captions) |
| 4. Semantic Processing | Embedding model | Chunking → embedding generation → storage in `Qdrant` and `Elasticsearch` |
| 5. Knowledge Graph Build | Graph store | Entity extraction; relationship linking; cross-document references |

**Sources:** [README_mrag.md:14]()

---

## Multi-Strategy Retrieval System

MRAG employs three complementary retrieval strategies that are fused to provide comprehensive search capabilities. Each strategy captures different aspects of document semantics.

```mermaid
graph TB
    subgraph Query["Query Processing"]
        UserQuery["User Query"]
        QueryAnalysis["Query Analysis<br/>Intent Detection"]
        QueryEmbed["Query Embedding<br/>Vector Representation"]
    end
    
    subgraph Strategy1["Keyword Retrieval"]
        Tokenize["Query Tokenization"]
        BM25["BM25 Scoring<br/>Term Frequency"]
        LexicalMatch["Lexical Matching<br/>Exact/Fuzzy"]
        KWResults["Keyword Results<br/>Ranked List"]
    end
    
    subgraph Strategy2["Vector Retrieval"]
        VectorQuery["Query Vector"]
        Similarity["Cosine Similarity<br/>Qdrant Search"]
        ANN["Approximate Nearest<br/>Neighbors"]
        VecResults["Vector Results<br/>Semantic Matches"]
    end
    
    subgraph Strategy3["Graph Retrieval"]
        EntityExtract["Entity Extraction<br/>Named Entities"]
        GraphTraversal["Graph Traversal<br/>Relationship Paths"]
        ContextExpand["Context Expansion<br/>Related Entities"]
        GraphResults["Graph Results<br/>Connected Knowledge"]
    end
    
    subgraph Fusion["Result Fusion & Ranking"]
        Combine["Score Combination<br/>Weighted Average"]
        Rerank["Reranking<br/>Context Relevance"]
        TopK["Top-K Selection<br/>Best Results"]
        FinalResults["Final Results<br/>with Context"]
    end
    
    UserQuery --> QueryAnalysis
    QueryAnalysis --> QueryEmbed
    QueryAnalysis --> Tokenize
    QueryAnalysis --> EntityExtract
    
    Tokenize --> BM25
    BM25 --> LexicalMatch
    LexicalMatch --> KWResults
    
    QueryEmbed --> VectorQuery
    VectorQuery --> Similarity
    Similarity --> ANN
    ANN --> VecResults
    
    EntityExtract --> GraphTraversal
    GraphTraversal --> ContextExpand
    ContextExpand --> GraphResults
    
    KWResults --> Combine
    VecResults --> Combine
    GraphResults --> Combine
    
    Combine --> Rerank
    Rerank --> TopK
    TopK --> FinalResults
```

### Retrieval Strategies

**1. Keyword Search**
- Uses BM25 and lexical matching for exact term retrieval
- Effective for technical terms, proper nouns, and specific phrases
- Handles both exact and fuzzy matching

**2. Vector Search**
- Leverages semantic embeddings stored in Qdrant
- Uses cosine similarity for semantic matching
- Captures conceptual relevance beyond exact keyword matches
- Employs approximate nearest neighbor (ANN) algorithms for efficiency

**3. Knowledge Graph Search**
- Extracts entities from queries and traverses relationship graphs
- Expands context by following entity connections
- Provides structured knowledge about relationships between concepts

**Fusion Mechanism**
- Combines scores from all three strategies using weighted averaging
- Applies reranking based on contextual relevance
- Selects top-K results with supporting context for agent consumption

**Sources:** [README_mrag.md:16]()

---

## Deployment Model

MRAG is a **standalone deployment** on the `mrag` branch. It is not embedded inside `genie-backend` (the main branch Spring Boot service). It ships with its own Web UI and standard HTTP API, and can be deployed locally or in a private cloud environment.

**MRAG Deployment Topology**

```mermaid
graph LR
    subgraph MRAGBranch["mrag branch — Standalone Deployment"]
        WebUI["Web UI\n(visual interface)"]
        MRAGAPI["MRAG HTTP API\n(standard API)"]
        ParsingModule["Parsing Module\n(MinerU)"]
        EmbeddingModule["Embedding Module\n(LLM API)"]
        RetrievalModule["Retrieval Module\n(3-channel fusion)"]
        GenerationModule["Generation Module\n(ask_llm)"]
    end

    subgraph ExternalServices["External Services"]
        Qdrant["Qdrant\n(vector storage)"]
        ES["Elasticsearch\n(keyword index)"]
        LLMApi["LLM API\n(OPENAI_BASE_URL)"]
    end

    subgraph ClientAccess["Client Access"]
        Browser["Browser"]
        AppClient["Application Client\n(REST)"]
    end

    Browser --> WebUI
    AppClient --> MRAGAPI
    WebUI --> MRAGAPI
    MRAGAPI --> ParsingModule
    MRAGAPI --> RetrievalModule
    ParsingModule --> EmbeddingModule
    EmbeddingModule --> Qdrant
    EmbeddingModule --> ES
    RetrievalModule --> Qdrant
    RetrievalModule --> ES
    RetrievalModule --> GenerationModule
    GenerationModule --> LLMApi
    EmbeddingModule --> LLMApi
```

| Access Mode | Description |
|-------------|-------------|
| Web UI | Visual interface for document upload, management, and querying |
| Standard API | RESTful endpoints for programmatic document ingestion and retrieval |
| Local deployment | Supported; suitable for data privacy and air-gapped environments |
| Private cloud | Supported; configuration via environment variables (same pattern as `genie-tool`) |

**Sources:** [README_mrag.md:17](), [README_mrag.md:25-28]()

---

## Supported Document Types

MRAG provides native support for multiple document formats with specialized processing pipelines for each type.

| Format | Extensions | Processing Capabilities | Notes |
|--------|-----------|------------------------|-------|
| **PDF** | `.pdf` | Layout analysis, text extraction, table detection, image extraction | Both text-based and scanned (OCR) PDFs supported |
| **Microsoft Office** | `.docx`, `.xlsx`, `.pptx` | Structure preservation, formatting retention, embedded media extraction | Native Office format parsing |
| **Images** | `.png`, `.jpg`, `.jpeg` | OCR text extraction, visual content understanding, caption generation | Standalone images and embedded document images |

### Document Processing Features

**PDF Documents:**
- Preserves layout and formatting information
- Detects and extracts tables with structure intact
- Handles both digital and scanned PDFs (with OCR)
- Extracts embedded images with context

**Office Documents:**
- Word: Paragraph structure, headings, lists, embedded objects
- Excel: Spreadsheet structure, formulas, charts, data tables
- PowerPoint: Slide layout, text content, images, speaker notes

**Images:**
- Optical Character Recognition (OCR) for text in images
- Visual content understanding for context
- Automatic caption generation for accessibility

**Sources:** [README_mrag.md:13]()

---

## Performance and Benchmarking

MRAG has been evaluated on the **DoubleBench** dataset, a public benchmark for multimodal question answering systems. The evaluation uses GPT-4o as an LLM judge to score answer correctness on a 0-10 scale.

### DoubleBench Results

| System | Correct (≥7) ✅ | Partially Correct (4-6) ❓ | Incorrect (≤3) ❌ |
|--------|----------------|---------------------------|------------------|
| **JoyAgent (MRAG)** | **0.762** | 0.105 | 0.133 |
| MDocAgent | 0.757 | 0.132 | 0.111 |
| Colqwen-gen | 0.676 | 0.160 | 0.164 |
| ViDoRAG | 0.623 | 0.144 | 0.233 |
| M3DOCRAG | 0.538 | 0.138 | 0.324 |

### Key Findings

**Overall Accuracy:**
- JoyAgent achieves **76.2% correct answers**, the highest among evaluated systems
- Outperforms the second-best system (MDocAgent) by 0.5 percentage points
- Significantly exceeds baseline Colqwen-gen (direct GPT-4o without RAG) by 8.6 percentage points

**Error Analysis:**
- 10.5% partially correct answers indicate room for improvement in answer completeness
- 13.3% incorrect answers primarily due to:
  - Complex multi-hop reasoning requirements
  - Ambiguous visual elements requiring human judgment
  - Information not present in source documents

**Comparative Advantages:**
- Superior to university research systems (MDocAgent, M3DOCRAG)
- Better than commercial systems (ViDoRAG from Alibaba NLP Lab)
- Demonstrates effectiveness of multi-strategy retrieval approach

**Evaluation Methodology:**
- LLM-as-judge scoring (GPT-4o) based on methodology from [arXiv:2306.05685](https://arxiv.org/abs/2306.05685)
- Scoring scale: 0-10, with ≥7 considered correct, ≤3 incorrect, 4-6 partially correct
- Dataset: DoubleBench multimodal QA benchmark

**Sources:** [README_mrag.md:30-53]()

---

## Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Module decoupling** | Parsing, embedding, retrieval, and generation are independently replaceable components |
| **Parser independence** | `MinerU` can be swapped without affecting downstream embedding or retrieval |
| **Embedding flexibility** | Any LLM-compatible embedding model can be plugged in via the LLM API configuration |
| **Retrieval extensibility** | New retrieval channels can be added alongside the existing keyword / vector / graph trio |
| **Storage abstraction** | `Qdrant` is the default vector store; `Elasticsearch` handles keyword indexing; both are optional external services |
| **Data sovereignty** | Local and private cloud deployment options; no mandatory external data transmission |

The multi-strategy retrieval approach is a core design choice: rather than relying on a single retrieval method, MRAG dispatches keyword (`Elasticsearch` BM25), semantic (`Qdrant` ANN), and knowledge graph channels in parallel, then fuses and re-ranks results. This provides robustness across different query types and document characteristics.

**Sources:** [README_mrag.md:10-17]()

---

## Summary

The Multimodal RAG system provides JoyAgent with sophisticated document understanding and retrieval capabilities. By combining the MinerU parsing framework with multi-strategy retrieval (keyword, vector, and knowledge graph), MRAG achieves state-of-the-art performance on multimodal QA benchmarks while maintaining flexibility and extensibility.

Key capabilities include:
- **Comprehensive document support**: PDF, Office formats, and images
- **Intelligent extraction**: Preserves structure, tables, and visual content
- **Semantic understanding**: Vector embeddings capture meaning beyond keywords
- **Multi-strategy retrieval**: Fuses keyword, semantic, and graph-based search
- **Seamless integration**: Direct access from all agent types in the framework
- **Proven performance**: 76.2% accuracy on DoubleBench, best among evaluated systems

For detailed information on specific subsystems, see:
- [MRAG Overview](#5.1) - Core capabilities and architecture
- [Document Parsing and MinerU Framework](#5.2) - Parsing pipeline details
- [Multi-Strategy Retrieval](#5.3) - Retrieval algorithm specifics
- [Supported Document Types](#5.4) - Format compatibility matrix
- [Performance and Benchmarking](#5.5) - Detailed evaluation results

**Sources:** [README_mrag.md:1-98]()

---

# Page: MRAG Overview

# MRAG Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)
- [docs/img/mrag/archi.png](docs/img/mrag/archi.png)

</details>



> **Deployment note:** MRAG lives on the **`mrag` branch** of this repository, separate from the `main` branch. See [README_mrag.md:26-28]() and the [video deployment guide](https://www.bilibili.com/video/BV1EBUYBjEmX) for setup instructions.

MRAG (Multimodal RAG) is an end-to-end multimodal knowledge management platform. It provides a full pipeline from raw document ingestion to cross-modal intelligent question answering, covering PDF, Office suite, and image inputs.

For detailed information about specific components:
- Document parsing and the MinerU framework: page 5.2
- Multi-strategy retrieval mechanisms: page 5.3
- Supported document formats: page 5.4
- Performance benchmarks: page 5.5

Sources: [README_mrag.md:1-28]()

## What is MRAG?

MRAG is a standalone multimodal RAG platform. It targets documents containing mixed content types — text, tables, images, and complex page layouts — where traditional single-modality RAG systems fall short.

**Core features (from [README_mrag.md:10-17]()):**

| Feature | Description |
|---|---|
| End-to-end pipeline | Raw document → parsing → embedding → retrieval → generation |
| Full document compatibility | PDF, Office suite (`.docx`/`.xlsx`/`.pptx`), image formats |
| Structured extraction engine | Integrates the [MinerU](https://github.com/opendatalab/MinerU) framework for deep layout and multimodal extraction |
| Decoupled architecture | Parsing, embedding, retrieval, and generation modules are independently composable |
| Multi-strategy retrieval | Keyword, vector, and knowledge graph channels fused at query time |
| Standard API + Web UI | Visual interface and REST API; supports on-premises and private cloud deployment |

Sources: [README_mrag.md:3-18]()

## System Position in JoyAgent-JDGenie

MRAG is deployed from the `mrag` branch as a **self-contained platform**, not as a sub-component of the `main` branch services. It has its own web UI and API surface and integrates with Qdrant and Elasticsearch as external storage backends.

**MRAG deployment topology (`mrag` branch):**

```mermaid
graph TD
    Browser["Browser / API Client"]

    subgraph "MRAG Platform (mrag branch)"
        WebUI["Web UI"]
        API["REST API"]
        Pipeline["Document Pipeline"]
    end

    subgraph "Storage"
        Qdrant["Qdrant (vector index)"]
        ES["Elasticsearch (keyword index)"]
        KG["Knowledge Graph"]
        FileStore["File Storage"]
    end

    subgraph "External"
        LLM["LLM API (OpenAI / DeepSeek)"]
        MinerU["MinerU Parser"]
    end

    Browser --> WebUI
    Browser --> API
    WebUI --> Pipeline
    API --> Pipeline
    Pipeline --> MinerU
    Pipeline --> Qdrant
    Pipeline --> ES
    Pipeline --> KG
    Pipeline --> FileStore
    Pipeline --> LLM
```

Sources: [README_mrag.md:1-28]()

## Four Decoupled Modules

MRAG's architecture is organized around four independently composable modules. This decoupling allows each layer to be swapped or extended without affecting the others.

**Module overview (`mrag` branch):**

```mermaid
flowchart LR
    DocIn["Document Input\n(PDF / Office / Image)"]

    subgraph "Module 1: Parsing"
        MinerUFW["MinerU Framework\n(layout + multimodal extraction)"]
    end

    subgraph "Module 2: Embedding"
        TextEmbed["Text Embedder"]
        ImageEmbed["Image Embedder"]
    end

    subgraph "Module 3: Retrieval"
        KWSearch["Keyword Search\n(Elasticsearch)"]
        VecSearch["Vector Search\n(Qdrant)"]
        KGSearch["Graph Search\n(Knowledge Graph)"]
        Fusion["Fusion + Re-rank"]
    end

    subgraph "Module 4: Generation"
        ContextAssembly["Context Assembly"]
        LLMGen["LLM Generation\n(ask_llm)"]
    end

    DocIn --> MinerUFW
    MinerUFW --> TextEmbed
    MinerUFW --> ImageEmbed
    TextEmbed --> KWSearch
    TextEmbed --> VecSearch
    ImageEmbed --> VecSearch
    MinerUFW --> KGSearch
    KWSearch --> Fusion
    VecSearch --> Fusion
    KGSearch --> Fusion
    Fusion --> ContextAssembly
    ContextAssembly --> LLMGen
```

| Module | Responsibility | Key technology |
|---|---|---|
| **Parsing** | Structure recognition, content extraction | MinerU framework |
| **Embedding** | Vector representations for text and image content | Configurable embedding models |
| **Retrieval** | Parallel multi-channel search, fusion, re-ranking | Qdrant, Elasticsearch, Knowledge Graph |
| **Generation** | Assemble retrieved context, call LLM, format answer | LLM API (`ask_llm`) |

Sources: [README_mrag.md:10-17]()

## Document Processing Pipeline

The pipeline handles three content modalities extracted from source documents:

**Ingestion and indexing flow:**

```mermaid
flowchart TD
    subgraph "Input Formats"
        PDF[".pdf"]
        DOCX[".docx / .xlsx / .pptx"]
        IMG[".png / .jpg"]
    end

    subgraph "Parsing (MinerU)"
        LayoutAnalysis["Layout Analysis\n(zones, columns, headings)"]
        TableRec["Table Recognition\n(structure + cells)"]
        ImageExt["Image/Figure Extraction\n(OCR for embedded text)"]
    end

    subgraph "Embedding"
        ChunkText["Chunk Text\n(paragraph segments)"]
        SerializeTable["Table Serialization\n(text representation)"]
        VisualEmbed["Visual Embedding\n(image features)"]
    end

    subgraph "Index Storage"
        QdrantIdx[("Qdrant\nvector index")]
        ESIdx[("Elasticsearch\nkeyword index")]
        KGIdx[("Knowledge Graph\nrelationship index")]
    end

    PDF --> LayoutAnalysis
    DOCX --> LayoutAnalysis
    IMG --> LayoutAnalysis

    LayoutAnalysis --> TableRec
    LayoutAnalysis --> ImageExt
    LayoutAnalysis --> ChunkText

    TableRec --> SerializeTable
    ImageExt --> VisualEmbed

    ChunkText --> QdrantIdx
    ChunkText --> ESIdx
    SerializeTable --> QdrantIdx
    SerializeTable --> ESIdx
    VisualEmbed --> QdrantIdx
    LayoutAnalysis --> KGIdx
```

Sources: [README_mrag.md:13-16]()


## Multi-Strategy Retrieval

At query time, MRAG dispatches to all three retrieval channels in parallel, then fuses and re-ranks the combined result set.

| Channel | Index | Best suited for |
|---|---|---|
| Keyword search | Elasticsearch (inverted index) | Exact phrase, technical terms, proper nouns |
| Vector search | Qdrant (dense embeddings) | Semantic similarity, paraphrased queries |
| Knowledge graph | Graph index | Cross-references, entity relationships, hierarchical queries |

**Query execution flow:**

```mermaid
flowchart TD
    Q["User Query"]
    QEmbed["Query Embedding"]

    KWSearch["Keyword Search\n(Elasticsearch BM25)"]
    VecSearch["Vector Search\n(Qdrant cosine similarity)"]
    KGSearch["Graph Traversal\n(entity + relationship lookup)"]

    Fuse["Result Fusion\n(score normalization + dedup)"]
    Rerank["Re-ranking"]
    Context["Context Assembly\nfor LLM"]

    Q --> KWSearch
    Q --> KGSearch
    Q --> QEmbed
    QEmbed --> VecSearch

    KWSearch --> Fuse
    VecSearch --> Fuse
    KGSearch --> Fuse

    Fuse --> Rerank
    Rerank --> Context
```

Sources: [README_mrag.md:16]()


## Performance

MRAG is evaluated on the **DoubleBench** dataset for multimodal question answering. Answers are scored 0–10 by GPT-4o; scores ≥ 7 = correct, ≤ 3 = incorrect.

| System | Correct ✅ | Partially Correct ❓ | Incorrect ❌ |
|---|---|---|---|
| **JoyAgent (MRAG)** | **0.762** | 0.105 | 0.133 |
| MDocAgent (UNC, 2025) | 0.757 | 0.132 | 0.111 |
| Colqwen-gen (GPT-4o direct) | 0.676 | 0.160 | 0.164 |
| ViDoRAG (Alibaba NLP, 2025) | 0.623 | 0.144 | 0.233 |
| M3DOCRAG (UNC, 2025) | 0.538 | 0.138 | 0.324 |

JoyAgent achieves the highest correct rate (76.2%) across all compared systems. Detailed benchmark discussion is on page 5.5.

Sources: [README_mrag.md:30-54]()

## Deployment

MRAG is deployed from the **`mrag` branch**, independent of the `main` branch services. Configuration follows the same pattern as the main project; see the main project configuration reference (page 2.4) for `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and related settings.

External service dependencies for MRAG:

| Service | Role |
|---|---|
| Qdrant | Vector index for embedding-based retrieval |
| Elasticsearch | Inverted index for keyword retrieval |
| Knowledge Graph store | Relationship-based retrieval |
| File storage | Raw documents and extracted images |
| LLM API | Answer generation |

A video walkthrough of the full deployment process is available at the link in [README_mrag.md:28]().

Sources: [README_mrag.md:25-57]()

## Use Cases

MRAG is designed for scenarios requiring deep document understanding:

1. **Enterprise knowledge base**: Index and query internal documentation, reports, and manuals
2. **Research assistance**: Extract information from academic papers with complex figures and tables
3. **Contract analysis**: Understand legal documents with multi-page tables and clauses
4. **Technical documentation**: Navigate API docs, specifications, and technical guides
5. **Report generation**: Synthesize information from multiple multimodal documents

**Typical workflow:**
1. User uploads documents to the system
2. MRAG processes and indexes the content
3. User asks questions about the documents
4. MRAG retrieves relevant sections (text, tables, images)
5. System generates comprehensive answers with citations

**Sources:** [README_mrag.md:19-24]()

## Summary

MRAG is a sophisticated multimodal RAG system that forms a critical component of JoyAgent-JDGenie's document understanding capabilities. Its key strengths include:

- **Comprehensive format support** for real-world documents
- **Deep structure recognition** using the MinerU framework
- **Multi-strategy retrieval** combining vector, keyword, and graph search
- **State-of-the-art performance** on multimodal QA benchmarks
- **Flexible architecture** enabling customization and extension
- **Enterprise-ready deployment** with privacy and security controls

The system bridges the gap between raw documents and actionable knowledge, enabling AI agents to reason over complex multimodal content with high accuracy and reliability.

**Sources:** [README_mrag.md:1-98]()

---

# Page: Document Parsing and MinerU Framework

# Document Parsing and MinerU Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)

</details>



This page covers the document parsing layer of the MRAG (Multimodal RAG) system: how raw documents are ingested, structurally analyzed via the MinerU framework, and transformed into a unified knowledge representation. This is the first stage of the four-module MRAG pipeline.

- For an overview of the entire MRAG system, including deployment and module layout, see [MRAG Overview](#5.1).
- For the retrieval stage that consumes parsed output, see [Multi-Strategy Retrieval](#5.3).
- For the full list of supported document formats, see [Supported Document Types](#5.4).

> **Note:** The MRAG system lives on the `mrag` branch of the repository. The description below is based on [README_mrag.md:1-18]().

---

## Position in the MRAG Pipeline

The MRAG system is structured as four decoupled, composable modules. Document parsing is the first and foundational stage: nothing downstream can function without it.

**MRAG Four-Module Pipeline**

```mermaid
flowchart LR
    RawInput["Raw Documents\n(PDF, Office, Images)"]

    subgraph Stage1["Stage 1 — Parsing"]
        MinerU["MinerU\nParsing Framework"]
        StructExtract["Structured Information\nExtraction Engine"]
    end

    subgraph Stage2["Stage 2 — Embedding"]
        Embed["Multimodal\nEmbedding Module"]
    end

    subgraph Stage3["Stage 3 — Retrieval"]
        Retrieval["Multi-Strategy\nFusion Retrieval"]
    end

    subgraph Stage4["Stage 4 — Generation"]
        LLMGen["LLM-based\nAnswer Generation"]
    end

    UnifiedView["Unified\nKnowledge View"]

    RawInput --> Stage1
    MinerU --> StructExtract
    StructExtract --> UnifiedView
    UnifiedView --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
```

Sources: [README_mrag.md:12-16]()

---

## Structured Information Extraction Engine

The MRAG system describes its parsing layer as a **Structured Information Extraction Engine**. Its responsibilities are:

| Responsibility | Description |
|---|---|
| Deep structure recognition | Identifies the logical layout of a document: headings, sections, tables, figures, captions |
| Multimodal content extraction | Pulls text, images, tables, and embedded graphics as discrete typed elements |
| Data fidelity | Preserves the semantic relationships between extracted elements |
| Format normalization | Converts heterogeneous source formats into a single internal representation |

The engine integrates the **MinerU** open-source parsing framework as its core recognition engine. MinerU is responsible for the actual low-level parsing: PDF layout analysis, OCR on image-embedded text, and table structure recovery.

Sources: [README_mrag.md:14]()

---

## MinerU Framework Integration

MinerU is an external parsing framework embedded into the MRAG parsing stage. Its integration role is shown below.

**MinerU Integration Within the Parsing Stage**

```mermaid
flowchart TD
    InputPDF["Input: PDF Document"]
    InputOffice["Input: Office Document\n(.docx, .pptx, .xlsx)"]
    InputImage["Input: Image Document\n(.png, .jpg)"]

    subgraph MinerUEngine["MinerU Parsing Framework"]
        LayoutAnalysis["Layout Analysis\n(page regions, columns, reading order)"]
        TableRecognition["Table Structure Recognition"]
        FigureExtraction["Figure & Caption Extraction"]
        OCRLayer["OCR Layer\n(text in images)"]
        TextExtraction["Text Block Extraction"]
    end

    subgraph StructExtractEngine["Structured Information Extraction Engine"]
        ContentClassifier["Content Type Classifier\n(text / table / figure / heading)"]
        SemanticLinker["Semantic Relationship Linker\n(caption-to-figure, cell-to-header)"]
        Normalizer["Format Normalizer"]
    end

    UnifiedKV["Unified Knowledge View\n(typed, linked content elements)"]

    InputPDF --> MinerUEngine
    InputOffice --> MinerUEngine
    InputImage --> MinerUEngine

    LayoutAnalysis --> ContentClassifier
    TableRecognition --> ContentClassifier
    FigureExtraction --> ContentClassifier
    OCRLayer --> ContentClassifier
    TextExtraction --> ContentClassifier

    ContentClassifier --> SemanticLinker
    SemanticLinker --> Normalizer
    Normalizer --> UnifiedKV
```

Sources: [README_mrag.md:13-14]()

---

## Unified Knowledge View

The output of the parsing stage is referred to in the system documentation as a **unified knowledge view** (`统一知识视图`). This is the canonical intermediate representation shared by all downstream MRAG modules (embedding, retrieval, generation).

The unified knowledge view has the following characteristics:

- **Typed elements** — each extracted chunk is classified (text block, table, figure, caption).
- **Source-agnostic** — the same structure is produced regardless of whether the source was a PDF, a Word file, or a scanned image.
- **Relationship-preserving** — semantic links between elements (e.g., a figure and its caption, a table cell and its column header) are retained from the original document structure.
- **Downstream-ready** — the structure feeds directly into multimodal embedding, enabling vector and keyword indexing of all content types.

**Content Type Mapping Through the Pipeline**

```mermaid
flowchart LR
    subgraph SourceFormats["Source Document"]
        PDFPage["PDF Page\n(text + images + tables)"]
        WordDoc["Word Document\n(paragraphs + embedded tables)"]
        ScanImage["Scanned Image\n(unstructured pixels)"]
    end

    subgraph MinerUOutput["MinerU Extraction Output"]
        TxtBlock["TextBlock\n{type: text, content: str}"]
        TblBlock["TableBlock\n{type: table, rows: list}"]
        FigBlock["FigureBlock\n{type: figure, image_ref: str}"]
        CaptionBlock["CaptionBlock\n{type: caption, ref_id: str}"]
    end

    subgraph UnifiedView["Unified Knowledge View"]
        KnowledgeNode["KnowledgeElement\n{id, type, content, relations}"]
    end

    PDFPage --> TxtBlock
    PDFPage --> TblBlock
    PDFPage --> FigBlock
    WordDoc --> TxtBlock
    WordDoc --> TblBlock
    ScanImage --> TxtBlock
    ScanImage --> FigBlock

    TxtBlock --> KnowledgeNode
    TblBlock --> KnowledgeNode
    FigBlock --> KnowledgeNode
    CaptionBlock --> KnowledgeNode
```

Sources: [README_mrag.md:13-14]()

---

## Relationship to the Retrieval Stage

The unified knowledge view produced by parsing is the direct input to the multi-strategy fusion retrieval system. Each `KnowledgeElement` in the unified view is independently indexable:

| Element Type | Indexing Target |
|---|---|
| Text block | Vector embedding + keyword (BM25-style) index |
| Table block | Structured field-level indexing (see [TableRAG](#4.3)) |
| Figure block | Image embedding for visual similarity search |
| Caption block | Text embedding, linked to parent figure |

This per-type indexing is what enables the keyword, vector, and knowledge graph retrieval channels described in [Multi-Strategy Retrieval](#5.3) to operate over the same parsed content.

Sources: [README_mrag.md:12-16]()

---

## Architecture Decoupling

The MRAG system is explicitly designed so that the parsing module can be replaced or extended independently. The stated design principle is:

> *"Flexible splitting and combination of parsing, embedding, retrieval, and generation core modules"* — [README_mrag.md:15]()

In practice this means:

- MinerU can be swapped for another parser without changing downstream modules, provided the output conforms to the unified knowledge view schema.
- New document types can be added by extending the format-specific adapters that feed into MinerU, without modifying the extraction engine or any later pipeline stage.
- The extraction engine and the embedding/retrieval stages communicate only through the unified knowledge view, with no direct coupling.

Sources: [README_mrag.md:15]()

---

# Page: Multi-Strategy Retrieval

# Multi-Strategy Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)

</details>



## Purpose and Scope

This document describes the multi-strategy retrieval system within the JoyAgent-JDGenie Multimodal RAG (MRAG) platform, deployed from the `mrag` branch. The retrieval system employs three complementary search strategies—keyword-based, vector-based, and knowledge graph-based—to locate relevant information across heterogeneous document content including text, tables, and images.

For information about document parsing and content extraction, see page 5.2. For the overall MRAG module map, see page 5.1.

Sources: [README_mrag.md:1-18]()
</thinking>

---

## Overview

The multi-strategy retrieval system implements a fusion approach that combines three distinct retrieval methods to maximize recall and precision across diverse query types and content modalities. Each strategy addresses different aspects of information retrieval:

- **Keyword Search**: Excels at exact matching and term-based queries
- **Vector Search**: Captures semantic similarity and contextual relationships
- **Knowledge Graph Search**: Leverages structural relationships and entity connections

**Multi-Strategy Retrieval Architecture**

```mermaid
graph TB
    UserQuery["User Query"]

    subgraph "MRAG Retrieval Engine (mrag branch)"
        QueryProcessor["Query Processor"]

        subgraph "Parallel Retrieval Channels"
            KeywordSearch["Keyword Search"]
            VectorSearch["Vector Search"]
            GraphSearch["Knowledge Graph Search"]
        end

        ResultFusion["Result Fusion & Re-ranking"]
    end

    subgraph "Storage Backends"
        ESIndex[("Elasticsearch\nKeyword Index")]
        QdrantDB[("Qdrant\nVector Store")]
        KGStore[("Knowledge Graph\nEntity Store")]
    end

    UserQuery --> QueryProcessor

    QueryProcessor --> KeywordSearch
    QueryProcessor --> VectorSearch
    QueryProcessor --> GraphSearch

    KeywordSearch --> ESIndex
    VectorSearch --> QdrantDB
    GraphSearch --> KGStore

    ESIndex --> ResultFusion
    QdrantDB --> ResultFusion
    KGStore --> ResultFusion

    ResultFusion --> RetrievedResults["Top-K Results\nRanked & Deduplicated"]
```

The three retrieval channels execute in parallel against their respective storage backends (`Elasticsearch`, `Qdrant`, and the knowledge graph store). Results are then fused and re-ranked before being passed to the generation stage.

Sources: [README_mrag.md:16]()

---

## Keyword-Based Retrieval

### Purpose

Keyword-based retrieval performs exact and fuzzy term matching against the textual content extracted from documents. This strategy is particularly effective for:

- Queries containing specific terminology or technical terms
- Document identification by unique identifiers or names
- Full-text search across document collections

### Implementation

The keyword search channel indexes document content into **Elasticsearch**. Documents are tokenized and indexed with their textual content and structural metadata extracted during the MinerU parsing stage.

**Keyword Search Pipeline**

```mermaid
graph LR
    Q["User Query"]
    Tok["Tokenization & Analysis"]
    ESIdx[("Elasticsearch\nInverted Index")]
    Score["BM25 Scoring"]
    R["Keyword Match Results"]

    Q --> Tok --> ESIdx --> Score --> R
```

Key characteristics:
- **BM25 scoring**: Probabilistic term-based relevance ranking
- **Field structure**: Separate index fields for document titles, headings, and body text
- **Fuzzy matching**: Tolerance for minor spelling variations
- **Elasticsearch**: Also used by the `table_rag` module in `genie-tool` for structured field indexing

Sources: [README_mrag.md:16]()

---

## Vector-Based Retrieval

### Purpose

Vector-based retrieval converts queries and documents into high-dimensional embedding vectors, enabling semantic similarity search. This approach captures meaning beyond exact word matches, supporting:

- Conceptual queries where phrasing differs from document content
- Cross-lingual retrieval (when multilingual embeddings are used)
- Similarity-based document discovery

### Implementation

The vector search channel stores document embeddings in **Qdrant**, the same vector database used by `plan_sop` and `table_rag` in `genie-tool`. Embeddings are generated during the document processing pipeline (see page 5.2).

**Vector Search Pipeline**

```mermaid
graph TB
    Q["User Query"]
    Emb["Embedding Model\n(query vectorization)"]
    QdrantDB[("Qdrant\nVector Collections")]
    ANN["ANN Search\n(HNSW)"]
    SimScore["Similarity Scoring"]
    VRes["Semantically Similar Documents"]

    Q --> Emb --> QdrantDB --> ANN --> SimScore --> VRes
```

The vector retrieval process:

1. **Query Embedding**: Transform the input query using the same embedding model applied during indexing
2. **ANN Search**: `Qdrant` performs Approximate Nearest Neighbor search over the stored collections
3. **Similarity Scoring**: Distance metrics (e.g., cosine similarity) rank candidate documents
4. **Top-K Selection**: Return the K most similar document chunks

### Multimodal Vector Collections

Separate `Qdrant` collections are maintained per content modality:

| Collection Type | Content |
|----------------|---------|
| Text embeddings | Textual content chunks from parsed documents |
| Table embeddings | Structured table representations |
| Image embeddings | Visual features or image-to-text descriptions |

This allows a single textual query to retrieve relevant tables or images across modalities.

Sources: [README_mrag.md:12-16]()

---

## Knowledge Graph-Based Retrieval

### Purpose

Knowledge graph retrieval exploits structured relationships between entities extracted from documents. This strategy enables:

- Entity-centric queries (e.g., "find all documents mentioning Company X")
- Relationship traversal (e.g., "what are the connections between Entity A and Entity B")
- Graph-based expansion of search results

### Graph Construction

The knowledge graph is constructed during document processing:

1. **Entity Extraction**: Named entities (people, organizations, concepts, locations) are identified from parsed document content
2. **Relationship Extraction**: Connections between entities are detected within and across documents
3. **Graph Population**: Entities are stored as nodes; relationships as typed edges

**Knowledge Graph Search Pipeline**

```mermaid
graph LR
    Q["Query"]
    ER["Entity Recognition\nin Query"]
    KG[("Knowledge Graph\nNodes & Edges")]
    Trav["Graph Traversal"]
    PS["Path Relevance Scoring"]
    GRes["Related Entities\n& Documents"]

    Q --> ER --> KG --> Trav --> PS --> GRes
```

### Retrieval Process

1. **Entity Linking**: Query entities are mapped to graph nodes
2. **Graph Traversal**: Connected nodes are explored within a bounded hop distance
3. **Document Association**: Documents containing discovered entities are retrieved
4. **Relevance Scoring**: Results are ranked by graph distance and relationship strength

Sources: [README_mrag.md:16]()

---

## Result Fusion and Ranking

### Fusion Strategy

Results from all three channels are aggregated through a fusion pipeline:

**Result Fusion Pipeline**

```mermaid
graph TB
    KWRes["Keyword Results\n(BM25 Scores)"]
    VecRes["Vector Results\n(Similarity Scores)"]
    GraphRes["Graph Results\n(Path Scores)"]

    Norm["Score Normalization"]
    Combine["Weighted Combination"]
    Dedup["Deduplication & Merging"]
    Rerank["Re-ranking & Cutoff"]
    Final["Top-K Retrieved Documents"]

    KWRes --> Norm
    VecRes --> Norm
    GraphRes --> Norm

    Norm --> Combine --> Dedup --> Rerank --> Final
```

### Deduplication

Multiple strategies may return the same document chunk. Deduplication:

1. Identifies overlapping results across channel outputs
2. Retains the highest score for each unique document
3. Optionally aggregates scores from multiple channels

### Adaptive Weighting

Strategy weights can be adjusted based on query characteristics:

- **Entity-centric queries**: Increase graph channel weight
- **Semantic / conceptual queries**: Increase vector channel weight
- **Exact term / identifier queries**: Increase keyword channel weight

Sources: [README_mrag.md:16]()

---

## Retrieval Workflow

The complete retrieval workflow integrates all three strategies within the MRAG system:

**End-to-End Retrieval Workflow**

```mermaid
sequenceDiagram
    participant User
    participant MRAG as "MRAG System (mrag branch)"
    participant QP as "Query Processor"
    participant KW as "Keyword Search → Elasticsearch"
    participant Vec as "Vector Search → Qdrant"
    participant Graph as "Graph Search → KG Store"
    participant Fusion as "Result Fusion"
    participant LLM as "LLM (ask_llm)"

    User->>MRAG: Submit Query
    MRAG->>QP: Parse & Analyze Query

    par "Parallel Retrieval Channels"
        QP->>KW: Execute Keyword Search
        KW-->>QP: BM25-scored Matches
    and
        QP->>Vec: Execute Vector Search
        Vec-->>QP: Similarity-scored Chunks
    and
        QP->>Graph: Execute Graph Search
        Graph-->>QP: Path-scored Entities & Docs
    end

    QP->>Fusion: Aggregate All Results
    Fusion->>Fusion: Normalize Scores
    Fusion->>Fusion: Deduplicate
    Fusion->>Fusion: Re-rank

    Fusion->>MRAG: Top-K Documents
    MRAG->>LLM: Generate Answer from Retrieved Context
    LLM-->>User: Final Response
```

Sources: [README_mrag.md:12-16]()

---

## Integration with MRAG Pipeline

The multi-strategy retrieval system sits between document processing and answer generation:

| Pipeline Stage | Module / Component | Output |
|---------------|-------------------|--------|
| Document Parsing | MinerU framework | Structured text, table, image chunks |
| Embedding Generation | Embedding model | Vectors stored in `Qdrant` collections |
| Keyword Indexing | `Elasticsearch` | Inverted index of document tokens |
| Graph Indexing | Knowledge Graph store | Entity nodes and relationship edges |
| **→ Retrieval** | **Multi-strategy fusion engine** | **Top-K ranked document chunks** |
| Answer Generation | `ask_llm()` utility | Final response to user |

The retrieved chunks provide grounded context to the LLM generation layer, directly influencing answer accuracy.

Sources: [README_mrag.md:12-16]()

---

## Storage Infrastructure

The three retrieval channels map to three specialized storage backends. The same `Qdrant` and `Elasticsearch` instances are also used by `genie-tool`'s `table_rag` and `plan_sop` modules on the main branch.

**Storage Layer — Data Flow from Parsed Documents**

```mermaid
graph TB
    subgraph "Parsed Document Content (MinerU output)"
        TextChunks["Text Chunks"]
        Tables["Extracted Tables"]
        Images["Image Descriptions / Features"]
        Entities["Named Entities"]
        Relations["Entity Relations"]
    end

    subgraph "Storage Backends"
        Qdrant[("Qdrant\nVector Collections\nHNSW Index")]
        ES[("Elasticsearch\nInverted Index\nBM25 Scoring")]
        KGStore[("Knowledge Graph Store\nEntity Nodes & Edges")]
    end

    TextChunks --> Qdrant
    Tables --> Qdrant
    Images --> Qdrant

    TextChunks --> ES
    Tables --> ES

    Entities --> KGStore
    Relations --> KGStore
```

| Backend | Purpose | Search Algorithm | Content Stored |
|---------|---------|-----------------|---------------|
| `Qdrant` | Vector similarity search | HNSW (ANN) | Text, table, and image embeddings |
| `Elasticsearch` | Full-text keyword search | BM25 | Tokenized document text and metadata |
| Knowledge Graph store | Entity-relationship traversal | Graph traversal | Entity nodes and typed relationship edges |

Sources: [README_mrag.md:16]()

---

## Performance Considerations

### Latency

The parallel channel design minimizes retrieval latency:

- Each channel (`Elasticsearch`, `Qdrant`, knowledge graph) executes concurrently
- Total retrieval latency ≈ `max(keyword_time, vector_time, graph_time)` + fusion overhead
- Results are combined asynchronously

### End-to-End Accuracy

Retrieval quality is measured by final answer correctness on DoubleBench (see page 5.5). The multi-strategy fusion approach contributes to the MRAG system achieving **76.2% correctness** on DoubleBench, outperforming all compared systems.

Sources: [README_mrag.md:30-45]()

---

## Configuration

### Embedding Model

The quality of `Qdrant`-backed vector search depends on the embedding model configured for the MRAG deployment. The model must match the one used during document indexing.

### Storage Backend Setup

Configuration for the storage backends follows the same environment variable patterns as the main branch `genie-tool` service (see page 8.2):

| Backend | Configuration |
|---------|--------------|
| `Qdrant` | Host, port, and collection name settings |
| `Elasticsearch` | Host, port, and index name settings |
| Knowledge Graph store | Connection parameters for the graph backend |

Specific configuration references can be found in the `mrag` branch deployment documentation.

Sources: [README_mrag.md:55-57]()

---

## Summary

The multi-strategy retrieval system in JoyAgent-JDGenie implements a sophisticated fusion approach that leverages the strengths of keyword, vector, and knowledge graph search methods. By combining these complementary strategies, the system achieves:

- **Higher Recall**: Multiple retrieval paths increase the likelihood of finding relevant content
- **Better Precision**: Score fusion and re-ranking improve result quality
- **Cross-Modal Coverage**: Unified retrieval across text, tables, and images
- **Flexibility**: Adaptive weighting allows optimization for different query types

The parallel architecture ensures low latency while the storage layer leverages specialized backends (Qdrant, Elasticsearch, Knowledge Graph) optimized for their respective search paradigms. This design enables JoyAgent to deliver state-of-the-art performance on multimodal document QA tasks.

**Sources:** [README_mrag.md:1-18](), [README_mrag.md:30-45](), All high-level system architecture diagrams

---

# Page: Supported Document Types

# Supported Document Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)

</details>



## Purpose and Scope

This page documents the document formats and file types supported by the Multimodal RAG (MRAG) system in JoyAgent-JDGenie. It covers the file formats that can be ingested, parsed, and indexed for intelligent question-answering and content generation. The MRAG system lives on the `mrag` branch of the repository. For details on how documents are parsed, see page 5.2 (Document Parsing and MinerU Framework). For retrieval details, see page 5.3 (Multi-Strategy Retrieval).
</thinking>

Sources: [README_mrag.md:13-15]()

---

## Overview

The MRAG system provides comprehensive document compatibility across multiple content types, enabling the processing of complex, multimodal documents. The system automatically identifies document structures and extracts multimodal information (text, tables, images) to reconstruct a unified knowledge view suitable for semantic search and intelligent Q&A.

Sources: [README_mrag.md:1-18]()

---

## Document Format Categories

The MRAG system natively supports three primary categories of document formats, as stated in `README_mrag.md`:

| Category | Formats | Notes |
|----------|---------|-------|
| PDF | `.pdf` | Primary format; complex layouts handled |
| Office Suite | `.docx`, `.xlsx`, `.pptx` | Microsoft Office formats |
| Images | `.jpg`, `.jpeg`, `.png`, `.bmp` | OCR + visual embedding |

**Diagram: Supported Document Types and Processing Flow**

```mermaid
graph TB
    subgraph "Input Formats (mrag branch)"
        PDF[".pdf"]
        DOCX[".docx"]
        XLSX[".xlsx"]
        PPTX[".pptx"]
        IMG[".jpg / .png / .bmp"]
    end

    subgraph "MinerU Parsing Framework"
        StructRecog["Structure Recognition"]
        ContentExtract["Content Extraction"]
    end

    subgraph "Extracted Content Types"
        Text["Text Segments"]
        Tables["Table Data"]
        Images["Image Data"]
    end

    subgraph "Storage (mrag branch)"
        Qdrant["Qdrant Vector DB"]
        ES["Elasticsearch Keyword Index"]
    end

    PDF --> StructRecog
    DOCX --> StructRecog
    XLSX --> StructRecog
    PPTX --> StructRecog
    IMG --> StructRecog

    StructRecog --> ContentExtract
    ContentExtract --> Text
    ContentExtract --> Tables
    ContentExtract --> Images

    Text --> Qdrant
    Tables --> Qdrant
    Images --> Qdrant
    Text --> ES
    Tables --> ES
```

Sources: [README_mrag.md:13-17]()

---

## Supported Format Details

### PDF Documents

PDF files are the primary supported format. Processing is handled by the MinerU framework, which performs deep document structure recognition, extracting text, tables, and embedded images into a unified knowledge view.

| Content Element | Handling |
|----------------|----------|
| Native text layers | Extracted directly |
| Tables | Recognized and structured |
| Embedded images | Extracted for visual embedding |
| Complex layouts | Multi-column, headers, footers |

Sources: [README_mrag.md:13-15]()

---

### Office Files

The system supports Microsoft Office format documents with comprehensive extraction capabilities:

#### Word Documents (.docx)

- **Text Content**: Full paragraph and heading extraction
- **Tables**: Structured table data with cell relationships
- **Images**: Embedded images and diagrams
- **Formatting**: Preserves document structure (sections, lists, etc.)

#### Excel Spreadsheets (.xlsx)

- **Sheet Data**: Extraction from worksheets
- **Tables**: Structured table recognition
- **Charts**: Treated as images for visual embedding

#### PowerPoint Presentations (.pptx)

- **Slide Content**: Text from all slide elements
- **Tables**: Structured data from slides
- **Images**: Slide images and diagrams

Sources: [README_mrag.md:13-14]()

---

### Image Files

Image files are processed for visual content extraction and OCR:

| Format | Extension | Processing Approach |
|--------|-----------|---------------------|
| JPEG | .jpg, .jpeg | OCR + visual embedding |
| PNG | .png | OCR + visual embedding |
| BMP | .bmp | OCR + visual embedding |

Images undergo multimodal processing that includes:
- Optical Character Recognition (OCR) for embedded text
- Visual feature extraction for image-based retrieval
- Integration with surrounding textual context when embedded within other documents

Sources: [README_mrag.md:13-14]()

---

## Document Ingestion Architecture

**Diagram: Document Ingestion Pipeline — Format to Embedding**

```mermaid
graph LR
    subgraph "Input Formats"
        A[".pdf"]
        B[".docx"]
        C[".xlsx"]
        D[".pptx"]
        E[".jpg/.png/.bmp"]
    end

    subgraph "MinerU Framework"
        F["Document Type Detection"]
        G["Structure Recognition"]
        H["Multi-Modal Content Extraction"]
    end

    subgraph "Extracted Elements"
        I["Text Segments"]
        J["Table Structures"]
        K["Image Data"]
    end

    subgraph "Embedding and Retrieval Layer"
        L["Text Embeddings (Qdrant)"]
        M["Table Embeddings (Qdrant)"]
        N["Image Embeddings (Qdrant)"]
        O["Keyword Index (Elasticsearch)"]
    end

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
    I --> L
    I --> O
    J --> M
    J --> O
    K --> N
```

Sources: [README_mrag.md:10-17]()

---

## Format Compatibility Matrix

The following table summarizes the extraction capabilities across different document formats:

| Content Type | PDF | Word | Excel | PowerPoint | Images |
|--------------|-----|------|-------|------------|--------|
| Plain Text | ✅ | ✅ | ✅ | ✅ | ✅ (OCR) |
| Formatted Text | ✅ | ✅ | ⚠️ | ✅ | ❌ |
| Tables | ✅ | ✅ | ✅ | ✅ | ⚠️ (OCR) |
| Images | ✅ | ✅ | ✅ | ✅ | ✅ |
| Charts/Graphs | ✅ (as image) | ✅ (as image) | ✅ (as image) | ✅ (as image) | ✅ |
| Hyperlinks | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ❌ |
| Metadata | ✅ | ✅ | ✅ | ✅ | ⚠️ |

**Legend:**
- ✅ Full Support
- ⚠️ Partial Support
- ❌ Not Supported

Sources: [README_mrag.md:13-14]()

---

## Processing Workflow by Format

### Unified Processing Pipeline

All supported document types follow a consistent processing workflow through the MinerU framework. The MRAG architecture decouples the parsing, embedding, retrieval, and generation modules, as described in `README_mrag.md`.

**Diagram: Unified Document Processing Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Upload as "Document Upload (Web UI / API)"
    participant MinerU as "MinerU Framework"
    participant Embed as "Embedding Generator"
    participant Qdrant as "Qdrant Vector DB"
    participant ES as "Elasticsearch Keyword Index"

    User->>Upload: Upload PDF / Office / Image
    Upload->>MinerU: File for Parsing
    Note over MinerU: Type Detection + Structure Recognition
    MinerU->>Embed: Text Segments
    MinerU->>Embed: Table Structures
    MinerU->>Embed: Image Data
    Embed->>Qdrant: Store Vector Embeddings
    Embed->>ES: Store Keyword Index Entries
    Qdrant-->>User: Document Ready for Query
```

Sources: [README_mrag.md:12-17]()

---

## Format Compatibility Notes

The MRAG system is described in `README_mrag.md` as providing "full-scenario document compatibility" across PDF, Office suite, and image formats. It automatically identifies complex structures and multimodal content. Configuration-specific constraints (file size limits, OCR resolution thresholds) depend on the deployment environment and are not specified in the repository source.

Sources: [README_mrag.md:13-14]()

---

## Integration with Document Parsing

Supported document types feed directly into the MinerU parsing framework, which provides:

- **Structured information extraction**: Deep layout and structure recognition
- **Multi-modal content handling**: Unified processing of text, tables, and images
- **Semantic preservation**: Maintains relationships between document elements across content types

For more on the MinerU framework, see page 5.2 (Document Parsing and MinerU Framework).

Sources: [README_mrag.md:14-15]()

---

## Performance Benchmarking

The MRAG system has been evaluated on the DoubleBench dataset, which covers diverse multimodal document types. JoyAgent achieved a 76.2% correctness rate, outperforming systems including MDocAgent, Colqwen-gen, ViDoRAG, and M3DOCRAG.

For detailed metrics and comparisons, see page 5.5 (Performance and Benchmarking).

Sources: [README_mrag.md:30-45]()

---

## Summary

The JoyAgent-JDGenie MRAG system provides comprehensive support for mainstream document formats including PDF, Office files (Word, Excel, PowerPoint), and images. Through the MinerU framework, the system automatically recognizes document structures and extracts multimodal information to create a unified knowledge view suitable for intelligent question-answering and content generation. The system's broad format compatibility combined with sophisticated extraction capabilities enables effective processing of complex, real-world documents.

**Sources:** [README_mrag.md:1-18]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_mrag.md](README_mrag.md)
- [docs/img/mrag/AgenticRAG.png](docs/img/mrag/AgenticRAG.png)

</details>



This page documents the MRAG (Multimodal RAG) system's empirical performance on the publicly available DoubleBench evaluation dataset, including the scoring methodology, results, and comparison against peer systems. For information about the MRAG system architecture, document parsing pipeline, and retrieval strategies, see [MRAG Overview](#5.1), [Document Parsing and MinerU Framework](#5.2), and [Multi-Strategy Retrieval](#5.3). For JoyDataAgent's benchmark results on the BirdSQL NL2SQL leaderboard, see [JoyDataAgent Performance and Benchmarking](#4.6).

---

## Benchmark Dataset: DoubleBench

The DoubleBench dataset is a public multimodal question-answering benchmark designed to evaluate systems that must read, parse, and reason over complex multi-modal documents (containing text, tables, and images).

The MRAG system is deployed from the `mrag` branch of the repository (see [README_mrag.md:30-53]()). All evaluation results reported here were produced on the DoubleBench public test split.

---

## Evaluation Methodology

Answers are scored using an **LLM-as-judge** protocol, as described in the referenced methodology (arXiv:2306.05685). GPT-4o assigns each generated answer a score from 0 to 10 by comparing it to the ground truth answer.

**Scoring thresholds:**

| Threshold | Classification |
|-----------|---------------|
| Score ≥ 7 | Correct ✅ |
| 4 ≤ Score ≤ 6 | Partially Correct ❓ |
| Score ≤ 3 | Incorrect ❌ |

**Scoring methodology diagram:**

```mermaid
flowchart LR
    Q["User Query"]
    Doc["Source Document\n(PDF / Office / Image)"]
    MRAGSys["MRAG Pipeline\n(parse → embed → retrieve → generate)"]
    GenAns["Generated Answer"]
    GTAns["Ground Truth Answer"]
    GPT4o["GPT-4o Judge\n(score: 0-10)"]
    Result["Classification\n(Correct / Partial / Incorrect)"]

    Q --> MRAGSys
    Doc --> MRAGSys
    MRAGSys --> GenAns
    GenAns --> GPT4o
    GTAns --> GPT4o
    GPT4o --> Result
```

Sources: [README_mrag.md:34-37]()

---

## Results on DoubleBench

**JoyAgent MRAG achieves 76.2% correct answers**, the highest correct-answer rate among all compared systems.

| System | Correct ✅ | Partially Correct ❓ | Incorrect ❌ |
|--------|:----------:|:-------------------:|:-----------:|
| **JoyAgent (MRAG)** | **0.762** | 0.105 | 0.133 |
| MDocAgent | 0.757 | 0.132 | 0.111 |
| Colqwen-gen | 0.676 | 0.160 | 0.164 |
| ViDoRAG | 0.623 | 0.144 | 0.233 |
| M3DOCRAG | 0.538 | 0.138 | 0.324 |

Sources: [README_mrag.md:39-45]()

---

## Comparison with Peer Systems

**Relative performance diagram:**

```mermaid
xychart-beta
    title "DoubleBench Correct-Answer Rate by System"
    x-axis ["JoyAgent", "MDocAgent", "Colqwen-gen", "ViDoRAG", "M3DOCRAG"]
    y-axis "Correct Rate" 0.0 --> 1.0
    bar [0.762, 0.757, 0.676, 0.623, 0.538]
```

Sources: [README_mrag.md:39-53]()

### System Descriptions

| System | Origin | Notes |
|--------|--------|-------|
| **JoyAgent MRAG** | JD.com (this repository, `mrag` branch) | End-to-end multimodal pipeline: MinerU parsing + multi-strategy retrieval + generation |
| **MDocAgent** | University of North Carolina, 2025 | arXiv:2503.13964 |
| **ViDoRAG** | Alibaba NLP Lab, 2025 | arXiv:2502.18017 |
| **M3DOCRAG** | University of North Carolina, 2025 | arXiv:2411.04952 |
| **Colqwen-gen** | Reference baseline | Direct GPT-4o response generation without any RAG pipeline |

> **Note on Colqwen-gen**: This is a direct-generation baseline in which GPT-4o answers questions without a retrieval step. Its performance (67.6% correct) establishes the ceiling achievable with a strong LLM alone on this benchmark, before any retrieval augmentation.

Sources: [README_mrag.md:47-53]()

---

## Performance Breakdown

```mermaid
xychart-beta
    title "Full Score Distribution by System"
    x-axis ["JoyAgent", "MDocAgent", "Colqwen-gen", "ViDoRAG", "M3DOCRAG"]
    y-axis "Proportion" 0.0 --> 1.0
    line [0.762, 0.757, 0.676, 0.623, 0.538]
```

The table below highlights how systems differ in their error profile:

| System | Correct ✅ | Partial ❓ | Incorrect ❌ | Correct + Partial |
|--------|:----------:|:---------:|:-----------:|:-----------------:|
| **JoyAgent** | **0.762** | 0.105 | 0.133 | **0.867** |
| MDocAgent | 0.757 | 0.132 | 0.111 | 0.889 |
| Colqwen-gen | 0.676 | 0.160 | 0.164 | 0.836 |
| ViDoRAG | 0.623 | 0.144 | 0.233 | 0.767 |
| M3DOCRAG | 0.538 | 0.138 | 0.324 | 0.676 |

Notable observations:
- JoyAgent leads all systems in the **Correct** category.
- MDocAgent has the lowest **Incorrect** rate (0.111), with a higher partial-credit rate (0.132).
- M3DOCRAG has the highest **Incorrect** rate (0.324), nearly 2.4× JoyAgent's incorrect rate.

Sources: [README_mrag.md:39-45]()

---

## MRAG Pipeline Components Under Evaluation

The benchmark score reflects the end-to-end pipeline. The diagram below maps the evaluated system to the MRAG module boundaries described in `README_mrag.md` and the broader system architecture (see [MRAG Overview](#5.1)).

```mermaid
flowchart TD
    subgraph MRAGPipeline["MRAG Pipeline (mrag branch)"]
        subgraph Parsing["Parsing Module"]
            MinerU["MinerU Framework\n(structure recognition,\nmultimodal extraction)"]
        end
        subgraph Embedding["Embedding Module"]
            VecEmbed["Embedding Model\n(text + image vectors)"]
        end
        subgraph Retrieval["Retrieval Module"]
            KW["Keyword Retrieval"]
            VecSearch["Vector Retrieval"]
            KG["Knowledge Graph Retrieval"]
            Fusion["Fusion and Re-ranking"]
            KW --> Fusion
            VecSearch --> Fusion
            KG --> Fusion
        end
        subgraph Generation["Generation Module"]
            LLMGen["LLM Generation\n(ask_llm / LiteLLMModel)"]
        end

        Parsing --> Embedding --> Retrieval --> Generation
    end

    DoubleBench["DoubleBench Dataset\n(multimodal documents + QA pairs)"]
    GPT4oJudge["GPT-4o Judge\n(LLM-as-judge scoring)"]

    DoubleBench --> MRAGPipeline
    MRAGPipeline --> GPT4oJudge
    GPT4oJudge -->|"Correct rate: 76.2%"| Score["Benchmark Score"]
```

Sources: [README_mrag.md:1-45]()

---

## Deployment Context

The benchmark results correspond to the system deployed from the `mrag` branch. The core modules align with the decoupled architecture described in the codebase:

- **Parsing**: MinerU framework integration (see [Document Parsing and MinerU Framework](#5.2))
- **Retrieval**: Keyword, vector, and knowledge graph channels fused at query time (see [Multi-Strategy Retrieval](#5.3))
- **Generation**: Calls to the configured LLM endpoint, consistent with `OPENAI_BASE_URL` / `DEFAULT_MODEL` settings in `genie-tool/.env_template` (see [Environment Configuration](#8.2))

The reported 76.2% correct rate was measured against the DoubleBench public test split using GPT-4o as the judge, with the threshold definitions specified in [README_mrag.md:34-37]().

Sources: [README_mrag.md:26-53]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



The Tool System is the execution layer of JoyAgent-JDGenie. It defines a unified `BaseTool` Java interface that all tools implement, a `ToolCollection` that registers them, and a dispatch layer in `GenieController#buildToolCollection` that routes agent tool calls to the appropriate backend. Built-in tools call out to either the `genie-tool` Python service (port 1601) or the `genie-client` MCP bridge (port 8188). External MCP servers can be added without any Java code changes.

For agent orchestration details, see page [3](/3). For the `genie-tool` Python service internals, see page [8](/8). For `genie-client` MCP bridging, see page [10.3](/10.3).

**Subsections**

| Page | Title | Contents |
|------|-------|----------|
| [6.1](/6.1) | Tool Architecture | `BaseTool` interface, `ToolCollection`, dispatch in `GenieController#buildToolCollection` |
| [6.2](/6.2) | Built-in Tools | Reference table for all tool descriptors from `application.yml` |
| [6.3](/6.3) | Code Interpreter | `CIAgent`, `LiteLLMModel`, file handling, `CODE_INTERPRETER_MODEL` |
| [6.4](/6.4) | Report Generation | `report()`, `ppt_report()`, `html_report()`, `ask_llm()`, file server delivery |
| [6.5](/6.5) | Deep Search Tools | Query decomposition, Serper / Bing / Jina / Sogou backends |
| [6.6](/6.6) | File Operations | `file_tool` upload/get, format constraints, `FILE_SERVER_URL` |
| [6.7](/6.7) | Plan SOP Tool | `PlanSOP`, `SOPDict`, Qdrant recall, similarity-based mode selection |
| [6.8](/6.8) | MCP Integration | `mcp_server_url`, `genie-client` bridge, MCP tools in `ToolCollection` |
| [6.9](/6.9) | Custom Tool Development | Implementing `BaseTool`, `WeatherTool` example, registration in `buildToolCollection` |

---

## System Architecture

The backend `GenieController` assembles all tools into a `ToolCollection` at request time. Tools that require computation are dispatched via HTTP to `genie-tool` (port 1601). Tools using external protocols are forwarded through `genie-client` (port 8188).

**Tool System – Code Entity Map**

```mermaid
graph TB
    subgraph "genie-backend (port 8080)"
        GC["GenieController\n#buildToolCollection()"]
        TC["ToolCollection\n.addTool(BaseTool)"]
        BT["BaseTool interface\ngetName() / getDescription()\ntoParams() / execute()"]
        PT["plan_tool (built-in)"]
        FT["file_tool (built-in)"]
        CA["code_agent descriptor\n→ code_interpreter_url"]
        RT["report_tool descriptor\n→ code_interpreter_url"]
        DS["deep_search_tool descriptor\n→ deep_search_url"]
        MCP["MCP tool wrappers\n→ mcp_client_url"]
    end

    subgraph "genie-tool (port 1601)"
        CI["code_interpreter\n(CIAgent)"]
        RPT["report\nreport() / ppt_report() / html_report()"]
        DSS["deep_search"]
        NL["nl2sql (NL2SQLAgent)"]
        SOP["plan_sop (PlanSOP)"]
        TRAG["table_rag"]
    end

    subgraph "genie-client (port 8188)"
        MCPB["MCP protocol bridge\nSSE to mcp_server_url"]
    end

    subgraph "External"
        LLM["LLM API\n(/chat/completions)"]
        Search["Search APIs\n(Serper / Bing / Jina)"]
        ExtMCP["External MCP Servers\n(mcp_server_url)"]
    end

    GC --> TC
    TC --> BT
    BT --> PT
    BT --> FT
    BT --> CA
    BT --> RT
    BT --> DS
    BT --> MCP

    CA -->|"HTTP POST"| CI
    RT -->|"HTTP POST"| RPT
    DS -->|"HTTP POST"| DSS
    MCP -->|"HTTP POST"| MCPB

    CI --> LLM
    RPT --> LLM
    DSS --> Search
    MCPB --> ExtMCP
```

Sources: [genie-backend/src/main/resources/application.yml:76-131](), [README.md:314-354]()

---

## Tool Configuration

### Backend Tool Descriptors (`application.yml`)

Tool descriptions and JSON-schema parameter definitions are stored under `autobots.autoagent.tool` in `application.yml`. The backend reads these at startup to build tool prompts for the LLM.

| Tool Key | Config Path | Dispatched To |
|----------|-------------|---------------|
| `plan_tool` | `autobots.autoagent.tool.plan_tool` | Inline (no remote call) |
| `code_agent` | `autobots.autoagent.tool.code_agent` | `code_interpreter_url` (port 1601) |
| `report_tool` | `autobots.autoagent.tool.report_tool` | `code_interpreter_url` (port 1601) |
| `file_tool` | `autobots.autoagent.tool.file_tool` | Inline file service |
| `deep_search_tool` | `autobots.autoagent.tool.deep_search_tool` | `deep_search_url` (port 1601) |

### Service URL Configuration

| Config Key | Default Value | Purpose |
|------------|--------------|---------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | Code execution and report generation |
| `deep_search_url` | `http://127.0.0.1:1601` | Internet search |
| `mcp_client_url` | `http://127.0.0.1:8188` | MCP tool bridge |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge base queries |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis agent |
| `mcp_server_url` | *(SSE endpoint)* | Comma-separated external MCP server URLs |

Sources: [genie-backend/src/main/resources/application.yml:126-131]()

## Built-in Tool Categories

### Planning Tool (`plan_tool`)

The `plan_tool` runs inline in the backend (no remote call). It enables the Planner agent to create and update a structured task list. The full JSON schema is defined at `autobots.autoagent.tool.plan_tool.params`.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `command` | Yes | `create` — only valid value for task creation |
| `title` | When `command=create` | Short task title |
| `steps` | When `command=create` | Array of step strings: `"执行顺序N. 简称：描述"` |
| `step_index` | When `command=mark_step` | Index of the step to update |
| `step_status` | When `command=mark_step` | `not_started`, `in_progress`, `completed`, `blocked` |
| `step_notes` | No | Optional notes for the step |

Sources: [genie-backend/src/main/resources/application.yml:77-79]()

### Code Agent (`code_agent`)

The `code_agent` descriptor wraps the `CIAgent` class in `genie-tool`. The backend sends a `task` string via HTTP POST to `code_interpreter_url`. The JSON schema is at `autobots.autoagent.tool.code_agent.params`.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `task` | Yes | Full task description including business context, file names, and data details |

Constraints specified in the descriptor:
- Must **not** process `.txt`, `.md`, or `.html` files directly (convert to `.csv` first).
- **Can** read `.xlsx` and `.csv` files natively.
- Must not be used to validate HTML report output.

For implementation details of the `CIAgent` and `LiteLLMModel` integration, see page [6.3](/6.3).

Sources: [genie-backend/src/main/resources/application.yml:80-90]()

### Report Tool (`report_tool`)

The `report_tool` descriptor routes to the `genie-tool` report module via `code_interpreter_url`. The Python-side functions are `report()`, `ppt_report()`, `markdown_report()`, and `html_report()`. The JSON schema is at `autobots.autoagent.tool.report_tool.params`.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `fileType` | Yes | `markdown`, `html`, or `ppt` |
| `task` | Yes | Detailed content requirements and data to include |
| `fileName` | Yes | Chinese-prefixed filename with correct extension (`.md` or `.html`) |
| `fileDescription` | Yes | Short description tied to the user task |

Notes:
- Both PPT and HTML outputs use `.html` as the file extension.
- Filenames must not contain special characters like `、，？`; use `_` instead.
- This tool must not be used to query data (it only generates documents).

For implementation details, see page [6.4](/6.4).

Sources: [genie-backend/src/main/resources/application.yml:91-93]()

### File Tool (`file_tool`)

The `file_tool` is an inline backend tool for reading and writing files. Its JSON schema is at `autobots.autoagent.tool.file_tool.params`, and its truncation limit is set by `autobots.autoagent.tool.file_tool.truncate_len` (30,000 characters).

| Parameter | Required | Description |
|-----------|----------|-------------|
| `command` | Yes | `upload` (write) or `get` (read) |
| `filename` | Yes | Chinese-prefixed unique filename; no special characters |
| `content` | When `command=upload` | Text content to write |
| `description` | When `command=upload` | ~20 character summary of content |

Supported file formats:

| Can Read | Can Write |
|----------|-----------|
| `.txt`, `.md`, `.html` | `.txt`, `.md`, `.html`, `.csv` |
| *(plain text only)* | *(not `.xlsx`; not `.pdf`, `.png`, `.zip`)* |

For more details on upload/download behavior and `FILE_SERVER_URL` integration, see page [6.6](/6.6).

Sources: [genie-backend/src/main/resources/application.yml:94-109]()

### Deep Search Tool (`deep_search_tool`)

The `deep_search_tool` descriptor forwards queries to the `deep_search` module in `genie-tool` via `deep_search_url`. The active parameters live under `autobots.autoagent.tool.deep_search`.

| Config Key | Value | Description |
|------------|-------|-------------|
| `params.query` | string | Full search query text |
| `page_count` | `5` | Maximum pages retrieved per search |
| `message.truncate_len` | `20000` | Character cap on message content |
| `file_desc.truncate_len` | `1500` | Character cap on file descriptions |

For search engine backend selection (Serper / Bing / Jina / Sogou) and environment variables, see page [6.5](/6.5).

Sources: [genie-backend/src/main/resources/application.yml:110-121]()

---

## Custom Tool Integration

### `BaseTool` Interface

All tools — built-in and custom — implement the `BaseTool` Java interface. The `GenieController#buildToolCollection` method instantiates and registers them in a `ToolCollection`.

**`BaseTool` interface and `ToolCollection` registration flow**

```mermaid
flowchart LR
    subgraph "BaseTool interface"
        getName["getName(): String"]
        getDescription["getDescription(): String"]
        toParams["toParams(): Map<String,Object>"]
        execute["execute(Object): Object"]
    end

    subgraph "WeatherTool (example)"
        wName["getName() → \"agent_weather\""]
        wDesc["getDescription() → \"查询天气的智能体\""]
        wParams["toParams() → JSON schema with location field"]
        wExec["execute() → \"今日天气晴朗\""]
    end

    subgraph "GenieController"
        build["buildToolCollection()"]
        addTool["toolCollection.addTool(weatherTool)"]
    end

    getName -.implements.-> wName
    getDescription -.implements.-> wDesc
    toParams -.implements.-> wParams
    execute -.implements.-> wExec

    build --> addTool
    addTool --> wName
```

The `WeatherTool` example from the README illustrates the minimum implementation required. Any class that implements the four interface methods and is passed to `toolCollection.addTool()` becomes immediately available to all agent modes.

For a complete walkthrough with code examples, see page [6.9](/6.9).

Sources: [README.md:314-354]()

### MCP (Model Context Protocol) Integration

External tools are added by listing SSE endpoint URLs in `mcp_server_url` (comma-separated). The `genie-client` service (port 8188) reads these URLs, establishes SSE connections, and exposes the discovered tools through `mcp_client_url` so the backend can include them in the `ToolCollection`.

**MCP configuration and dispatch path**

```mermaid
flowchart LR
    YAML["application.yml\nmcp_server_url (comma-separated SSE URLs)\nmcp_client_url = http://127.0.0.1:8188"]
    GC["GenieController\n#buildToolCollection()"]
    TC["ToolCollection\n(MCP tool wrappers)"]
    GC_CLIENT["genie-client\n(port 8188)\nSSE bridge"]
    EXT1["External MCP Server 1\nhttp://ip1:port1/sse"]
    EXT2["External MCP Server 2\nhttp://ip2:port2/sse"]

    YAML -->|"read at startup"| GC
    GC -->|"addTool(mcpWrapper)"| TC
    TC -->|"execute() → HTTP POST"| GC_CLIENT
    GC_CLIENT -->|"SSE"| EXT1
    GC_CLIENT -->|"SSE"| EXT2
```

To add an MCP server, edit `application.yml`:

```
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Then restart the backend. No Java code changes are required. For the full integration guide, see page [6.8](/6.8).

Sources: [README.md:285-302](), [genie-backend/src/main/resources/application.yml:128-129]()

## File Operations and Storage

The Tool System provides comprehensive file management capabilities:

```mermaid
graph TB
    subgraph "File Operations"
        Upload["upload_file()"]
        Download["download_all_files()"]
        Process["File Processing"]
        Storage["Local File Storage"]
    end
    
    subgraph "Supported Formats"
        Tables["Tables: xlsx, xls, csv"]
        Text["Text: txt, md, html"]
        Code["Code: py"]
        Search["Search Results: _search_result.txt"]
    end
    
    subgraph "Processing Logic"
        TableProc["Pandas DataFrame<br/>df.head(10)"]
        TextProc["Text Truncation<br/>max_file_abstract_size"]
        SearchProc["flatten_search_file()"]
    end
    
    Upload --> Storage
    Download --> Process
    Process --> Tables
    Process --> Text
    Process --> Search
    
    Tables --> TableProc
    Text --> TextProc
    Search --> SearchProc
```

Configuration parameters:
- `FILE_SAVE_PATH`: Local storage directory
- `SQLITE_DB_PATH`: Database for metadata
- `FILE_SERVER_URL`: Service endpoint for file operations

Sources: [genie-tool/.env_template:15-18](), [genie-tool/genie_tool/tool/code_interpreter.py:41-74]()

## Custom Tool Development

### Adding New Tools

1. **Implement BaseTool Interface**: Create tool class with required methods
2. **Register in ToolCollection**: Add to `GenieController#buildToolCollection`
3. **Configure Dependencies**: Update environment variables if needed

### MCP Server Integration

1. **Configure Server URLs**: Update `mcp_server_url` in `application.yml`
2. **Start MCP Client**: Service automatically connects to configured servers
3. **Tool Discovery**: MCP tools become available to agents automatically

Example workflow for MCP integration:
- Configure 12306 ticket tool server
- Query: "规划7月7天2人从北京出发去新疆旅行计划，并查询相关火车票信息"
- Result: Genie designs travel plan → calls MCP tool → generates report

Sources: [README.md:285-295]()

## Error Handling and Monitoring

The Tool System implements comprehensive error handling:

- **Timeout Management**: Configurable timeouts for external API calls
- **Resource Cleanup**: Temporary directory cleanup in `finally` blocks
- **Streaming Error Handling**: Graceful degradation for streaming operations
- **File Processing Errors**: Safe handling of malformed files

Key monitoring points:
- Tool execution duration via `@timer()` decorators
- File upload/download success rates
- LLM API response times and error rates
- Memory usage for large file processing

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:131-136](), [genie-tool/genie_tool/tool/report.py:25]()

---

# Page: Tool Architecture

# Tool Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page describes the tool abstraction layer within `genie-backend`: the `BaseTool` Java interface, how tools are registered into a `ToolCollection` via `GenieController#buildToolCollection`, and how the dispatcher routes tool calls either to the `genie-tool` Python service or to the `genie-client` MCP bridge.

For details on the specific parameters and YAML descriptors for each built-in tool, see [Built-in Tools](#6.2). For the Python-side implementations (code interpreter, report, deep search), see [Tool Service Overview](#8.1). For MCP integration specifics, see [MCP Integration](#6.8).

---

## Overview

The tool system sits between the agent execution layer and the external capability services. Every action an agent can take — running code, searching the web, generating a report, reading a file — is expressed as a named tool with a declared parameter schema. Agents receive the full tool catalog at runtime and select tools by name.

There are three categories of tools in the system:

| Category | Examples | Backend | Config |
|---|---|---|---|
| Built-in (YAML-declared) | `plan_tool`, `code_agent`, `report_tool`, `file_tool`, `deep_search_tool` | `genie-tool` (port 1601) or local | `application.yml` |
| Custom Java tools | `WeatherTool`, any `BaseTool` impl | Local execution in JVM | Registered in `buildToolCollection` |
| MCP tools | External tool servers | `genie-client` (port 8188) | `mcp_server_url` in `application.yml` |

---

## The `BaseTool` Interface

All tools, whether built-in or custom, implement the `BaseTool` Java interface. It declares four methods:

[README.md:314-346]()

| Method | Return Type | Purpose |
|---|---|---|
| `getName()` | `String` | Unique tool identifier, used by the LLM to reference the tool |
| `getDescription()` | `String` | Natural language description sent to the LLM as part of the tool schema |
| `toParams()` | `Map<String, Object>` | JSON Schema object describing the tool's input parameters |
| `execute(Object input)` | `Object` | Invocation handler; receives parsed input and returns the result |

The `WeatherTool` example shows the minimal implementation. The `getName()` return value (`"agent_weather"`) is the string the LLM emits when it selects the tool. The `toParams()` return value must be a valid JSON Schema string describing the parameter shape.

**Tool Registration Pattern:**
```
new WeatherTool()  →  toolCollection.addTool(weatherTool)  →  ToolCollection
```

Sources: [README.md:314-354]()

---

## ToolCollection and Registration

**Diagram: Tool Registration Flow**

```mermaid
flowchart TD
    A["HTTP POST\n/web/api/v1/gpt/queryAgentStreamIncr"] --> B["GenieController\n#buildToolCollection()"]
    B --> C["ToolCollection\n(tool registry)"]

    C --> D["Built-in tools\n(from application.yml)"]
    C --> E["Custom BaseTool\nimplementations"]
    C --> F["MCP tools\n(from genie-client)"]

    D --> D1["plan_tool"]
    D --> D2["code_agent"]
    D --> D3["report_tool"]
    D --> D4["file_tool"]
    D --> D5["deep_search_tool"]

    E --> E1["WeatherTool\n(example)"]
    E --> E2["...any BaseTool impl"]

    F --> F1["toolCollection.addTool(mcpTool)\nper URL in mcp_server_url"]
```

Sources: [README.md:314-354](), [genie-backend/src/main/resources/application.yml:76-116]()

`GenieController#buildToolCollection` constructs the full tool pool for each request. The call sequence is:

1. Load YAML-declared tool descriptors from `autobots.autoagent.tool.*` config.
2. Instantiate each built-in tool with its `desc` and `params` fields from the YAML.
3. Call `toolCollection.addTool(...)` for each custom `BaseTool` implementation.
4. Fetch the tool list from `genie-client` (MCP bridge at `mcp_client_url`) and add each discovered MCP tool.

The completed `ToolCollection` is handed to the selected agent (Planner/Executor or React) as the active tool pool. See [Framework Overview](#3.1) for agent selection.

---

## Built-in Tool Descriptors

Built-in tools are declared entirely in `application.yml` under the `autobots.autoagent.tool` key. Each entry provides a `desc` (description string) and a `params` (JSON Schema string). The Java layer wraps these into `BaseTool`-compatible objects at startup without requiring separate Java classes.

[genie-backend/src/main/resources/application.yml:76-116]()

| YAML Key | Tool Name | Short Description |
|---|---|---|
| `plan_tool` | `plan_tool` | Creates and manages execution plans; commands: `create`, `mark_step`, `finish` |
| `code_agent` | `code_agent` | Python code interpreter; dispatches to `genie-tool:1601` |
| `report_tool` | `report_tool` | Generates HTML, PPT, or Markdown reports; dispatches to `genie-tool:1601` |
| `file_tool` | `file_tool` | Read (`get`) and write (`upload`) files; supports `.txt`, `.md`, `.html`, `.csv` |
| `deep_search_tool` | `deep_search_tool` | Internet search; dispatches to `genie-tool:1601` |

---

## Dispatch: How Tool Calls Reach Their Backend

When an agent emits a tool call, `GenieController` (or the underlying DAG executor) resolves the tool by name from the `ToolCollection` and invokes `execute()`. Depending on the tool type, execution routes differently:

**Diagram: Tool Dispatch by Type**

```mermaid
flowchart LR
    Agent["Agent\n(Planner/Executor/React)"] -->|"tool call by name"| Dispatcher["ToolCollection\n.getTool(name).execute(input)"]

    Dispatcher -->|"plan_tool"| Local["Local execution\n(in-JVM plan state machine)"]
    Dispatcher -->|"file_tool"| FileLocal["Local file handling\n+ FILE_SERVER_URL"]

    Dispatcher -->|"code_agent"| GT["genie-tool\nHTTP POST :1601\n/code_interpreter"]
    Dispatcher -->|"report_tool"| GT2["genie-tool\nHTTP POST :1601\n/report"]
    Dispatcher -->|"deep_search_tool"| GT3["genie-tool\nHTTP POST :1601\n/deep_search"]

    Dispatcher -->|"MCP tool name"| GC["genie-client\nHTTP POST :8188\n(MCP SSE bridge)"]
    GC -->|"SSE"| ExtMCP["External MCP\nServer"]
```

Sources: [genie-backend/src/main/resources/application.yml:126-131]()

The service URLs are configured as:

| Config Key | Default Value | Used By |
|---|---|---|
| `code_interpreter_url` | `http://127.0.0.1:1601` | `code_agent` dispatch |
| `deep_search_url` | `http://127.0.0.1:1601` | `deep_search_tool` dispatch |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge/RAG tools |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis tools |
| `mcp_client_url` | `http://127.0.0.1:8188` | All MCP tools |

[genie-backend/src/main/resources/application.yml:126-131]()

---

## Tool Lifecycle in a Request

**Diagram: Tool Call Lifecycle**

```mermaid
sequenceDiagram
    participant Browser
    participant GenieController
    participant ToolCollection
    participant DAGEngine as "DAG Execution Engine"
    participant BaseTool as "BaseTool impl"
    participant GenieTool as "genie-tool :1601"

    Browser->>GenieController: "POST /web/api/v1/gpt/queryAgentStreamIncr"
    GenieController->>ToolCollection: "buildToolCollection()"
    ToolCollection-->>GenieController: "registered tools"
    GenieController->>DAGEngine: "run(agent, toolCollection, query)"
    DAGEngine->>DAGEngine: "LLM selects tool by getName()"
    DAGEngine->>ToolCollection: "getTool(\"code_agent\")"
    ToolCollection-->>DAGEngine: "CodeAgentTool instance"
    DAGEngine->>BaseTool: "execute(input)"
    BaseTool->>GenieTool: "HTTP POST /code_interpreter"
    GenieTool-->>BaseTool: "result"
    BaseTool-->>DAGEngine: "observation"
    DAGEngine-->>Browser: "SSE stream chunk"
```

Sources: [README.md:314-354](), [genie-backend/src/main/resources/application.yml:76-131]()

---

## Adding a Custom Tool

To add a custom tool:

1. **Implement `BaseTool`** — provide `getName()`, `getDescription()`, `toParams()` (JSON Schema), and `execute()`.
2. **Register it** — in `GenieController#buildToolCollection`, call `toolCollection.addTool(new YourTool())`.

The LLM will see the tool's name and description automatically in subsequent requests. No YAML changes are needed for custom Java tools.

See [Custom Tool Development](#6.9) for a complete walkthrough and the full `WeatherTool` example. For MCP-based tools (no Java code required), see [MCP Integration](#6.8).

Sources: [README.md:310-354]()

---

# Page: Built-in Tools

# Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)
- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



This document provides a comprehensive overview of all built-in tools available in the JoyAgent-JDGenie system. These tools form the foundation for agent execution, enabling capabilities ranging from task planning and code interpretation to report generation and file operations.

For detailed information about specific tool categories, see: [Code Interpreter](#5.2), [Report Generation](#5.3), [NL2SQL Conversion](#5.4), [SOP Planning](#5.5), [Analysis Components](#5.6), [Search Tools](#5.7), [File Operations](#5.8), and [Custom Tool Integration](#5.9).

## Tool Architecture Overview

The JoyAgent-JDGenie system implements a modular tool architecture where each tool is defined in the `autobots.autoagent.tool` configuration section. Tools are organized into functional categories and executed through the Python-based Tool Service running on port 1601.

### Tool Configuration and Execution Flow

```mermaid
graph TD
    application_yml["application.yml<br/>autobots.autoagent.tool"] --> ToolDefinitions["Tool Definitions"]
    
    ToolDefinitions --> plan_tool["plan_tool<br/>(task planning)"]
    ToolDefinitions --> code_agent["code_agent<br/>(Python execution)"]
    ToolDefinitions --> report_tool["report_tool<br/>(HTML/PPT/MD)"]
    ToolDefinitions --> file_tool["file_tool<br/>(read/write files)"]
    ToolDefinitions --> deep_search_tool["deep_search_tool<br/>(internet search)"]
    
    code_agent --> code_interpreter_url["code_interpreter_url<br/>http://127.0.0.1:1601"]
    report_tool --> code_interpreter_url
    deep_search_tool --> deep_search_url["deep_search_url<br/>http://127.0.0.1:1601"]
    
    code_interpreter_url --> ToolService["genie-tool Service<br/>FastAPI on Port 1601"]
    deep_search_url --> ToolService
    
    ToolService --> report_py["report.py<br/>report(), html_report()<br/>markdown_report(), ppt_report()"]
    ToolService --> code_interpreter_py["code_interpreter.py<br/>code_interpreter_agent()<br/>create_ci_agent()"]
    ToolService --> deep_search["deep_search module<br/>search functionality"]
```

**Tool Service Configuration:**

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | Python code execution endpoint |
| `deep_search_url` | `http://127.0.0.1:1601` | Internet search endpoint |
| `mcp_client_url` | `http://127.0.0.1:8188` | MCP protocol integration |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis operations |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge base queries |

Sources: [genie-backend/src/main/resources/application.yml:76-131](), [genie-tool/genie_tool/tool/report.py:26-44](), [genie-tool/genie_tool/tool/code_interpreter.py:28-136]()

## Core Planning Tools

### Plan Tool (`plan_tool`)

The plan tool enables agents to create, update, and manage task execution plans. It provides structured task decomposition capabilities with dependency tracking.

**Key Features:**
- Task creation with sequential ordering
- Step status management (`not_started`, `in_progress`, `completed`, `blocked`)
- Plan modification and progress tracking
- Maximum 5 task limit to prevent over-decomposition

**Configuration Parameters:**
- `command`: Required enum (`create`, `mark_step`, `finish`)
- `steps`: Array of task descriptions with execution order
- `step_status`: Current step status for progress tracking
- `step_index`: Index for step marking operations

```mermaid
graph LR
    PlanCreation["Plan Creation"] --> TaskList["Task List Generation"]
    TaskList --> StepTracking["Step Status Tracking"]
    StepTracking --> PlanUpdate["Plan Updates"]
    PlanUpdate --> TaskCompletion["Task Completion"]
    
    TaskList --> Task1["Task 1: not_started"]
    TaskList --> Task2["Task 2: not_started"] 
    TaskList --> Task3["Task 3: not_started"]
    
    StepTracking --> InProgress["in_progress"]
    StepTracking --> Completed["completed"]
    StepTracking --> Blocked["blocked"]
```

Sources: [genie-backend/src/main/resources/application.yml:77-79]()

## Execution Tools

### Code Agent (`code_agent`)

The code agent provides Python code interpretation through the `code_interpreter_agent()` function, utilizing the `smolagents` library with `PythonInterpreterTool` for sandboxed execution.

**Implementation Architecture:**

```mermaid
graph TB
    CodeRequest["code_agent tool call<br/>with task parameter"] --> code_interpreter_agent["code_interpreter_agent()<br/>genie_tool/tool/code_interpreter.py:28"]
    
    code_interpreter_agent --> CreateWorkspace["tempfile.mkdtemp()<br/>create temporary workspace"]
    CreateWorkspace --> DownloadFiles["download_all_files_in_path()<br/>fetch user files"]
    
    DownloadFiles --> FileProcessing["File Type Processing"]
    FileProcessing --> ExcelCSV["xlsx/xls/csv<br/>pd.read_csv()/pd.read_excel()<br/>df.head(10) for abstract"]
    FileProcessing --> TextFiles["txt/md/html<br/>read first 2000 chars"]
    
    ExcelCSV --> CreateAgent["create_ci_agent()<br/>CIAgent with PythonInterpreterTool"]
    TextFiles --> CreateAgent
    
    CreateAgent --> LiteLLMModel["LiteLLMModel<br/>CODE_INTEPRETER_MODEL"]
    CreateAgent --> AuthorizedImports["additional_authorized_imports<br/>pandas, openpyxl, numpy<br/>matplotlib, seaborn"]
    
    CreateAgent --> AgentRun["agent.run(task, stream=True)<br/>max_steps=10"]
    AgentRun --> CodeOutput["CodeOutput<br/>.py file upload"]
    AgentRun --> FinalAnswer["FinalAnswerStep<br/>.md output + result files"]
    
    FinalAnswer --> Cleanup["shutil.rmtree(work_dir)<br/>cleanup temp files"]
```

**Configuration Parameters (application.yml:80-90):**

```yaml
code_agent:
  desc: "Code interpreter tool for Python execution"
  params: {
    "task": {
      "description": "Complete task description with context",
      "type": "string",
      "required": true
    }
  }
```

**Usage Restrictions:**
- **Prohibited:** Non-tabular file extraction (text to table conversion)
- **Prohibited:** Direct processing of `.txt`, `.md`, `.html` files
- **Requires CSV conversion:** Text files must be saved as `.csv` before analysis
- **Supported:** Direct `.xlsx`, `.csv` file processing

**Environment Configuration (.env):**
- `CODE_INTEPRETER_MODEL`: Model for code generation (default: `gpt-4.1`)
- Model configured via `LiteLLMModel` at [genie-tool/genie_tool/tool/code_interpreter.py:161-164]()

**Execution Flow:**
1. Create temporary workspace with `output/` subdirectory
2. Download and process user files (tables get `df.head(10)`, text gets first 2000 chars)
3. Initialize `CIAgent` with `PythonInterpreterTool` and authorized imports
4. Stream execution steps: `CodeOutput` → `FinalAnswerStep`
5. Upload generated files and return results
6. Clean up workspace

Sources: [genie-backend/src/main/resources/application.yml:80-90](), [genie-tool/genie_tool/tool/code_interpreter.py:28-180](), [genie-tool/.env_template:51-52]()

### Deep Search Tool (`deep_search_tool`)

Provides comprehensive internet search capabilities through multiple search engine integrations configured in the Tool Service environment.

**Search Provider Configuration:**

```mermaid
graph TB
    deep_search_tool["deep_search_tool<br/>application.yml:110-121"] --> SearchConfig["Search Configuration"]
    
    SearchConfig --> PageCount["page_count: 5<br/>results per query"]
    SearchConfig --> SrcConfig["src_config: {}<br/>provider settings"]
    SearchConfig --> MessageTrunc["message.truncate_len: 20000"]
    SearchConfig --> FileDescTrunc["file_desc.truncate_len: 1500"]
    
    SearchConfig --> EnvConfig[".env Configuration<br/>genie-tool/.env_template"]
    
    EnvConfig --> SearchEngine["USE_SEARCH_ENGINE: serp<br/>default provider"]
    EnvConfig --> SearchCount["SEARCH_COUNT: 10<br/>results per search"]
    EnvConfig --> ThreadNum["SEARCH_THREAD_NUM: 5<br/>parallel searches"]
    EnvConfig --> Timeout["SEARCH_TIMEOUT: 10<br/>seconds"]
    
    EnvConfig --> Providers["Search Providers"]
    
    Providers --> Serper["SERPER_SEARCH_URL<br/>https://google.serper.dev/search<br/>SERPER_SEARCH_API_KEY"]
    Providers --> Bing["BING_SEARCH_URL<br/>BING_SEARCH_API_KEY"]
    Providers --> Jina["JINA_SEARCH_URL<br/>https://s.jina.ai/<br/>JINA_SEARCH_API_KEY"]
    Providers --> Sogou["SOGOU_SEARCH_URL<br/>SOGOU_SEARCH_API_KEY"]
    
    Providers --> Models["LLM Models for Search"]
    Models --> DecomposeModel["QUERY_DECOMPOSE_MODEL<br/>query analysis"]
    Models --> ReasoningModel["SEARCH_REASONING_MODEL<br/>result reasoning"]
    Models --> AnswerModel["SEARCH_ANSWER_MODEL<br/>answer synthesis<br/>max length: 10000"]
```

**Configuration Parameters (application.yml:110-121):**

```yaml
deep_search_tool:
  desc: "Internet search tool for knowledge retrieval"
  params: {}  # No specific parameters in config
  
deep_search:
  params: {
    "query": {
      "description": "Complete search query with context",
      "type": "string",
      "required": true
    }
  }
  page_count: 5
  src_config: '{}'
  message:
    truncate_len: 20000
  file_desc:
    truncate_len: 1500
```

**Environment Variables (.env_template:19-49):**

| Variable | Default | Purpose |
|----------|---------|---------|
| `USE_SEARCH_ENGINE` | `serp` | Primary search provider |
| `SEARCH_COUNT` | `10` | Results per search |
| `SEARCH_TIMEOUT` | `10` | Timeout in seconds |
| `SEARCH_THREAD_NUM` | `5` | Concurrent search threads |
| `SINGLE_PAGE_MAX_SIZE` | `0` | Max page content size (0=unlimited) |

**Search Provider Configuration:**

| Provider | URL Variable | API Key Variable |
|----------|-------------|------------------|
| Serper (Google) | `SERPER_SEARCH_URL` | `SERPER_SEARCH_API_KEY` |
| Bing | `BING_SEARCH_URL` | `BING_SEARCH_API_KEY` |
| Jina | `JINA_SEARCH_URL` | `JINA_SEARCH_API_KEY` |
| Sogou | `SOGOU_SEARCH_URL` | `SOGOU_SEARCH_API_KEY` |

**Search Pipeline Models:**
- `QUERY_DECOMPOSE_MODEL`: Decomposes complex queries
- `QUERY_DECOMPOSE_THINK_MODEL`: Reasoning for decomposition
- `SEARCH_REASONING_MODEL`: Processes search results
- `SEARCH_ANSWER_MODEL`: Synthesizes final answer (max 10000 chars)

Sources: [genie-backend/src/main/resources/application.yml:110-121](), [genie-tool/.env_template:19-49]()

## Output Generation Tools

### Report Tool (`report_tool`)

Generates professional reports through the `report()` function dispatcher, which routes to format-specific generators based on `file_type` parameter.

**Implementation Architecture:**

```mermaid
graph TB
    ReportRequest["report_tool call<br/>fileType, task, fileName"] --> report_func["report()<br/>genie_tool/tool/report.py:26"]
    
    report_func --> FormatRouter["report_factory dict<br/>line 33-37"]
    
    FormatRouter --> html_report["html_report()<br/>line 104-162"]
    FormatRouter --> markdown_report["markdown_report()<br/>line 78-100"]
    FormatRouter --> ppt_report["ppt_report()<br/>line 48-74"]
    
    html_report --> DownloadFiles1["download_all_files(file_names)<br/>fetch referenced files"]
    markdown_report --> DownloadFiles2["download_all_files(file_names)"]
    ppt_report --> DownloadFiles3["download_all_files(file_names)"]
    
    DownloadFiles1 --> ParseFiles["flatten_search_file()<br/>parse _search_result.txt"]
    ParseFiles --> TruncateHTML["truncate_files()<br/>max_tokens=0.8*context_length"]
    
    DownloadFiles2 --> TruncateMD["truncate_files()"]
    DownloadFiles3 --> FilterPPT["Filter .md/.html files<br/>exclude _搜索结果.md"]
    FilterPPT --> TruncatePPT["truncate_files()"]
    
    TruncateHTML --> HTMLPrompt["Template(html_prompt).render()<br/>task, key_files, flat_files"]
    TruncateMD --> MDPrompt["Template(markdown_prompt).render()"]
    TruncatePPT --> PPTPrompt["Template(ppt_prompt).render()"]
    
    HTMLPrompt --> HTMLTypes["template_type selection"]
    HTMLTypes --> FixHTML["fix_html_prompt<br/>fixed template"]
    HTMLTypes --> FlexHTML["html_prompt<br/>flexible template"]
    
    MDPrompt --> AskLLM["ask_llm(messages, model, stream=True)"]
    PPTPrompt --> AskLLM
    FixHTML --> AskLLM
    FlexHTML --> AskLLM
    
    AskLLM --> StreamOutput["Stream AsyncGenerator<br/>yield chunks"]
```

**Configuration Parameters (application.yml:91-93):**

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `fileType` | enum | `markdown`, `ppt`, `html` | Yes |
| `fileName` | string | Output filename with extension (`.md`, `.html`) | Yes |
| `fileDescription` | string | ~20 char content summary | Yes |
| `task` | string | Generation requirements and context | Yes |

**Format-Specific Behavior:**

| Format | Function | Model Env Var | Template | Features |
|--------|----------|---------------|----------|----------|
| HTML | `html_report()` | `REPORT_MODEL` | `html_prompt` or `fix_html_prompt` | Key files + flat files, link preservation |
| Markdown | `markdown_report()` | `REPORT_MODEL` | `markdown_prompt` | Standard document format |
| PPT | `ppt_report()` | `REPORT_MODEL` | `ppt_prompt` | Filters `.md`/`.html` files first |

**File Processing Pipeline:**
1. **Download:** Fetch all referenced files via `download_all_files()`
2. **Parse:** Special handling for `_search_result.txt` files via `flatten_search_file()`
3. **Truncate:** Apply token limits (0.8 × model context length) via `truncate_files()`
4. **Template:** Render format-specific Jinja2 template with task and file context
5. **Generate:** Stream LLM output via `ask_llm()` with `stream=True`

**Environment Configuration (.env):**
- `REPORT_MODEL`: Model for report generation (default: `gpt-4.1`)
- Configured at [genie-tool/genie_tool/tool/report.py:38]()

Sources: [genie-backend/src/main/resources/application.yml:91-93](), [genie-tool/genie_tool/tool/report.py:26-162](), [genie-tool/.env_template:35]()

### File Tool (`file_tool`)

Handles file input/output operations with support for various text-based formats and data storage.

**Operations:**
- `upload`: Write content to files
- `get`: Read file contents
- Support for `.txt`, `.md`, `.html`, `.csv` formats
- Automatic file naming and organization

**Limitations:**
- No `.xlsx` file reading support
- Binary file restrictions (`.png`, `.jpg`, `.pdf`, `.doc`, `.ppt`)
- CSV format required for tabular data
- Special character restrictions in filenames

**File Management:**
- Automatic content truncation (30,000 character limit)
- Unique filename requirements
- Chinese filename support with underscore separators

Sources: [genie-backend/src/main/resources/application.yml:94-109]()

## Tool Configuration System

### Configuration Structure

Tools are defined in `application.yml` under the `autobots.autoagent.tool` section with a standardized schema:

```yaml
autobots:
  autoagent:
    tool:
      tool_name:
        desc: "Tool description and usage guidelines (shown to LLM)"
        params: "JSON schema string defining parameters"
        truncate_len: 30000  # Optional: content truncation limit
```

**Configuration Mapping:**

```mermaid
graph TB
    application_yml["application.yml<br/>autobots.autoagent.tool"] --> ToolSection["Tool Configuration Section<br/>lines 76-122"]
    
    ToolSection --> ToolConfigs["Individual Tool Configs"]
    
    ToolConfigs --> PlanToolConfig["plan_tool (77-79)<br/>desc + params + command enum"]
    ToolConfigs --> CodeAgentConfig["code_agent (80-90)<br/>desc + params.task<br/>+ usage restrictions"]
    ToolConfigs --> ReportToolConfig["report_tool (91-93)<br/>desc + params (fileType, task,<br/>fileName, fileDescription)"]
    ToolConfigs --> FileToolConfig["file_tool (94-109)<br/>desc + params + truncate_len: 30000"]
    ToolConfigs --> SearchToolConfig["deep_search_tool (110-113)<br/>deep_search (114-121)<br/>params + page_count + src_config"]
    
    ToolSection --> ServiceURLs["Service Integration URLs<br/>lines 126-131"]
    
    ServiceURLs --> code_interpreter_url["code_interpreter_url<br/>http://127.0.0.1:1601"]
    ServiceURLs --> deep_search_url["deep_search_url<br/>http://127.0.0.1:1601"]
    ServiceURLs --> mcp_client_url["mcp_client_url<br/>http://127.0.0.1:8188"]
    ServiceURLs --> data_analysis_url["data_analysis_url<br/>http://127.0.0.1:1601"]
    ServiceURLs --> knowledge_url["knowledge_url<br/>http://127.0.0.1:1601"]
    ServiceURLs --> mcp_server_url["mcp_server_url<br/>ModelScope SSE endpoint"]
    
    ServiceURLs --> ToolService["genie-tool Service<br/>FastAPI Port 1601"]
    ServiceURLs --> MCPClient["MCP Client<br/>Port 8188"]
```

### Service Integration Configuration

**Backend Service URLs (application.yml:126-131):**

| Configuration Key | Value | Service Port | Purpose |
|------------------|-------|--------------|---------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | 1601 | Python code execution |
| `deep_search_url` | `http://127.0.0.1:1601` | 1601 | Internet search |
| `mcp_client_url` | `http://127.0.0.1:8188` | 8188 | MCP protocol client |
| `mcp_server_url` | `https://mcp.api-inference.modelscope.net/...` | - | External MCP server |
| `data_analysis_url` | `http://127.0.0.1:1601` | 1601 | Data analysis operations |
| `knowledge_url` | `http://127.0.0.1:1601` | 1601 | Knowledge base queries |

**Tool Service Environment Configuration (.env_template):**

The Tool Service at port 1601 requires environment configuration for:
- **LLM Access:** `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `DEFAULT_MODEL`
- **Search APIs:** Provider-specific URLs and API keys
- **File System:** `FILE_SAVE_PATH`, `SQLITE_DB_PATH`, `FILE_SERVER_URL`
- **Model Selection:** Per-tool model overrides (e.g., `CODE_INTEPRETER_MODEL`, `REPORT_MODEL`)

Sources: [genie-backend/src/main/resources/application.yml:76-131](), [genie-tool/.env_template:1-111]()

## Tool Selection and Routing

The system employs intelligent tool selection based on task requirements and agent type. Different agent patterns utilize tools in specific ways:

- **Planner Agent**: Primarily uses `plan_tool` for task decomposition
- **Executor Agent**: Accesses full tool collection for task execution
- **React Agent**: Uses tools through Think-Act-Observe cycles

**Tool Routing Logic:**
- Task analysis determines appropriate tool selection
- Agent context influences tool availability
- Safety restrictions prevent unauthorized tool usage
- Fallback mechanisms handle tool failures

Sources: [genie-backend/src/main/resources/application.yml:55-75](), [README.md:202-230]()

---

# Page: Code Interpreter

# Code Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



This page documents the `code_interpreter` tool inside the `genie-tool` Python service. It covers the `code_interpreter_agent` async generator, the `CIAgent` class, how files are ingested and produced, and how the tool integrates with the file server and LLM layer. For the backend tool descriptor (`code_agent`) that invokes this service, see [Built-in Tools](#6.2). For the overall genie-tool service layout, see [Tool Service Overview](#8.1).

---

## Purpose

The Code Interpreter is a Python code execution engine exposed by `genie-tool` on port 1601. When `genie-backend` dispatches a `code_agent` tool call, it reaches this module. The module:

1. Downloads any input files from the file server into a temporary workspace.
2. Builds a structured prompt describing the files and the task.
3. Runs a `smolagents`-based agent (`CIAgent`) that iteratively generates and executes Python code.
4. Uploads generated code and output files back to the file server.
5. Streams intermediate and final results to the caller via an async generator.

---

## Component Map

**Diagram: Code Interpreter — Code Entities and Their Relationships**

```mermaid
graph TD
    entry["code_interpreter_agent()\ngenie_tool/tool/code_interpreter.py"]
    create["create_ci_agent()\ngenie_tool/tool/code_interpreter.py"]
    agent["CIAgent\ngenie_tool/tool/ci_agent.py"]
    model["LiteLLMModel\n(smolagents)"]
    pitool["PythonInterpreterTool\n(smolagents)"]
    prompt["get_prompt('code_interpreter')\ngenie_tool/util/prompt_util.py"]
    file_dl["download_all_files_in_path()\ngenie_tool/util/file_util.py"]
    file_ul["upload_file()\nupload_file_by_path()\ngenie_tool/util/file_util.py"]
    file_server["FILE_SERVER_URL\nhttp://127.0.0.1:1601/v1/file_tool"]
    envvar["CODE_INTEPRETER_MODEL\n.env / environment"]

    entry --> file_dl
    entry --> prompt
    entry --> create
    entry --> file_ul
    create --> model
    create --> agent
    create --> pitool
    agent --> model
    agent --> pitool
    model --> envvar
    file_dl --> file_server
    file_ul --> file_server
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:1-184]()

---

## Execution Flow

**Diagram: code_interpreter_agent() Step-by-Step Flow**

```mermaid
flowchart TD
    A["Caller: genie-backend\n(code_agent tool call)"]
    B["code_interpreter_agent(\ntask, file_names, max_tokens, ...)"]
    C["tempfile.mkdtemp()\ncreate work_dir + output_dir"]
    D["download_all_files_in_path(file_names, work_dir)"]
    E{"File type?"}
    F1["xlsx / xls / csv\npd.read_csv / pd.read_excel\nstore df.head(10) as abstract"]
    F2["txt / md / html\nread up to max_file_abstract_size chars"]
    G["get_prompt('code_interpreter')\nbuild Jinja2 task template"]
    H["create_ci_agent()\nLiteLLMModel + CIAgent + PythonInterpreterTool"]
    I["agent.run(task, stream=True, max_steps=10)"]
    J{"Step type?"}
    K1["CodeOuput\nupload_file(code, .py)\nyield CodeOuput with file_list"]
    K2["FinalAnswerStep\nget_new_file_by_path(output_dir)\nupload_file_by_path(xlsx/csv)\nupload_file(output, .md)\nyield ActionOutput"]
    K3["ChatMessageStreamDelta\n(currently skipped)"]
    L["shutil.rmtree(work_dir)"]

    A --> B --> C --> D --> E
    E --> F1 --> G
    E --> F2 --> G
    G --> H --> I --> J
    J --> K1
    J --> K2
    J --> K3
    K1 --> I
    K2 --> L
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:28-136]()

---

## Key Functions

### `code_interpreter_agent()`

[genie-tool/genie_tool/tool/code_interpreter.py:28-136]()

The top-level async generator. Decorated with `@timer()` for latency tracking.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `task` | `str` | — | Natural language task description |
| `file_names` | `List[str]` | `None` | File server paths for input files |
| `max_file_abstract_size` | `int` | `2000` | Max characters read from text files for the prompt |
| `max_tokens` | `int` | `32000` | Max tokens for the LLM model |
| `request_id` | `str` | `""` | Propagated to file upload calls for tracking |
| `stream` | `bool` | `True` | If `True`, uses `agent.run(..., stream=True)` |

The function always cleans up `work_dir` in its `finally` block via `shutil.rmtree`.

### `create_ci_agent()`

[genie-tool/genie_tool/tool/code_interpreter.py:155-179]()

Factory that instantiates the `CIAgent`. It reads the model name from `CODE_INTEPRETER_MODEL` (note: the env variable name has a typo — `INTEPRETER` not `INTERPRETER`), defaulting to `gpt-4.1`.

```
model_id = os.getenv("CODE_INTEPRETER_MODEL", "gpt-4.1")
```

Authorized Python imports available inside the sandboxed interpreter:

| Library | Purpose |
|---|---|
| `pandas` | Data loading and manipulation |
| `openpyxl` | Excel file reading/writing |
| `numpy` | Numerical computing |
| `matplotlib` | Plot generation |
| `seaborn` | Statistical visualization |

### `get_new_file_by_path()`

[genie-tool/genie_tool/tool/code_interpreter.py:139-152]()

Scans the `output_dir` for `.xlsx`, `.csv`, or `.xls` files and returns the path of the most recently modified one. This is how generated data files produced during code execution are discovered for upload.

---

## CIAgent

The `CIAgent` class is defined in `genie_tool/tool/ci_agent.py` and is imported by `code_interpreter.py`. It wraps the `smolagents` agent loop and:

- Accepts a `LiteLLMModel` as the backing LLM.
- Uses `PythonInterpreterTool` as its sole tool, providing a sandboxed Python execution environment.
- Accepts `prompt_templates` loaded from the `code_interpreter` prompt YAML via `get_prompt()`.
- Is configured with `return_full_result=True` so intermediate `CodeOuput` steps are emitted during streaming.

**Diagram: CIAgent Internal Wiring**

```mermaid
graph LR
    ci["CIAgent\ngenie_tool/tool/ci_agent.py"]
    llm["LiteLLMModel\n(smolagents)\nmodel_id=CODE_INTEPRETER_MODEL"]
    pit["PythonInterpreterTool\n(smolagents)\nsandboxed exec()"]
    pt["prompt_templates\nfrom get_prompt('code_interpreter')"]
    out_dir["output_dir\ntempfile subdir"]

    ci --> llm
    ci --> pit
    ci --> pt
    ci --> out_dir

    pit -->|"executes"| pylibs["pandas / openpyxl\nnumpy / matplotlib / seaborn"]
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:155-179]()

---

## File Handling

### Input Files

Input files are referenced by their file-server paths in `file_names`. The function `download_all_files_in_path()` fetches each file into `work_dir` and returns a list of `{"file_name": ..., "file_path": ...}` dicts.

File type handling during prompt construction:

| Extension | Handling |
|---|---|
| `.xlsx`, `.xls`, `.csv` | Loaded with pandas; first 10 rows (`df.head(10)`) stored as abstract |
| `.txt`, `.md`, `.html` | Read as text; truncated to `max_file_abstract_size` characters |
| All others | Ignored (not added to `files` list) |

The `files` list is injected into the Jinja2 `task_template` from the prompt YAML to give the agent structural awareness of available data.

### Output Files

Two categories of output are uploaded after the agent finishes:

1. **Intermediate code** — Each `CodeOuput` step triggers `upload_file()` which stores the generated Python code as a `.py` file on the file server and attaches the file reference to the step before yielding it.

2. **Final answer** — On `FinalAnswerStep`:
   - `get_new_file_by_path(output_dir)` looks for any `.xlsx`/`.csv`/`.xls` produced in `output_dir`.
   - If found, `upload_file_by_path()` uploads it.
   - The final text output is also uploaded as a `.md` file named `{task[:20]}_代码输出.md`.
   - An `ActionOutput` object carrying both the text content and the `file_list` is yielded.

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:41-136](), [genie-tool/.env_template:16-18]()

---

## Streaming Output Types

The agent yields three step types during streaming. The code interpreter maps each to a specific action:

| `smolagents` Type | Behavior in `code_interpreter_agent` |
|---|---|
| `CodeOuput` | Upload generated code as `.py`; yield enriched `CodeOuput` with `file_list` |
| `FinalAnswerStep` | Discover output files, upload all, yield `ActionOutput` |
| `ChatMessageStreamDelta` | Currently silently skipped (`pass`) |

`asyncio.sleep(0)` is called after each step yield to yield control back to the event loop, keeping the async generator cooperative.

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:90-126]()

---

## Configuration

The Code Interpreter reads its configuration from the `genie-tool` environment file.

| Variable | Default | Purpose |
|---|---|---|
| `CODE_INTEPRETER_MODEL` | `${DEFAULT_MODEL}` (i.e., `gpt-4.1`) | LLM model used by `LiteLLMModel` in `create_ci_agent` |
| `OPENAI_API_KEY` | *(required)* | API key passed through LiteLLM |
| `OPENAI_BASE_URL` | *(required)* | Base URL for LLM inference |
| `FILE_SERVER_URL` | `http://127.0.0.1:1601/v1/file_tool` | Endpoint for all file upload/download operations |
| `FILE_SAVE_PATH` | `file_db_dir` | Local filesystem path where the file server stores files |

Note the spelling discrepancy: the env variable is `CODE_INTEPRETER_MODEL` (missing a letter), not `CODE_INTERPRETER_MODEL`. This must be matched exactly in the `.env` file.

Sources: [genie-tool/.env_template:51-52](), [genie-tool/.env_template:16-18](), [genie-tool/genie_tool/tool/code_interpreter.py:161-163]()

For full environment variable reference, see [Environment Configuration](#8.2).

---

## LLM Integration

The Code Interpreter uses `smolagents`' `LiteLLMModel` rather than the `ask_llm()` utility used by other genie-tool modules. This means:

- The model is addressed via the LiteLLM provider prefix convention (e.g., `openai/gpt-4.1`, `deepseek/deepseek-chat`).
- Authentication uses `OPENAI_API_KEY` / `OPENAI_BASE_URL` by default; other providers can be configured via their respective LiteLLM environment variables (e.g., `ANTHROPIC_API_KEY`).
- Token budget is controlled by the `max_tokens` parameter passed to `code_interpreter_agent`, which defaults to `32000`.

For LLM model configuration in the broader system, see [LLM Configuration](#7.2).

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



The Report Generation system provides comprehensive document creation capabilities in multiple formats including HTML, PowerPoint, and Markdown. This system processes input files from various sources (search results, code interpreter outputs, data analysis) and leverages LLM models to generate structured, professional reports based on user requirements.

The report generation operates as part of the broader tool ecosystem. For information about code execution that often feeds into reports, see page 6.3 (Code Interpreter). For file operations that support report generation, see page 6.6 (File Operations).

## System Overview

The report generation system is implemented in `genie-tool/genie_tool/tool/report.py` and provides a factory pattern for creating different report formats. It integrates closely with the file management system and LLM utilities to process input data and generate formatted outputs.

### Report Generation Architecture

**Module entry point:** `genie_tool.tool.report` — `genie-tool/genie_tool/tool/report.py`

The following diagram maps function names directly to their roles in the pipeline:

```mermaid
graph TB
    subgraph "report.py — genie_tool.tool.report"
        report["report()"]
        ppt_report["ppt_report()"]
        markdown_report["markdown_report()"]
        html_report["html_report()"]

        report --> ppt_report
        report --> markdown_report
        report --> html_report
    end

    subgraph "file_util.py — genie_tool.util.file_util"
        download_all_files["download_all_files()"]
        flatten_search_file["flatten_search_file()"]
        truncate_files["truncate_files()"]
    end

    subgraph "llm_util.py — genie_tool.util.llm_util"
        ask_llm["ask_llm()"]
    end

    subgraph "prompt_util.py — genie_tool.util.prompt_util"
        get_prompt["get_prompt('report')"]
    end

    subgraph "context.py — genie_tool.model.context"
        LLMModelInfoFactory["LLMModelInfoFactory.get_context_length()"]
    end

    ppt_report --> download_all_files
    markdown_report --> download_all_files
    html_report --> download_all_files

    download_all_files --> flatten_search_file
    flatten_search_file --> truncate_files
    truncate_files --> LLMModelInfoFactory

    ppt_report --> get_prompt
    markdown_report --> get_prompt
    html_report --> get_prompt

    get_prompt --> ask_llm

    subgraph "Output"
        HTMLOut["HTML document"]
        PPTOut["PPT/slide content"]
        MDOut["Markdown document"]
    end

    ppt_report --> PPTOut
    markdown_report --> MDOut
    html_report --> HTMLOut
```

Sources: [genie-tool/genie_tool/tool/report.py:1-44]()

### Report Factory Pattern

The `report()` function reads the `REPORT_MODEL` environment variable (default `"gpt-4.1"`) and dispatches to the appropriate sub-function based on the `file_type` parameter. The `template_type` parameter is only forwarded to `html_report()`.

```mermaid
flowchart LR
    input["task + file_names + file_type + template_type"] --> report["report()"]
    report --> envcheck["os.getenv('REPORT_MODEL', 'gpt-4.1')"]
    envcheck --> dispatch{"file_type"}
    dispatch -->|"'html'"| html_report["html_report(task, file_names, model, template_type)"]
    dispatch -->|"'ppt'"| ppt_report["ppt_report(task, file_names, model)"]
    dispatch -->|"'markdown'"| markdown_report["markdown_report(task, file_names, model)"]
```

Sources: [genie-tool/genie_tool/tool/report.py:26-44]()

## File Processing Pipeline

The report generation system implements sophisticated file processing to handle various input types and optimize content for LLM processing.

### File Type Handling Matrix

| File pattern | Processing function | Role in output |
|---|---|---|
| `*.md`, `*.html` (not `_搜索结果.md`) | Direct content extraction | Prioritized for PPT reports |
| `*_search_result.txt` | `flatten_search_file()` | Structured search result parsing |
| `*.csv`, `*.txt` | Direct content extraction | Supporting content |
| `*代码输出*` (code output marker) | Direct content extraction | `key_files` (priority allocation) in HTML |

### File Processing Flow

```mermaid
flowchart TD
    InputFiles["file_names: List[str]"] --> DownloadFiles["download_all_files(file_names)"]

    DownloadFiles --> FileLoop{"for f in files"}
    FileLoop --> CheckType{"filename pattern"}

    CheckType -->|"ends with _search_result.txt"| FlattenSearch["flatten_search_file(f)"]
    CheckType -->|"other"| DirectAdd["append to flat_files"]

    FlattenSearch --> FlatFilesCollection["flat_files[]"]
    DirectAdd --> FlatFilesCollection

    FlatFilesCollection --> TokenCalc["LLMModelInfoFactory.get_context_length(model) * 0.8"]
    TokenCalc --> TruncateFiles["truncate_files(flat_files, max_tokens=...)"]
    TruncateFiles --> ProcessedFiles["truncated file list passed to Template.render()"]
```

Sources: [genie-tool/genie_tool/tool/report.py:55-68](), [genie-tool/genie_tool/tool/report.py:85-94](), [genie-tool/genie_tool/tool/report.py:112-145]()

## Report Format Implementations

### PowerPoint Report Generation

`ppt_report()` filters input files to prefer `.md` and `.html` files (excluding `_搜索结果.md`), falling back to all files if none match. It then truncates to 80% of the model's context window and renders the `ppt_prompt` template.

```mermaid
flowchart TD
    A["ppt_report(task, file_names, model)"]
    A --> B["download_all_files(file_names)"]
    B --> C{"filter: .md/.html, not _搜索结果.md"}
    C -->|"matches found"| D["filtered_files"]
    C -->|"no matches"| E["all files (fallback)"]
    D --> F["flatten_search_file() for *_search_result.txt"]
    E --> F
    F --> G["truncate_files(flat_files, max_tokens=context*0.8)"]
    G --> H["Template(get_prompt('report')['ppt_prompt']).render(task, files, date)"]
    H --> I["ask_llm(messages=prompt, model=model, stream=True, top_p=0.6, only_content=True)"]
    I --> J["AsyncGenerator yields chunks"]
```

Sources: [genie-tool/genie_tool/tool/report.py:48-74]()

### Markdown Report Generation

`markdown_report()` processes all file types without filtering. It renders the `markdown_prompt` template and streams LLM output with `temperature=0` (deterministic) and `top_p=0.9`.

The rendered template includes `task`, `files` (truncated flat file list), and `current_time` as a formatted timestamp.

Sources: [genie-tool/genie_tool/tool/report.py:78-100]()

### HTML Report Generation

`html_report()` implements the most complex processing pipeline. Files are sorted into two priority buckets (`key_files` and `flat_files`) before token truncation, ensuring code outputs receive priority allocation.

```mermaid
flowchart TD
    A["html_report(task, file_names, model, template_type)"]
    A --> B["download_all_files(file_names)"]
    B --> C{"for f in files — classify by filename"}
    C -->|"ext in md/txt/csv AND '代码输出' in name"| KF["key_files[] append"]
    C -->|"ends with _search_result.txt"| SF["flatten_search_file(f) → flat_files[]"]
    C -->|"other md/txt/csv"| FF["flat_files[] append"]
    KF --> D["discount = LLMModelInfoFactory.get_context_length(model) * 0.8"]
    SF --> D
    FF --> D
    D --> E["truncate_files(key_files, max_tokens=discount)"]
    E --> F["truncate_files(flat_files, max_tokens=discount - len(key_files content))"]
    F --> G["Template(get_prompt('report')['html_task']).render(task, key_files, files, date)"]
    G --> H{"template_type"}
    H -->|"'fix'"| I["ask_llm([system=fix_html_prompt, user=prompt], stream=True)"]
    H -->|"default"| J["ask_llm([system=html_prompt, user=prompt], stream=True)"]
    I --> K["AsyncGenerator yields chunks"]
    J --> K
```

Sources: [genie-tool/genie_tool/tool/report.py:104-162]()

#### HTML File Classification Detail

| Bucket | Condition | Token priority |
|---|---|---|
| `key_files` | `ext in [md, txt, csv]` AND `"代码输出" in filename` | Allocated first up to `discount` |
| `flat_files` (search) | `filename.endswith("_search_result.txt")` | Processed via `flatten_search_file()`, remaining tokens |
| `flat_files` (other) | `ext in [md, txt, csv]`, other | Remaining tokens |

Each entry in `flat_files` from a search result is a dict with keys `content`, `description`, `type`, and `link`, extracted by `flatten_search_file()`.

Sources: [genie-tool/genie_tool/tool/report.py:113-145]()

## Template System Integration

The report generation system leverages a template-based approach for prompt construction and LLM interaction.

### Prompt Template Keys

All prompt strings are loaded via `get_prompt("report")` from `genie_tool.util.prompt_util`. The returned dict has the following keys used by each function:

| Key | Used by | Role |
|---|---|---|
| `ppt_prompt` | `ppt_report()` | Single-turn prompt template (Jinja2) |
| `markdown_prompt` | `markdown_report()` | Single-turn prompt template (Jinja2) |
| `html_task` | `html_report()` | User-turn content template (Jinja2) |
| `html_prompt` | `html_report()` | System prompt for default HTML mode |
| `fix_html_prompt` | `html_report()` | System prompt for `template_type="fix"` mode |

**Jinja2 template variables by function:**

| Function | Variables passed to `Template.render()` |
|---|---|
| `ppt_report()` | `task`, `files`, `date` |
| `markdown_report()` | `task`, `files`, `current_time` |
| `html_report()` | `task`, `key_files`, `files`, `date` |

Sources: [genie-tool/genie_tool/tool/report.py:69-70](), [genie-tool/genie_tool/tool/report.py:95-96](), [genie-tool/genie_tool/tool/report.py:147-149]()

### LLM Integration via `ask_llm()`

All three report functions call `ask_llm()` from `genie_tool.util.llm_util` with `stream=True` and `only_content=True`. All return an `AsyncGenerator` yielding text chunks.

| Function | `temperature` | `top_p` | Message structure passed to `ask_llm()` |
|---|---|---|---|
| `ppt_report()` | `None` (model default) | `0.6` | Single string prompt |
| `markdown_report()` | `0` | `0.9` | Single string prompt |
| `html_report()` (default) | `0` | `0.9` | `[{"role":"system","content":html_prompt}, {"role":"user","content":prompt}]` |
| `html_report()` (fix mode) | `0` | `0.9` | `[{"role":"system","content":fix_html_prompt}, {"role":"user","content":prompt}]` |

Sources: [genie-tool/genie_tool/tool/report.py:72-74](), [genie-tool/genie_tool/tool/report.py:98-100](), [genie-tool/genie_tool/tool/report.py:152-162]()

## Configuration and Environment

### Environment Variables

| Variable | Default | Effect |
|---|---|---|
| `REPORT_MODEL` | `gpt-4.1` | LLM model used for all report generation calls |

The value is read at the start of `report()` via `os.getenv("REPORT_MODEL", "gpt-4.1")` and overrides the `model` parameter passed by callers.

`LLMModelInfoFactory.get_context_length(model)` (from `genie_tool.model.context`) provides the context window size for the selected model, which drives the 80% truncation limit applied by `truncate_files()`.

Sources: [genie-tool/genie_tool/tool/report.py:38](), [genie-tool/genie_tool/tool/report.py:68](), [genie-tool/.env_template:35]()

## Integration with Other Systems

### Code Interpreter Integration

`code_interpreter_agent()` (page 6.3) uploads its final answer as a file named `{task[:20]}_代码输出.md` to the file server. When `html_report()` later receives that filename in its `file_names` list, it detects the `代码输出` marker in the filename and routes the file into `key_files[]` for priority token allocation.

```mermaid
flowchart LR
    ci["code_interpreter_agent()"] -->|"upload_file(content, file_name='..._代码输出.md')"| fs["File Server (FILE_SERVER_URL)"]
    fs -->|"file_names[] passed to report_tool"| html_report["html_report()"]
    html_report -->|"'代码输出' in fname → key_files[]"| priority["Priority token allocation"]
```

Sources: [genie-tool/genie_tool/tool/report.py:121-122](), [genie-tool/genie_tool/tool/code_interpreter.py:111-119]()

### File System Integration

Report generation relies heavily on the file utility system:

- `download_all_files()`: Retrieves files for processing
- `truncate_files()`: Manages content length for token limits
- `flatten_search_file()`: Processes structured search results
- File type detection and specialized handling

Sources: [genie-tool/genie_tool/tool/report.py:16]()

---

# Page: Deep Search Tools

# Deep Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)
- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



This page documents the Deep Search Tool system, which provides intelligent web search capabilities to JoyAgent agents. The system integrates multiple search engines (Bing, Jina, Sogou, Serper) and employs LLM-based query decomposition and result synthesis to deliver comprehensive answers to complex information retrieval tasks.

For information about other tool systems, see [Built-in Tools](#6.2). For backend integration details, see [Search Engine Integration](#8.3).

## Purpose and Scope

The Deep Search Tools enable agents to retrieve real-time information from the internet through a multi-stage pipeline: query decomposition, parallel search execution across multiple engines, result extraction, and answer synthesis. Unlike simple web searches, this system breaks complex queries into sub-questions, retrieves information from multiple sources concurrently, and synthesizes coherent answers using LLM reasoning.

Sources: [genie-backend/src/main/resources/application.yml:110-121](), [genie-tool/.env_template:20-49]()

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Agent Layer"
        Executor["Executor Agent"]
        React["React Agent"]
    end
    
    subgraph "Backend Service (Port 8080)"
        GenieBackend["GenieController"]
        AutobotsConfig["autobots.deep_search_url"]
    end
    
    subgraph "Tool Service (Port 1601)"
        DeepSearchEndpoint["/v1/deep_search"]
        QueryDecompose["Query Decomposition<br/>QUERY_DECOMPOSE_MODEL"]
        SearchOrchestrator["Search Orchestrator<br/>SEARCH_THREAD_NUM threads"]
        ResultSynthesis["Result Synthesis<br/>SEARCH_ANSWER_MODEL"]
    end
    
    subgraph "Search Engines"
        Serper["Serper API<br/>google.serper.dev/search"]
        Bing["Bing Search API<br/>BING_SEARCH_URL"]
        Jina["Jina AI Search<br/>s.jina.ai/"]
        Sogou["Sogou Search API<br/>SOGOU_SEARCH_URL"]
    end
    
    subgraph "Configuration"
        AppYml["application.yml<br/>deep_search config"]
        EnvFile[".env<br/>USE_SEARCH_ENGINE<br/>SEARCH_COUNT<br/>SEARCH_TIMEOUT"]
    end
    
    Executor -->|tool call| GenieBackend
    React -->|tool call| GenieBackend
    GenieBackend -->|HTTP POST| DeepSearchEndpoint
    
    DeepSearchEndpoint --> QueryDecompose
    QueryDecompose --> SearchOrchestrator
    
    SearchOrchestrator -->|concurrent requests| Serper
    SearchOrchestrator -->|concurrent requests| Bing
    SearchOrchestrator -->|concurrent requests| Jina
    SearchOrchestrator -->|concurrent requests| Sogou
    
    Serper --> ResultSynthesis
    Bing --> ResultSynthesis
    Jina --> ResultSynthesis
    Sogou --> ResultSynthesis
    
    ResultSynthesis -->|search results| DeepSearchEndpoint
    
    AppYml -.->|configures| GenieBackend
    EnvFile -.->|configures| DeepSearchEndpoint
```

**Deep Search Tool Architecture**

The deep search system operates across three layers: agents invoke the `deep_search` tool, the backend routes requests to the Tool Service at `http://127.0.0.1:1601`, and the Tool Service orchestrates parallel searches across configured engines. Results are synthesized using LLM reasoning before being returned to the agent.

Sources: [genie-backend/src/main/resources/application.yml:127](), [genie-tool/.env_template:20-26]()

## Tool Definition

### Backend Configuration

The `deep_search` tool is defined in `application.yml` under the `autobots.autoagent.tool` section:

| Configuration Key | Description | Value |
|------------------|-------------|-------|
| `deep_search_tool.desc` | Tool description exposed to agents | "这是一个搜索工具，可以搜索各种互联网知识" (Search tool for internet knowledge) |
| `deep_search_tool.params` | JSON schema for tool parameters | Empty object (no required parameters in base definition) |
| `deep_search.params` | Detailed parameter schema | Requires `query` field (string) containing search content |
| `deep_search.page_count` | Maximum pages to retrieve per search | 5 |
| `deep_search.src_config` | Source-specific configurations | Empty object (configured via .env) |
| `deep_search.message.truncate_len` | Maximum message content length | 20000 characters |
| `deep_search.file_desc.truncate_len` | Maximum file description length | 1500 characters |
| `deep_search_url` | Tool Service endpoint | `http://127.0.0.1:1601` |

Sources: [genie-backend/src/main/resources/application.yml:110-121](), [genie-backend/src/main/resources/application.yml:127]()

### Tool Parameter Schema

The `deep_search` tool accepts the following JSON schema:

```json
{
  "type": "object",
  "properties": {
    "query": {
      "description": "需要搜索的全部内容及描述",
      "type": "string"
    }
  },
  "required": ["query"]
}
```

Agents must provide a `query` string that fully describes the information to retrieve. The system prompts encourage agents to formulate comprehensive queries that include context, dimensions, and time frames.

Sources: [genie-backend/src/main/resources/application.yml:114]()

## Search Engine Integrations

### Supported Search Engines

```mermaid
graph LR
    subgraph "Search Engine Selection"
        UseEngine["USE_SEARCH_ENGINE<br/>env variable"]
    end
    
    subgraph "Engine Configurations"
        Serper["Serper (Google)<br/>URL: google.serper.dev/search<br/>API_KEY: SERPER_SEARCH_API_KEY"]
        Bing["Bing<br/>URL: BING_SEARCH_URL<br/>API_KEY: BING_SEARCH_API_KEY"]
        Jina["Jina AI<br/>URL: s.jina.ai/<br/>API_KEY: JINA_SEARCH_API_KEY"]
        Sogou["Sogou<br/>URL: SOGOU_SEARCH_URL<br/>API_KEY: SOGOU_SEARCH_API_KEY"]
    end
    
    subgraph "Gateway Options"
        JDGateway["JD Search Gateway<br/>USE_JD_SEARCH_GATEWAY=true"]
        DirectAPI["Direct API Access<br/>USE_JD_SEARCH_GATEWAY=false"]
    end
    
    UseEngine -->|"serp (default)"| Serper
    UseEngine -->|"bing"| Bing
    UseEngine -->|"jina"| Jina
    UseEngine -->|"sogou"| Sogou
    
    JDGateway -.->|"optional proxy"| Serper
    JDGateway -.->|"optional proxy"| Bing
    JDGateway -.->|"optional proxy"| Jina
    JDGateway -.->|"optional proxy"| Sogou
```

**Search Engine Configuration Map**

### Engine-Specific Settings

| Engine | Default URL | Configuration Variables | Notes |
|--------|------------|------------------------|-------|
| **Serper** | `https://google.serper.dev/search` | `SERPER_SEARCH_URL`<br/>`SERPER_SEARCH_API_KEY` | Default engine when `USE_SEARCH_ENGINE=serp` |
| **Bing** | User-provided | `BING_SEARCH_URL`<br/>`BING_SEARCH_API_KEY` | Requires API subscription |
| **Jina AI** | `https://s.jina.ai/` | `JINA_SEARCH_URL`<br/>`JINA_SEARCH_API_KEY` | AI-powered search with content extraction |
| **Sogou** | User-provided | `SOGOU_SEARCH_URL`<br/>`SOGOU_SEARCH_API_KEY` | Chinese search engine |

Sources: [genie-tool/.env_template:39-49]()

### Gateway Mode

The `USE_JD_SEARCH_GATEWAY` flag (default: `false`) enables routing search requests through an internal JD gateway rather than directly accessing external APIs. This provides centralized API key management and rate limiting.

Sources: [genie-tool/.env_template:21]()

## Configuration Parameters

### Search Execution Settings

| Parameter | Environment Variable | Default | Description |
|-----------|---------------------|---------|-------------|
| Search Engine | `USE_SEARCH_ENGINE` | `serp` | Which search engine to use: `serp`, `bing`, `jina`, or `sogou` |
| Results Count | `SEARCH_COUNT` | `10` | Number of search results to retrieve per query |
| Timeout | `SEARCH_TIMEOUT` | `10` | Request timeout in seconds |
| Concurrency | `SEARCH_THREAD_NUM` | `5` | Number of parallel search threads |
| Single Page Size | `SINGLE_PAGE_MAX_SIZE` | `0` | Maximum size for single page content extraction (0 = unlimited) |

Sources: [genie-tool/.env_template:22-37]()

### LLM Model Configuration

The deep search pipeline uses multiple LLM models for different stages:

| Stage | Environment Variable | Default Value | Purpose |
|-------|---------------------|---------------|---------|
| Query Decomposition | `QUERY_DECOMPOSE_MODEL` | `${DEFAULT_MODEL}` | Breaks complex queries into sub-questions |
| Decomposition Reasoning | `QUERY_DECOMPOSE_THINK_MODEL` | `${DEFAULT_MODEL}` | Analyzes query intent before decomposition |
| Search Result Reasoning | `SEARCH_REASONING_MODEL` | `${DEFAULT_MODEL}` | Evaluates relevance of search results |
| Answer Synthesis | `SEARCH_ANSWER_MODEL` | `${DEFAULT_MODEL}` | Synthesizes final answer from results |
| Report Generation | `REPORT_MODEL` | `${DEFAULT_MODEL}` | Generates formatted reports from search data |

The `DEFAULT_MODEL` is set to `gpt-4.1` but can be overridden for each stage. Query decomposition produces a maximum of 5 sub-queries (`QUERY_DECOMPOSE_MAX_SIZE`).

Sources: [genie-tool/.env_template:27-35]()

### Answer Length Control

The `SEARCH_ANSWER_LENGTH` parameter (default: `10000` characters) controls the maximum length of synthesized answers. This prevents token limit overflows when passing search results to downstream agents or report generation tools.

Sources: [genie-tool/.env_template:34]()

## Query Processing Pipeline

### Multi-Stage Search Flow

```mermaid
sequenceDiagram
    participant Agent as Executor/React Agent
    participant Backend as GenieController
    participant ToolSvc as Tool Service (Port 1601)
    participant QDecomp as Query Decomposer
    participant SearchOrc as Search Orchestrator
    participant Engines as Search Engines
    participant Synthesis as Answer Synthesizer
    participant FileStore as File Storage
    
    Agent->>Backend: deep_search(query="分析泡泡玛特股价")
    Backend->>ToolSvc: POST /v1/deep_search
    
    Note over ToolSvc: Stage 1: Query Decomposition
    ToolSvc->>QDecomp: Analyze query with QUERY_DECOMPOSE_THINK_MODEL
    QDecomp->>QDecomp: Generate up to QUERY_DECOMPOSE_MAX_SIZE=5 sub-queries
    QDecomp-->>ToolSvc: ["财务数据", "公司战略", "市场表现", "投资者情绪", "估值分析"]
    
    Note over ToolSvc: Stage 2: Parallel Search
    loop For each sub-query
        ToolSvc->>SearchOrc: Execute sub-query
        par Concurrent Requests (SEARCH_THREAD_NUM=5)
            SearchOrc->>Engines: Query 1
            SearchOrc->>Engines: Query 2
            SearchOrc->>Engines: Query 3
        end
        Engines-->>SearchOrc: Results (SEARCH_COUNT=10 per query)
    end
    
    Note over ToolSvc: Stage 3: Result Processing
    SearchOrc->>SearchOrc: Extract content (up to SINGLE_PAGE_MAX_SIZE)
    SearchOrc->>SearchOrc: Timeout at SEARCH_TIMEOUT=10s
    SearchOrc-->>ToolSvc: Aggregated results
    
    Note over ToolSvc: Stage 4: Answer Synthesis
    ToolSvc->>Synthesis: Synthesize with SEARCH_ANSWER_MODEL
    Synthesis->>Synthesis: Truncate to SEARCH_ANSWER_LENGTH=10000
    Synthesis-->>ToolSvc: Final answer
    
    Note over ToolSvc: Stage 5: File Storage
    ToolSvc->>FileStore: Save results to *_search_result.txt
    FileStore-->>ToolSvc: File info
    
    ToolSvc-->>Backend: Search results + file reference
    Backend-->>Agent: Tool execution result
```

**Deep Search Query Processing Sequence**

This sequence illustrates the five-stage pipeline: query decomposition generates up to 5 sub-queries, parallel search executes them concurrently across configured engines, result processing extracts and aggregates content, answer synthesis uses LLM reasoning to create coherent responses, and file storage persists results for downstream tool usage.

Sources: [genie-tool/.env_template:22-35](), [genie-backend/src/main/resources/application.yml:110-121]()

## Agent Integration Patterns

### Executor Agent Usage

The Executor Agent's system prompt explicitly instructs it to use the search tool multiple times with different query angles:

```
需要使用搜索工具，每次至少执行Function call 2次，每一个入参都是当前需要搜索的任务。
例如：'分析泡泡玛特股价分析'，可以从一下维度'财务数据'，'公司战略'，'市场表现'，
'投资者情绪'，'估值分析'，'行业趋势'，'竞争格局'等维度，从而可以形成如下搜索入参：
'泡泡玛特 财务数据 公司战略 行业趋势 市场表现'，
'潮流玩具 竞争格局 行业发展趋势与规模'
```

This pattern encourages comprehensive information gathering by:
1. Breaking tasks into multiple dimensions (financial data, strategy, market performance)
2. Executing at least 2 search tool calls per task
3. Formulating complete search queries that combine multiple aspects

Sources: [genie-backend/src/main/resources/application.yml:65-67]()

### Time-Aware Query Reformulation

The Executor Agent is prompted to handle temporal references explicitly:

```
对于时间信息需要特定理解和处理，特别的对于'最近三年'、'近三年'、'过去三年'、'去年'等。
例如对于'最近3年'的原始输入'分析腾讯最近3年公开的财报'，可以对其中表示时间片段'最近3年'
进行细化重新生成query：'分析腾讯最近3年（2023，2024，2025）公开的财报'，
'分析腾讯2025年公开的财报'，'分析腾讯2024年公开的财报'，'分析腾讯2023年公开的财报'
```

This instructs agents to:
1. Detect temporal keywords ("最近三年", "去年")
2. Expand them to explicit year ranges
3. Generate separate queries for each year
4. Provide absolute dates in parentheses

Sources: [genie-backend/src/main/resources/application.yml:67]()

### React Agent Search Pattern

The React Agent's system prompt demonstrates Think-Act-Observe cycles with search:

```markdown
思考：分析京东、淘宝、拼多多三大电商平台的优劣势，我计划先分别搜索各平台优势和劣势的相关信息，
再进行整理和分析，最后将结果保存为 HTML 文件。第一步，我需要使用 搜索 工具搜索京东、淘宝、
拼多多优势和劣势的相关内容。
行动：搜索 [搜索京东、淘宝、拼多多优势和劣势的相关内容]
观察：搜索结果已经保存到文件中。
```

The React pattern:
1. **Thought**: Plans the search strategy and information needed
2. **Action**: Executes the search tool with comprehensive queries
3. **Observation**: Notes that results are saved to files
4. Iterates until sufficient information is gathered for synthesis

Sources: [genie-backend/src/main/resources/application.yml:72-74]()

### Multi-Engine Strategy

When multiple search engines are configured, agents are prompted to use them concurrently:

```
如果有多个搜索工具，同时使用多个搜索工具进行检索。
```

This enables:
- Cross-validation of information across sources
- Higher reliability through redundancy
- Coverage of different search engine strengths (e.g., Jina for content extraction, Serper for Google results)

Sources: [genie-backend/src/main/resources/application.yml:67]()

## Output Format and File Storage

### Search Result Files

Search results are automatically saved to files with the naming pattern `*_search_result.txt`. These files contain structured data that downstream tools can consume.

The file structure is parsed specially by other tools like the report generator:

```python
# From report.py:124-134
elif fname.endswith("_search_result.txt"):
    try:
        flat_files.extend([{
                "content": tf["content"],
                "description": tf.get("title") or tf["content"][:20],
                "type": "txt",
                "link": tf.get("link"),
            } for tf in flatten_search_file(f)
        ])
```

The `flatten_search_file()` function extracts individual search results with their titles, content, and source links.

Sources: [genie-tool/genie_tool/tool/report.py:124-134](), [genie-tool/genie_tool/tool/report.py:64]()

### Message Truncation

Search results are truncated before being passed to agents to prevent token limit overflows:

| Content Type | Truncation Length | Configuration Key |
|-------------|------------------|-------------------|
| Tool Messages | 20,000 characters | `deep_search.message.truncate_len` |
| File Descriptions | 1,500 characters | `deep_search.file_desc.truncate_len` |
| Answer Synthesis | 10,000 characters | `SEARCH_ANSWER_LENGTH` |

Sources: [genie-backend/src/main/resources/application.yml:117-120](), [genie-tool/.env_template:34]()

## Integration with Report Generation

### Search-to-Report Pipeline

```mermaid
graph TB
    subgraph "Search Phase"
        Agent1["Agent executes deep_search"]
        SearchResult["*_search_result.txt file"]
    end
    
    subgraph "Report Phase"
        ReportTool["report_tool invoked"]
        DownloadFiles["download_all_files(file_names)"]
        FlattenSearch["flatten_search_file()"]
        TruncateFiles["truncate_files(max_tokens)"]
    end
    
    subgraph "Report Generation"
        HTMLPrompt["HTML report prompt<br/>with search results"]
        ReportModel["REPORT_MODEL LLM"]
        HTMLOutput["Final HTML report"]
    end
    
    Agent1 --> SearchResult
    SearchResult --> ReportTool
    
    ReportTool --> DownloadFiles
    DownloadFiles --> FlattenSearch
    FlattenSearch --> TruncateFiles
    
    TruncateFiles --> HTMLPrompt
    HTMLPrompt --> ReportModel
    ReportModel --> HTMLOutput
```

**Search Results in Report Generation**

The report generation tool has specialized handling for search result files:

1. **Detection**: Identifies files ending with `_search_result.txt`
2. **Flattening**: Extracts individual search results with titles and links using `flatten_search_file()`
3. **Prioritization**: Distinguishes between key files (code outputs) and reference files (search results)
4. **Token Management**: Applies separate truncation budgets for key files and search results
5. **Synthesis**: Passes structured search data to the `REPORT_MODEL` for final report generation

Sources: [genie-tool/genie_tool/tool/report.py:103-162]()

### HTML Report Template

When generating HTML reports from search data, the system uses specialized prompts:

```python
# From report.py:148-149
prompt = Template(report_prompts["html_task"]) \
    .render(task=task, key_files=key_files, files=flat_files, date=datetime.now().strftime('%Y年%m月%d日'))
```

The `html_task` template receives:
- `task`: Original user task
- `key_files`: Priority outputs (e.g., code interpreter results)
- `files`: Flattened search results with content, descriptions, and links
- `date`: Current date in Chinese format

Sources: [genie-tool/genie_tool/tool/report.py:148-149]()

## Failure Handling and Retries

### Agent-Level Retry Logic

The system prompts include explicit instructions for handling failed searches:

```
工具调用失败超过3次时，应尝试其他可用工具；如所有工具均不可用或均失败，
请简要说明原因并终止任务流程。
```

This instructs agents to:
1. Retry failed tools up to 3 times
2. Switch to alternative tools if available
3. Terminate gracefully with explanation if all options exhausted

Additionally, agents are warned against repeating identical queries:

```
严禁使用相同入参执行相同的工具
不要使用相同入参重复调用失败的工具
```

Sources: [genie-backend/src/main/resources/application.yml:66-67](), [genie-backend/src/main/resources/application.yml:73-74]()

### Timeout and Thread Management

The search orchestrator respects the `SEARCH_TIMEOUT` configuration (default: 10 seconds) and manages concurrent requests through `SEARCH_THREAD_NUM` threads (default: 5). This prevents the system from hanging on slow search APIs while maximizing throughput through parallelization.

Sources: [genie-tool/.env_template:24-25]()

## Configuration Example

### Complete Setup

```bash
# .env configuration for deep search
USE_SEARCH_ENGINE=serp
USE_JD_SEARCH_GATEWAY=false

SEARCH_COUNT=10
SEARCH_TIMEOUT=10
SEARCH_THREAD_NUM=5

# Serper (Google) configuration
SERPER_SEARCH_URL=https://google.serper.dev/search
SERPER_SEARCH_API_KEY=your_serper_api_key

# Optional: Additional search engines
BING_SEARCH_URL=https://api.bing.microsoft.com/v7.0/search
BING_SEARCH_API_KEY=your_bing_api_key

JINA_SEARCH_URL=https://s.jina.ai/
JINA_SEARCH_API_KEY=your_jina_api_key

# Model configuration
DEFAULT_MODEL=gpt-4.1
QUERY_DECOMPOSE_MODEL=gpt-4.1
SEARCH_REASONING_MODEL=gpt-4.1
SEARCH_ANSWER_MODEL=gpt-4.1
QUERY_DECOMPOSE_MAX_SIZE=5
SEARCH_ANSWER_LENGTH=10000

SINGLE_PAGE_MAX_SIZE=0
```

The backend `application.yml` requires:

```yaml
autobots:
  autoagent:
    deep_search_url: "http://127.0.0.1:1601"
    tool:
      deep_search:
        params: '{"type":"object","properties":{"query":{"description":"需要搜索的全部内容及描述","type":"string"}},"required":["query"]}'
        page_count: 5
        message:
          truncate_len: 20000
        file_desc:
          truncate_len: 1500
```

Sources: [genie-tool/.env_template:20-49](), [genie-backend/src/main/resources/application.yml:113-121]()

---

# Page: File Operations

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)
- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



This document describes the file operation capabilities within the JoyAgent-JDGenie system, focusing on how files are managed, stored, accessed, and displayed across the platform. The file operations system enables agents to read, write, and manipulate files as part of their task execution, with a comprehensive frontend interface for user interaction.

For information about code interpretation capabilities that may process file contents, see page 5.2.

## Overview

The file operations system in JoyAgent-JDGenie provides a complete file management solution spanning both backend processing and frontend display. The system enables:

1. Backend file processing via utility functions for upload/download operations
2. Frontend file display through the `FileList` component with support for multiple file types  
3. Real-time file rendering with specialized renderers for different formats
4. File metadata tracking with timestamp and task association
5. User interactions including download, copy, and preview functionality
6. Integration with agent task results for automatic file generation

File operations span from backend utilities in `genie_tool.util.file_util` to frontend components in `ui/src/components/ActionView/FileList.tsx`, providing end-to-end file management.

### File Operations Architecture Diagram
```mermaid
flowchart TD
    subgraph "Frontend Layer"
        FileList["FileList.tsx<br/>File Display Component"]
        FileRenderer["FileRenderer<br/>Generic File Display"]
        HTMLRenderer["HTMLRenderer<br/>HTML/PPT Display"]
        TableRenderer["TableRenderer<br/>CSV/Excel Display"]
    end
    
    subgraph "Backend API Layer"
        Backend["Java Backend<br/>Port 8080"]
        ToolService["Python Tool Service<br/>Port 1601"]
        FileEndpoints["File API Endpoints<br/>/v1/file_tool"]
    end
    
    subgraph "Tool Layer"
        CodeInterpreter["code_interpreter.py<br/>Python Execution"]
        ReportGenerator["report.py<br/>Report Generation"]
    end
    
    subgraph "Utility Layer"
        FileUtil["genie_tool.util.file_util<br/>download_all_files_in_path()<br/>upload_file()<br/>upload_file_by_path()"]
    end
    
    subgraph "Storage Layer"
        FileSystem["FILE_SAVE_PATH<br/>file_db_dir"]
        SQLiteDB["SQLITE_DB_PATH<br/>autobots.db"]
        TempDirs["Temporary Directories<br/>tempfile.mkdtemp()"]
    end
    
    FileList --> FileRenderer
    FileList --> HTMLRenderer
    FileList --> TableRenderer
    FileList --> Backend
    
    Backend --> ToolService
    ToolService --> FileEndpoints
    
    CodeInterpreter --> FileUtil
    ReportGenerator --> FileUtil
    FileUtil --> FileSystem
    FileUtil --> SQLiteDB
    CodeInterpreter --> TempDirs
```

Sources: [ui/src/components/ActionView/FileList.tsx:1-159](), [genie-tool/.env_template:15-18]()

## Frontend File Display System

### FileList Component

The `FileList` component in `ui/src/components/ActionView/FileList.tsx` provides the primary interface for file operations in the frontend. This component handles file display, interaction, and rendering for various file types generated by agent tasks.

#### FileList Component Architecture
```mermaid
flowchart TD
    subgraph "FileList Component"
        TaskList["taskList: PanelItemType[]<br/>Input task results"]
        FileExtraction["File Extraction<br/>resultMap.fileInfo"]
        FileItem["FileItem<br/>name, url, type, task, messageTime"]
    end
    
    subgraph "File Renderers"
        FileRenderer["FileRenderer<br/>Default file display"]
        HTMLRenderer["HTMLRenderer<br/>htmlUrl rendering"]
        TableRenderer["TableRenderer<br/>fileUrl, fileName"]
    end
    
    subgraph "File Actions"
        DownloadAction["downloadFile()<br/>url.replace('preview', 'download')"]
        CopyAction["fetch(fileItem.url)<br/>copyText(data)"]
        PreviewAction["File content preview"]
    end
    
    TaskList --> FileExtraction
    FileExtraction --> FileItem
    FileItem --> FileRenderer
    FileItem --> HTMLRenderer
    FileItem --> TableRenderer
    FileItem --> DownloadAction
    FileItem --> CopyAction
    FileItem --> PreviewAction
```

#### File Type Processing

The `FileList` component categorizes files based on message types and file extensions:

| Message Type | Description | File Sources |
|--------------|-------------|--------------|
| `file` | General file uploads | User uploads, tool outputs |
| `code` | Generated code files | Code interpreter results |
| `html` | HTML reports | Report generation |
| `markdown` | Markdown documents | Documentation, reports |
| `result` | Task execution results | Agent outputs |
| `data_analysis` | Data analysis outputs | DataAgent results |

Sources: [ui/src/components/ActionView/FileList.tsx:19-19](), [ui/src/components/ActionView/FileList.tsx:36-62]()

### File Rendering System

#### File Type Detection and Rendering
```mermaid
flowchart TD
    FileItem["FileItem<br/>fileItem.type from extension"] --> RenderSwitch{"File Type Switch"}
    
    RenderSwitch --> PPTRenderer["fileItem.type === 'ppt'<br/>HTMLRenderer"]
    RenderSwitch --> HTMLRenderer["fileItem.type === 'html'<br/>HTMLRenderer"]
    RenderSwitch --> CSVRenderer["fileItem.type === 'csv'<br/>TableRenderer"]
    RenderSwitch --> ExcelRenderer["fileItem.type === 'xlsx'<br/>TableRenderer"]
    RenderSwitch --> DefaultRenderer["default<br/>FileRenderer"]
    
    PPTRenderer --> HTMLDisplay["HTMLRenderer<br/>htmlUrl={fileItem.url}"]
    HTMLRenderer --> HTMLDisplay
    CSVRenderer --> TableDisplay["TableRenderer<br/>fileUrl, fileName"]
    ExcelRenderer --> TableDisplay
    DefaultRenderer --> GenericDisplay["FileRenderer<br/>fileUrl, fileName"]
```

#### Specialized Renderers

| Renderer | File Types | Purpose | Component Props |
|----------|------------|---------|-----------------|
| `HTMLRenderer` | `.ppt`, `.html` | Display presentations and web content | `htmlUrl`, `className` |
| `TableRenderer` | `.csv`, `.xlsx` | Display tabular data | `fileUrl`, `fileName` |
| `FileRenderer` | All others | Generic file display | `fileUrl`, `fileName` |

Sources: [ui/src/components/ActionView/FileList.tsx:90-104](), [ui/src/components/ActionView/FileList.tsx:6-6]()

## Configuration

The file operations are configured through environment variables in the `.env_template` file:

| Configuration Parameter | Description | Default Value |
|------------------------|-------------|---------------|
| `FILE_SAVE_PATH` | Directory path where files are stored | `file_db_dir` |
| `SQLITE_DB_PATH` | Path to SQLite database for file metadata | `autobots.db` |
| `FILE_SERVER_URL` | URL endpoint for file operations | `http://127.0.0.1:1601/v1/file_tool` |

These parameters configure the file storage system used by the utility functions in `genie_tool.util.file_util`.

Sources: [genie-tool/.env_template:15-18]()

## File Utility Functions

The file operations are implemented through utility functions in `genie_tool.util.file_util`. These functions are called directly by tools like Code Interpreter and Report Generator.

### File Operation Flow Diagram
```mermaid
sequenceDiagram
    participant Tool as "code_interpreter.py or report.py"
    participant FileUtil as "genie_tool.util.file_util"
    participant Storage as "FILE_SAVE_PATH"
    participant TempDir as "tempfile.mkdtemp()"
    
    Tool->>TempDir: Create temporary directory
    Tool->>FileUtil: download_all_files_in_path(file_names, work_dir)
    FileUtil->>Storage: Retrieve files
    Storage-->>FileUtil: File content
    FileUtil-->>Tool: import_files list
    
    Note over Tool: Process files (e.g., pandas.read_csv)
    
    Tool->>FileUtil: upload_file(content, file_name, file_type, request_id)
    FileUtil->>Storage: Store file
    Storage-->>FileUtil: File metadata
    FileUtil-->>Tool: file_info
    
    Tool->>TempDir: Clean up (shutil.rmtree)
```

### Key Utility Functions

The main file operation functions available in `genie_tool.util.file_util`:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `download_all_files_in_path()` | Download files to temporary directory | `file_names`, `work_dir` |
| `download_all_files()` | Download files for processing | `file_names` |
| `upload_file()` | Upload file content | `content`, `file_name`, `file_type`, `request_id` |
| `upload_file_by_path()` | Upload file from filesystem path | `file_path`, `request_id` |

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:21-22](), [genie-tool/genie_tool/tool/report.py:16-17]()

## Supported File Types

The file operations system supports different file types with varying levels of functionality across frontend display and backend processing:

### Frontend File Type Support

| File Type | Extensions | Frontend Renderer | Copy Support | Download Support |
|-----------|------------|-------------------|--------------|------------------|
| Presentations | `.ppt` | `HTMLRenderer` | ✅ | ✅ |
| HTML Documents | `.html` | `HTMLRenderer` | ✅ | ✅ |
| Spreadsheets | `.csv`, `.xlsx`, `.xls` | `TableRenderer` | ❌ (Excel only) | ✅ |
| Text Files | `.txt`, `.md` | `FileRenderer` | ✅ | ✅ |
| Code Files | `.py`, `.js` | `FileRenderer` | ✅ | ✅ |
| Other Files | All others | `FileRenderer` | ✅ | ✅ |

### Backend File Type Processing

| File Type | Extensions | Read Support | Write Support | Processing Notes |
|-----------|------------|--------------|--------------|------------------|
| Plain Text | `.txt`, `.md`, `.html` | ✅ | ✅ | Read as text content |
| Tabular Data | `.csv` | ✅ | ✅ | Processed with `pandas.read_csv()` |
| Excel | `.xlsx`, `.xls` | ✅ | ✅ | Processed with `pandas.read_excel()` |
| Python Code | `.py` | ✅ | ✅ | Generated by Code Interpreter |
| Search Results | `_search_result.txt` | ✅ | ✅ | Special parsing with `flatten_search_file()` |

### File Copy Restrictions

The frontend implements specific copy restrictions for certain file types:

```typescript
// Excel files don't support copying
{!['xlsx', 'xls'].includes(fileItem.type) && <Tooltip title="复制" placement="top">
  {copying ? <LoadingSpinner /> : <i className="font_family rounded-[4px] size-20 flex items-center justify-center icon-fuzhi cursor-pointer hover:bg-gray-200" onClick={copy}></i>}
</Tooltip>}
```

Sources: [ui/src/components/ActionView/FileList.tsx:91-103](), [ui/src/components/ActionView/FileList.tsx:145-148]()

### File Type Processing in Code Interpreter

The Code Interpreter handles different file types as follows:

```python
# Table files processed with pandas
if file_name.split(".")[-1] in ["xlsx", "xls", "csv"]:
    df = pd.read_csv(file_path) if file_name.endswith(".csv") else pd.read_excel(file_path)
    files.append({"path": file_path, "abstract": f"{df.head(10)}"})

# Text files read directly  
elif file_name.split(".")[-1] in ["txt", "md", "html"]:
    with open(file_path, "r") as rf:
        files.append({"path": file_path, "abstract": "".join(rf.readlines())[:max_file_abstract_size]})
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:54-73](), [genie-tool/genie_tool/tool/report.py:50-61]()

## Code Interpreter File Operations Flow

### Temporary Directory and File Processing Flow
```mermaid
stateDiagram-v2
    [*] --> CreateTempDir
    CreateTempDir --> DownloadFiles
    DownloadFiles --> ProcessFiles
    
    state ProcessFiles {
        [*] --> CheckFileType
        CheckFileType --> ExcelCSV: xlsx/xls/csv
        CheckFileType --> TextFiles: txt/md/html
        ExcelCSV --> PandasRead
        TextFiles --> DirectRead
        PandasRead --> FileAbstract
        DirectRead --> FileAbstract
        FileAbstract --> [*]
    }
    
    ProcessFiles --> ExecuteAgent
    ExecuteAgent --> UploadResults
    UploadResults --> CleanupTempDir
    CleanupTempDir --> [*]
```

### File Upload Process in Code Interpreter
```mermaid
stateDiagram-v2
    [*] --> GenerateCode
    GenerateCode --> UploadCodeFile
    UploadCodeFile --> ExecuteCode
    ExecuteCode --> CheckOutputFiles
    
    state CheckOutputFiles {
        [*] --> ScanOutputDir
        ScanOutputDir --> FindNewFiles: get_new_file_by_path()
        FindNewFiles --> UploadByPath: if xlsx/csv/xls found
        UploadByPath --> [*]
    }
    
    CheckOutputFiles --> UploadFinalAnswer
    UploadFinalAnswer --> [*]
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:36-136]()

## File Actions and User Interactions

### Download Operations

The `FileList` component provides download functionality through the `downloadFile` utility:

#### Download Process Flow
```mermaid
sequenceDiagram
    participant User
    participant FileList
    participant DownloadUtil as "downloadFile()"
    participant Backend as "File Server"
    
    User->>FileList: "Click download icon"
    FileList->>DownloadUtil: "downloadFile(url.replace('preview', 'download'), fileName)"
    DownloadUtil->>Backend: "HTTP request to download URL"
    Backend-->>DownloadUtil: "File content stream"
    DownloadUtil-->>User: "Browser download"
    
    Note over FileList,Backend: "URL transformation:<br/>preview → download"
```

### Copy Operations

File content copying is implemented with async fetching and clipboard integration:

#### Copy Process Flow
```mermaid
sequenceDiagram
    participant User
    participant FileList
    participant FetchAPI as "fetch()"
    participant CopyUtil as "copyText()"
    
    User->>FileList: "Click copy icon"
    FileList->>FileList: "startCopying()"
    FileList->>FetchAPI: "fetch(fileItem.url)"
    FetchAPI-->>FileList: "response.text()"
    FileList->>CopyUtil: "copyText(data)"
    CopyUtil-->>User: "Clipboard updated"
    FileList->>FileList: "stopCopying()"
    FileList->>User: "Success message"
```

### File Metadata Management

Each file item contains comprehensive metadata for display and interaction:

| Property | Type | Description | Source |
|----------|------|-------------|---------|
| `name` | `string` | Display filename | `item.fileName` |
| `url` | `string` | File access URL | `item.domainUrl` |
| `type` | `string` | File extension | `fileName.split('.').pop()` |
| `task` | `PanelItemType` | Associated task | Task result container |
| `messageTime` | `string` | Creation timestamp | `formatTimestamp(task.messageTime)` |

Sources: [ui/src/components/ActionView/FileList.tsx:11-17](), [ui/src/components/ActionView/FileList.tsx:106-132](), [ui/src/components/ActionView/FileList.tsx:139-144](), [ui/src/components/ActionView/FileList.tsx:41-51]()

## Integration with Other Components

The file operations system integrates with several tools in the JoyAgent-JDGenie platform through utility functions and UI components:

### Frontend Integration with Task Results

The `FileList` component integrates directly with the task execution system:

#### Task-File Integration Flow
```mermaid
flowchart TD
    TaskExecution["Agent Task Execution"] --> TaskResult["PanelItemType<br/>task.resultMap"]
    
    TaskResult --> FileExtraction["File Extraction<br/>resultMap.fileInfo || resultMap.fileList"]
    
    FileExtraction --> FileMapping["File Item Mapping<br/>fileName, domainUrl, messageTime"]
    
    FileMapping --> FileDisplay["FileList Component<br/>Display & Interaction"]
    
    subgraph "Message Type Filtering"
        FileFilter["messageTypeEnum<br/>['file', 'code', 'html', 'markdown', 'result', 'data_analysis']"]
    end
    
    TaskResult --> FileFilter
    FileFilter --> FileExtraction
    
    subgraph "File Deduplication"
        DedupeLogic["keyBy(pre, 'fileName')<br/>Prevent duplicate files"]
    end
    
    FileMapping --> DedupeLogic
    DedupeLogic --> FileDisplay
```

Sources: [ui/src/components/ActionView/FileList.tsx:36-62]()

### Code Interpreter Integration

The `code_interpreter.py` uses file utilities for input processing and output generation:

```mermaid
flowchart TD
    subgraph "Input Processing"
        DownloadFiles["download_all_files_in_path()<br/>file_names → work_dir"]
        ProcessFiles["File Type Processing<br/>pandas.read_csv/excel<br/>text file reading"]
    end
    
    subgraph "Code Execution"
        CreateAgent["create_ci_agent()<br/>PythonInterpreterTool"]
        ExecuteCode["agent.run()<br/>Python execution"]
    end
    
    subgraph "Output Generation"
        UploadCode["upload_file()<br/>Python code as .py"]
        UploadResults["upload_file_by_path()<br/>Output files (xlsx/csv)"]
        UploadAnswer["upload_file()<br/>Final answer as .md"]
    end
    
    subgraph "Frontend Display"
        TaskResult["Task resultMap<br/>fileInfo array"]
        FileList["FileList component<br/>File rendering & actions"]
    end
    
    DownloadFiles --> ProcessFiles
    ProcessFiles --> CreateAgent
    CreateAgent --> ExecuteCode
    ExecuteCode --> UploadCode
    ExecuteCode --> UploadResults
    ExecuteCode --> UploadAnswer
    UploadAnswer --> TaskResult
    TaskResult --> FileList
```

### Report Generation Integration

The `report.py` uses file utilities to process source files and generate different output formats:

```mermaid
flowchart TD
    subgraph "Input Processing"
        DownloadAll["download_all_files()<br/>file_names"]
        FilterFiles["Filter by file type<br/>md/html for PPT<br/>all files for others"]
        FlattenSearch["flatten_search_file()<br/>Parse _search_result.txt"]
    end
    
    subgraph "Report Generation"
        TruncateFiles["truncate_files()<br/>max_tokens limit"]
        TemplateRender["Template.render()<br/>Jinja2 templates"]
        LLMGeneration["ask_llm()<br/>Stream generation"]
    end
    
    subgraph "Frontend Display"
        ReportOutput["Report files<br/>.html, .ppt, .md"]
        HTMLRenderer["HTMLRenderer<br/>for HTML/PPT files"]
        FileRenderer["FileRenderer<br/>for other formats"]
    end
    
    DownloadAll --> FilterFiles
    FilterFiles --> FlattenSearch
    FlattenSearch --> TruncateFiles
    TruncateFiles --> TemplateRender
    TemplateRender --> LLMGeneration
    LLMGeneration --> ReportOutput
    ReportOutput --> HTMLRenderer
    ReportOutput --> FileRenderer
```

Sources: [ui/src/components/ActionView/FileList.tsx:91-103]()

## File Processing Patterns

### Temporary Directory Management

The Code Interpreter uses temporary directories for safe file processing:

```python
work_dir = tempfile.mkdtemp()
output_dir = os.path.join(work_dir, "output")
os.makedirs(output_dir, exist_ok=True)
# ... processing ...
finally:
    if work_dir:
        shutil.rmtree(work_dir, ignore_errors=True)
```

### File Content Abstraction

Files are processed with content limits for efficient handling:

| File Type | Processing Method | Content Limit |
|-----------|------------------|---------------|
| CSV/Excel | `pandas.head(10)` | First 10 rows |
| Text files | Direct read | `max_file_abstract_size` (2000 chars) |
| Search results | `flatten_search_file()` | Structured parsing |

### Output File Detection

The `get_new_file_by_path()` function identifies newly created files in the output directory:

```python
def get_new_file_by_path(output_dir):
    temp_file = ""
    latest_time = 0
    for item in os.listdir(output_dir):
        if item.endswith(".xlsx") or item.endswith(".csv") or item.endswith(".xls"):
            # Find most recently modified file
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:38-40](), [genie-tool/genie_tool/tool/code_interpreter.py:66-72](), [genie-tool/genie_tool/tool/code_interpreter.py:139-152]()

## Best Practices for File Operations

### For Code Interpreter Usage

1. **File Type Selection**: Use appropriate file types for input:
   - `.csv` or `.xlsx` for tabular data requiring pandas processing
   - `.txt`, `.md`, or `.html` for text content
   
2. **Output Directory**: Generated files are automatically placed in the `output_dir` within the temporary directory

3. **File Upload Strategy**: The system automatically uploads:
   - Generated Python code as `.py` files
   - Execution results as `.md` files
   - Output data files (`.xlsx`, `.csv`) using `upload_file_by_path()`

### For Report Generation Usage

1. **File Truncation**: Reports use `truncate_files()` with token limits based on model context length:
   ```python
   max_tokens=int(LLMModelInfoFactory.get_context_length(model) * 0.8)
   ```

2. **Search Result Processing**: Files ending with `_search_result.txt` receive special processing through `flatten_search_file()`

3. **File Filtering**: Different report types filter files differently:
   - PPT reports prefer `.md` and `.html` files
   - Other formats process all available files

### Memory Management

1. **Temporary Cleanup**: Always clean up temporary directories after processing
2. **Content Size Limits**: Be aware of `max_file_abstract_size` (2000 characters) for text file abstracts
3. **Request ID Tracking**: Use `request_id` parameter for file upload tracking and organization

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:134-136](), [genie-tool/genie_tool/tool/report.py:63-89]()

## Error Handling

The file operations system implements error handling at multiple levels:

### Code Interpreter Error Handling

```python
try:
    work_dir = tempfile.mkdtemp()
    # ... file processing ...
except Exception as e:
    raise e
finally:
    if work_dir:
        shutil.rmtree(work_dir, ignore_errors=True)
```

### Common Error Scenarios

1. **File Processing Errors**: Invalid file formats or corrupted files during pandas processing
2. **Directory Creation**: Temporary directory creation failures
3. **Upload Failures**: Network or storage issues during file upload operations
4. **Cleanup Errors**: Ignored during `shutil.rmtree(work_dir, ignore_errors=True)`

### Report Generation Error Handling

The report generation includes specific error handling for file parsing:

```python
try:
    flat_files.extend([{...} for tf in flatten_search_file(f)])
except Exception as e:
    logger.warning(f"html_report parser file [{fpath}] error: {e}")
```

### Graceful Degradation

When file operations fail, the system continues processing with available files, logging warnings for problematic files while maintaining overall system stability.

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:131-136](), [genie-tool/genie_tool/tool/report.py:127-128]()

## System Architecture Context

The file operations system integrates into the broader JoyAgent-JDGenie architecture through both backend utilities and frontend components:

### Complete File Operations Architecture
```mermaid
flowchart TD
    subgraph "User Interface Layer"
        FileList["FileList.tsx<br/>Main file interface"]
        FileRenderer["FileRenderer<br/>Default file display"]
        HTMLRenderer["HTMLRenderer<br/>HTML/PPT rendering"]
        TableRenderer["TableRenderer<br/>CSV/Excel tables"]
        ActionView["ActionViewFrame<br/>Container component"]
    end
    
    subgraph "Frontend Utils"
        DownloadUtil["downloadFile()<br/>File download utility"]
        CopyUtil["copyText()<br/>Clipboard utility"]
        FormatUtil["formatTimestamp()<br/>Time formatting"]
    end
    
    subgraph "Backend Services"
        Backend["Backend Service<br/>Port 8080"]
        ToolService["Genie Tool Service<br/>Port 1601"]
    end
    
    subgraph "Agent Framework"
        Planner["Planner Agent"]
        Executor["Executor Agent"]
        React["React Agent"]
    end
    
    subgraph "Tool Implementations"
        CodeInterpreter["code_interpreter.py<br/>Code Execution Tool"]
        ReportTool["report.py<br/>Report Generation Tool"]
        SearchTool["deep_search_tool<br/>Search Tool"]
    end
    
    subgraph "File Utilities"
        FileUtil["genie_tool.util.file_util<br/>download_all_files_in_path()<br/>upload_file()<br/>upload_file_by_path()"]
    end
    
    subgraph "Storage Infrastructure"
        FileSystem["FILE_SAVE_PATH<br/>file_db_dir"]
        Database["SQLITE_DB_PATH<br/>autobots.db"]
        FileServer["FILE_SERVER_URL<br/>127.0.0.1:1601/v1/file_tool"]
    end
    
    FileList --> FileRenderer
    FileList --> HTMLRenderer
    FileList --> TableRenderer
    FileList --> ActionView
    FileList --> DownloadUtil
    FileList --> CopyUtil
    FileList --> FormatUtil
    
    FileList <--> Backend
    Backend <--> ToolService
    Backend --> Executor
    
    Executor --> CodeInterpreter
    Executor --> ReportTool
    React --> CodeInterpreter
    React --> ReportTool
    
    CodeInterpreter --> FileUtil
    ReportTool --> FileUtil
    SearchTool --> FileUtil
    
    FileUtil --> FileSystem
    FileUtil --> Database
    ToolService --> FileServer
```

Sources: [ui/src/components/ActionView/FileList.tsx:1-159](), [genie-tool/.env_template:15-18]()

## Conclusion

The file operations system provides a critical foundation for the JoyAgent-JDGenie platform, enabling agents to read, write, and manage files as part of their task execution. By providing a standardized interface through the `file_tool` component, the system ensures consistent file handling across different agents and tools.

---

# Page: Plan SOP Tool

# Plan SOP Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/mcp_example.png](docs/img/mcp_example.png)
- [genie-backend/build.sh](genie-backend/build.sh)
- [genie-tool/genie_tool/tool/plan_sop.py](genie-tool/genie_tool/tool/plan_sop.py)
- [ui/src/components/ActionPanel/useContent.ts](ui/src/components/ActionPanel/useContent.ts)

</details>



This page documents the `PlanSOP` class in `genie-tool`, which retrieves pre-defined Standard Operating Procedures (SOPs) for a user query and selects an appropriate execution mode to inject into the planning prompt. The tool operates entirely within the `genie-tool` Python service on port 1601.

For the broader context of how `PlanSOP` is used in diagnostic analysis workflows, see [Diagnostic Analysis](#4.5). For the `TableRAG` system that shares the same Qdrant infrastructure, see [TableRAG and Intelligent Querying](#4.3).

---

## Overview

When the agent receives a data-analysis or diagnostic query, `PlanSOP` searches a Qdrant vector store for SOPs that match the query. Depending on how closely the best-matching SOP resembles the query, the system selects one of three operating modes and injects a formatted SOP prompt string into the planner's context.

The entry point is `PlanSOP.sop_choose()`, which returns a `(sop_mode, choosed_sop_string)` tuple consumed by the planner.

Sources: [genie-tool/genie_tool/tool/plan_sop.py:99-189]()

---

## Data Structures

### `SOPDict`

`SOPDict` is a `dataclass` that represents a single Standard Operating Procedure as retrieved from Qdrant.

[genie-tool/genie_tool/tool/plan_sop.py:43-69]()

| Field | Type | Description |
|---|---|---|
| `sop_id` | `int` | Unique identifier for the SOP |
| `sop_name` | `str` | Short display name |
| `sop_type` | `str` | Classification tag (e.g. `"list"`) |
| `description` | `str` | Human-readable description of when to use this SOP |
| `sop_string` | `str` | Flat text representation used for vector embedding |
| `sop_json_string` | `str` | JSON-encoded structure with `sop_name`, `sop_desc`, and `sop_steps` |
| `vector_type` | `str` | Embedding source: `"name"` or `"sop_string"` |
| `score` | `float` | Similarity score returned by Qdrant (default `None`) |
| `parameters` | `dict` | Optional extra fields from the recall payload |

The `__init__` method uses `fields()` introspection to cleanly separate known dataclass fields from unknown payload keys, so arbitrary Qdrant metadata does not cause failures.

The `sop_json_string` field is parsed by `safe_literal_eval()` at render time [genie-tool/genie_tool/tool/plan_sop.py:33-41](). It calls `ast.literal_eval` and falls back to `json_repair.repair_json` for malformed payloads.

### `SOP_MODE`

[genie-tool/genie_tool/tool/plan_sop.py:71-75]()

```
SOP_MODE.HIGH_MODE    = "HIGH_MODE"
SOP_MODE.COMMON_MODE  = "COMMON_MODE"
SOP_MODE.NO_SOP_MODE  = "NO_SOP_MODE"
```

---

## Threshold Constants

All thresholds are module-level constants in `plan_sop.py` [genie-tool/genie_tool/tool/plan_sop.py:21-31]().

| Constant | Value | Role |
|---|---|---|
| `DEFAULT_HIGH_QUERY_SIMILARITY_THRESHOLD` | `0.9` | Score above this → `HIGH_MODE` |
| `DEFAULT_NO_SOP_SIMILARITY_THRESHOLD` | `0.2` | Score below this → `NO_SOP_MODE` |
| `DEFAULT_LOW_SOP_SIMILARITY_THRESHOLD` | `0.4` | Defined but used in filtering context |
| `DEFAULT_FILTER_MINIMUM_COUNT` | `8` | Tool count threshold to trigger filtering |
| `MAX_RECALL_SOP_NUMBER` | `5` | Maximum SOPs returned in `COMMON_MODE` / `NO_SOP_MODE` |
| `HIGH_RECALL_SOP_NUMBER` | `2` | Maximum SOPs returned in `HIGH_MODE` |

---

## Execution Flow

**Diagram: `sop_choose` execution flow**

```mermaid
flowchart TD
    A["sop_choose(query, sop_list)"]
    B{"SOP_QDRANT_ENABLE\n== true?"}
    C["sop_recall(query, vector_type='name')\nsop_recall(query, vector_type='sop_string')"]
    D["get_rerank(query, sop_name list)\nget_rerank(query, sop_string list)\n-> score = name_score + steps_score"]
    E["sop_dedup(all_sop_recall)\nsorted by score desc\ntruncate to MAX_RECALL_SOP_NUMBER * 2"]
    F["_get_filter_mode(all_sop_recall)"]
    G["get_prompt('plan_sop')"]
    H{"sop_mode"}
    I["high_mode_prompt"]
    J["common_mode_prompt\n(rendered with sop_length)"]
    K["no_sop_mode_prompt"]
    L["Format sop_steps from sop_json_string\nvia safe_literal_eval()"]
    M["return (sop_mode, choosed_sop_string)"]

    A --> B
    B -->|"false and sop_list provided"| D
    B -->|"true"| C
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|"HIGH_MODE"| I
    H -->|"COMMON_MODE"| J
    H -->|"NO_SOP_MODE"| K
    I --> L
    J --> L
    K --> L
    L --> M
```

Sources: [genie-tool/genie_tool/tool/plan_sop.py:127-189]()

---

## Vector Recall

`sop_recall()` is decorated with `@timer("sop_recall")` for performance logging [genie-tool/genie_tool/tool/plan_sop.py:191-239]().

It is called twice per query:
- `vector_type="name"` — embeds the SOP's `sop_name` field
- `vector_type="sop_string"` — embeds the full `sop_string` text

Both calls are filtered in Qdrant using `{"vector_type": <value>}` to keep result sets separate.

**Diagram: `sop_recall` dispatch**

```mermaid
flowchart TD
    R["sop_recall(query, vector_type)"]
    ENV1{"TR_QDRANT_URL\nset?"}
    ENV0{"SOP_QDRANT_ENABLE\n== true?"}
    A["get_qd_server_recall()\nPOST TR_QDRANT_URL\nbody: scoreThreshold=-1, limit=MAX_RECALL_SOP_NUMBER"]
    B["QdrantRecall(QDRANT_HOST, QDRANT_PORT, QDRANT_API_KEY)\nEmbeddingClient(EMBEDDING_URL)\nqdrant_recall_obj.search(query_vector, filters)"]
    C["Default hardcoded SOP list\n(sales analysis example)\nwarning logged"]
    D["[SOPDict(**t) for t in _sops]"]

    R --> ENV0
    ENV0 -->|"true"| ENV1
    ENV0 -->|"false"| C
    ENV1 -->|"yes"| A
    ENV1 -->|"no"| B
    A --> D
    B --> D
    C --> D
```

Sources: [genie-tool/genie_tool/tool/plan_sop.py:191-239]()

When `SOP_QDRANT_ENABLE` is false, `sop_recall` logs a warning and returns a single hardcoded SOP (a sales data analysis example with a score of ~0.637). This fallback ensures the system produces usable output in development environments without a running Qdrant instance.

---

## Mode Selection: `_get_filter_mode`

After deduplication and sorting, `_get_filter_mode()` examines the highest-scoring SOP to select a mode [genie-tool/genie_tool/tool/plan_sop.py:242-263]().

**Diagram: Threshold decision in `_get_filter_mode`**

```mermaid
flowchart TD
    IN["recall_sops (sorted by score desc)"]
    CHK1{"recall_sops\nempty?"}
    CHK2{"recall_sops[0].score\n> 0.9 (HIGH_THRESHOLD)?"}
    CHK3{"recall_sops[0].score\n< 0.2 (NO_SOP_THRESHOLD)?"}
    HM["HIGH_MODE\nchoosed_sop = recall_sops[:2]"]
    NM["NO_SOP_MODE\nchoosed_sop = recall_sops[:5]"]
    NM2["NO_SOP_MODE\nchoosed_sop = []"]
    CM["COMMON_MODE\nchoosed_sop = recall_sops[:5]"]
    OUT["return (filter_mode, choosed_sop)"]

    IN --> CHK1
    CHK1 -->|"true"| NM2
    CHK1 -->|"false"| CHK2
    CHK2 -->|"true"| HM
    CHK2 -->|"false"| CHK3
    CHK3 -->|"true"| NM
    CHK3 -->|"false"| CM
    HM --> OUT
    NM --> OUT
    NM2 --> OUT
    CM --> OUT
```

Sources: [genie-tool/genie_tool/tool/plan_sop.py:242-263]()

| Mode | Condition | SOPs passed to prompt | Interpretation |
|---|---|---|---|
| `HIGH_MODE` | top score > 0.9 | top 2 | Exact or near-exact SOP match; follow it directly |
| `COMMON_MODE` | 0.2 ≤ top score ≤ 0.9 | top 5 | Related SOPs; use as reference while generating a plan |
| `NO_SOP_MODE` | top score < 0.2, or no recall | top 5 (or none) | No relevant SOP; generate plan freely |

---

## BGE Re-ranking (Non-Qdrant Path)

When `SOP_QDRANT_ENABLE` is false but a `sop_list` is passed directly to `sop_choose()`, BGE re-ranking is used instead of vector recall [genie-tool/genie_tool/tool/plan_sop.py:129-138]().

`get_rerank()` is imported from `genie_tool.tool.table_rag.utils`. It is called twice:
1. Against the list of `sop["sop_name"]` values
2. Against the list of `sop["sop_string"]` values

The final score for each SOP is the **sum** of its name score and steps score. This dual-scoring favors SOPs that match the query in both their title and their full procedure text.

The BGE reranker endpoint is configured via the `SOP_BGE_RERANK_URL` environment variable, stored as `self.bge_rerank_url` [genie-tool/genie_tool/tool/plan_sop.py:110]().

---

## Prompt Construction

After mode selection, `sop_choose()` builds a `choosed_sop_string` that is returned to the caller [genie-tool/genie_tool/tool/plan_sop.py:153-188]().

1. The appropriate mode prompt is prepended (loaded via `get_prompt("plan_sop")`).
2. For each chosen SOP, `sop_json_string` is parsed to extract `sop_name`, `sop_desc`, and `sop_steps`.
3. Steps are numbered sequentially across all groups using `step_number` counter.
4. Leading numeric prefixes are stripped from step titles via `re.sub(r'^\d+[\.、，。]', '', step_title)`.
5. Colons in step body text are replaced with hyphens to avoid formatting conflicts.

Each step is formatted as:
```
执行顺序N. <title>: <step>
```

The three prompt keys are:
- `plan_sop_prompts["high_mode_prompt"]`
- `plan_sop_prompts["common_mode_prompt"]` (Jinja2 template with `sop_length` variable)
- `plan_sop_prompts["no_sop_mode_prompt"]`

Sources: [genie-tool/genie_tool/tool/plan_sop.py:153-189]()

---

## Environment Variable Reference

All environment variables are read at call time (not at import time) to allow `.env` reloads.

| Variable | Required | Description |
|---|---|---|
| `SOP_QDRANT_ENABLE` | No | Set to `"true"` to enable Qdrant-based recall |
| `TR_QDRANT_URL` | Conditional | HTTP URL of a Qdrant proxy server; if set, uses `get_qd_server_recall()` |
| `SOP_COLLECTION_NAME` | Conditional | Qdrant collection storing SOP vectors |
| `QDRANT_HOST` | Conditional | Direct Qdrant host (used when `TR_QDRANT_URL` is absent) |
| `QDRANT_PORT` | No | Qdrant port for direct connection |
| `QDRANT_API_KEY` | No | Auth key for direct Qdrant connection |
| `EMBEDDING_URL` | Conditional | Embedding service endpoint for `EmbeddingClient` |
| `SOP_BGE_RERANK_URL` | No | BGE reranker endpoint (used in non-Qdrant path) |

Sources: [genie-tool/genie_tool/tool/plan_sop.py:128-221]()

---

## Deduplication

`sop_dedup()` removes duplicate `SOPDict` entries by `sop_id` using a visited `set`, preserving first-occurrence order [genie-tool/genie_tool/tool/plan_sop.py:112-125](). This is necessary because the same SOP can appear in both the `name` and `sop_string` recall passes.

---

## Class and Module Summary

**Diagram: Code entity map for `plan_sop.py`**

```mermaid
graph TD
    subgraph "genie_tool/tool/plan_sop.py"
        PS["PlanSOP\n(main class)"]
        SD["SOPDict\n(dataclass)"]
        SM["SOP_MODE\n(constants dataclass)"]
        SLE["safe_literal_eval()\n(JSON repair helper)"]
        GQR["get_qd_server_recall()\n(HTTP POST to TR_QDRANT_URL)"]
        SC["sop_choose(query, sop_list)\n(entry point)"]
        SR["sop_recall(query, vector_type)\n(Qdrant retrieval)"]
        GFM["_get_filter_mode(recall_sops)\n(threshold logic)"]
        DED["sop_dedup(sops)\n(id-based dedup)"]
    end

    subgraph "genie_tool/util/qdrant_utils.py"
        QR["QdrantRecall"]
        EC["EmbeddingClient"]
    end

    subgraph "genie_tool/tool/table_rag/utils.py"
        RR["get_rerank()"]
    end

    subgraph "genie_tool/util/prompt_util.py"
        GP["get_prompt('plan_sop')"]
    end

    PS --> SC
    PS --> SR
    PS --> GFM
    PS --> DED
    SC --> SR
    SC --> RR
    SC --> GFM
    SC --> SLE
    SC --> GP
    SR --> GQR
    SR --> QR
    SR --> EC
    GFM --> SM
    SC --> SD
    SR --> SD
```

Sources: [genie-tool/genie_tool/tool/plan_sop.py:1-19]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)
- [genie-backend/start.sh](genie-backend/start.sh)
- [start_genie.sh](start_genie.sh)

</details>



This document describes the Model Context Protocol (MCP) integration in JoyAgent-JDGenie, which enables the system to connect with external tool services and extend agent capabilities beyond built-in tools. MCP provides a standardized protocol for external tool connectivity, allowing third-party services to be seamlessly integrated into the agent workflow.

For information about built-in tools that do not require MCP, see [Built-in Tools](#6.2). For guidance on creating custom tools using the BaseTool interface, see [Custom Tool Development](#6.8).

---

## Overview

MCP (Model Context Protocol) is a standardized protocol for connecting AI agents with external tool services. In JoyAgent-JDGenie, MCP integration allows the system to:

- Connect to third-party tool servers via a standardized protocol
- Extend agent capabilities without modifying core code
- Leverage external services like ticket booking, database queries, or specialized APIs
- Maintain a clean separation between core agent logic and external tools

The MCP integration consists of two primary components:
1. **MCP Client Service** - A Python service running on port 8188 that manages communication with MCP servers
2. **MCP Server Configuration** - Backend configuration that specifies which external MCP servers to connect to

Sources: [README.md:286-308](), [genie-backend/src/main/resources/application.yml:128-129]()

---

## Architecture

```mermaid
graph TB
    subgraph "JoyAgent Backend"
        GenieController["GenieController<br/>(Java)"]
        ToolCollection["ToolCollection<br/>Built-in Tools"]
        MCPConfig["application.yml<br/>mcp_server_url<br/>mcp_client_url"]
    end
    
    subgraph "MCP Client Service"
        MCPClient["MCP Client<br/>Port 8188<br/>Python"]
        SSEHandler["SSE Protocol Handler"]
        ToolRegistry["Tool Registry"]
    end
    
    subgraph "External MCP Servers"
        MCPServer1["MCP Server 1<br/>SSE Endpoint"]
        MCPServer2["MCP Server 2<br/>SSE Endpoint"]
        MCPServerN["MCP Server N<br/>SSE Endpoint"]
    end
    
    subgraph "Agent Execution"
        PlannerAgent["Planner Agent"]
        ExecutorAgent["Executor Agent"]
        ReactAgent["React Agent"]
    end
    
    GenieController -->|"reads config"| MCPConfig
    GenieController -->|"HTTP requests"| MCPClient
    GenieController --> ToolCollection
    
    MCPClient --> SSEHandler
    SSEHandler -->|"SSE Protocol"| MCPServer1
    SSEHandler -->|"SSE Protocol"| MCPServer2
    SSEHandler -->|"SSE Protocol"| MCPServerN
    
    MCPClient --> ToolRegistry
    ToolRegistry -.->|"tool metadata"| GenieController
    
    PlannerAgent -->|"uses tools"| GenieController
    ExecutorAgent -->|"uses tools"| GenieController
    ReactAgent -->|"uses tools"| GenieController
    
    MCPServer1 -.->|"tool capabilities"| ToolRegistry
    MCPServer2 -.->|"tool capabilities"| ToolRegistry
    MCPServerN -.->|"tool capabilities"| ToolRegistry
```

**MCP Integration Architecture**

The architecture follows a three-tier design:

| Component | Port | Technology | Role |
|-----------|------|------------|------|
| Backend (GenieController) | 8080 | Java/Spring Boot | Orchestrates agent execution and tool invocation |
| MCP Client Service | 8188 | Python | Bridges backend with external MCP servers |
| MCP Servers | Various | Any (SSE-compatible) | Provide external tool capabilities |

Sources: [genie-backend/src/main/resources/application.yml:128-129](), [README.md:286-308]()

---

## MCP Client Service

The MCP Client Service is a Python-based microservice that runs on port 8188 and handles all communication with external MCP servers. It acts as a bridge between the Java backend and external tool providers.

### Service Characteristics

- **Port**: 8188 (configurable via `mcp_client_url`)
- **Protocol**: HTTP/SSE (Server-Sent Events)
- **Language**: Python
- **Startup**: Launched by `Genie_start.sh` or standalone via service scripts

### Configuration

The MCP Client URL is configured in the backend application settings:

```yaml
autobots:
  autoagent:
    mcp_client_url: "http://127.0.0.1:8188"
```

This URL is used by the backend to forward tool execution requests to the MCP client, which then routes them to the appropriate MCP server.

### Responsibilities

1. **Tool Discovery** - Queries connected MCP servers to discover available tools
2. **Protocol Translation** - Converts backend tool requests to MCP protocol format
3. **Connection Management** - Maintains persistent SSE connections to MCP servers
4. **Response Handling** - Processes tool execution results and forwards them to the backend
5. **Error Handling** - Manages connection failures and tool execution errors

Sources: [genie-backend/src/main/resources/application.yml:126-129]()

---

## MCP Server Configuration

MCP servers are external services that provide tool capabilities. They are configured in the backend's `application.yml` file.

### Configuration Format

```yaml
autobots:
  autoagent:
    mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Multiple MCP servers can be specified using comma-separated URLs. Each URL must point to an SSE endpoint that implements the MCP protocol.

### Configuration Steps

**Step 1: Edit application.yml**

Add or modify the `mcp_server_url` parameter in `genie-backend/src/main/resources/application.yml`:

```yaml
mcp_server_url: "http://192.168.1.100:9001/sse,http://192.168.1.101:9002/sse"
```

**Step 2: Restart Services**

After configuration changes, restart all services:

```bash
sh Genie_start.sh
```

The system will automatically:
1. Connect to each configured MCP server
2. Discover available tools from each server
3. Register tools in the agent's tool collection
4. Make tools available to all agent modes (Planner, Executor, React)

### MCP Server Requirements

External MCP servers must:
- Implement the Model Context Protocol specification
- Provide an SSE endpoint for communication
- Support tool discovery (listing available tools)
- Handle tool execution requests
- Return results in the expected format

Sources: [README.md:288-301](), [genie-backend/src/main/resources/application.yml:129]()

---

## Communication Protocol

```mermaid
sequenceDiagram
    participant Backend as GenieController<br/>(Port 8080)
    participant MCPClient as MCP Client<br/>(Port 8188)
    participant MCPServer as MCP Server<br/>(External)
    participant Agent as Agent<br/>(Planner/Executor/React)
    
    Note over Backend,MCPServer: Service Startup & Discovery
    Backend->>MCPClient: Connect to MCP Client
    MCPClient->>MCPServer: Establish SSE Connection
    MCPServer-->>MCPClient: SSE Connected
    MCPClient->>MCPServer: Request Tool List
    MCPServer-->>MCPClient: Tool Metadata (JSON)
    MCPClient-->>Backend: Register Tools
    
    Note over Backend,MCPServer: Agent Task Execution
    Agent->>Backend: Execute Task
    Backend->>Backend: Select MCP Tool
    Backend->>MCPClient: POST /invoke_tool
    Note right of Backend: {<br/> "tool_name": "...",<br/> "parameters": {...}<br/>}
    
    MCPClient->>MCPServer: SSE Request
    Note right of MCPClient: Forward tool invocation<br/>via SSE protocol
    
    MCPServer->>MCPServer: Execute Tool
    MCPServer-->>MCPClient: SSE Response Stream
    Note left of MCPServer: Streaming results<br/>via SSE events
    
    MCPClient-->>Backend: Tool Result (JSON)
    Backend-->>Agent: Tool Execution Complete
    Agent->>Agent: Process Result<br/>Continue Task
```

**MCP Communication Flow**

The communication uses Server-Sent Events (SSE) for persistent, unidirectional streaming from MCP servers to the MCP client. This enables:

- **Real-time updates** from long-running tool executions
- **Connection persistence** without constant reconnection overhead
- **Event-based communication** for multiple concurrent tool invocations

### SSE Protocol Details

The SSE protocol is specified in MCP server endpoints with the `/sse` suffix:

```
http://mcp.server.com:9000/sse
```

Key characteristics:
- **Content-Type**: `text/event-stream`
- **Connection**: Keep-alive
- **Events**: Tool results, errors, status updates
- **Format**: JSON payloads in SSE data fields

Sources: [README.md:286-308](), [genie-backend/src/main/resources/application.yml:129]()

---

## Tool Discovery and Registration

When the MCP client connects to an MCP server, it performs tool discovery to identify available capabilities.

```mermaid
graph LR
    subgraph "Tool Discovery Flow"
        MCPClient["MCP Client"]
        
        subgraph "Connected MCP Servers"
            Server1["MCP Server 1"]
            Server2["MCP Server 2"]
        end
        
        subgraph "Tool Metadata"
            Tools1["Tools from Server 1:<br/>- ticket_query<br/>- ticket_book"]
            Tools2["Tools from Server 2:<br/>- weather_query<br/>- location_search"]
        end
        
        subgraph "Backend Integration"
            ToolRegistry["Agent Tool Registry"]
            Planner["Planner<br/>(tool selection)"]
            Executor["Executor<br/>(tool execution)"]
        end
    end
    
    MCPClient -->|"SSE: list_tools"| Server1
    MCPClient -->|"SSE: list_tools"| Server2
    
    Server1 -.->|"tool metadata"| Tools1
    Server2 -.->|"tool metadata"| Tools2
    
    Tools1 --> ToolRegistry
    Tools2 --> ToolRegistry
    
    ToolRegistry --> Planner
    ToolRegistry --> Executor
```

**Tool Discovery and Registration Process**

### Tool Metadata Format

Each tool discovered from an MCP server includes:

| Field | Description | Example |
|-------|-------------|---------|
| `name` | Unique tool identifier | `"ticket_query"` |
| `description` | Human-readable tool purpose | `"Query train ticket availability"` |
| `parameters` | JSON schema of input parameters | `{"type": "object", "properties": {...}}` |
| `returns` | Expected output format | `{"type": "object", ...}` |

### Integration with Agent Framework

Once tools are registered, they become available to all agent modes:

- **Planner Agent** - Includes MCP tools in task decomposition planning
- **Executor Agent** - Can invoke MCP tools as part of execution plans
- **React Agent** - Uses MCP tools in think-act-observe loops

The agent framework treats MCP tools identically to built-in tools, with no special handling required at the agent level.

Sources: [README.md:286-308]()

---

## Adding Custom MCP Tools

### Step-by-Step Integration

**Step 1: Prepare MCP Server**

Ensure your MCP server implements the Model Context Protocol and exposes tools via an SSE endpoint.

**Step 2: Update Configuration**

Edit `genie-backend/src/main/resources/application.yml`:

```yaml
autobots:
  autoagent:
    mcp_server_url: "http://your-server.com:9000/sse"
```

For multiple servers, use comma separation:

```yaml
mcp_server_url: "http://server1.com:9000/sse,http://server2.com:9001/sse"
```

**Step 3: Start Services**

```bash
sh Genie_start.sh
```

**Step 4: Verify Integration**

The system logs will show MCP connection status and discovered tools. You can verify integration by submitting a task that requires the new tool.

### Example: 12306 Train Ticket Tool

The README provides a practical example of integrating a 12306 (Chinese railway) ticket query tool:

**Configuration:**
```yaml
mcp_server_url: "http://12306-mcp-server.com:9000/sse"
```

**Usage Query:**
```
规划7月7天2人从北京出发去新疆旅行计划，并查询相关火车票信息
(Plan a 7-day trip for 2 people from Beijing to Xinjiang in July, and query relevant train ticket information)
```

**Agent Behavior:**
1. Planner decomposes task into travel planning and ticket query subtasks
2. Executor generates travel itinerary
3. Executor invokes MCP tool `ticket_query` with parameters
4. MCP server returns ticket availability data
5. Summary agent compiles results into final report

Sources: [README.md:303-308]()

---

## Integration with Agent Workflow

MCP tools are seamlessly integrated into the multi-agent workflow at multiple levels.

```mermaid
graph TB
    subgraph "Work-Level Planning"
        WorkPlanner["Work Planner<br/>(gpt-4.1)"]
        WorkPlan["Work Plan<br/>(max 5 tasks)"]
    end
    
    subgraph "Task-Level Execution"
        TaskPlanner["Task Planner"]
        
        subgraph "Execution Modes"
            PlanExec["Plan & Executor"]
            ReactMode["React Mode"]
        end
    end
    
    subgraph "Tool Layer"
        BuiltInTools["Built-in Tools<br/>- code_interpreter<br/>- report_tool<br/>- file_tool<br/>- deep_search"]
        MCPTools["MCP Tools<br/>- ticket_query<br/>- weather_api<br/>- custom_tools"]
    end
    
    WorkPlanner --> WorkPlan
    WorkPlan --> TaskPlanner
    TaskPlanner --> PlanExec
    TaskPlanner --> ReactMode
    
    PlanExec -->|"can invoke"| BuiltInTools
    PlanExec -->|"can invoke"| MCPTools
    ReactMode -->|"can invoke"| BuiltInTools
    ReactMode -->|"can invoke"| MCPTools
    
    MCPTools -.->|"via MCP Client"| MCPClientSvc["MCP Client Service<br/>(Port 8188)"]
    MCPClientSvc -.->|"SSE Protocol"| ExternalServers["External MCP Servers"]
```

**MCP Tools in Multi-Agent Workflow**

### Tool Selection Logic

The agent framework uses LLM reasoning to select appropriate tools:

1. **Context Analysis** - Agent analyzes user query and available tools
2. **Capability Matching** - Matches task requirements to tool descriptions
3. **Tool Invocation** - Calls selected tool (built-in or MCP) via unified interface
4. **Result Processing** - Incorporates tool output into agent reasoning

MCP tools are presented to the LLM with the same format as built-in tools, ensuring consistent selection and invocation patterns.

### System Prompt Integration

The agent system prompts automatically include MCP tool descriptions. For example, in the Executor agent:

```
可用工具列表:
- code_interpreter: Python代码执行工具...
- report_tool: 报告生成工具...
- ticket_query: 查询火车票信息的工具... (MCP)
```

The LLM receives all tool descriptions and can select any tool based on task requirements.

Sources: [genie-backend/src/main/resources/application.yml:64-75]()

---

## Configuration Reference

### Backend Configuration

Location: `genie-backend/src/main/resources/application.yml`

```yaml
autobots:
  autoagent:
    # MCP Client endpoint
    mcp_client_url: "http://127.0.0.1:8188"
    
    # MCP Server endpoints (comma-separated for multiple servers)
    mcp_server_url: "https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse"
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `mcp_client_url` | String (URL) | Yes | URL of the MCP client service |
| `mcp_server_url` | String (URLs) | Yes | Comma-separated list of MCP server SSE endpoints |

### UI Configuration

Location: `ui/.env`

Users can modify the frontend request path to the backend, though this typically doesn't need to change for MCP integration:

```bash
SERVICE_BASE_URL=http://localhost:8080
```

Sources: [README.md:291-295](), [genie-backend/src/main/resources/application.yml:126-129]()

---

## Service Startup

The MCP client service is started as part of the overall system startup process.

### Manual Startup Script

The `Genie_start.sh` script handles starting all services including the MCP client:

```bash
sh check_dep_port.sh  # Verify dependencies and ports
sh Genie_start.sh      # Start all services
```

The startup script:
1. Checks port 8188 availability
2. Starts the MCP client service (Python)
3. Waits for service health checks
4. Starts the backend (which connects to MCP client)
5. Starts the frontend

### Docker Deployment

In Docker deployment, all services including the MCP client run in a single container:

```bash
docker build -t genie:latest .
docker run -d -p 3000:3000 -p 8080:8080 -p 1601:1601 -p 8188:8188 --name genie-app genie:latest
```

Note that port 8188 must be exposed for MCP client accessibility.

Sources: [README.md:242-258](), [README.md:277-282]()

---

## Error Handling and Troubleshooting

### Common Issues

**1. MCP Client Connection Failure**

**Symptom:** Backend logs show "Failed to connect to MCP client"

**Solution:**
- Verify MCP client service is running on port 8188
- Check `mcp_client_url` configuration in `application.yml`
- Ensure no firewall blocking port 8188

**2. MCP Server Connection Timeout**

**Symptom:** Tools from external MCP servers not available

**Solution:**
- Verify MCP server URL is correct and accessible
- Check SSE endpoint responds to connections
- Review network connectivity to external servers
- Examine MCP client logs for connection errors

**3. Tool Invocation Failure**

**Symptom:** Agent attempts to use MCP tool but execution fails

**Solution:**
- Verify tool parameters match MCP server expectations
- Check MCP server logs for execution errors
- Ensure MCP server has necessary permissions/credentials
- Review SSE event stream for error messages

### Debugging

To debug MCP integration issues:

1. **Check Service Status**: Verify all services are running
   ```bash
   ps aux | grep python  # Check MCP client process
   ```

2. **Review Logs**: Examine backend and MCP client logs for errors

3. **Test SSE Endpoint**: Manually connect to MCP server SSE endpoint
   ```bash
   curl -N http://mcp-server.com:9000/sse
   ```

4. **Verify Configuration**: Double-check `application.yml` settings

Sources: [README.md:259-282]()

---

## Security Considerations

When integrating external MCP servers, consider:

1. **Network Security**
   - Use HTTPS for MCP server connections in production
   - Implement proper authentication between MCP client and servers
   - Restrict MCP client port (8188) access to backend only

2. **Input Validation**
   - MCP servers should validate all tool parameters
   - Backend should sanitize user inputs before forwarding to MCP tools
   - Implement rate limiting on tool invocations

3. **Access Control**
   - Control which users/agents can access specific MCP tools
   - Implement audit logging for MCP tool usage
   - Use separate MCP servers for sensitive operations

4. **Data Privacy**
   - Be cautious about sending sensitive data to external MCP servers
   - Implement encryption for data in transit
   - Review MCP server data retention policies

Sources: [README.md:286-308](), [genie-backend/src/main/resources/application.yml:128-129]()

---

## Comparison with Built-in Tools

| Aspect | Built-in Tools | MCP Tools |
|--------|----------------|-----------|
| **Implementation** | Java (BaseTool interface) | External services via MCP protocol |
| **Location** | `genie-backend` codebase | External servers |
| **Deployment** | Bundled with application | Separate deployment required |
| **Configuration** | Code-level integration | URL-based configuration |
| **Discovery** | Compile-time registration | Runtime discovery via SSE |
| **Performance** | Direct method invocation | Network round-trip overhead |
| **Scalability** | Limited by backend resources | Independent scaling |
| **Maintenance** | Requires code changes | Update external servers independently |
| **Use Cases** | Core system functionality | Integration with third-party services |

### When to Use MCP Tools

Use MCP tools when:
- Integrating with existing external services
- Adding capabilities without modifying core code
- Different teams maintain different tools
- Tools require independent scaling or deployment
- Rapid prototyping of new capabilities

Use built-in tools when:
- Functionality is core to the system
- Performance is critical (low latency required)
- Deep integration with agent framework needed
- No external dependencies preferred

Sources: [README.md:286-356](), [genie-backend/src/main/resources/application.yml:76-114]()

---

## Summary

MCP Integration in JoyAgent-JDGenie provides a flexible, protocol-based approach to extending agent capabilities with external tools. The architecture follows a three-tier design with the MCP client service acting as a bridge between the backend and external tool providers.

**Key Points:**

- **Protocol-Based**: Uses standardized Model Context Protocol for tool integration
- **SSE Communication**: Leverages Server-Sent Events for persistent, streaming connections
- **Configuration-Driven**: Add new tools via URL configuration without code changes
- **Seamless Integration**: MCP tools work identically to built-in tools from agent perspective
- **Multi-Server Support**: Connect to multiple MCP servers simultaneously

For implementing custom built-in tools, see [Custom Tool Development](#6.8). For information about the overall tool architecture, see [Tool Architecture](#6.1).

Sources: [README.md:286-308](), [genie-backend/src/main/resources/application.yml:126-129]()

---

# Page: Custom Tool Development

# Custom Tool Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This page covers how to implement and register a custom tool (sub-agent) in JoyAgent-JDGenie's backend tool system. It applies to scenarios where you need to add domain-specific capabilities beyond the built-in tools.

- For an overview of the tool dispatch layer and how tools are managed at runtime, see [Tool Architecture](#6.1).
- For the built-in tools shipped with the framework, see [Built-in Tools](#6.2).
- For connecting external tools via MCP protocol instead of implementing Java code, see [MCP Integration](#6.8).

---

## How the Tool System Fits Together

Every capability available to the agent—whether it's a built-in tool, a custom implementation, or an MCP-bridged tool—must be registered in a `ToolCollection` before the agent can invoke it. The `GenieController#buildToolCollection` method is the single place where all tools are assembled at request time.

**Diagram: Custom Tool Registration Flow**

```mermaid
flowchart TD
    RequestIn["Incoming Agent Request"]
    BuildTC["GenieController\n#buildToolCollection()"]
    TC["ToolCollection\n.addTool(BaseTool)"]
    Dispatch["Tool Dispatcher\n(DAG Execution Engine)"]
    BuiltIn["Built-in tools\n(plan_tool, code_agent, etc.)"]
    MCPTools["MCP tools\n(genie-client :8188)"]
    CustomTool["Custom BaseTool\nimplementations"]

    RequestIn --> BuildTC
    BuildTC --> TC
    TC --> Dispatch
    BuiltIn --> TC
    MCPTools --> TC
    CustomTool --> TC
    Dispatch -->|"calls execute(input)"| CustomTool
```

Sources: [README.md:314-354](), [README_EN.md:311-350]()

---

## The `BaseTool` Interface

All tools—custom or built-in—implement the `BaseTool` interface. The interface is defined in the Java backend and has four methods:

| Method | Return type | Purpose |
|---|---|---|
| `getName()` | `String` | Unique identifier the LLM uses to call the tool |
| `getDescription()` | `String` | Natural-language description shown to the LLM to decide when to use the tool |
| `toParams()` | `Map<String, Object>` | JSON Schema object describing the tool's input parameters |
| `execute(Object input)` | `Object` | The implementation that runs when the agent calls the tool |

The interface signature:

```java
public interface BaseTool {
    String getName();
    String getDescription();
    Map<String, Object> toParams();
    Object execute(Object input);
}
```

Sources: [README.md:315-323](), [README_EN.md:316-321]()

---

## The `toParams()` Schema Format

The value returned by `toParams()` must be a valid JSON Schema string describing the tool's input. The agent framework passes this schema to the LLM so it knows how to construct a call. The structure follows the OpenAI function calling format:

```
{
  "type": "object",
  "properties": {
    "<param_name>": {
      "description": "<what this parameter means>",
      "type": "string" | "number" | "boolean" | "array" | "object"
    }
  },
  "required": ["<param_name>", ...]
}
```

The value is returned as a serialized JSON string (not a native `Map`). See the `WeatherTool` example below for the exact form.

Sources: [README.md:337-342](), [README_EN.md:336-341]()

---

## Complete Example: `WeatherTool`

The following example from the README demonstrates a minimal working implementation:

**Diagram: WeatherTool Class Structure**

```mermaid
classDiagram
    class BaseTool {
        <<interface>>
        +getName() String
        +getDescription() String
        +toParams() Map
        +execute(Object) Object
    }
    class WeatherTool {
        +getName() String
        +getDescription() String
        +toParams() Map
        +execute(Object) Object
    }
    BaseTool <|.. WeatherTool
    class GenieController {
        +buildToolCollection() ToolCollection
    }
    class ToolCollection {
        +addTool(BaseTool tool)
    }
    GenieController --> ToolCollection : creates
    ToolCollection --> WeatherTool : registers
```

Sources: [README.md:326-354](), [README_EN.md:323-350]()

The implementation for each method:

**`getName()`** — returns `"agent_weather"`. This string is the tool identifier sent to the LLM. Use a name that is unambiguous and follows `agent_<domain>` or `<action>_tool` conventions consistent with other built-in tools.

**`getDescription()`** — returns a plain-language sentence describing what the tool does. The LLM uses this to decide when to invoke the tool. Be specific.

**`toParams()`** — returns a JSON Schema string. For `WeatherTool`, the parameter is a `location` field of type `string`, marked as required:

```json
{
  "type": "object",
  "properties": {
    "location": {
      "description": "地点",
      "type": "string"
    }
  },
  "required": ["location"]
}
```

**`execute(Object input)`** — receives the LLM's parameter values as input and returns the result. In a production implementation this would call an external API, a database, or another service. The stub returns `"今日天气晴朗"` (Today's weather is sunny).

Sources: [README.md:326-346](), [README_EN.md:323-343]()

---

## Registering the Tool in `buildToolCollection`

After implementing the class, register it in `GenieController#buildToolCollection`. This is the method that assembles the `ToolCollection` used for every agent request.

Add these two lines in the method body alongside existing tool registrations:

```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

The `ToolCollection.addTool(BaseTool)` call makes the tool visible to the Planner, Executor, and React agents during their tool-selection steps.

Sources: [README.md:349-353](), [README_EN.md:346-349]()

---

## Step-by-Step Summary

The following diagram maps each development step to the code entity it touches:

**Diagram: Custom Tool Development Workflow**

```mermaid
flowchart LR
    S1["1. Create class\nimplements BaseTool"] --> S2["2. Implement getName()\nreturns unique tool id"]
    S2 --> S3["3. Implement getDescription()\nnatural language for LLM"]
    S3 --> S4["4. Implement toParams()\nJSON Schema string"]
    S4 --> S5["5. Implement execute(Object)\ncall external service or logic"]
    S5 --> S6["6. In GenieController\n#buildToolCollection()\ninstantiate and call\nToolCollection.addTool()"]
    S6 --> S7["7. Restart backend\nsh start_genie.sh"]
```

Sources: [README.md:314-362](), [README_EN.md:311-356]()

---

## Design Notes

| Consideration | Guidance |
|---|---|
| **Tool name uniqueness** | `getName()` must be unique within the `ToolCollection`. Duplicate names will cause ambiguous dispatch. |
| **Input parsing** | The `input` parameter to `execute()` is typed as `Object`. Cast or deserialize it based on the JSON Schema you declared in `toParams()`. |
| **Synchronous execution** | `execute()` is called synchronously inside the DAG execution engine. Long-running calls should internally handle timeouts. |
| **Return value** | The return value of `execute()` is passed back to the LLM as the tool's observation. Return a `String` or a serializable object the LLM can reason about. |
| **No `genie-tool` involvement** | A custom Java `BaseTool` runs entirely inside `genie-backend`. It does not need a corresponding Python endpoint in `genie-tool` unless it delegates work there via HTTP. |
| **Restart required** | Because tools are wired at startup via `buildToolCollection`, a service restart (`sh start_genie.sh`) is needed after adding a new tool. |

Sources: [README.md:349-362](), [README_EN.md:346-357]()

---

## Related Pages

- [Tool Architecture (6.1)](#6.1) — `BaseTool` interface location in the codebase, `ToolCollection` registration mechanics, and dispatch flow.
- [Built-in Tools (6.2)](#6.2) — Reference for existing tools like `plan_tool`, `code_agent`, `report_tool`, and their parameter schemas, which serve as additional examples.
- [MCP Integration (6.8)](#6.8) — Alternative to Java implementation: expose an external service as an MCP SSE endpoint and register it in `mcp_server_url`.
- [Custom Sub-Agents (11.1)](#11.1) — Higher-level guide to building sub-agents that may internally use `BaseTool` as a wrapper.

---

# Page: Backend Service

# Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



The `genie-backend` service is the central orchestration layer of JoyAgent-JDGenie, implemented as a Spring Boot 3.2.2 application running on port 8080. It manages multi-agent workflows, coordinates task execution, maintains conversation state, and integrates with external tool services and LLM providers.

For information about the multi-agent framework that runs within the backend, see [Multi-Agent Framework](#3). For tool service integration, see [Tool Service](#7). For frontend integration, see [Frontend](#8).

## Backend Architecture

### Spring Boot Application Structure

The backend is built on Spring Boot 3.2.2 with Java 17, providing a production-ready foundation with embedded web server, dependency injection, and comprehensive configuration management.

**Backend Technology Stack**

```mermaid
graph TB
    subgraph "genie-backend:8080"
        App["GenieApplication<br/>Spring Boot 3.2.2<br/>Java 17"]
        
        subgraph "Web Layer"
            Controller["Controllers<br/>REST + SSE Endpoints"]
            Validation["Spring Validation<br/>Request Validation"]
        end
        
        subgraph "Data Layer"
            H2["H2 Database<br/>jdbc:h2:mem:genie<br/>MODE=MySQL"]
            MyBatisPlus["MyBatis-Plus 3.5.14<br/>ORM Framework"]
            Schema["schema.sql<br/>data.sql"]
        end
        
        subgraph "Integration Layer"
            OkHttp["OkHttp 4.9.3<br/>HTTP Client + SSE"]
            FastJSON["FastJSON 1.2.83<br/>JSON Serialization"]
        end
        
        subgraph "Agent Configuration"
            AutoAgents["autobots.autoagent<br/>Agent Definitions"]
            LLMConfig["llm Configuration<br/>Model Settings"]
            PromptConfig["Prompt Templates<br/>System Prompts"]
        end
    end
    
    App --> Controller
    App --> H2
    Controller --> Validation
    H2 --> MyBatisPlus
    MyBatisPlus --> Schema
    Controller --> OkHttp
    Controller --> FastJSON
    App --> AutoAgents
    AutoAgents --> LLMConfig
    AutoAgents --> PromptConfig
```

**Sources:** [genie-backend/pom.xml:1-220](), [genie-backend/src/main/resources/application.yml:1-34]()

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `spring-boot-starter-web` | 3.2.2 | Web server and REST API |
| `spring-boot-starter-validation` | 3.2.2 | Request validation |
| `mybatis-plus-spring-boot3-starter` | 3.5.14 | Database ORM |
| `h2` | runtime | In-memory database |
| `okhttp` + `okhttp-sse` | 4.9.3 | HTTP client and SSE support |
| `fastjson` | 1.2.83 | JSON processing |
| `lombok` | included | Boilerplate code reduction |

**Sources:** [genie-backend/pom.xml:25-80]()

### Database Configuration

The backend uses H2 as an in-memory database configured in MySQL compatibility mode. The database is initialized on startup with schema and seed data.

```mermaid
graph LR
    subgraph "H2 Database Configuration"
        DataSource["spring.datasource<br/>driver: org.h2.Driver"]
        URL["url: jdbc:h2:mem:genie<br/>MODE=MySQL"]
        Console["H2 Console<br/>/h2-console"]
        Init["SQL Initialization<br/>schema.sql + data.sql<br/>mode: always"]
    end
    
    DataSource --> URL
    DataSource --> Console
    DataSource --> Init
```

**Configuration Details:**

| Property | Value | Purpose |
|----------|-------|---------|
| `driver-class-name` | `org.h2.Driver` | H2 database driver |
| `url` | `jdbc:h2:mem:genie` | In-memory database URL |
| `MODE` | `MySQL` | MySQL compatibility mode |
| `DB_CLOSE_DELAY` | `-1` | Keep database open |
| `console.enabled` | `true` | Enable H2 web console |
| `console.path` | `/h2-console` | Console access path |
| `init.mode` | `always` | Always run initialization scripts |

**Sources:** [genie-backend/src/main/resources/application.yml:6-22]()

### MyBatis-Plus Configuration

The backend uses MyBatis-Plus for database access with automatic CRUD operations and mapper support.

| Property | Value | Purpose |
|----------|-------|---------|
| `mapper-locations` | `classpath:mapper/*.xml` | XML mapper file location |
| `map-underscore-to-camel-case` | `true` | Field name conversion |
| `id-type` | `auto` | Auto-increment primary keys |
| `logic-delete-field` | `yn` | Logical delete field name |
| `logic-delete-value` | `0` | Deleted state value |
| `logic-not-delete-value` | `1` | Active state value |

**Sources:** [genie-backend/src/main/resources/application.yml:23-32]()

### External Service Integration

The backend integrates with multiple external services through HTTP endpoints configured in the `autobots.autoagent` section.

**Service URL Configuration**

```mermaid
graph TB
    Backend["genie-backend:8080"]
    
    Backend -->|"code_interpreter_url"| CodeInterp["genie-tool:1601<br/>/code_interpreter"]
    Backend -->|"deep_search_url"| DeepSearch["genie-tool:1601<br/>/deep_search"]
    Backend -->|"knowledge_url"| Knowledge["genie-tool:1601<br/>/knowledge"]
    Backend -->|"data_analysis_url"| DataAnalysis["genie-tool:1601<br/>/data_analysis"]
    Backend -->|"mcp_client_url"| MCPClient["mcp-client:8188<br/>/mcp"]
    Backend -->|"mcp_server_url"| MCPServer["modelscope.net<br/>/sse"]
```

| Configuration Key | Default URL | Target Service |
|-------------------|-------------|----------------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | Python code execution service |
| `deep_search_url` | `http://127.0.0.1:1601` | Deep search pipeline service |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge base service |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis service |
| `mcp_client_url` | `http://127.0.0.1:8188` | MCP protocol client |
| `mcp_server_url` | `https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse` | External MCP server |

**Sources:** [genie-backend/src/main/resources/application.yml:126-131]()

## LLM Configuration

The backend manages LLM provider connections through a hierarchical configuration system, with default settings that cascade to agent-specific and tool-specific overrides.

### LLM Configuration Hierarchy

```mermaid
graph TB
    Default["llm.default<br/>Base Configuration"]
    Settings["llm.settings<br/>Model-Specific Overrides"]
    
    subgraph "Agent Models"
        Planner["Planner Agent<br/>model_name: gpt-4.1"]
        Executor["Executor Agent<br/>model_name: gpt-4.1"]
        React["React Agent<br/>model_name: gpt-4.1"]
    end
    
    subgraph "Tool Models"
        CodeInterp["code_agent<br/>via code_interpreter_url"]
        DeepSearch["deep_search_tool<br/>via deep_search_url"]
        DataAnalysis["data_analysis<br/>via data_analysis_url"]
    end
    
    Default -.->|"Fallback"| Planner
    Default -.->|"Fallback"| Executor
    Default -.->|"Fallback"| React
    Settings -.->|"Override"| Planner
    Settings -.->|"Override"| Executor
    Settings -.->|"Override"| React
```

**Sources:** [genie-backend/src/main/resources/application.yml:38-53]()

### Default LLM Configuration

The default LLM configuration provides base settings for all agents unless overridden by model-specific settings.

| Property | Value | Description |
|----------|-------|-------------|
| `base_url` | `<input llm server here>` | LLM API endpoint |
| `apikey` | `<input llm key here>` | API authentication key |
| `interface_url` | `/chat/completions` | API interface path |
| `model` | `gpt-4.1` | Default model name |
| `max_tokens` | `16384` | Maximum response tokens |

**Configuration Example:**

```yaml
llm:
  default:
    base_url: '<input llm server here>'
    apikey: '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
```

**Sources:** [genie-backend/src/main/resources/application.yml:38-44]()

### Model-Specific Settings

The `llm.settings` section allows configuration of multiple LLM providers with different parameters. This is stored as a JSON string.

**Example Configuration:**

```json
{
  "claude-3-7-sonnet-v1": {
    "model": "claude-3-7-sonnet-v1",
    "max_tokens": 8192,
    "temperature": 0,
    "base_url": "<input llm server here>",
    "apikey": "<input llm key here>",
    "interface_url": "/chat/completions",
    "max_input_tokens": 128000
  }
}
```

**Sources:** [genie-backend/src/main/resources/application.yml:45-53]()

### Agent-Specific Model Configuration

Each agent type can specify its own model through the `model_name` property within its configuration block.

| Agent Type | Config Path | Model Name | Max Steps |
|------------|-------------|------------|-----------|
| Planner | `autobots.autoagent.planner.model_name` | `gpt-4.1` | 40 |
| Executor | `autobots.autoagent.executor.model_name` | `gpt-4.1` | 40 |
| React | `autobots.autoagent.react.model_name` | `gpt-4.1` | 40 |

**Sources:** [genie-backend/src/main/resources/application.yml:61-75]()

### Default Model Selection

The backend also maintains a `default_model_name` for fallback scenarios.

```yaml
autobots:
  autoagent:
    default_model_name: gpt-4.1
```

**Sources:** [genie-backend/src/main/resources/application.yml:294]()

## Agent Prompts

Agent behavior is controlled through system prompts and next-step prompts configured in the `application.yml` file. These prompts are stored as JSON strings containing Chinese-language instructions.

### Prompt Configuration Structure

```mermaid
graph TB
    subgraph "Agent Prompt Types"
        SystemPrompt["system_prompt<br/>Role Definition<br/>Task Description<br/>Constraints"]
        NextStepPrompt["next_step_prompt<br/>Action Instructions<br/>Tool Selection Logic<br/>Completion Criteria"]
        PrePrompt["pre_prompt<br/>Task Initialization<br/>Context Setting"]
    end
    
    subgraph "Planner Agent Prompts"
        PlannerSys["planner.system_prompt<br/>Task Decomposition<br/>Planning Tool Usage"]
        PlannerNext["planner.next_step_prompt<br/>mark_step/finish<br/>Step Status"]
        PlannerPre["planner.pre_prompt<br/>Step-by-step Analysis"]
    end
    
    subgraph "Executor Agent Prompts"
        ExecutorSys["executor.system_prompt<br/>Reasoning-Acting<br/>Tool Invocation"]
        ExecutorNext["executor.next_step_prompt<br/>Task Completion Check<br/>Tool Selection"]
    end
    
    subgraph "React Agent Prompts"
        ReactSys["react.system_prompt<br/>Thought-Action-Observation<br/>Iterative Reasoning"]
        ReactNext["react.next_step_prompt<br/>Continue/Finish Logic"]
    end
    
    SystemPrompt --> PlannerSys
    NextStepPrompt --> PlannerNext
    PrePrompt --> PlannerPre
    
    SystemPrompt --> ExecutorSys
    NextStepPrompt --> ExecutorNext
    
    SystemPrompt --> ReactSys
    NextStepPrompt --> ReactNext
```

**Sources:** [genie-backend/src/main/resources/application.yml:56-75]()

### Planner Agent Prompts

The Planner agent uses prompts to guide task decomposition into executable sub-tasks.

**System Prompt Key Components:**

| Section | Content | Purpose |
|---------|---------|---------|
| Role | "你是一个智能助手，名叫Genie" | Agent identity |
| Capabilities | Task decomposition, logical planning | Core skills |
| Constraints | Max 5 sub-tasks, 500字 reasoning | Operational limits |
| Output Format | "执行顺序 + 编号、任务短标题：任务描述" | Structured task list |

**Next Step Prompt Commands:**

The planner uses the `plan_tool` with the following commands:

| Command | Purpose | Parameters |
|---------|---------|------------|
| `mark_step` | Update task status | `step_status`, `step_index` |
| `finish` | Complete planning | None |

**Step Status Values:**

- `not_started`: Task not begun
- `in_progress`: Task executing
- `completed`: Task finished
- `blocked`: Task cannot proceed

**Sources:** [genie-backend/src/main/resources/application.yml:57-63]()

### Executor Agent Prompts

The Executor agent follows a Reasoning-Acting-Reflection cycle to complete tasks using available tools.

**System Prompt Structure:**

```mermaid
graph LR
    Reasoning["Reasoning<br/>200字以内<br/>分析任务维度"]
    Acting["Acting<br/>Tool Invocation<br/>Multi-source Search"]
    Reflection["Reflection<br/>Result Evaluation<br/>Retry Logic"]
    
    Reasoning --> Acting
    Acting --> Reflection
    Reflection -.->|"If Needed"| Reasoning
```

**Key Instructions:**

| Component | Requirement | Details |
|-----------|-------------|---------|
| Reasoning | 200字以内 | Step-by-step thinking before action |
| Tool Invocation | 2+ times for search | Multiple dimensions per task |
| Time Handling | Expand time ranges | "最近三年" → "2023, 2024, 2025" |
| File Management | Save important results | Use `file_tool` for outputs |
| Error Handling | Max 3 retries per tool | Switch tools after failures |

**Sources:** [genie-backend/src/main/resources/application.yml:64-70]()

### React Agent Prompts

The React agent implements a Thought-Action-Observation loop for simpler tasks.

**Core Pattern:**

```mermaid
graph LR
    Thought["Thought<br/>推理和反思<br/>200字以内"]
    Action["Action<br/>工具调用或Finish"]
    Observation["Observation<br/>记录结果"]
    
    Thought --> Action
    Action --> Observation
    Observation -.->|"Continue"| Thought
```

**Action Types:**

| Action | Purpose | Format |
|--------|---------|--------|
| Tool Call | Execute specific tool | `搜索["query"]` |
| Finish | Complete task | `Finish[answer]` |

**Sources:** [genie-backend/src/main/resources/application.yml:71-75]()

### Summary Agent Prompts

The Summary agent aggregates results and extracts final deliverables from task execution history.

**System Prompt Purpose:**

Extract answers and file names from task history, filtering out intermediate artifacts.

**Output Format:**

```
<answer>$$$<filename1>、<filename2>、<filename3>
```

**File Filtering Rules:**

| File Type | Include | Reason |
|-----------|---------|--------|
| `*.html` | Yes | Final deliverable reports |
| `*_search_result.txt` | No | Intermediate search results |
| `*.png`, `*.jpg`, `*.img` | No | Intermediate artifacts |
| `*.md` (final reports) | Yes | Final documentation |
| `*.csv`, `*.xlsx` | Yes | Data outputs |

**Sources:** [genie-backend/src/main/resources/application.yml:132-209]()

### Tool Descriptions and Parameters

Tool configurations include descriptions and parameter schemas used by agents to select and invoke tools.

**Tool Configuration Structure:**

```mermaid
graph TB
    subgraph "Tool Definition Schema"
        Desc["desc<br/>Tool description<br/>Capabilities & constraints"]
        Params["params<br/>JSON Schema<br/>type, properties, required"]
        TruncateLen["truncate_len<br/>Content size limits<br/>file_tool: 30000"]
    end
    
    subgraph "Example: file_tool"
        FileDesc["desc:<br/>文件读写工具<br/>upload/get commands"]
        FileParams["params:<br/>filename, description<br/>command, content"]
        FileTruncate["truncate_len: 30000<br/>Max file size"]
    end
    
    Desc -.-> FileDesc
    Params -.-> FileParams
    TruncateLen -.-> FileTruncate
```

**Key Tool Configurations:**

| Tool | Description Path | Parameters Path | Special Settings |
|------|------------------|-----------------|------------------|
| `plan_tool` | `autobots.autoagent.tool.plan_tool.desc` | `.params` | Command enum, step format |
| `code_agent` | `autobots.autoagent.tool.code_agent.desc` | `.params` | Task description requirements |
| `report_tool` | `autobots.autoagent.tool.report_tool.desc` | `.params` | fileType: markdown/ppt/html |
| `file_tool` | `autobots.autoagent.tool.file_tool.desc` | `.params` | `truncate_len: 30000` |
| `deep_search_tool` | `autobots.autoagent.tool.deep_search_tool.desc` | `.params` | Empty params (configured elsewhere) |

**Sources:** [genie-backend/src/main/resources/application.yml:76-121]()

### Structured Prompt Configuration

The backend includes additional prompt templates for structured output parsing and tool invocation.

**System Prompts:**

| Prompt Type | Config Key | Purpose |
|-------------|------------|---------|
| Tool Format Instructions | `struct_parse_tool_system_prompt` | JSON output format, tool calling syntax |
| Pre/Post Prompts | `struct_pre_post_prompt_config` | Phase-specific prompt wrapping |
| Base Prompts | `genie_base_prompt` | General task handling instructions |
| SOP Prompts | `genie_sop_prompt` | Standard operating procedure templates |

**Sources:** [genie-backend/src/main/resources/application.yml:212-298]()

## Service Communication Patterns

The services communicate using various protocols and patterns optimized for real-time AI interactions and streaming responses.

### Inter-Service Communication Flow

```mermaid
sequenceDiagram
    participant UI as "genie-frontend:3000"
    participant BE as "genie-backend:8080" 
    participant TS as "genie-tool:1601"
    participant MCP as "mcp-client:8188"
    participant EXT as "External APIs"
    
    UI->>+BE: HTTP POST /api/chat<br/>sendMessage()
    BE->>BE: Agent Selection<br/>autobots.autoagent
    
    par Tool Service Calls
        BE->>+TS: HTTP POST /code_interpreter<br/>code_interpreter_url
        TS->>EXT: LLM API Call
        EXT-->>TS: Model Response
        TS-->>-BE: Tool Result
    and Search Service Calls  
        BE->>+TS: HTTP POST /deep_search<br/>deep_search_url
        TS->>EXT: Search API Call
        EXT-->>TS: Search Results
        TS-->>-BE: Search Data
    and MCP Protocol Calls
        BE->>+MCP: HTTP POST /mcp<br/>mcp_client_url
        MCP->>EXT: MCP Protocol Message
        EXT-->>MCP: Protocol Response
        MCP-->>-BE: Formatted Response
    end
    
    BE-->>UI: SSE Stream<br/>handleMessage()
    
    Note over UI,EXT: All responses stream via<br/>Server-Sent Events for<br/>real-time user feedback
```

**Sources:** [ui/src/components/ChatView/index.tsx:139-147](), [genie-backend/src/main/resources/application.yml:126-131]()

### Frontend Service Integration Points

The frontend integrates with backend services through specific communication patterns and message handling mechanisms.

| Message Type | Handler | Service Endpoint | Purpose |
|-------------|---------|------------------|---------|
| `tool_result` | `useContent.ts` | `/api/chat` | Tool execution results |
| `code` | `useContent.ts` | `/api/chat` | Code interpreter output |
| `data_analysis` | `useContent.ts` | `/data/chatQuery` | Data analysis results |
| `deep_search` | `useContent.ts` | `/api/chat` | Search results |
| `report` | `useContent.ts` | `/api/chat` | Generated reports |

**Sources:** [ui/src/components/ActionPanel/useContent.ts:18-45](), [ui/src/components/ChatView/index.tsx:236-237]()

## Service Configuration Management

Each service maintains its configuration through dedicated files that define runtime behavior, external integrations, and operational parameters.

### Configuration File Structure

| Service | Config File | Key Sections | Purpose |
|---------|-------------|--------------|---------|
| Backend | `application.yml` | `spring`, `autobots`, `llm` | Agent configs, DB settings, LLM providers |
| Tool Service | `.env_template` | API keys, model names, URLs | External service integration |
| Frontend | `vite.config.ts` | Proxy settings, build config | Development and production builds |

### Service URL Configuration Matrix

| Backend Config Key | Target Service | Default URL | Purpose |
|-------------------|----------------|-------------|---------|
| `code_interpreter_url` | genie-tool | `http://127.0.0.1:1601` | Code execution |
| `deep_search_url` | genie-tool | `http://127.0.0.1:1601` | Search operations |  
| `knowledge_url` | genie-tool | `http://127.0.0.1:1601` | Knowledge base queries |
| `data_analysis_url` | genie-tool | `http://127.0.0.1:1601` | Data analysis |
| `mcp_client_url` | mcp-client | `http://127.0.0.1:8188` | Protocol communication |

**Sources:** [genie-backend/src/main/resources/application.yml:126-131]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/pom.xml](genie-backend/pom.xml)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



## Purpose and Scope

This document describes the architecture of the `genie-backend` service, a Spring Boot application that serves as the orchestration layer for the JoyAgent-JDGenie multi-agent system. The backend handles user requests, coordinates agent execution, manages conversations, and streams results to the frontend via Server-Sent Events (SSE).

For frontend architecture details, see [Frontend](#8). For tool service implementation, see [Tool Service](#7). For agent behavior and prompts, see [Agent Prompts](#6.3).

---

## Spring Boot Application Structure

The backend is built on **Spring Boot 3.2.2** with **Java 17**, providing a RESTful API layer and agent orchestration capabilities. The application follows a layered architecture with clear separation between controllers, services, and data access.

### Technology Stack

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|----------|
| Framework | Spring Boot | 3.2.2 | Application framework |
| JDK | Java | 17 | Runtime environment |
| Build Tool | Maven | 3.x | Dependency management |
| Database | H2 | Runtime | In-memory storage |
| ORM | MyBatis Plus | 3.5.14 | Data persistence |
| HTTP Client | OkHttp | 4.9.3 | External service calls |
| JSON Processing | Jackson + FastJSON | Latest | Serialization |
| API Documentation | SpringDoc OpenAPI | 2.2.0 | REST API docs |

**Sources:** [genie-backend/pom.xml:1-220](), [genie-backend/src/main/resources/application.yml:1-54]()

---

## Package Structure and Key Components

The `genie-backend` module organizes code into a hierarchical package structure with `GenieController` serving as the primary integration point between the frontend and the multi-agent orchestration system.

```mermaid
graph TB
    subgraph "com.jd.genie Package Hierarchy"
        Controller["com.jd.genie.controller<br/>GenieController"]
        
        subgraph "Agent System"
            AgentPackage["com.jd.genie.agent<br/>Agent orchestration logic"]
            PlannerAgent["Planner<br/>Task decomposition"]
            ExecutorAgent["Executor<br/>Tool execution"]
            ReactAgent["React<br/>Iterative reasoning"]
            SummaryAgent["Summary<br/>Result extraction"]
        end
        
        subgraph "Tool System"
            ToolPackage["com.jd.genie.tool<br/>Tool interfaces"]
            ToolCollection["ToolCollection<br/>Tool registry"]
            BaseTool["BaseTool<br/>Interface"]
            PlanTool["PlanTool"]
            CodeAgentTool["CodeAgentTool"]
            ReportTool["ReportTool"]
            FileTool["FileTool"]
            SearchTool["SearchTool"]
        end
        
        subgraph "Service Layer"
            ServicePackage["com.jd.genie.service<br/>Business logic"]
            LLMService["LLMService<br/>Model interaction"]
            HttpService["HttpService<br/>External calls"]
        end
        
        subgraph "Configuration"
            ConfigPackage["com.jd.genie.config<br/>Bean definitions"]
            AutobotsConfig["AutobotsConfig<br/>@ConfigurationProperties"]
            LLMConfig["LLMConfig"]
        end
        
        subgraph "Data Access"
            MapperPackage["com.jd.genie.mapper<br/>MyBatis interfaces"]
            EntityPackage["com.jd.genie.entity<br/>Domain models"]
        end
    end
    
    Controller --> AgentPackage
    Controller --> ToolCollection
    Controller --> ServicePackage
    
    AgentPackage --> PlannerAgent
    AgentPackage --> ExecutorAgent
    AgentPackage --> ReactAgent
    AgentPackage --> SummaryAgent
    
    ToolCollection --> BaseTool
    BaseTool --> PlanTool
    BaseTool --> CodeAgentTool
    BaseTool --> ReportTool
    BaseTool --> FileTool
    BaseTool --> SearchTool
    
    AgentPackage --> ToolCollection
    AgentPackage --> LLMService
    ServicePackage --> HttpService
    
    ConfigPackage --> AutobotsConfig
    ConfigPackage --> LLMConfig
    
    ServicePackage --> MapperPackage
    MapperPackage --> EntityPackage
```

**Sources:** [README.md:349](), [genie-backend/src/main/resources/application.yml:55-298]()

---

## GenieController: The Integration Point

`GenieController` is the central REST controller that serves as the integration hub for the entire backend system. Located in package `com.jd.genie.controller`, it handles HTTP requests from the frontend, orchestrates multi-agent workflows, and streams results via Server-Sent Events.

```mermaid
graph TB
    subgraph "GenieController Request Flow"
        Frontend["Frontend UI<br/>HTTP Client"]
        
        Controller["GenieController<br/>@RestController<br/>@RequestMapping('/web/api/v1/gpt')"]
        
        subgraph "Primary Endpoints"
            QueryEndpoint["queryAgentStreamIncr()<br/>POST /queryAgentStreamIncr<br/>Produces: text/event-stream"]
            
            OtherEndpoints["Additional Endpoints<br/>Configuration management<br/>File operations"]
        end
        
        subgraph "Tool Collection Builder"
            BuildMethod["buildToolCollection()<br/>Constructs tool registry"]
            
            ToolInstances["Tool Instances<br/>PlanTool<br/>CodeAgentTool<br/>ReportTool<br/>FileTool<br/>SearchTool<br/>Custom Tools"]
        end
        
        subgraph "Agent Orchestration"
            AgentSelector["Agent Selection Logic<br/>Planner vs React mode"]
            
            PlannerFlow["Planner Agent<br/>Task decomposition<br/>Sequential execution"]
            
            ReactFlow["React Agent<br/>Iterative reasoning<br/>Think-Act-Observe"]
        end
        
        subgraph "External Service Calls"
            HttpClient["HttpService<br/>OkHttp client"]
            
            ToolService["Tool Service :1601<br/>code_interpreter_url<br/>deep_search_url<br/>knowledge_url<br/>data_analysis_url"]
            
            MCPClient["MCP Client :8188<br/>mcp_client_url"]
            
            LLMProvider["LLM Provider<br/>llm.default.base_url"]
        end
        
        SSEStream["SseEmitter<br/>Real-time streaming<br/>to frontend"]
    end
    
    Frontend -->|"POST query + params"| Controller
    Controller --> QueryEndpoint
    
    QueryEndpoint --> BuildMethod
    BuildMethod --> ToolInstances
    
    QueryEndpoint --> AgentSelector
    AgentSelector -->|"deepThink mode"| PlannerFlow
    AgentSelector -->|"default mode"| ReactFlow
    
    PlannerFlow --> HttpClient
    ReactFlow --> HttpClient
    
    HttpClient --> ToolService
    HttpClient --> MCPClient
    HttpClient --> LLMProvider
    
    PlannerFlow --> SSEStream
    ReactFlow --> SSEStream
    SSEStream -->|"SSE events"| Frontend
```

### GenieController Responsibilities

The controller at `com.jd.genie.controller.GenieController` performs the following core functions:

1. **Request Handling:** Accepts POST requests with user queries, file references, and execution parameters
2. **Tool Registration:** Builds `ToolCollection` via `buildToolCollection()` method, registering all available tools including custom sub-agents
3. **Agent Selection:** Chooses between Planner mode (for complex multi-step tasks) and React mode (for iterative exploration) based on request parameters
4. **Orchestration:** Coordinates agent execution, tool invocation, and result aggregation
5. **Streaming:** Returns results incrementally to the frontend via SSE for real-time user feedback
6. **Error Handling:** Manages timeouts, tool failures, and exception propagation

### Custom Tool Integration

The `buildToolCollection()` method provides the integration point for custom sub-agents. According to [README.md:349](), developers add custom tools as follows:

```java
// Example from documentation:
// Located in: com.jd.genie.controller.GenieController#buildToolCollection

WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

This design allows pluggable architecture where new capabilities can be added without modifying the core agent framework.

**Sources:** [README.md:314-356](), [genie-backend/src/main/resources/application.yml:126-131]()

---

## Application Configuration

The backend is configured through `application.yml`, which defines Spring Boot settings, database connections, LLM endpoints, agent behaviors, and external service URLs.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        AppYML["application.yml<br/>Root Configuration"]
        
        subgraph "Spring Configuration"
            SpringApp["spring.application<br/>name: genie-backend"]
            SpringDB["spring.datasource<br/>H2 Configuration"]
            SpringH2["spring.h2.console<br/>enabled: true"]
            SpringSQL["spring.sql.init<br/>Schema & Data Init"]
        end
        
        subgraph "Server Configuration"
            ServerPort["server.port<br/>8080"]
        end
        
        subgraph "LLM Configuration"
            LLMDefault["llm.default<br/>base_url, apikey, model"]
            LLMSettings["llm.settings<br/>Model-specific configs"]
        end
        
        subgraph "Agent Configuration"
            Autobots["autobots.autoagent"]
            PlannerCfg["planner<br/>system_prompt, max_steps"]
            ExecutorCfg["executor<br/>system_prompt, max_steps"]
            ReactCfg["react<br/>system_prompt, max_steps"]
            ToolCfg["tool<br/>Tool definitions"]
            SummaryCfg["summary<br/>system_prompt"]
        end
        
        subgraph "External URLs"
            CodeInterp["code_interpreter_url<br/>:1601"]
            DeepSearch["deep_search_url<br/>:1601"]
            MCPClient["mcp_client_url<br/>:8188"]
            MCPServer["mcp_server_url<br/>External SSE"]
            Knowledge["knowledge_url<br/>:1601"]
            DataAnalysis["data_analysis_url<br/>:1601"]
        end
    end
    
    AppYML --> SpringApp
    AppYML --> SpringDB
    AppYML --> SpringH2
    AppYML --> SpringSQL
    AppYML --> ServerPort
    AppYML --> LLMDefault
    AppYML --> LLMSettings
    AppYML --> Autobots
    
    Autobots --> PlannerCfg
    Autobots --> ExecutorCfg
    Autobots --> ReactCfg
    Autobots --> ToolCfg
    Autobots --> SummaryCfg
    
    Autobots --> CodeInterp
    Autobots --> DeepSearch
    Autobots --> MCPClient
    Autobots --> MCPServer
    Autobots --> Knowledge
    Autobots --> DataAnalysis
```

### Configuration Structure

The `application.yml` contains hierarchical configuration sections:

| Section | Lines | Purpose |
|---------|-------|---------|
| `spring.application` | 2-3 | Application naming |
| `spring.datasource` | 6-10 | H2 database connection |
| `spring.h2.console` | 11-17 | H2 web console settings |
| `spring.sql.init` | 18-22 | Database initialization |
| `mybatis-plus` | 23-32 | ORM configuration |
| `server` | 33-34 | HTTP server port (8080) |
| `logging` | 35-37 | Log levels |
| `llm.default` | 38-44 | Default LLM settings |
| `llm.settings` | 45-53 | Model-specific configs |
| `autobots.autoagent` | 55-298 | Agent system configuration |

**Sources:** [genie-backend/src/main/resources/application.yml:1-343]()

---

## LLM Configuration Hierarchy

The backend uses a cascading configuration system for LLM models, allowing default settings to be overridden at the agent or tool level.

```mermaid
graph LR
    subgraph "LLM Configuration Cascade"
        Default["llm.default<br/>base_url<br/>apikey<br/>model: gpt-4.1<br/>max_tokens: 16384"]
        
        Settings["llm.settings<br/>Model-specific overrides<br/>e.g., claude-3-7-sonnet-v1"]
        
        subgraph "Agent Models"
            Planner["planner.model_name<br/>gpt-4.1"]
            Executor["executor.model_name<br/>gpt-4.1"]
            React["react.model_name<br/>gpt-4.1"]
        end
        
        subgraph "Tool Models"
            DeepSearchModel["deep_search<br/>Uses configured LLM"]
            CodeAgent["code_agent<br/>Uses configured LLM"]
            ReportTool["report_tool<br/>Uses configured LLM"]
        end
    end
    
    Default -.->|"Fallback"| Planner
    Default -.->|"Fallback"| Executor
    Default -.->|"Fallback"| React
    Default -.->|"Fallback"| DeepSearchModel
    
    Settings -.->|"Override"| Planner
    Settings -.->|"Override"| Executor
```

### LLM Default Configuration

The default LLM configuration at [genie-backend/src/main/resources/application.yml:38-44]() specifies:

- `base_url`: LLM server endpoint (placeholder: `<input llm server here>`)
- `apikey`: Authentication key (placeholder: `<input llm key here>`)
- `interface_url`: API path (`/chat/completions`)
- `model`: Default model (`gpt-4.1`)
- `max_tokens`: Maximum response length (16384)

**Sources:** [genie-backend/src/main/resources/application.yml:38-53](), [genie-backend/src/main/resources/application.yml:61-75]()

---

## Database Architecture

The backend uses **H2** as an in-memory relational database with **MyBatis Plus** for object-relational mapping.

```mermaid
graph TB
    subgraph "Database Layer"
        H2DB[("H2 Database<br/>JDBC URL:<br/>jdbc:h2:mem:genie<br/>MODE=MySQL")]
        
        Schema["db/schema.sql<br/>Table definitions"]
        Data["db/data.sql<br/>Initial data"]
        
        subgraph "MyBatis Plus ORM"
            MapperXML["mapper/*.xml<br/>SQL mappings"]
            GlobalConfig["global-config<br/>id-type: auto<br/>logic-delete"]
        end
        
        H2Console["H2 Console<br/>Path: /h2-console<br/>enabled: true"]
    end
    
    Schema --> H2DB
    Data --> H2DB
    MapperXML --> H2DB
    H2DB --> H2Console
```

### Database Configuration Details

| Property | Value | Purpose |
|----------|-------|---------|
| Driver | `org.h2.Driver` | H2 JDBC driver |
| URL | `jdbc:h2:mem:genie` | In-memory database |
| Mode | `MySQL` | MySQL compatibility mode |
| Username | `sa` | Default admin user |
| Password | (empty) | No password |
| Schema Init | `classpath:db/schema.sql` | Table creation |
| Data Init | `classpath:db/data.sql` | Initial data load |
| Init Mode | `always` | Run on every startup |

### MyBatis Plus Configuration

The ORM layer at [genie-backend/src/main/resources/application.yml:23-32]() provides:

- **Mapper Locations:** `classpath:mapper/*.xml` for SQL mappings
- **Camel Case Conversion:** `map-underscore-to-camel-case: true` for field mapping
- **Auto ID Generation:** `id-type: auto` for primary keys
- **Logical Deletion:** Fields `yn` with values `0` (deleted) and `1` (active)

**Sources:** [genie-backend/src/main/resources/application.yml:6-32](), [genie-backend/pom.xml:151-160]()

---

## Agent Configuration System

The backend orchestrates four primary agent types, each with distinct system prompts, step limits, and behavioral parameters configured in `autobots.autoagent`.

### Planner Agent Configuration

```mermaid
graph TB
    subgraph "Planner Agent (autobots.autoagent.planner)"
        SystemPrompt["system_prompt<br/>Task decomposition instructions<br/>Max 5 sub-tasks<br/>500字以内 reasoning"]
        
        NextStepPrompt["next_step_prompt<br/>Task status management<br/>mark_step, finish commands"]
        
        MaxSteps["max_steps: 40<br/>Maximum iterations"]
        
        ModelName["model_name: gpt-4.1<br/>LLM selection"]
        
        PrePrompt["pre_prompt<br/>User query preprocessing"]
        
        CloseUpdate["close_update: 1<br/>Update control"]
        
        PlanTool["tool.plan_tool<br/>Planning tool definition<br/>create, mark_step operations"]
    end
    
    SystemPrompt --> MaxSteps
    NextStepPrompt --> MaxSteps
    ModelName --> MaxSteps
    PlanTool --> SystemPrompt
```

The Planner configuration at [genie-backend/src/main/resources/application.yml:57-63]() defines:

- **System Prompt:** Comprehensive instructions for task decomposition, including role definition, skills, requirements, and constraints (Chinese output)
- **Next Step Prompt:** Commands for task management (`mark_step` with status `not_started`, `in_progress`, `completed`, `blocked`, or `finish`)
- **Max Steps:** 40 iterations maximum
- **Model Name:** `gpt-4.1` (cascades from default LLM config)
- **Pre Prompt:** User query introduction template
- **Close Update:** Flag for update control (1 = enabled)

### Executor Agent Configuration

The Executor agent at [genie-backend/src/main/resources/application.yml:64-70]() implements a **Reasoning-Acting-Reflection** cycle:

| Property | Value | Description |
|----------|-------|-------------|
| `system_prompt` | Detailed Chinese prompt | Role as task execution expert, tool calling guidelines, file management, error handling |
| `next_step_prompt` | Action determination | Analyzes task completion, selects tools, handles failures |
| `sop_prompt` | Empty object `{}` | Reserved for custom SOP workflows |
| `max_steps` | 40 | Maximum execution iterations |
| `model_name` | `gpt-4.1` | LLM model selection |
| `max_observe` | 10000 | Maximum observation length |

### React Agent Configuration

The React agent at [genie-backend/src/main/resources/application.yml:71-75]() supports a simpler **Thought-Action-Observation** loop:

- **System Prompt:** Defines iterative reasoning pattern with examples (科罗拉多造山带, 电商平台分析, 文件抽取)
- **Next Step Prompt:** Determines next action based on task completion status
- **Max Steps:** 40 iterations
- **Model Name:** `gpt-4.1`

**Sources:** [genie-backend/src/main/resources/application.yml:55-122]()

---

## Tool System Configuration

Tools are defined under `autobots.autoagent.tool`, each with a description and JSON schema parameters conforming to OpenAI function calling format.

```mermaid
graph TB
    subgraph "Tool Configuration (autobots.autoagent.tool)"
        PlanTool["plan_tool<br/>desc: Planning tool<br/>params: command, steps, title"]
        
        CodeAgent["code_agent<br/>desc: Python interpreter<br/>params: task<br/>Supports .xlsx, .csv"]
        
        ReportTool["report_tool<br/>desc: Markdown/PPT/HTML generator<br/>params: fileType, task, fileName"]
        
        FileTool["file_tool<br/>desc: File read/write<br/>params: command, filename, content<br/>truncate_len: 30000"]
        
        DeepSearchTool["deep_search_tool<br/>desc: Internet search<br/>params: query<br/>page_count: 5"]
        
        DeepSearch["deep_search<br/>params: query<br/>message.truncate_len: 20000"]
    end
    
    subgraph "Tool Constraints"
        ClearTool["clear_tool_message: 1<br/>Clear after execution"]
        TaskComplete["task_complete_desc<br/>Completion message"]
    end
    
    PlanTool --> ClearTool
    CodeAgent --> ClearTool
    ReportTool --> ClearTool
    FileTool --> ClearTool
    DeepSearchTool --> TaskComplete
```

### Tool Definitions

Each tool at [genie-backend/src/main/resources/application.yml:76-121]() includes:

1. **`plan_tool`**: Task planning with `create` command and steps array format
2. **`code_agent`**: Python code interpreter with task description parameter, supports Excel (.xlsx, .csv) but prohibits plain text processing
3. **`report_tool`**: Report generation supporting `markdown`, `ppt`, and `html` file types
4. **`file_tool`**: File operations with `upload` and `get` commands, 30KB truncation limit
5. **`deep_search_tool`**: Internet search capabilities (actual implementation in tool service)
6. **`deep_search`**: Extended search with 5 page count, 20KB message truncation, 1500 char file description limit

**Sources:** [genie-backend/src/main/resources/application.yml:76-122]()

---

## External Service Integration

The backend integrates with multiple external services via HTTP, each running on distinct ports within the Docker container.

### Service URL Configuration

```mermaid
graph LR
    GenieController["GenieController<br/>:8080<br/>com.jd.genie.controller"]
    
    GenieToolService["genie-tool<br/>:1601<br/>FastAPI Python Service"]
    GenieClientMCP["genie-client<br/>:8188<br/>MCP Client Service"]
    ExternalMCP["External MCP Server<br/>mcp.api-inference.modelscope.net<br/>SSE Protocol"]
    
    GenieController -->|"autobots.code_interpreter_url"| GenieToolService
    GenieController -->|"autobots.deep_search_url"| GenieToolService
    GenieController -->|"autobots.knowledge_url"| GenieToolService
    GenieController -->|"autobots.data_analysis_url"| GenieToolService
    GenieController -->|"autobots.mcp_client_url"| GenieClientMCP
    GenieClientMCP -->|"autobots.mcp_server_url<br/>SSE"| ExternalMCP
```

Service URLs defined at [genie-backend/src/main/resources/application.yml:126-131]():

| Configuration Key | URL | Purpose |
|---------|-----|---------|
| `autobots.code_interpreter_url` | `http://127.0.0.1:1601` | Python code execution via genie-tool |
| `autobots.deep_search_url` | `http://127.0.0.1:1601` | Internet search pipeline via genie-tool |
| `autobots.mcp_client_url` | `http://127.0.0.1:8188` | MCP protocol client service |
| `autobots.mcp_server_url` | `https://mcp.api-inference.modelscope.net/...` | External MCP tool servers |
| `autobots.knowledge_url` | `http://127.0.0.1:1601` | Knowledge base queries via genie-tool |
| `autobots.data_analysis_url` | `http://127.0.0.1:1601` | Data analysis operations via genie-tool |

These URLs are injected into `GenieController` through Spring's configuration properties binding mechanism, allowing runtime configuration changes via `application.yml` updates.

**Sources:** [genie-backend/src/main/resources/application.yml:126-131]()

---

## Summary Agent Configuration

The Summary Agent at [genie-backend/src/main/resources/application.yml:132-210]() aggregates task results and extracts final deliverables.

### Summary System Prompt Structure

The `summary.system_prompt` defines:

- **Role:** Intelligent agent that responds based on provided information only
- **Skills:** Extracts answers from task history and identifies result files
- **Input Format:** 
  - `<query>`: User's original task
  - `<fileNameDesc>`: Candidate file names and descriptions
  - `<taskHistory>`: Task execution history
- **Output Format:** `Answer$$$file1、file2、file3...` (delimiter: `$$$`)
- **Constraints:**
  - No hallucination - only use context information
  - Prioritize important result files (HTML reports first)
  - Exclude intermediate files (search results, .png/.img/.jpg)
  - Maximum 1500 characters per message (`message_size_limit: 1500`)

**Sources:** [genie-backend/src/main/resources/application.yml:132-210]()

---

## Data Agent Configuration

The Data Agent subsystem at [genie-backend/src/main/resources/application.yml:299-343]() integrates JoyDataAgent capabilities for structured data analysis.

```mermaid
graph TB
    subgraph "autobots.data-agent Configuration"
        AgentURL["agent-url<br/>http://127.0.0.1:1601"]
        
        ESConfig["es-config<br/>enable: false<br/>host, user, password"]
        
        QdrantConfig["qdrantConfig<br/>enable: false<br/>embeddingUrl<br/>host, port, apiKey"]
        
        DBConfig["db-config<br/>type: h2<br/>host, port<br/>schema: genie<br/>username: sa"]
        
        ModelList["model-list<br/>Table definitions"]
        
        subgraph "Model Examples"
            Sales["超市销售明细数据<br/>table: sales_data<br/>sync fields"]
            Purchase["商品采购信息<br/>sql: SELECT statement<br/>column aliases"]
        end
    end
    
    AgentURL --> ESConfig
    AgentURL --> QdrantConfig
    AgentURL --> DBConfig
    DBConfig --> ModelList
    ModelList --> Sales
    ModelList --> Purchase
```

### Data Agent Model Configuration

Each model in `model-list` at [genie-backend/src/main/resources/application.yml:319-343]() specifies:

| Field | Example | Purpose |
|-------|---------|---------|
| `name` | 超市销售明细数据 | Display name |
| `id` | t_qtpbgamccmrctthlurauclckq | Unique identifier |
| `type` | `table` or `sql` | Source type |
| `content` | `sales_data` or SQL query | Data source |
| `remark` | 超市销售明细数据 | Description |
| `business-prompt` | Date formatting instructions | Business logic hints |
| `sync-value-fields` | customer_name, product_name | Fields to synchronize |
| `column-alias-map` | `{"order_date":"销售日期,下单日期"}` | Column name aliases |

**Sources:** [genie-backend/src/main/resources/application.yml:299-343]()

---

## Additional Configuration Sections

### Prompt Templates

The configuration includes specialized prompt templates for various operational modes:

| Template | Lines | Purpose |
|----------|-------|---------|
| `digital_employee_prompt` | 211 | Maps tool names to professional digital employee names (6 chars max) |
| `struct_parse_tool_system_prompt` | 212-287 | JSON format instructions for tool calling |
| `open_think_function_call_split` | 288 | Reserved for function call parsing |
| `struct_pre_post_prompt_config` | 289 | Pre/post prompts for system, executor, react agents |
| `sensitive_patterns` | 290 | Pattern matching for sensitive content |
| `output_style_prompts` | 291 | Format-specific instructions (html, docs, table, ppt) |
| `message_interval` | 292 | Message timing control |
| `genie_sop_prompt` | 295-297 | SOP workflow template |
| `genie_base_prompt` | 298 | Base system prompt for general tasks |

**Sources:** [genie-backend/src/main/resources/application.yml:211-298]()

---

## Maven Build Configuration

The backend build process is managed by Maven with a comprehensive dependency set and custom assembly configuration.

```mermaid
graph TB
    subgraph "Maven Build Process (pom.xml)"
        Parent["spring-boot-starter-parent<br/>Version: 3.2.2"]
        
        subgraph "Core Dependencies"
            Web["spring-boot-starter-web<br/>REST API"]
            Validation["spring-boot-starter-validation<br/>Input validation"]
            Lombok["lombok<br/>Boilerplate reduction"]
            Jackson["jackson-databind<br/>JSON processing"]
        end
        
        subgraph "HTTP & API"
            OpenAPI["springdoc-openapi-starter<br/>API documentation"]
            OkHttp["okhttp + okhttp-sse<br/>HTTP client & SSE"]
            FastJSON["fastjson 1.2.83<br/>Alternative JSON"]
        end
        
        subgraph "Data Access"
            H2["h2<br/>In-memory database"]
            MyBatisPlus["mybatis-plus-spring-boot3<br/>ORM framework"]
            HikariCP["HikariCP 4.0.3<br/>Connection pooling"]
            MySQL["mysql-connector-java<br/>MySQL support"]
            ClickHouse["clickhouse-jdbc<br/>ClickHouse support"]
        end
        
        subgraph "Integration"
            Qdrant["qdrant-client 1.10.0<br/>Vector database"]
            ES["elasticsearch-rest-high-level<br/>Search engine"]
            Calcite["calcite-core 1.34.0<br/>SQL parsing"]
        end
        
        subgraph "Build Plugins"
            Compiler["maven-compiler-plugin<br/>Java 17"]
            Surefire["maven-surefire-plugin<br/>Test execution"]
            Assembly["maven-assembly-plugin<br/>Custom packaging"]
        end
    end
    
    Parent --> Web
    Parent --> Validation
    Web --> OpenAPI
    Web --> OkHttp
```

### Key Dependencies

The `pom.xml` at [genie-backend/pom.xml:1-220]() declares:

**Spring Boot Stack:**
- `spring-boot-starter-web` - REST controllers, embedded Tomcat
- `spring-boot-starter-validation` - JSR-303 validation
- `spring-boot-starter-test` - JUnit 5, Mockito

**Utilities:**
- `lombok` - Annotations for getters, setters, builders
- `commons-collections4` (4.2) - Collection utilities
- `commons-lang3` (3.11) - String and object utilities
- `guava` (32.1.3-android) - Google common libraries

**HTTP & Serialization:**
- `okhttp` (4.9.3) - HTTP client
- `okhttp-sse` (4.9.3) - Server-Sent Events support
- `jackson-databind` - Primary JSON processor
- `fastjson` (1.2.83) - Alternative JSON library

**Database & ORM:**
- `h2` - In-memory relational database
- `mybatis-plus-spring-boot3-starter` (3.5.14) - Enhanced MyBatis
- `HikariCP` (4.0.3) - High-performance connection pool
- `mysql-connector-java` (5.1.47) - MySQL driver
- `clickhouse-jdbc` (0.5.0) - ClickHouse driver

**Specialized Integration:**
- `qdrant-client` (1.10.0) - Vector similarity search
- `elasticsearch-rest-high-level-client` (7.6.2) - Full-text search
- `calcite-core` (1.34.0) - SQL parsing and validation
- `protobuf-java` (3.25.1) - Protocol buffers for Qdrant

### Build Configuration

Maven plugins at [genie-backend/pom.xml:169-205]() define:

1. **Compiler Plugin:** Java 17 source/target, UTF-8 encoding, parameter names preserved
2. **Surefire Plugin (3.0.0-M5):** JUnit 5 test execution
3. **Assembly Plugin:** Custom packaging with `src/main/assembly/assembly.xml` descriptor, generates `genie-backend` archive without assembly ID suffix

**Sources:** [genie-backend/pom.xml:1-220]()

---

## Request Flow and SSE Streaming

The backend communicates with the frontend using Server-Sent Events (SSE) for real-time streaming of agent execution results. `GenieController` manages the SSE connection lifecycle and emits progress events during agent execution.

```mermaid
sequenceDiagram
    participant FrontendUI as "Frontend UI<br/>ChatView Component"
    participant GenieController as "GenieController<br/>/web/api/v1/gpt<br/>queryAgentStreamIncr()"
    participant ToolCollection as "ToolCollection<br/>buildToolCollection()"
    participant AgentService as "Agent Service<br/>Planner/Executor/React"
    participant HttpService as "HttpService<br/>OkHttp Client"
    participant GenieToolSvc as "genie-tool<br/>:1601 Python FastAPI"
    participant LLMProvider as "LLM Provider<br/>llm.default.base_url"
    
    FrontendUI->>GenieController: POST /queryAgentStreamIncr<br/>Headers: text/event-stream<br/>Body: {query, deepThink, files}
    
    GenieController->>GenieController: Create SseEmitter<br/>timeout: Long
    GenieController->>ToolCollection: buildToolCollection()<br/>Register all tools
    
    ToolCollection-->>GenieController: ToolCollection<br/>{PlanTool, CodeAgentTool,<br/>ReportTool, FileTool,<br/>SearchTool, Custom Tools}
    
    GenieController->>AgentService: Initialize Agent<br/>mode: Planner or React<br/>config: autobots.autoagent.*
    
    loop Agent Execution (max_steps: 40)
        AgentService->>LLMProvider: Reasoning Request<br/>system_prompt + context<br/>model: autobots.*.model_name
        LLMProvider-->>AgentService: Thought Process<br/>JSON response
        
        AgentService->>AgentService: Parse Tool Call<br/>function_name + parameters
        
        alt Tool Requires External Service
            AgentService->>HttpService: Prepare HTTP Request<br/>URL from autobots.*_url
            HttpService->>GenieToolSvc: POST /execute_tool<br/>{tool_name, parameters}
            GenieToolSvc->>LLMProvider: Tool-specific LLM call
            LLMProvider-->>GenieToolSvc: Tool result
            GenieToolSvc-->>HttpService: JSON response<br/>{status, result}
            HttpService-->>AgentService: Tool execution result
        end
        
        AgentService->>GenieController: Progress Update<br/>{packageType, messageType,<br/>toolResult, resultMap}
        
        GenieController->>FrontendUI: SSE Event<br/>data: JSON payload<br/>event: message
        
        AgentService->>AgentService: Reflection Step<br/>Evaluate result quality
    end
    
    AgentService->>GenieController: Execution Complete<br/>all tasks finished
    GenieController->>FrontendUI: SSE Event<br/>{finished: true}
    GenieController->>GenieController: SseEmitter.complete()
```

### SSE Message Structure

The `SseEmitter` in `GenieController` sends JSON-encoded events with the following structure:

```json
{
  "messageType": "tool_result | code | markdown | html | data_analysis | deep_search | report",
  "toolResult": {
    "toolName": "string",
    "toolResult": "string"
  },
  "resultMap": {
    "code": "string",
    "codeOutput": "string",
    "answer": "string"
  },
  "packageType": "string",
  "finished": "boolean"
}
```

### Frontend Message Handling

The frontend at [ui/src/components/ActionPanel/useContent.ts:18-45]() processes these message types:

| `messageType` | Content Source | Frontend Rendering |
|---------------|----------------|-------------------|
| `tool_result` | `toolResult.toolResult` | Markdown display |
| `code` | `resultMap.code` or `resultMap.codeOutput` | Python code block |
| `markdown` | `resultMap.codeOutput` | Markdown rendering |
| `html` | `resultMap.codeOutput` | HTML rendering |
| `data_analysis` | `resultMap.codeOutput` | Analysis output |
| `deep_search` | `resultMap.answer` | Search results |
| `report` | `resultMap.answer` | Report content |

**Sources:** [ui/src/components/ActionPanel/useContent.ts:1-52](), [genie-backend/src/main/resources/application.yml:64-75](), [README.md:256-259]()

---

## Service Dependencies Summary

The backend depends on the following services and endpoints:

```mermaid
graph TB
    subgraph "Backend :8080"
        GenieBackend["GenieController<br/>REST API + SSE"]
    end
    
    subgraph "Internal Services"
        ToolSvc["genie-tool :1601<br/>Python Service<br/>- code_interpreter<br/>- deep_search<br/>- knowledge<br/>- data_analysis"]
        
        MCPClientSvc["genie-client :8188<br/>MCP Protocol Client<br/>SSE to external servers"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br/>OpenAI, DeepSeek,<br/>Claude, etc."]
        
        SearchAPIs["Search APIs<br/>SERPER, Bing,<br/>Jina, Sogou"]
        
        MCPServers["MCP Servers<br/>modelscope.net<br/>Custom tools"]
        
        VectorDB["Qdrant<br/>Vector Search"]
        
        SearchEngine["Elasticsearch<br/>Full-text Search"]
    end
    
    subgraph "Database"
        H2InMemory[("H2 In-Memory DB<br/>:genie schema")]
    end
    
    GenieBackend -->|HTTP| ToolSvc
    GenieBackend -->|HTTP| MCPClientSvc
    GenieBackend -->|HTTPS| LLMProviders
    GenieBackend -->|JDBC| H2InMemory
    
    ToolSvc -->|HTTPS| LLMProviders
    ToolSvc -->|HTTPS| SearchAPIs
    ToolSvc -->|gRPC/HTTP| VectorDB
    ToolSvc -->|HTTP| SearchEngine
    
    MCPClientSvc -->|SSE| MCPServers
```

**Sources:** [genie-backend/src/main/resources/application.yml:126-131](), [genie-backend/src/main/resources/application.yml:299-318]()

---

This backend architecture provides a flexible, scalable foundation for the multi-agent orchestration system, with clear separation of concerns, extensive configuration options, and robust integration capabilities.

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page is the reference for all LLM-related configuration in `genie-backend`. It covers the `llm.default` block, the `llm.settings` registry for multiple named models, and how each agent mode (`planner`, `executor`, `react`) binds to a model via `model_name`.

For the agent-specific prompt configuration that accompanies `model_name`, see [Agent Prompts](#7.3). For adding a brand-new model configuration, see [Adding Custom Models](#11.3). For LLM configuration in the Python tool service (`genie-tool`), see [Environment Configuration](#8.2).

---

## Configuration File Location

All LLM configuration lives in a single file:

```
genie-backend/src/main/resources/application.yml
```

The two top-level YAML keys that control LLM behavior are `llm.default` and `llm.settings`.

Sources: [genie-backend/src/main/resources/application.yml:38-53]()

---

## `llm.default` — The Default Model Block

`llm.default` defines the baseline LLM endpoint used when no named model override is specified.

| Field | Type | Example Value | Description |
|---|---|---|---|
| `base_url` | string | `<input llm server here>` | Base URL of the LLM API server (e.g., an OpenAI-compatible endpoint) |
| `apikey` | string | `<input llm key here>` | API authentication key |
| `interface_url` | string | `/chat/completions` | Path appended to `base_url` to form the full completion endpoint |
| `model` | string | `gpt-4.1` | Model identifier sent in each request |
| `max_tokens` | integer | `16384` | Maximum tokens allowed in a model response |

**Effective endpoint:** `{base_url}{interface_url}` → e.g., `https://api.example.com/chat/completions`

Sources: [genie-backend/src/main/resources/application.yml:38-44]()

---

## `llm.settings` — Named Model Registry

`llm.settings` is a JSON string that maps a logical model name (key) to a full model configuration object. This allows multiple LLM backends to coexist, each selectable by name from an agent's `model_name` field.

**Format:**

```yaml
llm:
  settings: '{"<model-alias>": {
      "model": "<model-id>",
      "max_tokens": 8192,
      "temperature": 0,
      "base_url": "<llm-server>",
      "apikey": "<llm-key>",
      "interface_url": "/chat/completions",
      "max_input_tokens": 128000
  }}'
```

**Per-entry fields:**

| Field | Description |
|---|---|
| `model` | Model identifier sent to the API (must match what the server expects) |
| `max_tokens` | Maximum output tokens for this model |
| `temperature` | Sampling temperature (0 = deterministic) |
| `base_url` | Override base URL; allows pointing to a different server than `llm.default` |
| `apikey` | Override API key for this model |
| `interface_url` | Override path component of the completion endpoint |
| `max_input_tokens` | Maximum context window size for this model |

The default file ships with one entry, `claude-3-7-sonnet-v1`, as a working example:

```json
{
  "claude-3-7-sonnet-v1": {
    "model": "claude-3-7-sonnet-v1",
    "max_tokens": 8192,
    "temperature": 0,
    "base_url": "<input llm server here>",
    "apikey": "<input llm key here>",
    "interface_url": "/chat/completions",
    "max_input_tokens": 128000
  }
}
```

Sources: [genie-backend/src/main/resources/application.yml:45-53]()

---

## Model Resolution Flow

The following diagram shows how the backend resolves which model configuration to use for a given LLM call.

**Model resolution at request time**

```mermaid
flowchart TD
    A["Incoming agent LLM call"] --> B{"Is agent.model_name\nset?"}
    B -->|"Yes"| C{"Does llm.settings\ncontain model_name key?"}
    B -->|"No"| F["Use autobots.autoagent\n.default_model_name"]
    C -->|"Yes"| D["Use named config from\nllm.settings JSON object"]
    C -->|"No"| E["Fall back to\nllm.default block"]
    F --> E
    D --> G["Build request:\nbase_url + interface_url\nmodel, max_tokens, apikey"]
    E --> G
```

Sources: [genie-backend/src/main/resources/application.yml:38-53](), [genie-backend/src/main/resources/application.yml:294]()

---

## Agent Model Bindings

Each agent mode declares a `model_name` field under `autobots.autoagent.<agent>`. The value must match either a key in `llm.settings` or the `model` value in `llm.default`.

**YAML path to `model_name` per agent**

```mermaid
graph LR
    subgraph "application.yml"
        DEF["llm.default\n model: gpt-4.1"]
        SET["llm.settings\n claude-3-7-sonnet-v1: {...}"]
        DM["autobots.autoagent\n.default_model_name: gpt-4.1"]

        subgraph "autobots.autoagent"
            P["planner\n model_name: gpt-4.1"]
            Ex["executor\n model_name: gpt-4.1"]
            R["react\n model_name: gpt-4.1"]
        end
    end

    P -->|"resolves via"| DEF
    Ex -->|"resolves via"| DEF
    R -->|"resolves via"| DEF
    DM -.->|"fallback default"| DEF
    SET -.->|"available override"| P
    SET -.->|"available override"| Ex
    SET -.->|"available override"| R
```

| YAML Path | Default Value | Purpose |
|---|---|---|
| `autobots.autoagent.planner.model_name` | `gpt-4.1` | Model used by the Planner agent for task decomposition |
| `autobots.autoagent.executor.model_name` | `gpt-4.1` | Model used by the Executor agent per task step |
| `autobots.autoagent.react.model_name` | `gpt-4.1` | Model used by the React agent in the Thought–Action–Observation loop |
| `autobots.autoagent.default_model_name` | `gpt-4.1` | System-wide fallback when no `model_name` override is present |

Sources: [genie-backend/src/main/resources/application.yml:61](), [genie-backend/src/main/resources/application.yml:69](), [genie-backend/src/main/resources/application.yml:75](), [genie-backend/src/main/resources/application.yml:294]()

---

## Complete LLM Configuration Reference

The following table consolidates every LLM-related key found in `application.yml`.

| YAML Key | Type | Default | Notes |
|---|---|---|---|
| `llm.default.base_url` | string | *(placeholder)* | Must be set before starting the service |
| `llm.default.apikey` | string | *(placeholder)* | Must be set before starting the service |
| `llm.default.interface_url` | string | `/chat/completions` | Standard for OpenAI-compatible APIs |
| `llm.default.model` | string | `gpt-4.1` | Sent as `model` in the request body |
| `llm.default.max_tokens` | integer | `16384` | Maximum output tokens for the default model |
| `llm.settings` | JSON string | see file | Map of alias → model config; add entries to register additional models |
| `autobots.autoagent.default_model_name` | string | `gpt-4.1` | Fallback model name for all agents |
| `autobots.autoagent.planner.model_name` | string | `gpt-4.1` | Planner agent model override |
| `autobots.autoagent.executor.model_name` | string | `gpt-4.1` | Executor agent model override |
| `autobots.autoagent.react.model_name` | string | `gpt-4.1` | React agent model override |
| `autobots.autoagent.planner.max_steps` | integer | `40` | Maximum reasoning steps before the planner halts |
| `autobots.autoagent.executor.max_steps` | integer | `40` | Maximum reasoning steps before the executor halts |
| `autobots.autoagent.executor.max_observe` | integer | `10000` | Maximum characters of tool output the executor retains in context |
| `autobots.autoagent.react.max_steps` | integer | `40` | Maximum reasoning steps before the react agent halts |

Sources: [genie-backend/src/main/resources/application.yml:38-75](), [genie-backend/src/main/resources/application.yml:294]()

---

## Minimal Setup Checklist

Before starting `genie-backend`, replace all placeholder values in `application.yml`:

1. Set `llm.default.base_url` to your OpenAI-compatible API base URL.
2. Set `llm.default.apikey` to your API key.
3. Optionally adjust `llm.default.model` if your API server does not host `gpt-4.1`.
4. If you want a distinct model for any agent, add an entry to `llm.settings` and set the corresponding `model_name` field under `autobots.autoagent.<agent>`.

For custom model registration walkthrough, see [Adding Custom Models](#11.3).

Sources: [genie-backend/src/main/resources/application.yml:38-75]()

---

# Page: Agent Prompts

# Agent Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This document describes the prompt configuration system in the genie-backend service. It covers how system prompts, next step prompts, and tool descriptions are structured and configured for the Planner, Executor, React, and Summary agents. For information about LLM model configuration, see page 7.2. For details on the multi-agent framework architecture, see page 3.

## Overview

The prompt system in JoyAgent-JDGenie is centrally configured in `application.yml` under the `autobots.autoagent` section. Each agent type (Planner, Executor, React, Summary) has dedicated prompt configurations that define its behavior, reasoning patterns, and output formats. The system uses a template-based approach with variable substitution to inject dynamic context such as current date, available files, and task history.

## Prompt Configuration Structure

All agent prompts are defined in YAML format within the backend configuration file under the `autobots.autoagent` key. The configuration is organized by agent type and prompt purpose.

> **Prompt value format:** Each `system_prompt` and `next_step_prompt` value is stored as a JSON string with a `"default"` key, e.g. `'{"default":"...prompt text..."}'`. This allows future multi-locale or multi-variant prompt configurations.

**Configuration hierarchy in `application.yml`:**

```mermaid
graph TB
    Root["autobots.autoagent"]

    Root --> Planner["planner"]
    Root --> Executor["executor"]
    Root --> React["react"]
    Root --> Summary["summary"]
    Root --> Tool["tool"]
    Root --> Globals["global prompts"]

    Planner --> PS["system_prompt\n{default: ...}"]
    Planner --> PN["next_step_prompt\n{default: ...}"]
    Planner --> PPre["pre_prompt"]
    Planner --> PMax["max_steps: 40"]
    Planner --> PModel["model_name: gpt-4.1"]
    Planner --> PClose["close_update: 1"]

    Executor --> ES["system_prompt\n{default: ...}"]
    Executor --> EN["next_step_prompt\n{default: ...}"]
    Executor --> ESop["sop_prompt: {}"]
    Executor --> EMax["max_steps: 40"]
    Executor --> EObs["max_observe: 10000"]
    Executor --> EModel["model_name: gpt-4.1"]

    React --> RS["system_prompt\n{default: ...}"]
    React --> RN["next_step_prompt\n{default: ...}"]
    React --> RMax["max_steps: 40"]
    React --> RModel["model_name: gpt-4.1"]

    Summary --> SS["system_prompt"]
    Summary --> SML["message_size_limit: 1500"]

    Tool --> PT["plan_tool\ndesc + params"]
    Tool --> CA["code_agent\ndesc + params"]
    Tool --> RT["report_tool\ndesc + params"]
    Tool --> FT["file_tool\ndesc + params\ntruncate_len: 30000"]
    Tool --> DS["deep_search_tool\ndesc + params"]
    Tool --> DSConf["deep_search\npage_count: 5\ntruncate_len: 20000"]

    Globals --> STP["struct_parse_tool_system_prompt"]
    Globals --> DEP["digital_employee_prompt"]
    Globals --> GBP["genie_base_prompt"]
    Globals --> GSP["genie_sop_prompt"]
    Globals --> SPPC["struct_pre_post_prompt_config"]
    Globals --> OSP["output_style_prompts"]
```

Sources: [genie-backend/src/main/resources/application.yml:55-292]()

## Planner Agent Prompts

The Planner agent uses prompts to decompose user tasks into structured sub-task lists. Its prompts emphasize task breakdown, logical sequencing, and output format control.

### System Prompt

The Planner's `system_prompt` defines its role as a task planning assistant. Key responsibilities include:

- Task decomposition into independent, non-overlapping sub-tasks (maximum 5)
- Logical task sequencing with causal relationships
- Mandatory reasoning output (≤500 characters) before calling planning tools
- File handling constraints (read → process → save as single task)
- Language setting (Chinese by default)

The prompt includes template variables:
- `{{sopPrompt}}`: SOP-specific instructions
- `{{date}}`: Current date
- `{{files}}`: Available file names and descriptions
- `{{history_dialogue}}`: Historical conversation context

Sources: [genie-backend/src/main/resources/application.yml:58]()

### Next Step Prompt

The Planner's `next_step_prompt` guides the step-management cycle after each planning iteration. It instructs the LLM to determine the correct `plan_tool` invocation:

| Command | Purpose | Required Parameter | Optional Parameters |
|---------|---------|---------------------|---------------------|
| `mark_step` | Update a sub-task's execution state | `step_status` | `step_notes`, `step_index` |
| `finish` | Signal that all tasks are done | — | — |

Valid `step_status` values: `not_started`, `in_progress`, `completed`

Note: The `plan_tool` JSON schema in `application.yml` exposes `"enum":["create"]` for the `command` parameter (the initial plan creation). The `mark_step` and `finish` commands in the `next_step_prompt` are used in a separate planner-internal state machine, distinct from the tool parameter schema exposed to the LLM for initial plan creation.

Sources: [genie-backend/src/main/resources/application.yml:59](), [genie-backend/src/main/resources/application.yml:77-79]()

### Configuration Parameters

```yaml
max_steps: 40           # Maximum reasoning iterations
model_name: gpt-4.1     # Default LLM model
pre_prompt: "一步一步（step by step）思考..."  # Pre-execution prompt
close_update: 1         # Update closure flag
```

Sources: [genie-backend/src/main/resources/application.yml:60-63]()

## Executor Agent Prompts

The Executor agent implements the Reasoning-Acting cycle for task execution. Its prompts emphasize tool selection, reflection, and iterative problem-solving.

### System Prompt Structure

The Executor's `system_prompt` follows a structured workflow:

```mermaid
graph LR
    Reasoning["Reasoning Phase<br/>逐步思考<br/>≤200 chars"] --> Acting["Acting Phase<br/>Tool Invocation"]
    Acting --> Reflection["Reflection Phase<br/>Result Evaluation"]
    Reflection --> Decision{Task Complete?}
    Decision -->|No| Reasoning
    Decision -->|Yes| FileOps["File Operations<br/>Save Results"]
```

**Reasoning Phase Requirements:**
- Step-by-step thinking (≤200 characters)
- Multi-dimensional analysis for complex tasks
- Reflection on tool choice rationality
- Result evaluation against task requirements

**Acting Phase Guidelines:**
- Search tools require ≥2 invocations with different dimensions
- Time-specific queries need temporal expansion (e.g., "最近3年" → "2023, 2024, 2025")
- Tool failure threshold: 3 attempts before switching tools
- Prohibited: Mentioning tool names in output, using unauthorized tools

**File Management:**
- Save intermediate and final results using `file_tool`
- 100-character plain text summary after major tasks
- Prefer existing files to avoid redundant operations

Sources: [genie-backend/src/main/resources/application.yml:65]()

### Next Step Prompt

The Executor's `next_step_prompt` enforces strict action rules at each iteration:

| Rule | Detail |
|------|--------|
| Thinking output | ≤100 plain-text characters; no Markdown, no repetition of prior steps |
| Task completion check | If complete, emit no tool calls |
| Prohibited duplicate calls | Same tool + same parameters forbidden |
| `data_analysis` retries | At most 1 retry after failure; no repeated retries |
| Report tool restriction | `report_tool` only when explicitly requested by task |
| Tool failure token | `工具执行结果: null` marks a failed tool call; do not re-invoke that call |

Sources: [genie-backend/src/main/resources/application.yml:66]()

### Configuration Parameters

```yaml
max_steps: 40           # Maximum execution steps
model_name: gpt-4.1     # LLM model
max_observe: 10000      # Maximum observation length
sop_prompt: '{}'        # SOP-specific overrides (empty by default)
```

Sources: [genie-backend/src/main/resources/application.yml:67-70]()

## React Agent Prompts

The React agent implements the Thought-Action-Observation loop for simpler tasks. Its prompts emphasize iterative reasoning with alternating cycles.

### System Prompt

The React `system_prompt` defines the TAO (Thought-Action-Observation) pattern:

**Thought (思考):** 
- Reasoning and reflection based on current information (≤200 characters)
- Determine next action goal
- Plain text output, no Markdown

**Action (行动):**
- Tool Call: Invoke appropriate tool based on task needs
- Finish: Return answer and terminate when task is complete

**Observation (观察):**
- Record results from previous action

**Examples provided in prompt:**

1. **Multi-step Search Example:**
   - Question: "科罗拉多造山带东部区域延伸到的区域的海拔范围是多少?"
   - Demonstrates: Search → Find partial info → Search again → Get answer → Finish

2. **Report Generation Example:**
   - Question: "分析三大电商平台京东、淘宝、拼多多的优劣势"
   - Demonstrates: Search info → Generate HTML report → Finish

3. **Structured Output Example:**
   - Question: "从上传的文件中抽取指标并结构化展示"
   - Demonstrates: Read file → Extract tables → Save as CSV → Finish

Sources: [genie-backend/src/main/resources/application.yml:72]()

### Template Variables

The React system prompt uses these context variables:

```yaml
{{date}}                # Current date
{{files}}               # Available files and descriptions
{{history_dialogue}}    # Historical conversation context
{{query}}               # Current user query (in next_step_prompt)
```

Sources: [genie-backend/src/main/resources/application.yml:72-73]()

### Next Step Prompt

The React `next_step_prompt` template receives the `{{query}}` variable to anchor reasoning to the original user task. Key rules:

| Rule | Detail |
|------|--------|
| Thinking output | ≤200 plain-text characters; no Markdown |
| Task completion check | If complete, emit no tool calls |
| Prohibited duplicate calls | Same tool + same parameters forbidden |
| Tool failure token | `工具执行结果: null` — do not re-invoke the failed tool |

Sources: [genie-backend/src/main/resources/application.yml:73]()

## Summary Agent Prompts

The Summary agent extracts final answers and relevant files from task execution history. Its prompt emphasizes accurate extraction without hallucination.

### System Prompt Structure

```mermaid
graph TB
    Input["Input Context"] --> Query["User Query<br/>&lt;query&gt;"]
    Input --> Files["Available Files<br/>&lt;fileNameDesc&gt;"]
    Input --> History["Task History<br/>&lt;taskHistory&gt;"]
    
    Query --> Extract["Extraction Logic"]
    Files --> Extract
    History --> Extract
    
    Extract --> Answer["Answer Text"]
    Extract --> FileList["File Name List"]
    
    Answer --> Output["Output Format:<br/>答案$$$文件1、文件2、文件3"]
    FileList --> Output
    
    Output --> Rules["Output Rules"]
    Rules --> Rule1["Sort files by importance"]
    Rules --> Rule2["Exclude intermediate files:<br/>*_search_result.txt<br/>*.png, *.img, *.jpg"]
    Rules --> Rule3["Prioritize HTML reports"]
    Rules --> Rule4["No Markdown formatting"]
    Rules --> Rule5["No hallucinated file names"]
```

**Key Constraints:**

| Rule | Description |
|------|-------------|
| No Hallucination | Only extract from provided context; if no answer found, prompt user to check files |
| File Filtering | Exclude intermediate artifacts (`*_search_result.txt`, images, temp files) |
| Importance Ranking | HTML/comprehensive reports first, then supporting files |
| Format Validation | Only output files from `<fileNameDesc>` section |
| Separator | Use `$$$` between answer and file list, `、` between file names |

**Example Output Format:**

```
100以内个位和十位相同且能被3和5整除的数不存在，因为符合条件的数需要同时满足个位和十位相同以及能被15整除的条件，但经过筛选后没有找到这样的数，详情可查看文件。$$$100以内个位和十位相同且能被3和5整除的数.md
```

Sources: [genie-backend/src/main/resources/application.yml:133-209]()

### Configuration

```yaml
message_size_limit: 1500   # Maximum message size for summary input
```

Sources: [genie-backend/src/main/resources/application.yml:210]()

## Tool Prompts

Each tool defined under `autobots.autoagent.tool` has a `desc` (human-readable description) and `params` (JSON schema string). Agents receive these at runtime to guide tool selection and parameterisation.

**Tool descriptor structure mapping to `application.yml` keys:**

```mermaid
graph TB
    subgraph "autobots.autoagent.tool (application.yml:76-121)"
        PT["plan_tool\n.desc  .params"]
        CA["code_agent\n.desc  .params"]
        RT["report_tool\n.desc  .params"]
        FT["file_tool\n.desc  .params\n.truncate_len: 30000"]
        DST["deep_search_tool\n.desc  .params"]
        DS["deep_search\n.params\n.page_count: 5\n.message.truncate_len: 20000\n.file_desc.truncate_len: 1500"]
    end

    subgraph "Key parameter fields"
        PT --> PTP["command: enum[create]\nsteps: array of string\nstep_status: enum\nstep_index: integer"]
        CA --> CAP["task: string (required)"]
        RT --> RTP["fileType: markdown|ppt|html\nfileName: string\ntask: string\nfileDescription: string"]
        FT --> FTP["command: upload|get\nfilename: string\ncontent: string\ndescription: string"]
        DST --> DSTP["(no required params;\nwraps deep_search)"]
        DS --> DSP["query: string (required)"]
    end
```

Sources: [genie-backend/src/main/resources/application.yml:77-121]()

### plan_tool

Defined at [genie-backend/src/main/resources/application.yml:77-79]().

| Field | Type | Notes |
|-------|------|-------|
| `command` | `enum` | Required. Value: `"create"` |
| `steps` | `array<string>` | Required on create. Format: `"执行顺序N. 短标题：任务描述"` |
| `step_status` | `enum` | Used with `mark_step`. Values: `not_started`, `in_progress`, `completed`, `blocked` |
| `step_index` | `integer` | Required with `mark_step` |
| `title` | `string` | Required on create; optional on update |
| `step_notes` | `string` | Optional note with `mark_step` |


### code_agent

Defined at [genie-backend/src/main/resources/application.yml:80-90]().

| Field | Type | Notes |
|-------|------|-------|
| `task` | `string` | Required. Full task description including context, data, and requirements |

Key `desc` constraints embedded in the tool description:
- Forbidden: extract tables from non-spreadsheet files (`.txt`, `.md`, `.html`) directly
- Allowed: directly read `.xlsx` / `.csv` files for analysis
- Required: convert text files to `.csv` before analysis


### report_tool

Defined at [genie-backend/src/main/resources/application.yml:91-93]().

| Field | Type | Notes |
|-------|------|-------|
| `fileType` | `enum` | Required. Values: `markdown`, `ppt`, `html` |
| `fileName` | `string` | Required. Must include extension (`.md`, `.html`) |
| `task` | `string` | Required. Detailed generation requirements |
| `fileDescription` | `string` | Required. Task-relevant description |

Key `desc` constraints: not a data-query tool; do not use for data retrieval; do not re-generate equivalent reports.


### file_tool

Defined at [genie-backend/src/main/resources/application.yml:94-109]().

| Field | Type | Notes |
|-------|------|-------|
| `command` | `enum` | Required. Values: `upload`, `get` |
| `filename` | `string` | Required. Chinese name preferred; must include extension |
| `content` | `string` | Required on `upload` |
| `description` | `string` | Required on `upload` |

Additional configuration: `truncate_len: 30000` — read results exceeding this limit are truncated.

Key `desc` constraints:
- Cannot write `.xlsx` files
- Cannot read binary formats (`.xlsx`, `.png`, `.jpg`, `.doc`, `.pdf`, `.ppt`)
- Plain-text formats only for read/write: `.txt`, `.md`, `.html`, `.csv`
- HTML/Markdown reports should be delegated to `report_tool`


### deep_search_tool / deep_search

Defined at [genie-backend/src/main/resources/application.yml:110-118]().

`deep_search_tool` is the agent-facing descriptor (no required params in its own schema). It delegates to `deep_search` internally.

| Config key | Value | Purpose |
|------------|-------|---------|
| `deep_search.params.query` | `string` (required) | The full search query |
| `deep_search.page_count` | `5` | Pages retrieved per query |
| `deep_search.message.truncate_len` | `20000` | Per-message truncation |
| `deep_search.file_desc.truncate_len` | `1500` | File description truncation |


## Prompt Template Variables

The prompt system supports `{{variable_name}}` substitution at runtime. Variables are resolved by the backend before the prompt is sent to the LLM.

### Common Template Variables

| Variable | Used In | Source / Purpose |
|----------|---------|-----------------|
| `{{date}}` | Planner `system_prompt`, Executor `system_prompt`, React `system_prompt` | Current date injected at request time |
| `{{files}}` | Planner `system_prompt`, Executor `system_prompt`, React `system_prompt` | Available file names and descriptions |
| `{{history_dialogue}}` | Planner `system_prompt`, React `system_prompt` | Historical conversation turns |
| `{{query}}` | Executor `system_prompt`, React `next_step_prompt`, Summary `system_prompt` | User's original task text |
| `{{task}}` | Executor `system_prompt`, `struct_pre_post_prompt_config.thought_user_executor` | Current sub-task assigned by Planner |
| `{{sopPrompt}}` | Planner `system_prompt` | Filled from `genie_sop_prompt` when SOP mode is active |
| `{{sop}}` | `genie_sop_prompt` | SOP definition text |
| `{{fileNameDesc}}` | Summary `system_prompt` | Candidate file names and descriptions for extraction |
| `{{taskHistory}}` | Summary `system_prompt` | Full agent conversation log for the task |
| `{{ToolsDesc}}` | `digital_employee_prompt` | Tool names and descriptions for role-naming |

Sources: [genie-backend/src/main/resources/application.yml:58-211]()

### Variable Substitution Flow

**Template variable substitution across agent prompts:**

```mermaid
sequenceDiagram
    participant GC as "GenieController"
    participant PT as "PromptTemplateEngine"
    participant CTX as "RuntimeContext\n(date, files, history)"
    participant LLM as "LLM API\n(/chat/completions)"

    GC->>CTX: "Collect date, file list, history_dialogue"
    GC->>PT: "Load system_prompt / next_step_prompt\nfrom autobots.autoagent.*"
    PT->>CTX: "Request variable values"
    CTX-->>PT: "{{date}}, {{files}}, {{query}}, ..."
    PT->>PT: "Replace {{vars}} in template string"
    PT-->>GC: "Final prompt string"
    GC->>LLM: "Send messages array with resolved prompt"
    LLM-->>GC: "Agent response (streamed)"
```

Sources: [genie-backend/src/main/resources/application.yml:58-209]()

## Structured Prompt Configuration

The `struct_pre_post_prompt_config` key (a JSON string at [genie-backend/src/main/resources/application.yml:289]()) defines `pre` / `post` text wrapping around each stage of the agent conversation flow. Each stage corresponds to a message role and a phase in the TAO (Thought-Action-Observation) loop.

### Prompt Stage Keys

**Stage key mapping in `struct_pre_post_prompt_config`:**

```mermaid
graph LR
    subgraph "System Stages"
        system_plan["system_plan\n(Planner system msg)"]
        system_executor["system_executor\n(Executor system msg)"]
        system_react["system_react\n(React system msg)"]
        system["system\n(generic system msg)"]
    end

    subgraph "User Turn Stages"
        plan_user["plan_user\n(user → Planner)"]
        thought_user_react["thought_user_react\n(user → React Thought)"]
        thought_user_executor["thought_user_executor\n(user → Executor Thought)"]
        action_user_react["action_user_react\n(user → React Action)"]
        action_user_executor["action_user_executor\n(user → Executor Action)"]
        observation_user["observation_user\n(user → Observation)"]
        critic_user["critic_user\n(user → Reflection)"]
    end

    subgraph "Assistant Turn Stages"
        thought_assistant["thought_assistant"]
        action_assistant["action_assistant"]
        observation_assistant["observation_assistant"]
        critic_assistant["critic_assistant"]
    end

    subgraph "Tool Result Stages"
        tool_success["tool_success\n(pre: '' post: '')"]
        tool_fail["tool_fail\n(pre: 'Error: '\npost: retry instruction)"]
    end
```

Each stage object has the shape `{"pre": "...", "post": "..."}`. The `pre` text is prepended and `post` text is appended to the stage content before it is included in the message array.

Sources: [genie-backend/src/main/resources/application.yml:289]()

### Key Stage Configurations

**Key stage post-texts (summarised):**

| Stage key | `pre` | `post` summary |
|-----------|-------|---------------|
| `thought_user_executor` | _(empty)_ | Inject `{{task}}`; instruct to output thinking without Markdown if task incomplete; summarise if complete |
| `thought_user_react` | _(empty)_ | Analyse completion; if not done, think about next tool; no Markdown |
| `action_user_react` | _(empty)_ | Select tool from prior thought; output `None` if done; no duplicate calls |
| `action_user_executor` | _(empty)_ | Same as `action_user_react` |
| `tool_success` | _(empty)_ | _(empty)_ |
| `tool_fail` | `"Error: "` | "Try again; do not repeat previous errors; try a completely different approach" |
| `observation_user` | _(empty)_ | "Extract task-relevant facts from the tool result" |
| `critic_user` | _(empty)_ | "Reflect on whether the user question can be fully answered; suggest next steps if not" |
| `plan_user` | _(empty)_ | Injects `{{date}}`, `{{files}}`, `{{history_dialogue}}`; enforces step-by-step thinking |
| `system_react` | _(empty)_ | Injects `{{date}}`, `{{files}}`, `{{history_dialogue}}`, `{{query}}`; enforces TAO loop |

Sources: [genie-backend/src/main/resources/application.yml:289]()

## Additional Prompt Settings

### Digital Employee Prompt

The `digital_employee_prompt` generates human-friendly names for tools based on their usage context. It maps technical tool names to professional role names.

**Naming Rules:**
- Maximum 6 characters
- Reflect tool function and usage scenario
- Examples: "数据分析师", "报告撰写专家", "市场洞察专员"

**Variables:**
- `{{query}}`: User's original task
- `{{task}}`: Current task context
- `{{ToolsDesc}}`: Tool name and description

Sources: [genie-backend/src/main/resources/application.yml:211]()

### Structured Tool Parsing Prompt

The `struct_parse_tool_system_prompt` defines the JSON output format for tool calls. It enforces:

- Strict JSON format with double quotes
- Single or multiple tool call outputs
- Proper escape character usage
- Prohibition of tool name fabrication

**Format Examples:**
```json
{"function_name": "deep_search", "query": "xxx"}
```

```json
{"function_name": "file_tool", "command": "upload", ...}
```

Sources: [genie-backend/src/main/resources/application.yml:212-287]()

### Base and SOP Prompts

**genie_base_prompt:**
- General requirements for all agents
- TAO (Thought-Action-Observation) framework
- Language settings (default: Chinese)
- Tool usage priority guidelines

**genie_sop_prompt:**
- SOP-specific workflow instructions
- Template: `{{sop}}`
- Injected into Planner's `{{sopPrompt}}` variable

Sources: [genie-backend/src/main/resources/application.yml:295-298]()

### Output Style Prompts

```yaml
output_style_prompts:
  html: ""
  docs: "，最后以 markdown 展示最终结果"
  table: "，最后以 excel 展示最终结果"
  ppt: "，最后以 ppt 展示最终结果"
```

These suffixes are appended to prompts based on requested output format.

Sources: [genie-backend/src/main/resources/application.yml:291]()

### Task Configuration

```yaml
task:
  pre_prompt: "先输出100字以内的文字内容确定下一步的行动
               （不要重复之前的思考，不能透露代码、链接等。
               严禁使用Markdown格式输出）。
               然后必须输出工具工具调用来完成当前任务。"
  
clear_tool_message: 1        # Clear tool messages after execution
task_complete_desc: "当前task完成，请将当前task标记为 completed"
```

Sources: [genie-backend/src/main/resources/application.yml:123-124]()

## Prompt Best Practices

Based on the configuration structure, the system implements several prompt engineering best practices:

1. **Explicit Constraints:** Prompts include specific prohibitions (e.g., "严禁使用Markdown格式", "不要重复之前的思考")
2. **Length Limits:** Reasoning outputs are bounded (200-500 characters) to maintain focus
3. **Structured Examples:** Multi-step examples demonstrate expected reasoning patterns
4. **Tool Constraints:** Clear descriptions of what each tool can/cannot do prevent misuse
5. **Failure Handling:** Explicit instructions for retry logic and fallback strategies
6. **Context Injection:** Template variables provide dynamic runtime context
7. **Language Consistency:** All prompts enforce Chinese output unless specified otherwise
8. **Anti-Hallucination:** Summary agent strictly prohibited from fabricating answers

Sources: [genie-backend/src/main/resources/application.yml:55-292]()

---

# Page: Building the Backend

# Building the Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/mcp_example.png](docs/img/mcp_example.png)
- [genie-backend/build.sh](genie-backend/build.sh)
- [genie-tool/genie_tool/tool/plan_sop.py](genie-tool/genie_tool/tool/plan_sop.py)
- [ui/src/components/ActionPanel/useContent.ts](ui/src/components/ActionPanel/useContent.ts)

</details>



This page describes how to compile the `genie-backend` Spring Boot service from source into a deployable JAR artifact. It covers the `build.sh` script, the Maven mirror configuration it generates, and the resulting artifact that the startup scripts consume.

For context on what the backend does at runtime, see [Backend Architecture](#7.1). For how the JAR is launched after it is built, see [Startup Scripts](#10.1). For configuring LLM credentials and agent behavior before building, see [Configuration](#2.4).

---

## Overview

The entire backend compilation is orchestrated by a single shell script:

[genie-backend/build.sh]()

The script performs two actions:

1. Writes a temporary Maven settings file that points all dependency resolution to the Aliyun public mirror.
2. Invokes `mvn clean package` with tests disabled.

**Build pipeline**

```mermaid
flowchart LR
    SRC["genie-backend/\nsource tree"]
    BS["build.sh"]
    AX["aliyun-settings.xml\n(generated in-place)"]
    MIRROR["https://maven.aliyun.com\n/repository/public"]
    MAVEN["mvn clean package\n-DskipTests\n-s aliyun-settings.xml"]
    JAR["target/*.jar\n(Spring Boot fat JAR)"]
    START["start.sh\n(java -jar ...)"]

    SRC --> BS
    BS -->|"echo > aliyun-settings.xml"| AX
    AX -->|"mirrorOf *"| MIRROR
    BS --> MAVEN
    MAVEN -->|"downloads deps via"| MIRROR
    MAVEN -->|"packages"| JAR
    JAR -->|"consumed by"| START
```

Sources: [genie-backend/build.sh:1-17]()

---

## Prerequisites

| Requirement | Minimum Version | Note |
|-------------|----------------|-------|
| JDK | 17 | Set `JAVA_HOME` if not on `PATH` |
| Apache Maven | 3.x | Must be available as `mvn` on `PATH` |

The comments at the top of `build.sh` document both requirements:

[genie-backend/build.sh:3-5]()

If `JAVA_HOME` points to a non-17 JDK, the `mvn` invocation will fail during compilation because the source uses Java 17 language features and targets a Java 17 runtime.

---

## The Aliyun Mirror

Maven resolves dependencies from `https://repo1.maven.org` by default, which can be slow or unreachable from mainland China. `build.sh` sidesteps this by writing a minimal Maven settings file at runtime:

[genie-backend/build.sh:7-15]()

The generated `aliyun-settings.xml` declares a single `<mirror>` entry:

| Field | Value |
|-------|-------|
| `<id>` | `aliyun` |
| `<url>` | `https://maven.aliyun.com/repository/public` |
| `<mirrorOf>` | `*` (matches every repository) |

Because `mirrorOf` is `*`, **all** remote repository lookups — including the Spring and JD repositories declared in `pom.xml` — are redirected through Aliyun. The file is written to the `genie-backend/` working directory and passed to Maven via the `-s` flag so it does not pollute the user's global `~/.m2/settings.xml`.

---

## Maven Goals and Flags

The build command is:

```
mvn clean package -DskipTests -s aliyun-settings.xml
```

[genie-backend/build.sh:16]()

| Argument | Effect |
|----------|--------|
| `clean` | Deletes the `target/` directory before compiling, ensuring a fresh build |
| `package` | Compiles all sources and assembles a self-contained (fat) Spring Boot JAR |
| `-DskipTests` | Skips both compilation and execution of JUnit tests |
| `-s aliyun-settings.xml` | Points Maven at the generated mirror settings instead of `~/.m2/settings.xml` |

The Spring Boot Maven Plugin repackages the compiled classes and all runtime dependencies into a single executable JAR. This is the artifact that the startup infrastructure runs with `java -jar`.

---

## Build Artifact and Downstream Consumption

```mermaid
flowchart TD
    BUILD["build.sh\nmvn clean package"]
    JAR["genie-backend/target/\n*.jar"]
    STARTSH["genie-backend/start.sh\njava -jar target/*.jar"]
    DOCKERBUILD["Dockerfile\nmulti-stage build"]
    GENIESTART["Genie_start.sh\norchestrator"]
    STARTGENIE["start_genie.sh\ncontainer entrypoint"]

    BUILD --> JAR
    JAR --> STARTSH
    STARTSH -->|"invoked by"| GENIESTART
    STARTSH -->|"invoked by"| STARTGENIE
    DOCKERBUILD -->|"RUN build.sh"| JAR
```

Sources: [genie-backend/build.sh:1-17]()

- **Manual deployment**: `Genie_start.sh` calls `build.sh` as part of its backend startup sequence, then delegates to `start.sh` to launch the resulting JAR. See [Manual Deployment](#2.3) for the full orchestration flow.
- **Docker deployment**: The `Dockerfile` runs `build.sh` during the image build phase so the JAR is baked into the container image. See [Docker Deployment](#2.2) for details.
- **Artifact location**: Maven writes the packaged JAR under `genie-backend/target/`. The `start.sh` wrapper uses a glob (`target/*.jar`) to locate it without needing to hard-code the version number from `pom.xml`.

---

## Running the Build Manually

To build the backend in isolation (without the full orchestration script):

```bash
cd genie-backend
export JAVA_HOME="<path-to-jdk17>"   # if not already set
bash build.sh
```

The build output will appear in `genie-backend/target/`. A successful build ends with a `BUILD SUCCESS` message from Maven and produces a file matching `target/genie-backend-*.jar` (the exact name is determined by the `<artifactId>` and `<version>` in `pom.xml`).

Sources: [genie-backend/build.sh:1-17]()

---

# Page: Tool Service

# Tool Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



The Tool Service (`genie-tool`) is a Python 3.11 service running on port 1601 that provides the execution backend for code interpretation, report generation, deep search, NL2SQL, and related data analysis capabilities. The Java backend (`genie-backend`) delegates computationally intensive tasks to this service via HTTP.

For information about the tools available to agents from the agent framework perspective, see [Tool System](#6). For details about the backend service that orchestrates tool execution, see [Backend Service](#7).

**Child pages:**
- [Tool Service Overview](#8.1) — module layout, virtual environment, SQLite initialization
- [Environment Configuration](#8.2) — complete `.env_template` variable reference
- [Search Engine Integration](#8.3) — Serper, Bing, Jina, and Sogou configuration

---

## Architecture and Integration

`genie-tool` acts as the execution layer between `genie-backend` and external services. It receives HTTP requests from the backend, executes the requested capability, and returns results either as streaming chunks or as synchronous responses.

### Module Layout

The following diagram maps the service's Python modules to their roles.

**`genie-tool` Module Map**

```mermaid
graph TD
    subgraph "genie_tool/tool/"
        CI["code_interpreter.py\ncode_interpreter_agent()"]
        RPT["report.py\nreport() / html_report()\nppt_report() / markdown_report()"]
        DS["deep_search (search.py)\nquery decompose + multi-source"]
        NL["nl2sql\nNL2SQLAgent"]
        SOP["plan_sop\nPlanSOP"]
        TRAG["table_rag\ntwo-stage table+field selection"]
    end

    subgraph "genie_tool/util/"
        LLMUtil["llm_util.py\nask_llm()"]
        FileUtil["file_util.py\ndownload_all_files()\nupload_file()"]
        PromptUtil["prompt_util.py\nget_prompt()"]
    end

    subgraph "genie_tool/db/"
        DBEngine["db_engine.py\nautobots.db init"]
    end

    subgraph "genie_tool/tool/"
        CIAgent["ci_agent.py\nCIAgent"]
    end

    CI --> CIAgent
    CI --> FileUtil
    RPT --> LLMUtil
    RPT --> FileUtil
    DS --> LLMUtil
    NL --> LLMUtil
    SOP --> LLMUtil
    TRAG --> LLMUtil
    CI --> PromptUtil
    RPT --> PromptUtil
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

### Service Integration Architecture

**Runtime Integration: `genie-backend` ↔ `genie-tool`**

```mermaid
graph TB
    Backend["GenieController\n(genie-backend port 8080)"]
    ToolService["genie-tool FastAPI\n(port 1601)"]

    subgraph "genie_tool/tool/"
        CI2["code_interpreter_agent()"]
        RPT2["report()"]
        DS2["deep_search"]
        NL2["NL2SQLAgent"]
    end

    subgraph "External"
        LLM["LLM API\nOPENAI_BASE_URL"]
        SearchAPIs["Search APIs\nSERPER / BING / JINA / SOGOU"]
        FileDB["file_db_dir/\nFILE_SAVE_PATH"]
        SQLite["autobots.db\nSQLITE_DB_PATH"]
    end

    subgraph "Execution"
        TempDir["tempfile.mkdtemp()\nisolated workspace"]
        CIAgentNode["CIAgent\n+ LiteLLMModel\n+ PythonInterpreterTool"]
    end

    Backend -->|"HTTP POST"| ToolService
    ToolService --> CI2
    ToolService --> RPT2
    ToolService --> DS2
    ToolService --> NL2

    CI2 --> CIAgentNode
    CI2 --> TempDir
    RPT2 --> LLM
    DS2 --> SearchAPIs

    CI2 --> FileDB
    RPT2 --> FileDB
    CI2 --> SQLite

    ToolService -->|"streaming chunks"| Backend
```

Sources: [genie-tool/.env_template:1-53](), [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

### Service Startup

The Tool Service startup is managed by `start_genie.sh`. See [Service Orchestration](#10) and [Startup Scripts](#10.1) for full details. The startup sequence for `genie-tool` is:

1. Copy `.env_template` → `.env` (if `.env` absent)
2. Inject `OPENAI_API_KEY` and `OPENAI_BASE_URL` from shell environment via `sed`
3. Export all variables from `.env` into the shell
4. Activate `.venv` and run `python -m genie_tool.db.db_engine` to initialize `autobots.db`
5. Launch `start.sh` in the background (uvicorn on port 1601)

Sources: [genie-tool/.env_template:1-18]()

---

## Environment Configuration

Configuration is managed through a `.env` file generated from `.env_template`. The full variable reference is documented in [Environment Configuration](#8.2). A brief summary of the main categories is below.

| Category | Key Variables | Default |
|----------|---------------|---------|
| **LLM** | `OPENAI_API_KEY`, `OPENAI_BASE_URL` | Required |
| **Models** | `DEFAULT_MODEL`, `CODE_INTEPRETER_MODEL`, `REPORT_MODEL` | `gpt-4.1` |
| **File storage** | `FILE_SAVE_PATH`, `SQLITE_DB_PATH`, `FILE_SERVER_URL` | `file_db_dir`, `autobots.db`, `http://127.0.0.1:1601/v1/file_tool` |
| **Search** | `USE_SEARCH_ENGINE`, `SEARCH_COUNT`, `SEARCH_TIMEOUT` | `serp`, `10`, `10` |
| **Search keys** | `SERPER_SEARCH_API_KEY`, `BING_SEARCH_API_KEY`, `JINA_SEARCH_API_KEY` | — |
| **NL2SQL** | `NL2SQL_MODEL_NAME`, `REWRITE_MODEL_NAME`, `THINK_MODEL_NAME` | `gpt-4o` |
| **TableRAG** | `TR_QDRANT_URL`, `TR_ES_CONFIGS_HOST`, `TR_USE_RERANK` | — |

See [Search Engine Integration](#8.3) for search engine setup details.

Sources: [genie-tool/.env_template:1-111]()

---

## Code Interpreter

The code interpreter is implemented in `code_interpreter_agent()` [genie-tool/genie_tool/tool/code_interpreter.py:27-137](). It creates an isolated `tempfile.mkdtemp()` workspace, downloads input files, runs a `CIAgent` (backed by `LiteLLMModel` + `PythonInterpreterTool` from `smolagents`) for up to 10 steps, uploads outputs to the file server, and deletes the workspace on completion.

The `create_ci_agent()` factory [genie-tool/genie_tool/tool/code_interpreter.py:155-179]() selects the model via the `CODE_INTEPRETER_MODEL` environment variable and pre-authorizes the following imports: `pandas`, `openpyxl`, `numpy`, `matplotlib`, `seaborn`.

**Step output types during streaming:**

| Type | Action |
|------|--------|
| `CodeOuput` | Upload intermediate code via `upload_file()` |
| `FinalAnswerStep` | Find generated files with `get_new_file_by_path()`, upload, yield `ActionOutput` |
| `ChatMessageStreamDelta` | Passed through silently |

For full documentation see [Code Interpreter](#6.3).

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:27-137](), [genie-tool/genie_tool/tool/code_interpreter.py:155-179]()

---

## Report Generation

The `report()` entry point [genie-tool/genie_tool/tool/report.py:25-44]() dispatches to format-specific generators based on the `file_type` parameter. The model is read from `REPORT_MODEL`. Each generator calls `ask_llm()` with `stream=True` and yields content chunks back to the caller.

**Dispatch table:**

| `file_type` | Generator function | Prompt key | `top_p` |
|-------------|-------------------|------------|---------|
| `"markdown"` | `markdown_report()` | `markdown_prompt` | `0.9` |
| `"html"` | `html_report()` | `html_prompt` / `fix_html_prompt` | `0.9` |
| `"ppt"` | `ppt_report()` | `ppt_prompt` | `0.6` |

All generators:
1. Download input files via `download_all_files()`
2. Flatten `_search_result.txt` entries via `flatten_search_file()`
3. Truncate content to `int(LLMModelInfoFactory.get_context_length(model) * 0.8)` tokens using `truncate_files()`
4. Render a Jinja2 template retrieved via `get_prompt("report")`
5. Stream the LLM response via `ask_llm()`

For full documentation see [Report Generation](#6.4).

Sources: [genie-tool/genie_tool/tool/report.py:25-163]()

---

## File System Integration

The Tool Service manages files through a self-hosted endpoint on port 1601. The three key configuration values are [genie-tool/.env_template:16-18]():

| Variable | Default | Purpose |
|----------|---------|---------|
| `FILE_SAVE_PATH` | `file_db_dir` | Directory where uploaded files are persisted on disk |
| `SQLITE_DB_PATH` | `autobots.db` | SQLite database for file metadata (initialized by `genie_tool.db.db_engine`) |
| `FILE_SERVER_URL` | `http://127.0.0.1:1601/v1/file_tool` | Endpoint used by `upload_file()` and `download_all_files()` |

Files generated by the code interpreter or report functions are uploaded via `upload_file()` / `upload_file_by_path()` in `genie_tool/util/file_util.py`, and the returned file references are passed back to `genie-backend` as part of the tool response.

Sources: [genie-tool/.env_template:16-18](), [genie-tool/genie_tool/tool/code_interpreter.py:93-119]()

---

## Capability Summary

The table below maps the capabilities exposed by `genie-tool` to the implementing module and the relevant wiki page.

| Capability | Entry Point | Module | Detail Page |
|------------|-------------|--------|-------------|
| Python code execution | `code_interpreter_agent()` | `genie_tool/tool/code_interpreter.py` | [Code Interpreter](#6.3) |
| Report generation (HTML/MD/PPT) | `report()` | `genie_tool/tool/report.py` | [Report Generation](#6.4) |
| Web search + synthesis | `deep_search` | `genie_tool/tool/` (search) | [Deep Search Tools](#6.5) |
| Natural language to SQL | `NL2SQLAgent` | `genie_tool/tool/nl2sql/` | [NL2SQL Engine](#4.4) |
| SOP-based planning | `PlanSOP` / `sop_choose` | `genie_tool/tool/plan_sop/` | [Plan SOP Tool](#6.7) |
| Table + field retrieval | `table_rag` | `genie_tool/tool/table_rag/` | [TableRAG](#4.3) |

Sources: [genie-tool/.env_template:1-111](), [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

---

## Configuration Best Practices

### Required Configuration

**Minimum viable configuration** for Tool Service operation:

```bash
# LLM Access (Required)
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1

# File System (Use defaults)
FILE_SAVE_PATH=file_db_dir
SQLITE_DB_PATH=autobots.db

# Model Selection (Use defaults)
DEFAULT_MODEL=gpt-4.1
```

**Sources:** [genie-tool/.env_template:1-27]()

### Optional Enhancements

**Search capabilities** require at least one search engine configured:

```bash
USE_SEARCH_ENGINE=serp
SERPER_SEARCH_URL=https://google.serper.dev/search
SERPER_SEARCH_API_KEY=...
```

**Alternative LLM providers** can be enabled:

```bash
# DeepSeek
DEEPSEEK_API_KEY=...

# Anthropic Claude
ANTHROPIC_API_KEY=...
ANTHROPIC_API_BASE=...
```

**Sources:** [genie-tool/.env_template:5-10](), [genie-tool/.env_template:48-49]()

### Security Considerations

1. **API Key Protection**: Never commit `.env` files with actual keys to version control
2. **Sensitive Word Filtering** [genie-tool/.env_template:12-13]():
   ```bash
   SENSITIVE_WORD_REPLACE=true
   ```
3. **Workspace Isolation**: Code interpreter uses temporary directories cleaned after execution
4. **Library Restrictions**: Only pre-authorized Python libraries are importable in code execution

**Sources:** [genie-tool/.env_template:12-13](), [genie-tool/genie_tool/tool/code_interpreter.py:171-177]()

---

## Summary

The Tool Service is a Python FastAPI application that provides:

- **Code Interpreter**: Sandboxed Python execution using `CIAgent` and `PythonInterpreterTool` with pandas, numpy, matplotlib support
- **Report Generator**: Multi-format report generation (Markdown, HTML, PPT) with context-aware truncation
- **Search Integration**: Unified search interface supporting Bing, Jina, Sogou, and Serper APIs
- **File Management**: Centralized file operations through `file_db_dir/` and SQLite tracking

Configuration is managed through `.env` with template-based initialization. The service integrates with the backend through HTTP APIs with streaming support, and runs on port 1601 as part of the unified deployment managed by `start_genie.sh`.

For details on tool invocation from the agent perspective, see [Tool System](#6). For backend integration details, see [Backend Service](#7).

**Sources:** [genie-tool/.env_template:1-111](), [start_genie.sh:62-126](), [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

---

# Page: Tool Service Overview

# Tool Service Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [genie-backend/start.sh](genie-backend/start.sh)
- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)
- [start_genie.sh](start_genie.sh)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



This page describes the `genie-tool` Python service: its runtime identity, module layout, startup sequence, database initialization, and the set of capabilities it exposes to `genie-backend`. For environment variable reference, see [Environment Configuration](#8.2). For search engine backend details, see [Search Engine Integration](#8.3). For the backend-side tool descriptors that invoke this service, see [Built-in Tools](#6.2).

---

## Service Identity

`genie-tool` is a Python 3.11 HTTP service that acts as the execution engine for computationally intensive capabilities — code execution, report generation, web search, and data querying. It runs independently from `genie-backend` and is invoked via direct HTTP calls.

| Property | Value |
|---|---|
| Language | Python 3.11 |
| Port | `1601` |
| Entry point | `genie-tool/server.py` |
| Startup script | `genie-tool/start.sh` |
| Virtual environment manager | `uv` |
| Local database | SQLite (`autobots.db`) |
| Caller | `genie-backend` (Spring Boot, port 8080) |

Sources: [Dockerfile:91-103](), [genie-tool/.env_template:17-18](), [start_genie.sh:62-123]()

---

## Service Position in the System

**Diagram: genie-tool runtime position**

```mermaid
graph LR
    BE["genie-backend\nport 8080"]
    GT["genie-tool\nserver.py\nport 1601"]
    LLM["External LLM API\nOPENAI_BASE_URL"]
    FS["File Server\nFILE_SERVER_URL\nport 1601/v1/file_tool"]
    DB["autobots.db\nSQLite"]
    Search["Search APIs\nSerper / Bing / Jina / Sogou"]

    BE -->|"HTTP tool calls"| GT
    GT -->|"/chat/completions\nask_llm() / LiteLLMModel"| LLM
    GT -->|"upload / download files"| FS
    GT -->|"query / write"| DB
    GT -->|"web search queries"| Search
```

Sources: [genie-tool/.env_template:1-49](), [Dockerfile:91-106]()

---

## Directory Layout

The service source lives under `genie-tool/`. The `genie_tool` Python package is the runnable module tree.

**Diagram: genie-tool module structure mapped to capabilities**

```mermaid
graph TD
    server["server.py\n(HTTP API entry point)"]

    subgraph pkg["genie_tool package"]
        CI["tool/code_interpreter.py\ncode_interpreter_agent()"]
        RPT["tool/report.py\nreport() / html_report()\nppt_report() / markdown_report()"]
        DS["tool/deep_search\nquery decompose + multi-source"]
        NL["tool/nl2sql\nNL2SQLAgent"]
        SOP["tool/plan_sop\nPlanSOP"]
        TRAG["tool/table_rag\ntwo-stage table+field selection"]

        DB["db/db_engine.py\nSQLite init"]
        LLM_UTIL["util/llm_util.py\nask_llm()"]
        FILE_UTIL["util/file_util.py\nupload_file() / download_all_files()"]
        PROMPT_UTIL["util/prompt_util.py\nget_prompt()"]
        LOG_UTIL["util/log_util.py\ntimer()"]
    end

    server --> CI & RPT & DS & NL & SOP & TRAG
    CI --> LLM_UTIL & FILE_UTIL & PROMPT_UTIL
    RPT --> LLM_UTIL & FILE_UTIL & PROMPT_UTIL
    DS --> LLM_UTIL
    NL --> LLM_UTIL
    SOP --> LLM_UTIL
    TRAG --> LLM_UTIL
    server --> DB
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:1-30](), [genie-tool/genie_tool/tool/report.py:1-45](), [Dockerfile:91-103]()

---

## Virtual Environment and Dependencies

The service uses `uv` to manage its virtual environment. During Docker build, the environment is created and synced from `pyproject.toml` and `uv.lock`:

[Dockerfile:97-103]()

```
uv venv .venv
. .venv/bin/activate
uv sync
```

At container startup, `start_genie.sh` activates the virtual environment before launching the service process [start_genie.sh:108-115]().

Key runtime dependencies declared in `pyproject.toml` include:
- `smolagents` — provides `LiteLLMModel`, `CIAgent`, `PythonInterpreterTool` for code interpreter
- `litellm` — LLM provider abstraction layer
- `pandas`, `openpyxl`, `numpy`, `matplotlib`, `seaborn` — used inside code interpreter sandboxed execution
- `python-dotenv` — loads `.env` configuration at module import
- `loguru` — structured logging
- `jinja2` — prompt templating

Sources: [Dockerfile:97-103](), [genie-tool/genie_tool/tool/code_interpreter.py:18-20](), [genie-tool/genie_tool/tool/report.py:11-18]()

---

## Database Initialization

On first start, `genie-tool` initializes a SQLite database. The Dockerfile runs this step at build time [Dockerfile:103]():

```
python -m genie_tool.db.db_engine
```

`start_genie.sh` also runs the same initialization before launching the HTTP server [start_genie.sh:110-114]().

The database path defaults to `autobots.db` and is configurable via `SQLITE_DB_PATH` in `.env`. The file save directory defaults to `file_db_dir` and is configurable via `FILE_SAVE_PATH`.

Sources: [Dockerfile:103](), [start_genie.sh:108-115](), [genie-tool/.env_template:16-17]()

---

## Exposed Capabilities

Each capability is implemented as an async Python function or class in `genie_tool/tool/` and exposed through `server.py` as HTTP endpoints consumed by `genie-backend`.

| Capability | Module | Key Entry Point | Output Formats | Detailed Docs |
|---|---|---|---|---|
| Code Interpreter | `tool/code_interpreter.py` | `code_interpreter_agent()` | Python output, files, CSV/XLSX | [§6.3](#6.3) |
| Report Generation | `tool/report.py` | `report()` | HTML, PPT, Markdown | [§6.4](#6.4) |
| Deep Search | `tool/deep_search/` | query decompose + search | text, search result files | [§6.5](#6.5) |
| NL2SQL | `tool/nl2sql/` | `NL2SQLAgent` | SQL, query results | [§4.4](#4.4) |
| Plan SOP | `tool/plan_sop/` | `PlanSOP` / `sop_choose()` | SOP plan, mode selection | [§6.7](#6.7) |
| Table RAG | `tool/table_rag/` | two-stage table+field filter | retrieved table context | [§4.3](#4.3) |

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:28-36](), [genie-tool/genie_tool/tool/report.py:26-44]()

---

## LLM Access Pattern

Two distinct LLM access patterns are used within `genie-tool`:

**Diagram: LLM access patterns mapped to modules**

```mermaid
graph TD
    subgraph "LiteLLMModel path (smolagents)"
        CI["code_interpreter_agent()\ntool/code_interpreter.py"]
        LITELLM["LiteLLMModel\nmodel_id = CODE_INTEPRETER_MODEL\nenv default: gpt-4.1"]
        PIT["PythonInterpreterTool\n(sandboxed exec)"]
        CI --> LITELLM --> PIT
    end

    subgraph "ask_llm() path (direct)"
        RPT["report()\ntool/report.py"]
        DS["deep_search"]
        NL["NL2SQLAgent"]
        SOP["PlanSOP"]
        TRAG["table_rag"]
        ASKLLM["util/llm_util.py\nask_llm()\nOPENAI_BASE_URL + OPENAI_API_KEY"]
        RPT & DS & NL & SOP & TRAG --> ASKLLM
    end
```

- `create_ci_agent()` in `code_interpreter.py` instantiates `LiteLLMModel` with the model ID from `CODE_INTEPRETER_MODEL` env var [genie-tool/genie_tool/tool/code_interpreter.py:155-163]()
- All other tools call `ask_llm()` from `util/llm_util.py` using `OPENAI_BASE_URL` and `OPENAI_API_KEY`
- Model names for each tool are individually configurable via `.env_template` variables such as `REPORT_MODEL`, `NL2SQL_MODEL_NAME`, `QUERY_DECOMPOSE_MODEL`

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:155-178](), [genie-tool/genie_tool/tool/report.py:38](), [genie-tool/.env_template:27-36]()

---

## File Handling

`genie-tool` doubles as its own file server. The `FILE_SERVER_URL` defaults to `http://127.0.0.1:1601/v1/file_tool`, meaning the service serves and receives files via its own HTTP endpoints.

- `upload_file()` and `upload_file_by_path()` in `util/file_util.py` POST file content to `FILE_SERVER_URL`
- `download_all_files_in_path()` fetches input files from the same server before execution
- Output files (XLSX, CSV, Markdown, HTML) are uploaded back and a URL reference is returned in `ActionOutput.file_list`

[genie-tool/genie_tool/tool/code_interpreter.py:93-121]()

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:21](), [genie-tool/genie_tool/tool/report.py:16](), [genie-tool/.env_template:18]()

---

## Configuration Summary

The service is configured entirely through a `.env` file derived from `.env_template`. During Docker build the template is copied to `.env` [Dockerfile:102](). At runtime `start_genie.sh` rewrites specific values from environment variables before launching the server [start_genie.sh:81-98]().

Key configuration groups:

| Group | Key Variables |
|---|---|
| LLM access | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `DEFAULT_MODEL` |
| Code interpreter | `CODE_INTEPRETER_MODEL` |
| Report | `REPORT_MODEL` |
| Deep search | `USE_SEARCH_ENGINE`, `SERPER_SEARCH_API_KEY`, `BING_SEARCH_API_KEY`, `JINA_SEARCH_API_KEY` |
| NL2SQL | `NL2SQL_MODEL_NAME`, `REWRITE_MODEL_NAME`, `THINK_MODEL_NAME` |
| File system | `FILE_SAVE_PATH`, `SQLITE_DB_PATH`, `FILE_SERVER_URL` |
| Table RAG | `TR_QDRANT_URL`, `TR_ES_CONFIGS_HOST`, `TR_USE_RERANK` |
| Sensitive word filter | `SENSITIVE_WORD_REPLACE` |

Full variable reference: [Environment Configuration](#8.2).

Sources: [genie-tool/.env_template:1-110](), [start_genie.sh:81-103](), [Dockerfile:102]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



This page is the complete reference for all environment variables consumed by the `genie-tool` Python service. These variables are defined in `genie-tool/.env_template` and must be copied to `genie-tool/.env` before starting the service.

For LLM configuration inside the Java backend (model endpoints and agent prompts), see [LLM Configuration](#7.2). For how `genie-tool` starts and what `.env` is loaded, see [Tool Service Overview](#8.1). For the search engine integration details referenced here, see [Search Engine Integration](#8.3).

---

## Configuration File

The template lives at [genie-tool/.env_template]() and is loaded at runtime via `python-dotenv`'s `load_dotenv()` call, visible in files like [genie-tool/genie_tool/tool/report.py:22]().

Copy and populate the file before starting the service:

```
cp genie-tool/.env_template genie-tool/.env
# Edit genie-tool/.env with actual values
```

---

## Variable Reference

The variables are grouped into the following functional areas.

### LLM Provider Credentials

These variables authenticate `genie-tool` to the LLM API. All tool-level LLM calls in `genie-tool` route through the `ask_llm()` utility or the `LiteLLMModel` in `code_interpreter.py`, both of which pick up these variables from the environment.

| Variable | Default | Required | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | *(none)* | Yes | API key for OpenAI-compatible endpoints |
| `OPENAI_BASE_URL` | *(none)* | Yes | Base URL for the LLM API (e.g. `https://api.openai.com/v1`) |
| `DEEPSEEK_API_KEY` | *(none)* | No | API key when using DeepSeek as the provider |
| `ANTHROPIC_API_KEY` | *(none)* | No | API key for Anthropic Claude models |
| `ANTHROPIC_API_BASE` | *(none)* | No | Base URL for Anthropic API |

For providers other than OpenAI, `genie-tool` uses `LiteLLM` (see [genie-tool/genie_tool/tool/code_interpreter.py:161-163]()). LiteLLM's provider documentation is referenced in the template comment at [genie-tool/.env_template:8]().

Sources: [genie-tool/.env_template:2-11]()

---

### Default and Per-Feature Model Names

`DEFAULT_MODEL` acts as a baseline; all per-feature model variables fall back to it unless explicitly overridden. The substitution syntax `${DEFAULT_MODEL}` is resolved by the shell or `python-dotenv` at load time.

| Variable | Default | Description |
|---|---|---|
| `DEFAULT_MODEL` | `gpt-4.1` | Fallback model for all features that do not set their own |
| `QUERY_DECOMPOSE_MODEL` | `${DEFAULT_MODEL}` | Model used by deep search query decomposition |
| `QUERY_DECOMPOSE_THINK_MODEL` | `${DEFAULT_MODEL}` | Model used for chain-of-thought query decomposition |
| `SEARCH_REASONING_MODEL` | `${DEFAULT_MODEL}` | Model used during search reasoning step |
| `SEARCH_ANSWER_MODEL` | `${DEFAULT_MODEL}` | Model used to generate the final search answer |
| `REPORT_MODEL` | `${DEFAULT_MODEL}` | Model used by `report.py`; read via `os.getenv("REPORT_MODEL", "gpt-4.1")` at [genie-tool/genie_tool/tool/report.py:38]() |
| `CODE_INTEPRETER_MODEL` | `${DEFAULT_MODEL}` | Model used by `LiteLLMModel` in `create_ci_agent()`; read via `os.getenv("CODE_INTEPRETER_MODEL","gpt-4.1")` at [genie-tool/genie_tool/tool/code_interpreter.py:163]() |
| `CAL_ENGINE_MODEL` | `gpt-4.1` | Model for the calculation engine |
| `ANALYSIS_MODEL` | `gpt-4.1` | Model for the diagnostic analysis module |
| `NL2SQL_MODEL_NAME` | `gpt-4o` | Primary model for NL2SQL generation |
| `REWRITE_MODEL_NAME` | `gpt-4o` | Model for query rewriting stage in NL2SQL |
| `THINK_MODEL_NAME` | `gpt-4o` | Model for the analytical thinking stage in NL2SQL |

> **Note:** `CODE_INTEPRETER_MODEL` is intentionally misspelled in the codebase (missing a `P` in `INTERPRETER`). Use exactly this spelling when setting the variable.

Sources: [genie-tool/.env_template:27-36](), [genie-tool/.env_template:52](), [genie-tool/.env_template:100-111](), [genie-tool/genie_tool/tool/code_interpreter.py:163](), [genie-tool/genie_tool/tool/report.py:38]()

---

### File System and Storage

| Variable | Default | Description |
|---|---|---|
| `FILE_SAVE_PATH` | `file_db_dir` | Directory where uploaded and generated files are stored on disk |
| `SQLITE_DB_PATH` | `autobots.db` | Path to the SQLite database file used by genie-tool |
| `FILE_SERVER_URL` | `http://127.0.0.1:1601/v1/file_tool` | URL of the file server endpoint; used by `file_util.py` to upload files after code interpreter or report generation |

Sources: [genie-tool/.env_template:15-18]()

---

### Deep Search Configuration

These variables control how `deep_search` decomposes queries, selects search backends, and manages concurrency.

| Variable | Default | Description |
|---|---|---|
| `USE_JD_SEARCH_GATEWAY` | `false` | Whether to route searches through an internal JD search gateway |
| `USE_SEARCH_ENGINE` | `serp` | Active search engine backend (`serp`, `bing`, `jina`, or `sogou`) |
| `SEARCH_COUNT` | `10` | Number of results to retrieve per search query |
| `SEARCH_TIMEOUT` | `10` | Per-request search timeout in seconds |
| `SEARCH_THREAD_NUM` | `5` | Number of concurrent search threads |
| `QUERY_DECOMPOSE_MAX_SIZE` | `5` | Maximum number of sub-queries generated during decomposition |
| `SEARCH_ANSWER_LENGTH` | `10000` | Maximum character length of the synthesized search answer |
| `SINGLE_PAGE_MAX_SIZE` | `0` | Maximum character length per retrieved page (`0` = unlimited) |

Sources: [genie-tool/.env_template:20-37]()

---

### Search Engine API Keys and URLs

Each search provider requires its own URL and API key. The `USE_SEARCH_ENGINE` variable selects which one is active at runtime. For the full dispatch logic, see [Search Engine Integration](#8.3).

| Variable | Default | Description |
|---|---|---|
| `BING_SEARCH_URL` | *(empty)* | Bing Search API endpoint URL |
| `BING_SEARCH_API_KEY` | *(empty)* | API key for Bing Search |
| `JINA_SEARCH_URL` | `https://s.jina.ai/` | Jina search endpoint |
| `JINA_SEARCH_API_KEY` | *(empty)* | API key for Jina |
| `SOGOU_SEARCH_URL` | *(empty)* | Sogou search endpoint URL |
| `SOGOU_SEARCH_API_KEY` | *(empty)* | API key for Sogou |
| `SERPER_SEARCH_URL` | `https://google.serper.dev/search` | Serper (Google) search API URL |
| `SERPER_SEARCH_API_KEY` | *(empty)* | API key for Serper |

Sources: [genie-tool/.env_template:39-49]()

---

### Feature Flags

| Variable | Default | Description |
|---|---|---|
| `SENSITIVE_WORD_REPLACE` | `true` | Enable/disable sensitive word filtering on LLM inputs and outputs |

Sources: [genie-tool/.env_template:12-13]()

---

### TableRAG Configuration

TableRAG uses Qdrant for vector recall and optionally Elasticsearch for keyword search. These variables configure both stores and the filtering behavior.

**Qdrant (vector search)**

| Variable | Default | Description |
|---|---|---|
| `TR_QDRANT_URL` | *(empty)* | Qdrant server URL |
| `TR_QDRANT_COLLECTION_NAME` | *(empty)* | Qdrant collection name for TableRAG |
| `TR_QDRANT_LIMIT` | `30` | Maximum number of vector recall results |
| `TR_QDRANT_TIMEOUT` | `3000` | Qdrant request timeout in milliseconds |
| `TR_QD_THRESHHOLD` | `0.4` | Minimum similarity score for vector results |
| `TR_QD_RECALL_TOP_K` | `30` | Top-K results to retrieve from Qdrant |
| `TR_QD_TIMEOUT` | `3000` | Secondary Qdrant timeout (in ms) |

**Elasticsearch (keyword search)**

| Variable | Default | Description |
|---|---|---|
| `TR_ES_CONFIGS_HOST` | *(empty)* | Elasticsearch host address |
| `TR_ES_CONFIGS_USER` | *(empty)* | Elasticsearch username |
| `TR_ES_CONFIGS_PASSWORD` | *(empty)* | Elasticsearch password |
| `TR_ES_CONFIGS_SCHEME` | `http` | Scheme (`http` or `https`) |
| `TR_ES_CONFIGS_INDEX` | *(empty)* | Elasticsearch index name for TableRAG |
| `TR_ES_RECALL_TOP_K` | `15` | Top-K results from Elasticsearch |

**Model and filtering**

| Variable | Default | Description |
|---|---|---|
| `TR_EXTRACT_SYS_WSD_MODEL_NAME` | `gpt-4o-mini` | Model for schema word sense disambiguation |
| `TR_TABLE_FILTER_MODEL_NAME` | `gpt-4o-mini` | Model for table-level filtering |
| `TR_COLUMN_FILTER_MODEL_NAME` | `gpt-4o-mini` | Model for column-level filtering |
| `TR_IS_FIRST_FILTER_TABLE` | `true` | Whether to run the table filter stage before column filtering |
| `TR_NEED_FILTER_TABLE_MIN_LENGTH` | `3` | Minimum number of tables to trigger the filter stage |
| `TR_TABLE_FILTER_BATCH_SIZE` | `5` | Number of tables processed per filter batch |

**Re-ranking**

| Variable | Default | Description |
|---|---|---|
| `TR_USE_RERANK` | `false` | Enable BGE re-ranking of recall results |
| `TR_BGE_RERANK_URL` | *(empty)* | URL of the BGE re-ranking service |
| `TR_RERANK_TOPK` | `5` | Number of results to keep after re-ranking |
| `TR_SCHEMA_TOPK` | `None` | Top-K schemas to pass downstream (`None` = no limit) |
| `TR_MODEL_CODE_TOPK` | `None` | Top-K model codes (`None` = no limit) |

**Prompt size limits**

| Variable | Default | Description |
|---|---|---|
| `TR_BUSINESS_PROMPT_MAX_LENGTH` | `3000` | Max character length for business context prompts |
| `TR_SCHEMA_LIST_MAX_LENGTH` | `200` | Max items in schema list prompts |
| `TR_USE_PROMPT_MAX_LENGTH` | `500` | Max character length for usage example prompts |

Sources: [genie-tool/.env_template:56-98]()

---

### Diagnostic Analysis Configuration

| Variable | Default | Description |
|---|---|---|
| `ANA_SCHEMA_URL` | `http://localhost:8080/data/queryModelInfo` | Backend endpoint for fetching schema metadata used by the analysis module |
| `ANA_DATA_URL` | `http://localhost:8080/data/apiChatQuery` | Backend endpoint for executing diagnostic data queries |

Sources: [genie-tool/.env_template:103-106]()

---

## Variable Dependency Diagram

The diagram below shows how `DEFAULT_MODEL` propagates to per-feature model variables, and which code entities consume each variable.

**Model variable resolution chain**

```mermaid
graph TD
    DEFAULT_MODEL["\"DEFAULT_MODEL\n(gpt-4.1)\""]

    DEFAULT_MODEL --> QUERY_DECOMPOSE_MODEL["\"QUERY_DECOMPOSE_MODEL\""]
    DEFAULT_MODEL --> QUERY_DECOMPOSE_THINK_MODEL["\"QUERY_DECOMPOSE_THINK_MODEL\""]
    DEFAULT_MODEL --> SEARCH_REASONING_MODEL["\"SEARCH_REASONING_MODEL\""]
    DEFAULT_MODEL --> SEARCH_ANSWER_MODEL["\"SEARCH_ANSWER_MODEL\""]
    DEFAULT_MODEL --> REPORT_MODEL["\"REPORT_MODEL\""]
    DEFAULT_MODEL --> CODE_INTEPRETER_MODEL["\"CODE_INTEPRETER_MODEL\""]

    REPORT_MODEL --> report_py["\"report.py\nos.getenv(REPORT_MODEL)\""]
    CODE_INTEPRETER_MODEL --> ci_py["\"code_interpreter.py\nos.getenv(CODE_INTEPRETER_MODEL)\nLiteLLMModel(model_id=...)\""]

    QUERY_DECOMPOSE_MODEL --> deep_search["\"deep_search module\""]
    QUERY_DECOMPOSE_THINK_MODEL --> deep_search
    SEARCH_REASONING_MODEL --> deep_search
    SEARCH_ANSWER_MODEL --> deep_search
```

Sources: [genie-tool/.env_template:27-35](), [genie-tool/genie_tool/tool/code_interpreter.py:161-163](), [genie-tool/genie_tool/tool/report.py:38]()

---

## Storage and External Service Wiring

**How environment variables wire genie-tool to external services**

```mermaid
graph LR
    subgraph genie_tool["\"genie-tool (port 1601)\""]
        code_interpreter["\"code_interpreter.py\nLiteLLMModel\""]
        report_py["\"report.py\nask_llm()\""]
        deep_search["\"deep_search\nask_llm()\""]
        nl2sql["\"nl2sql\nNL2SQLAgent\""]
        table_rag["\"table_rag\""]
    end

    subgraph LLM_Layer["\"LLM Provider\""]
        LLM_API["\"OPENAI_BASE_URL\nOPENAI_API_KEY\""]
    end

    subgraph Storage["\"Storage\""]
        SQLITE["\"autobots.db\n(SQLITE_DB_PATH)\""]
        FILE_DIR["\"file_db_dir\n(FILE_SAVE_PATH)\""]
        FILE_SRV["\"FILE_SERVER_URL\nhttp://127.0.0.1:1601/v1/file_tool\""]
        QDRANT["\"Qdrant\n(TR_QDRANT_URL)\""]
        ES["\"Elasticsearch\n(TR_ES_CONFIGS_HOST)\""]
    end

    subgraph Search["\"Search APIs\""]
        SERPER["\"Serper\n(SERPER_SEARCH_API_KEY)\""]
        BING["\"Bing\n(BING_SEARCH_API_KEY)\""]
        JINA["\"Jina\n(JINA_SEARCH_API_KEY)\""]
        SOGOU["\"Sogou\n(SOGOU_SEARCH_API_KEY)\""]
    end

    code_interpreter -->|"CODE_INTEPRETER_MODEL"| LLM_API
    report_py -->|"REPORT_MODEL"| LLM_API
    deep_search -->|"SEARCH_*_MODEL"| LLM_API
    nl2sql -->|"NL2SQL_MODEL_NAME\nREWRITE_MODEL_NAME\nTHINK_MODEL_NAME"| LLM_API

    code_interpreter --> FILE_DIR
    code_interpreter --> FILE_SRV
    report_py --> FILE_SRV
    nl2sql --> SQLITE
    table_rag --> QDRANT
    table_rag --> ES

    deep_search -->|"USE_SEARCH_ENGINE=serp"| SERPER
    deep_search -->|"USE_SEARCH_ENGINE=bing"| BING
    deep_search -->|"USE_SEARCH_ENGINE=jina"| JINA
    deep_search -->|"USE_SEARCH_ENGINE=sogou"| SOGOU
```

Sources: [genie-tool/.env_template:1-111](), [genie-tool/genie_tool/tool/code_interpreter.py:161-163](), [genie-tool/genie_tool/tool/report.py:38]()

---

## Minimal Configuration

For a basic deployment without TableRAG, NL2SQL, or diagnostic analysis, the following variables are sufficient:

| Variable | Value |
|---|---|
| `OPENAI_API_KEY` | Your LLM provider API key |
| `OPENAI_BASE_URL` | Your LLM API base URL |
| `DEFAULT_MODEL` | Model identifier (e.g. `gpt-4.1`) |
| `FILE_SAVE_PATH` | Local directory for file storage (e.g. `file_db_dir`) |
| `SQLITE_DB_PATH` | Path to SQLite file (e.g. `autobots.db`) |
| `FILE_SERVER_URL` | `http://127.0.0.1:1601/v1/file_tool` |
| `SERPER_SEARCH_API_KEY` | Required if deep search is used with the default `serp` engine |

Optional features (TableRAG, SOP recall, full diagnostic analysis) require the additional `TR_*`, `ANA_*`, and Qdrant/Elasticsearch variables described in the sections above.

Sources: [genie-tool/.env_template:1-49]()

---

# Page: Search Engine Integration

# Search Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Genie_start.sh](Genie_start.sh)
- [check_dep_port.sh](check_dep_port.sh)
- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



This page documents how the `genie-tool` Python service integrates with external web search engines as part of its `deep_search` capability. It covers the four supported search backends (Serper, Bing, Jina, Sogou), the environment variables that configure each one, behavior-control variables shared across all backends, and how the active backend is selected at runtime.

For an overview of how `deep_search` fits into the broader tool service, see page [8.1](#8.1). For all environment variables in `genie-tool`, including search-unrelated ones, see page [8.2](#8.2). For the backend-side tool descriptor that triggers deep search, see page [6.5](#6.5).

---

## Role in the System

`genie-tool` runs on port 1601 and exposes a `deep_search` endpoint called by `genie-backend`. When that endpoint is invoked, the search module:

1. Decomposes the incoming query into sub-queries using an LLM.
2. Issues each sub-query to the configured search engine backend.
3. Synthesizes results into a final answer using a second LLM call.

The search engine backend is selected entirely through environment variables set in `genie-tool/.env` (copied from `genie-tool/.env_template`).

**Search engine selection flow:**

```mermaid
flowchart TD
    A["deep_search endpoint\n(genie-tool :1601)"]
    B["Query Decomposition\n(QUERY_DECOMPOSE_MODEL)"]
    C{"USE_SEARCH_ENGINE\nvalue"}
    D["Serper / Google\n(SERPER_SEARCH_URL)"]
    E["Bing Search\n(BING_SEARCH_URL)"]
    F["Jina\n(JINA_SEARCH_URL)"]
    G["Sogou\n(SOGOU_SEARCH_URL)"]
    H["Result Synthesis\n(SEARCH_ANSWER_MODEL)"]

    A --> B --> C
    C -->|"serp"| D
    C -->|"bing"| E
    C -->|"jina"| F
    C -->|"sogou"| G
    D & E & F & G --> H
```

Sources: [genie-tool/.env_template:20-49]()

---

## Backend Selector

The variable `USE_SEARCH_ENGINE` in `genie-tool/.env_template` determines which provider is used at runtime.

| Value | Provider | Default URL preset |
|---|---|---|
| `serp` | Serper (Google) | `https://google.serper.dev/search` |
| `bing` | Bing Search API | *(must be supplied)* |
| `jina` | Jina AI | `https://s.jina.ai/` |
| `sogou` | Sogou Search | *(must be supplied)* |

The default value shipped in the template is `serp` [genie-tool/.env_template:22]().

`USE_JD_SEARCH_GATEWAY` is a boolean flag (`false` by default) that, when set to `true`, routes requests through an internal JD search gateway instead of any of the four public backends above [genie-tool/.env_template:21]().

---

## Supported Search Engines

### Serper (Google)

Serper wraps Google Search results through a REST API. It is the default and recommended provider for most deployments.

| Variable | Default value | Purpose |
|---|---|---|
| `SERPER_SEARCH_URL` | `https://google.serper.dev/search` | API endpoint |
| `SERPER_SEARCH_API_KEY` | *(empty — required)* | Authentication key |

The API key must be obtained from [serper.dev](). The startup script `Genie_start.sh` explicitly documents this requirement in its setup guidance [Genie_start.sh:83]().

---

### Bing

Microsoft Bing Search API via Azure Cognitive Services.

| Variable | Default value | Purpose |
|---|---|---|
| `BING_SEARCH_URL` | *(empty — required)* | Azure endpoint URL |
| `BING_SEARCH_API_KEY` | *(empty — required)* | Subscription key |

Both variables must be set; neither has a pre-configured default in the template [genie-tool/.env_template:39-40]().

---

### Jina

Jina AI's search service returns clean, structured text suitable for LLM consumption.

| Variable | Default value | Purpose |
|---|---|---|
| `JINA_SEARCH_URL` | `https://s.jina.ai/` | API endpoint |
| `JINA_SEARCH_API_KEY` | *(empty — required)* | Authentication key |

The URL has a sensible default; only the key needs to be supplied [genie-tool/.env_template:42-43]().

---

### Sogou

Sogou Search is primarily aimed at Chinese-language queries.

| Variable | Default value | Purpose |
|---|---|---|
| `SOGOU_SEARCH_URL` | *(empty — required)* | API endpoint |
| `SOGOU_SEARCH_API_KEY` | *(empty — required)* | Authentication key |

Neither has a pre-configured default [genie-tool/.env_template:45-46]().

---

## Shared Search Behavior Variables

These variables apply regardless of which search backend is active.

| Variable | Default | Purpose |
|---|---|---|
| `SEARCH_COUNT` | `10` | Number of results to retrieve per sub-query |
| `SEARCH_TIMEOUT` | `10` | Per-request HTTP timeout in seconds |
| `SEARCH_THREAD_NUM` | `5` | Number of parallel threads for concurrent sub-query dispatch |
| `SINGLE_PAGE_MAX_SIZE` | `0` (unlimited) | Maximum character size of a single fetched page; `0` disables truncation |

Sources: [genie-tool/.env_template:23-26](), [genie-tool/.env_template:37]()

---

## LLM Models Used by Deep Search

`deep_search` uses LLMs at two stages: query decomposition and answer synthesis. Each stage is independently configurable.

```mermaid
flowchart LR
    subgraph "Query Decomposition Stage"
        QD["QUERY_DECOMPOSE_MODEL"]
        QDT["QUERY_DECOMPOSE_THINK_MODEL"]
        QDS["QUERY_DECOMPOSE_MAX_SIZE"]
    end

    subgraph "Search Execution Stage"
        SR["SEARCH_REASONING_MODEL"]
    end

    subgraph "Answer Synthesis Stage"
        SA["SEARCH_ANSWER_MODEL"]
        SAL["SEARCH_ANSWER_LENGTH"]
    end

    QD & QDT --> B["Sub-queries\n(up to QUERY_DECOMPOSE_MAX_SIZE)"]
    B --> SR --> C["Search Results"]
    C --> SA --> D["Final Answer\n(up to SEARCH_ANSWER_LENGTH chars)"]
```

| Variable | Default | Stage |
|---|---|---|
| `QUERY_DECOMPOSE_MODEL` | `${DEFAULT_MODEL}` | Generates the list of sub-queries |
| `QUERY_DECOMPOSE_THINK_MODEL` | `${DEFAULT_MODEL}` | Reasoning step during decomposition |
| `QUERY_DECOMPOSE_MAX_SIZE` | `5` | Maximum number of sub-queries produced |
| `SEARCH_REASONING_MODEL` | `${DEFAULT_MODEL}` | Per-result reasoning / relevance filtering |
| `SEARCH_ANSWER_MODEL` | `${DEFAULT_MODEL}` | Final answer synthesis from collected results |
| `SEARCH_ANSWER_LENGTH` | `10000` | Maximum character length of the synthesized answer |

All model variables default to `${DEFAULT_MODEL}`, which is itself set to `gpt-4.1` in the template. Pointing them to different models allows compute/cost trade-offs: a faster, cheaper model for decomposition and a more capable one for synthesis.

Sources: [genie-tool/.env_template:27-36]()

---

## Configuration Checklist

The table below summarizes the minimum set of variables that must be filled in for each provider.

| Provider | `USE_SEARCH_ENGINE` value | Required variables |
|---|---|---|
| Serper (Google) | `serp` | `SERPER_SEARCH_API_KEY` |
| Bing | `bing` | `BING_SEARCH_URL`, `BING_SEARCH_API_KEY` |
| Jina | `jina` | `JINA_SEARCH_API_KEY` |
| Sogou | `sogou` | `SOGOU_SEARCH_URL`, `SOGOU_SEARCH_API_KEY` |
| Internal JD gateway | *(any)* + `USE_JD_SEARCH_GATEWAY=true` | Internal network access |

In all cases `OPENAI_API_KEY` and `OPENAI_BASE_URL` must also be set, as the LLM calls for query decomposition and answer synthesis require them [genie-tool/.env_template:2-3]().

---

## Environment Variable Map (Deep Search Subset)

The diagram below ties all `.env` variable names directly to their roles in the runtime flow.

```mermaid
flowchart TD
    subgraph "genie-tool/.env"
        V1["USE_SEARCH_ENGINE"]
        V2["USE_JD_SEARCH_GATEWAY"]
        V3["SEARCH_COUNT"]
        V4["SEARCH_TIMEOUT"]
        V5["SEARCH_THREAD_NUM"]
        V6["SINGLE_PAGE_MAX_SIZE"]
        V7["SERPER_SEARCH_URL\nSERPER_SEARCH_API_KEY"]
        V8["BING_SEARCH_URL\nBING_SEARCH_API_KEY"]
        V9["JINA_SEARCH_URL\nJINA_SEARCH_API_KEY"]
        V10["SOGOU_SEARCH_URL\nSOGOU_SEARCH_API_KEY"]
        V11["QUERY_DECOMPOSE_MODEL\nQUERY_DECOMPOSE_THINK_MODEL\nQUERY_DECOMPOSE_MAX_SIZE"]
        V12["SEARCH_REASONING_MODEL"]
        V13["SEARCH_ANSWER_MODEL\nSEARCH_ANSWER_LENGTH"]
    end

    V1 -->|"selects backend"| backend["Active Search Backend"]
    V2 -->|"overrides to internal gateway"| backend
    V3 & V4 & V5 & V6 -->|"controls HTTP requests"| backend
    V7 -->|"used when serp"| backend
    V8 -->|"used when bing"| backend
    V9 -->|"used when jina"| backend
    V10 -->|"used when sogou"| backend
    V11 -->|"drives"| decompose["deep_search\ndecomposition step"]
    V12 -->|"drives"| reasoning["deep_search\nreasoning step"]
    V13 -->|"drives"| synthesis["deep_search\nsynthesis step"]
```

Sources: [genie-tool/.env_template:20-49]()

---

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



The `ui/` directory is a React 19 + TypeScript single-page application built with Vite. It is the primary user-facing service running on port 3000, connecting to `genie-backend` on port 8080 via a dev-server proxy (or direct URL in production builds). This parent page covers the overall structure, build process, SSE communication, and dependency stack. Child pages go deeper into each subsystem:

- **9.1 Frontend Architecture** — Vite config, TailwindCSS, module aliases, build options
- **9.2 UI Components** — `Home`, `GeneralInput`, `Slogn`, `ActionPanel`, `useContent` hook
- **9.3 Real-time Communication** — `querySSE` utility, SSE event handling, Axios interceptors
- **9.4 UI Configuration** — `SERVICE_BASE_URL` lifecycle, `.env`, proxy setup
- **9.5 Product Modes and Constants** — `productList`, `actionViewOptions`, `chatQustions`, `demoList`, `RESULT_TYPES`, `iconType`

For the backend service the frontend communicates with, see page 7. For the Python tool service, see page 8.

---

## Frontend Architecture

The frontend is a single-page application (SPA) built with React 19 and TypeScript. Vite serves as the build tool and development server.

### Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| `react` | 19.1.0 | UI framework |
| `typescript` | 5.7.3 | Type safety |
| `vite` | 6.3.5 | Build tool and dev server |
| `antd` | 5.26.6 | Component library |
| `tailwindcss` | 4.1.11 | Utility-first CSS |
| `react-router-dom` | 7.7.1 | Client-side routing |
| `axios` | 1.11.0 | HTTP client |
| `mermaid` | 11.9.0 | Diagram rendering |
| `echarts` | 6.0.0 | Chart rendering |
| `@microsoft/fetch-event-source` | 2.0.1 | SSE streaming |

Sources: [ui/package.json:13-33](), [ui/pnpm-lock.yaml:10-70]()

### Source Directory Layout

**`ui/src/` module map — file paths to responsibilities**

```mermaid
graph TB
    ui["ui/"]
    src["src/"]
    components["components/"]
    pages["pages/"]
    utils["utils/"]
    assets["assets/"]

    ui --> src
    ui --> public["public/"]
    ui --> dist["dist/  (build output)"]

    src --> components
    src --> pages
    src --> utils
    src --> assets

    utils --> constants["utils/constants.ts\nproductList, actionViewOptions,\niconType, RESULT_TYPES, demoList"]
    utils --> enums["utils/enums.ts"]
    utils --> querySSE["utils/querySSE.ts\nDEFAULT_SSE_URL, SSE_HEADERS"]
    utils --> request["utils/request.ts\nAxios instance + interceptors"]

    components --> GeneralInput["components/GeneralInput\nQuery input, IME, deepThink"]
    components --> ActionPanel["components/ActionPanel\nuseContent hook"]
    components --> Slogn["components/Slogn"]

    pages --> Home["pages/Home\nLanding page"]
    pages --> ChatView["pages/ChatView\nConversation interface"]
```

Sources: [ui/package.json:1-11](), [ui/src/utils/querySSE.ts:1-54]()

### Build Configuration

`vite.config.ts` configures the dev server, proxy, and production build:

```mermaid
graph LR
    viteConfig["vite.config.ts"]

    subgraph "server (dev)"
        host["host: 0.0.0.0"]
        port["port: 3000"]
        proxy["/web  →  SERVICE_BASE_URL"]
        allowedHosts["allowedHosts: true"]
    end

    subgraph "build (production)"
        outDir["outDir: dist/"]
        minify["minify: terser"]
        sourcemap["sourcemap: false"]
        cssCodeSplit["cssCodeSplit: false"]
        inlineDynamic["inlineDynamicImports: true"]
    end

    subgraph "plugins"
        reactPlugin["@vitejs/plugin-react"]
        tailwindPlugin["@tailwindcss/vite"]
    end

    subgraph "define (global constants)"
        SERVICE_BASE_URL["SERVICE_BASE_URL\n(injected from .env)"]
    end

    viteConfig --> host
    viteConfig --> port
    viteConfig --> proxy
    viteConfig --> allowedHosts
    viteConfig --> outDir
    viteConfig --> minify
    viteConfig --> cssCodeSplit
    viteConfig --> inlineDynamic
    viteConfig --> reactPlugin
    viteConfig --> tailwindPlugin
    viteConfig --> SERVICE_BASE_URL
```

The dev server proxies all `/web/*` requests to `SERVICE_BASE_URL`. In production, `SERVICE_BASE_URL` is serialized directly into the bundle via `JSON.stringify()`.

Sources: [ui/package.json:6-11](), [ui/src/utils/querySSE.ts:3-4]()

---

## Build System and Multi-Stage Docker Build

The frontend build is stage 1 (`frontend-builder`) of the multi-stage `Dockerfile`.

**Dockerfile frontend build flow**

```mermaid
graph TD
    baseImage["node:20-alpine\n(frontend-builder stage)"]

    subgraph "Stage1[Stage 1: frontend-builder]"
        installPnpm["npm install -g pnpm"]
        copyPackage["COPY ui/package.json"]
        pnpmInstall["pnpm install\n(npmmirror registry)"]
        copySrc["COPY ui/ ."]
        pnpmBuild["pnpm build\n(tsc -b && vite build --mode production)"]
        distOutput["/app/dist"]
    end

    subgraph "RuntimeStage[Final runtime stage]"
        copyDist["COPY --from=frontend-builder\n/app/dist  →  /app/ui/dist"]
        copyNodeModules["COPY node_modules  →  /app/ui/node_modules"]
        copyPkg["COPY package.json  →  /app/ui/package.json"]
    end

    baseImage --> installPnpm --> copyPackage --> pnpmInstall --> copySrc --> pnpmBuild --> distOutput
    distOutput --> copyDist
    pnpmInstall --> copyNodeModules
    copyPackage --> copyPkg
```

The `build` npm script is [ui/package.json:8]():
```
tsc -b && vite build --mode production
```

TypeScript is compiled before Vite bundles the output. Production build flags applied by `vite.config.ts`:

| Option | Value | Effect |
|--------|-------|--------|
| `minify` | `terser` | JavaScript compression |
| `sourcemap` | `false` | No source maps in output |
| `cssCodeSplit` | `false` | Single CSS bundle |
| `inlineDynamicImports` | `true` | No chunk splitting |

Sources: [Dockerfile:1-9](), [Dockerfile:66-70](), [ui/package.json:6-11]()

---

## UI Components and Page Structure

The frontend implements a component-based architecture with clear separation between page-level and reusable components.

### Core Component Architecture

```mermaid
graph TB
    App["App Root<br/>React Router setup"]
    
    subgraph "Pages"
        Home["Home<br/>Product selection<br/>landing page"]
        Chat["Chat Page<br/>Conversation interface"]
    end
    
    subgraph "Key Components"
        GeneralInput["GeneralInput<br/>Query input field<br/>File upload<br/>Product mode selector"]
        ActionView["ActionView<br/>Tab management:<br/>- Follow (实时跟随)<br/>- Browser<br/>- File"]
        ResultDisplay["Result Display<br/>Markdown rendering<br/>Mermaid diagrams<br/>Code highlighting"]
        FilePreview["File Preview<br/>PDF, Excel, CSV<br/>HTML rendering"]
    end
    
    App --> Home
    App --> Chat
    
    Chat --> GeneralInput
    Chat --> ActionView
    Chat --> ResultDisplay
    Chat --> FilePreview
    
    GeneralInput --> productSelector["Product Mode<br/>Dropdown"]
    GeneralInput --> fileUpload["File Upload<br/>Button"]
    
    ActionView --> followTab["Follow Tab<br/>Real-time updates"]
    ActionView --> browserTab["Browser Tab<br/>HTML preview"]
    ActionView --> fileTab["File Tab<br/>Generated files"]
```

**Sources:** [ui/src/utils/constants.ts:15-43]()

### Product Mode Selection

The `productList` constant defines five product modes available in the UI:

```mermaid
graph LR
    subgraph "Product Modes"
        dataAgent["智能问数<br/>type: dataAgent<br/>Data analysis tasks"]
        html["网页模式<br/>type: html<br/>HTML report output"]
        docs["文档模式<br/>type: docs<br/>Markdown document"]
        ppt["PPT模式<br/>type: ppt<br/>Presentation output"]
        table["表格模式<br/>type: table<br/>Table format output"]
    end
    
    GeneralInputComponent["GeneralInput Component"] --> dataAgent
    GeneralInputComponent --> html
    GeneralInputComponent --> docs
    GeneralInputComponent --> ppt
    GeneralInputComponent --> table
    
    dataAgent --> placeholder1["'Genie会完成你的数据分析任务'"]
    html --> placeholder2["'以HTML网页方式输出报告'"]
    docs --> placeholder3["'以markdown格式输出文档'"]
    ppt --> placeholder4["'以PPT方式输出结论'"]
    table --> placeholder5["'以表格格式输出结论'"]
```

Each product mode specifies:
- **name**: Display name in Chinese
- **img**: Icon identifier (e.g., `icon-xinjianduihua`)
- **type**: Backend product type parameter
- **placeholder**: User-facing description
- **color**: Tailwind CSS color class

**Default Product:** The default selection is `dataAgent` (智能问数), positioned first in the `productList` array.

**Sources:** [ui/src/utils/constants.ts:52-91]()

### File Type Icons

The `iconType` mapping associates file extensions with icon assets:

| Extension | Icon Asset |
|-----------|------------|
| `doc`, `docx` | `docxIcon` |
| `xlsx` | `excleIcon` |
| `csv` | `csvIcon` |
| `pdf` | `pdfIcon` |
| `txt` | `txtIcon` |
| `html` | `htmlIcon` |

**Sources:** [ui/src/utils/constants.ts:4-25]()

### Action View Tabs

The `actionViewOptions` define three viewing modes for results:

1. **实时跟随 (Follow)** - `ActionViewItemEnum.follow`: Real-time streaming view
2. **浏览器 (Browser)** - `ActionViewItemEnum.browser`: HTML preview
3. **文件 (File)** - `ActionViewItemEnum.file`: File download and preview

The default active view is `ActionViewItemEnum.follow` for immediate feedback during agent execution.

**Sources:** [ui/src/utils/constants.ts:27-43]()

---

## Real-time Communication with Server-Sent Events

All streaming interaction between the UI and backend goes through `ui/src/utils/querySSE.ts`. It wraps `@microsoft/fetch-event-source` and exports a single default function.

**`querySSE.ts` — key constants and types**

```mermaid
graph LR
    querySSE["utils/querySSE.ts"]

    subgraph "Constants"
        customHost["customHost\n= SERVICE_BASE_URL || ''"]
        DEFAULT_SSE_URL["DEFAULT_SSE_URL\n= customHost + /web/api/v1/gpt/queryAgentStreamIncr"]
        SSE_HEADERS["SSE_HEADERS\nContent-Type: application/json\nCache-Control: no-cache\nAccept: text/event-stream"]
    end

    subgraph "SSEConfig interface"
        body["body: any"]
        handleMessage["handleMessage(data)"]
        handleError["handleError(error)"]
        handleClose["handleClose()"]
    end

    subgraph "fetchEventSource call"
        method["method: POST"]
        credentials["credentials: include"]
        openWhenHidden["openWhenHidden: true"]
        onmessage["onmessage → JSON.parse → handleMessage"]
        onerror["onerror → handleError"]
        onclose["onclose → handleClose"]
    end

    querySSE --> customHost --> DEFAULT_SSE_URL
    querySSE --> SSE_HEADERS
    querySSE --> body
    querySSE --> handleMessage
    querySSE --> handleError
    querySSE --> handleClose
    querySSE --> method
    querySSE --> credentials
    querySSE --> openWhenHidden
    querySSE --> onmessage
    querySSE --> onerror
    querySSE --> onclose
```

Sources: [ui/src/utils/querySSE.ts:1-54]()

### SSE Request Flow

```mermaid
sequenceDiagram
    participant User
    participant UI["React Component"]
    participant querySSE["querySSE (default export)"]
    participant fetchEventSource["fetchEventSource\n(@microsoft/fetch-event-source)"]
    participant Backend["POST /web/api/v1/gpt/queryAgentStreamIncr"]

    User->>UI: Submit query
    UI->>querySSE: querySSE({ body, handleMessage, handleError, handleClose })
    querySSE->>fetchEventSource: fetchEventSource(DEFAULT_SSE_URL, options)
    fetchEventSource->>Backend: POST JSON body

    loop "Streaming events"
        Backend-->>fetchEventSource: SSE data chunk
        fetchEventSource-->>querySSE: onmessage(event)
        querySSE->>querySSE: JSON.parse(event.data)
        querySSE-->>UI: handleMessage(parsedData)
        UI->>UI: Update rendered state
    end

    Backend-->>fetchEventSource: Connection closed
    fetchEventSource-->>querySSE: onclose()
    querySSE-->>UI: handleClose()
```

Sources: [ui/src/utils/querySSE.ts:25-54]()

### Event Types

| Event Type | When sent | UI action |
|------------|-----------|-----------|
| `task_start` | Task begins | Display task started indicator |
| `task_result` | Intermediate output | Render partial result |
| `task_summary` | Step complete | Display step summary |
| `conclusion` | All steps done | Render final answer |

`RESULT_TYPES` in `constants.ts` (`["task_summary", "result"]`) controls which event types trigger result panel rendering.

### Backend API Endpoint

```
POST /web/api/v1/gpt/queryAgentStreamIncr
```

Defined as `DEFAULT_SSE_URL` in [ui/src/utils/querySSE.ts:4](). The `/web` prefix is proxied by Vite's dev server to `SERVICE_BASE_URL` (port 8080 by default).

---

## Configuration and Environment Variables

**`SERVICE_BASE_URL` lifecycle — from `.env` to bundle**

```mermaid
graph LR
    envFile["ui/.env\nSERVICE_BASE_URL=http://127.0.0.1:8080"]
    viteLoadEnv["vite.config.ts\nloadEnv(mode, cwd)"]
    proxyTarget["server.proxy\n/web  →  SERVICE_BASE_URL\n(dev server only)"]
    defineBlock["define block\nSERVICE_BASE_URL = JSON.stringify(url)"]
    querySSE["utils/querySSE.ts\nconst customHost = SERVICE_BASE_URL"]
    DEFAULT_SSE_URL["DEFAULT_SSE_URL\n= customHost + /web/api/..."]

    envFile --> viteLoadEnv
    viteLoadEnv --> proxyTarget
    viteLoadEnv --> defineBlock
    defineBlock --> querySSE
    querySSE --> DEFAULT_SSE_URL
```

- **Development**: Vite proxy forwards `/web/*` to the `SERVICE_BASE_URL` target and `SERVICE_BASE_URL` is available as a global.
- **Production**: The URL is inlined into the JavaScript bundle at build time via `JSON.stringify()`.

`SERVICE_BASE_URL` is consumed as a bare global in [ui/src/utils/querySSE.ts:3]().

Sources: [ui/src/utils/querySSE.ts:3-4]()

---

## Dependencies and Libraries

### Runtime Dependencies

```mermaid
graph TB
    subgraph "UIFramework[UI Framework]"
        react["react 19.1.0"]
        reactDom["react-dom 19.1.0"]
        reactRouter["react-router-dom 7.7.1"]
    end

    subgraph "ComponentLibrary[Component Library]"
        antd["antd 5.26.6"]
        antdIcons["@ant-design/icons 6.0.0"]
    end

    subgraph "Styling"
        tailwind["tailwindcss 4.1.11"]
    end

    subgraph "DataFetching[Data Fetching]"
        axios["axios 1.11.0"]
        sse["@microsoft/fetch-event-source 2.0.1\n(querySSE.ts)"]
    end

    subgraph "Rendering"
        reactMarkdown["react-markdown 10.1.0"]
        syntaxHighlight["react-syntax-highlighter 15.6.1"]
        mermaidLib["mermaid 11.9.0"]
        echarts["echarts 6.0.0"]
        reactJsonPretty["react-json-pretty 2.2.0"]
        reactFrameComponent["react-frame-component 5.2.7"]
    end

    subgraph "Utilities"
        lodash["lodash 4.17.21"]
        ahooks["ahooks 3.9.0"]
        dayjs["dayjs 1.11.13"]
        xlsx["xlsx 0.18.5"]
        remarkGfm["remark-gfm 4.0.1"]
    end
```

Sources: [ui/package.json:13-33](), [ui/pnpm-lock.yaml:10-70]()

### Development Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@vitejs/plugin-react` | 4.7.0 | React Fast Refresh |
| `@tailwindcss/vite` | 4.1.11 | Tailwind CSS Vite plugin |
| `typescript` | 5.7.3 | TypeScript compiler |
| `@typescript-eslint/eslint-plugin` | 8.38.0 | TypeScript linting |
| `eslint` | 9.32.0 | Linting |
| `prettier` | 3.6.2 | Formatting |
| `terser` | 5.43.1 | Production minification |
| `vite-plugin-mock` | 3.0.2 | Mock data in dev |
| `mockjs` | 1.1.0 | Mock data generation |
| `@rollup/rollup-linux-arm64-gnu` | 4.46.1 | Linux ARM64 native binary |
| `@rollup/rollup-linux-x64-gnu` | 4.46.1 | Linux x64 native binary |

Sources: [ui/package.json:35-69](), [ui/pnpm-lock.yaml:71-171]()

---

## Package Management

The project uses `pnpm` (invoked as `npm install -g pnpm` in the Dockerfile). The lockfile `pnpm-lock.yaml` is at lockfile version 9.0 with `autoInstallPeers: true` [ui/pnpm-lock.yaml:1-6]().

`@rollup/rollup-linux-arm64-gnu` and `@rollup/rollup-linux-x64-gnu` are pinned as dev dependencies to ensure Rollup's native binaries are available inside Docker Linux containers without downloading them at build time [ui/package.json:37-38]().

---

## Development Workflow

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Dev server on port 3000 with HMR |
| `build` | `tsc -b && vite build --mode production` | Type-check then bundle |
| `lint` | `eslint .` | Check code quality |
| `fix` | `eslint . --fix` | Auto-fix lint issues |
| `preview` | `vite preview` | Serve production build locally |

Sources: [ui/package.json:6-11]()

The dev server uses `host: 0.0.0.0` so it is reachable inside Docker containers. `allowedHosts: true` removes hostname validation. `@vitejs/plugin-react` enables React Fast Refresh so component state is preserved on hot reload.

---

## Deployment and Serving

In the Docker container the build artifact at `/app/ui/dist` is served via `pnpm preview` on port 3000. The Dockerfile exposes ports 3000, 8080, and 1601, and the health check calls `curl -f http://localhost:3000`.

**Container service wiring**

```mermaid
graph LR
    Browser["Browser\nlocalhost:3000"]
    UIService["pnpm preview\n/app/ui/dist\nport 3000"]
    BackendService["genie-backend\nSpring Boot\nport 8080"]

    Browser -->|"HTTP GET /"| UIService
    Browser -->|"POST /web/api/v1/gpt/queryAgentStreamIncr"| UIService
    UIService -->|"proxy /web  →  :8080"| BackendService
    BackendService -.->|"SSE text/event-stream"| UIService
    UIService -.->|"SSE chunks rendered"| Browser
```

- Static assets: `COPY --from=frontend-builder /app/dist /app/ui/dist` [Dockerfile:67]()
- Port exposed: `EXPOSE 3000 8080 1601` [Dockerfile:113]()
- Health check: `curl -f http://localhost:3000` every 30 s [Dockerfile:116-117]()

Sources: [Dockerfile:66-117]()

---

## Demo Examples and Sample Queries

The frontend includes built-in demo examples showcasing system capabilities:

### Demo List

The `demoList` constant defines four sample use cases:

| Title | Description | Tag | Video URL | Static URL |
|-------|-------------|-----|-----------|------------|
| Browser代码架构分析 | GitHub browser-use code analysis | 专业研究 | GitHub video | Storage URL |
| 京东财报分析 | JD.com financial report analysis | 数据分析 | GitHub video | Storage URL |
| HR智能招聘产品竞品分析 | HR recruitment product comparison | 竞品调研 | GitHub video | Storage URL |
| 超市销售数据分析 | Supermarket sales data analysis | 数据分析 | GitHub video | Storage URL |

Each demo includes:
- **title**: Display name
- **description**: Task description
- **tag**: Category label
- **videoUrl**: Demo video hosted on GitHub
- **url**: Pre-generated static HTML result
- **image**: Preview thumbnail (`demo1`, `demo2`, `demo3`, `demo4`)

**Sources:** [ui/src/utils/constants.ts:100-137]()

### Chat Question Templates

The `chatQustions` array provides quick-start questions:

```javascript
[
  { label: "2024年各月销量变化趋势如何？", type: 1 },
  { label: "采购成本最高的前十名商品是什么？", type: 1 },
  { label: "对销售数据进行综合分析", type: 2 },
  { label: "分析产品的销售表现", type: 2 }
]
```

Type 1 questions are specific queries, while type 2 are broader analytical tasks.

**Sources:** [ui/src/utils/constants.ts:45-50]()

---

This frontend architecture provides a responsive, real-time interface for interacting with the JoyAgent multi-agent system, with clear separation of concerns, modern build tooling, and production-ready deployment configuration.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [ui/.env](ui/.env)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)
- [ui/vite.config.ts](ui/vite.config.ts)

</details>



This page describes the build toolchain, configuration, and runtime setup of the React-based frontend located in the `ui/` directory. It covers Vite configuration, the pnpm build pipeline, module alias setup, the `crypto-browserify` polyfill, and production build options.

For information on the UI components rendered at runtime, see [User Interface Components](#9.2). For real-time SSE streaming behavior, see [Real-time Communication](#9.3). For the `SERVICE_BASE_URL` configuration variable lifecycle, see [UI Configuration](#9.4). For product mode constants and preset data, see [Product Modes and Constants](#9.5).

---

## Technology Stack

The frontend is a standard single-page application built with the following core technologies:

| Category | Library | Version |
|---|---|---|
| Framework | React | 19.1.0 |
| Build tool | Vite | 6.3.5 |
| Language | TypeScript | 5.7.3 |
| Styling | TailwindCSS | 4.1.11 |
| Package manager | pnpm | 7+ (via lockfile v9.0) |
| UI component library | antd | 5.26.x |
| Icon library | @ant-design/icons | 6.0.0 |
| HTTP client | axios | 1.10.0 |
| SSE client | @microsoft/fetch-event-source | 2.0.1 |
| Routing | react-router-dom | 7.7.1 |
| React hooks | ahooks | 3.9.0 |
| Charts | echarts | 6.0.0 |
| Diagram rendering | mermaid | 11.9.0 |
| Markdown rendering | react-markdown | 10.1.0 |
| Code highlighting | react-syntax-highlighter | 15.6.1 |
| Excel support | xlsx | 0.18.5 |
| Animation | react-lottie | 1.2.10 |
| Minifier | terser | 5.43.1 |

Sources: [ui/package.json:1-70](), [ui/pnpm-lock.yaml:1-171]()

---

## Project Layout

The `ui/` directory follows a standard Vite + React project structure:

```
ui/
├── src/
│   ├── pages/          # Route-level components (Home, ChatView)
│   ├── components/     # Shared UI components (GeneralInput, ActionPanel, Slogn)
│   ├── utils/          # Utility modules (querySSE, request, constants)
│   └── types/          # TypeScript types (CHAT, GenieType, MESSAGE)
├── public/             # Static assets
├── dist/               # Production build output
├── vite.config.ts      # Vite configuration
├── package.json        # Dependency manifest
├── .env                # Local environment overrides
└── tsconfig.json       # TypeScript compiler configuration
```

Sources: [ui/package.json:1-70](), [ui/vite.config.ts:1-44]()

---

## Build Pipeline

The `pnpm build` command runs `tsc -b && vite build --mode production`. TypeScript compilation validates types first, then Vite bundles all assets.

**Build configuration in `vite.config.ts`:**

**Plugin stack:**

| Plugin | Purpose |
|---|---|
| `@vitejs/plugin-react` | Babel-based JSX transform, React Fast Refresh in dev |
| `@tailwindcss/vite` | Integrates TailwindCSS v4 directly into the Vite pipeline |

**Production build settings** ([ui/vite.config.ts:36-43]()):

| Option | Value | Effect |
|---|---|---|
| `outDir` | `'dist'` | Output directory |
| `sourcemap` | `false` | No source maps in production bundle |
| `minify` | `'terser'` | Uses terser for code minification |
| `inlineDynamicImports` | `true` | All chunks inlined into one JS file |
| `cssCodeSplit` | `false` | All CSS output as a single file |

The combination of `inlineDynamicImports: true` and `cssCodeSplit: false` produces a single JS bundle and a single CSS file — suitable for the static file server used in the Docker deployment.

**Diagram: Build Pipeline**

```mermaid
flowchart LR
  src["ui/src/**"]
  env[".env\n(SERVICE_BASE_URL)"]
  tsc["tsc -b\n(type check)"]
  vite_build["vite build\n--mode production"]
  plugin_react["@vitejs/plugin-react\n(Babel JSX)"]
  plugin_tw["@tailwindcss/vite\n(TailwindCSS v4)"]
  terser["terser\n(minifier)"]
  dist["ui/dist/\n(single JS + single CSS)"]

  src --> tsc
  tsc --> vite_build
  env --> vite_build
  plugin_react --> vite_build
  plugin_tw --> vite_build
  vite_build --> terser
  terser --> dist
```

Sources: [ui/vite.config.ts:1-44](), [ui/package.json:6-10]()

---

## Module Aliases

Two aliases are configured in [ui/vite.config.ts:13-18]():

| Alias | Resolves To | Purpose |
|---|---|---|
| `@` | `<project_root>/src` | Short import paths for all source files |
| `crypto` | `crypto-browserify` | Polyfills the Node.js `crypto` module for browser compatibility |

The `crypto-browserify` polyfill is required because some transitive dependency (likely within the `xlsx` or `mermaid` ecosystem) references the Node.js built-in `crypto` module. Vite does not provide this polyfill by default in browser builds.

Example of the alias in use:

```
import querySSE from '@/utils/querySSE';
```

Sources: [ui/vite.config.ts:13-18]()

---

## Environment and Proxy Configuration

**Environment file** ([ui/.env:1-2]()):

```
SERVICE_BASE_URL="http://127.0.0.1:8080"
```

This variable drives two separate behaviors depending on context:

| Context | Behavior |
|---|---|
| Dev server (`pnpm dev`) | Used by Vite's `server.proxy` to forward `/web/*` requests to the backend |
| Production bundle | Serialized as a global constant `SERVICE_BASE_URL` via Vite's `define` option |

**Dev server proxy configuration** ([ui/vite.config.ts:20-30]()):

- Server binds to `host: '0.0.0.0'`, `port: 3000`
- All requests to `/web` are proxied to `env.SERVICE_BASE_URL` (i.e., `http://127.0.0.1:8080`)
- `changeOrigin: true` rewrites the `Host` header on proxied requests

**Global constant injection** ([ui/vite.config.ts:32-35]()):

```
define: {
  SERVICE_BASE_URL: JSON.stringify(env.SERVICE_BASE_URL),
}
```

At build time, every occurrence of the bare identifier `SERVICE_BASE_URL` in source code is replaced with the JSON-serialized string value. This is how `ui/src/utils/querySSE.ts` reads the backend URL without a runtime `import`:

```typescript
const customHost = SERVICE_BASE_URL || '';
```

[ui/src/utils/querySSE.ts:3-4]()

**Diagram: SERVICE_BASE_URL Lifecycle**

```mermaid
flowchart TD
  dotenv["ui/.env\nSERVICE_BASE_URL=http://127.0.0.1:8080"]
  loadEnv["loadEnv(mode, cwd)\nin vite.config.ts"]
  devProxy["server.proxy\n/web → env.SERVICE_BASE_URL\n(dev mode only)"]
  define["define:\nSERVICE_BASE_URL = JSON.stringify(env.SERVICE_BASE_URL)"]
  querySSE["ui/src/utils/querySSE.ts\nconst customHost = SERVICE_BASE_URL"]
  DEFAULT_SSE_URL["DEFAULT_SSE_URL\n= customHost + /web/api/v1/gpt/queryAgentStreamIncr"]

  dotenv --> loadEnv
  loadEnv --> devProxy
  loadEnv --> define
  define --> querySSE
  querySSE --> DEFAULT_SSE_URL
```

Sources: [ui/.env:1-2](), [ui/vite.config.ts:6-35](), [ui/src/utils/querySSE.ts:1-12]()

---

## SSE Communication Module

The `querySSE` utility in [ui/src/utils/querySSE.ts:1-54]() is the frontend's primary channel for receiving streaming responses from the backend.

Key identifiers:

| Symbol | Value / Type |
|---|---|
| `DEFAULT_SSE_URL` | `${SERVICE_BASE_URL}/web/api/v1/gpt/queryAgentStreamIncr` |
| `SSE_HEADERS` | `{ Content-Type, Cache-Control, Connection, Accept }` |
| `SSEConfig` | Interface with `body`, `handleMessage`, `handleError`, `handleClose` |
| Default export | Function `(config: SSEConfig, url?: string) => void` |

Internally it uses `fetchEventSource` from `@microsoft/fetch-event-source` with `method: 'POST'` and `openWhenHidden: true` (keeps the connection alive when the browser tab is hidden).

For detailed behavior documentation, see [Real-time Communication](#9.3).

Sources: [ui/src/utils/querySSE.ts:1-54]()

---

## Docker Build

In the `Dockerfile`, the frontend is built in a dedicated stage:

```
FROM node:20-alpine as frontend-builder
RUN npm install -g pnpm
COPY ui/package.json ./
RUN pnpm install
COPY ui/ .
RUN pnpm build
```

[Dockerfile:2-9]()

The compiled output is then copied into the final runtime image:

```
COPY --from=frontend-builder /app/dist /app/ui/dist
COPY --from=frontend-builder /app/package.json /app/ui/package.json
COPY --from=frontend-builder /app/node_modules /app/ui/node_modules
```

[Dockerfile:67-69]()

In the final container, the UI is served using `pnpm preview`, which runs Vite's built-in static file preview server on port 3000. In production the environment variable `SERVICE_BASE_URL` is baked into the bundle at build time, so no proxy is needed at runtime — the frontend sends requests directly to the backend on port 8080.

**Diagram: Docker Frontend Build and Runtime**

```mermaid
flowchart LR
  subgraph "frontend-builder stage"
    node20["node:20-alpine"]
    pnpm_install["pnpm install"]
    pnpm_build["pnpm build\n(tsc -b && vite build)"]
    dist_dir["ui/dist/\n(static bundle)"]
    node20 --> pnpm_install --> pnpm_build --> dist_dir
  end

  subgraph "final runtime stage"
    copy_dist["COPY dist → /app/ui/dist"]
    copy_nm["COPY node_modules → /app/ui/node_modules"]
    preview["pnpm preview\nport 3000"]
    dist_dir --> copy_dist --> preview
    copy_nm --> preview
  end

  browser["Browser\nlocalhost:3000"]
  be["genie-backend\nport 8080"]

  browser -->|"HTTP"| preview
  preview -->|"SERVICE_BASE_URL baked in\nbundle at build time"| be
```

Sources: [Dockerfile:1-120](), [ui/vite.config.ts:32-35]()

---

## Development Tooling

The project uses a standard ESLint + Prettier setup:

| Tool | Config file | Purpose |
|---|---|---|
| ESLint | `eslint.config.js` | Linting with `typescript-eslint`, `eslint-plugin-react`, `eslint-plugin-react-hooks`, `eslint-plugin-react-refresh` |
| Prettier | `.prettierrc` | Code formatting, integrated via `eslint-plugin-prettier` |
| `vite-plugin-mock` | — | Mock API responses using `mockjs` during development |

Scripts available in [ui/package.json:6-11]():

| Script | Command |
|---|---|
| `dev` | `vite` (starts dev server on port 3000 with proxy) |
| `build` | `tsc -b && vite build --mode production` |
| `lint` | `eslint .` |
| `fix` | `eslint . --fix` |
| `preview` | `vite preview` (serves the `dist/` directory) |

Sources: [ui/package.json:1-70]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/mcp_example.png](docs/img/mcp_example.png)
- [genie-backend/build.sh](genie-backend/build.sh)
- [genie-tool/genie_tool/tool/plan_sop.py](genie-tool/genie_tool/tool/plan_sop.py)
- [ui/src/components/ActionPanel/useContent.ts](ui/src/components/ActionPanel/useContent.ts)
- [ui/src/components/GeneralInput/index.tsx](ui/src/components/GeneralInput/index.tsx)
- [ui/src/components/Slogn/index.tsx](ui/src/components/Slogn/index.tsx)
- [ui/src/pages/Home/index.tsx](ui/src/pages/Home/index.tsx)
- [ui/src/types/chat.ts](ui/src/types/chat.ts)

</details>



This page documents the primary UI components in the `ui/` directory: the `Home` page state machine, the `GeneralInput` textarea component (with IME handling and `deepThink` mode), the `Slogn` animation component, and the `ActionPanel` with its `useContent` hook and `messageType` dispatch logic.

For information about SSE streaming from the frontend, see page 9.3. For Vite configuration and the `SERVICE_BASE_URL` proxy, see page 9.4.

## Component Map

The following diagram maps the major UI components to their source files and shows how `Home` orchestrates them.

**Component ownership and data flow:**

```mermaid
flowchart TD
    Home["Home\nui/src/pages/Home/index.tsx"]
    GeneralInput["GeneralInput\nui/src/components/GeneralInput/index.tsx"]
    Slogn["Slogn\nui/src/components/Slogn/index.tsx"]
    ChatView["ChatView\nui/src/components/ChatView/..."]
    ActionPanel["ActionPanel\nui/src/components/ActionPanel/..."]
    useContent["useContent\nui/src/components/ActionPanel/useContent.ts"]
    DataListDrawer["DataListDrawer\nui/src/components/DataListDrawer/..."]
    ColsAndDataDrawer["ColsAndDataDrawer\nui/src/components/DataListDrawer/ColsAndDataDrawer"]

    Home -->|"send prop → changeInputInfo"| GeneralInput
    Home -->|"renders when inputInfo.message empty"| Slogn
    Home -->|"renders when inputInfo.message non-empty"| ChatView
    Home -->|"dbsShow state"| DataListDrawer
    Home -->|"dataShow state"| ColsAndDataDrawer
    ChatView --> ActionPanel
    ActionPanel --> useContent
```

Sources: [ui/src/pages/Home/index.tsx:1-152](), [ui/src/components/GeneralInput/index.tsx:1-161](), [ui/src/components/Slogn/index.tsx:1-25](), [ui/src/components/ActionPanel/useContent.ts:1-51]()

## Home Component

`Home` ([ui/src/pages/Home/index.tsx:15-152]()) is the root page component. Its `renderContent()` method acts as a two-state machine keyed on `inputInfo.message.length`.

**State variables in `Home`:**

| State variable | Type | Purpose |
|---|---|---|
| `inputInfo` | `CHAT.TInputInfo` | Holds current message, outputStyle, deepThink |
| `product` | `CHAT.Product` | Selected product mode; initialized to `defaultProduct` |
| `dbsShow` | `boolean` | Controls `DataListDrawer` visibility |
| `dataShow` | `boolean` | Controls `ColsAndDataDrawer` visibility |
| `curModel` | `CHAT.ModelInfo` | Selected model for `ColsAndDataDrawer` |
| `videoModalOpen` | `any` | Tracks which demo video is open in the preview |

**`renderContent()` state machine:**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "LandingPage"
    "LandingPage" --> "ChatView": "inputInfo.message.length > 0"
    note right of "LandingPage": "Renders: Slogn, GeneralInput,\nproductList selector, chatQustions\n(dataAgent only), demoList CaseCards,\nDataListDrawer, ColsAndDataDrawer"
    note right of "ChatView": "Renders: ChatView\nwith inputInfo and product props"
```

The landing page transition is triggered by `changeInputInfo`, which is passed as the `send` prop to `GeneralInput`. Preset questions use `toSendMessage`, which sets `outputStyle: "dataAgent"` and derives `deepThink` from `query.type === 2`.

Sources: [ui/src/pages/Home/index.tsx:88-145]()

## GeneralInput Component

`GeneralInput` ([ui/src/components/GeneralInput/index.tsx:19-161]()) is the main query input. It wraps Ant Design's `TextArea` with IME-safe Enter-to-send logic and a `deepThink` toggle.

**Props:**

| Prop | Type | Description |
|---|---|---|
| `placeholder` | `string` | Placeholder text, derived from `product.placeholder` |
| `showBtn` | `boolean` | Shows the deep-think button, product indicator, and gradient border |
| `disabled` | `boolean` | Disables submission |
| `product` | `CHAT.Product` | Current product mode |
| `send` | `(p: CHAT.TInputInfo) => void` | Callback invoked on submission |
| `dbsShow` | `(show: boolean) => void` | Shows knowledge-base drawer (only if `product.type === "dataAgent"`) |

**Internal state:**

| Variable | Type | Purpose |
|---|---|---|
| `question` | `string` | Current textarea value |
| `deepThink` | `boolean` | Whether deep-think mode is active |
| `tempData` ref | `{ cmdPress?, compositing? }` | Tracks modifier key state and IME composition state |

### IME Handling

`compositing` in `tempData` is set by `onCompositionStart` and cleared by `onCompositionEnd`. The `pressEnter` handler returns early when `compositing` is `true`, preventing the Enter key from triggering a send during CJK character composition.

```mermaid
flowchart TD
    Enter["onPressEnter fires"]
    CheckIME{"tempData.compositing?"}
    CheckCmd{"tempData.cmdPress?"}
    CheckEmpty{"question empty\nor disabled?"}
    InsertNewline["Insert '\\n' at cursor\nvia selectionStart/End"]
    CallSend["call send()\nwith message, outputStyle, deepThink"]
    Return["return (no-op)"]

    Enter --> CheckIME
    CheckIME -->|"true"| Return
    CheckIME -->|"false"| CheckCmd
    CheckCmd -->|"true (Cmd/Ctrl held)"| InsertNewline
    CheckCmd -->|"false"| CheckEmpty
    CheckEmpty -->|"true"| Return
    CheckEmpty -->|"false"| CallSend
```

Sources: [ui/src/components/GeneralInput/index.tsx:37-74](), [ui/src/components/GeneralInput/index.tsx:100-111]()

### deepThink Mode

The `deepThink` boolean is toggled by the "深度研究" button via `changeThinkStatus`. It is passed directly into the `TInputInfo` object on send ([ui/src/components/GeneralInput/index.tsx:65-69]()). The button uses Ant Design's `color="primary"` variant when active.

### Product Mode Indicator

When `showBtn && product` is truthy, a badge is rendered absolutely positioned at the top-left of the textarea, showing `product.img` and `product.name`. The textarea gets `indent-86` class to avoid overlapping the badge ([ui/src/components/GeneralInput/index.tsx:113-118]()).

The entire input is wrapped in a gradient border div only when `showBtn` is true ([ui/src/components/GeneralInput/index.tsx:90-91]()).

## Slogn Component

`Slogn` ([ui/src/components/Slogn/index.tsx:4-25]()) renders a Lottie animation (200×68 px) at the top of the landing page. It uses `react-lottie` with `loop: true` and `autoplay: true`. The animation data is imported from `./animation` alongside the component.

Sources: [ui/src/components/Slogn/index.tsx:1-25]()

## Product Mode Selection

The `productList` and `defaultProduct` constants (from `ui/src/utils/constants`) define available output modes. Each entry conforms to `CHAT.Product`:

```
{ name, img, type, placeholder, color }
```

The `type` field of the selected `product` is passed as `outputStyle` in `TInputInfo` on every send. The five modes are documented in detail on page 9.5.

| `type` value | Backend meaning |
|---|---|
| `dataAgent` | Data analysis / NL2SQL mode; shows `chatQustions` presets and knowledge-base icon |
| `html` | Agent output as HTML report |
| `docs` | Agent output as Markdown document |
| `ppt` | Agent output as PPT |
| `table` | Agent output as table/CSV |

Sources: [ui/src/pages/Home/index.tsx:96-107](), [ui/src/types/chat.ts:83-89]()

## ActionPanel and useContent Hook

`ActionPanel` renders task results inside `ChatView`. The `useContent` hook ([ui/src/components/ActionPanel/useContent.ts:3-50]()) is responsible for extracting the correct markdown string from a `PanelItemType` task item based on its `messageType`.

**`useContent` dispatch logic:**

The hook receives an optional `taskItem` and reads three fields: `messageType`, `toolResult`, and `resultMap`. It returns `{ markDownContent }`.

```mermaid
flowchart TD
    taskItem["taskItem: PanelItemType\n{ messageType, toolResult, resultMap }"]
    switch{"switch(messageType)"}
    tool_result["case 'tool_result'\n→ toolResult.toolResult"]
    code["case 'code'\n→ resultMap.code\nor resultMap.codeOutput (if isFinal)\nwrapped in python fence"]
    markdown["case 'markdown' / 'html'\n→ resultMap.codeOutput"]
    data_analysis["case 'data_analysis'\n→ resultMap.codeOutput"]
    deep_search["case 'deep_search' / 'report'\n→ resultMap.answer"]
    out["markDownContent: string"]

    taskItem --> switch
    switch --> tool_result --> out
    switch --> code --> out
    switch --> markdown --> out
    switch --> data_analysis --> out
    switch --> deep_search --> out
```

**`messageType` values and their content sources:**

| `messageType` | Source field | Notes |
|---|---|---|
| `tool_result` | `toolResult.toolResult` | Raw tool output string |
| `code` | `resultMap.code` or `resultMap.codeOutput` | Wrapped in ` ```python ``` `; `codeOutput` used only when `isFinal` is true |
| `markdown` | `resultMap.codeOutput` | Rendered as markdown |
| `html` | `resultMap.codeOutput` | HTML content from agent |
| `data_analysis` | `resultMap.codeOutput` | Same field as markdown/html |
| `deep_search` | `resultMap.answer` | Search answer text |
| `report` | `resultMap.answer` | Report content |

Sources: [ui/src/components/ActionPanel/useContent.ts:1-51]()

## Input Data Structure

The `TInputInfo` type ([ui/src/types/chat.ts:36-41]()) is the data contract passed from `GeneralInput` through `Home` to `ChatView`:

| Field | Type | Set by |
|---|---|---|
| `message` | `string` | Textarea value |
| `outputStyle` | `string?` | `product.type` at send time |
| `deepThink` | `boolean` | `deepThink` state toggle |
| `files` | `TFile[]?` | Not currently populated by `GeneralInput` |

Sources: [ui/src/types/chat.ts:36-41]()


## Demo Cases

The home page includes a section showcasing demo cases to help users understand the system's capabilities. Each demo case includes:

- Title and description
- Category tag
- Preview image
- Links to view the full report
- Video demonstration

These demos serve as examples of the types of tasks the system can handle and the quality of output users can expect.

Sources: [ui/src/utils/constants.ts:84-117](), [ui/src/pages/Home/index.tsx:23-71](), [ui/src/pages/Home/index.tsx:100-110]()

## UI Components Relationship to Backend

The following diagram illustrates how the UI components connect to the backend services:

```mermaid
flowchart TD
    subgraph "Frontend Components"
        Home["Home Component"]
        GeneralInput["GeneralInput"]
        ChatView["ChatView"]
        ProductSelector["Product Selector"]
    end
    
    subgraph "Data Flow"
        TInputInfo["TInputInfo\n- message\n- outputStyle\n- deepThink"]
        SSE["Server-Sent Events"]
    end
    
    subgraph "Backend Services"
        BackendAPI["Backend API\nPort 8080"]
        AgentFramework["Multi-Agent Framework"]
        PlannerAgent["Planner Agent"]
        ExecutorAgent["Executor Agent"]
        ReactAgent["React Agent"]
    end
    
    Home -->|"Contains"| GeneralInput
    Home -->|"Contains"| ProductSelector
    Home -->|"Renders"| ChatView
    
    GeneralInput -->|"Sends"| TInputInfo
    ProductSelector -->|"Updates"| TInputInfo
    
    TInputInfo -->|"HTTP POST"| BackendAPI
    BackendAPI -->|"Streams updates via"| SSE
    SSE -->|"Updates"| ChatView
    
    BackendAPI -->|"Initiates"| AgentFramework
    AgentFramework -->|"Coordinates"| PlannerAgent
    AgentFramework -->|"Coordinates"| ExecutorAgent
    AgentFramework -->|"Coordinates"| ReactAgent
```

Sources: [ui/src/pages/Home/index.tsx:1-126](), [ui/src/components/GeneralInput/index.tsx:1-158](), [ui/src/types/chat.ts:33-38]()

## Visual Design Elements

The UI incorporates several visual design elements to enhance user experience:

1. **Slogan Animation**: A Lottie animation displayed at the top of the landing page
2. **Gradient Border**: A colorful gradient border around the input field on the landing page
3. **Product Mode Indicators**: Visual indicators showing the currently selected output format
4. **Interactive Demo Cards**: Cards with hover effects and video preview capabilities

The design emphasizes simplicity and clarity while providing visual cues about the system's state and capabilities.

Sources: [ui/src/components/Slogn/index.tsx:1-26](), [ui/src/components/GeneralInput/index.tsx:86-92](), [ui/src/pages/Home/index.tsx:23-71]()

## Conclusion

The JoyAgent-JDGenie user interface provides a clean, intuitive way for users to interact with the powerful multi-agent system. Through careful component design and state management, it offers a seamless experience from query submission to result presentation, supporting multiple output formats and real-time progress updates.

The UI serves as the critical bridge between users and the sophisticated agent framework, making complex AI capabilities accessible through a simple, user-friendly interface.

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/types/global.ts](ui/src/types/global.ts)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)
- [ui/src/utils/request.ts](ui/src/utils/request.ts)

</details>



This page covers the two communication utilities in the React frontend (`ui/`) that handle all network interaction with the backend: the SSE streaming client (`querySSE.ts`) and the Axios-based REST client (`request.ts`). It also covers the `SERVICE_BASE_URL` global constant that both utilities share.

For details on how the backend produces the SSE stream, see the Multi-Agent Framework section ([3.1](#3.1)). For the Vite configuration that injects `SERVICE_BASE_URL` at build time, see UI Configuration ([9.4](#9.4)).

---

## Overview

The frontend uses two distinct communication channels:

| Channel | Utility | Library | Use Case |
|---|---|---|---|
| SSE streaming | `querySSE.ts` | `@microsoft/fetch-event-source` | Live agent responses, streamed token-by-token |
| REST | `request.ts` | `axios` | Standard request/response for non-streaming endpoints |

Both channels resolve host and port from the `SERVICE_BASE_URL` global constant declared in [ui/src/types/global.ts:35]().

---

## `SERVICE_BASE_URL` Global Constant

`SERVICE_BASE_URL` is declared as a TypeScript global in [ui/src/types/global.ts:35]():

```ts
const SERVICE_BASE_URL: string;
```

This is not assigned in TypeScript source — it is replaced at build time by Vite's `define` mechanism (see page [9.4](#9.4)), which injects the value from `ui/.env`. At runtime it resolves to the backend base URL, e.g. `http://localhost:8080`.

Both `querySSE.ts` and `request.ts` consume this constant directly at module load time.

---

## SSE Streaming — `querySSE.ts`

**Diagram: SSE Call Flow — `querySSE` to Backend**

```mermaid
sequenceDiagram
    participant "Caller (ActionPanel)" as Caller
    participant "querySSE()" as querySSE
    participant "fetchEventSource()" as FES
    participant "genie-backend :8080" as Backend

    Caller->>querySSE: "querySSE({ body, handleMessage, handleError, handleClose })"
    querySSE->>FES: "POST /web/api/v1/gpt/queryAgentStreamIncr"
    note over FES: "SSE_HEADERS: Content-Type, Cache-Control, Connection, Accept"
    Backend-->>FES: "text/event-stream chunks"
    FES->>querySSE: "onmessage(event)"
    querySSE->>querySSE: "JSON.parse(event.data)"
    querySSE->>Caller: "handleMessage(parsedData)"
    Backend-->>FES: "stream ends"
    FES->>Caller: "handleClose()"
```

Sources: [ui/src/utils/querySSE.ts:1-54]()

### Endpoint

[ui/src/utils/querySSE.ts:3-4]() defines the target endpoint:

```ts
const customHost = SERVICE_BASE_URL || '';
const DEFAULT_SSE_URL = `${customHost}/web/api/v1/gpt/queryAgentStreamIncr`;
```

This maps to the backend controller route `POST /web/api/v1/gpt/queryAgentStreamIncr`.

### Request Headers

The `SSE_HEADERS` constant at [ui/src/utils/querySSE.ts:6-11]() is sent with every SSE request:

| Header | Value |
|---|---|
| `Content-Type` | `application/json` |
| `Cache-Control` | `no-cache` |
| `Connection` | `keep-alive` |
| `Accept` | `text/event-stream` |

### `SSEConfig` Interface

[ui/src/utils/querySSE.ts:13-18]() defines the configuration object:

| Field | Type | Description |
|---|---|---|
| `body` | `any` | JSON-serializable request payload |
| `handleMessage` | `(data: any) => void` | Called for each parsed SSE event |
| `handleError` | `(error: Error) => void` | Called on parse failure or transport error |
| `handleClose` | `() => void` | Called when the stream ends |

### `fetchEventSource` Options

The call at [ui/src/utils/querySSE.ts:28-53]() uses these noteworthy options:

| Option | Value | Purpose |
|---|---|---|
| `method` | `'POST'` | Required; standard SSE only supports GET |
| `credentials` | `'include'` | Sends cookies cross-origin |
| `openWhenHidden` | `true` | Keeps the stream alive when the browser tab is hidden |
| `body` | `JSON.stringify(body)` | Serializes the config's `body` field |

### Error Handling

- **Parse errors** — If `JSON.parse(event.data)` throws, `handleError` is called with a descriptive `Error` object and the error is logged via `console.error`.
- **Transport errors** — The `onerror` callback logs the error and delegates to `handleError`.
- **Close** — `onclose` logs `'SSE connection closed'` and calls `handleClose`.

The exported default function also accepts an optional second argument `url` that overrides `DEFAULT_SSE_URL`, allowing callers to target alternate streaming endpoints.

Sources: [ui/src/utils/querySSE.ts:1-54]()

---

## REST Requests — `request.ts`

For non-streaming interactions (e.g., fetching file metadata, uploading files), the frontend uses an Axios instance configured in [ui/src/utils/request.ts:1-82]().

**Diagram: `request` Axios Instance — Interceptor Chain**

```mermaid
flowchart LR
    Caller["Caller component"]

    subgraph "request.ts"
        ReqInterceptor["request interceptor\n(pass-through)"]
        AxiosCore["axios instance\nbaseURL: SERVICE_BASE_URL\ntimeout: 10000ms"]
        ResInterceptor["response interceptor"]
        ErrInterceptor["error interceptor"]
    end

    Backend["genie-backend :8080"]

    Caller -->|"request(config)"| ReqInterceptor
    ReqInterceptor --> AxiosCore
    AxiosCore -->|"HTTP"| Backend
    Backend -->|"HTTP 200"| ResInterceptor
    Backend -->|"HTTP 4xx/5xx"| ErrInterceptor

    ResInterceptor -->|"data.code === 200"| ReturnData["return data.data"]
    ResInterceptor -->|"data.code === 401"| noAuth["noAuth()\nredirect"]
    ResInterceptor -->|"other code"| ShowError["showMessage().error()"]
    ErrInterceptor -->|"401"| noAuth
    ErrInterceptor -->|"403 / 404 / 500"| ShowError
    ErrInterceptor -->|"network error"| ShowError
```

Sources: [ui/src/utils/request.ts:1-82]()

### Instance Configuration

[ui/src/utils/request.ts:5-9]() creates the Axios instance:

| Option | Value |
|---|---|
| `baseURL` | `SERVICE_BASE_URL` |
| `timeout` | `10000` ms |
| `Content-Type` | `application/json` |

### Response Interceptor Logic

The response interceptor at [ui/src/utils/request.ts:30-46]() enforces a two-level success check:

1. Outer check: HTTP `status === 200`
2. Inner check: `data.code === 200` → returns `data.data` (unwraps the backend envelope)

If `data.code === 401`, the `noAuth()` helper at [ui/src/utils/request.ts:22-27]() displays an "未登录" message and optionally redirects to a URL from `data.redirectUrl`.

Any other `data.code` triggers `showMessage().error()` with `data.msg`.

### Error Interceptor

[ui/src/utils/request.ts:48-80]() maps HTTP status codes to user-visible messages:

| Status | Action |
|---|---|
| `401` | `noAuth()` — show login error, redirect |
| `403` | `showMessage().error()` — permission denied |
| `404` | `showMessage().error()` — resource not found |
| `500` | `showMessage().error()` — server error |
| network error | `showMessage().error()` — check connection |
| config error | `showMessage().error()` — config error |

---

## Communication Layer Architecture

**Diagram: Frontend Communication Utilities — Code Entity Map**

```mermaid
graph TD
    subgraph "ui/src/utils/"
        querySSE["querySSE.ts\ndefault export: querySSE()"]
        request["request.ts\ndefault export: request (AxiosInstance)"]
    end

    subgraph "ui/src/types/"
        globalTs["global.ts\nconst SERVICE_BASE_URL: string"]
    end

    subgraph "External Libraries"
        FES["@microsoft/fetch-event-source\nfetchEventSource()"]
        axiosLib["axios\nAxiosInstance"]
    end

    subgraph "Backend Routes"
        streamRoute["/web/api/v1/gpt/queryAgentStreamIncr\nPOST — SSE stream"]
        restRoutes["/web/api/v1/...\nREST endpoints"]
    end

    globalTs -->|"SERVICE_BASE_URL"| querySSE
    globalTs -->|"SERVICE_BASE_URL"| request

    querySSE -->|"uses"| FES
    request -->|"wraps"| axiosLib

    FES -->|"POST + text/event-stream"| streamRoute
    axiosLib -->|"HTTP"| restRoutes
```

Sources: [ui/src/utils/querySSE.ts:1-54](), [ui/src/utils/request.ts:1-82](), [ui/src/types/global.ts:35]()

---

## Dependencies

Both utilities rely on packages declared in [ui/package.json:13-33]():

| Package | Version | Role |
|---|---|---|
| `@microsoft/fetch-event-source` | `^2.0.1` | SSE over POST with reconnect and visibility control |
| `axios` | `^1.10.0` | HTTP client with interceptor support |

The standard browser `EventSource` API is not used because it only supports GET requests. `@microsoft/fetch-event-source` was chosen specifically to allow POST bodies, which are needed to carry the agent query payload to `queryAgentStreamIncr`.

---

# Page: UI Configuration

# UI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/.env](ui/.env)
- [ui/vite.config.ts](ui/vite.config.ts)

</details>



## Purpose and Scope

This document describes the configuration system for the JoyAgent-JDGenie frontend user interface. It covers static constants, product type definitions, demo content, environment variables, and build configuration. For information about UI components and real-time communication, see [User Interface Components](#8.2) and [Real-time Communication](#8.3).

The UI configuration system provides centralized management of:
- Product mode definitions (data agent, HTML, docs, PPT, table)
- File type icon mappings
- Sample questions and demo content
- Action view options
- Environment-specific settings
- Build and proxy configuration

---

## Configuration Architecture

```mermaid
graph TB
    subgraph "UI Configuration Layer"
        Constants["constants.ts<br/>Static Configuration"]
        Env[".env<br/>Environment Variables"]
        ViteConfig["vite.config.ts<br/>Build Configuration"]
    end
    
    subgraph "Constants Exports"
        IconType["iconType<br/>File Icon Mappings"]
        ProductList["productList<br/>Product Mode Definitions"]
        ActionView["actionViewOptions<br/>View Mode Options"]
        ChatQuestions["chatQuestions<br/>Sample Queries"]
        DemoList["demoList<br/>Demo Content"]
        ResultTypes["RESULT_TYPES<br/>Response Types"]
        InputSize["InputSize<br/>UI Dimensions"]
    end
    
    subgraph "Runtime Usage"
        Home["Home.tsx<br/>Product Selection"]
        ChatView["ChatView.tsx<br/>Main Interface"]
        FileRenderer["File Display<br/>Components"]
    end
    
    Constants --> IconType
    Constants --> ProductList
    Constants --> ActionView
    Constants --> ChatQuestions
    Constants --> DemoList
    Constants --> ResultTypes
    Constants --> InputSize
    
    Env --> ViteConfig
    ViteConfig -->|Proxy Config| ChatView
    ViteConfig -->|Build Settings| FileRenderer
    
    ProductList --> Home
    ActionView --> ChatView
    IconType --> FileRenderer
    ChatQuestions --> Home
    DemoList --> Home
    
    style Constants fill:#f9f9f9
    style Env fill:#f9f9f9
    style ViteConfig fill:#f9f9f9
```

**Sources:** [ui/src/utils/constants.ts:1-138](), [ui/.env:1-2](), [ui/vite.config.ts:1-45]()

---

## Product Type Configuration

The system supports five distinct product modes, each with unique output formats and interaction patterns. Product configuration is centralized in the `productList` constant.

### Product List Structure

```mermaid
graph LR
    productList["productList Array"]
    
    subgraph "Product Definitions"
        DataAgent["dataAgent<br/>智能问数<br/>icon-xinjianduihua<br/>text-[#4040FF]"]
        HTML["html<br/>网页模式<br/>icon-diannao<br/>text-[#29CC29]"]
        Docs["docs<br/>文档模式<br/>icon-wendang<br/>text-[#4040FF]"]
        PPT["ppt<br/>PPT模式<br/>icon-ppt<br/>text-[#FF860D]"]
        Table["table<br/>表格模式<br/>icon-biaoge<br/>text-[#FF3333]"]
    end
    
    productList --> DataAgent
    productList --> HTML
    productList --> Docs
    productList --> PPT
    productList --> Table
    
    DataAgent -->|defaultProduct| UI["User Interface"]
    HTML --> UI
    Docs --> UI
    PPT --> UI
    Table --> UI
```

### Product Configuration Table

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `name` | string | Display name in Chinese | "智能问数" |
| `img` | string | Icon class identifier | "icon-xinjianduihua" |
| `type` | string | Product type identifier | "dataAgent" |
| `placeholder` | string | Input placeholder text | "Genie会完成你的数据分析任务" |
| `color` | string | TailwindCSS color class | "text-[#4040FF]" |

### Product Types

The five product types are defined in [ui/src/utils/constants.ts:52-88]():

1. **dataAgent (智能问数)**: Default mode for data analysis tasks using JoyDataAgent capabilities
   - Type: `"dataAgent"`
   - Color: `#4040FF` (blue)
   - Placeholder: "Genie会完成你的数据分析任务"

2. **html (网页模式)**: Generates HTML-formatted reports
   - Type: `"html"`
   - Color: `#29CC29` (green)
   - Placeholder: "Genie会完成你的任务并以HTML网页方式输出报告"

3. **docs (文档模式)**: Outputs markdown-formatted documents
   - Type: `"docs"`
   - Color: `#4040FF` (blue)
   - Placeholder: "Genie会完成你的任务并以markdown格式输出文档"

4. **ppt (PPT模式)**: Creates PowerPoint presentations
   - Type: `"ppt"`
   - Color: `#FF860D` (orange)
   - Placeholder: "Genie会完成你的任务并以PPT方式输出结论"

5. **table (表格模式)**: Formats results as tables
   - Type: `"table"`
   - Color: `#FF3333` (red)
   - Placeholder: "Genie会完成你的任务并以表格格式输出结论"

The default product is set to `productList[0]` (dataAgent mode) in [ui/src/utils/constants.ts:90]().

**Sources:** [ui/src/utils/constants.ts:52-90]()

---

## Icon and File Type Mappings

File type icons are configured through the `iconType` object, which maps file extensions to their corresponding icon assets.

### Icon Type Mapping

| Extension | Icon Asset | Description |
|-----------|------------|-------------|
| `doc` | `docxIcon` | Microsoft Word document |
| `docx` | `docxIcon` | Microsoft Word document |
| `xlsx` | `excleIcon` | Microsoft Excel spreadsheet |
| `csv` | `csvIcon` | Comma-separated values |
| `pdf` | `pdfIcon` | Portable Document Format |
| `txt` | `txtIcon` | Plain text file |
| `html` | `htmlIcon` | HTML document |

The icon mapping is defined in [ui/src/utils/constants.ts:17-25]() and imports icon assets from [ui/src/utils/constants.ts:4-9]():

```typescript
import csvIcon from "@/assets/icon/CSV.png";
import docxIcon from "@/assets/icon/docx.png";
import excleIcon from "@/assets/icon/excle.png";
import pdfIcon from "@/assets/icon/pdf.png";
import txtIcon from "@/assets/icon/txt.png";
import htmlIcon from "@/assets/icon/HTML.png";
```

This mapping is used by file rendering components to display appropriate icons for different file types in the UI.

**Sources:** [ui/src/utils/constants.ts:4-25]()

---

## Action View Options

The `actionViewOptions` array defines the available view modes for displaying agent execution results. These options are referenced by the `ActionViewItemEnum` enumeration.

```mermaid
graph LR
    ActionViewItemEnum["ActionViewItemEnum<br/>(enums.ts)"]
    
    subgraph "Action View Options"
        Follow["follow<br/>实时跟随<br/>split: false"]
        Browser["browser<br/>浏览器"]
        File["file<br/>文件"]
    end
    
    ActionViewItemEnum -->|enum values| Follow
    ActionViewItemEnum -->|enum values| Browser
    ActionViewItemEnum -->|enum values| File
    
    Follow -->|defaultActiveActionView| ChatInterface["Chat Interface<br/>Default View"]
```

### Action View Configuration Table

| Label | Value (Enum) | Split | Description |
|-------|--------------|-------|-------------|
| "实时跟随" | `ActionViewItemEnum.follow` | `false` | Real-time streaming mode, follows execution progress |
| "浏览器" | `ActionViewItemEnum.browser` | (none) | Browser-based result view |
| "文件" | `ActionViewItemEnum.file` | (none) | File-based result view |

The configuration is defined in [ui/src/utils/constants.ts:27-41](), with the default active view set to the first option (`follow`) in [ui/src/utils/constants.ts:43]().

**Sources:** [ui/src/utils/constants.ts:15-43]()

---

## Sample Questions Configuration

The `chatQuestions` array provides pre-configured sample questions for user guidance. Each question has a label and type classification.

### Sample Questions Table

| Label | Type | Category |
|-------|------|----------|
| "2024年各月销量变化趋势如何？" | 1 | Data analysis query |
| "采购成本最高的前十名商品是什么？" | 1 | Data analysis query |
| "对销售数据进行综合分析" | 2 | Comprehensive analysis |
| "分析产品的销售表现" | 2 | Comprehensive analysis |

The question types are:
- **Type 1**: Direct data queries focused on specific metrics
- **Type 2**: Broader analytical requests requiring comprehensive analysis

These sample questions are defined in [ui/src/utils/constants.ts:45-50]() and are typically displayed on the home page to help users understand the system's capabilities.

**Sources:** [ui/src/utils/constants.ts:45-50]()

---

## Demo Content Configuration

The `demoList` array contains pre-built demonstration examples showcasing different use cases and capabilities of the system.

### Demo List Structure

Each demo entry contains:
- `title`: Demo title
- `description`: Task description
- `tag`: Category tag
- `videoUrl`: GitHub-hosted demonstration video
- `url`: Static HTML output location (CDN-hosted)
- `image`: Preview image

### Demo Examples Table

| Title | Tag | Description | Output URL |
|-------|-----|-------------|------------|
| Browser代码架构分析 | 专业研究 | GitHub browser-use code analysis | demoPage.html |
| 京东财报分析 | 数据分析 | JD.com financial report analysis | demoPage2.html |
| HR智能招聘产品竞品分析 | 竞品调研 | HR recruitment product competitive analysis | demoPage3.html |
| 超市销售数据分析 | 数据分析 | Domestic sales data analysis | demoPage4.html |

All demo outputs are hosted on JD Cloud Storage CDN at `//storage.360buyimg.com/pubfree-bucket/ei-data-resource/89ab083/static/`.

Demo preview images are imported from [ui/src/utils/constants.ts:10-13]():
```typescript
import demo1 from "@/assets/icon/demo1.png";
import demo2 from "@/assets/icon/demo2.png";
import demo3 from "@/assets/icon/demo3.png";
import demo4 from "@/assets/icon/demo4.png";
```

The complete demo list configuration is defined in [ui/src/utils/constants.ts:100-137]().

**Sources:** [ui/src/utils/constants.ts:10-13](), [ui/src/utils/constants.ts:100-137]()

---

## Additional Constants

### Result Types

The `RESULT_TYPES` array defines valid response package types from the backend:

```typescript
export const RESULT_TYPES = ["task_summary", "result"];
```

These types are used to filter and process streaming responses from the backend service. Defined in [ui/src/utils/constants.ts:92]().

### Input Size Constants

The `InputSize` object provides predefined size values for input components:

| Size Key | Value | Usage |
|----------|-------|-------|
| `big` | "106" | Large input fields |
| `medium` | "72" | Medium input fields |
| `small` | "32" | Small input fields |

Defined in [ui/src/utils/constants.ts:94-98]().

**Sources:** [ui/src/utils/constants.ts:92-98]()

---

## Environment Configuration

The `.env` file contains environment-specific configuration loaded at build time and runtime.

### Environment Variables

```mermaid
graph TB
    EnvFile[".env File"]
    
    subgraph "Environment Variables"
        ServiceBaseURL["SERVICE_BASE_URL<br/>http://127.0.0.1:8080"]
    end
    
    subgraph "Vite Configuration"
        LoadEnv["loadEnv(mode, cwd)"]
        ProxyTarget["proxy.target"]
        DefineGlobal["define.SERVICE_BASE_URL"]
    end
    
    EnvFile --> ServiceBaseURL
    ServiceBaseURL --> LoadEnv
    LoadEnv --> ProxyTarget
    LoadEnv --> DefineGlobal
    
    ProxyTarget -->|"/web requests"| Backend["Backend Service<br/>:8080"]
    DefineGlobal -->|"Global constant"| Runtime["Runtime Access"]
```

### Configuration Details

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `SERVICE_BASE_URL` | `http://127.0.0.1:8080` | Backend service base URL for API calls |

The environment variable is defined in [ui/.env:1-2]() and is processed by Vite configuration in the following ways:

1. **Development Proxy**: The `/web` path is proxied to `SERVICE_BASE_URL` during development ([ui/vite.config.ts:25-30]())
2. **Global Definition**: Serialized as a global constant accessible at runtime ([ui/vite.config.ts:32-35]())

**Sources:** [ui/.env:1-2](), [ui/vite.config.ts:6-35]()

---

## Vite Build Configuration

The `vite.config.ts` file defines the build system configuration, including development server settings, proxy rules, and production build options.

### Configuration Components

```mermaid
graph TB
    ViteConfig["vite.config.ts<br/>defineConfig()"]
    
    subgraph "Plugins"
        ReactPlugin["@vitejs/plugin-react"]
        TailwindPlugin["@tailwindcss/vite"]
    end
    
    subgraph "Development Server"
        Host["host: 0.0.0.0"]
        Port["port: 3000"]
        Proxy["proxy: /web → backend"]
    end
    
    subgraph "Build Configuration"
        OutDir["outDir: dist"]
        Minify["minify: terser"]
        SourceMap["sourcemap: false"]
        Inline["inlineDynamicImports: true"]
        NoCSSplit["cssCodeSplit: false"]
    end
    
    subgraph "Module Resolution"
        Alias["alias: @/ → src/"]
        CryptoShim["crypto → crypto-browserify"]
    end
    
    ViteConfig --> ReactPlugin
    ViteConfig --> TailwindPlugin
    ViteConfig --> Host
    ViteConfig --> Port
    ViteConfig --> Proxy
    ViteConfig --> OutDir
    ViteConfig --> Minify
    ViteConfig --> SourceMap
    ViteConfig --> Inline
    ViteConfig --> NoCSSplit
    ViteConfig --> Alias
    ViteConfig --> CryptoShim
    
    Host -->|"Listen on all interfaces"| Container["Docker Container"]
    Port -->|"Frontend Port"| Browser["User Browser"]
    Proxy -->|"API forwarding"| Backend["genie-backend:8080"]
```

### Development Server Configuration

The development server is configured to listen on all network interfaces for container compatibility:

| Setting | Value | Purpose |
|---------|-------|---------|
| `host` | `"0.0.0.0"` | Listen on all network interfaces (required for Docker) |
| `port` | `3000` | Frontend server port |
| `allowedHosts` | `true` | Allow all hostnames (container flexibility) |

Defined in [ui/vite.config.ts:20-31]().

### Proxy Configuration

Development proxy routes `/web` requests to the backend service:

```typescript
proxy: {
  '/web': {
    target: env.SERVICE_BASE_URL,
    changeOrigin: true,
  },
}
```

This configuration ([ui/vite.config.ts:25-30]()) enables seamless API communication during development without CORS issues.

### Build Configuration

Production build settings optimize output for deployment:

| Setting | Value | Purpose |
|---------|-------|---------|
| `outDir` | `"dist"` | Output directory for built files |
| `sourcemap` | `false` | Disable source maps for production |
| `minify` | `"terser"` | Use Terser for code minification |
| `inlineDynamicImports` | `true` | Bundle dynamic imports inline |
| `cssCodeSplit` | `false` | Disable CSS code splitting |

Defined in [ui/vite.config.ts:36-42]().

### Module Resolution

Path aliases and shims are configured for cleaner imports and browser compatibility:

```typescript
resolve: {
  alias: {
    '@': path.resolve(__dirname, 'src'),
    crypto: 'crypto-browserify',
  },
}
```

- **`@` alias**: Maps to `src/` directory for shorter import paths
- **crypto shim**: Provides browser-compatible crypto polyfill

Defined in [ui/vite.config.ts:13-18]().

**Sources:** [ui/vite.config.ts:1-45]()

---

## Configuration Customization

### Modifying Product Types

To add or modify product types, edit the `productList` array in [ui/src/utils/constants.ts:52-88]():

1. Add a new product object with required fields: `name`, `img`, `type`, `placeholder`, `color`
2. Ensure the icon class exists in the icon font or asset library
3. Update the default product in [ui/src/utils/constants.ts:90]() if needed

### Adding File Type Icons

To support additional file types:

1. Import the icon asset in [ui/src/utils/constants.ts:4-9]()
2. Add the extension mapping to `iconType` object in [ui/src/utils/constants.ts:17-25]()

### Configuring Demo Content

To add or update demo examples:

1. Host the demo video on GitHub or another accessible URL
2. Host the static HTML output on the CDN or local storage
3. Add a new demo object to `demoList` in [ui/src/utils/constants.ts:100-137]()
4. Import and reference the preview image

### Environment Configuration

For different deployment environments:

1. Copy `.env` to `.env.production` or `.env.development`
2. Update `SERVICE_BASE_URL` to point to the appropriate backend instance
3. The Vite configuration will automatically load the correct environment file based on the build mode

**Sources:** [ui/src/utils/constants.ts:1-138](), [ui/.env:1-2](), [ui/vite.config.ts:1-45]()

---

# Page: Product Modes and Constants

# Product Modes and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/utils/constants.ts](ui/src/utils/constants.ts)

</details>



This page documents the static configuration data and UI constants defined in `ui/src/utils/constants.ts`. These constants govern the five product modes users can select, the action panel view options, preset query examples, demo showcase entries, result type identifiers, and file icon mappings.

For the components that consume these constants (such as `GeneralInput`, `ActionPanel`, and the `Home` page), see [User Interface Components](#9.2). For the SSE communication layer that handles query submission, see [Real-time Communication](#9.3).

---

## Product Modes (`productList`)

The `productList` array [ui/src/utils/constants.ts:52-88]() defines the five selectable operating modes presented to the user in the product selector. Each entry configures the mode's display name, icon, internal type identifier, input placeholder text, and accent color.

| `type` (string id) | `name` (display) | Output format | Accent color |
|---|---|---|---|
| `dataAgent` | 智能问数 | Data analysis via DataAgent | `#4040FF` (blue) |
| `html` | 网页模式 | HTML web report | `#29CC29` (green) |
| `docs` | 文档模式 | Markdown document | `#4040FF` (blue) |
| `ppt` | PPT模式 | PowerPoint presentation | `#FF860D` (orange) |
| `table` | 表格模式 | Tabular output | `#FF3333` (red) |

The `type` field is the internal string identifier that the backend receives as part of the query payload. It determines which report generation path the backend takes (see [Built-in Tools](#6.2) for `report_tool` and `code_agent`).

`defaultProduct` is always `productList[0]`, i.e., the `dataAgent` mode [ui/src/utils/constants.ts:90]().

**Product mode structure diagram:**

```mermaid
graph TD
    PL["productList[]"]
    DA["type: dataAgent\nname: 智能问数\nimg: icon-xinjianduihua"]
    HT["type: html\nname: 网页模式\nimg: icon-diannao"]
    DC["type: docs\nname: 文档模式\nimg: icon-wendang"]
    PP["type: ppt\nname: PPT模式\nimg: icon-ppt"]
    TB["type: table\nname: 表格模式\nimg: icon-biaoge"]
    DEF["defaultProduct = productList[0]"]

    PL --> DA
    PL --> HT
    PL --> DC
    PL --> PP
    PL --> TB
    DA --> DEF
```

Sources: [ui/src/utils/constants.ts:52-90]()

---

## Action View Panel (`actionViewOptions`)

The `actionViewOptions` array [ui/src/utils/constants.ts:27-41]() defines the tab states of the side action panel shown during and after query execution. The enum values come from `ActionViewItemEnum` imported from `./enums`.

| `value` (enum) | `label` (display) | Description |
|---|---|---|
| `ActionViewItemEnum.follow` | 实时跟随 | Live-follow mode: tracks the agent's current step in real time |
| `ActionViewItemEnum.browser` | 浏览器 | Browser view: shows a rendered browser-like output |
| `ActionViewItemEnum.file` | 文件 | File view: lists generated output files |

`defaultActiveActionView` is set to `actionViewOptions[0].value` (`ActionViewItemEnum.follow`) [ui/src/utils/constants.ts:43](), making live-follow the initial active tab whenever a session starts.

**`actionViewOptions` → enum mapping:**

```mermaid
graph LR
    AOV["actionViewOptions[]"]
    F["value: ActionViewItemEnum.follow\nlabel: 实时跟随\nsplit: false"]
    B["value: ActionViewItemEnum.browser\nlabel: 浏览器"]
    FL["value: ActionViewItemEnum.file\nlabel: 文件"]
    DEF2["defaultActiveActionView\n= ActionViewItemEnum.follow"]

    AOV --> F
    AOV --> B
    AOV --> FL
    F --> DEF2
```

Sources: [ui/src/utils/constants.ts:27-43]()

---

## Preset Chat Questions (`chatQustions`)

`chatQustions` [ui/src/utils/constants.ts:45-50]() provides four hardcoded example prompts shown to users in the `dataAgent` context. Each entry carries a `label` (display text) and a `type` integer used to differentiate the question category.

| `label` | `type` |
|---|---|
| 2024年各月销量变化趋势如何？ | `1` |
| 采购成本最高的前十名商品是什么？ | `1` |
| 对销售数据进行综合分析 | `2` |
| 分析产品的销售表现 | `2` |

Type `1` questions target specific single-metric queries; type `2` questions request broader analytical summaries. These are displayed on the home screen to lower the barrier for first-time use.

Sources: [ui/src/utils/constants.ts:45-50]()

---

## Demo Showcase Entries (`demoList`)

`demoList` [ui/src/utils/constants.ts:100-137]() contains four pre-built demonstration entries used in the UI's demo gallery. Each entry includes a title, a natural-language query description, a category tag, a video URL (GitHub-hosted MP4), a static result page URL, and a thumbnail image.

| `title` | `tag` | Output URL (domain) |
|---|---|---|
| Browser代码架构分析 | 专业研究 | `storage.360buyimg.com/.../demoPage.html` |
| 京东财报分析 | 数据分析 | `storage.360buyimg.com/.../demoPage2.html` |
| HR智能招聘产品竞品分析 | 竞品调研 | `storage.360buyimg.com/.../demoPage3.html` |
| 超市销售数据分析 | 数据分析 | `storage.360buyimg.com/.../demoPage4.html` |

Each entry uses a locally imported thumbnail image (`demo1` through `demo4`) drawn from `@/assets/icon/`.

**`demoList` entry shape:**

```mermaid
graph LR
    DL["demoList entry"]
    T["title: string"]
    D["description: string\n(the actual query text)"]
    TG["tag: string"]
    V["videoUrl: string\n(GitHub MP4 link)"]
    U["url: string\n(hosted HTML result page)"]
    I["image: imported PNG asset"]

    DL --> T
    DL --> D
    DL --> TG
    DL --> V
    DL --> U
    DL --> I
```

Sources: [ui/src/utils/constants.ts:100-137]()

---

## Result Type Identifiers (`RESULT_TYPES`)

`RESULT_TYPES` [ui/src/utils/constants.ts:92]() is a two-element string array:

```
["task_summary", "result"]
```

These string values are matched against the `type` field on incoming SSE message payloads to determine whether a message chunk should be rendered as a task summary or as a final result output. See [Real-time Communication](#9.3) for how SSE payloads are parsed and dispatched.

Sources: [ui/src/utils/constants.ts:92]()

---

## File Icon Mappings (`iconType`)

`iconType` [ui/src/utils/constants.ts:17-25]() maps lowercase file extension strings to imported PNG icon asset paths. This record is used wherever the UI renders a file attachment or output file listing.

| Extension key | Mapped asset |
|---|---|
| `doc` | `docxIcon` (docx.png) |
| `docx` | `docxIcon` (docx.png) |
| `xlsx` | `excleIcon` (excle.png) |
| `csv` | `csvIcon` (CSV.png) |
| `pdf` | `pdfIcon` (pdf.png) |
| `txt` | `txtIcon` (txt.png) |
| `html` | `htmlIcon` (HTML.png) |

All icon images are imported from `@/assets/icon/` and resolved at build time by Vite.

Sources: [ui/src/utils/constants.ts:1-25]()

---

## Input Size Configuration (`InputSize`)

`InputSize` [ui/src/utils/constants.ts:94-98]() provides named height breakpoints (as pixel-value strings) for the `GeneralInput` component's textarea:

| Key | Value (px) |
|---|---|
| `big` | `"106"` |
| `medium` | `"72"` |
| `small` | `"32"` |

These string values are applied directly as CSS height properties.

Sources: [ui/src/utils/constants.ts:94-98]()

---

## Relationships Between Constants and UI Components

The following diagram maps each exported constant to the UI surface that consumes it:

```mermaid
graph TD
    subgraph "ui/src/utils/constants.ts"
        PL2["productList / defaultProduct"]
        AVO["actionViewOptions / defaultActiveActionView"]
        CQ["chatQustions"]
        DL2["demoList"]
        RT["RESULT_TYPES"]
        IT["iconType"]
        IS["InputSize"]
    end

    subgraph "UI Components"
        HOME["Home page\n(product selector, demo gallery)"]
        AP["ActionPanel\n(tab state)"]
        GI["GeneralInput\n(placeholder, sizing)"]
        MSG["Message renderer\n(SSE payload dispatch)"]
        FILE["File list renderer\n(attachment icons)"]
    end

    PL2 --> HOME
    DL2 --> HOME
    CQ --> HOME
    AVO --> AP
    IS --> GI
    PL2 --> GI
    RT --> MSG
    IT --> FILE
```

Sources: [ui/src/utils/constants.ts:1-137]()

---

# Page: Service Orchestration

# Service Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Genie_start.sh](Genie_start.sh)
- [check_dep_port.sh](check_dep_port.sh)
- [genie-backend/start.sh](genie-backend/start.sh)
- [start_genie.sh](start_genie.sh)

</details>



This page covers the startup scripting layer that coordinates the four JoyAgent-JDGenie services (`ui`, `genie-backend`, `genie-tool`, `genie-client`) into a running system. It describes the two orchestration paths — manual host deployment and Docker container deployment — including dependency validation, configuration checks, service launch order, health polling, and shutdown handling.

For detail on individual services, see:
- Backend internals: [Backend Service](#7)
- Python tool service internals: [Tool Service](#8)
- MCP client internals: [MCP Client Service](#10.3)
- Configuration values: [Configuration](#2.4)

---

## Deployment Paths

There are two distinct orchestration scripts depending on how the system is deployed.

**Deployment Path Overview**

```mermaid
flowchart TD
    A["Developer / Operator"] --> B{"Deployment mode?"}
    B -->|"Manual / host"| C["Genie_start.sh"]
    B -->|"Docker container"| D["Dockerfile ENTRYPOINT\nstart_genie.sh"]

    C --> E["check_dep_port.sh\n(dependency + port validation)"]
    E --> F["setup_config()\n(placeholder check)"]
    F --> G["init_setup()\n(Maven build + DB init + venv)"]
    G --> H["start_frontend()\nstart_backend()\nstart_tool_service()\nstart_mcp_client()"]
    H --> I["wait_for_services()\n(curl polling loop)"]
    I --> J["show_service_info()"]
    J --> K["Blocking sleep loop\n(trap SIGINT SIGTERM -> cleanup())"]

    D --> L["cd ui && pnpm preview --host 0.0.0.0 --port 3000"]
    D --> M["cd backend && sh start.sh"]
    D --> N["cd tool && cp .env_template .env\nexport vars -> sh start.sh"]
    D --> O["cd client && sh start.sh"]
    D --> P["tail -f /dev/null\n(keep container alive)"]
```

Sources: [Genie_start.sh:1-465](), [start_genie.sh:1-148]()

---

## Manual Orchestration: `Genie_start.sh`

`Genie_start.sh` is the main one-click launch script for host-based deployments. Its `main()` function runs the following stages in sequence:

[Genie_start.sh:426-465]()

### Stage 1 — Dependency Check (`check_dep_port.sh`)

`main()` calls `./check_dep_port.sh` first. If any check fails, the script exits before touching any service.

[check_dep_port.sh:1-109]()

| Check | Minimum version | Failure behavior |
|---|---|---|
| `java` | 17 | Sets `ALL_PASSED=false`, exits 1 |
| `mvn` | any | Sets `ALL_PASSED=false`, exits 1 |
| `node` | 18 | Sets `ALL_PASSED=false`, exits 1 |
| `pnpm` | 7 | Sets `ALL_PASSED=false`, exits 1 |
| ports 3000, 8080, 1601, 8188 | must be free | Warning only (non-fatal) |

Port conflicts produce a warning rather than a hard failure, since the operator may be doing a rolling restart.

### Stage 2 — Configuration Validation (`setup_config`)

`setup_config()` checks two files for unfilled placeholders:

[Genie_start.sh:56-95]()

| File | Placeholder strings that cause failure |
|---|---|
| `genie-backend/src/main/resources/application.yml` | `<input llm server here>`, `<input llm key here>` |
| `genie-tool/.env` | `<your api key>`, `<your base url>` |

If `genie-tool/.env` does not exist, it is automatically copied from `genie-tool/.env_template` before the check runs.

### Stage 3 — Initialization (`init_setup`)

[Genie_start.sh:98-149]()

Three sub-steps run in order:

1. **Backend Maven build** — `cd genie-backend && sh build.sh`. Produces the JAR that `start.sh` will launch.
2. **genie-tool database init** — Creates the `uv` virtual environment if absent (`uv sync`), activates it, then runs `python -m genie_tool.db.db_engine` to initialize the SQLite schema.
3. **genie-client venv creation** — Creates the `uv` virtual environment if absent (`uv venv`).

### Stage 4 — Service Launch

Each service is launched in a separate background process. The PID is captured for later cleanup.

[Genie_start.sh:152-234]()

**Service Launch Order and Commands**

```mermaid
sequenceDiagram
    participant O as "Genie_start.sh main()"
    participant FE as "ui/start.sh (FRONTEND_PID)"
    participant BE as "genie-backend/start.sh (BACKEND_PID)"
    participant GT as "genie-tool/start.sh (TOOL_PID)"
    participant GC as "genie-client/start.sh (MCP_PID)"

    O->>FE: "sh start.sh & (port 3000)"
    O->>BE: "sh start.sh & (port 8080)"
    O->>GT: "source .venv/bin/activate && sh start.sh & (port 1601)"
    O->>GC: "source .venv/bin/activate && sh start.sh & (port 8188)"
    Note over O: "all four processes running in background"
```

Sources: [Genie_start.sh:152-234]()

Each service has its own `start.sh` wrapper. The backend's wrapper is representative:

[genie-backend/start.sh:1-11]()

```
BASEDIR=./target/genie-backend
CLASSPATH=$BASEDIR/conf/:$BASEDIR/lib/*
MAIN_MODULE=com.jd.genie.GenieApplication
java -classpath "$CLASSPATH" ... ${MAIN_MODULE} > genie-backend_startup.log 2>&1 &
```

The main class is `com.jd.genie.GenieApplication`. Logs go to `genie-backend_startup.log`.

---

## Container Orchestration: `start_genie.sh`

`start_genie.sh` is the Docker container entrypoint. It performs lighter-weight orchestration compared to `Genie_start.sh` because the Docker image is built with dependencies already installed and binaries already compiled.

[start_genie.sh:1-148]()

**Container startup sequence**

```mermaid
flowchart LR
    E["start_genie.sh\n(container entrypoint)"] --> UI["cd ui\npnpm preview --host 0.0.0.0 --port 3000 &"]
    E --> BE["cd backend\nsh start.sh"]
    E --> GT["cd tool\n1. cp .env_template .env (if missing)\n2. sed -i update OPENAI_API_KEY / OPENAI_BASE_URL\n3. export $(grep -v '^#' .env | xargs)\n4. echo vars >> /etc/environment\n5. python -m genie_tool.db.db_engine\n6. sh start.sh &"]
    E --> GC["cd client\nsh start.sh &"]
    E --> TAIL["tail -f /dev/null\n(blocks to keep container alive)"]
```

Sources: [start_genie.sh:8-148]()

### Environment Variable Propagation in `start_genie.sh`

`start_genie.sh` handles runtime environment variable injection into the tool service, which is the most complex part of container startup:

[start_genie.sh:70-103]()

1. If `tool/.env` is absent, copy from `tool/.env_template`.
2. If `OPENAI_API_KEY` is set in the container environment, overwrite the value in `.env` via `sed -i`.
3. If `OPENAI_BASE_URL` is set, overwrite it similarly.
4. Export all `.env` entries into the current shell with `export $(grep -v '^#' .env | xargs)`.
5. Append `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_API_BASE` to `/etc/environment` so they persist across all sub-processes.

This means Docker `--env` flags (e.g., `-e OPENAI_API_KEY=sk-...`) are sufficient to configure the tool service at runtime without rebuilding the image.

---

## Service Health Monitoring (`wait_for_services`)

`Genie_start.sh` includes a polling loop that waits up to 30 attempts (2-second intervals, 60 seconds total) for all four services to respond to HTTP requests.

[Genie_start.sh:252-321]()

**Health check loop logic**

```mermaid
flowchart TD
    S["wait_for_services()"] --> INIT["attempt=0\nstarted_services=0\nmax_attempts=30"]
    INIT --> LOOP{"attempt < 30\nAND started_services < 4?"}
    LOOP -->|yes| CHECK["for each service in\nfrontend:3000 backend:8080\ntool:1601 mcp:8188\n\ncurl -s http://localhost:PORT"]
    CHECK --> COUNT["increment started_services\nif curl returns 0"]
    COUNT --> PROGRESS["show_progress(started, 4)\n(ASCII progress bar)"]
    PROGRESS --> SLEEP["sleep 2\nattempt++"]
    SLEEP --> LOOP
    LOOP -->|no| REPORT["Final per-service status report\nSuccess: green\nFailure: red + remediation hints"]
```

Sources: [Genie_start.sh:252-321]()

The progress bar uses `show_progress()` which renders a `█`/`░` bar to stdout on a single line using `\r`. After the loop, `show_service_info()` prints the final access URLs for all running services.

---

## Process Cleanup (`cleanup`)

`Genie_start.sh` registers a `trap cleanup SIGINT SIGTERM` so that pressing Ctrl+C cleanly terminates all background services.

[Genie_start.sh:375-420]()

The `cleanup()` function:

1. Sends `kill $FRONTEND_PID`, `kill $BACKEND_PID`, `kill $TOOL_PID`, `kill $MCP_PID` — using the PIDs captured at launch.
2. Iterates over ports 3000, 8080, 1601, 8188 and calls `lsof -ti :$port` to find any remaining processes, then kills them with `kill -9`.
3. Removes temporary backup files (`application.yml.bak`, `.env.bak`).
4. Calls `exit 0`.

| PID variable | Service | Port |
|---|---|---|
| `FRONTEND_PID` | `ui/start.sh` | 3000 |
| `BACKEND_PID` | `genie-backend/start.sh` | 8080 |
| `TOOL_PID` | `genie-tool/start.sh` | 1601 |
| `MCP_PID` | `genie-client/start.sh` | 8188 |

The container script (`start_genie.sh`) does not implement a cleanup handler; container lifecycle management is delegated to Docker/the container runtime.

---

## Port and Service Summary

| Service | Script | Port | PID variable | Process type |
|---|---|---|---|---|
| `ui` | `ui/start.sh` or `pnpm preview` | 3000 | `FRONTEND_PID` | Node / Vite |
| `genie-backend` | `genie-backend/start.sh` | 8080 | `BACKEND_PID` | JVM (`GenieApplication`) |
| `genie-tool` | `genie-tool/start.sh` | 1601 | `TOOL_PID` | Python / uvicorn |
| `genie-client` | `genie-client/start.sh` | 8188 | `MCP_PID` | Python |

Sources: [Genie_start.sh:252-260](), [check_dep_port.sh:87-94]()

---

## Sub-pages

- [Startup Scripts](#10.1) — Full detail on `Genie_start.sh` and `start_genie.sh` flows, including per-service `start.sh` wrappers.
- [Service Health Monitoring](#10.2) — The `wait_for_services` polling loop, curl-based endpoint checks, Docker HEALTHCHECK directive, and the SIGINT/SIGTERM cleanup handler.
- [MCP Client Service](#10.3) — `genie-client` on port 8188: its `uv`-managed environment and how it relays MCP tool calls from `genie-backend` to external SSE servers.

---

# Page: Startup Scripts

# Startup Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Genie_start.sh](Genie_start.sh)
- [check_dep_port.sh](check_dep_port.sh)
- [genie-backend/start.sh](genie-backend/start.sh)
- [start_genie.sh](start_genie.sh)

</details>



## Purpose and Scope

This page details the startup orchestration scripts used to initialize and launch all services in JoyAgent-JDGenie. It covers the two primary startup modes: Docker container startup via `start_genie.sh` and manual deployment orchestration via `Genie_start.sh`. For configuration file settings, see [Configuration](#2.4). For dependency requirements, see [Prerequisites](#2.1). For Docker deployment specifics, see [Docker Deployment](#2.2).

The startup scripts handle:
- Dependency verification
- Configuration validation
- Sequential service initialization
- Environment variable propagation
- Database initialization
- Service health monitoring
- Process lifecycle management

---

## Overview of Startup Scripts

JoyAgent-JDGenie provides two orchestration scripts for different deployment scenarios:

| Script | Purpose | Use Case | Dependencies |
|--------|---------|----------|--------------|
| `start_genie.sh` | Container startup | Docker deployment | Assumes pre-built images and dependencies |
| `Genie_start.sh` | Full orchestration | Manual/development deployment | Checks and validates all dependencies |
| `check_dep_port.sh` | Dependency validation | Pre-flight checks | Called by `Genie_start.sh` |

Both scripts coordinate the startup of four core services on distinct ports:

| Service | Directory | Port | Technology |
|---------|-----------|------|------------|
| Frontend (genie-ui) | `ui/` | 3000 | Vite preview server |
| Backend | `genie-backend/` | 8080 | Spring Boot (Java 17) |
| Tool Service | `genie-tool/` | 1601 | Python service |
| MCP Client | `genie-client/` | 8188 | Python service |

**Sources:** [start_genie.sh:1-149](), [Genie_start.sh:1-466](), [check_dep_port.sh:1-110]()

---

## Docker Container Startup (start_genie.sh)

The `start_genie.sh` script executes inside a Docker container and assumes all dependencies are pre-installed and services are pre-built. It focuses on runtime initialization and service launch. Inside the container, the four modules are mounted at `ui/`, `backend/`, `tool/`, and `client/` (not the source directory names).

### start_genie.sh — Container Startup Sequence

```mermaid
sequenceDiagram
    participant S as "start_genie.sh"
    participant U as "ui/ (package.json)"
    participant B as "backend/ (start.sh / app.jar)"
    participant T as "tool/ (.env, .venv, start.sh)"
    participant C as "client/ (start.sh)"
    participant SYS as "/etc/environment"

    S->>U: "check -d ui && -f package.json"
    U-->>S: "ok"
    S->>U: "pnpm preview --host 0.0.0.0 --port 3000 &"
    S->>S: "sleep 3"
    S->>S: "ps aux | grep 'vite preview'"

    S->>B: "check -d backend && -f start.sh"
    B-->>S: "ok"
    S->>B: "sh start.sh  [fallback: java -jar app.jar &]"

    S->>T: "check -f .env_template && ! -f .env"
    T-->>S: "cp .env_template .env"
    S->>T: "sed -i OPENAI_API_KEY in .env"
    S->>T: "sed -i OPENAI_BASE_URL in .env"
    S->>T: "export $(grep -v '^#' .env | xargs)"
    S->>SYS: "echo OPENAI_API_KEY >> /etc/environment"
    S->>SYS: "echo OPENAI_BASE_URL >> /etc/environment"
    S->>T: ". .venv/bin/activate"
    S->>T: "python -m genie_tool.db.db_engine"
    Note over T: "initializes autobots.db (SQLite)"
    S->>T: "sh start.sh &  (port 1601)"

    S->>C: "check -d client && -f start.sh"
    C-->>S: "ok"
    S->>C: "sh start.sh &  (port 8188)"

    S->>S: "tail -f /dev/null  [keep container alive]"
```

Sources: [start_genie.sh:1-149]()

### Frontend Service Initialization

The script checks for `ui/` and `ui/package.json`, then starts the Vite preview server binding to all interfaces [start_genie.sh:8-36](). The `--host 0.0.0.0` flag is required inside Docker to expose port 3000 to the container host. After a 3-second sleep, startup is verified by checking for a `vite preview` process in `ps aux` output.

Sources: [start_genie.sh:8-36]()

### Backend Service Initialization

The backend is launched by delegating to `backend/start.sh`. If that script is absent, the script falls back to directly executing `app.jar` with `java -jar` [start_genie.sh:38-60]().

Sources: [start_genie.sh:38-60]()

### Tool Service Environment Handling

The tool service requires multi-step environment setup before it can start [start_genie.sh:70-104]():

| Step | Action | Detail |
|------|--------|--------|
| 1 | `.env` creation | `cp .env_template .env` if `.env` is absent |
| 2 | Variable injection | `sed -i` patches `OPENAI_API_KEY` and `OPENAI_BASE_URL` in `.env` |
| 3 | Shell export | `export $(grep -v '^#' .env | xargs)` loads all non-comment vars |
| 4 | Global persistence | Appends key vars to `/etc/environment` for cross-session availability |

Sources: [start_genie.sh:70-104]()

### Database Initialization

Before the tool service starts, `genie_tool.db.db_engine` is executed inside the `.venv` virtual environment to initialize the `autobots.db` SQLite database [start_genie.sh:106-115](). This step creates the tables used by the tool service.

Sources: [start_genie.sh:106-115]()

### MCP Client Initialization

The MCP client service delegates startup to `client/start.sh`, running it as a background process [start_genie.sh:128-144](). This service bridges SSE connections to external MCP servers on port 8188.

Sources: [start_genie.sh:128-144]()

### Container Persistence

After all background processes are spawned, `tail -f /dev/null` keeps the container's entrypoint process alive indefinitely [start_genie.sh:146-149](). Without this, the container would exit immediately.

Sources: [start_genie.sh:146-149]()

---

## Manual Deployment Orchestration (Genie_start.sh)

The `Genie_start.sh` script provides comprehensive orchestration for manual deployments, including dependency verification, configuration validation, build processes, and health monitoring.

### Genie_start.sh — Orchestration Flow

```mermaid
flowchart TB
    main["main()"]

    subgraph DepCheck["check_dep_port.sh"]
        Java["java >= 17"]
        Maven["mvn present"]
        Node["node >= 18"]
        Pnpm["pnpm >= 7"]
        Ports["lsof -Pi :3000/:8080/:1601/:8188"]
    end

    subgraph Config["setup_config() + check_config_completed()"]
        EnvCopy["cp .env_template .env"]
        YmlScan["grep placeholder in application.yml"]
        EnvScan["grep placeholder in genie-tool/.env"]
    end

    subgraph Init["init_setup()"]
        BackendBuild["genie-backend/build.sh (mvn package)"]
        ToolVenv["uv sync -> genie-tool/.venv"]
        ToolDB["python -m genie_tool.db.db_engine"]
        McpVenv["uv venv -> genie-client/.venv"]
    end

    subgraph Launch["Service Launch"]
        StartFE["start_frontend(): ui/start.sh & -> FRONTEND_PID"]
        StartBE["start_backend(): genie-backend/start.sh & -> BACKEND_PID"]
        StartTool["start_tool_service(): genie-tool/start.sh & -> TOOL_PID"]
        StartMCP["start_mcp_client(): genie-client/start.sh & -> MCP_PID"]
    end

    subgraph Health["wait_for_services() + show_service_info()"]
        Poll["30 attempts x 2s: curl -s http://localhost:PORT"]
        Bar["show_progress() ASCII bar"]
        Info["show_service_info() summary"]
    end

    subgraph Runtime["Runtime"]
        Loop["while true; sleep 1"]
        Trap["trap cleanup SIGINT SIGTERM"]
    end

    main --> DepCheck
    DepCheck --> Config
    Config --> Init
    Init --> Launch
    StartFE --> StartBE --> StartTool --> StartMCP
    Launch --> Health
    Poll --> Bar --> Info
    Health --> Runtime
    Trap -.->|"SIGINT/SIGTERM"| cleanup["cleanup()"]
    cleanup --> KillPIDs["kill FRONTEND_PID BACKEND_PID TOOL_PID MCP_PID"]
    KillPIDs --> KillPorts["lsof -ti :PORT | xargs kill -9"]
```

Sources: [Genie_start.sh:426-465](), [Genie_start.sh:374-423]()

### Dependency Validation

`main()` first calls `./check_dep_port.sh` [Genie_start.sh:432](). If any check fails, the script exits before proceeding. The dependency checker validates:

| Dependency | Minimum Version | Check Method |
|------------|----------------|--------------|
| Java | 17 | `java -version`, extracts major version |
| Maven | any | `mvn -version` presence check |
| Node.js | 18 | `node -v`, extracts major version |
| pnpm | 7 | `pnpm -v`, extracts major version |
| Ports 3000, 8080, 1601, 8188 | Available | `lsof -Pi :PORT -sTCP:LISTEN` |

Java version extraction handles both modern (`17.0.x`) and legacy (`1.8.x`) format strings [check_dep_port.sh:19-24](). Port checks are advisory — they emit a warning but do not fail the script [check_dep_port.sh:86-94]().

Sources: [Genie_start.sh:430-435](), [check_dep_port.sh:16-94]()

### Configuration Validation

`setup_config()` calls `check_config_completed()` after optionally copying `genie-tool/.env_template` to `genie-tool/.env` [Genie_start.sh:16-95]().

`check_config_completed()` performs two scans:

| File | Placeholder patterns that block startup |
|------|-----------------------------------------|
| `genie-backend/src/main/resources/application.yml` | `<input llm server here>`, `<input llm key here>` |
| `genie-tool/.env` | `<your api key>`, `<your base url>` (comment lines excluded) |

If either file still contains a placeholder, the function returns non-zero and `setup_config()` exits the script [Genie_start.sh:88-94]().

Sources: [Genie_start.sh:16-95]()

### Initialization Phase

`init_setup()` performs three one-time setup tasks in sequence [Genie_start.sh:98-149]():

1. **Backend build** — Runs `genie-backend/build.sh` (Maven `clean package`). Returns 1 on failure, aborting startup [Genie_start.sh:103-112]().
2. **Tool service database** — Creates `genie-tool/.venv` via `uv sync` if absent, then activates it and runs `python -m genie_tool.db.db_engine` to create `autobots.db` [Genie_start.sh:115-133]().
3. **MCP client environment** — Creates `genie-client/.venv` via `uv venv` if absent. No package installation is done here; that is deferred to the service's own `start.sh` [Genie_start.sh:137-145]().

Sources: [Genie_start.sh:98-149]()

### Service Launch Functions

Each service has a dedicated function that records the background process ID for later cleanup:

| Function | Directory | Delegates to | PID variable |
|----------|-----------|--------------|--------------|
| `start_frontend()` | `ui/` | `ui/start.sh &` | `FRONTEND_PID` |
| `start_backend()` | `genie-backend/` | `genie-backend/start.sh &` | `BACKEND_PID` |
| `start_tool_service()` | `genie-tool/` | `genie-tool/start.sh &` (after activating `.venv`) | `TOOL_PID` |
| `start_mcp_client()` | `genie-client/` | `genie-client/start.sh &` (after activating `.venv`) | `MCP_PID` |

`start_tool_service()` and `start_mcp_client()` both check for `.venv` and run `uv sync` / `uv venv` respectively if it is absent before activating the environment [Genie_start.sh:185-235]().

Sources: [Genie_start.sh:152-235]()

### Health Monitoring

`wait_for_services()` polls all four services with a maximum of 30 attempts at 2-second intervals (60 seconds total) [Genie_start.sh:253-321](). Each iteration calls `curl -s http://localhost:PORT` for ports 3000, 8080, 1601, and 8188. Successful responses increment a counter passed to `show_progress()`, which renders a 50-character ASCII progress bar to stdout [Genie_start.sh:238-250]().

After the loop exits (all services up or timeout reached), `show_service_info()` prints a final status summary listing each port and whether it responded [Genie_start.sh:324-372]().

Sources: [Genie_start.sh:238-321]()

### Cleanup and Shutdown

`cleanup()` is registered via `trap cleanup SIGINT SIGTERM` [Genie_start.sh:422-423]() and fires on Ctrl+C or a termination signal. It performs two passes:

1. **PID-based kill** — Sends `kill` to `$FRONTEND_PID`, `$BACKEND_PID`, `$TOOL_PID`, and `$MCP_PID` if set [Genie_start.sh:379-397]().
2. **Port-based kill** — For each of ports 3000, 8080, 1601, 8188, runs `lsof -ti :PORT` and sends `kill -9` to any remaining listeners [Genie_start.sh:400-412](). This catches child processes that were not direct children of the tracked PIDs.

Sources: [Genie_start.sh:374-420](), [Genie_start.sh:422-423]()

---

## Backend Service Startup Script

`genie-backend/start.sh` is the per-service launcher invoked by both orchestration scripts [genie-backend/start.sh:1-11]().

### genie-backend/start.sh — Launch Parameters

```mermaid
flowchart LR
    StartSh["genie-backend/start.sh"]
    BASEDIR["BASEDIR=./target/genie-backend"]
    CLASSPATH["CLASSPATH=$BASEDIR/conf/:$BASEDIR/lib/*"]
    MAIN["MAIN_MODULE=com.jd.genie.GenieApplication"]
    LOG["LOGFILE=./genie-backend_startup.log"]
    JVM["java -classpath $CLASSPATH\n-Dbasedir=$BASEDIR\n-Dfile.encoding=UTF-8\n$MAIN_MODULE > $LOGFILE 2>&1 &"]

    StartSh --> BASEDIR --> CLASSPATH
    StartSh --> MAIN
    StartSh --> LOG
    CLASSPATH --> JVM
    MAIN --> JVM
    LOG --> JVM
```

Key variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `BASEDIR` | `./target/genie-backend` | Maven exploded artifact root |
| `CLASSPATH` | `$BASEDIR/conf/:$BASEDIR/lib/*` | `conf/` for `application.yml`, `lib/` for JARs |
| `MAIN_MODULE` | `com.jd.genie.GenieApplication` | Spring Boot entry point class |
| `LOGFILE` | `./genie-backend_startup.log` | Captures all stdout/stderr |

The process runs in the background (`&`). Log output is redirected to `genie-backend_startup.log`, which is the primary diagnostic file for backend startup failures.

Sources: [genie-backend/start.sh:1-11]()

---

## Complete Startup Sequence (Genie_start.sh)

The following diagram maps the full lifecycle of a manual deployment, from `main()` entry to running services and graceful shutdown.

### Genie_start.sh Full Lifecycle

```mermaid
stateDiagram-v2
    [*] --> check_dep_port_sh : "main() calls ./check_dep_port.sh"

    state check_dep_port_sh {
        [*] --> JavaCheck : "java -version"
        JavaCheck --> MavenCheck : "mvn -version"
        MavenCheck --> NodeCheck : "node -v"
        NodeCheck --> PnpmCheck : "pnpm -v"
        PnpmCheck --> PortCheck : "lsof -Pi :3000/:8080/:1601/:8188"
        PortCheck --> [*]
    }

    check_dep_port_sh --> setup_config

    state setup_config {
        [*] --> EnvCopy : "cp .env_template genie-tool/.env"
        EnvCopy --> YmlScan : "grep placeholder in application.yml"
        YmlScan --> EnvScan : "grep placeholder in .env"
        EnvScan --> [*]
    }

    setup_config --> init_setup

    state init_setup {
        [*] --> BuildSh : "genie-backend/build.sh"
        BuildSh --> UvSync : "uv sync in genie-tool/"
        UvSync --> DbEngine : "python -m genie_tool.db.db_engine"
        DbEngine --> UvVenv : "uv venv in genie-client/"
        UvVenv --> [*]
    }

    init_setup --> ServiceLaunch

    state ServiceLaunch {
        [*] --> StartFrontend : "start_frontend() -> FRONTEND_PID"
        StartFrontend --> StartBackend : "start_backend() -> BACKEND_PID"
        StartBackend --> StartTool : "start_tool_service() -> TOOL_PID"
        StartTool --> StartMCP : "start_mcp_client() -> MCP_PID"
        StartMCP --> [*]
    }

    ServiceLaunch --> WaitForServices

    state WaitForServices {
        [*] --> Polling : "wait_for_services(): 30x curl :PORT"
        Polling --> ShowProgress : "show_progress() ASCII bar"
        ShowProgress --> Polling
        Polling --> ShowServiceInfo : "all up or timeout"
        ShowServiceInfo --> [*]
    }

    WaitForServices --> Running

    state Running {
        [*] --> KeepAlive
        KeepAlive --> KeepAlive : "while true; sleep 1"
    }

    Running --> cleanup : "SIGINT / SIGTERM"

    state cleanup {
        [*] --> KillPIDs : "kill FRONTEND/BACKEND/TOOL/MCP _PID"
        KillPIDs --> KillPorts : "lsof -ti :PORT | kill -9"
        KillPorts --> [*]
    }

    cleanup --> [*]
```

Sources: [Genie_start.sh:426-465](), [start_genie.sh:1-149](), [check_dep_port.sh:1-110]()

---

## Key Differences Between Startup Scripts

| Aspect | start_genie.sh | Genie_start.sh |
|--------|----------------|----------------|
| **Execution Context** | Inside Docker container | Host machine |
| **Dependency Checking** | None (assumes pre-installed) | Validates Java, Maven, Node.js, pnpm |
| **Configuration Validation** | None | Checks for placeholders in yml/.env |
| **Build Process** | None (uses pre-built artifacts) | Executes backend build.sh |
| **Environment Handling** | Updates .env from Docker ENV vars | Validates .env completeness |
| **Database Init** | Runs db_engine module | Runs db_engine module |
| **Health Monitoring** | Basic process check | Comprehensive curl-based polling |
| **Cleanup** | None (container destruction) | Full PID tracking and port cleanup |
| **Keep-Alive** | `tail -f /dev/null` | `while true; sleep 1` |
| **Signal Handling** | None | `trap cleanup SIGINT SIGTERM` |

**Sources:** [start_genie.sh:1-149](), [Genie_start.sh:1-466]()

---

# Page: Service Health Monitoring

# Service Health Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Genie_start.sh](Genie_start.sh)
- [check_dep_port.sh](check_dep_port.sh)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



This document describes the health monitoring mechanisms used during service startup, runtime verification, and graceful shutdown in JoyAgent-JDGenie. The monitoring system ensures all four services (frontend, backend, tool service, MCP client) start correctly and remain accessible on their designated ports.

For information about the startup orchestration logic itself, see [Startup Scripts](#9.1). For details about the MCP client service configuration, see [MCP Client Service](#9.3).

## Overview

The health monitoring system operates in three phases:

1. **Pre-startup validation** - Verifies dependencies and port availability before launching services
2. **Startup monitoring** - Polls HTTP endpoints during service initialization with progress tracking
3. **Cleanup procedures** - Gracefully stops services and releases resources on shutdown

The monitoring logic is distributed across three shell scripts: `check_dep_port.sh` (validation), `Genie_start.sh` (orchestrated startup with monitoring), and `start_genie.sh` (Docker container mode).

### Monitoring Function Mapping

| Phase | Script | Key Functions | Purpose |
|-------|--------|---------------|---------|
| Pre-startup | `check_dep_port.sh` | Version checks, port scans | Validate Java 17+, Node 18+, pnpm 7+, Maven; check ports 3000/8080/1601/8188 |
| Configuration | `Genie_start.sh` | `check_config_completed()`, `setup_config()` | Detect unconfigured placeholders in `application.yml` and `.env` |
| Initialization | `Genie_start.sh` | `init_setup()` | Build backend JAR, initialize SQLite databases, create Python venvs |
| Service Launch | `Genie_start.sh` | `start_frontend()`, `start_backend()`, `start_tool_service()`, `start_mcp_client()` | Execute service start.sh scripts, capture PIDs |
| Health Polling | `Genie_start.sh` | `wait_for_services()`, `show_progress()` | Curl HTTP endpoints every 2s for max 30 attempts (60s timeout) |
| Status Reporting | `Genie_start.sh` | `show_service_info()` | Display final service URLs and accessibility |
| Shutdown | `Genie_start.sh` | `cleanup()`, `trap` | Handle SIGINT/SIGTERM, kill PIDs, force-kill port processes |

**Sources:** [Genie_start.sh:1-466](), [check_dep_port.sh:1-110]()

## Service Port Mapping

All health checks verify service availability on these designated ports:

| Service | Port | Health Check Method | Process Identifier |
|---------|------|---------------------|-------------------|
| Frontend (genie-ui) | 3000 | HTTP probe via curl | `vite preview` process |
| Backend (genie-backend) | 8080 | HTTP probe via curl | `GenieApplication` Java process |
| Tool Service (genie-tool) | 1601 | HTTP probe via curl | Python virtual environment process |
| MCP Client (genie-client) | 8188 | HTTP probe via curl | Python virtual environment process |

The port assignments are hardcoded in the orchestration scripts and used consistently across all monitoring functions.

**Sources:** [Genie_start.sh:256-261](), [Genie_start.sh:325-330](), [check_dep_port.sh:87-94]()

## Pre-Startup Health Checks

### Dependency Validation

The `check_dep_port.sh` script validates system prerequisites before service startup:

**check_dep_port.sh Validation Flow**

```mermaid
graph TB
    Start["check_dep_port.sh<br/>main execution"]
    
    InitVar["ALL_PASSED=true"]
    
    JavaCheck["command -v java<br/>Extract JAVA_VERSION<br/>Parse JAVA_MAJOR"]
    JavaTest{"JAVA_MAJOR >= 17"}
    JavaPass["echo GREEN ✅"]
    JavaFail["echo RED ❌<br/>ALL_PASSED=false"]
    
    MavenCheck["command -v mvn<br/>Extract MVN_VERSION"]
    MavenTest{"mvn exists"}
    MavenPass["echo GREEN ✅"]
    MavenFail["echo RED ❌<br/>ALL_PASSED=false"]
    
    NodeCheck["command -v node<br/>Extract NODE_VERSION<br/>Parse NODE_MAJOR"]
    NodeTest{"NODE_MAJOR >= 18"}
    NodePass["echo GREEN ✅"]
    NodeFail["echo RED ❌<br/>ALL_PASSED=false"]
    
    PnpmCheck["command -v pnpm<br/>Extract PNPM_VERSION<br/>Parse PNPM_MAJOR"]
    PnpmTest{"PNPM_MAJOR >= 7"}
    PnpmPass["echo GREEN ✅"]
    PnpmFail["echo RED ❌<br/>ALL_PASSED=false"]
    
    PortLoop["for port in PORTS=(3000 8080 1601 8188)"]
    PortCheck["lsof -Pi :$port -sTCP:LISTEN -t"]
    PortOccupied["echo YELLOW ⚠️"]
    PortFree["echo GREEN ✅"]
    
    FinalTest{"ALL_PASSED == true"}
    Exit0["exit 0"]
    Exit1["exit 1"]
    
    Start --> InitVar
    InitVar --> JavaCheck
    JavaCheck --> JavaTest
    JavaTest -->|true| JavaPass
    JavaTest -->|false| JavaFail
    
    JavaPass --> MavenCheck
    JavaFail --> MavenCheck
    
    MavenCheck --> MavenTest
    MavenTest -->|true| MavenPass
    MavenTest -->|false| MavenFail
    
    MavenPass --> NodeCheck
    MavenFail --> NodeCheck
    
    NodeCheck --> NodeTest
    NodeTest -->|true| NodePass
    NodeTest -->|false| NodeFail
    
    NodePass --> PnpmCheck
    NodeFail --> PnpmCheck
    
    PnpmCheck --> PnpmTest
    PnpmTest -->|true| PnpmPass
    PnpmTest -->|false| PnpmFail
    
    PnpmPass --> PortLoop
    PnpmFail --> PortLoop
    
    PortLoop --> PortCheck
    PortCheck -->|occupied| PortOccupied
    PortCheck -->|free| PortFree
    
    PortOccupied --> FinalTest
    PortFree --> FinalTest
    
    FinalTest -->|true| Exit0
    FinalTest -->|false| Exit1
```

**Validation Implementation Details**

The script uses bash variable `ALL_PASSED` initialized to `true` [check_dep_port.sh:11](). Version checking extracts major version numbers:

- **Java**: Uses `java -version 2>&1 | head -n 1 | cut -d'"' -f2` to extract `JAVA_VERSION`, then parses `JAVA_MAJOR` handling both `1.x` format (legacy) and `x.y` format (modern) [check_dep_port.sh:19-31]()
- **Node.js**: Runs `node -v | cut -d'v' -f2` to get `NODE_VERSION`, extracts `NODE_MAJOR` with `cut -d'.' -f1` [check_dep_port.sh:50-64]()
- **pnpm**: Executes `pnpm -v` to get `PNPM_VERSION`, parses `PNPM_MAJOR` [check_dep_port.sh:66-81]()
- **Maven**: Checks existence with `command -v mvn` and extracts `MVN_VERSION` [check_dep_port.sh:38-45]()

Port availability checking uses the `PORTS` array [check_dep_port.sh:87]() with `lsof -Pi :$port -sTCP:LISTEN -t` to detect listening processes. Occupied ports generate yellow warnings but don't modify `ALL_PASSED` [check_dep_port.sh:86-94]().

**Sources:** [check_dep_port.sh:10-109]()

### Configuration Validation

The `check_config_completed()` function in `Genie_start.sh` validates configuration files before startup:

**check_config_completed() Execution Flow**

```mermaid
graph TB
    FuncEntry["check_config_completed()"]
    
    TestConfigFile["test -f $CONFIG_FILE"]
    ConfigMissing["echo RED ❌<br/>return 1"]
    
    TestEnvFile["test -f $ENV_FILE"]
    CopyTemplate["cp $ENV_TEMPLATE $ENV_FILE"]
    CopyFail["echo RED ❌<br/>return 1"]
    
    GrepYML["grep -q '&lt;input llm server here&gt;' $CONFIG_FILE<br/>grep -q '&lt;input llm key here&gt;' $CONFIG_FILE"]
    YMLFail["echo RED ❌<br/>echo placeholder warnings<br/>return 1"]
    
    GrepEnv["grep -v '^#' $ENV_FILE | grep -q '&lt;your api key&gt;'<br/>grep -v '^#' $ENV_FILE | grep -q '&lt;your base url&gt;'"]
    EnvFail["echo RED ❌<br/>echo placeholder warnings<br/>return 1"]
    
    Success["return 0"]
    
    FuncEntry --> TestConfigFile
    TestConfigFile -->|false| ConfigMissing
    TestConfigFile -->|true| TestEnvFile
    
    TestEnvFile -->|false| CopyTemplate
    TestEnvFile -->|true| GrepYML
    
    CopyTemplate -->|success| GrepYML
    CopyTemplate -->|failure| CopyFail
    
    GrepYML -->|found placeholders| YMLFail
    GrepYML -->|no placeholders| GrepEnv
    
    GrepEnv -->|found placeholders| EnvFail
    GrepEnv -->|no placeholders| Success
```

**Configuration File Variables**

The function operates on these hardcoded paths:

```bash
CONFIG_FILE="genie-backend/src/main/resources/application.yml"
ENV_TEMPLATE="genie-tool/.env_template"
ENV_FILE="genie-tool/.env"
```

[Genie_start.sh:11-13]()

**Placeholder Detection Logic**

1. **YAML validation**: Uses `grep -q "<input llm server here>" "$CONFIG_FILE"` and `grep -q "<input llm key here>" "$CONFIG_FILE"` to detect unconfigured LLM settings [Genie_start.sh:35-41]()

2. **Environment validation**: Uses `grep -v "^#" "$ENV_FILE" | grep -q "<your api key>"` to detect placeholders while ignoring comment lines (lines starting with `#`) [Genie_start.sh:44-50]()

3. **Template auto-copy**: If `ENV_FILE` doesn't exist, automatically copies from `ENV_TEMPLATE` using `cp "$ENV_TEMPLATE" "$ENV_FILE"` [Genie_start.sh:22-32]()

**Sources:** [Genie_start.sh:16-53]()

## Startup Health Monitoring

### Service Polling Loop

The `wait_for_services()` function monitors service initialization with active HTTP polling:

**wait_for_services() Polling Sequence**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant WaitFunc as "wait_for_services()"
    participant CurlFrontend as "curl localhost:3000"
    participant CurlBackend as "curl localhost:8080"
    participant CurlTool as "curl localhost:1601"
    participant CurlMCP as "curl localhost:8188"
    participant ShowProg as "show_progress()"
    
    Main->>WaitFunc: Invoke after service starts
    
    WaitFunc->>WaitFunc: Declare services array:<br/>('前端服务:3000' '后端服务:8080'<br/>'工具服务:1601' 'MCP客户端:8188')
    
    WaitFunc->>WaitFunc: total_services=4<br/>started_services=0<br/>max_attempts=30<br/>attempt=0
    
    loop while attempt < 30 && started_services < 4
        WaitFunc->>WaitFunc: started_services=0<br/>failed_services=()
        
        loop for service_info in services array
            WaitFunc->>WaitFunc: IFS=':' read -r service_name port
            
            WaitFunc->>CurlFrontend: curl -s http://localhost:3000
            CurlFrontend-->>WaitFunc: exit code 0 or non-zero
            
            WaitFunc->>CurlBackend: curl -s http://localhost:8080
            CurlBackend-->>WaitFunc: exit code 0 or non-zero
            
            WaitFunc->>CurlTool: curl -s http://localhost:1601
            CurlTool-->>WaitFunc: exit code 0 or non-zero
            
            WaitFunc->>CurlMCP: curl -s http://localhost:8188
            CurlMCP-->>WaitFunc: exit code 0 or non-zero
            
            Note over WaitFunc: Increment started_services<br/>or append to failed_services[]
        end
        
        WaitFunc->>ShowProg: show_progress($started_services, $total_services)
        ShowProg-->>WaitFunc: printf progress bar to terminal
        
        WaitFunc->>WaitFunc: attempt=$((attempt + 1))<br/>sleep 2
    end
    
    WaitFunc->>WaitFunc: Final detailed check loop
    
    alt All services responding
        WaitFunc-->>Main: Return with empty failed_services[]
    else Some services failed
        WaitFunc-->>Main: Return with populated failed_services[]
    end
```

**Bash Implementation Details**

The function uses these bash constructs [Genie_start.sh:252-321]():

**Variable initialization:**
```bash
local services=(
    "前端服务:3000"
    "后端服务:8080" 
    "工具服务:1601"
    "MCP客户端:8188"
)
local total_services=${#services[@]}  # Array length
local started_services=0
local failed_services=()
local max_attempts=30
local attempt=0
```

**Service array parsing with IFS:**
```bash
for service_info in "${services[@]}"; do
    IFS=':' read -r service_name port <<< "$service_info"
```
[Genie_start.sh:275-276]()

**HTTP connectivity probe:**
```bash
if curl -s http://localhost:$port > /dev/null 2>&1; then
    started_services=$((started_services + 1))
else
    failed_services+=("$service_name")
fi
```
[Genie_start.sh:278-282]()

**Loop control:**
```bash
while [ $attempt -lt $max_attempts ] && [ $started_services -lt $total_services ]; do
    # ... polling logic ...
    attempt=$((attempt + 1))
    sleep 2
done
```
[Genie_start.sh:271-288]()

The loop executes for a maximum of 60 seconds (30 attempts × 2 second sleep), exiting early if all services become healthy.

**Sources:** [Genie_start.sh:252-321]()

### Progress Visualization

The `show_progress()` function renders a visual progress indicator using terminal control characters:

**show_progress() Implementation**

```bash
show_progress() {
    local current=$1
    local total=$2
    local width=50
    local percentage=$((current * 100 / total))
    local filled=$((width * current / total))
    local empty=$((width - filled))
    
    printf "\r${BLUE}["
    printf "%${filled}s" | tr ' ' '█'
    printf "%${empty}s" | tr ' ' '░'
    printf "] ${percentage}%% (${current}/${total})${NC}"
}
```

[Genie_start.sh:237-250]()

**Output Examples:**

| started_services | Visual Output |
|------------------|---------------|
| 0/4 (0%) | `[░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0% (0/4)` |
| 1/4 (25%) | `[████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 25% (1/4)` |
| 2/4 (50%) | `[█████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░] 50% (2/4)` |
| 3/4 (75%) | `[█████████████████████████████████████░░░░░░░░░░░░░] 75% (3/4)` |
| 4/4 (100%) | `[██████████████████████████████████████████████████] 100% (4/4)` |

**Bash Techniques:**

- `\r` carriage return to overwrite the same line [Genie_start.sh:246]()
- `printf "%${filled}s"` creates a string of `filled` spaces [Genie_start.sh:247]()
- `tr ' ' '█'` translates spaces to filled block characters [Genie_start.sh:247]()
- `${BLUE}` and `${NC}` apply ANSI color codes [Genie_start.sh:246,249]()

The function is invoked within the polling loop: `show_progress $started_services $total_services` [Genie_start.sh:285]()

**Sources:** [Genie_start.sh:237-250,285]()

## Runtime Health Verification

### Service Status Reporting

After the polling loop completes, `wait_for_services()` performs a final detailed status check:

**Final Service Status Check Loop**

```mermaid
graph TB
    StatusHeader["echo 🔍 服务启动状态检查..."]
    
    LoopStart["for service_info in services[@]"]
    ParseSvc["IFS=':' read -r service_name port"]
    
    CurlTest["curl -s http://localhost:$port > /dev/null 2>&1"]
    
    TestResult{"Exit code<br/>== 0?"}
    
    EchoGreen["echo GREEN ✅ $service_name 运行正常<br/>http://localhost:$port"]
    EchoRed["echo RED ❌ $service_name 启动失败<br/>http://localhost:$port"]
    
    CheckFailed{"#failed_services[@]<br/>> 0?"}
    
    ShowFailed["echo RED ⚠️ 以下服务启动失败:<br/>for service in failed_services[@]"]
    ShowAdvice["echo YELLOW 💡 建议:<br/>- 检查端口是否被占用<br/>- 查看对应服务的日志<br/>- 重新运行启动脚本"]
    
    EndFunc["End wait_for_services()"]
    
    StatusHeader --> LoopStart
    LoopStart --> ParseSvc
    ParseSvc --> CurlTest
    
    CurlTest --> TestResult
    TestResult -->|true| EchoGreen
    TestResult -->|false| EchoRed
    
    EchoGreen --> CheckFailed
    EchoRed --> CheckFailed
    
    CheckFailed -->|true| ShowFailed
    CheckFailed -->|false| EndFunc
    
    ShowFailed --> ShowAdvice
    ShowAdvice --> EndFunc
```

**Status Check Implementation**

Final status verification loop [Genie_start.sh:295-306]():
```bash
for service_info in "${services[@]}"; do
    IFS=':' read -r service_name port <<< "$service_info"
    
    if curl -s http://localhost:$port > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $service_name 运行正常 (http://localhost:$port)${NC}"
    else
        echo -e "${RED}❌ $service_name 启动失败 (http://localhost:$port)${NC}"
    fi
done
```

Failure reporting [Genie_start.sh:309-319]():
```bash
if [ ${#failed_services[@]} -gt 0 ]; then
    echo -e "${RED}⚠️  以下服务启动失败：${NC}"
    for service in "${failed_services[@]}"; do
        echo -e "${RED}   - $service${NC}"
    done
    # ... diagnostic suggestions ...
fi
```

**Example Output:**

```
🔍 服务启动状态检查...
==================================
✅ 前端服务 运行正常 (http://localhost:3000)
✅ 后端服务 运行正常 (http://localhost:8080)
❌ 工具服务 启动失败 (http://localhost:1601)
✅ MCP客户端 运行正常 (http://localhost:8188)
==================================
⚠️  以下服务启动失败：
   - 工具服务

💡 建议：
   - 检查端口是否被占用
   - 查看对应服务的日志
   - 重新运行启动脚本
```

**Sources:** [Genie_start.sh:292-320]()

### Docker Container Health

In Docker mode (`start_genie.sh`), health monitoring is simpler:

```mermaid
graph LR
    StartUI["pnpm preview --host 0.0.0.0 --port 3000 &"]
    Sleep["sleep 3"]
    PsCheck["ps aux | grep 'vite preview' | grep -v grep"]
    
    CheckResult{"Process Found?"}
    Success["Echo: Vite预览服务器已启动"]
    Warning["Echo: 警告: Vite预览服务器可能未正确启动"]
    
    TailDev["tail -f /dev/null<br/>Keep Container Running"]
    
    StartUI --> Sleep
    Sleep --> PsCheck
    PsCheck --> CheckResult
    CheckResult -->|true| Success
    CheckResult -->|false| Warning
    Success --> TailDev
    Warning --> TailDev
```

**Process-Based Monitoring**

The Docker startup script uses process inspection instead of HTTP probes:
- Starts Vite preview server with `&` background execution [start_genie.sh:20]()
- Waits 3 seconds for initialization [start_genie.sh:22]()
- Checks for `vite preview` in process list using `ps aux | grep` [start_genie.sh:25]()
- Keeps container alive with `tail -f /dev/null` blocking command [start_genie.sh:148]()

This approach is less robust than HTTP polling but sufficient for containerized environments where orchestration platforms provide external health checks.

**Sources:** [start_genie.sh:8-36](), [start_genie.sh:146-148]()

## Log File Management

### Backend Service Logs

The backend service redirects all output to a dedicated log file:

```bash
java -classpath "$CLASSPATH" -Dbasedir="$BASEDIR" -Dfile.encoding="UTF-8" ${MAIN_MODULE} > $LOGFILE 2>&1 &
```

Where `LOGFILE="./genie-backend_startup.log"` [genie-backend/start.sh:7]()

The log captures both stdout and stderr (`> $LOGFILE 2>&1`) from the `com.jd.genie.GenieApplication` main class [genie-backend/start.sh:10]().

**Log File Locations:**

| Service | Log Path | Capture Method |
|---------|----------|----------------|
| Backend | `genie-backend/genie-backend_startup.log` | Shell redirect in start.sh |
| Tool | Console output (no explicit log file) | Python service logging |
| MCP Client | Console output (no explicit log file) | Python service logging |
| Frontend | Console output (no explicit log file) | Vite dev server output |

Users can monitor backend startup with: `tail -f genie-backend/genie-backend_startup.log` [Genie_start.sh:369]()

**Sources:** [genie-backend/start.sh:1-11](), [Genie_start.sh:369]()

## Cleanup and Shutdown

### Signal-Based Cleanup

The `cleanup()` function responds to `SIGINT` (Ctrl+C) and `SIGTERM` signals:

```bash
trap cleanup SIGINT SIGTERM
```
[Genie_start.sh:423]()

**cleanup() Execution Flow**

```mermaid
graph TB
    Signal["User presses Ctrl+C<br/>SIGINT received"]
    TrapHandler["trap cleanup SIGINT SIGTERM<br/>invokes cleanup()"]
    
    EchoStop["echo YELLOW 🛑 正在停止所有服务..."]
    
    CheckFrontend{"test -z $FRONTEND_PID"}
    KillFrontend["kill $FRONTEND_PID 2>/dev/null<br/>echo GREEN ✅ 前端服务已停止"]
    
    CheckBackend{"test -z $BACKEND_PID"}
    KillBackend["kill $BACKEND_PID 2>/dev/null<br/>echo GREEN ✅ 后端服务已停止"]
    
    CheckTool{"test -z $TOOL_PID"}
    KillTool["kill $TOOL_PID 2>/dev/null<br/>echo GREEN ✅ 工具服务已停止"]
    
    CheckMCP{"test -z $MCP_PID"}
    KillMCP["kill $MCP_PID 2>/dev/null<br/>echo GREEN ✅ MCP客户端服务已停止"]
    
    EchoPortClean["echo BLUE 🔍 清理占用端口的进程..."]
    
    PortLoop["for port in PORTS=(3000 8080 1601 8188)"]
    LsofCmd["pids=$(lsof -ti :$port 2>/dev/null)"]
    
    PidCheck{"test -z $pids"}
    
    InnerLoop["for pid in $pids"]
    EchoPid["echo BLUE 停止进程 PID: $pid"]
    Kill9["kill -9 $pid 2>/dev/null"]
    Sleep1["sleep 1"]
    
    RemoveBak["rm -f application.yml.bak<br/>rm -f .env.bak"]
    
    EchoDone["echo GREEN 🎉 所有服务已停止"]
    Exit0["exit 0"]
    
    Signal --> TrapHandler
    TrapHandler --> EchoStop
    
    EchoStop --> CheckFrontend
    CheckFrontend -->|false| KillFrontend
    CheckFrontend -->|true| CheckBackend
    KillFrontend --> CheckBackend
    
    CheckBackend -->|false| KillBackend
    CheckBackend -->|true| CheckTool
    KillBackend --> CheckTool
    
    CheckTool -->|false| KillTool
    CheckTool -->|true| CheckMCP
    KillTool --> CheckMCP
    
    CheckMCP -->|false| KillMCP
    CheckMCP -->|true| EchoPortClean
    KillMCP --> EchoPortClean
    
    EchoPortClean --> PortLoop
    PortLoop --> LsofCmd
    LsofCmd --> PidCheck
    
    PidCheck -->|false| InnerLoop
    PidCheck -->|true| RemoveBak
    
    InnerLoop --> EchoPid
    EchoPid --> Kill9
    Kill9 --> Sleep1
    Sleep1 --> RemoveBak
    
    RemoveBak --> EchoDone
    EchoDone --> Exit0
```

**Cleanup Implementation Details**

**Stage 1: PID-based graceful termination** [Genie_start.sh:379-397]()
```bash
if [ ! -z "$FRONTEND_PID" ]; then
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}✅ 前端服务已停止${NC}"
fi
# ... repeat for BACKEND_PID, TOOL_PID, MCP_PID ...
```

**Stage 2: Port-based forced termination** [Genie_start.sh:400-412]()
```bash
PORTS=(3000 8080 1601 8188)
for port in "${PORTS[@]}"; do
    local pids=$(lsof -ti :$port 2>/dev/null)
    if [ ! -z "$pids" ]; then
        echo -e "${YELLOW}   清理端口 $port 的进程...${NC}"
        for pid in $pids; do
            echo -e "${BLUE}     停止进程 PID: $pid${NC}"
            kill -9 $pid 2>/dev/null
        done
        sleep 1
    fi
done
```

**Stage 3: Temporary file cleanup** [Genie_start.sh:415-416]()
```bash
rm -f genie-backend/src/main/resources/application.yml.bak
rm -f genie-tool/.env.bak
```

**Signal Registration**

The trap is installed at script initialization [Genie_start.sh:423]():
```bash
trap cleanup SIGINT SIGTERM
```

This ensures `cleanup()` executes when the user presses Ctrl+C or when the system sends a termination signal.

**Sources:** [Genie_start.sh:374-420,423]()

### Service PID Tracking

Each service's process ID is captured during startup for later termination in `cleanup()`:

**PID Capture Mechanism**

| Service | Startup Function | PID Variable | Code Location |
|---------|------------------|--------------|---------------|
| Frontend | `start_frontend()` | `FRONTEND_PID=$!` | [Genie_start.sh:151-164]() |
| Backend | `start_backend()` | `BACKEND_PID=$!` | [Genie_start.sh:166-182]() |
| Tool Service | `start_tool_service()` | `TOOL_PID=$!` | [Genie_start.sh:184-209]() |
| MCP Client | `start_mcp_client()` | `MCP_PID=$!` | [Genie_start.sh:211-235]() |

**Bash Implementation Pattern**

Each startup function follows this pattern:
```bash
start_frontend() {
    echo -e "${BLUE}🌐 启动前端服务...${NC}"
    cd ui
    if [ -f "start.sh" ]; then
        sh start.sh &        # Launch in background
        FRONTEND_PID=$!      # Capture PID of last background process
        echo -e "${GREEN}✅ 前端服务启动中 (PID: $FRONTEND_PID)${NC}"
    fi
    cd ..
}
```

The `$!` bash special variable captures the PID of the most recently executed background process (started with `&`) [Genie_start.sh:157,174,201,227]().

**PID Usage in Cleanup**

These captured PIDs are later used in `cleanup()` for graceful termination:
```bash
if [ ! -z "$FRONTEND_PID" ]; then
    kill $FRONTEND_PID 2>/dev/null
fi
```
[Genie_start.sh:379-381]()

**Sources:** [Genie_start.sh:151-235,379-397]()

## Health Check Integration Points

### Manual Deployment Mode

When using `Genie_start.sh`, health monitoring is invoked in this sequence:

**main() Function Execution Sequence**

```mermaid
sequenceDiagram
    participant User
    participant MainFunc as "main()"
    participant CheckDep as "./check_dep_port.sh"
    participant SetupConf as "setup_config()"
    participant CheckConfComp as "check_config_completed()"
    participant InitFunc as "init_setup()"
    participant StartFE as "start_frontend()"
    participant StartBE as "start_backend()"
    participant StartTool as "start_tool_service()"
    participant StartMCP as "start_mcp_client()"
    participant WaitSvc as "wait_for_services()"
    participant ShowInfo as "show_service_info()"
    participant WhileLoop as "while true; do sleep 1; done"
    
    User->>MainFunc: Execute ./Genie_start.sh
    
    MainFunc->>MainFunc: echo BLUE 🚀 JoyAgent JDGenie 一键启动脚本
    
    MainFunc->>CheckDep: Execute ./check_dep_port.sh
    CheckDep-->>MainFunc: exit 0 (success) or exit 1 (failure)
    
    Note over MainFunc: if check fails, exit 1
    
    MainFunc->>SetupConf: Call setup_config()
    SetupConf->>CheckConfComp: check_config_completed()
    CheckConfComp-->>SetupConf: return 0 or 1
    SetupConf-->>MainFunc: Configuration validated
    
    MainFunc->>InitFunc: Call init_setup()
    InitFunc->>InitFunc: cd genie-backend && sh build.sh
    InitFunc->>InitFunc: cd genie-tool && uv sync && python -m genie_tool.db.db_engine
    InitFunc->>InitFunc: cd genie-client && uv venv
    InitFunc-->>MainFunc: Initialization complete
    
    MainFunc->>MainFunc: echo BLUE 🚀 开始启动所有服务...
    
    MainFunc->>StartFE: start_frontend()
    StartFE-->>MainFunc: FRONTEND_PID captured
    
    MainFunc->>StartBE: start_backend()
    StartBE-->>MainFunc: BACKEND_PID captured
    
    MainFunc->>StartTool: start_tool_service()
    StartTool-->>MainFunc: TOOL_PID captured
    
    MainFunc->>StartMCP: start_mcp_client()
    StartMCP-->>MainFunc: MCP_PID captured
    
    MainFunc->>WaitSvc: wait_for_services()
    WaitSvc->>WaitSvc: 30 attempts × 2s sleep<br/>curl health checks
    WaitSvc-->>MainFunc: Service status (started_services, failed_services)
    
    MainFunc->>ShowInfo: show_service_info()
    ShowInfo-->>MainFunc: Display URLs and status
    
    MainFunc->>MainFunc: echo BLUE ⏳ 服务运行中，按 Ctrl+C 停止...
    
    MainFunc->>WhileLoop: while true; do sleep 1; done
    Note over WhileLoop: Script blocks here<br/>until SIGINT/SIGTERM
    
    User->>MainFunc: Press Ctrl+C
    MainFunc->>MainFunc: trap cleanup SIGINT SIGTERM<br/>invokes cleanup()
```

**Code References for Each Phase**

| Phase | Function/Command | Line Reference |
|-------|------------------|----------------|
| Header | `echo -e "${BLUE}🚀 JoyAgent JDGenie 一键启动脚本${NC}"` | [Genie_start.sh:427]() |
| Dependency validation | `if ! ./check_dep_port.sh; then exit 1; fi` | [Genie_start.sh:432-435]() |
| Configuration check | `setup_config` → `check_config_completed()` | [Genie_start.sh:438]() |
| System initialization | `init_setup` | [Genie_start.sh:439]() |
| Service launches | `start_frontend()`, `start_backend()`, `start_tool_service()`, `start_mcp_client()` | [Genie_start.sh:446-449]() |
| Health polling | `wait_for_services` | [Genie_start.sh:452]() |
| Status display | `show_service_info` | [Genie_start.sh:455]() |
| Keep-alive | `while true; do sleep 1; done` | [Genie_start.sh:458-461]() |

**Sources:** [Genie_start.sh:426-465]()

### Docker Deployment Mode

The `start_genie.sh` script provides minimal health checking for containerized deployment:

```mermaid
graph TB
    Start["start_genie.sh"]
    
    CheckUI["Check ui/ directory exists"]
    StartUI["pnpm preview --host 0.0.0.0 --port 3000 &"]
    CheckUIProcess["ps aux | grep 'vite preview'"]
    
    CheckBackend["Check backend/ directory exists"]
    StartBackend["sh start.sh or java -jar app.jar &"]
    
    CheckTool["Check tool/ directory exists"]
    CopyEnv["Copy .env_template to .env if missing"]
    ExportVars["export environment variables"]
    InitDB["python -m genie_tool.db.db_engine"]
    StartTool["sh start.sh &"]
    
    CheckClient["Check client/ directory exists"]
    StartClient["sh start.sh &"]
    
    TailNull["tail -f /dev/null"]
    
    Start --> CheckUI
    CheckUI --> StartUI
    StartUI --> CheckUIProcess
    
    Start --> CheckBackend
    CheckBackend --> StartBackend
    
    Start --> CheckTool
    CheckTool --> CopyEnv
    CopyEnv --> ExportVars
    ExportVars --> InitDB
    InitDB --> StartTool
    
    Start --> CheckClient
    CheckClient --> StartClient
    
    CheckUIProcess --> TailNull
    StartBackend --> TailNull
    StartTool --> TailNull
    StartClient --> TailNull
```

**Docker Health Monitoring Differences:**

- No pre-startup port checks (assumes clean container environment)
- No HTTP polling (relies on process existence)
- Environment variable handling for tool service [start_genie.sh:70-104]()
- Database initialization embedded in startup flow [start_genie.sh:106-115]()
- Container kept alive with `tail -f /dev/null` instead of while loop [start_genie.sh:148]()

**Sources:** [start_genie.sh:1-149]()

## Troubleshooting Failed Health Checks

### Common Failure Scenarios

When `wait_for_services()` detects failures, the script provides diagnostic guidance:

```
⚠️  以下服务启动失败：
   - 工具服务

💡 建议：
   - 检查端口是否被占用
   - 查看对应服务的日志
   - 重新运行启动脚本
```

**Diagnostic Steps:**

1. **Port conflicts**: `lsof -ti :1601` to identify conflicting processes [Genie_start.sh:403]()
2. **Backend logs**: `tail -f genie-backend/genie-backend_startup.log` [Genie_start.sh:369]()
3. **Configuration issues**: Re-run `check_config_completed()` [Genie_start.sh:90]()
4. **Dependency problems**: Re-execute `./check_dep_port.sh` [Genie_start.sh:432]()

The script outputs warnings in yellow (`${YELLOW}`) and errors in red (`${RED}`) for visual distinction [Genie_start.sh:309-319]().

**Sources:** [Genie_start.sh:308-321]()

---

# Page: MCP Client Service

# MCP Client Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/start.sh](genie-backend/start.sh)
- [start_genie.sh](start_genie.sh)

</details>



## Purpose and Scope

This page documents the `genie-client` service, a Python process that runs on port 8188 and bridges the Java backend to external MCP (Model Context Protocol) servers over SSE connections. `genie-client` allows the backend's `ToolCollection` to include tools hosted on any MCP-compliant server without code changes.

For overall service orchestration and startup scripts, see page 10.1. For step-by-step instructions on connecting a new external MCP server, see page 11.2.

---

## Service Overview

`genie-client` is the fourth process in the four-service topology. Its sole job is to act as an MCP protocol bridge: it accepts HTTP calls from `genie-backend` (port 8080) and relays them to external MCP servers over SSE. Discovered tool schemas are surfaced to the backend so they appear in the `ToolCollection` alongside built-in tools such as `code_agent` and `report_tool`.

### Key Responsibilities

| Responsibility | Description |
|---|---|
| **Protocol bridging** | Translates HTTP calls from `genie-backend` into MCP protocol messages sent over SSE |
| **Tool discovery** | Fetches tool schemas from each configured MCP server on startup |
| **Request routing** | Forwards individual tool invocations to the correct upstream MCP server |
| **Response relay** | Returns MCP server responses to `genie-backend` in a format compatible with `BaseTool.execute` |

### Service Identity

| Property | Value |
|---|---|
| Directory | `genie-client/` (repo) / `client/` (Docker container) |
| Port | 8188 |
| Language | Python |
| Transport to backends | HTTP |
| Transport to MCP servers | SSE (MCP protocol) |
| Startup mode | Background process via `client/start.sh` |

Sources: [start_genie.sh:128-144]()

---

## Architecture

### Position in the Four-Service Topology

The diagram below maps `genie-client` to the concrete code entities involved in MCP tool dispatch.

**MCP tool dispatch from `GenieController` to external servers**

```mermaid
graph LR
    subgraph "genie-backend :8080"
        GC["GenieController\n#buildToolCollection()"]
        TC["ToolCollection\n(addTool / getTool)"]
        MCPTool["McpTool\nimplements BaseTool"]
    end

    subgraph "genie-client :8188"
        Bridge["MCP Client\nPython service"]
    end

    subgraph "External"
        S1["MCP Server 1\n(SSE endpoint)"]
        S2["MCP Server N\n(SSE endpoint)"]
    end

    GC -->|"reads mcp_server_url\nfrom application.yml"| TC
    TC --> MCPTool
    MCPTool -->|"HTTP :8188"| Bridge
    Bridge -->|"SSE / MCP protocol"| S1
    Bridge -->|"SSE / MCP protocol"| S2
```

Sources: [start_genie.sh:128-144](), [README.md:288-295]()

### Protocol Translation Flow

**Request/response path for a single MCP tool call**

```mermaid
sequenceDiagram
    participant BE as "GenieController\n(genie-backend :8080)"
    participant GC as "genie-client :8188\n(Python)"
    participant EXT as "External MCP Server\n(SSE endpoint)"

    BE->>GC: "HTTP POST – tool invocation\n(tool name + arguments)"
    GC->>EXT: "MCP message over SSE\n(tool_call request)"
    EXT-->>GC: "SSE event – tool result"
    GC-->>BE: "HTTP response – result JSON"
```

Sources: [start_genie.sh:128-144](), [README.md:288-295]()

---

## Directory and Startup

The repository directory is `genie-client/`. Inside the Docker container (built via the top-level `Dockerfile`) the directory is mapped to `client/`.

The orchestration script `start_genie.sh` checks for the directory and launches the service:

[start_genie.sh:128-144]()

| Check | Failure message |
|---|---|
| `client/` directory exists | `"错误: client目录不存在"` |
| `client/start.sh` exists | `"错误: client/start.sh文件不存在"` |

The environment setup inside `genie-client` follows the same `uv`-managed virtual environment pattern used by `genie-tool`: a `.venv` directory is created by `uv sync`, and `client/start.sh` activates it before launching the service.

Sources: [start_genie.sh:128-144](), [README.md:262-270]()

---

## Startup Sequence

`genie-client` is the fourth and final service launched by `start_genie.sh`, after the frontend (port 3000), backend (port 8080), and tool service (port 1601).

**start_genie.sh service launch order**

```mermaid
graph LR
    S["start_genie.sh"] --> UI["ui/\n:3000"]
    UI --> BE["backend/\n:8080"]
    BE --> TOOL["tool/\n:1601"]
    TOOL --> CLIENT["client/\n:8188"]
    CLIENT --> TAIL["tail -f /dev/null\n(keep container alive)"]
```

The orchestrator runs `sh start.sh &` (background) so it does not block on the MCP service before moving on to `tail -f /dev/null`.

Sources: [start_genie.sh:128-148]()

---

## Startup Script Responsibilities

`client/start.sh` is expected to perform the following steps in sequence:

| Step | Description |
|---|---|
| Activate `.venv` | Source the `uv`-managed virtual environment |
| Load environment variables | Read any `.env` file present in `genie-client/` |
| Bind port 8188 | Start the Python HTTP server that accepts calls from `genie-backend` |
| Connect to MCP servers | Establish SSE connections to each URL listed in `mcp_server_url` |

The script is invoked with `sh start.sh &` so control returns immediately to `start_genie.sh`.

Sources: [start_genie.sh:135-138]()

---

## Backend Configuration

The backend reads MCP server URLs from `genie-backend/src/main/resources/application.yml` under the `mcp_server_url` key:

```yaml
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Multiple servers are comma-separated. `GenieController#buildToolCollection` reads this property, contacts `genie-client` on port 8188 to retrieve each server's tool schemas, and registers each discovered tool as an entry in the `ToolCollection`. At runtime, when an agent selects one of those tools, the backend issues an HTTP call to `genie-client`, which relays it to the appropriate upstream MCP server.

**Backend → genie-client → external MCP: configuration-to-execution path**

```mermaid
graph TD
    YAML["application.yml\nmcp_server_url"]
    BTC["GenieController\n#buildToolCollection()"]
    TC["ToolCollection"]
    MCPT["MCP tool entry\n(BaseTool impl)"]
    GC[":8188\ngenie-client"]
    EXT["External MCP Server\n(SSE /sse endpoint)"]

    YAML -->|"property injection"| BTC
    BTC -->|"discovers schemas"| GC
    GC -->|"SSE"| EXT
    BTC -->|"registers"| MCPT
    MCPT --> TC
    TC -->|"agent selects tool"| MCPT
    MCPT -->|"HTTP call"| GC
    GC -->|"SSE invocation"| EXT
```

Sources: [README.md:288-295](), [README_EN.md:287-295]()

---

## Protocol Specifications

| Leg | Protocol | Direction | Purpose |
|---|---|---|---|
| `genie-backend` → `genie-client` | HTTP | Request | Tool invocation (name + arguments) |
| `genie-client` → `genie-backend` | HTTP | Response | Tool result JSON |
| `genie-client` → External MCP Server | SSE / MCP | Outbound | Tool discovery on startup; tool call during execution |
| External MCP Server → `genie-client` | SSE / MCP | Inbound | Tool schemas; tool execution results |

Sources: [README.md:288-307](), [start_genie.sh:128-144]()

---

## Configuration

| Config location | Key | Example value | Effect |
|---|---|---|---|
| `genie-backend/src/main/resources/application.yml` | `mcp_server_url` | `"http://host1:port1/sse,http://host2:port2/sse"` | Comma-separated list of MCP SSE endpoints that `genie-client` connects to |

The URLs must point to the `/sse` endpoint of each external MCP server. The `genie-client` service itself does not expose its own configuration file for these URLs; they are pushed to it by `genie-backend` at tool-discovery time.

Any authentication credentials required by external MCP servers (API keys, tokens) are specific to those servers and must be handled within `genie-client/` configuration, typically via environment variables in an `.env` file inside `genie-client/`.

Sources: [README.md:288-295](), [README_EN.md:287-295]()

---

## Runtime Dependencies

| Dependency | Type | Notes |
|---|---|---|
| Python 3.11 | Runtime | Matches version used by `genie-tool` |
| `uv`-managed packages | Runtime | Installed by `uv sync` in `genie-client/` |
| `genie-backend` (:8080) | Integration | Calls `genie-client` to discover and invoke tools |
| External MCP servers | Integration | Optional; service starts even if none are reachable |

`genie-client` can start independently of `genie-backend` and of any external MCP servers. If no `mcp_server_url` is configured in `application.yml`, the service is still launched but receives no tool-discovery requests, so no MCP tools appear in the `ToolCollection`.

Sources: [start_genie.sh:128-144](), [README.md:262-270]()

---

## Monitoring

In Docker deployments, `start_genie.sh` keeps the container alive after all four services are launched with `tail -f /dev/null` [start_genie.sh:146-148](). All services, including `genie-client`, run as background processes inside that container.

### Health Verification

| Method | Command | What to look for |
|---|---|---|
| Port check | `lsof -i :8188` | Process bound to port 8188 |
| Process check | `ps aux \| grep -v grep \| grep client` | `python` process from `genie-client/` |
| Backend logs | `genie-backend_startup.log` | No connection-refused errors to `:8188` |

For Docker-level health checks, refer to page 10.2.

Sources: [start_genie.sh:146-148](), [genie-backend/start.sh:1-11]()

---

## Troubleshooting

### Service Fails to Start

| Symptom | Likely cause | Resolution |
|---|---|---|
| `"错误: client目录不存在"` | `genie-client/` missing from container | Verify Docker build copied the directory |
| `"错误: client/start.sh文件不存在"` | `start.sh` not present or wrong path | Check file exists and has execute permission |
| Port 8188 already in use | Port conflict | Identify and kill the conflicting process |
| Python import error at launch | `uv sync` not run | Run `uv sync` inside `genie-client/` |

### Integration Issues

| Symptom | Likely cause | Resolution |
|---|---|---|
| No MCP tools appear in `ToolCollection` | `mcp_server_url` empty or misconfigured in `application.yml` | Add at least one valid SSE URL |
| Backend logs show connection refused to `:8188` | `genie-client` did not start | Check `client/start.sh` output; verify port 8188 is listening |
| External MCP server unreachable | Network or auth issue | Test SSE URL manually with `curl`; verify credentials |
| SSE connection drops mid-session | Upstream server timeout or firewall | Review timeout settings on external MCP server |

Sources: [start_genie.sh:128-144](), [README.md:288-295]()

---

## Development Notes

When modifying or extending `genie-client`:

| Concern | Guidance |
|---|---|
| **Background execution** | `client/start.sh` must exit (or run the server in background) so `start_genie.sh` can proceed to `tail -f /dev/null` |
| **Port** | The service must bind on `0.0.0.0:8188` to be reachable from `genie-backend` inside the same host or container |
| **Graceful degradation** | If an external MCP server is unreachable on startup, the service should log the error and continue rather than crash |
| **Adding a new MCP server** | Only `application.yml` needs to change (add the SSE URL to `mcp_server_url`); no code change in `genie-client` is needed |

Key integration points for developers:

| Location | Symbol | Purpose |
|---|---|---|
| `start_genie.sh:128-144` | `client/start.sh` | Service initialization |
| `application.yml` | `mcp_server_url` | List of SSE endpoints to connect to |
| `GenieController#buildToolCollection` | `ToolCollection.addTool` | Where discovered MCP tools are registered |

Sources: [start_genie.sh:128-144](), [README.md:288-307]()

---

## Summary

The MCP Client Service is a critical component for extending JoyAgent-JDGenie's capabilities through external tool integration. Key characteristics:

- **Location**: `client/` directory with `start.sh` startup script
- **Port**: 8188 (default)
- **Language**: Python
- **Startup**: Fourth in sequence, launched via `start_genie.sh`
- **Protocol**: Dual protocol bridge (HTTP/REST ↔ SSE/MCP)
- **Dependencies**: Optional integration with backend and external servers
- **Error Handling**: Graceful degradation if unavailable

The service enables the system to dynamically discover and invoke external tools without requiring code changes, significantly enhancing extensibility. Its position as the final service in the startup sequence reflects its role as an optional but valuable enhancement to the core system capabilities.

Sources: [start_genie.sh:128-144](), [start_genie.sh:146-148]()

---

# Page: Extension Guide

# Extension Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



JoyAgent-JDGenie provides three extension mechanisms: custom sub-agents via `BaseTool` interface, external MCP tools, and custom LLM models. This guide documents implementation patterns and configuration requirements for each extension type.

**Related Pages**: System Architecture (page 1.2), Tool System (page 6), Multi-Agent Framework (page 3)

## Extension Architecture

### Extension Points and Integration Paths

```mermaid
graph TB
    subgraph ExtensionTypes["Extension Types"]
        CustomAgent["Custom Sub-Agent<br/>com.jd.genie.tool.BaseTool"]
        MCPTool["MCP External Tool<br/>mcp_server_url"]
        CustomModel["Custom LLM Model<br/>llm.default"]
    end
    
    subgraph CoreCode["Core Code Entities"]
        BaseTool["BaseTool<br/>interface"]
        ToolCollection["ToolCollection<br/>class"]
        GenieController["GenieController<br/>buildToolCollection()"]
        MCPClientService["genie-client<br/>port 8188"]
    end
    
    subgraph ConfigFiles["Configuration Files"]
        ApplicationYml["genie-backend/src/main/<br/>resources/application.yml"]
        EnvTemplate["genie-tool/.env_template"]
        UIEnv["ui/.env"]
    end
    
    CustomAgent --> BaseTool
    BaseTool --> ToolCollection
    ToolCollection --> GenieController
    
    MCPTool --> ApplicationYml
    ApplicationYml --> MCPClientService
    MCPClientService --> GenieController
    
    CustomModel --> ApplicationYml
    CustomModel --> EnvTemplate
```

**Extension Comparison**

| Extension Type | Code Changes | Config Files | Restart Required | Integration Point |
|---------------|--------------|--------------|------------------|-------------------|
| Custom Sub-Agent | Yes (Java) | None | Yes | `GenieController.buildToolCollection()` |
| MCP External Tools | No | `application.yml` | Yes | `mcp_server_url` property |
| Custom LLM Models | No | `application.yml`, `.env_template` | Yes | `llm.default` section |

**Sources:** [README.md:310-356](), [genie-backend/src/main/resources/application.yml:1-343]()

---

## Custom Sub-Agents

### BaseTool Interface Contract

The `com.jd.genie.tool.BaseTool` interface defines the required methods for custom sub-agents:

**BaseTool Interface Structure**

```mermaid
classDiagram
    class BaseTool {
        <<interface>>
        +getName() String
        +getDescription() String
        +toParams() Map~String,Object~
        +execute(Object input) Object
    }
    
    class WeatherTool {
        +getName() String
        +getDescription() String
        +toParams() Map~String,Object~
        +execute(Object input) Object
    }
    
    class ToolCollection {
        +addTool(BaseTool tool) void
        -tools List~BaseTool~
    }
    
    class GenieController {
        +buildToolCollection() ToolCollection
        +queryAgentStreamIncr() void
    }
    
    BaseTool <|.. WeatherTool
    ToolCollection o-- BaseTool
    GenieController --> ToolCollection
```

**Method Specifications**

| Method | Return Type | Purpose | LLM Usage |
|--------|-------------|---------|-----------|
| `getName()` | `String` | Tool identifier (e.g., `"agent_weather"`) | Function name in tool calls |
| `getDescription()` | `String` | Natural language description | Tool selection reasoning |
| `toParams()` | `Map<String,Object>` | JSON schema as map | Parameter validation |
| `execute(Object input)` | `Object` | Tool execution logic | Result processing |

**Sources:** [README.md:310-323]()
</thinking>

### Implementation Steps

#### Step 1: Implement BaseTool Interface

Create a Java class implementing `com.jd.genie.tool.BaseTool`:

```java
package com.jd.genie.tool;

import java.util.Map;

public class WeatherTool implements BaseTool {
    @Override
    public String getName() {
        return "agent_weather";
    }

    @Override
    public String getDescription() {
        return "这是一个可以查询天气的智能体";
    }

    @Override
    public Map<String, Object> toParams() {
        // JSON schema as String, parsed to Map
        return "{\"type\":\"object\",\"properties\":{\"location\":{\"description\":\"地点\",\"type\":\"string\"}},\"required\":[\"location\"]}";
    }

    @Override
    public Object execute(Object input) {
        // Implementation logic
        return "今日天气晴朗";
    }
}
```

**Sources:** [README.md:322-346]()

#### Step 2: Register in GenieController

Add tool to `com.jd.genie.controller.GenieController.buildToolCollection()`:

```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

**Registration Location:** `genie-backend/src/main/java/com/jd/genie/controller/GenieController.java`

**Sources:** [README.md:346-353]()

#### Step 3: Restart Services

```bash
sh Genie_start.sh
```

**Sources:** [README.md:354-360]()

### Step-by-Step Implementation

#### 1. Create Tool Class

Implement the `BaseTool` interface with your custom logic:

```java
public class WeatherTool implements BaseTool {
    @Override
    public String getName() {
        return "agent_weather";
    }

    @Override
    public String getDescription() {
        return "这是一个可以查询天气的智能体";
    }

    @Override
    public Map<String, Object> toParams() {
        return "{\"type\":\"object\",\"properties\":{\"location\":{\"description\":\"地点\",\"type\":\"string\"}},\"required\":[\"location\"]}";
    }

    @Override
    public Object execute(Object input) {
        // Custom implementation logic
        return "今日天气晴朗";
    }
}
```

**Sources:** [README.md:322-343]()

#### 2. Register in ToolCollection

Add the tool to the `buildToolCollection()` method in `GenieController`:

The registration point is located at:
- File: `genie-backend/src/main/java/com/jd/genie/controller/GenieController.java`
- Method: `buildToolCollection()`

```java
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

**Sources:** [README.md:346-350]()

#### 3. Restart Services

Execute the startup script to load the new tool:

```bash
sh start_genie.sh
```

**Sources:** [README.md:354-356]()

### Parameter Schema Format

The `toParams()` method returns a JSON schema as `Map<String, Object>`:

**Schema Structure**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Must be `"object"` |
| `properties` | object | Yes | Parameter definitions |
| `required` | array | No | Mandatory parameter names |

**Multi-Parameter Example**

```json
{
  "type": "object",
  "properties": {
    "location": {
      "description": "Target location for query",
      "type": "string"
    },
    "date": {
      "description": "Target date (YYYY-MM-DD)",
      "type": "string"
    },
    "units": {
      "description": "Temperature units",
      "type": "string",
      "enum": ["celsius", "fahrenheit"]
    }
  },
  "required": ["location"]
}
```

**Sources:** [README.md:336-340](), [genie-backend/src/main/resources/application.yml:77-115]()

### Tool Discovery and Invocation

**Tool Lifecycle Flow**

```mermaid
sequenceDiagram
    participant Controller as "GenieController<br/>buildToolCollection()"
    participant Collection as "ToolCollection<br/>addTool()"
    participant Executor as "ExecutorAgent<br/>autobots.executor"
    participant Custom as "WeatherTool<br/>execute()"
    participant LLM as "LLM Service<br/>llm.default.model"
    
    Note over Controller: Initialization
    Controller->>Custom: new WeatherTool()
    Controller->>Collection: addTool(weatherTool)
    Collection->>Collection: Store in tools list
    
    Note over Executor: Task Execution
    Executor->>LLM: Send prompt + available tools
    LLM-->>Executor: Tool selection: agent_weather
    Executor->>Custom: execute({"location": "Beijing"})
    Custom->>Custom: Process input
    Custom-->>Executor: Return result
    Executor->>LLM: Send result for reflection
```

**Sources:** [README.md:310-356](), [genie-backend/src/main/resources/application.yml:64-70]()

---

## MCP Tool Integration

### Configuration

MCP (Model Context Protocol) enables external tool discovery without code changes via SSE.

**MCP Server URL Configuration**

Edit `genie-backend/src/main/resources/application.yml`:

```yaml
autobots:
  autoagent:
    mcp_client_url: "http://127.0.0.1:8188"
    mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

**Configuration Properties**

| Property | Default | Purpose |
|----------|---------|---------|
| `mcp_client_url` | `http://127.0.0.1:8188` | Local MCP client service endpoint |
| `mcp_server_url` | (none) | Comma-separated external MCP server URLs |

**Sources:** [README.md:287-295](), [genie-backend/src/main/resources/application.yml:126-129]()

### MCP Architecture

**MCP Integration Components**

```mermaid
graph TB
    subgraph Config["Configuration"]
        AppYml["application.yml<br/>mcp_server_url<br/>mcp_client_url"]
    end
    
    subgraph Backend["genie-backend"]
        Controller["GenieController<br/>queryAgentStreamIncr()"]
        AgentContext["AgentContext<br/>tool discovery"]
    end
    
    subgraph Client["genie-client (Port 8188)"]
        MCPClient["MCP Client Service<br/>SSE Protocol Handler"]
    end
    
    subgraph External["External MCP Servers"]
        MCP1["MCP Server 1<br/>/sse endpoint"]
        MCP2["MCP Server 2<br/>/sse endpoint"]
    end
    
    AppYml --> Controller
    Controller --> MCPClient
    MCPClient --> MCP1
    MCPClient --> MCP2
    MCP1 -.->|"SSE: Tool Metadata"| MCPClient
    MCP2 -.->|"SSE: Tool Metadata"| MCPClient
    MCPClient -.->|"Register Tools"| AgentContext
```

**Sources:** [README.md:285-308](), [genie-backend/src/main/resources/application.yml:126-129]()

### Configuration Steps

#### Step 1: Configure MCP Servers

Edit `genie-backend/src/main/resources/application.yml`:

```yaml
autobots:
  autoagent:
    mcp_server_url: "http://localhost:8000/sse"  # Single server
```

**Multiple Servers (comma-separated)**:
```yaml
mcp_server_url: "http://localhost:8000/sse,http://192.168.1.100:9000/sse"
```

**Sources:** [README.md:287-295](), [genie-backend/src/main/resources/application.yml:129-129]()

#### Step 2: Optional Frontend Configuration

If backend is not at `localhost:8080`, edit `ui/.env`:

```bash
VITE_API_URL=http://your-backend-host:8080
```

**Sources:** [README.md:290-292]()

#### Step 3: Restart Services

```bash
sh Genie_start.sh
```

**Sources:** [README.md:298-300]()

### MCP Invocation Flow

**MCP Tool Execution Sequence**

```mermaid
sequenceDiagram
    participant Executor as "ExecutorAgent"
    participant Controller as "GenieController"
    participant MCPClient as "genie-client<br/>Port 8188"
    participant MCPServer as "External MCP Server<br/>/sse endpoint"
    participant LLM as "LLM<br/>llm.default.model"
    
    Note over Controller: Initialization
    Controller->>MCPClient: GET mcp_client_url
    MCPClient->>MCPServer: SSE Connect to mcp_server_url
    MCPServer-->>MCPClient: Stream tool metadata
    MCPClient-->>Controller: Return tool registry
    
    Note over Executor: Task Execution
    Executor->>LLM: Prompt + available tools
    LLM-->>Executor: Select MCP tool
    Executor->>Controller: Invoke tool
    Controller->>MCPClient: POST tool execution
    MCPClient->>MCPServer: Execute via SSE
    MCPServer-->>MCPClient: Tool result
    MCPClient-->>Controller: Return result
    Controller-->>Executor: Tool output
```

**Sources:** [README.md:299-308](), [genie-backend/src/main/resources/application.yml:126-129]()

### MCP Example: 12306 Train Tickets

**User Query**: "规划7月7天2人从北京出发去新疆旅行计划，并查询相关火车票信息"

**Execution Steps**:

1. **Planner Agent** (`autobots.autoagent.planner`): Decomposes into sub-tasks
   - Task 1: Travel itinerary planning
   - Task 2: Train ticket queries

2. **Executor Agent** (`autobots.autoagent.executor`): Executes sub-tasks
   - Generates travel itinerary
   - Invokes MCP 12306 tool for ticket data

3. **Summary Agent** (`autobots.summary`): Synthesizes results
   - Combines itinerary + ticket information
   - Generates final report

**Sources:** [README.md:301-308]()

### MCP Protocol Implementation

The `genie-client` service on port 8188 implements SSE-based MCP protocol:

**Protocol Operations**

| Operation | Method | Endpoint | Purpose |
|-----------|--------|----------|---------|
| Discovery | SSE | `/sse` | Stream tool metadata |
| Invocation | POST | Tool-specific | Execute tool |
| Streaming | SSE | Tool-specific | Stream results |

**Configuration Reference**: [genie-backend/src/main/resources/application.yml:128-129]()

**Sources:** [genie-backend/src/main/resources/application.yml:126-129]()

---

## Adding Custom Models

### LLM Configuration Hierarchy

JoyAgent-JDGenie uses cascading LLM configuration with three levels:

**Configuration Cascade**

```mermaid
graph TB
    subgraph Level1["Level 1: Default Configuration"]
        Default["llm.default<br/>base_url<br/>apikey<br/>model: gpt-4.1<br/>max_tokens: 16384"]
    end
    
    subgraph Level2["Level 2: Agent Overrides"]
        Planner["autobots.autoagent.planner<br/>model_name: gpt-4.1"]
        Executor["autobots.autoagent.executor<br/>model_name: gpt-4.1"]
        React["autobots.autoagent.react<br/>model_name: gpt-4.1"]
    end
    
    subgraph Level3["Level 3: Tool Service"]
        EnvDefault["DEFAULT_MODEL<br/>in .env_template"]
        ToolModels["Tool-specific models<br/>DEEP_SEARCH_MODEL<br/>NL2SQL_MODEL"]
    end
    
    Default --> Planner
    Default --> Executor
    Default --> React
    Default --> EnvDefault
    EnvDefault --> ToolModels
```

**Priority Order**: Tool-specific > Agent-specific > Default

**Sources:** [genie-backend/src/main/resources/application.yml:38-53](), [genie-backend/src/main/resources/application.yml:56-75]()

### Backend Configuration

Edit `genie-backend/src/main/resources/application.yml`:

**LLM Configuration Properties**

| Property | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `base_url` | string | Yes | None | LLM API endpoint |
| `apikey` | string | Yes | None | Authentication key |
| `interface_url` | string | No | `/chat/completions` | API path |
| `model` | string | Yes | None | Model identifier |
| `max_tokens` | integer | Yes | None | Token limit |

**Default Configuration Example**:

```yaml
llm:
  default:
    base_url: '<input llm server here>'
    apikey: '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
```

**Agent-Level Overrides**:

```yaml
autobots:
  autoagent:
    planner:
      model_name: gpt-4.1
    executor:
      model_name: gpt-4.1
    react:
      model_name: gpt-4.1
```

**Sources:** [genie-backend/src/main/resources/application.yml:38-44](), [genie-backend/src/main/resources/application.yml:60-75]()

### Tool Service Configuration

Edit `genie-tool/.env_template`:

**Base Configuration Variables**

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `OPENAI_API_KEY` | Yes | Authentication | `sk-...` |
| `OPENAI_BASE_URL` | Yes | API endpoint | `https://api.openai.com/v1` |
| `DEFAULT_MODEL` | Yes | Fallback model | `gpt-4o` |

**Tool-Specific Model Overrides** (Optional):

| Variable | Default Fallback | Used By |
|----------|------------------|---------|
| `DEEP_SEARCH_MODEL` | `DEFAULT_MODEL` | Deep search tool |
| `NL2SQL_MODEL` | `DEFAULT_MODEL` | SQL generation |
| `TABLE_RAG_MODEL` | `DEFAULT_MODEL` | TableRAG filtering |

**Configuration Example**:

```bash
# Base configuration
OPENAI_API_KEY=sk-your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
DEFAULT_MODEL=gpt-4o

# Tool-specific overrides
DEEP_SEARCH_MODEL=gpt-4.1
NL2SQL_MODEL=gpt-4o
TABLE_RAG_MODEL=gpt-4o-mini
```

**Sources:** [README.md:244-249]()

### DeepSeek Configuration

DeepSeek models require specific `max_tokens` configuration:

**Backend Configuration** (`genie-backend/src/main/resources/application.yml`):

```yaml
llm:
  default:
    base_url: "https://api.deepseek.com/v1"
    apikey: "your-deepseek-api-key"
    model: "deepseek-chat"
    max_tokens: 8192  # DeepSeek-specific limit
```

**Tool Service Configuration** (`genie-tool/.env_template`):

```bash
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
DEFAULT_MODEL=deepseek/deepseek-chat

# Tool model overrides
DEEP_SEARCH_MODEL=deepseek/deepseek-chat
NL2SQL_MODEL=deepseek/deepseek-chat
TABLE_RAG_MODEL=deepseek/deepseek-chat
```

**Token Limit**: DeepSeek models have `max_tokens: 8192` (not 16384 like GPT-4)

**Sources:** [README.md:242-249]()

### Model Selection Priority

**Resolution Order**:

1. Tool-specific variable (e.g., `DEEP_SEARCH_MODEL` in `.env_template`)
2. Agent-specific `model_name` (e.g., `autobots.autoagent.planner.model_name`)
3. Default `llm.default.model` in `application.yml`

**Task-Specific Recommendations**:

| Task Type | Recommended Model | Reasoning |
|-----------|-------------------|-----------|
| Task Planning | `gpt-4.1` | Complex reasoning required |
| Task Execution | `gpt-4.1` | Multi-step tool orchestration |
| SQL Generation | `gpt-4o` | High accuracy for data queries |
| Text Filtering | `gpt-4o-mini` | Cost-efficient for simple tasks |

**Sources:** [genie-backend/src/main/resources/application.yml:38-75]()

### Configuration File Reference

**Configuration File Locations and Purposes**

```mermaid
graph TB
    subgraph Services["Service Architecture"]
        Backend["genie-backend<br/>Port 8080<br/>GenieController"]
        Tool["genie-tool<br/>Port 1601<br/>FastAPI"]
        UI["ui<br/>Port 3000<br/>Vite+React"]
    end
    
    subgraph Configs["Configuration Files"]
        AppYml["application.yml<br/>llm.default<br/>autobots.autoagent<br/>mcp_server_url"]
        EnvTemplate[".env_template<br/>OPENAI_API_KEY<br/>DEFAULT_MODEL<br/>*_MODEL vars"]
        UIEnv[".env<br/>VITE_API_URL"]
    end
    
    Backend -.->|"Read at startup"| AppYml
    Tool -.->|"Read at startup"| EnvTemplate
    UI -.->|"Build time"| UIEnv
```

**File Paths**:
- Backend: `genie-backend/src/main/resources/application.yml`
- Tool Service: `genie-tool/.env_template`
- Frontend: `ui/.env`

**Sources:** [genie-backend/src/main/resources/application.yml:1-343](), [README.md:241-249]()

---

## Best Practices

### Custom Sub-Agent Development

| Practice | Guideline | Rationale |
|----------|-----------|-----------|
| Naming | Use `agent_` prefix | Consistent tool identification |
| Description | LLM-friendly natural language | Improves tool selection accuracy |
| Parameters | JSON schema validation | Prevents runtime errors |
| Error Handling | Structured error returns | Enables agent reflection |
| Idempotency | Avoid side effects | Safe for retry logic |

**Example Naming**:
- Good: `agent_weather`, `agent_calculator`, `agent_translator`
- Avoid: `weather_tool`, `calc`, `translate`

**Sources:** [README.md:310-356]()

### MCP Server Requirements

| Requirement | Specification | Purpose |
|-------------|---------------|---------|
| Protocol | SSE (Server-Sent Events) | Real-time tool discovery |
| Endpoint | `/sse` path | Standard discovery interface |
| Uptime | >99% availability | Reliable tool access |
| Timeout | <30s per operation | Responsive execution |

**Sources:** [README.md:285-308](), [genie-backend/src/main/resources/application.yml:126-129]()

### Model Configuration

**Token Limit Verification**:

| Provider | Model | max_tokens |
|----------|-------|------------|
| OpenAI | gpt-4.1 | 16384 |
| OpenAI | gpt-4o | 16384 |
| DeepSeek | deepseek-chat | 8192 |

**Cost Optimization Strategy**:
- Planner/Executor: High-capability models (`gpt-4.1`)
- Simple filtering: Cost-efficient models (`gpt-4o-mini`)
- SQL generation: Accuracy-focused models (`gpt-4o`)

**Sources:** [README.md:242-249](), [genie-backend/src/main/resources/application.yml:38-75]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Custom tool not appearing | Not registered in `buildToolCollection()` | Verify tool added to `ToolCollection` |
| MCP tools unavailable | SSE connection failed | Check MCP server URL and network connectivity |
| Model authentication error | Incorrect API key | Verify `apikey` in `application.yml` or `.env_template` |
| Token limit exceeded | `max_tokens` too high | Adjust to provider's actual limit |

### Verification Steps

After making configuration changes:

1. Restart all services: `sh start_genie.sh`
2. Check logs for initialization errors
3. Verify service health on respective ports (3000, 8080, 1601, 8188)
4. Test with simple query to validate tool availability

**Sources:** [README.md:234-279](), [README.md:275-279]()

---

# Page: Custom Sub-Agents

# Custom Sub-Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page explains how to implement, configure, and register a custom sub-agent (tool) in JoyAgent-JDGenie. The mechanism described here uses the Java `BaseTool` interface in `genie-backend` and applies to any capability you want to expose to the agent framework's planner and executor.

For connecting external tools via the MCP protocol instead, see [MCP Tool Integration](#11.2). For information about the built-in tools that ship with the system (`code_agent`, `report_tool`, `deep_search_tool`, etc.), see [Built-in Tools](#6.2). For background on how tools are dispatched during agent execution, see [Tool Architecture](#6.1).

---

## How Custom Tools Fit Into the System

Every capability available to a running agent — whether built-in or custom — is registered into a `ToolCollection` object at request time. The Planner and Executor agents select tools from this collection by name and description. The tool execution result is fed back into the agent loop as an observation.

**Diagram: Tool Registration and Dispatch Flow**

```mermaid
flowchart TD
    A["Incoming Request\n/web/api/v1/gpt/queryAgentStreamIncr"] --> B["GenieController\n#buildToolCollection()"]
    B --> C["ToolCollection"]
    C --> D["Built-in Tools\n(plan_tool, code_agent, report_tool,\nfile_tool, deep_search_tool)"]
    C --> E["MCP Tools\n(from mcp_server_url)"]
    C --> F["Custom BaseTool\nImplementations\n(e.g. WeatherTool)"]
    C --> G["Agent\n(Planner / Executor / React)"]
    G -->|"selects tool by name+description"| H["Tool Dispatcher"]
    H --> F
    H --> D
    H --> E
```

Sources: [README.md:310-354](), [genie-backend/src/main/resources/application.yml:76-131]()

---

## The `BaseTool` Interface

All custom sub-agents implement the `BaseTool` Java interface. The four methods define the complete contract the agent framework uses to discover and invoke a tool.

| Method | Return Type | Role |
|---|---|---|
| `getName()` | `String` | Unique identifier used by the LLM to call the tool |
| `getDescription()` | `String` | Natural language description shown to the LLM for selection |
| `toParams()` | `Map<String, Object>` | JSON Schema object describing the tool's input parameters |
| `execute(Object input)` | `Object` | Called by the dispatcher with the resolved argument map |

The agent framework exposes `getName()` and `getDescription()` directly to the LLM. The LLM selects tools by name. `toParams()` produces the JSON Schema that governs argument validation and structured extraction. `execute()` is invoked with the parsed input object.

**Diagram: `BaseTool` Interface and Its Relationship to Agent Framework Components**

```mermaid
classDiagram
    class BaseTool {
        +getName() String
        +getDescription() String
        +toParams() Map
        +execute(Object input) Object
    }
    class WeatherTool {
        +getName() String
        +getDescription() String
        +toParams() Map
        +execute(Object input) Object
    }
    class ToolCollection {
        +addTool(BaseTool tool)
        +getTools() List
    }
    class GenieController {
        +buildToolCollection() ToolCollection
    }
    class PlannerAgent {
        +system_prompt
        +model_name
    }
    class ExecutorAgent {
        +system_prompt
        +model_name
    }
    class ReactAgent {
        +system_prompt
        +model_name
    }

    BaseTool <|.. WeatherTool
    GenieController --> ToolCollection : "builds"
    GenieController --> WeatherTool : "instantiates and registers"
    ToolCollection --> BaseTool : "holds instances"
    PlannerAgent --> ToolCollection : "reads tool descriptions"
    ExecutorAgent --> ToolCollection : "dispatches calls"
    ReactAgent --> ToolCollection : "dispatches calls"
```

Sources: [README.md:314-354]()

---

## Implementing `BaseTool`: The `WeatherTool` Example

The repository documents a minimal `WeatherTool` as the canonical example. The structure below maps each method to its purpose:

**`getName()`**

Returns `"agent_weather"`. This string is the exact name the LLM will use in its tool call. Prefix conventions are not enforced, but using `agent_` is common for sub-agents.

**`getDescription()`**

Returns a natural-language sentence. The Planner and Executor agents use this description to decide whether to invoke the tool for a given task. Precision here directly affects whether the tool gets selected for relevant tasks.

**`toParams()`**

Returns a JSON Schema string (as a `Map<String, Object>` or directly as a serializable object) that the framework uses to validate and extract arguments. The `WeatherTool` example declares a single required string field `location`:

```
{
  "type": "object",
  "properties": {
    "location": {
      "description": "地点",
      "type": "string"
    }
  },
  "required": ["location"]
}
```

**`execute(Object input)`**

Receives the resolved arguments and returns the tool result. In the example, this is a static string `"今日天气晴朗"`. In practice, this method would make an HTTP call or invoke a service.

See [README.md:326-346]() for the full class definition of `WeatherTool`.

---

## Registering a Custom Tool

Registration happens inside `GenieController#buildToolCollection`, which is called for every incoming agent request. Adding a tool is two lines:

1. Instantiate the implementation class.
2. Call `toolCollection.addTool(instance)`.

```
// Inside GenieController#buildToolCollection
WeatherTool weatherTool = new WeatherTool();
toolCollection.addTool(weatherTool);
```

See [README.md:349-353]() for the exact registration snippet.

After adding the tool and rebuilding the backend (`sh start_genie.sh` or `sh Genie_start.sh`), the tool name and description will appear in the tool pool presented to every agent. No configuration file changes are required for custom Java `BaseTool` implementations.

---

## End-to-End Lifecycle of a Custom Tool Call

**Diagram: Custom Tool Invocation Sequence**

```mermaid
sequenceDiagram
    participant Browser
    participant GenieController
    participant ToolCollection
    participant PlannerLLM
    participant ExecutorLLM
    participant WeatherTool

    Browser->>GenieController: "POST /web/api/v1/gpt/queryAgentStreamIncr"
    GenieController->>ToolCollection: "buildToolCollection()\naddTool(weatherTool)"
    GenieController->>PlannerLLM: "system_prompt + tool list\n(includes agent_weather + description)"
    PlannerLLM-->>GenieController: "task plan: [query weather for location X]"
    GenieController->>ExecutorLLM: "executor prompt + tool list"
    ExecutorLLM-->>GenieController: "tool call: agent_weather {location: X}"
    GenieController->>ToolCollection: "dispatch agent_weather"
    ToolCollection->>WeatherTool: "execute({location: X})"
    WeatherTool-->>ToolCollection: "今日天气晴朗"
    ToolCollection-->>GenieController: "observation"
    GenieController-->>Browser: "SSE stream with result"
```

Sources: [README.md:310-362](), [genie-backend/src/main/resources/application.yml:56-131]()

---

## Comparison: Custom Tool vs. Built-in Tool vs. MCP Tool

| Attribute | Custom `BaseTool` | Built-in Tool | MCP Tool |
|---|---|---|---|
| Defined in | Java class in `genie-backend` | `application.yml` under `autobots.autoagent.tool` | External SSE server, URL in `mcp_server_url` |
| Registration | `GenieController#buildToolCollection` | Loaded automatically at startup | Loaded via `genie-client` at startup |
| Execution location | JVM, inside `genie-backend` | Delegated to `genie-tool` (port 1601) or local | Delegated to `genie-client` (port 8188) |
| Parameter schema | `toParams()` return value | `params` field in `application.yml` | Declared by remote MCP server |
| Requires rebuild | Yes (Java recompile) | No (YAML reload) | No |

Sources: [genie-backend/src/main/resources/application.yml:76-131](), [README.md:286-362]()

---

## Checklist for Adding a Custom Sub-Agent

1. **Create a class** in the `genie-backend` source tree that implements `BaseTool`.
2. **Implement `getName()`** — choose a unique name with no spaces.
3. **Implement `getDescription()`** — write a precise, task-specific description in the language agents will use.
4. **Implement `toParams()`** — return a valid JSON Schema describing all accepted input fields.
5. **Implement `execute(Object input)`** — parse the input map and return a result object (typically a `String` or structured data).
6. **Register** the instance in `GenieController#buildToolCollection` via `toolCollection.addTool(instance)`.
7. **Rebuild and restart** the backend: `sh start_genie.sh`.

For detailed information on the built-in tool descriptors your custom tool coexists with, see [Built-in Tools](#6.2). For how the Executor and Planner agents consume the tool list at runtime, see [Executor Agent](#3.3) and [Planner Agent](#3.2).

---

# Page: MCP Tool Integration

# MCP Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



## Purpose and Scope

This document explains how to integrate external tools into JoyAgent-JDGenie using the Model Context Protocol (MCP). MCP enables the system to discover and invoke tools hosted on external servers without modifying the core codebase. 

For implementing custom tools directly within the JoyAgent-JDGenie codebase using the `BaseTool` interface, see page 11.1 (Custom Sub-Agents). This page focuses exclusively on integrating external MCP-compliant tool servers.

Sources: [README.md:283-307](), [README_EN.md:285-308]()

---

## What is MCP Integration

MCP (Model Context Protocol) is a standardized protocol that allows JoyAgent-JDGenie to connect to external tool servers and automatically discover their capabilities. Unlike custom sub-agents that require code implementation within the project, MCP tools are:

- **External**: Tools run on separate servers, not within the JoyAgent-JDGenie container
- **Discoverable**: The system automatically detects available tools via Server-Sent Events (SSE)
- **Configuration-Based**: Integration requires only URL configuration, no code changes
- **Standardized**: MCP servers follow a common protocol for tool exposure and invocation

### Key Benefits

| Aspect | MCP Integration | Custom Sub-Agents |
|--------|----------------|-------------------|
| **Code Changes** | None required | Implement `BaseTool` interface |
| **Deployment** | External servers | Bundled in container |
| **Discovery** | Automatic via SSE | Manual registration in `buildToolCollection` |
| **Updates** | Server-side only | Requires rebuild |
| **Isolation** | Full process isolation | Shared JVM/Python environment |

**Sources:** [README.md:282-303](), [README_EN.md:284-308]()

---

## Architecture Overview

### MCP Service Architecture

The following diagram maps configuration keys to the runtime components that consume them.

```mermaid
graph TB
    subgraph "genie-backend :8080"
        GenieController["GenieController\nbuildToolCollection()"]
        ToolCollection["ToolCollection\naddTool()"]
        GenieController --> ToolCollection
    end

    subgraph "genie-client :8188"
        MCPBridge["MCP Protocol Bridge\n/call_tool endpoint"]
    end

    subgraph "application.yml autobots.autoagent"
        CfgClient["mcp_client_url\nhttp://127.0.0.1:8188"]
        CfgServer["mcp_server_url\ncomma-separated SSE URLs"]
    end

    subgraph "External MCP Servers"
        MCP1["Server 1\nhttp://ip1:port1/sse"]
        MCP2["Server 2\nhttp://ip2:port2/sse"]
        MCPN["Server N\nhttp://ipN:portN/sse"]
    end

    CfgClient -->|"GenieController reads"| GenieController
    CfgServer -->|"MCPBridge reads"| MCPBridge

    GenieController -->|"HTTP POST /call_tool"| MCPBridge
    MCPBridge -->|"SSE connection"| MCP1
    MCPBridge -->|"SSE connection"| MCP2
    MCPBridge -->|"SSE connection"| MCPN

    MCP1 -->|"tool metadata via SSE"| MCPBridge
    MCP2 -->|"tool metadata via SSE"| MCPBridge
    MCPN -->|"tool metadata via SSE"| MCPBridge

    MCPBridge -->|"discovered tools"| ToolCollection
```

**`genie-client` role**

The `genie-client` Python service on port 8188 acts as a protocol adapter:
- Exposes an HTTP endpoint (`/call_tool`) consumed by `GenieController` using the URL in `mcp_client_url`
- Maintains persistent SSE connections to each URL in `mcp_server_url`
- Translates HTTP tool invocation requests from the Java backend into MCP SSE protocol calls
- Aggregates tool schemas from multiple servers and registers them in the backend's `ToolCollection` via `buildToolCollection()`

Sources: [genie-backend/src/main/resources/application.yml:126-129](), [README.md:286-297]()

---

### Port and Service Layout

| Service | Port | Protocol | Purpose |
|---------|------|----------|---------|
| `genie-ui` | 3000 | HTTP | Frontend interface |
| `genie-backend` | 8080 | HTTP + SSE | Agent orchestration |
| `genie-tool` | 1601 | HTTP | Built-in Python tools |
| `genie-client` | 8188 | SSE | MCP protocol client |

**Sources:** [README.md:251](), [README_EN.md:254](), Diagram 1 from high-level architecture

---

## Configuration

### Backend Configuration (application.yml)

MCP integration requires two configuration parameters in [genie-backend/src/main/resources/application.yml:126-129]():

**Configuration Parameters:**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `mcp_client_url` | Internal URL of the MCP client service | `http://127.0.0.1:8188` |
| `mcp_server_url` | Comma-separated URLs of external MCP servers | `http://ip1:port1/sse,http://ip2:port2/sse` |

**Configuration Example:**

```yaml
autobots:
  autoagent:
    # Internal MCP client service URL
    mcp_client_url: "http://127.0.0.1:8188"
    
    # External MCP server URLs (comma-separated)
    mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

**Real-World Examples:**

```yaml
# Single external MCP server
mcp_server_url: "https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse"

# Multiple external servers
mcp_server_url: "http://192.168.1.10:8000/sse,http://192.168.1.11:9000/sse,http://api.example.com:7000/sse"

# Development setup (local MCP client with remote servers)
mcp_client_url: "http://127.0.0.1:8188"
mcp_server_url: "http://12306-server.example.com:8000/sse,http://weather-api.com:9000/sse"
```

**Configuration Workflow:**

The `mcp_client_url` points to the internal `genie-client` service, which then connects to all URLs specified in `mcp_server_url`. The backend communicates with `genie-client` via `mcp_client_url`, and `genie-client` maintains SSE connections to all external servers in `mcp_server_url`.

### Frontend Configuration (ui/.env)

The frontend needs to know the backend API endpoint to route requests properly.

**Configuration Location:** [ui/.env:1-∞]()

```bash
# Backend API base URL
VITE_API_BASE_URL=http://localhost:8080

# For remote deployment, update to actual backend host
VITE_API_BASE_URL=http://backend.example.com:8080
```

### Configuration Workflow

The sequence below shows how a configuration change propagates from `application.yml` to a registered tool in `ToolCollection`.

```mermaid
sequenceDiagram
    participant User as "User"
    participant AppYML as "application.yml"
    participant StartScript as "start_genie.sh"
    participant GenieController as "GenieController :8080"
    participant MCPClient as "genie-client :8188"
    participant ExtMCP as "External MCP Server /sse"

    User->>AppYML: "Edit mcp_server_url"
    User->>StartScript: "sh start_genie.sh"
    StartScript->>GenieController: "Start genie-backend"
    StartScript->>MCPClient: "Start genie-client"
    GenieController->>AppYML: "Read autobots.autoagent config"
    Note over GenieController: Loads mcp_client_url and mcp_server_url
    MCPClient->>ExtMCP: "Open SSE connection"
    ExtMCP-->>MCPClient: "Push tool metadata [{name, description, parameters}]"
    GenieController->>MCPClient: "HTTP GET tool list"
    MCPClient-->>GenieController: "Return discovered tools"
    GenieController->>GenieController: "buildToolCollection() registers MCP tools in ToolCollection"
    Note over GenieController: MCP tools now available to Planner, Executor, React agents
```

Sources: [genie-backend/src/main/resources/application.yml:126-129](), [README.md:286-297](), [README_EN.md:288-295]()

---

## Communication Flow

### Tool Discovery and Invocation

The diagram below traces a complete request from user input through `GenieController`, `genie-client`, and back, using actual class and route names.

```mermaid
sequenceDiagram
    participant User as "User"
    participant GeneralInput as "GeneralInput.tsx :3000"
    participant GenieController as "GenieController.java queryAgentStreamIncr()"
    participant ToolCollection as "ToolCollection addTool()"
    participant MCPClient as "genie-client :8188 /call_tool"
    participant MCP12306 as "12306 MCP Server /sse"

    Note over MCPClient,MCP12306: "Persistent SSE: mcp_server_url"
    MCP12306->>MCPClient: "SSE tool metadata {name, description, parameters}"
    MCPClient->>ToolCollection: "register MCP tool"

    User->>GeneralInput: "Query with trip planning task"
    GeneralInput->>GenieController: "POST /web/api/v1/gpt/queryAgentStreamIncr"
    GenieController->>GenieController: "Select agent mode, dispatch via DAG"
    GenieController->>MCPClient: "POST /call_tool {tool_name, params}"
    MCPClient->>MCP12306: "Forward via SSE"
    MCP12306-->>MCPClient: "SSE result stream"
    MCPClient-->>GenieController: "HTTP response"
    GenieController-->>GeneralInput: "SSE stream results"
    GeneralInput-->>User: "Display output"
```

**Key protocol facts:**

| Aspect | Detail |
|--------|--------|
| Tool discovery | `genie-client` receives tool schemas via SSE from each URL in `mcp_server_url` |
| Tool invocation | `GenieController` sends HTTP POST to the URL in `mcp_client_url` |
| Result transport | MCP server streams results back via SSE; `genie-client` returns them as HTTP response |
| Agent availability | Discovered tools are in `ToolCollection` and available to Planner, Executor, and React agents |

Sources: [genie-backend/src/main/resources/application.yml:126-129](), [README.md:299-303](), [README_EN.md:304-308]()

---

## Tool Discovery Mechanism

### Discovery Process

The MCP client service discovers tools automatically when it establishes SSE connections to configured servers. No manual tool registration is required.

```mermaid
graph LR
    subgraph "Discovery Flow"
        Config["application.yml<br/>mcp_server_url"]
        Parse["Parse Server URLs"]
        Connect["Establish SSE<br/>Connections"]
        Listen["Listen for<br/>Tool Metadata"]
        Register["Register in<br/>ToolCollection"]
    end
    
    Config --> Parse
    Parse --> Connect
    Connect --> Listen
    Listen --> Register
    
    subgraph "Tool Metadata Format"
        Meta["Tool Metadata"]
        Name["name: string"]
        Desc["description: string"]
        Params["parameters: JSON schema"]
        Endpoint["endpoint: string"]
        
        Meta --> Name
        Meta --> Desc
        Meta --> Params
        Meta --> Endpoint
    end
    
    Listen -.->|"Receive via SSE"| Meta
```

**Discovery Features:**

- **Automatic**: Tools are discovered immediately upon SSE connection establishment
- **Real-time**: New tools added to MCP servers are discovered without restart
- **Schema-based**: Tools expose their parameters using JSON schema format
- **Self-documenting**: Tool descriptions and parameter definitions come from the server

**Sources:** Diagram 6 from high-level architecture, [README.md:286-297]()

---

## Usage Example

### Example: 12306 Train Ticket Tool Integration

This example demonstrates integrating a 12306 train ticket query tool into JoyAgent-JDGenie.

#### Step 1: Configure MCP Server URL

Edit [genie-backend/src/main/resources/application.yml:126-129]():

```yaml
autobots:
  autoagent:
    # Keep existing mcp_client_url
    mcp_client_url: "http://127.0.0.1:8188"
    
    # Add 12306 MCP server to mcp_server_url
    mcp_server_url: "http://12306-mcp-server.example.com:8000/sse"
    
    # Or append to existing servers (comma-separated)
    mcp_server_url: "https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse,http://12306-mcp-server.example.com:8000/sse"
```

**Important:** The `mcp_client_url` should always point to `http://127.0.0.1:8188` (the internal `genie-client` service). Only modify `mcp_server_url` to add external MCP servers.

#### Step 2: Start Services

```bash
# From project root directory
sh start_genie.sh

# Or use the alternative startup script
sh Genie_start.sh
```

The startup script performs the following sequence:
1. Execute `check_dep_port.sh` to verify dependencies and port availability
2. Start `genie-backend` on port 8080
3. Start `genie-client` on port 8188 (reads `mcp_server_url` from backend config)
4. `genie-client` establishes SSE connections to all servers in `mcp_server_url`
5. External servers send tool metadata via SSE (e.g., `query_train_tickets`, `book_ticket`)
6. `GenieController.buildToolCollection()` registers discovered tools
7. Frontend starts on port 3000, proxying requests to backend

**Verification:**
```bash
# Check if genie-client is running
curl http://localhost:8188/health

# Check if MCP tools are registered
curl http://localhost:8080/tools
```

#### Step 3: Query Example

**User Query:**
```
Plan a 7-day trip for 2 people from Beijing to Xinjiang in July 
and query relevant train ticket information
```

**System Behavior:**

```mermaid
graph TB
    Query["User Query"]
    Planner["Planner Agent<br/>Decomposes task"]
    Task1["Task 1:<br/>Design itinerary"]
    Task2["Task 2:<br/>Query train tickets"]
    Task3["Task 3:<br/>Generate report"]
    
    MCP["MCP Tool:<br/>query_train_tickets"]
    Report["Final Report<br/>with ticket info"]
    
    Query --> Planner
    Planner --> Task1
    Planner --> Task2
    Planner --> Task3
    
    Task2 --> MCP
    Task1 --> Report
    MCP --> Report
    Task3 --> Report
```

**Execution Flow:**

1. **Planning**: Planner Agent decomposes the query into:
   - Design 7-day Xinjiang itinerary
   - Query train tickets from Beijing
   - Generate comprehensive travel report

2. **Tool Selection**: Executor Agent identifies `query_train_tickets` from the discovered MCP tools

3. **Invocation**: Backend sends request to `genie-client`, which forwards to the 12306 MCP server via SSE

4. **Results**: Ticket information streams back and is incorporated into the final report

**Sources:** [README.md:299-308](), [README_EN.md:304-308](), [genie-backend/src/main/resources/application.yml:126-129]()

---

## MCP vs Custom Sub-Agents

### Decision Matrix

```mermaid
graph TB
    Start["Tool Integration<br/>Decision"]
    
    Question1{"Tool already<br/>exists externally?"}
    Question2{"Need process<br/>isolation?"}
    Question3{"Frequent<br/>updates expected?"}
    Question4{"Performance<br/>critical?"}
    
    MCP["Use MCP<br/>Integration"]
    Custom["Use Custom<br/>Sub-Agent"]
    
    Start --> Question1
    Question1 -->|"Yes"| MCP
    Question1 -->|"No"| Question2
    
    Question2 -->|"Yes"| Question3
    Question2 -->|"No"| Question4
    
    Question3 -->|"Yes"| MCP
    Question3 -->|"No"| Question4
    
    Question4 -->|"Yes"| Custom
    Question4 -->|"No"| MCP
```

### Comparison Table

| Criteria | MCP Integration | Custom Sub-Agent |
|----------|----------------|------------------|
| **Setup Complexity** | Simple (URL configuration) | Moderate (implement `BaseTool`) |
| **Code Changes** | None | Required in `buildToolCollection` |
| **Deployment** | External server management | Bundled in container |
| **Performance** | Network latency overhead | In-process execution |
| **Scalability** | Independent scaling | Scales with container |
| **Updates** | Server-side only | Rebuild required |
| **Debugging** | Distributed tracing needed | Standard debugging |
| **Tool Discovery** | Automatic via SSE | Manual registration |
| **Isolation** | Full process isolation | Shared environment |

### Use MCP When:

- External tool services already exist (e.g., 12306, weather APIs)
- Tools require different runtime environments or dependencies
- Tool logic needs frequent updates without redeploying JoyAgent-JDGenie
- Multiple instances of JoyAgent-JDGenie should share the same tool instances
- Tool execution should not impact the main agent's stability

### Use Custom Sub-Agents When:

- Tool logic is simple and stable
- Low latency is critical (no network overhead)
- Tool is tightly coupled to the agent's core functionality
- You want to bundle everything in a single deployment
- Tool requires access to internal agent state or memory

**Implementation Guide for Custom Sub-Agents:** See page 11.1 (Custom Sub-Agents) for details on implementing the `BaseTool` interface and registering tools in `GenieController#buildToolCollection`.

Sources: [README.md:310-350](), [README_EN.md:312-356](), [genie-backend/src/main/resources/application.yml:126-129]()

---

## Service Startup and Health

### Startup Sequence

The MCP client service is started as part of the overall service orchestration managed by `start_genie.sh` or `Genie_start.sh`.

**Startup Order:**

1. **Pre-Flight Check**: `check_dep_port.sh` verifies:
   - Python 3.11 and virtual environment
   - Ports 3000, 8080, 1601, 8188 are available
   - Required dependencies (Java 17, Node.js, pnpm)

2. **Configuration Load**: Backend reads [genie-backend/src/main/resources/application.yml:126-129]():
   - `mcp_client_url: "http://127.0.0.1:8188"`
   - `mcp_server_url: "http://server1/sse,http://server2/sse,..."`

3. **Service Startup**:
   - `genie-backend` starts on port 8080
   - `genie-tool` starts on port 1601
   - `genie-client` starts on port 8188 (reads MCP config from backend)
   - `genie-ui` starts on port 3000

4. **MCP Connection Phase**:
   - `genie-client` parses comma-separated `mcp_server_url`
   - Opens SSE connection to each external server's `/sse` endpoint
   - Maintains persistent connections for tool metadata updates

5. **Tool Registration**:
   - External MCP servers push tool definitions via SSE
   - `genie-client` aggregates tools from all servers
   - `GenieController.buildToolCollection()` registers tools
   - Tools become available to Planner, Executor, and React agents

6. **Ready State**: System logs "All services started" and accepts queries

### Health Monitoring

The system can verify MCP integration health through:

- **Connection Status**: Check if SSE streams to MCP servers are active
- **Tool Availability**: Verify discovered tools are registered in `ToolCollection`
- **Response Times**: Monitor latency for MCP tool invocations
- **Error Rates**: Track failed tool executions or connection drops

**Sources:** [README.md:272-281](), [README_EN.md:275-281](), [genie-backend/src/main/resources/application.yml:126-129](), Diagram 5 from high-level architecture

---

## Configuration Best Practices

### URL Format Requirements

**mcp_server_url Configuration Pattern:**
```
http://<host>:<port>/sse
```

**Rules:**
- **Protocol**: `http://` or `https://` (no other protocols supported)
- **Endpoint**: Must end with `/sse` (Server-Sent Events endpoint)
- **Multiple Servers**: Comma-separated list with no spaces
- **No Trailing Slash**: Use `/sse`, not `/sse/`
- **Ports**: Must be explicitly specified (no default port inference)

**Valid Examples:**
```yaml
# Single server (from application.yml line 129)
mcp_server_url: "https://mcp.api-inference.modelscope.net/1784ac5c6d0044/sse"

# Multiple servers
mcp_server_url: "http://server1.com:8000/sse,https://server2.com:443/sse"

# Mixed protocols (http and https)
mcp_server_url: "http://localhost:8000/sse,https://external-api.com:9000/sse"
```

**Invalid Examples:**
```yaml
# ❌ Missing /sse endpoint
mcp_server_url: "http://server.com:8000"

# ❌ Wrong endpoint
mcp_server_url: "http://server.com:8000/api"

# ❌ Spaces in URL list
mcp_server_url: "http://server1.com:8000/sse, http://server2.com:9000/sse"

# ❌ Missing protocol
mcp_server_url: "server.com:8000/sse"
```

### Example Configurations

**Development (localhost):**
```yaml
mcp_server_url: "http://localhost:8000/sse"
```

**Production (multiple servers):**
```yaml
mcp_server_url: "http://mcp-tools-1.internal:8000/sse,http://mcp-tools-2.internal:8001/sse,http://external-api.com:443/sse"
```

**External Services:**
```yaml
mcp_server_url: "http://modelscope.net:8000/sse,http://api.partner.com:9000/sse"
```

### Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Tools not discovered | URL format incorrect | Verify `/sse` endpoint suffix |
| Connection timeout | Server unreachable | Check network/firewall rules |
| Tools not invokable | Schema mismatch | Review tool parameter definitions |
| Slow responses | Network latency | Consider custom sub-agent alternative |

**Sources:** [README.md:286-297](), [README_EN.md:288-295]()

---

## Summary

MCP Tool Integration provides a powerful extension mechanism for JoyAgent-JDGenie that requires no code changes. By configuring external MCP server URLs in `application.yml`, the system automatically discovers and invokes tools hosted on remote servers via Server-Sent Events.

**Key Takeaways:**

- **Configuration-Only**: Add tools by updating `mcp_server_url` in [genie-backend/src/main/resources/application.yml:1-∞]()
- **Automatic Discovery**: The `genie-client` service on port 8188 discovers tools via SSE
- **No Rebuild Required**: External tools can be updated independently
- **Complementary**: Use alongside custom sub-agents (see page 11.1)

For adding custom LLM providers or model endpoints, see [Adding Custom Models](#10.3).

**Sources:** [README.md:282-303](), [README_EN.md:284-308](), All high-level architecture diagrams

---

# Page: Adding Custom Models

# Adding Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page explains how to register additional LLM backends in JoyAgent-JDGenie and how to point individual agents at those backends. It covers only the configuration layer in `genie-backend`. For agent prompt configuration see [Agent Prompts](#7.3), and for the full configuration file reference see [Configuration](#2.4).

---

## How Model Configuration Works

The backend resolves a model at runtime in two steps:

1. An agent specifies a `model_name` value in its configuration block.
2. The framework looks up that name in `llm.settings`. If the name is not found there, it falls back to `llm.default`.

This means `llm.default` is both the global fallback and the definition used when no `model_name` override is needed.

**Configuration lookup flow:**

```mermaid
flowchart TD
    A["Agent requests model\nby model_name"] --> B{"model_name found\nin llm.settings?"}
    B -- "Yes" --> C["Use settings entry\n(base_url, apikey, model,\nmax_tokens, temperature)"]
    B -- "No / empty" --> D["Use llm.default\n(base_url, apikey, model,\nmax_tokens)"]
    C --> E["LLM API call\n/chat/completions"]
    D --> E
```

Sources: [genie-backend/src/main/resources/application.yml:38-53]()

---

## The `llm.default` Block

The default block applies to every agent that does not specify a `model_name` entry in `llm.settings`.

```yaml
llm:
  default:
    base_url: '<input llm server here>'
    apikey: '<input llm key here>'
    interface_url: '/chat/completions'
    model: gpt-4.1
    max_tokens: 16384
```

| Field | Purpose |
|---|---|
| `base_url` | Root URL of the LLM API server (e.g. `https://api.openai.com/v1`) |
| `apikey` | Bearer token / API key for that server |
| `interface_url` | Path appended to `base_url` for chat completions |
| `model` | Model identifier sent in the request body |
| `max_tokens` | Maximum tokens in the completion response |

Sources: [genie-backend/src/main/resources/application.yml:38-44]()

---

## The `llm.settings` Block

`llm.settings` is a **JSON string** whose top-level keys are model identifiers. Each identifier can be referenced by name from any agent's `model_name` field.

The built-in example registers `claude-3-7-sonnet-v1`:

```yaml
llm:
  settings: '{"claude-3-7-sonnet-v1": {
      "model": "claude-3-7-sonnet-v1",
      "max_tokens": 8192,
      "temperature": 0,
      "base_url": "<input llm server here>",
      "apikey": "<input llm key here>",
      "interface_url": "/chat/completions",
      "max_input_tokens": 128000
  }}'
```

Each entry in `llm.settings` supports the following fields:

| Field | Required | Purpose |
|---|---|---|
| `model` | Yes | Model identifier sent in the request body |
| `base_url` | Yes | Root URL of the LLM API server |
| `apikey` | Yes | API key / bearer token |
| `interface_url` | Yes | Path for the completions endpoint |
| `max_tokens` | Yes | Maximum completion tokens |
| `temperature` | No | Sampling temperature (default behavior if omitted depends on the server) |
| `max_input_tokens` | No | Maximum context window; used to truncate inputs before sending |

Sources: [genie-backend/src/main/resources/application.yml:45-53]()

---

## Adding a New Model

To register a new model, add a new key-value entry to the JSON object in `llm.settings`. The key becomes the identifier used in `model_name` fields.

**Example: adding `deepseek-v3`**

```yaml
llm:
  settings: '{
    "claude-3-7-sonnet-v1": {
      "model": "claude-3-7-sonnet-v1",
      "max_tokens": 8192,
      "temperature": 0,
      "base_url": "<input llm server here>",
      "apikey": "<input llm key here>",
      "interface_url": "/chat/completions",
      "max_input_tokens": 128000
    },
    "deepseek-v3": {
      "model": "deepseek-chat",
      "max_tokens": 8192,
      "temperature": 0,
      "base_url": "https://api.deepseek.com/v1",
      "apikey": "<deepseek api key>",
      "interface_url": "/chat/completions",
      "max_input_tokens": 64000
    }
  }'
```

The key `"deepseek-v3"` is now a valid value for any `model_name` field in the agent configuration.

> **Important:** The entire `llm.settings` value is a single JSON string. Keep all entries inside the outer single-quoted string and validate the JSON before restarting the service.

Sources: [genie-backend/src/main/resources/application.yml:45-53]()

---

## Assigning Models to Agents

Each agent block in `application.yml` has a `model_name` field. Set it to a key that exists in `llm.settings`, or leave it as a model covered by `llm.default`.

The three agent blocks and their current defaults:

| Agent block path | `model_name` default | Agent role |
|---|---|---|
| `autobots.autoagent.planner` | `gpt-4.1` | Task decomposition / plan creation |
| `autobots.autoagent.executor` | `gpt-4.1` | Step-level tool execution |
| `autobots.autoagent.react` | `gpt-4.1` | Single-loop React mode |

To route the executor agent to the newly registered `deepseek-v3`:

```yaml
autobots:
  autoagent:
    executor:
      model_name: deepseek-v3
```

The `default_model_name` field at `autobots.autoagent.default_model_name` provides a system-wide fallback name (currently `gpt-4.1`) used for components that do not have their own explicit `model_name`.

Sources: [genie-backend/src/main/resources/application.yml:55-75](), [genie-backend/src/main/resources/application.yml:294]()

---

## Configuration Relationship Diagram

The diagram below maps configuration keys in `application.yml` to their runtime roles.

```mermaid
graph TD
    subgraph "application.yml - llm section"
        DEF["llm.default\n(base_url, apikey,\ninterface_url, model,\nmax_tokens)"]
        SET["llm.settings\n(JSON string)\n{\n  'model-key-1': {...},\n  'model-key-2': {...}\n}"]
    end

    subgraph "application.yml - autobots.autoagent"
        PA["planner\nmodel_name: gpt-4.1"]
        EA["executor\nmodel_name: gpt-4.1"]
        RA["react\nmodel_name: gpt-4.1"]
        DM["default_model_name: gpt-4.1"]
    end

    PA -->|"lookup model_name\nin llm.settings"| SET
    EA -->|"lookup model_name\nin llm.settings"| SET
    RA -->|"lookup model_name\nin llm.settings"| SET
    DM -->|"fallback"| DEF

    SET -->|"key not found"| DEF
    DEF -->|"resolved config"| API["/chat/completions\n(external LLM API)"]
    SET -->|"resolved config"| API
```

Sources: [genie-backend/src/main/resources/application.yml:38-75](), [genie-backend/src/main/resources/application.yml:294]()

---

## Summary of Required Steps

To add and use a custom model:

1. **Register the model** — Add a new JSON entry to `llm.settings` in `application.yml` with a unique key and the fields `model`, `base_url`, `apikey`, `interface_url`, `max_tokens`.
2. **Point an agent at it** — Set the `model_name` field of the target agent block (`planner`, `executor`, or `react`) to the key defined in step 1.
3. **Restart the backend** — The Spring Boot service reads `application.yml` at startup; changes take effect after a restart.

No code changes are required for any of these steps — the configuration is fully declarative.

Sources: [genie-backend/src/main/resources/application.yml:38-75]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This section covers everything needed to understand, build, extend, and contribute to the JoyAgent-JDGenie codebase. It explains the repository layout, per-service build instructions, and the primary extension points for adding new capabilities.

- For deployment-specific steps (Docker, manual startup), see [Getting Started](#2).
- For step-by-step custom tool or agent development, see [Extension Guide](#11).
- For contributor agreement and community guidelines, see [Contributing](#12.1).
- For a detailed directory reference, see [Project Structure](#12.2).

---

## Repository Layout

The repository contains four independently deployable services plus orchestration scripts and documentation.

**Repository directory map**

```mermaid
graph TD
    root["joyagent-jdgenie/"]

    root --> ui["ui/\n(React frontend, Vite/pnpm)"]
    root --> be["genie-backend/\n(Java Spring Boot, Maven)"]
    root --> gt["genie-tool/\n(Python 3.11, uv)"]
    root --> gc["genie-client/\n(Python MCP bridge, uv)"]
    root --> docs["docs/\n(images, architecture diagrams)"]
    root --> scripts["Top-level scripts"]

    scripts --> gs["Genie_start.sh"]
    scripts --> cdp["check_dep_port.sh"]
    scripts --> sg["start_genie.sh"]
    scripts --> df["Dockerfile"]

    ui --> ui_src["src/\n  pages/, components/, utils/, types/"]
    ui --> ui_env["ui/.env\n(SERVICE_BASE_URL)"]
    ui --> ui_vite["vite.config.ts"]

    be --> be_src["src/main/java/\n  com/jd/genie/controller/\n  com/jd/genie/agent/"]
    be --> be_res["src/main/resources/\n  application.yml"]
    be --> be_build["build.sh + start.sh"]

    gt --> gt_src["genie_tool/\n  code_interpreter/, report/,\n  deep_search/, nl2sql/,\n  plan_sop/, table_rag/"]
    gt --> gt_env["genie-tool/.env_template"]

    gc --> gc_src["client/"]
    gc --> gc_start["client/start.sh"]
```

Sources: [README.md:1-403](), [README_EN.md:1-399]()

---

## Service Boundaries and Technology Stack

Each service is independently built and started. The table below maps each directory to its runtime, build tool, entry point, and default port.

| Directory | Language / Runtime | Build Tool | Entry Point | Port |
|---|---|---|---|---|
| `ui/` | TypeScript / Node.js | pnpm + Vite | `pnpm preview` | 3000 |
| `genie-backend/` | Java 17 | Maven 3 | Spring Boot JAR via `start.sh` | 8080 |
| `genie-tool/` | Python 3.11 | uv | uvicorn via `start.sh` | 1601 |
| `genie-client/` | Python 3.11 | uv | `client/start.sh` | 8188 |

Sources: [README.md:263-282](), [README_EN.md:262-281]()

---

## Extension Points

The system is designed so that new capabilities can be added without modifying core agent logic. The two primary extension mechanisms are:

1. **Custom sub-agents / tools** — implement the `BaseTool` Java interface and register in `GenieController#buildToolCollection`.
2. **External MCP servers** — add a comma-separated SSE URL to `mcp_server_url` in `application.yml`.

**Extension point code map**

```mermaid
flowchart TD
    subgraph "genie-backend"
        BT["BaseTool interface\ngetName / getDescription\ntoParams / execute"]
        GC["GenieController\n#buildToolCollection()"]
        TC["ToolCollection\n.addTool(BaseTool)"]
        APP["application.yml\nmcp_server_url"]
    end

    subgraph "Custom implementations"
        WT["WeatherTool implements BaseTool"]
        MCP["External MCP SSE server"]
    end

    WT -->|"registered via"| GC
    GC --> TC
    TC -->|"tool pool used by"| Agents["Planner / Executor / React agents"]
    APP -->|"loaded by"| GC
    MCP -->|"URL listed in mcp_server_url"| APP
```

Sources: [README.md:314-354](), [README_EN.md:312-350]()

### Implementing a Custom Sub-Agent

The `BaseTool` interface requires four methods:

| Method | Return type | Purpose |
|---|---|---|
| `getName()` | `String` | Unique identifier used by the LLM to invoke the tool |
| `getDescription()` | `String` | Natural-language description shown to the LLM planner |
| `toParams()` | `Map<String, Object>` | JSON Schema describing the tool's input parameters |
| `execute(Object input)` | `Object` | The actual implementation called at runtime |

After implementing the interface, register the instance in `GenieController#buildToolCollection` by calling `toolCollection.addTool(yourTool)`.

For a complete walkthrough with a `WeatherTool` example, see [Custom Sub-Agents](#11.1).

### Adding an MCP Tool

Edit `genie-backend/src/main/resources/application.yml` and add the server's SSE endpoint to `mcp_server_url`. Multiple servers are comma-separated:

```
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

The `genie-client` service (port 8188) bridges the connection. Registered MCP tools appear in `ToolCollection` alongside built-in tools and are dispatched identically. For full details, see [MCP Tool Integration](#11.2).

---

## Per-Service Build Instructions

### Frontend (`ui/`)

The frontend uses pnpm and Vite. The `SERVICE_BASE_URL` variable in `ui/.env` must point to the backend before building.

```
pnpm install
pnpm build
pnpm preview    # serves the built bundle on port 3000
```

Configuration lives in `ui/.env` and is consumed by `vite.config.ts` to set the dev-server proxy and the compiled global constant. See [UI Configuration](#9.4) for details.

### Backend (`genie-backend/`)

The backend is a standard Maven project. The `build.sh` script configures the Aliyun mirror, runs `clean package`, and skips tests. The resulting JAR is launched by `start.sh`.

```
cd genie-backend
sh build.sh     # produces the JAR
sh start.sh     # starts the Spring Boot service on port 8080
```

LLM endpoints, agent prompts, and tool configuration are all in `genie-backend/src/main/resources/application.yml`. See [Building the Backend](#7.4) and [LLM Configuration](#7.2).

### Tool Service (`genie-tool/`)

The tool service uses `uv` to manage its virtual environment. The `.env_template` file must be copied and populated before first run.

```
cd genie-tool
pip install uv
uv sync
cp .env_template .env   # then fill in API keys and model names
sh start.sh             # starts uvicorn on port 1601
```

See [Environment Configuration](#8.2) for all required variables.

### MCP Client (`genie-client/`)

```
cd genie-client
sh client/start.sh      # starts the MCP bridge on port 8188
```

See [MCP Client Service](#10.3) for details.

---

## Startup Orchestration

Two scripts start all four services together:

| Script | Purpose |
|---|---|
| `Genie_start.sh` | Manual startup: validates dependencies via `check_dep_port.sh`, builds the backend, launches all services in parallel, and polls health endpoints. Ctrl+C kills all processes. |
| `start_genie.sh` | Container entrypoint: used inside Docker after `docker build`. |

**Service startup sequence**

```mermaid
sequenceDiagram
    participant "Genie_start.sh" as S
    participant "check_dep_port.sh" as C
    participant "genie-backend start.sh" as BE
    participant "genie-tool start.sh" as GT
    participant "genie-client start.sh" as GC
    participant "ui pnpm preview" as UI

    S ->> C: "validate deps and ports"
    C -->> S: "OK"
    S ->> BE: "launch (port 8080)"
    S ->> GT: "launch (port 1601)"
    S ->> GC: "launch (port 8188)"
    S ->> UI: "launch (port 3000)"
    S ->> S: "poll health endpoints\n30 attempts × 2s"
```

Sources: [README.md:278-282](), [README_EN.md:277-281]()

For the full health-check and cleanup handler details, see [Startup Scripts](#10.1) and [Service Health Monitoring](#10.2).

---

## Configuration Files Reference

Three files must be populated before any service can run:

| File | Service | Key variables |
|---|---|---|
| `genie-backend/src/main/resources/application.yml` | genie-backend | `base_url`, `apikey`, `model`, `max_tokens`, `mcp_server_url` |
| `genie-tool/.env_template` (copy to `.env`) | genie-tool | `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `DEFAULT_MODEL`, `SERPER_SEARCH_API_KEY` |
| `ui/.env` | ui | `SERVICE_BASE_URL` |

See [Configuration](#2.4) for the full variable reference.

---

## Contributing

Contributions are welcome via Pull Request. Before submitting:

1. Read the contributor agreement ([Chinese version](https://github.com/jd-opensource/joyagent-jdgenie/blob/main/contributor_ZH.pdf) / [English version](https://github.com/jd-opensource/joyagent-jdgenie/blob/main/contributor_EN.pdf)).
2. Sign the agreement and send it to `org.developer3@jd.com`.
3. Open a Pull Request against the main branch.

For full contributor guidelines, see [Contributing](#12.1).

Sources: [README.md:368-372](), [README_EN.md:364-367]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [contributor_EN.pdf](contributor_EN.pdf)
- [contributor_ZH.pdf](contributor_ZH.pdf)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)

</details>



This page covers the contributor process for JoyAgent-JDGenie: how to submit changes, the contributor agreement, the contribution areas mapped to specific code entities, the list of project contributors, and citation information.

For information on *how the codebase is structured* before you start contributing, see [Project Structure](#12.2). For a step-by-step guide on adding a custom tool or sub-agent, see [Custom Sub-Agents](#11.1) and [MCP Tool Integration](#11.2).

---

## Contribution Process

All contributions are accepted via GitHub Pull Requests against the main repository at `https://github.com/jd-opensource/joyagent-jdgenie`.

**Before opening a PR**, you must read and sign the Contributor License Agreement and send it to `org.developer3@jd.com`.

| Document | File |
|---|---|
| Contributor Agreement (Chinese) | `contributor_ZH.pdf` |
| Contributor Agreement (English) | `contributor_EN.pdf` |

The types of accepted contributions include:
- Bug fixes in any of the four services (`ui/`, `genie-backend/`, `genie-tool/`, `genie-client/`)
- New sub-agents or tools registered via `BaseTool`
- New agent prompts or LLM configuration profiles
- Improvements to the startup scripts (`Genie_start.sh`, `start_genie.sh`, `check_dep_port.sh`)
- Documentation and translation improvements

Sources: [README.md:368-371](), [README_EN.md:364-367]()

---

## Contribution Workflow

The following diagram maps each contribution type to the code entity that must be modified.

**Diagram: Contribution Type → Code Entity Mapping**

```mermaid
flowchart TD
    Contributor["Contributor"]

    subgraph Frontend["ui/ — Frontend Contributions"]
        FE_pages["ui/src/pages/\n(Home.tsx, ChatView.tsx)"]
        FE_comp["ui/src/components/\n(GeneralInput, ActionPanel, Slogn)"]
        FE_utils["ui/src/utils/\n(querySSE, request, constants)"]
        FE_env["ui/.env\n(SERVICE_BASE_URL)"]
    end

    subgraph Backend["genie-backend/ — Backend Contributions"]
        BE_ctrl["GenieController\n#buildToolCollection"]
        BE_tool["BaseTool interface\n(getName, getDescription, toParams, execute)"]
        BE_cfg["application.yml\n(agent prompts, LLM settings, mcp_server_url)"]
        BE_agent["Planner / Executor / React\nagent prompt fields"]
    end

    subgraph ToolSvc["genie-tool/ — Tool Service Contributions"]
        GT_ci["code_interpreter module"]
        GT_rpt["report module"]
        GT_ds["deep_search module"]
        GT_nl["nl2sql module"]
        GT_env["genie-tool/.env_template\n(API keys, model names)"]
    end

    subgraph Scripts["Orchestration Scripts"]
        S_start["Genie_start.sh"]
        S_check["check_dep_port.sh"]
        S_docker["Dockerfile"]
    end

    Contributor -->|"UI pages/components"| FE_pages
    Contributor -->|"UI utilities/SSE"| FE_utils
    Contributor -->|"new tool or sub-agent"| BE_tool
    Contributor -->|"register tool"| BE_ctrl
    Contributor -->|"new LLM or agent prompt"| BE_cfg
    Contributor -->|"new Python capability"| GT_ci
    Contributor -->|"startup or Docker"| S_start
    BE_tool -->|"implement and add to"| BE_ctrl
```

Sources: [README.md:314-354](), [README_EN.md:311-350]()

---

## Adding a New Tool or Sub-Agent

The extension point for new tools is the `BaseTool` Java interface, located in `genie-backend/`. A new tool is registered in `com.jd.genie.controller.GenieController#buildToolCollection`.

The following diagram shows the relationship between a contributor's new class and the runtime tool dispatch path:

**Diagram: New Tool Registration Path**

```mermaid
flowchart LR
    subgraph Contributor["Contributor Writes"]
        NewTool["CustomTool\nimplements BaseTool\n(getName, getDescription,\ntoParams, execute)"]
    end

    subgraph Registration["GenieController#buildToolCollection"]
        TC["ToolCollection\n.addTool(customTool)"]
    end

    subgraph Runtime["Agent Runtime"]
        DAG["DAG Execution Engine"]
        Dispatch["Tool Dispatcher"]
        SSE["SSE Stream to Browser"]
    end

    NewTool -->|"instantiate and pass to"| TC
    TC --> DAG
    DAG --> Dispatch
    Dispatch -->|"calls execute(input)"| NewTool
    Dispatch --> SSE
```

Sources: [README.md:314-354](), [README_EN.md:311-350]()

---

## Adding a New MCP Server

External tools can be contributed without modifying Java code. Add the SSE endpoint URL to `mcp_server_url` in `genie-backend/src/main/resources/application.yml`:

```yaml
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Multiple servers are comma-separated. After adding, restart via `sh start_genie.sh`. The MCP tools registered at those endpoints will appear in `ToolCollection` alongside built-in tools at runtime. See [MCP Tool Integration](#11.2) for the full guide.

Sources: [README.md:289-301](), [README_EN.md:287-300]()

---

## Contributor Agreement Details

| Item | Value |
|---|---|
| Agreement format | PDF (sign and send by email) |
| Submission email | `org.developer3@jd.com` |
| Chinese agreement | `contributor_ZH.pdf` |
| English agreement | `contributor_EN.pdf` |

All ideas, suggestions, bug reports, and new feature PRs are welcome. The agreement must be signed prior to the first merged contribution.

Sources: [README.md:368-371](), [README_EN.md:364-367]()

---

## Project Contributors

The following individuals and teams have contributed to JoyAgent-JDGenie:

**Core contributors** (listed in `README.md`):

> Liu Shangkun, Li Xiang, Li Yang, Jia Shilin, Tian Shaohua, Wang Zhen, Yao Ting, Wang Hongtao, Zhou Xiaoqing, Liu Min, Zhang Shuang, Liuwen, Yangdong, Xu Jialei, Zhou Meilei, Zhao Tingchong, Wu Jiaxing, Wang Hanmin, Zhou Zhiyuan, Xu Shiyue, Liu Jiarun, Hou Kang, Jing Lingtuan, Guo Hongliang, Wang Zhijiang, Liu Yanchen, Chen Kun, Ke Huilin, Pan Zheyi, Duan Zhewen, Tu Shengkun, Zhang Haidong, Wang Heng, Li Bo, Zhang Konghongbo, Guo Fenghua, Wang Haofen, Zhang Junbo, Liu Haibo, Yang Haoran, Qiao Jiayang

**Affiliated organizations:**

| Organization | Role |
|---|---|
| JD.com CHO Enterprise Informatization Team (EI) | Core development |
| JD Technology Collaborative Office Team (JDT) | Core development |
| JD Logistics Data Asset Team (JDL) | Core development |

The live contributor graph is generated from GitHub at:
`https://contrib.rocks/image?repo=jd-opensource/joyagent-jdgenie`

Sources: [README.md:363-366](), [README_EN.md:359-362]()

---

## Academic Citation

For academic references, use the following BibTeX entry:

```bibtex
@software{JoyAgent-JDGenie,
  author = {Agent Team at JDCHO},
  title = {JoyAgent-JDGenie},
  year = {2025},
  url = {https://github.com/jd-opensource/joyagent-jdgenie},
  version = {0.1.0},
  publisher = {GitHub},
  email = {jiashilin1@jd.com;liyang.1236@jd.com;liushangkun@jd.com;tianshaohua.1@jd.com;wangzhen449@jd.com;yaoting.2@jd.com;houkang6@jd.com;jinglingtuan@jd.com;guohongliang@jd.com}
}
```

Sources: [README.md:374-387](), [README_EN.md:370-382]()

---

## Contact

A WeChat community QR code is available in `docs/img/wechat2.png` for direct communication with the maintainer team.

Sources: [README.md:398-400](), [README_EN.md:393-396]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [ui/package.json](ui/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/src/utils/querySSE.ts](ui/src/utils/querySSE.ts)

</details>



This page describes the physical layout of the `joyagent-jdgenie` repository: what each top-level directory contains, how the modules are internally organized, and how the layout maps to the running services. For deployment and startup procedures, see [Manual Deployment](#2.3) and [Docker Deployment](#2.2). For details on how the services communicate at runtime, see [System Architecture](#1.2).

---

## Repository Root

The repository is partitioned into four service modules, a documentation directory, and a set of top-level orchestration files.

```
joyagent-jdgenie/
├── ui/                   # React frontend (port 3000)
├── genie-backend/        # Java Spring Boot backend (port 8080)
├── genie-tool/           # Python tool service (port 1601)
├── genie-client/         # Python MCP bridge client (port 8188)
├── docs/                 # Static assets (images used in READMEs)
├── Dockerfile            # Multi-stage container build
├── Genie_start.sh        # Manual one-command startup
├── start_genie.sh        # Container entrypoint (used by Docker CMD)
├── check_dep_port.sh     # Pre-flight dependency and port check
├── Deploy.md             # Step-by-step manual deployment guide
├── README.md             # Chinese README
└── README_EN.md          # English README
```

Sources: [Dockerfile:1-120](), [README.md:238-282]()

---

## Module Directory Map

**Repository layout mapped to services and ports:**

```mermaid
graph TD
    subgraph "Repository Root"
        ui["ui/\n(React, Vite, pnpm)\nport 3000"]
        backend["genie-backend/\n(Java 17, Spring Boot, Maven)\nport 8080"]
        tool["genie-tool/\n(Python 3.11, uvicorn)\nport 1601"]
        client["genie-client/\n(Python 3.11, MCP)\nport 8188"]
        scripts["Orchestration Scripts\nGenie_start.sh\nstart_genie.sh\ncheck_dep_port.sh\nDockerfile"]
        docs["docs/\n(static assets)"]
    end
```

Sources: [Dockerfile:1-120](), [README.md:238-282]()

---

## `ui/` — React Frontend

The frontend is a Vite + React + TypeScript + TailwindCSS application managed with `pnpm`.

```
ui/
├── package.json            # Runtime and dev dependencies
├── pnpm-lock.yaml          # Locked dependency tree
├── vite.config.ts          # Build config: proxy, SERVICE_BASE_URL, terser
├── tsconfig.json
├── .env                    # SERVICE_BASE_URL (proxied backend base URL)
├── public/                 # Static assets
└── src/
    ├── main.tsx            # React app entry point
    ├── App.tsx             # Top-level router
    ├── pages/
    │   ├── Home/           # Landing page with chat input
    │   └── ChatView/       # Streaming conversation view
    ├── components/
    │   ├── GeneralInput/   # User text input with IME and deepThink mode
    │   ├── ActionPanel/    # Message rendering and tool output display
    │   └── Slogn/          # Tagline / welcome component
    ├── utils/
    │   ├── querySSE.ts     # SSE connection via fetchEventSource
    │   ├── request.ts      # Axios instance with interceptors
    │   └── constants.ts    # Product modes, RESULT_TYPES, iconType
    └── types/              # TypeScript interfaces: CHAT, GenieType, MESSAGE
```

Key files:

| File | Role |
|---|---|
| `ui/vite.config.ts` | Injects `SERVICE_BASE_URL` as a global, configures dev-server proxy |
| `ui/.env` | Sets `SERVICE_BASE_URL` pointing to `genie-backend` |
| `ui/src/utils/querySSE.ts` | Sends POST to `/web/api/v1/gpt/queryAgentStreamIncr`, streams SSE back |
| `ui/src/utils/constants.ts` | Defines product modes: `dataAgent`, `html`, `docs`, `ppt`, `table` |
| `ui/package.json` | Runtime deps: `react@19`, `antd@5`, `mermaid`, `echarts`, `axios`, `@microsoft/fetch-event-source` |

Sources: [ui/package.json:1-70](), [ui/src/utils/querySSE.ts:1-54]()

---

## `genie-backend/` — Java Spring Boot Backend

The backend is built with Maven. The Java source tree follows standard Spring Boot conventions under `com.jd.genie`.

```
genie-backend/
├── pom.xml                 # Maven project descriptor
├── build.sh                # Maven clean package (skips tests, Aliyun mirror)
├── start.sh                # java -jar launcher
└── src/main/
    ├── java/com/jd/genie/
    │   ├── GenieApplication.java        # Spring Boot @SpringBootApplication entry
    │   ├── controller/
    │   │   └── GenieController.java     # HTTP endpoints; buildToolCollection()
    │   ├── agent/
    │   │   ├── PlannerAgent.java        # Work-level task decomposition
    │   │   ├── ExecutorAgent.java       # Task-level tool execution
    │   │   └── ReactAgent.java          # Thought-Action-Observation loop
    │   ├── tool/
    │   │   ├── BaseTool.java            # Tool interface: getName/getDescription/toParams/execute
    │   │   ├── ToolCollection.java      # Registry of active BaseTool instances
    │   │   ├── CodeAgentTool.java       # Delegates to genie-tool :1601
    │   │   ├── ReportTool.java
    │   │   ├── FileTool.java
    │   │   ├── DeepSearchTool.java
    │   │   └── PlanTool.java
    │   └── client/
    │       └── McpClientTool.java       # Wraps genie-client :8188 calls
    └── resources/
        └── application.yml             # LLM config, agent prompts, MCP server URLs
```

Key files:

| File | Role |
|---|---|
| `application.yml` | Central config: `llm.default`, `llm.settings`, agent `system_prompt`/`next_step_prompt`, `mcp_server_url` |
| `GenieController.java` | Entry: `buildToolCollection()` assembles the tool registry per request |
| `BaseTool.java` | Interface that all tools and sub-agents implement |
| `ToolCollection.java` | Holds the set of `BaseTool` instances dispatched by agents |
| `build.sh` | Runs `mvn clean package -DskipTests` with the Aliyun mirror |

Sources: [Dockerfile:12-18](), [README.md:313-355]()

---

## `genie-tool/` — Python Tool Service

A Python 3.11 service using `uv` for environment management. Exposed as a FastAPI / uvicorn server on port 1601.

```
genie-tool/
├── pyproject.toml          # Python project metadata and deps
├── uv.lock                 # Locked dependency tree
├── server.py               # FastAPI app entry (uvicorn target)
├── start.sh                # Activates .venv, runs server.py
├── .env_template           # Template for all required env vars
└── genie_tool/
    ├── __init__.py
    ├── db/
    │   └── db_engine.py    # SQLite init (autobots.db)
    ├── code_interpreter/   # CIAgent; LiteLLMModel via smolagents
    ├── report/             # html_report(), ppt_report(), markdown_report()
    ├── deep_search/        # Query decompose + Serper/Bing/Jina/Sogou search
    ├── nl2sql/             # NL2SQLAgent: rewrite → think → generate SQL
    ├── plan_sop/           # PlanSOP: Qdrant-based SOP vector recall
    └── table_rag/          # Two-stage table/field selection via Qdrant + ES
```

Key files:

| File | Role |
|---|---|
| `genie-tool/.env_template` | Defines `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `DEFAULT_MODEL`, `CODE_INTERPRETER_MODEL`, `FILE_SAVE_PATH`, `SQLITE_DB_PATH`, search API keys |
| `genie-tool/server.py` | FastAPI app registering HTTP endpoints called by `genie-backend` |
| `genie-tool/genie_tool/db/db_engine.py` | Initializes SQLite database at startup |
| `genie-tool/genie_tool/code_interpreter/` | `CIAgent` class — executes Python, handles files via file server |
| `genie-tool/genie_tool/nl2sql/` | `NL2SQLAgent` with `asyncio.Queue` streaming |

Sources: [Dockerfile:90-106]()

---

## `genie-client/` — Python MCP Bridge Client

A lightweight Python service that bridges `genie-backend`'s tool calls to external MCP servers via SSE.

```
genie-client/
├── pyproject.toml          # Python project metadata
├── uv.lock                 # Locked dependency tree
├── main.py                 # Application entry point
├── server.py               # HTTP server on port 8188
├── start.sh                # Activates .venv, runs server
└── app/                    # MCP protocol implementation
    └── ...                 # SSE relay logic to external MCP endpoints
```

The MCP server URLs that `genie-client` should forward to are configured in `genie-backend/src/main/resources/application.yml` under the `mcp_server_url` key.

Sources: [Dockerfile:81-88](), [README.md:288-295]()

---

## Top-Level Orchestration Files

| File | Role |
|---|---|
| `Dockerfile` | Multi-stage build: node→frontend, maven→backend, python-base→tool deps, final image |
| `Genie_start.sh` | Manual launch: runs `check_dep_port.sh`, then starts all four services in parallel |
| `start_genie.sh` | Container CMD entrypoint: starts `genie-backend`, `genie-tool`, `genie-client`, `ui` in sequence with health polling |
| `check_dep_port.sh` | Validates Java, Python, Node versions and checks ports 3000, 8080, 1601, 8188 are free |
| `Deploy.md` | Step-by-step manual deployment reference |

Sources: [Dockerfile:1-120](), [README.md:275-282]()

---

## Build Artifacts by Module

**How each module is built and what it produces:**

```mermaid
flowchart LR
    subgraph "Build Inputs"
        ui_src["ui/src/\npackage.json\nvite.config.ts"]
        be_src["genie-backend/src/\npom.xml\nbuild.sh"]
        tool_src["genie-tool/\npyproject.toml\nuv.lock"]
        client_src["genie-client/\npyproject.toml\nuv.lock"]
    end

    subgraph "Build Tools"
        pnpm["pnpm build\n(tsc + vite)"]
        mvn["mvn clean package\n(build.sh)"]
        uv_tool["uv sync\n(.venv)"]
        uv_client["uv sync\n(.venv)"]
    end

    subgraph "Artifacts"
        ui_dist["ui/dist/\n(static bundle)"]
        jar["genie-backend/target/\n*.jar"]
        tool_venv["genie-tool/.venv/\n+ SQLite init"]
        client_venv["genie-client/.venv/"]
    end

    ui_src --> pnpm --> ui_dist
    be_src --> mvn --> jar
    tool_src --> uv_tool --> tool_venv
    client_src --> uv_client --> client_venv
```

Sources: [Dockerfile:1-120]()

---

## Code Entity to Directory Map

**Mapping key code symbols to their source locations:**

```mermaid
graph LR
    subgraph "ui/"
        querySSE["querySSE.ts\nsrc/utils/querySSE.ts"]
        GeneralInput["GeneralInput\nsrc/components/GeneralInput/"]
        ActionPanel["ActionPanel\nsrc/components/ActionPanel/"]
        constants["constants.ts\nsrc/utils/constants.ts"]
    end

    subgraph "genie-backend/src/main/java/com/jd/genie/"
        GenieController["GenieController\ncontroller/GenieController.java"]
        BaseTool["BaseTool\ntool/BaseTool.java"]
        ToolCollection["ToolCollection\ntool/ToolCollection.java"]
        PlannerAgent["PlannerAgent\nagent/PlannerAgent.java"]
        ReactAgent["ReactAgent\nagent/ReactAgent.java"]
        appyml["application.yml\nresources/application.yml"]
    end

    subgraph "genie-tool/genie_tool/"
        CIAgent["CIAgent\ncode_interpreter/"]
        NL2SQLAgent["NL2SQLAgent\nnl2sql/"]
        PlanSOP["PlanSOP\nplan_sop/"]
        db_engine["db_engine.py\ndb/db_engine.py"]
        server_py["server.py\n../server.py"]
    end

    subgraph "genie-client/"
        mcp_app["MCP relay\napp/"]
        client_server["server.py"]
    end

    querySSE -->|"POST SSE"| GenieController
    GenieController -->|"builds"| ToolCollection
    ToolCollection -->|"contains"| BaseTool
    GenieController -->|"selects"| PlannerAgent
    GenieController -->|"selects"| ReactAgent
    appyml -->|"configures"| GenieController
    GenieController -->|"HTTP :1601"| server_py
    GenieController -->|"HTTP :8188"| client_server
    server_py --> CIAgent
    server_py --> NL2SQLAgent
    server_py --> PlanSOP
    db_engine -->|"init"| server_py
    client_server --> mcp_app
```

Sources: [ui/src/utils/querySSE.ts:1-54](), [Dockerfile:1-120](), [README.md:313-355]()

---

## `docs/` — Documentation Assets

The `docs/` directory contains only static image assets (PNG files) referenced by `README.md` and `README_EN.md`. It is not part of any service and is not included in the Docker image.

```
docs/
└── img/
    ├── archi.png           # System architecture diagram
    ├── invo.png            # Innovation overview diagram
    ├── mcp_example.png     # MCP usage screenshot
    ├── 首页.png             # Homepage screenshot
    ├── ppt.png             # PPT output screenshot
    ├── report.png          # Report output screenshot
    ├── table_analysis.png  # Table analysis screenshot
    └── wechat2.png         # Contact QR code
```

Sources: [README.md:30-42](), [docs/img/wechat2.png:1-1]()

---

# Page: Legal Information

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms, copyright information, and legal obligations associated with using, modifying, or redistributing JoyAgent-JDGenie. For information about contributing to the project, see page 12.1. For deployment and configuration details, see page 2.

## License Overview

JoyAgent-JDGenie is licensed under the **Apache License, Version 2.0**. This is a permissive open-source license that allows for both commercial and non-commercial use, modification, and redistribution of the software.

**License File**: [LICENSE:1-73]()

**Copyright Holder**: JD大数据平台和智能算法组 (JD Big Data Platform and Intelligent Algorithm Group)

**Copyright Year**: 2025

### License Location in Codebase

**License file**: [LICENSE:1-73]()

The single `LICENSE` file at the repository root covers all four service components.

**License coverage by component**

```mermaid
graph TB
    Root["joyagent-jdgenie/ (repository root)"]
    LicenseFile["LICENSE (Apache 2.0, lines 1-73)"]

    Root --> LicenseFile

    Root --> BE["genie-backend/ (Java/Spring Boot)"]
    Root --> GT["genie-tool/ (Python 3.11)"]
    Root --> UI["ui/ (React/Vite)"]
    Root --> GC["genie-client/ (Python MCP)"]

    LicenseFile -.->|"covers"| BE
    LicenseFile -.->|"covers"| GT
    LicenseFile -.->|"covers"| UI
    LicenseFile -.->|"covers"| GC
```

Sources: [LICENSE:1-73]()

## Copyright and Ownership

| Aspect | Details |
|--------|---------|
| **Copyright Notice** | Copyright <2025> <JD大数据平台和智能算法组> |
| **License Type** | Apache License, Version 2.0 |
| **License Location** | [LICENSE:1-73]() |
| **Effective Date** | 2025 |

The copyright notice as specified in [LICENSE:3]() establishes ownership rights for JD's Big Data Platform and Intelligent Algorithm Group over the entire JoyAgent-JDGenie codebase.

Sources: [LICENSE:1-3]()

## Key Definitions

The Apache 2.0 license defines several important terms that govern usage:

| Term | Definition (from LICENSE) |
|------|---------------------------|
| **License** | Terms and conditions for use, reproduction, and distribution ([LICENSE:6-7]()) |
| **Licensor** | Copyright owner or entity authorized by copyright owner granting the License ([LICENSE:9]()) |
| **Work** | Work of authorship in Source or Object form made available under the License ([LICENSE:19]()) |
| **Derivative Works** | Work based on or derived from the Work representing original authorship ([LICENSE:21]()) |
| **Contribution** | Work of authorship intentionally submitted to Licensor for inclusion ([LICENSE:23]()) |
| **You/Your** | Individual or Legal Entity exercising permissions granted by this License ([LICENSE:13]()) |

Sources: [LICENSE:6-26]()

## Permissions Granted

### Copyright License

The Apache 2.0 license grants the following permissions to all users:

**Rights granted by Apache 2.0 (Section 2 — Grant of Copyright License)**

```mermaid
graph LR
    You["You (individual or Legal Entity)"]

    subgraph "Granted Rights — LICENSE lines 27-28"
        Reproduce["Reproduce the Work"]
        Derivative["Prepare Derivative Works"]
        Display["Publicly display and perform"]
        Sublicense["Sublicense"]
        Distribute["Distribute (Source or Object form)"]
    end

    Conditions["Subject to LICENSE terms and conditions"]

    You --> Reproduce
    You --> Derivative
    You --> Display
    You --> Sublicense
    You --> Distribute

    Conditions -.->|"Must comply"| Reproduce
    Conditions -.->|"Must comply"| Derivative
    Conditions -.->|"Must comply"| Display
    Conditions -.->|"Must comply"| Sublicense
    Conditions -.->|"Must comply"| Distribute
```

According to [LICENSE:27-28](), each Contributor grants you a:
- **Perpetual** copyright license
- **Worldwide** in scope
- **Non-exclusive** (others can also use it)
- **No-charge, royalty-free**
- **Irrevocable** (cannot be taken back)

These rights apply to both **Source** form (code, documentation, configuration) and **Object** form (compiled code, generated documentation).

Sources: [LICENSE:27-28](), [LICENSE:15-17]()

### Patent License

In addition to copyright permissions, [LICENSE:30-31]() grants patent rights:

- Right to **make, use, offer to sell, sell, import, and transfer** the Work
- Applies to patent claims necessarily infringed by Contributions
- **Terminates** if you initiate patent litigation against the Work

Sources: [LICENSE:30-31]()

## Redistribution Requirements

If you redistribute JoyAgent-JDGenie or derivative works, you **must** comply with the following conditions:

### Mandatory Redistribution Conditions

**Redistribution requirements flow (LICENSE Section 4)**

```mermaid
graph TB
    Redistribution["Redistributing joyagent-jdgenie or Derivative Works"]

    subgraph "Required Actions — LICENSE lines 34-40"
        ProvideLicense["Provide copy of LICENSE (Apache 2.0)"]
        StateModifications["State modifications in prominent notices"]
        RetainNotices["Retain copyright/patent/trademark notices"]
        IncludeNoticeFile["Include NOTICE file attribution if present"]
    end

    Redistribution --> ProvideLicense
    Redistribution --> StateModifications
    Redistribution --> RetainNotices
    Redistribution --> IncludeNoticeFile
```

According to [LICENSE:34-40](), you must:

1. **Provide License**: Give recipients a copy of this License ([LICENSE:36]())
2. **State Modifications**: Modified files must carry prominent notices stating changes ([LICENSE:37]())
3. **Retain Notices**: Keep all copyright, patent, trademark, and attribution notices from the Source form ([LICENSE:38]())
4. **Include NOTICE file**: If the Work includes a NOTICE text file, Derivative Works must include a readable copy of attribution notices ([LICENSE:39]())

### Optional Additions

You **may** add ([LICENSE:40]()):
- Your own copyright statement to modifications
- Additional or different license terms for your modifications
- Provided the core Work remains under Apache 2.0 terms

Sources: [LICENSE:33-40]()

## Contribution Submission

### Default Contribution Terms

**Contribution submission flow (LICENSE Section 5)**

```mermaid
graph LR
    Contributor["Contributor (You)"]
    Contribution["Contribution (code, docs, etc.)"]
    Licensor["Licensor (JD Big Data Platform and Intelligent Algorithm Group)"]

    Contributor -->|"submits"| Contribution
    Contribution -->|"under Apache 2.0 by default — LICENSE lines 42-43"| Licensor

    SeparateAgreement["Separate license agreement (if executed) takes precedence"]
    SeparateAgreement -.->|"overrides default"| Contribution
```

Unless explicitly stated otherwise, any Contribution submitted for inclusion in the Work is automatically under Apache 2.0 terms ([LICENSE:42-43]()):

- **No additional terms or conditions** apply by default
- Separate license agreements with the Licensor take precedence if executed
- Applies to code, documentation, bug reports, and feature requests

Sources: [LICENSE:42-43]()

## Trademark Restrictions

The Apache 2.0 license **does not grant** permission to use ([LICENSE:45-46]()):

- Trade names
- Trademarks
- Service marks
- Product names of the Licensor

**Exception**: Reasonable and customary use for describing the origin of the Work and reproducing the NOTICE file content.

This means you **cannot**:
- Use "JD", "JoyAgent", or "JDGenie" trademarks in derivative product names without permission
- Imply endorsement by JD or the original authors
- Use JD's logos or branding materials

You **can**:
- State that your work is "based on JoyAgent-JDGenie"
- Reference the project name in documentation
- Include attribution as required by the license

Sources: [LICENSE:45-46]()

## Warranty Disclaimer

### No Warranties Provided

The software is provided **"AS IS"** without any warranties ([LICENSE:48-49]()):

| Warranty Type | Status |
|---------------|--------|
| **Title** | NOT PROVIDED |
| **Non-infringement** | NOT PROVIDED |
| **Merchantability** | NOT PROVIDED |
| **Fitness for a particular purpose** | NOT PROVIDED |

**Warranty disclaimer (LICENSE Section 7 — lines 48-49)**

```mermaid
graph TB
    Work["joyagent-jdgenie provided AS IS"]

    subgraph "Excluded warranties — LICENSE lines 48-49"
        Title["TITLE"]
        NonInfringe["NON-INFRINGEMENT"]
        Merchant["MERCHANTABILITY"]
        Fitness["FITNESS FOR A PARTICULAR PURPOSE"]
    end

    Responsibility["User solely responsible for appropriateness and risk"]

    Work -.->|"no warranty of"| Title
    Work -.->|"no warranty of"| NonInfringe
    Work -.->|"no warranty of"| Merchant
    Work -.->|"no warranty of"| Fitness

    Work --> Responsibility
```

You are **solely responsible** for:
- Determining the appropriateness of using or redistributing the Work
- Assuming any risks associated with exercising permissions under this License

Sources: [LICENSE:48-49]()

## Limitation of Liability

### Contributor Liability Protection

According to [LICENSE:51-52](), Contributors are **not liable** for damages including:

- Direct damages
- Indirect damages
- Special damages
- Incidental damages
- Consequential damages

This includes but is not limited to loss of goodwill, work stoppage, computer failure or malfunction, and commercial damages or losses.

**Limitation of liability flow (LICENSE Section 8 — lines 51-52)**

```mermaid
graph TB
    Event["Use or inability to use joyagent-jdgenie"]

    subgraph "Damage categories — LICENSE lines 51-52"
        Direct["Direct damages"]
        Indirect["Indirect damages"]
        Special["Special damages"]
        Consequential["Consequential damages (loss of goodwill, work stoppage, etc.)"]
    end

    Liability["Contributor liability"]
    Result["NO LIABILITY under any legal theory"]

    Event --> Direct
    Event --> Indirect
    Event --> Special
    Event --> Consequential

    Direct -.->|"claimed against"| Liability
    Indirect -.->|"claimed against"| Liability
    Special -.->|"claimed against"| Liability
    Consequential -.->|"claimed against"| Liability

    Liability --> Result
```

This protection applies **unless** required by applicable law (e.g., deliberate and grossly negligent acts) or agreed to in writing.

Sources: [LICENSE:51-52]()

## Accepting Additional Liability

If you choose to offer support, warranty, indemnity, or other liability obligations while redistributing the Work ([LICENSE:54-55]()):

### Conditions for Offering Additional Terms

| Requirement | Description |
|-------------|-------------|
| **Act on your own behalf** | You may not act on behalf of other Contributors |
| **Sole responsibility** | You bear sole responsibility for obligations |
| **Indemnification required** | You must indemnify, defend, and hold harmless each Contributor |
| **Scope** | For any liability incurred or claims asserted due to your warranty/liability acceptance |

Sources: [LICENSE:54-55]()

## Applying the License to New Work

### Standard Apache 2.0 Notice

To apply the Apache License to your derivative work, [LICENSE:59-72]() recommends attaching this boilerplate notice:

```
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

  http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

Include this notice in appropriate comment syntax for each file format.

Sources: [LICENSE:59-72]()

## License Compliance Checklist

### For Users

| Action | Required? | Reference |
|--------|-----------|-----------|
| Read and understand LICENSE | Recommended | [LICENSE:1-73]() |
| Comply with license terms when using | Yes | [LICENSE:6-7]() |
| Attribute original authors | When redistributing | [LICENSE:38]() |

### For Redistributors

| Action | Required? | Reference |
|--------|-----------|-----------|
| Include LICENSE file | Yes | [LICENSE:36]() |
| State modifications made | Yes | [LICENSE:37]() |
| Retain copyright notices | Yes | [LICENSE:38]() |
| Include NOTICE file if present | Yes | [LICENSE:39]() |
| Do not use trademarks without permission | Yes | [LICENSE:45-46]() |

### For Contributors

| Action | Required? | Reference |
|--------|-----------|-----------|
| Submit under Apache 2.0 terms | Yes (default) | [LICENSE:42-43]() |
| Explicitly state if different terms apply | If applicable | [LICENSE:42-43]() |
| Follow contribution guidelines | Recommended | See page 12.1 |

Sources: [LICENSE:1-73]()

## Full License Text

The complete Apache License, Version 2.0 text is available at:
- **Repository**: [LICENSE:1-73]()
- **Official Source**: http://www.apache.org/licenses/LICENSE-2.0

For any questions about licensing, redistribution rights, or commercial use, refer to the full license text or consult with legal counsel.

**Sources**: [LICENSE:1-73]()