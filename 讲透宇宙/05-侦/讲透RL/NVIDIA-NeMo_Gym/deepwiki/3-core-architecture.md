<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment_servers/single_agent_turn/README.md](environment_servers/single_agent_turn/README.md)
- [environment_servers/single_agent_turn/app.py](environment_servers/single_agent_turn/app.py)
- [environment_servers/single_agent_turn/pyproject.toml](environment_servers/single_agent_turn/pyproject.toml)
- [environment_servers/single_agent_turn/tests/test_app.py](environment_servers/single_agent_turn/tests/test_app.py)
- [environment_servers/single_agent_turn/tests/test_attempt_sandbox.py](environment_servers/single_agent_turn/tests/test_attempt_sandbox.py)
- [environment_servers/single_agent_turn/uv.lock](environment_servers/single_agent_turn/uv.lock)
- [environment_servers/single_agent_turn_legacy/README.md](environment_servers/single_agent_turn_legacy/README.md)
- [environment_servers/single_agent_turn_legacy/app.py](environment_servers/single_agent_turn_legacy/app.py)
- [environment_servers/single_agent_turn_legacy/pyproject.toml](environment_servers/single_agent_turn_legacy/pyproject.toml)
- [environment_servers/single_agent_turn_legacy/tests/test_app.py](environment_servers/single_agent_turn_legacy/tests/test_app.py)
- [environment_servers/single_agent_turn_legacy/uv.lock](environment_servers/single_agent_turn_legacy/uv.lock)
- [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx](fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx)
- [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx](fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx)
- [fern/versions/latest/pages/data/task-folders/multi-step-tasks.mdx](fern/versions/latest/pages/data/task-folders/multi-step-tasks.mdx)
- [fern/versions/latest/pages/environment-tutorials/mcp-resources-server.mdx](fern/versions/latest/pages/environment-tutorials/mcp-resources-server.mdx)
- [nemo_gym/config/global_config.py](nemo_gym/config/global_config.py)
- [nemo_gym/metrics/__init__.py](nemo_gym/metrics/__init__.py)
- [nemo_gym/server_runtime/__init__.py](nemo_gym/server_runtime/__init__.py)
- [nemo_gym/server_runtime/base_environment_server.py](nemo_gym/server_runtime/base_environment_server.py)
- [nemo_gym/server_runtime/base_resources_server.py](nemo_gym/server_runtime/base_resources_server.py)
- [nemo_gym/server_runtime/base_server.py](nemo_gym/server_runtime/base_server.py)
- [nemo_gym/server_runtime/episode_tools.py](nemo_gym/server_runtime/episode_tools.py)
- [nemo_gym/server_runtime/mcp_auto_exposure.py](nemo_gym/server_runtime/mcp_auto_exposure.py)
- [nemo_gym/server_runtime/request_handling/session_routing.py](nemo_gym/server_runtime/request_handling/session_routing.py)
- [nemo_gym/server_runtime/tool_access.py](nemo_gym/server_runtime/tool_access.py)
- [responses_api_agents/simple_agent/app.py](responses_api_agents/simple_agent/app.py)
- [responses_api_agents/simple_agent/tests/test_app.py](responses_api_agents/simple_agent/tests/test_app.py)
- [tests/e2e/session_routing/episode_tools_servers/environment_servers/tool_counter/app.py](tests/e2e/session_routing/episode_tools_servers/environment_servers/tool_counter/app.py)
- [tests/unit_tests/config/test_global_config.py](tests/unit_tests/config/test_global_config.py)
- [tests/unit_tests/metrics/test_aggregate_metrics.py](tests/unit_tests/metrics/test_aggregate_metrics.py)
- [tests/unit_tests/server_runtime/test_asgi_middleware.py](tests/unit_tests/server_runtime/test_asgi_middleware.py)
- [tests/unit_tests/server_runtime/test_base_environment_server_with_tools.py](tests/unit_tests/server_runtime/test_base_environment_server_with_tools.py)
- [tests/unit_tests/server_runtime/test_base_server.py](tests/unit_tests/server_runtime/test_base_server.py)
- [tests/unit_tests/server_runtime/test_environment_server.py](tests/unit_tests/server_runtime/test_environment_server.py)
- [tests/unit_tests/server_runtime/test_environment_server_with_simple_agent.py](tests/unit_tests/server_runtime/test_environment_server_with_simple_agent.py)
- [tests/unit_tests/server_runtime/test_episode_tools_session_routing.py](tests/unit_tests/server_runtime/test_episode_tools_session_routing.py)
- [tests/unit_tests/server_runtime/test_mcp_auto_exposure.py](tests/unit_tests/server_runtime/test_mcp_auto_exposure.py)
- [tests/unit_tests/server_runtime/test_mcp_seed_validation.py](tests/unit_tests/server_runtime/test_mcp_seed_validation.py)
- [tests/unit_tests/server_runtime/test_session_routing.py](tests/unit_tests/server_runtime/test_session_routing.py)
- [tests/unit_tests/test_rollout_url_prefix.py](tests/unit_tests/test_rollout_url_prefix.py)
- [tests/unit_tests/tooling/test_agent_environment_default_configs.py](tests/unit_tests/tooling/test_agent_environment_default_configs.py)
- [tests/unit_tests/tooling/test_agent_environment_session_templates.py](tests/unit_tests/tooling/test_agent_environment_session_templates.py)

