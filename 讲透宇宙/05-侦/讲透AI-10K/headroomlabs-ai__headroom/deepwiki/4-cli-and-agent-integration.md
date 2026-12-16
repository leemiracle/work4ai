<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 4 CLI and Agent Integration · fetched 2026-11-19 -->

# CLI and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install-native-e2e.yml](.github/workflows/install-native-e2e.yml)
- [.github/workflows/merge-conflicts.yml](.github/workflows/merge-conflicts.yml)
- [.github/workflows/wrap-native-e2e.yml](.github/workflows/wrap-native-e2e.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/content/docs/mcp.mdx](docs/content/docs/mcp.mdx)
- [headroom/cli/__init__.py](headroom/cli/__init__.py)
- [headroom/cli/inspect.py](headroom/cli/inspect.py)
- [headroom/cli/main.py](headroom/cli/main.py)
- [headroom/cli/mcp.py](headroom/cli/mcp.py)
- [headroom/providers/kimi/__init__.py](headroom/providers/kimi/__init__.py)
- [headroom/providers/kimi/runtime.py](headroom/providers/kimi/runtime.py)
- [headroom/proxy/__init__.py](headroom/proxy/__init__.py)
- [scripts/sync-plugin-versions.py](scripts/sync-plugin-versions.py)
- [tests/fixtures/headroom-issue-3054.json](tests/fixtures/headroom-issue-3054.json)
- [tests/fixtures/headroom-issue-3570.json](tests/fixtures/headroom-issue-3570.json)
- [tests/test_cli/test_mcp.py](tests/test_cli/test_mcp.py)
- [tests/test_cli/test_mcp_reconcile.py](tests/test_cli/test_mcp_reconcile.py)
- [tests/test_cli/test_serena_reconcile.py](tests/test_cli/test_serena_reconcile.py)
- [tests/test_cli/test_wrap_dead_marker_selfheal.py](tests/test_cli/test_wrap_dead_marker_selfheal.py)
- [tests/test_cli/test_wrap_foreign_listener.py](tests/test_cli/test_wrap_foreign_listener.py)
- [tests/test_cli/test_wrap_kimi.py](tests/test_cli/test_wrap_kimi.py)
- [tests/test_cli/test_wrap_openclaw.py](tests/test_cli/test_wrap_openclaw.py)
- [tests/test_cli_inspect.py](tests/test_cli_inspect.py)
- [tests/test_proxy_package_init.py](tests/test_proxy_package_init.py)
- [tests/test_proxy_scalability.py](tests/test_proxy_scalability.py)

</details>



The `headroom` CLI provides a suite of tools for integrating context optimization into existing AI agent workflows. It handles proxy lifecycle management, persistent configuration of third-party coding agents, and offline learning from agent sessions [headroom/cli/main.py:51-64]().

### Overview of Integration Patterns

Headroom integrates with agents using two primary patterns:
1. **Ephemeral Wrapping (Pattern-A/B):** Launching an agent within a managed proxy session using `headroom wrap` [headroom/cli/wrap.py:1-15]().
2. **Persistent Configuration:** Permanently modifying agent configuration files to point to a Headroom proxy using `headroom init` or `headroom install` [headroom/cli/main.py:101-125]().

### Agent Integration Architecture

The diagram below illustrates how the CLI bridges the gap between high-level agent commands and the underlying proxy and memory systems.

**CLI-to-Proxy Integration**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Interface)"
        A["'headroom wrap claude'"]
        B["'headroom learn'"]
    end

    subgraph "Code EntitySpace (headroom-ai)"
        direction TB
        C["headroom.cli.wrap.main"]
        D["headroom.cli.learn.Scanner"]
        E["headroom.proxy.server.create_app"]
        F["headroom.agent_savings.get_profile"]
        G["headroom.providers.codex.recovery.recover_codex_state"]
    end

    A --> C
    C --> F
    F --> E
    B --> D
    D --> G
