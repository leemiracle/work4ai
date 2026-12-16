<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 6 Environment Servers and Episode Orchestration · fetched 2026-12-07 -->

# Environment Servers and Episode Orchestration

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



Environment servers in NeMo Gym sequence and orchestrate the lifecycle of an evaluation or training episode. They implement an execution protocol across resources servers, model servers, and agent harnesses, handling task seeding (`/seed_session`), agent activation, interaction steps, verification (`/verify`), and teardown/cleanup (`/close_session`). 

The base environment server architecture (`BaseEnvironmentServer`) provides standardized interfaces for managing sessions, error handling, dependency failure propagation, and telemetry integration [nemo_gym/server_runtime/base_environment_server.py:64-76](). Concrete implementations specialize these workflows for single-agent evaluations, Harbor task directories, and multi-party or simulated user environments.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LS1["EpisodeInitialization"] --> LS2["AgentExecutionTurn"]
        LS2 --> LS3["VerifierScoring"]
        LS3 --> LS4["SessionTeardown"]
    end
    subgraph "CodeEntitySpace"
        CE1["BaseEnvironmentServer"] --> CE2["SingleAgentTurnEnvironmentServer"]
        CE2 --> CE3["SessionHandles"]
        CE3 --> CE4["ResourcesSeedSessionRequest"]
    end
    LS1 --> CE1
    LS2 --> CE2
    LS3 --> CE3
```
Sources: `nemo_gym/server_runtime/base_environment_server.py:1-76`, `environment_servers/single_agent_turn/app.py:135-170`

---

## 6.1 single_agent_turn Environment Server

The `single_agent_turn` and `single_agent_turn_legacy` environment servers manage standard single-agent evaluation runs against a Resources Server [environment_servers/single_agent_turn/app.py:4-10](). They maintain episode state via `SessionHandles`, manage attempt-scoped sandboxes (`AttemptSandboxConfig`), distribute tool grants, enforce failure report policies, and expose aggregate metrics as well as rollout stop endpoints [environment_servers/single_agent_turn/app.py:135-178]().

For detailed information on session management, tool grants, failure policies, and endpoints, see [single_agent_turn Environment Server](#6.1).

Sources: `environment_servers/single_agent_turn/app.py:1-178`, `environment_servers/single_agent_turn/README.md:1-65`

---

## 6.2 Harbor Environment Server

The Harbor environment server integration (`environment_servers/harbor`) handles execution within Harbor-compliant task directory structures. It coordinates container sandbox provisioning, executes `instruction.md` and task setups, invokes built-in verifiers, supports multi-turn interactions, and manages the execution flow via the `harbor_oracle_agent` [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:15-55]().

For detailed information on task folder execution, sandbox provisioning, and multi-turn support, see [Harbor Environment Server](#6.2).

Sources: `fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:15-55`

---

## 6.3 Specialized Environment Servers

NeMo Gym provides specialized environment servers such as `swe_together`, `bird_interact`, `nemo_user_sim`, `misalignment_monitored`, and the `legacy_agent` relay. These implementations accommodate multi-party episodes, user simulation loops, interactive grading steps, and backward-compatible communication protocols [nemo_gym/server_runtime/__init__.py:63-76]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Single-Agent Turn Server"]
        N2["Harbor Task Runner"]
        N3["Legacy Agent Relay"]
    end
    subgraph "CodeEntitySpace"
        C1["SingleAgentTurnEnvironmentServer"]
        C2["SingleAgentTurnLegacyEnvironmentServer"]
        C3["BaseEnvironmentServerWithTools"]
    end
    N1 --> C1
    N2 --> C3
    N3 --> C2
```
Sources: `environment_servers/single_agent_turn/app.py:25-30`, `environment_servers/single_agent_turn_legacy/app.py:29-30`, `nemo_gym/server_runtime/base_environment_server.py:63-76`

For detailed descriptions of multi-party workflows, user simulations, and interactive grading configurations, see [Specialized Environment Servers](#6.3).

Sources: `nemo_gym/server_runtime/__init__.py:63-76`, `fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:50-58`

---