</details>



This page provides an architectural overview of NeMo Gym's multi-tier system layers: configuration management, the server runtime and supervisor, the Responses API data model, episode orchestration, and session state checkpointing. 

For deep technical details, refer to the child pages:
- [Server Component Model](#3.1)
- [Configuration System](#3.2)
- [Server Runtime and Supervisor](#3.3)
- [Responses API and Core Data Model](#3.4)
- [Sessions and Checkpointing](#3.5)

---

## Architectural Layers Overview

NeMo Gym relies on a decoupled, distributed component architecture where specialized HTTP servers coordinate through well-defined contracts. The core system connects user configurations to isolated execution environments via a supervisor runtime.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Parser["GlobalConfigDictParser<br/>nemo_gym/config/global_config.py"]
        Schemas["BaseServerConfig<br/>nemo_gym/config/config_types.py"]
    end

    subgraph "Supervisor & Runtime Layer"
        Supervisor["ServerSupervisor / HeadServer<br/>nemo_gym/server_runtime/registry_server.py"]
        Middleware["Request Handling Middleware<br/>nemo_gym/server_runtime/request_handling/"]
    end

    subgraph "Server Component Roles"
        Agent["Agent Servers<br/>responses_api_agents/"]
        Model["Model Servers<br/>responses_api_models/"]
        Resources["Resources Servers<br/>resources_servers/"]
        Environment["Environment Servers<br/>environment_servers/"]
    end

    Parser --> Schemas
    Schemas --> Supervisor
    Supervisor --> Middleware
    Supervisor --> Agent
    Supervisor --> Model
    Supervisor --> Resources
    Supervisor --> Environment
```

**Sources:** `[nemo_gym/config/global_config.py:61-70]()`, `[nemo_gym/server_runtime/__init__.py:108-113]()`, `[responses_api_agents/simple_agent/app.py:63-72]()`

---

## 3.1. Server Component Model

NeMo Gym organizes its backend services around four distinct server roles: **Agent**, **Model**, **Resources**, and **Environment**. Each server exposes standard HTTP endpoints to manage sessions and handle evaluation steps.

- **Agent Servers**: Translate evaluation goals into model prompts and tool executions (e.g., `[responses_api_agents/simple_agent/app.py:16-174]()`).
- **Model Servers**: Provide OpenAI- and Anthropic-compatible inference endpoints with optional token capture `[responses_api_models/vllm_model/app.py:104-185]()`.
- **Resources Servers**: Host benchmark datasets, task sandboxes, and domain verifiers `[nemo_gym/server_runtime/base_resources_server.py:80-107]()`.
- **Environment Servers**: Sequence multi-turn episodes, invoking sessions, execution bounds, and cleanup routines `[environment_servers/single_agent_turn/app.py:1-65]()`.

```mermaid
graph LR
    Env["Environment Server<br/>single_agent_turn"] -->|"/seed_session"| Res["Resources Server"]
    Env -->|"/v1/agent_sessions"| Agent["Agent Server"]
    Agent -->|"/v1/responses"| Model["Model Server"]
    Agent -->|tool calls| Res
    Env -->|"/verify"| Res
```

**Sources:** `[responses_api_agents/simple_agent/app.py:63-72]()`, `[environment_servers/single_agent_turn/app.py:1-65]()`, `[nemo_gym/server_runtime/base_resources_server.py:80-107]()`

For details, see [Server Component Model](#3.1).

---

## 3.2. Configuration System

Configuration in NeMo Gym is driven by `GlobalConfigDictParser` and resolved using Hydra and OmegaConf merging strategies `[nemo_gym/config/global_config.py:61-70]()`. Pydantic models in `config_types` validate structure, server references, port allocation ranges, and secret properties `[tests/unit_tests/config/test_global_config.py:62-70]()`.

```mermaid
flowchart TD
    YAML["YAML Files<br/>config_paths"] --> Merge["OmegaConf.merge()"]
    Env["env.yaml / Secrets"] --> Merge
    CLI["CLI Overrides"] --> Merge
    Merge --> Parser["GlobalConfigDictParser<br/>nemo_gym/config/global_config.py"]
    Parser --> Validator["Pydantic Validation<br/>nemo_gym/config/config_types.py"]
    Validator --> GlobalDict["NEMO_GYM_CONFIG_DICT"]
```

**Sources:** `[nemo_gym/config/global_config.py:61-70]`, `[tests/unit_tests/config/test_global_config.py:62-70]()`

For details, see [Configuration System](#3.2).

---

## 3.3. Server Runtime and Supervisor

The server runtime coordinates process spawning, port assignment, health monitoring, and request middleware. The `ServerSupervisor` and head server initialize isolated virtual environments, manage subprocess lifecycle, and inject request-context middleware for session routing and exception management `[tests/unit_tests/server_runtime/test_base_server.py:63-72]()`.

```mermaid
graph TB
    Head["ServerSupervisor / HeadServer<br/>nemo_gym/server_runtime/registry_server.py"] -->|Spawns via venv| Subproc["Subprocess Worker"]
    Subproc --> MW["Request Handling Middleware<br/>nemo_gym/server_runtime/request_handling/"]
    MW --> Fastapi["FastAPI Endpoint Application"]
```

**Sources:** `[tests/unit_tests/server_runtime/test_base_server.py:63-72]()`, `[nemo_gym/server_runtime/__init__.py:137-140]()`

For details, see [Server Runtime and Supervisor](#3.3).

---

## 3.4. Responses API and Core Data Model

NeMo Gym standardizes communication through the Responses API (`NeMoGymResponse` and `NeMoGymResponseCreateParams`). These models capture trajectory logs, tool interaction bundles, observation gaps, and failure classifications using structured core types `[responses_api_agents/simple_agent/app.py:85-102]`.

```mermaid
classDiagram
    class NeMoGymResponseCreateParamsNonStreaming {
        +input string/messages
        +metadata dict
    }
    class NeMoGymResponse {
        +id string
        +output list
        +usage object
    }
    class TrajectoryRecord {
        +agent_invocations list
        +gaps list
    }
    NeMoGymResponseCreateParamsNonStreaming --> NeMoGymResponse : generates
    NeMoGymResponse --> TrajectoryRecord : populates
```

**Sources:** `[responses_api_agents/simple_agent/app.py:85-102]()`, `[environment_servers/single_agent_turn/app.py:63-73]()`

For details, see [Responses API and Core Data Model](#3.4).

---

## 3.5. Sessions and Checkpointing

Episodes maintain state via session identifiers, cookies, and checkpointable harnesses. The session lifecycle coordinates cleanup routines, partial-rollout state saving, and resume-in-place capabilities across resources servers and agent loops `[environment_servers/single_agent_turn/app.py:135-168]()`.

```mermaid
sequenceDiagram
    participant Env as Environment Server
    participant Res as Resources Server
    participant Agent as Agent Harness
    
    Env->>Res: POST /seed_session (cookies)
    Env->>Agent: POST /v1/agent_sessions (cookies)
    Note over Env, Agent: Step execution & partial rollout checkpoints
    Agent->>Env: Activation Step complete
    Env->>Agent: POST /v1/agent_sessions/close
    Env->>Res: POST /close_session
```

**Sources:** `[environment_servers/single_agent_turn/app.py:135-168]()`, `[environment_servers/single_agent_turn/tests/test_app.py:120-154]()`

For details, see [Sessions and Checkpointing](#3.5).

---

## Child Pages
- [Server Component Model](#3.1)
- [Configuration System](#3.2)
- [Server Runtime and Supervisor](#3.3)
- [Responses API and Core Data Model](#3.4)
- [Sessions and Checkpointing](#3.5)

---

