<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 13 Dify Agent Runtime · fetched 2026-11-13 -->

# Dify Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/services/agent/home_snapshot_service.py](api/services/agent/home_snapshot_service.py)
- [api/services/agent/workspace_service.py](api/services/agent/workspace_service.py)
- [api/tests/unit_tests/services/agent/test_home_snapshot_service.py](api/tests/unit_tests/services/agent/test_home_snapshot_service.py)
- [api/tests/unit_tests/services/agent/test_workspace_service.py](api/tests/unit_tests/services/agent/test_workspace_service.py)
- [dify-agent/.example.env](dify-agent/.example.env)
- [dify-agent/docs/dify-agent/concepts/runtime-resources/index.md](dify-agent/docs/dify-agent/concepts/runtime-resources/index.md)
- [dify-agent/docs/dify-agent/guide/index.md](dify-agent/docs/dify-agent/guide/index.md)
- [dify-agent/docs/dify-agent/user-manual/shell-layer/index.md](dify-agent/docs/dify-agent/user-manual/shell-layer/index.md)
- [dify-agent/src/dify_agent/layers/shell/configs.py](dify-agent/src/dify_agent/layers/shell/configs.py)
- [dify-agent/src/dify_agent/layers/shell/layer.py](dify-agent/src/dify_agent/layers/shell/layer.py)
- [dify-agent/src/dify_agent/protocol/home_snapshot.py](dify-agent/src/dify_agent/protocol/home_snapshot.py)
- [dify-agent/src/dify_agent/runtime_backend/enterprise.py](dify-agent/src/dify_agent/runtime_backend/enterprise.py)
- [dify-agent/src/dify_agent/runtime_backend/local.py](dify-agent/src/dify_agent/runtime_backend/local.py)
- [dify-agent/src/dify_agent/runtime_backend/profile.py](dify-agent/src/dify_agent/runtime_backend/profile.py)
- [dify-agent/src/dify_agent/runtime_backend/protocols.py](dify-agent/src/dify_agent/runtime_backend/protocols.py)
- [dify-agent/src/dify_agent/server/app.py](dify-agent/src/dify_agent/server/app.py)
- [dify-agent/src/dify_agent/server/settings.py](dify-agent/src/dify_agent/server/settings.py)
- [dify-agent/tests/integration/dify_agent/runtime_backend/test_working_environment.py](dify-agent/tests/integration/dify_agent/runtime_backend/test_working_environment.py)
- [dify-agent/tests/local/dify_agent/layers/shell/test_configs.py](dify-agent/tests/local/dify_agent/layers/shell/test_configs.py)
- [dify-agent/tests/local/dify_agent/layers/shell/test_layer.py](dify-agent/tests/local/dify_agent/layers/shell/test_layer.py)
- [dify-agent/tests/local/dify_agent/runtime_backend/test_enterprise_backend.py](dify-agent/tests/local/dify_agent/runtime_backend/test_enterprise_backend.py)
- [dify-agent/tests/local/dify_agent/runtime_backend/test_local.py](dify-agent/tests/local/dify_agent/runtime_backend/test_local.py)
- [dify-agent/tests/local/dify_agent/runtime_backend/test_profile.py](dify-agent/tests/local/dify_agent/runtime_backend/test_profile.py)
- [dify-agent/tests/local/dify_agent/server/test_app.py](dify-agent/tests/local/dify_agent/server/test_app.py)
- [dify-agent/tests/local/dify_agent/server/test_home_snapshots.py](dify-agent/tests/local/dify_agent/server/test_home_snapshots.py)
- [dify-agent/tests/local/dify_agent/server/test_settings.py](dify-agent/tests/local/dify_agent/server/test_settings.py)

</details>



## Purpose and scope