```
Sources: [headroom/cli/wrap.py:1-15](), [headroom/cli/main.py:51-64](), [headroom/cli/__init__.py:15-32]()

---

## Subsystems

### headroom wrap: Ephemeral Agent Proxying
The `wrap` command provides a zero-config way to run coding agents through Headroom. It manages a temporary proxy instance, injects necessary environment variables (e.g., `ANTHROPIC_BASE_URL` for Claude Code), and handles signal forwarding to ensure the proxy shuts down when the agent exits. The `headroom wrap` command supports a wide array of agents including Claude, Codex, Copilot, Aider, Cursor, and OpenClaw [headroom/cli/main.py:101-125]().

* **Pattern-A:** Headroom launches the agent as a subprocess (e.g., `headroom wrap aider`).
* **Pattern-B:** Headroom runs as a watcher while the user configures the agent manually (e.g., `headroom wrap cursor`).

For details, see [headroom wrap: Ephemeral Agent Proxying](#4.1).

Sources: [headroom/cli/wrap.py:1-15](), [headroom/cli/main.py:101-125]()

### headroom init: Persistent Agent Configuration
For users who prefer a permanent setup, `headroom init` and `headroom install` detect installed agents and perform idempotent mutations on their configuration files [headroom/cli/main.py:101-125](). This includes setting up custom model providers or modifying local agent settings. It also manages the lifecycle of the Headroom MCP server, which can be installed into agent configs via `headroom mcp install` [headroom/cli/mcp.py:58-75]().

For details, see [headroom init: Persistent Agent Configuration](#4.2).

Sources: [headroom/cli/main.py:101-125](), [headroom/cli/mcp.py:58-75]()

### RTK (Rust Token Killer) and Output Shaping
Headroom includes specialized tools to control agent verbosity and token consumption. **RTK** is a high-performance utility that rewrites CLI command outputs before the agent sees them. The **Output Shaper** steers the LLM to provide concise responses, reducing output token costs by trimming ceremony or restated code. These are often injected as part of the agent's tool environment during a `wrap` session [headroom/cli/main.py:101-125]().

For details, see [RTK (Rust Token Killer) and Output Shaping](#4.3).

Sources: [headroom/cli/main.py:101-125]()

### headroom learn: Session Analysis and Failure Learning
The `learn` subsystem analyzes historical agent conversation logs to identify patterns of failure or inefficiency [headroom/cli/main.py:101-125](). It mines failed sessions and writes corrections to project-level files to prevent future errors.

For details, see [headroom learn: Session Analysis and Failure Learning](#4.4).

Sources: [headroom/cli/main.py:101-125]()

---

## CLI Command Summary

| Command | Purpose | Key Entry Point |
| :--- | :--- | :--- |
| `headroom wrap` | Launch agent with ephemeral proxy | [headroom/cli/wrap.py:1-15]() |
| `headroom proxy` | Start the optimization proxy server | [headroom/cli/main.py:101-125]() |
| `headroom learn` | Analyze logs for failure learning | [headroom/cli/main.py:101-125]() |
| `headroom perf` | Analyze proxy performance and savings | [headroom/cli/main.py:101-125]() |
| `headroom doctor` | Health check for routing and setup | [headroom/cli/main.py:101-125]() |
| `headroom mcp` | Manage MCP server for agent integration | [headroom/cli/mcp.py:18-55]() |

Sources: [headroom/cli/main.py:101-125](), [headroom/cli/mcp.py:18-55]()

### Self-Update and Environment Setup
The CLI includes an update checker that detects the installation method and provides upgrade guidance [headroom/cli/main.py:88-97](). It also applies file-backed settings from `settings.json` to the process environment at startup [headroom/cli/main.py:65-76]().

**Install Method and Update Flow**
```mermaid
graph TD
    A["headroom.cli.main.main"] --> B["headroom.settings_store.apply_to_environ"]
    A --> C["headroom.update_check.maybe_check_async"]
    C --> D{"Update Available?"}
    D -- Yes --> E["Prompt: 'headroom update'"]
    E --> F["headroom.cli.update.main"]
```
Sources: [headroom/cli/main.py:65-97](), [headroom/cli/__init__.py:15-32]()

---
**Child Pages:**
* [headroom wrap: Ephemeral Agent Proxying](#4.1)
* [headroom init: Persistent Agent Configuration](#4.2)
* [RTK (Rust Token Killer) and Output Shaping](#4.3)
* [headroom learn: Session Analysis and Failure Learning](#4.4)

---

