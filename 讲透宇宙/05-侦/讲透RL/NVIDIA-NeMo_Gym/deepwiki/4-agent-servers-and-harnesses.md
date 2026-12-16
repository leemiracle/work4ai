<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 4 Agent Servers and Harnesses · fetched 2026-12-07 -->

# Agent Servers and Harnesses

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
- [fern/versions/latest/pages/agent-server/agent-skills.mdx](fern/versions/latest/pages/agent-server/agent-skills.mdx)
- [fern/versions/latest/pages/agent-server/index.mdx](fern/versions/latest/pages/agent-server/index.mdx)
- [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx](fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx)
- [fern/versions/latest/pages/agent-server/remote-agent.mdx](fern/versions/latest/pages/agent-server/remote-agent.mdx)
- [nemo_gym/config/global_config.py](nemo_gym/config/global_config.py)
- [nemo_gym/metrics/__init__.py](nemo_gym/metrics/__init__.py)
- [nemo_gym/server_runtime/__init__.py](nemo_gym/server_runtime/__init__.py)
- [nemo_gym/server_runtime/base_resources_server.py](nemo_gym/server_runtime/base_resources_server.py)
- [responses_api_agents/remote_agent/README.md](responses_api_agents/remote_agent/README.md)
- [responses_api_agents/remote_agent/__init__.py](responses_api_agents/remote_agent/__init__.py)
- [responses_api_agents/remote_agent/app.py](responses_api_agents/remote_agent/app.py)
- [responses_api_agents/remote_agent/configs/remote_agent.yaml](responses_api_agents/remote_agent/configs/remote_agent.yaml)
- [responses_api_agents/remote_agent/tests/__init__.py](responses_api_agents/remote_agent/tests/__init__.py)
- [responses_api_agents/remote_agent/tests/test_app.py](responses_api_agents/remote_agent/tests/test_app.py)
- [responses_api_agents/simple_agent/app.py](responses_api_agents/simple_agent/app.py)
- [responses_api_agents/simple_agent/tests/test_app.py](responses_api_agents/simple_agent/tests/test_app.py)
- [tests/unit_tests/config/test_global_config.py](tests/unit_tests/config/test_global_config.py)
- [tests/unit_tests/metrics/test_aggregate_metrics.py](tests/unit_tests/metrics/test_aggregate_metrics.py)
- [tests/unit_tests/tooling/test_agent_environment_default_configs.py](tests/unit_tests/tooling/test_agent_environment_default_configs.py)
- [tests/unit_tests/tooling/test_agent_environment_session_templates.py](tests/unit_tests/tooling/test_agent_environment_session_templates.py)

</details>



Agent servers in NeMo Gym act as the coordination layer between external agent frameworks or harnesses, Model Servers, and Resources Servers. They receive episode execution requests (`/run` or `/v1/responses`), orchestrate the model-tool interaction loop, execute tasks inside sandboxed environments, and return standardized trajectories and outcomes.