Dify Agent Runtime covers two standalone runtime concerns: Python services that accept and execute agent runs, and the shell runtime used by agents to run commands in an isolated workspace. The Python service uses FastAPI, a process-local scheduler, Redis-backed run records and event streams, and shared HTTP clients for Dify and plugin-daemon calls [dify-agent/src/dify_agent/server/app.py:1-16](). The shell layer exposes tools such as `shell_run`, `shell_wait`, `shell_input`, and `shell_interrupt` through a shell command protocol [dify-agent/src/dify_agent/layers/shell/layer.py:1-35]().

The Python runtime and the shell runtime have distinct responsibilities: the Python service manages run orchestration, while the shell runtime provides the execution endpoint selected by the configured runtime backend. For detailed designs, see [Agenton Framework and Layer Architecture](#13.1), [Dify Agent Server and Runtime API](#13.2), and [Go Agent Runtime (dify-agent-runtime) — Shellctl and Sandbox](#13.3) [dify-agent/src/dify_agent/server/app.py:52-53](), [dify-agent/src/dify_agent/layers/shell/layer.py:1-35]().

Sources: [dify-agent/src/dify_agent/server/app.py:1-16](), [dify-agent/src/dify_agent/layers/shell/layer.py:1-35]()

---

## Architecture Overview

At a high level, the server builds a `RuntimeBackendProfile` from `ServerSettings`, creates a `RedisRunStore`, and starts a `RunScheduler` with shared runtime services during FastAPI lifespan setup [dify-agent/src/dify_agent/server/app.py:52-53](), [dify-agent/src/dify_agent/server/app.py:116-138](). The `AgentRunRunner` executes one run using the request, services, and event sink; the shell layer obtains command execution through runtime and shell protocols rather than owning the run scheduler [dify-agent/src/dify_agent/runtime/runner.py:132-167](), [dify-agent/src/dify_agent/layers/shell/layer.py:21-35]().

### Diagram: Runtime orchestration mapped to code entities

```mermaid
graph TD
  NaturalLanguage["Agent run request"] --> App["create_app()"]
  App --> Settings["ServerSettings"]
  App --> Store["RedisRunStore"]
  App --> Scheduler["RunScheduler"]
  Scheduler --> Runner["AgentRunRunner"]
  Runner --> Layers["dify_agent.layers"]
  Layers --> ShellLayer["dify_agent.layers.shell.layer"]
  ShellLayer --> ShellProtocol["ShellCommandProtocol"]
  ShellProtocol --> Shellctl["shellctl endpoint"]
```

Sources: [dify-agent/src/dify_agent/server/app.py:52-53](), [dify-agent/src/dify_agent/server/app.py:116-138](), [dify-agent/src/dify_agent/runtime/runner.py:132-167](), [dify-agent/src/dify_agent/layers/shell/layer.py:21-35](), [dify-agent/src/dify_agent/server/settings.py:72-83]()

### Diagram: Agent shell tools mapped to runtime boundaries

```mermaid
graph LR
  AgentTask["Agent shell task"] --> ShellTools["shell_run / shell_wait / shell_input / shell_interrupt"]
  ShellTools --> ShellLayer["dify_agent.layers.shell.layer"]
  ShellLayer --> Commands["ShellCommandProtocol"]
  Commands --> Backend["RuntimeBackendProfile"]
  Backend --> Endpoint["local_sandbox_endpoint"]
  Endpoint --> Service["shellctl"]
```

Sources: [dify-agent/src/dify_agent/layers/shell/layer.py:21-35](), [dify-agent/src/dify_agent/layers/shell/layer.py:52-99](), [dify-agent/src/dify_agent/server/settings.py:72-83](), [dify-agent/src/dify_agent/server/app.py:91-114]()

---

## Python Agenton Runtime Overview

The Python service is an independent FastAPI application. Its `create_app` function prepares runtime services, and its lifespan creates Redis and shared HTTP clients, constructs a `RedisRunStore`, and initializes a local `RunScheduler` [dify-agent/src/dify_agent/server/app.py:52-53](), [dify-agent/src/dify_agent/server/app.py:116-138](). The server runs agent work in background `asyncio` tasks rather than in HTTP request handlers; Redis stores run records and per-run event streams, but is not the run job queue [dify-agent/src/dify_agent/server/app.py:1-11]().

A run is executed by `AgentRunRunner`, which emits public run events to a sink and returns a session snapshot on success [dify-agent/src/dify_agent/runtime/runner.py:123-167](). `ServerSettings` centralizes server, Redis, HTTP, and runtime-backend configuration under the `DIFY_AGENT_` environment-variable namespace [dify-agent/src/dify_agent/server/settings.py:1-10](), [dify-agent/src/dify_agent/server/settings.py:48-83](). For details on layer composition and runtime behavior, see [Agenton Framework and Layer Architecture](#13.1); for HTTP routes, schemas, scheduling, and persistence, see [Dify Agent Server and Runtime API](#13.2).

Sources: [dify-agent/src/dify_agent/server/app.py:1-16](), [dify-agent/src/dify_agent/server/app.py:52-53](), [dify-agent/src/dify_agent/server/app.py:116-138](), [dify-agent/src/dify_agent/runtime/runner.py:123-167](), [dify-agent/src/dify_agent/server/settings.py:1-10](), [dify-agent/src/dify_agent/server/settings.py:48-83]()

---

## Go Shellctl Sandbox Runtime Overview

The Python shell layer provides the agent-facing command tools and uses shell adapter protocols to delegate command execution [dify-agent/src/dify_agent/layers/shell/layer.py:21-35](), [dify-agent/src/dify_agent/layers/shell/layer.py:52-99](). The server’s runtime settings include a local sandbox endpoint and authentication token, and the documented default backend selection is `local` [dify-agent/src/dify_agent/server/settings.py:72-83](). This page treats the Go `shellctl` service as a separate runtime boundary; its server implementation and sandbox internals are covered in the child page.

For details on the Go HTTP server, shell job lifecycle, sandboxing, persistence, output filtering, and image build, see [Go Agent Runtime (dify-agent-runtime) — Shellctl and Sandbox](#13.3).

Sources: [dify-agent/src/dify_agent/layers/shell/layer.py:21-35](), [dify-agent/src/dify_agent/layers/shell/layer.py:52-99](), [dify-agent/src/dify_agent/server/settings.py:72-83]()

---

## Configuration and Deployment

`ServerSettings` selects among the `local`, `enterprise`, `e2b`, and `openshell` runtime backend profiles and defines settings for local sandbox connectivity [dify-agent/src/dify_agent/server/settings.py:48-83](). The app factory builds the runtime backend profile and uses it to construct execution-binding and home-snapshot services when a profile is available [dify-agent/src/dify_agent/server/app.py:91-114]().

The Agent run server guide describes local startup as Redis plus a FastAPI/uvicorn process, and notes that plugin-backed runs also require a reachable plugin daemon [dify-agent/docs/dify-agent/guide/index.md:10-28](). For configuration options and operational guidance, see [Dify Agent Server and Runtime API](#13.2); for sandbox deployment and image details, see [Go Agent Runtime (dify-agent-runtime) — Shellctl and Sandbox](#13.3).

Sources: [dify-agent/src/dify_agent/server/settings.py:48-83](), [dify-agent/src/dify_agent/server/app.py:91-114](), [dify-agent/docs/dify-agent/guide/index.md:10-28]()

---

## Child Pages

This parent page connects the runtime services at a high level. For implementation details, see:

- **13.1. [Agenton Framework and Layer Architecture](#13.1)** — Agenton composition and layers, snapshots, and per-run configuration.
- **13.2. [Dify Agent Server and Runtime API](#13.2)** — FastAPI entrypoint, run API, scheduler, Redis run store, and Dify backend adapter.
- **13.3. [Go Agent Runtime (dify-agent-runtime) — Shellctl and Sandbox](#13.3)** — Go shellctl server and sandbox runtime internals.

Sources: [dify-agent/src/dify_agent/server/app.py:1-16](), [dify-agent/src/dify_agent/layers/shell/layer.py:1-35]()

---

