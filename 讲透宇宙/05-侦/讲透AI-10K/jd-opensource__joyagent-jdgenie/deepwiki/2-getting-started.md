<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 2 Getting Started · fetched 2026-11-19 -->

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

