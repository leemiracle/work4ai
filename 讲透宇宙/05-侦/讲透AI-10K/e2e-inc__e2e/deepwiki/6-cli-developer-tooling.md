<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 6 CLI & Developer Tooling · fetched 2026-11-19 -->

# CLI & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/skill-doctor-json-flag.md](.changeset/skill-doctor-json-flag.md)
- [docs/reference/cli.mdx](docs/reference/cli.mdx)
- [docs/telemetry.mdx](docs/telemetry.mdx)
- [packages/e2e/src/cli/index.ts](packages/e2e/src/cli/index.ts)
- [packages/e2e/src/cli/init.ts](packages/e2e/src/cli/init.ts)
- [packages/e2e/src/cli/init/engines.ts](packages/e2e/src/cli/init/engines.ts)
- [packages/e2e/src/cli/init/scaffold.ts](packages/e2e/src/cli/init/scaffold.ts)
- [packages/e2e/tests/integration/cli-init.test.ts](packages/e2e/tests/integration/cli-init.test.ts)
- [packages/e2e/tests/unit/cli-init.test.ts](packages/e2e/tests/unit/cli-init.test.ts)
- [packages/e2e/tests/unit/cli.test.ts](packages/e2e/tests/unit/cli.test.ts)
- [plugins/e2e/skills/e2e/references/running.md](plugins/e2e/skills/e2e/references/running.md)
- [skills/e2e/references/running.md](skills/e2e/references/running.md)

</details>



This page provides a high-level overview of the `e2e` command-line interface, project scaffolding, model authentication workflows, Model Context Protocol (MCP) server integration, telemetry subsystem, and developer tooling packages. 

For full technical specifications, refer to the respective child pages:
- [CLI Commands and Scaffolding](#6.1)
- [Authentication & Model Subscriptions](#6.2)
- [MCP Server](#6.3)
- [Telemetry](#6.4)
- [Coding Agent Skills & Plugins](#6.5)

---

### Diagram: CLI Invocation and Subsystem Routing

```mermaid
graph TD
    User["CLI User"] --> CLI["main() / packages/e2e/src/cli/index.ts"]
    CLI --> RunCmd["run() / packages/e2e/src/run/runner.ts"]
    CLI --> InitCmd["init() / packages/e2e/src/cli/init.ts"]
    CLI --> McpCmd["e2e mcp / packages/e2e/src/mcp/"]
    CLI --> TelemetryCmd["telemetry / packages/e2e/src/telemetry/telemetry.ts"]
    CLI --> CacheCmd["registerCacheCommand / packages/e2e/src/cli/cache.ts"]
    
    InitCmd --> Scaffold["createScaffold() / packages/e2e/src/cli/init/scaffold.ts"]
    InitCmd --> Engines["getEnginePresets() / packages/e2e/src/cli/init/engines.ts"]
    TelemetryCmd --> PostHog["PostHog Transport / docs/telemetry.mdx"]
```
Sources: `packages/e2e/src/cli/index.ts:1-134`, `packages/e2e/src/cli/init.ts:1-70`, `docs/telemetry.mdx:1-77`

---

## 6.1 CLI Commands and Scaffolding

The `e2e` CLI is organized around a Commander-based command hierarchy defined in `packages/e2e/src/cli/index.ts`. It provides commands for running tests (`run`), listing test suites (`list`), diagnosing environment readiness (`doctor`), cache management (`cache`), self-updating (`upgrade`), and project bootstrapping (`init`).

The `e2e init` wizard [packages/e2e/src/cli/init.ts:1-112] non-destructively scaffolds project configurations, supporting interactive prompts or automated batch execution via `--yes` flags [docs/reference/cli.mdx:91-122]. Scaffolding selects engine presets (`web`, `mobile`) [packages/e2e/src/cli/init/engines.ts:30-108] and gateway configurations [packages/e2e/src/cli/init/scaffold.ts:94-124], injecting dependencies into `package.json` and writing initial test files.

For details, see [CLI Commands and Scaffolding](#6.1).

Sources: `packages/e2e/src/cli/index.ts:1-49`, `packages/e2e/src/cli/init.ts:1-156`, `docs/reference/cli.mdx:8-137`

---

## 6.2 Authentication & Model Subscriptions

Model-driven agent interactions require valid credentials or subscription tokens. The CLI provides commands to authenticate against various model providers via OAuth or device code flows, including ChatGPT, GitHub Copilot, Grok, and `opencode-console`. 

Stored tokens and authentication state can be managed using commands like `e2e login`, `e2e logout`, and `e2e models [provider]`, allowing developers to inspect available model options associated with their active subscription [docs/reference/cli.mdx:73-75, skills/e2e/references/running.md:23-24].

For details, see [Authentication & Model Subscriptions](#6.2).

Sources: `docs/reference/cli.mdx:73-75`, `skills/e2e/references/running.md:23-24`

---

## 6.3 MCP Server

The `e2e mcp` command launches a Model Context Protocol server, exposing test execution capabilities and interactive inspection sessions to coding agents (such as Claude Code, Cursor, or Codex) [skills/e2e/references/running.md:25, packages/e2e/tests/integration/cli-init.test.ts:60-88]. 

The server hosts live test session environments, providing tools such as `open_session` [packages/e2e/tests/integration/cli-init.test.ts:84] and managing structured command state across standard I/O transports.

For details, see [MCP Server](#6.3).

Sources: `skills/e2e/references/running.md:25`, `packages/e2e/tests/integration/cli-init.test.ts:60-88`

---

## 6.4 Telemetry

Anonymous usage telemetry is enabled by default to capture command performance, active engine types, and error metrics without exposing sensitive test artifacts or code credentials [docs/telemetry.mdx:8-10]. Events such as `e2e_cli_session`, `e2e_run_completed`, and `e2e_init_completed` are batched and dispatched via PostHog transports [docs/telemetry.mdx:64-77].

Developers and CI pipelines can opt-out globally or per-session using environment variables like `E2E_TELEMETRY_DISABLED=1` or `DO_NOT_TRACK=1`, or via the explicit `e2e telemetry disable` command [docs/telemetry.mdx:12-34].

For details, see [Telemetry](#6.4).

Sources: `docs/telemetry.mdx:1-132`

---

## 6.5 Coding Agent Skills & Plugins

To assist AI coding assistants in authoring and executing end-to-end tests, `e2e` bundles agent skill definitions (`skills/`) and plugin integrations (`plugins/e2e`) [packages/e2e/tests/unit/cli-init.test.ts:130-131]. These directories provide structured reference materials for environment setup, test writing patterns, debugging loops, and verification protocols used during bug-bash routines.

Internal development skills are maintained within `.dev/` and `.claude/` directories to support agent-driven repository workflows.

For details, see [Coding Agent Skills & Plugins](#6.5).

Sources: `packages/e2e/tests/unit/cli-init.test.ts:130-131`, `skills/e2e/references/running.md:20-21`

---

