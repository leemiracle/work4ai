<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 12 Agent Wrapping & Persistent Install · fetched 2026-11-19 -->

# Agent Wrapping & Persistent Install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/init/run.py](e2e/init/run.py)
- [e2e/wrap/run.py](e2e/wrap/run.py)
- [headroom/cli/init.py](headroom/cli/init.py)
- [headroom/cli/memory.py](headroom/cli/memory.py)
- [headroom/cli/wrap.py](headroom/cli/wrap.py)
- [headroom/fsutil.py](headroom/fsutil.py)
- [headroom/install/providers.py](headroom/install/providers.py)
- [headroom/mcp_registry/__init__.py](headroom/mcp_registry/__init__.py)
- [headroom/mcp_registry/claude.py](headroom/mcp_registry/claude.py)
- [headroom/mcp_registry/codex.py](headroom/mcp_registry/codex.py)
- [headroom/mcp_registry/install.py](headroom/mcp_registry/install.py)
- [headroom/mcp_registry/ledger.py](headroom/mcp_registry/ledger.py)
- [headroom/mcp_registry/opencode.py](headroom/mcp_registry/opencode.py)
- [headroom/providers/codex/install.py](headroom/providers/codex/install.py)
- [headroom/providers/opencode/install.py](headroom/providers/opencode/install.py)
- [tests/test_cli/test_init_cli.py](tests/test_cli/test_init_cli.py)
- [tests/test_cli/test_main_help_version.py](tests/test_cli/test_main_help_version.py)
- [tests/test_cli/test_serena_disable.py](tests/test_cli/test_serena_disable.py)
- [tests/test_cli/test_unwrap_claude.py](tests/test_cli/test_unwrap_claude.py)
- [tests/test_cli/test_wrap_claude_base_url.py](tests/test_cli/test_wrap_claude_base_url.py)
- [tests/test_cli/test_wrap_claude_vertex_proxy_env.py](tests/test_cli/test_wrap_claude_vertex_proxy_env.py)
- [tests/test_cli/test_wrap_codex.py](tests/test_cli/test_wrap_codex.py)
- [tests/test_cli/test_wrap_helpers.py](tests/test_cli/test_wrap_helpers.py)
- [tests/test_cli/test_wrap_openclaw.py](tests/test_cli/test_wrap_openclaw.py)
- [tests/test_cli/test_wrap_stale_marker.py](tests/test_cli/test_wrap_stale_marker.py)
- [tests/test_compress_failure.py](tests/test_compress_failure.py)
- [tests/test_install/test_providers.py](tests/test_install/test_providers.py)
- [tests/test_mcp_registry/test_claude_registrar.py](tests/test_mcp_registry/test_claude_registrar.py)
- [tests/test_mcp_registry/test_codex_registrar.py](tests/test_mcp_registry/test_codex_registrar.py)
- [tests/test_mcp_registry/test_install.py](tests/test_mcp_registry/test_install.py)
- [tests/test_mcp_registry/test_ledger.py](tests/test_mcp_registry/test_ledger.py)
- [tests/test_provider_codex_install.py](tests/test_provider_codex_install.py)
- [tests/test_provider_codex_runtime.py](tests/test_provider_codex_runtime.py)

</details>



Headroom provides a robust system for integrating context optimization into existing AI coding agents. This integration is achieved through two primary mechanisms:

- **Ephemeral Wrapping** (`headroom wrap`): Launches a temporary proxy session running Headroom with the target agent command, enabling compression and context tooling for that session.
- **Persistent Deployment** (`headroom init`): Configures Headroom as a durable, system-level service with supervised startup and persistent tooling injection.

Together, these approaches automate the setup of Headroom for popular coding agents such as Claude Code, OpenAI Codex, GitHub Copilot CLI, Cursor, Aider, and OpenClaw. They manage proxy lifecycles, configuration patching, MCP tool registration, and environment injection transparently for the end user.

