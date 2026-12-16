<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 7 CLI & Agent Wrapping · fetched 2026-11-19 -->

# CLI & Agent Wrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browse/CLAUDE.md](browse/CLAUDE.md)
- [packages/cli/CLAUDE.md](packages/cli/CLAUDE.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/modules/apply.ts](packages/cli/src/modules/apply.ts)
- [packages/cli/src/modules/cloud.ts](packages/cli/src/modules/cloud.ts)
- [packages/cli/src/modules/config-home.ts](packages/cli/src/modules/config-home.ts)
- [packages/cli/src/modules/onboard.ts](packages/cli/src/modules/onboard.ts)
- [packages/cli/src/modules/registry.ts](packages/cli/src/modules/registry.ts)
- [packages/cli/src/modules/status.ts](packages/cli/src/modules/status.ts)
- [packages/cli/tests/agent-shortcut.runtime.mjs](packages/cli/tests/agent-shortcut.runtime.mjs)
- [packages/cli/tests/agent-traffic.runtime.mjs](packages/cli/tests/agent-traffic.runtime.mjs)
- [packages/cli/tests/agent.runtime.mjs](packages/cli/tests/agent.runtime.mjs)
- [packages/cli/tests/capability-config.runtime.mjs](packages/cli/tests/capability-config.runtime.mjs)
- [packages/cli/tests/config-home.runtime.mjs](packages/cli/tests/config-home.runtime.mjs)
- [packages/cli/tests/hooks.runtime.mjs](packages/cli/tests/hooks.runtime.mjs)
- [packages/cli/tests/login-private.runtime.mjs](packages/cli/tests/login-private.runtime.mjs)
- [packages/cli/tests/login.runtime.mjs](packages/cli/tests/login.runtime.mjs)
- [packages/cli/tests/modules-apply.runtime.mjs](packages/cli/tests/modules-apply.runtime.mjs)
- [packages/cli/tests/native-enable.runtime.mjs](packages/cli/tests/native-enable.runtime.mjs)
- [packages/cli/tests/onboard-agent-door.runtime.mjs](packages/cli/tests/onboard-agent-door.runtime.mjs)
- [packages/cli/tests/onboard-interactive.runtime.mjs](packages/cli/tests/onboard-interactive.runtime.mjs)
- [packages/cli/tests/onboard-setup.runtime.mjs](packages/cli/tests/onboard-setup.runtime.mjs)
- [packages/cli/tests/opencode-wrap.runtime.mjs](packages/cli/tests/opencode-wrap.runtime.mjs)
- [packages/cli/tests/routing.runtime.mjs](packages/cli/tests/routing.runtime.mjs)
- [packages/cli/tests/setup-from-runner.runtime.mjs](packages/cli/tests/setup-from-runner.runtime.mjs)
- [packages/cli/tests/wrap-weekly-refresh.runtime.mjs](packages/cli/tests/wrap-weekly-refresh.runtime.mjs)
- [packages/cli/tests/wrap.runtime.mjs](packages/cli/tests/wrap.runtime.mjs)

</details>



The `@caveman-ai/cli` package is the central orchestration hub for the Caveman ecosystem. It provides the `caveman` (and `cave` alias) command-line interface for managing agent wrapping, structural compression, token analytics, module systems, and cross-platform binary distribution.

