<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 7 CLI and TUI · fetched 2026-11-13 -->

# CLI and TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/cli.zh-CN.md](docs/reference/cli.zh-CN.md)
- [packages/ai/src/credentials.ts](packages/ai/src/credentials.ts)
- [packages/ai/test/credentials.test.ts](packages/ai/test/credentials.test.ts)
- [packages/bridges/src/convert/import-session.ts](packages/bridges/src/convert/import-session.ts)
- [packages/bridges/test/convert/import-session.test.ts](packages/bridges/test/convert/import-session.test.ts)
- [packages/cli/launch/daemon-entry-failure.e2e.test.ts](packages/cli/launch/daemon-entry-failure.e2e.test.ts)
- [packages/cli/src/bin.ts](packages/cli/src/bin.ts)
- [packages/cli/src/boot/local.ts](packages/cli/src/boot/local.ts)

</details>



The `packages/cli` package provides the primary command-line interface (CLI) and terminal user interface (TUI) surface for Agnes Harness (AGH). It coordinates bootstrapping, local process supervision, daemon interactions, diagnostics, and interactive terminal sessions [packages/cli/src/bin.ts:1-43]().

For details on individual sub-topics, see:
- [Commands and Boot Path](#7.1) — `main()` routing, boot deps, ephemeral mode, serve/web launch, SEA binaries.
- [Doctor and Troubleshooting](#7.2) — `doctor` platform/profile, capability probing, safe error sanitization, troubleshooting guide.
- [Terminal UI (cli-tui)](#7.3) — TUI app, views, composer memory, usage panel, approval integration.

---

## 7.1 Commands and Boot Path

The CLI execution path begins at the executable binary entry point, which handles signal ladders, command-line argument parsing, and environment setup [packages/cli/src/bin.ts:1-43](). Depending on whether the user invokes a prompt, a control command, or a background service (`agh serve`), the bootloader initializes local configuration, profile registries, and host runtimes [packages/cli/src/boot/local.ts:151-166]().

Local boots assemble profiles and package loaders through `assembleLocalHost()` and `LocalBootDeps`, supporting standalone execution, single-file executable (SEA) packages, and ephemeral sandbox modes [packages/cli/src/boot/local.ts:65-166]().

For deep technical details, see [Commands and Boot Path](#7.1).

Sources: `packages/cli/src/bin.ts:1-43`, `packages/cli/src/boot/local.ts:65-166`

---

## 7.2 Doctor and Troubleshooting

The diagnostic subsystem (`agh doctor`) probes system capabilities, platform constraints, storage integrity, credential rules, and provider connectivity [docs/reference/cli.md:45-46](). It provides structured JSON outputs and safe error sanitization layers to ensure that sensitive tokens or environment details are never leaked through diagnostic logs or CLI error reports [packages/cli/src/bin.ts:45-122]().

For deep technical details, see [Doctor and Troubleshooting](#7.2).

Sources: `packages/cli/src/bin.ts:45-122`, `docs/reference/cli.md:45-46`

---

## 7.3 Terminal UI (cli-tui)

When executed in an interactive TTY environment without specific print flags, the CLI launches the Terminal UI via `runTui()` and `runOnboardingTui()` [packages/cli/src/bin.ts:38-39](). The TUI provides full conversation timeline rendering, composer memory, usage metrics panels, and interactive approval integrations for tool executions and resource operations.

For deep technical details, see [Terminal UI (cli-tui)](#7.3).

Sources: `packages/cli/src/bin.ts:38-42`

---

## System Architecture Diagrams

### CLI Execution and Boot Routing

The following diagram bridges natural language invocation spaces to the underlying code entities responsible for bootstrapping and routing CLI commands.

```mermaid
graph TD
  UserInvocation[""User CLI Invocation (agh serve / prompt / doctor)""] --> BinTs[""bin.ts (main / parseArgs)""]
  BinTs --> RouteCheck{"{"Command Kind"}"}
  
  RouteCheck -->|Local Boot| LocalBoot[""boot/local.ts (assembleLocalHost)""]
  RouteCheck -->|Interactive TUI| TuiMode[""modes/tui.ts (runTui)""]
  RouteCheck -->|Daemon Control| DaemonCtrl[""@agnes/daemon (runDaemonControl)""]
  
  LocalBoot --> HostAssembly[""@agnes/host (createHost)""]
  LocalBoot --> PackageWiring[""boot/local.ts (defaultPackages)""]

  subgraph CodeEntitySpace
    BinTs
    LocalBoot
    TuiMode
    DaemonCtrl
    HostAssembly
    PackageWiring
  end
```
Sources: `packages/cli/src/bin.ts:1-43`, `packages/cli/src/boot/local.ts:65-166`

### CLI Subsystem Component Mapping

This diagram illustrates how user-facing CLI requirements map directly to package architecture and internal error handling units.

```mermaid
graph TD
  CLIUser[""User Operations (Run / Doctor / Config)""] --> CLIArgs[""args.ts (parseArgs & resolveMode)""]
  CLIArgs --> CLIError[""errors.js (BootError / CommandError)""]
  CLIArgs --> CLIBin[""bin.ts (Safe Error Sanitization)""]
  
  CLIBin -->|Platform Diagnostics| DoctorSub[""doctor/ (Capability Probing)""]
  CLIBin -->|Interactive Shell| TUIApp[""cli-tui/ (Terminal UI & Composer)""]
  CLIBin -->|Resource Management| ResourceCli[""@agnes/resource-control-cli""]

  subgraph CodeEntitySpace
    CLIArgs
    CLIError
    CLIBin
    DoctorSub
    TUIApp
    ResourceCli
  end
```
Sources: `packages/cli/src/bin.ts:44-122`, `packages/cli/src/boot/local.ts:65-84`, `docs/reference/cli.md:1-69`

---