---

## Integration Lifecycle Overview

The following diagram shows the high-level interaction between the core commands, runtime components, and provider-specific integration layers that enable Headroom wrapping and initialization.

**Headroom Agent Integration Flow**
```mermaid
graph TD
    subgraph "CLI Entry Points"
        Wrap["`headroom wrap`"]
        Init["`headroom init`"]
    end

    subgraph "Lifecycle Management"
        Wrap -->|Spawns| ProxyProc["HeadroomProxy Process"]
        Init -->|Builds| Manifest["DeploymentManifest"]
        Init -->|Starts| Supervisor["Supervisor (launchd/systemd/Docker)"]
    end

    subgraph "Provider Integration Space"
        Wrap -->|Patches| CodexCfg["~/.codex/config.toml (Codex)"]
        Wrap -->|Patches| ClaudeCfg["~/.claude/settings.local.json (Claude Code)"]
        Manifest -->|Injects| EnvVars["Env vars (ANTHROPIC_BASE_URL, OPENAI_BASE_URL)"]
    end

    ProxyProc -->|Coordinates| Pipeline["TransformPipeline (Compression)"]
    Pipeline -->|Queries| TOIN["Tool Intelligence Network (TOIN)"]
```

This architecture bridges the "Natural Language Space" of agent commands (e.g., `headroom wrap claude`) to the "Code Entity Space" including internal components such as proxy processes, deployment manifests, and supervisor systems.

Sources: [headroom/cli/wrap.py:4-14](), [headroom/cli/init.py:28-40](), [headroom/providers/codex/install.py:95-126]()

---

## headroom wrap: Ephemeral Agent Wrapping

The `headroom wrap` command enables developers and users to quickly enable Headroom compression and CCR capabilities for a single invocation of an agent. It works by:

- **Starting a local Headroom Proxy** on an ephemeral port if not already running. This proxy transparently compresses context and injects tool support.
- **Registering MCP tools**: For specific agents (e.g., Codex, Claude), Headroom ensures the agent can call the `headroom_retrieve` and `headroom_compress` tools via the Model Context Protocol. This is managed by `MCPRegistrar` implementations like `ClaudeRegistrar` [headroom/mcp_registry/claude.py:27-31]().
- **Injecting Agent-Specific Environment Configuration**: Settings like `ANTHROPIC_BASE_URL` or `OPENAI_BASE_URL` are set so that all LLM requests travel through the local Headroom proxy [headroom/cli/wrap.py:163-167]().
- **Tool Injection**: Supports CLI-enhancement tools like `rtk` (Rust Token Killer) or `lean-ctx` which improve compression and code graph awareness [headroom/cli/wrap.py:150-153]().
- **Safe Restoration**: For agents like Codex that require file-based configuration changes (e.g., `config.toml`), Headroom uses snapshots and markers to ensure the environment is restored to its original state upon `unwrap` [headroom/cli/wrap.py:1115-1160]().

This wrapping system supports a variety of agents out of the box:
- **Claude Code**: Configures `TOOL_SEARCH_ENV` to maintain native tool deferral behavior [headroom/cli/wrap.py:160-169]().
- **OpenAI Codex**: Modifies `model_provider` and `base_url` in `config.toml` via `apply_provider_scope` [headroom/providers/codex/install.py:95-113]().
- **GitHub Copilot CLI**: Handles OAuth token exchange and provider redirection [headroom/cli/wrap.py:52-57]().
- **OpenClaw**: Automatically installs and configures the `@headroom-ai/openclaw` plugin [headroom/cli/wrap.py:107-118]().