As a parent page, this document provides a high-level overview of the CLI subsystem. For deep technical details, implementation specifics, and edge-case behavior, refer to the child pages:
- **7.1** [Command Surface & Module System](#7.1) — index.ts command groups (`think`, `remember`, `execute`, `inspect`, `cloud`), modules/registry.ts module definitions (`output`, `input`, `waste-fixes`, `routing`, `scripts`, `browse`), `apply.ts` planning and wiring, `doctor`/`status`/`stop`.
- **7.2** [Wrapping & Native Enablement of Agents](#7.2) — `caveman wrap` for Claude, Codex, Qwen, Kilo, Opencode, Pi, and Hermes: environment and config injection, proxy-fetch, subscription recovery, provider logins, and onboarding flows.
- **7.3** [caveman learn — Token Sink Analysis](#7.3) — The learn subsystem: `learn-autopilot.ts`, `learn-trends`/`learn-tui`, `native-hook-fast`, consent-gated fixes, Cave Score, and savings reporting.
- **7.4** [Binary Distribution & Releases](#7.4) — `BINARY_RELEASE`/`BLOCKS_RELEASE` pins, `release.generated.mjs` launchers, signed checksums, `zig cc` cross-compilation, and container image release flows.

---

## 7.1 Command Surface & Module System

The CLI command router is anchored in `packages/cli/src/index.ts`, which parses command-line arguments and delegates execution to specialized modules [packages/cli/src/index.ts:1-169](). The module system (`packages/cli/src/modules/registry.ts`) defines functional capabilities such as `output`, `input`, `waste-fixes`, `routing`, `scripts`, and `browse` [packages/cli/src/index.ts:81-81](). 

Module state is managed globally and applied transactionally via `packages/cli/src/modules/apply.ts`, which computes change plans and wires capabilities into target AI coding agents without clobbering user configurations [packages/cli/src/modules/apply.ts:1-113]().

For detailed information on command groups, the module registry, capability configuration resolution, planning, and diagnostics (`doctor`, `status`, `stop`), see [Command Surface & Module System](#7.1).

**Sources:** [packages/cli/src/index.ts:1-169](), [packages/cli/src/modules/apply.ts:1-113](), [packages/cli/src/modules/registry.ts:1-85]()

---

## 7.2 Wrapping & Native Enablement of Agents

The `caveman wrap` command and agent enablement subcommands (`caveman enable <agent>`) intercept AI coding agent execution to route LLM requests through the local proxy or managed gateway [packages/cli/src/index.ts:126-140](). Agents are defined in the compiled profile registry (`PROFILES`) which dictates their injection strategy (`env`, `config-file`, or `config-env-content`) [packages/cli/src/index.ts:40-40](), [packages/cli/src/index.ts:118-118]().

**Diagram: Natural Language to Code Entity Space - Wrapping Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_CMD["User Types: caveman wrap claude"]
        CONFIG_CMD["User Types: caveman setup --yes"]
    end

    subgraph "CodeEntitySpace"
        INDEX["packages/cli/src/index.ts:main()"]
        PROFILES_REG["packages/cli/src/agents.generated.ts:PROFILES"]
        GATEWAY_RESOLVE["packages/cli/src/index.ts:gatewayURL()"]
        OVERLAY_BUILDER["packages/cli/src/index.ts:overlayBuilders"]
        SPAWN_EXEC["node:child_process:spawn()"]
    end

    CLI_CMD --> INDEX
    CONFIG_CMD --> INDEX
    INDEX --> PROFILES_REG
    INDEX --> GATEWAY_RESOLVE
    GATEWAY_RESOLVE --> OVERLAY_BUILDER
    OVERLAY_BUILDER --> SPAWN_EXEC
```
Sources: [packages/cli/src/index.ts:40-140](), [packages/cli/src/agents.generated.ts:1-50]()

For complete documentation on agent profiles (`claude`, `codex`, `qwen`, `kilo`, `opencode`, `pi`, `hermes`), environment injection, credential handling, and device authentication flows, see [Wrapping & Native Enablement of Agents](#7.2).

**Sources:** [packages/cli/src/index.ts:40-140](), [packages/cli/src/agents.generated.ts:1-50]()

---

## 7.3 caveman learn — Token Sink Analysis

The `caveman learn` subsystem audits agent session logs and proxy metrics to calculate token wastage, measure compression efficiency (the "Cave Score"), and suggest optimizations [packages/cli/src/index.ts:41-41](). Powered by `learn-autopilot.ts`, `learn-trends.ts`, and proxy store detectors, it provides consent-gated fixes for recurring token sinks [packages/cli/src/index.ts:41-74]().

For a full breakdown of the autopilot loop, terminal user interface (`learn-tui`), native fast hooks (`native-hook-fast`), and porcelain output metrics, see [caveman learn — Token Sink Analysis](#7.3).

**Sources:** [packages/cli/src/index.ts:41-74](), [packages/cli/src/learn-autopilot.ts:1-50]()

---

## 7.4 Binary Distribution & Releases

To keep `@caveman-ai/cli` lightweight as a pure Node.js package while leveraging high-performance engines, Caveman uses a "wedge installer" architecture. Binaries such as `caveman-proxy`, `caveman-engine`, and `caveman-mcp` are fetched on-demand, validated against signed Ed25519 checksums, and executed via native wrappers [packages/cli/src/index.ts:43-46]().

**Diagram: Natural Language to Code Entity Space - Wedge Binary Verification**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        INSTALL_TRIGGER["User Runs: caveman on --all or setup"]
        RELEASE_PROBE["Wedge Launcher Invocation"]
    end

    subgraph "CodeEntitySpace"
        BIN_GEN["packages/cli/src/binaries.generated.ts:BINARY_RELEASE"]
        PUB_KEY["packages/cli/src/binaries.generated.ts:BINARY_SIGNING_PUBKEY"]
        INDEX_FILE["packages/cli/src/modules/index-file.ts:ensureModuleBinaries()"]
        CRYPTO_VERIFY["node:crypto:verify()"]
        PORTABLE_SPAWN["packages/cli/src/portable-command.ts:portableInvocation()"]
    end

    INSTALL_TRIGGER --> INDEX_FILE
    RELEASE_PROBE --> INDEX_FILE
    BIN_GEN --> INDEX_FILE
    PUB_KEY --> CRYPTO_VERIFY
    INDEX_FILE --> CRYPTO_VERIFY
    CRYPTO_VERIFY -->|"Valid Signature"| PORTABLE_SPAWN
```
Sources: [packages/cli/src/index.ts:43-46](), [packages/cli/src/modules/index-file.ts:1-50](), [packages/cli/src/binaries.generated.ts:1-4]()

For details on `BINARY_RELEASE` version pins, `zig cc` cross-compilation pipelines, container images, and npm/PyPI distribution workflows, see [Binary Distribution & Releases](#7.4).

**Sources:** [packages/cli/src/index.ts:43-46](), [packages/cli/src/modules/index-file.ts:1-50](), [packages/cli/src/binaries.generated.ts:1-4]()

---

