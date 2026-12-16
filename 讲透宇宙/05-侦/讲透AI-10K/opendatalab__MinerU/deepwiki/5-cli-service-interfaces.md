<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 5 CLI & Service Interfaces · fetched 2026-11-19 -->

# CLI & Service Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/output_files.md](docs/en/reference/output_files.md)
- [docs/en/usage/cli_tools.md](docs/en/usage/cli_tools.md)
- [docs/en/usage/quick_usage.md](docs/en/usage/quick_usage.md)
- [docs/next/api/router.md](docs/next/api/router.md)
- [docs/next/cli/README.md](docs/next/cli/README.md)
- [docs/next/cli/mineru.md](docs/next/cli/mineru.md)
- [docs/zh/reference/output_files.md](docs/zh/reference/output_files.md)
- [docs/zh/usage/cli_tools.md](docs/zh/usage/cli_tools.md)
- [docs/zh/usage/quick_usage.md](docs/zh/usage/quick_usage.md)
- [mineru/kit/router/admin.py](mineru/kit/router/admin.py)
- [mineru/utils/i18n.py](mineru/utils/i18n.py)
- [pyproject.toml](pyproject.toml)
- [tests/unittest/test_cli_i18n.py](tests/unittest/test_cli_i18n.py)

</details>



This page provides a high-level overview of the user-facing entry points and service interfaces provided by MinerU. MinerU exposes two primary command trees (`mineru` and `mineru-kit`), self-hosted V1 REST API servers, asynchronous task and file-parse services, multi-GPU routers, a Gradio WebUI, and a programmatic Python SDK [docs/zh/usage/cli_tools.md:3](), [pyproject.toml:121-128](). 

As a parent page, it introduces each subsystem briefly and links to detailed child pages for complete specifications.

## Interface Overview & Natural Language Mapping

The system routes user intents from natural language commands and API requests down to specific command-line entry points and core library modules.

### Diagram 1: CLI Command Trees Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_LIB[""Personal Document Library CLI""]
        NL_KIT[""Stateless Toolkit & Services""]
    end

    subgraph "Code_Entity_Space"
        CLI_MAIN[""mineru.cli.main:main""]
        KIT_MAIN[""mineru.kit.main:main""]
        CLI_APP[""mineru.cli.main:app""]
        KIT_APP[""mineru.kit.main:app""]
    end

    NL_LIB --> CLI_MAIN
    CLI_MAIN --> CLI_APP
    NL_KIT --> KIT_MAIN
    KIT_MAIN --> KIT_APP

    CLI_MAIN --- [docs/next/cli/README.md:15]()
    CLI_APP --- [docs/next/cli/mineru.md:21-38]()
    KIT_MAIN --- [docs/next/cli/README.md:16]()
    KIT_APP --- [docs/next/cli/mineru-kit.md:1]()
```
Sources: [docs/next/cli/README.md:15](), [docs/next/cli/README.md:16](), [docs/next/cli/mineru.md:21-38](), [docs/next/cli/mineru-kit.md:1](), [pyproject.toml:121-128]()

### Diagram 2: Service and SDK Interface Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_API[""Self-Hosted V1 API / Router""]
        NL_SDK[""Programmatic Python SDK""]
    end

    subgraph "Code_Entity_Space"
        API_CMD[""mineru.kit.commands.api_server:main""]
        ROUTER_CMD[""mineru.kit.router.cli:main""]
        VLM_CMD[""mineru.kit.commands.vlm_server:main""]
        SDK_PARSE[""mineru.parser.mineru_parser:MinerUParser.parse""]
        SDK_PARSE_ASYNC[""mineru.parser.mineru_parser:MinerUParser.parse_async""]
    end

    NL_API --> API_CMD
    NL_API --> ROUTER_CMD
    NL_API --> VLM_CMD
    NL_SDK --> SDK_PARSE
    NL_SDK --> SDK_PARSE_ASYNC

    API_CMD --- [pyproject.toml:128]()
    ROUTER_CMD --- [pyproject.toml:124]()
    VLM_CMD --- [pyproject.toml:126]()
    SDK_PARSE --- [docs/en/reference/output_files.md:13]()
    SDK_PARSE_ASYNC --- [docs/en/reference/output_files.md:13]()
```
Sources: [pyproject.toml:124](), [pyproject.toml:126](), [pyproject.toml:128](), [docs/en/reference/output_files.md:13]()

---

## 5.1 mineru CLI (Document Library)

The `mineru` command-line interface serves as the personal document center and document-library client built for agent and interactive workflows [docs/zh/usage/cli_tools.md:3](). It maintains a local SQLite database, content-addressable caching, and search indices [docs/next/cli/mineru.md:63]().

Subcommands include `parse`, `read`, `scan`, `watch`, `search`, `find`, `usage`, `list`, `show`, `telemetry`, `server`, `config`, `invalidate`, `forget`, `cleanup`, and `version` [docs/next/cli/mineru.md:21-38](). It manages background daemon processes via `mineru server start`, status inspection, and stop routines [docs/zh/usage/cli_tools.md:18-20]().