This parent page summarizes the core adapter pattern used to integrate external agent harnesses and outlines the family of agent implementations available in NeMo Gym. For detailed implementation mechanics, see the child pages below:
- [Simple Agent and Harness Base Classes](#4.1) — Details on `SimpleResponsesAPIAgent`, `simple_agent` tool loops, compaction, remote agent relay, and sandbox session utilities.
- [Sandboxed Coding CLI Harnesses](#4.2) — CLI-based coding agents like OpenCode, Codex, Pi, OpenClaw, Hermes, Kilocode, and Claude Code.
- [SWE and Terminal Harnesses](#4.3) — Software engineering and terminal-focused agents including OpenHands, SWE-agent, mini-SWE, anyswe, and Terminus 2.
- [Framework and Domain-Specific Agents](#4.4) — Adapters wrapping external frameworks such as Harbor, LangGraph, OSWorld, tau2, and SciCode.
- [Harness Conformance and Capabilities](#4.5) — Conformance runners, check scripts, registry tables, and the harness addition workflow.

Sources: [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx:1-72](), [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:1-56]()

## The Adapter Pattern

An agent server adapter bridges NeMo Gym's standardized server contract with an external agent harness or SDK (such as Pi, Codex, or OpenCode). The adapter runs outside the task sandbox, translating incoming `BaseRunRequest` or `NeMoGymResponseCreateParamsNonStreaming` payloads into the configuration files, environment variables, or CLI arguments expected by the underlying harness.

**Adapter Pattern Coordination Diagram**
```mermaid
graph TB
    EnvServer["EnvironmentServer<br/>(single_agent_turn/app.py)"]
    AgentServer["Agent Server Adapter<br/>(responses_api_agents/*/app.py)"]
    TaskSandbox["Task Sandbox<br/>(SandboxAccess / workdir)"]
    HarnessRuntime["External Agent Harness<br/>(CLI / SDK Runtime)"]
    ModelServer["Model Server<br/>(responses_api_models/v1/responses)"]

    EnvServer -->|"POST /v1/responses<br/>(NeMoGymResponseCreateParams)"| AgentServer
    AgentServer -->|"Configures & Launches"| TaskSandbox
    TaskSandbox -->|"Executes loop"| HarnessRuntime
    HarnessRuntime -->|"POST /v1/responses<br/>(Model Server Ref)"| ModelServer
    ModelServer -->|"NeMoGymResponse"| HarnessRuntime
    HarnessRuntime -->|"Captured Observability<br/>(AgentObservationBundle)"| AgentServer
    AgentServer -->|"NeMoGymResponse"| EnvServer
```
Sources: [responses_api_agents/simple_agent/app.py:63-195](), [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx:46-68]()

Sources: [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx:1-72]()

## Harness Families and Child Page Summary

NeMo Gym classifies agent adapters into several functional families based on their underlying runtime architecture, tool integration mechanisms, and domain focus.

### 4.1 Simple Agent and Harness Base Classes
The base infrastructure for native NeMo Gym agents revolves around `SimpleResponsesAPIAgent` and the `simple_agent` module. It defines standard multi-step tool-calling loops, context compaction variants, session cookie management, and helper utilities such as `process_supervisor.sh`, `harness_runner.sh`, and `model_relay.mjs`. For detailed workflows, see [Simple Agent and Harness Base Classes](#4.1).

Sources: [responses_api_agents/simple_agent/app.py:53-61](), [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx:55-65]()

### 4.2 Sandboxed Coding CLI Harnesses
Coding assistants packaged as CLI tools—such as OpenCode (1.x/2.x), Codex, Pi, OpenClaw, Hermes, Kilocode, Cline, and Claude Code—are integrated via sandboxed adapters. These adapters manage runtime installation inside task sandboxes, stage input files, proxy model calls through `model_relay.mjs`, parse session transcripts for observability gaps, and handle rate-limiting. For complete configuration instructions, see [Sandboxed Coding CLI Harnesses](#4.2).

Sources: [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:15-41]()

### 4.3 SWE and Terminal Harnesses
Software engineering and terminal-centric environments require advanced patch extraction and multi-tool coordination. This family includes `swe_agents` (OpenHands, SWE-agent), `mini_swe_agent`/`miniswe_sandboxed`, `anyswe`/`anyterminal`, `terminus_2`, and `pinchbench`. These adapters translate terminal output into observation bundles and handle git patch extraction upon task completion. For details, see [SWE and Terminal Harnesses](#4.3).

Sources: [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:33-40]()

### 4.4 Framework and Domain-Specific Agents
Domain-specific integrations wrap complex multi-agent frameworks or specialized task environments, including Harbor agents, Stirrup, Nooa, Verifiers, Aviary, LangGraph (`deepagents`), `nemo_fabric`, OSWorld browser agents, `tau2`, `scicode`, `cvdp`, `agentic_mme`, finance tools, and GDP-PDF agents. For specific runner bindings, see [Framework and Domain-Specific Agents](#4.4).

Sources: [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx:7-15](), [fern/versions/latest/pages/agent-server/integrate-existing-agents.mdx:32-38]()

### 4.5 Harness Conformance and Capabilities
To ensure compatibility across evaluation pipelines, the `scripts/harness_conformance/` test suite runs scripted scenarios and evidence checks against registered agent servers. Adapters declare their feature support via `harness_capabilities` metadata. For guidelines on validating upgrades or contributing new adapters, see [Harness Conformance and Capabilities](#4.5).

Sources: [fern/versions/latest/pages/agent-server/add-or-update-a-harness.mdx:33-45]()

---

