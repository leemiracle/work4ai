<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 10 Service Orchestration · fetched 2026-11-19 -->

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

