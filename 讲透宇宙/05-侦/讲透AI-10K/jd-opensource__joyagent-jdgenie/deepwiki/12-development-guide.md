<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 12 Development Guide · fetched 2026-11-19 -->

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