For full technical details on the wrapping lifecycle, process management, and agent-specific configuration injection, see the dedicated child page: [headroom wrap: Ephemeral Agent Wrapping](#12.1).

Sources: [headroom/cli/wrap.py:4-14](), [headroom/providers/codex/install.py:95-126](), [headroom/mcp_registry/claude.py:27-31](), [headroom/cli/wrap.py:1115-1160]()

---

## headroom init: Persistent Deployment

The `headroom init` command provides a means to deploy Headroom as a persistent, durable optimization layer. Unlike ephemeral wrapping, this approach installs Headroom as a supervised system service that runs continuously.

Key components include:

- **DeploymentManifest**: A model describing the desired deployment state—target agents, port, backend, and configuration scope [headroom/install/models.py:28-30]().
- **Supervisor Integration**: Integrates with system supervisors such as `launchd`, `systemd`, or Docker to auto-launch and monitor the Headroom proxy via `start_supervisor` [headroom/cli/init.py:32-42]().
- **Provider Scope Configuration**: Applies persistent patches to agent configuration files. For example, it updates `ANTHROPIC_BASE_URL` in Claude's `settings.local.json` [headroom/cli/init.py:163-167]().
- **Init Hooks Lifecycle**: Uses `headroom init hook ensure` to register startup-time hooks that verify environment state and MCP registrations every time a new agent session launches [headroom/cli/init.py:86-87]().
- **Automatic Detection**: Probes the system `PATH` via `detect_init_targets` to identify which agents are installed and suggests appropriate initialization targets [headroom/cli/init.py:61-63]().

**Persistent Service Architecture**
```mermaid
graph LR
    subgraph "Persistent Layer"
        InitCmd["`headroom init`"]
        Manifest["DeploymentManifest"]
        Preset["InstallPreset"]
    end

    subgraph "Service Runtime"
        Supervisor["SupervisorKind (systemd/launchd)"]
        Proxy["HeadroomProxy"]
    end

    subgraph "Agent Hooks & Config"
        Hook["`headroom init hook ensure`"]
        Claude["Claude settings.json"]
        Codex["Codex config.toml"]
    end

    InitCmd --> Manifest
    Manifest --> Preset
    Preset --> Supervisor
    Supervisor --> Proxy
    InitCmd --> Hook
    Hook --> Claude
    Hook --> Codex
```

For full technical details on manifest generation, supervisor integration, and lifecycle hooks, see the child page: [headroom init: Persistent Deployment](#12.2).

Sources: [headroom/cli/init.py:1-42](), [headroom/install/models.py:28-30](), [headroom/providers/codex/install.py:95-126]()

---

## Supported Agents & Integration Strategies

Headroom supports a range of popular coding agents with tailored approaches for each.

| Agent          | Integration Strategy                    | Primary Configuration or Injection Point                 |
| -------------- | ------------------------------------- | -------------------------------------------------------- |
| **Claude Code**| MCP registration + env var patch      | `.claude/settings.local.json` [headroom/cli/init.py:135-139]() |
| **OpenAI Codex**| Config.toml provider redirection      | `.codex/config.toml` [headroom/providers/codex/install.py:100-113]() |
| **GitHub Copilot CLI** | Env var injection + OAuth handling  | `.copilot/config.json` [headroom/cli/init.py:127-128]() |
| **Aider**      | Wrap + proxy launch + env var patch   | `build_launch_env` [headroom/providers/aider.py:58]() |
| **OpenClaw**   | Plugin install + config patch         | `openclaw.plugin.json` [headroom/cli/wrap.py:107-118]() |

Sources: [headroom/cli/wrap.py:4-14](), [headroom/cli/init.py:61-63](), [headroom/providers/codex/install.py:95-126]()

---

# Summary

The Headroom wrapping and persistent install system offers flexible integration modes to optimize token usage for AI coding agents. Use `headroom wrap` for temporary, on-demand compression, and `headroom init` for durable system-level integration that ensures Headroom runs continuously as a transparent optimization layer.

For detailed information on ephemeral wrapping and persistent deployment, please see the child pages:

- [headroom wrap: Ephemeral Agent Wrapping](#12.1)  
- [headroom init: Persistent Deployment](#12.2)

---