For details, see [mineru CLI (Document Library)](#5.1).

Sources: [docs/zh/usage/cli_tools.md:3](), [docs/zh/usage/cli_tools.md:18-20](), [docs/next/cli/mineru.md:21-38](), [docs/next/cli/mineru.md:63](), [pyproject.toml:122]()

---

## 5.2 mineru-kit CLI (Stateless Toolkit)

The `mineru-kit` command-line interface provides stateless parsing, batch processing, model management, and service orchestration tools [docs/zh/usage/cli_tools.md:3](). Unlike the document library, it does not use the document-library database or cache [docs/next/cli/README.md:18]().

Top-level commands registered under the `typer.Typer` application include `parse`, `webui`, `api-server`, `vlm-server`, `router`, `models`, and `version` [docs/next/cli/mineru-kit.md:1](). Model weights can be inspected or downloaded via `mineru-kit models show` [docs/zh/usage/quick_usage.md:33](). Batch parsing is driven by `mineru-kit parse` with configurable tiers and formats [docs/zh/usage/cli_tools.md:64-66]().

For details, see [mineru-kit CLI (Stateless Toolkit)](#5.2).

Sources: [docs/zh/usage/cli_tools.md:3](), [docs/zh/usage/cli_tools.md:64-66](), [docs/zh/usage/quick_usage.md:33](), [docs/next/cli/README.md:18](), [docs/next/cli/mineru-kit.md:1](), [pyproject.toml:123]()

---

## 5.3 V1 REST API Server

MinerU provides a self-hosted FastAPI parse server via `mineru-kit api-server` [docs/zh/usage/cli_tools.md:74](). It exposes standardized endpoints under the `/v1/*` route space, covering health probes, tier capabilities, file uploads, asynchronous parse jobs, status tracking, cancellations, and content downloads [docs/zh/usage/cli_tools.md:77]().

The server uses internal abstractions like `FileStore` and `ExecutionStore` to manage persistence, source type handling, tier enforcement, and structured error responses.

For details, see [V1 REST API Server](#5.3).

Sources: [docs/zh/usage/cli_tools.md:74](), [docs/zh/usage/cli_tools.md:77](), [pyproject.toml:128]()

---

## 5.4 Router & Multi-Worker Deployment

The `mineru-kit router` acts as an orchestration proxy that manages a worker pool of upstream V1 parse servers [docs/zh/usage/cli_tools.md:112](). It performs resource accounting and proxies V1 requests across multiple local GPU workers or remote parse endpoints, enabling scalable multi-GPU deployments [docs/zh/usage/quick_usage.md:74-85](). Management routes are structured in `mineru/kit/router/admin.py` [mineru/kit/router/admin.py:1-113]().

### Diagram 3: Router to Worker Proxy Flow
```mermaid
graph TD
    subgraph "Client_Space"
        REQ[""V1 API Request""] --> ROUTER[""mineru-kit router""]
    end

    subgraph "Worker_Pool"
        W1[""Upstream Worker 1""]
        W2[""Upstream Worker 2""]
        WN[""Managed Local Worker""]

        ROUTER -- "Proxies requests" --> W1
        ROUTER -- "Proxies requests" --> W2
        ROUTER -- "Launches and proxies" --> WN
    end

    ROUTER --- [docs/zh/usage/cli_tools.md:112]()
    ROUTER --- [mineru/kit/router/admin.py:51-110]()
```
Sources: [docs/zh/usage/cli_tools.md:112](), [docs/zh/usage/quick_usage.md:74-85](), [mineru/kit/router/admin.py:51-110](), [pyproject.toml:124]()

For details, see [Router & Multi-Worker Deployment](#5.4).

Sources: [docs/zh/usage/cli_tools.md:112](), [docs/zh/usage/quick_usage.md:74-85]()

---

## 5.5 Gradio WebUI

The Gradio WebUI (`mineru-kit webui`) offers an interactive visual frontend for document parsing and inspection [docs/zh/usage/cli_tools.md:103](). It can manage a loopback local `api-server` instance or connect to an existing remote V1 service via API configuration [docs/zh/usage/cli_tools.md:106]().

It features tier and page-range controls, source document previewing, real-time status streaming, artifact downloads, and internationalization support.

For details, see [Gradio WebUI](#5.5).

Sources: [docs/zh/usage/cli_tools.md:103](), [docs/zh/usage/cli_tools.md:106](), [pyproject.toml:125]()

---

## 5.6 Python SDK

Developers can invoke MinerU capabilities programmatically via the `mineru.parser` module exports, which include `parse`, `parse_async`, `MinerUParser`, `MinerUApiParser`, and `ParseResult` [docs/en/reference/output_files.md:13](). Library access is supported through client abstractions, and error models are defined in `mineru/errors.py`.

For details, see [Python SDK](#5.6).

Sources: [docs/en/reference/output_files.md:13]()

---

## 5.7 Tasks API & file-parse Server

MinerU supports asynchronous batch manifest workflows via the `/v1/tasks` endpoints implemented under `mineru/tasks` (covering contracts, service execution, and HTTP transport layers). Additionally, it provides a synchronous single-file wrapper service via `mineru-kit file-parse-server`, allowing multipart file uploads to be processed synchronously by calling upstream tasks [docs/zh/usage/cli_tools.md:92-98]().

For details, see [Tasks API & file-parse Server](#5.7).

Sources: [docs/zh/usage/cli_tools.md:92-98]()

---

