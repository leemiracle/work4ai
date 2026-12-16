<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 1 JoyAgent-JDGenie Overview · fetched 2026-11-19 -->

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

