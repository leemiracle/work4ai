# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/web/tests/scaffold.ts](apps/web/tests/scaffold.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/architecture.i18n.yaml](docs/architecture.i18n.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh.md](docs/architecture.zh.md)
- [docs/config-catalog.i18n.yaml](docs/config-catalog.i18n.yaml)
- [docs/config-catalog.md](docs/config-catalog.md)
- [docs/config-catalog.zh.md](docs/config-catalog.zh.md)
- [docs/event-producer-consumer.i18n.yaml](docs/event-producer-consumer.i18n.yaml)
- [docs/event-producer-consumer.md](docs/event-producer-consumer.md)
- [docs/event-producer-consumer.zh.md](docs/event-producer-consumer.zh.md)
- [docs/module-graph.i18n.yaml](docs/module-graph.i18n.yaml)
- [docs/module-graph.md](docs/module-graph.md)
- [docs/module-graph.zh.md](docs/module-graph.zh.md)
- [docs/subsystems/core.i18n.yaml](docs/subsystems/core.i18n.yaml)
- [docs/subsystems/core.md](docs/subsystems/core.md)
- [docs/subsystems/core.zh.md](docs/subsystems/core.zh.md)
- [packages/core/agent-loop/README.i18n.yaml](packages/core/agent-loop/README.i18n.yaml)
- [packages/core/agent-loop/README.md](packages/core/agent-loop/README.md)
- [packages/core/agent-loop/README.zh.md](packages/core/agent-loop/README.zh.md)
- [packages/core/agent-loop/src/agent.ts](packages/core/agent-loop/src/agent.ts)
- [packages/core/agent-loop/src/index.ts](packages/core/agent-loop/src/index.ts)
- [packages/core/agent-loop/tests/agent.spec.ts](packages/core/agent-loop/tests/agent.spec.ts)
- [packages/core/agent-loop/tests/cancel.spec.ts](packages/core/agent-loop/tests/cancel.spec.ts)
- [packages/core/agent-loop/tests/config-session-id.spec.ts](packages/core/agent-loop/tests/config-session-id.spec.ts)
- [packages/core/agent-loop/tests/contract-regressions.spec.ts](packages/core/agent-loop/tests/contract-regressions.spec.ts)
- [packages/core/agent-loop/tests/coverage-edges.spec.ts](packages/core/agent-loop/tests/coverage-edges.spec.ts)
- [packages/core/agent-loop/tests/interception.spec.ts](packages/core/agent-loop/tests/interception.spec.ts)
- [packages/core/agent-loop/tests/loop.spec.ts](packages/core/agent-loop/tests/loop.spec.ts)
- [packages/core/agent-loop/tests/resume.spec.ts](packages/core/agent-loop/tests/resume.spec.ts)
- [packages/core/agent-loop/tests/scope-lifecycle.spec.ts](packages/core/agent-loop/tests/scope-lifecycle.spec.ts)
- [packages/core/agent/README.i18n.yaml](packages/core/agent/README.i18n.yaml)
- [packages/core/agent/README.md](packages/core/agent/README.md)
- [packages/core/agent/README.zh.md](packages/core/agent/README.zh.md)
- [packages/core/agent/src/index.ts](packages/core/agent/src/index.ts)
- [packages/core/agent/src/types.ts](packages/core/agent/src/types.ts)
- [packages/core/agent/tests/agent.spec.ts](packages/core/agent/tests/agent.spec.ts)
- [packages/extensions/tool-cordis/src/api-catalog.ts](packages/extensions/tool-cordis/src/api-catalog.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/gen-cordis-catalog.ts](scripts/gen-cordis-catalog.ts)
- [scripts/type-equiv.manifest.json](scripts/type-equiv.manifest.json)
- [scripts/verify-package-readme-model-experience.ts](scripts/verify-package-readme-model-experience.ts)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.host.json](tsconfig.host.json)

</details>



DeepSeek Harness (`dsh`) is a modular, plugin-based agent harness designed to build, test, and deploy LLM-based agents across diverse execution environments [docs/architecture.md:1-12](). This page provides a high-level introduction to the architecture, monorepo layout, and navigation guide for the DeepSeek Harness codebase.

Sources: [docs/architecture.md:1-12]()

---

## Core Philosophy: Everything is a Plugin & Capability Seams

The cornerstone of DeepSeek Harness architecture is its **everything-is-a-plugin** design, realized through a vendored version of the `Cordis` framework [docs/architecture.md:7-12](). 

Every system component—model adapters, tool registries, session persistence stores, agent driving loops—is implemented as a Cordis plugin. This allows features to be introduced, replaced, or extended solely by layering plugins without any privileged core component [docs/architecture.md:7-12]().

Functionality is organized via the **capability seam** pattern, dividing roles as follows:
1. **Service Definition**: Abstract interface declarations for capabilities (e.g., `ctx.llm`, `ctx.tools`, `ctx.sessions`) [packages/extensions/tool-cordis/src/api-catalog.ts:83-146]().
2. **Service Provider**: Concrete implementations fulfilling those contracts [docs/architecture.md:55-66]().
3. **Consumers**: Features or tools consuming these capabilities [docs/architecture.md:55-66]().

Sources: [docs/architecture.md:7-66](), [packages/extensions/tool-cordis/src/api-catalog.ts:83-146]()

---

## System Architecture: Bridging Natural Language Space and Code Entities

DeepSeek Harness bridges the agent’s natural language operational space with concrete code entities implementing core functionality.

### Diagram 1: Natural Language Concepts to Code Entities (Agent Loop)

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        MH["ModelHistory"]
        TC["ToolCapabilities"]
        EFS["EnvironmentFileSystem"]
    end

    subgraph CodeEntitySpace
        RLA["agentLoop"]
        SEL["sessions"]
        TR["tools"]
        CS["CapabilitySeams"]
    end

    SEL -->|"deriveMessages()"| MH
    TR -->|"ToolSchemasAndExecLogic"| TC
    CS -->|"ServiceProviders"| EFS
    RLA -->|"DrivesAgentSteps"| SEL
    RLA -->|"ExecutesToolsVia"| TR
    TR -->|"Uses"| CS
```
Sources: [docs/architecture.md:55-66](), [packages/extensions/tool-cordis/src/api-catalog.ts:104-131]()

### Diagram 2: Natural Language Concepts to Code Entities (LLM & Execution)

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Prompt["PromptAndStreamingOutput"]
        ToolCall["ToolInvocationPayload"]
        TerminalOutput["TerminalAndSubprocessOutput"]
    end

    subgraph CodeEntitySpace
        LlmRuntime["ctx.llm"]
        ToolRuntime["ctx.tools"]
        SubprocessRuntime["SubprocessRuntime"]
    end

    Prompt -->|"StreamWaterfall"| LlmRuntime
    ToolCall -->|"PreExecutePost"| ToolRuntime
    TerminalOutput -->|"LocalSpawnAndJob"| SubprocessRuntime
```
Sources: [docs/architecture.md:65-66](), [packages/extensions/tool-cordis/src/api-catalog.ts:83-146]()

Sources: [docs/architecture.md:55-66](), [packages/extensions/tool-cordis/src/api-catalog.ts:83-146]()

---

## Monorepo Layout & Package Families

The repository is structured to group packages into meaningful capability families [docs/module-graph.md:4-7](). 

- `apps/` — Entry points including CLI, desktop, and web UI [docs/architecture.md:41-54]().
- `packages/` — Core logic organized by function (`core/`, `llm/`, `client/`, `fs/`, `session/`, etc.) [docs/module-graph.md:10-123]().
- `vendor/` — Vendored Cordis framework source [docs/architecture.md:23-28]().
- `native/`, `python/`, `scripts/`, `benchmarks/` — Support utilities and native addons [docs/architecture.md:41-48]().

### Diagram 3: High-Level Monorepo Structure and Dependency Flow

```mermaid
graph LR
    subgraph apps
        CLI["dsh_CLI"]
        Desktop["DesktopApp"]
        Web["WebApp"]
    end

    subgraph packages
        Core["Core_packages_core"]
        LLM["LLM_packages_llm"]
        Client["Client_packages_client"]
        FS_Shell["Environment_packages_fs"]
    end

    CLI --> Core
    Desktop --> Core
    Web --> Core

    LLM --> Core
    Client --> Core
    FS_Shell --> Core
```
Sources: [docs/module-graph.md:4-123](), [docs/architecture.md:41-54]()

For details on package layouts, grouping rules, and directory structures, see [Monorepo Structure & Package Families](#1.2).

Sources: [docs/module-graph.md:4-123](), [docs/architecture.md:41-54]()

---

## Getting Started & Development Setup

Developing or contributing to DeepSeek Harness requires a modern Node.js environment and `pnpm` workspace setup [pnpm-lock.yaml:1-6]().

For details on how to clone, install, run, and develop locally, including the `dsh` CLI, profile booting, TypeScript aggregates (host vs. client), and the quality gate system, see [Getting Started & Development Setup](#1.1).

Sources: [pnpm-lock.yaml:1-6](), [docs/architecture.md:31-40]()

---

## Wiki Navigation

- **[Getting Started & Development Setup](#1.1)** — Setup, CLI usage, TypeScript aggregates, and quality gates.
- **[Monorepo Structure & Package Families](#1.2)** — Directory layout, package grouping, and rules.
- **[Core Architecture](#2)** — Cordis plugin framework, plugin composition, capability seams, and event system.
- **[Agent System](#3)** — Agent lifecycle, tools, session persistence, subagent orchestration, and LLM adapters.
- **[Execution Environment](#4)** — Filesystem, shell, sandboxing, native platform binaries.
- **[API Layer & Host-Client Bridge](#5)** — Host-server JSON-RPC, Typert RPC generation, client runtime.
- **[Web UI](#6)** — Browser-side plugin UI composition and views.
- **[Extensions & Integrations](#7)** — Optional packages including ACP protocol, Python SDK, skill systems.
- **[Testing & Quality Infrastructure](#8)** — Testing strategies, CI/CD, benchmarks.
- **[Documentation & Internationalization](#9)** — Docs, bilingual verification, VitePress site.
- **[Glossary](#10)** — Definitions of terms and jargon for onboarding.

Sources: [docs/architecture.md:1-74]()

---

# Page: Getting Started & Development Setup

# Getting Started & Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-09-09-consumer-owned-startup-strictness.i18n.yaml](.agents/notes/implemented/architecture/2026-09-09-consumer-owned-startup-strictness.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-09-consumer-owned-startup-strictness.md](.agents/notes/implemented/architecture/2026-09-09-consumer-owned-startup-strictness.md)
- [.agents/notes/implemented/architecture/2026-09-09-consumer-owned-startup-strictness.zh.md](.agents/notes/implemented/architecture/2026-09-09-consumer-owned-startup-strictness.zh.md)
- [.agents/notes/implemented/architecture/2026-09-09-profile-resolution-generations.i18n.yaml](.agents/notes/implemented/architecture/2026-09-09-profile-resolution-generations.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-09-profile-resolution-generations.md](.agents/notes/implemented/architecture/2026-09-09-profile-resolution-generations.md)
- [.agents/notes/implemented/architecture/2026-09-09-profile-resolution-generations.zh.md](.agents/notes/implemented/architecture/2026-09-09-profile-resolution-generations.zh.md)
- [.agents/notes/implemented/architecture/2026-09-19-profile-resolution-lookup-order.i18n.yaml](.agents/notes/implemented/architecture/2026-09-19-profile-resolution-lookup-order.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-19-profile-resolution-lookup-order.md](.agents/notes/implemented/architecture/2026-09-19-profile-resolution-lookup-order.md)
- [.agents/notes/implemented/architecture/2026-09-19-profile-resolution-lookup-order.zh.md](.agents/notes/implemented/architecture/2026-09-19-profile-resolution-lookup-order.zh.md)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md)
- [.github/workflows/build-exe-for-python-sdk.yml](.github/workflows/build-exe-for-python-sdk.yml)
- [.github/workflows/ci-master.yml](.github/workflows/ci-master.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [AGENTS.md](AGENTS.md)
- [apps/cli/README.i18n.yaml](apps/cli/README.i18n.yaml)
- [apps/cli/README.md](apps/cli/README.md)
- [apps/cli/README.zh.md](apps/cli/README.zh.md)
- [apps/cli/reference/README.i18n.yaml](apps/cli/reference/README.i18n.yaml)
- [apps/cli/reference/README.md](apps/cli/reference/README.md)
- [apps/cli/reference/README.zh.md](apps/cli/reference/README.zh.md)
- [apps/cli/src/args.ts](apps/cli/src/args.ts)
- [apps/cli/src/bin.ts](apps/cli/src/bin.ts)
- [apps/cli/src/profile-boot.ts](apps/cli/src/profile-boot.ts)
- [apps/cli/tests/args.spec.ts](apps/cli/tests/args.spec.ts)
- [apps/cli/tests/built-bin.e2e.ts](apps/cli/tests/built-bin.e2e.ts)
- [apps/cli/tests/profiles/headless/tests/profile-resolution.ts](apps/cli/tests/profiles/headless/tests/profile-resolution.ts)
- [apps/cli/tests/profiles/web/tests/web-best-effort-startup.expected.e2e.ts](apps/cli/tests/profiles/web/tests/web-best-effort-startup.expected.e2e.ts)
- [apps/cli/tests/profiles/web/tests/web-failure-matrix.expected.e2e.ts](apps/cli/tests/profiles/web/tests/web-failure-matrix.expected.e2e.ts)
- [apps/cli/tests/web-agent-presets.e2e.ts](apps/cli/tests/web-agent-presets.e2e.ts)
- [apps/web/tests/shipped-composition.e2e.ts](apps/web/tests/shipped-composition.e2e.ts)
- [docs/development.i18n.yaml](docs/development.i18n.yaml)
- [docs/development.md](docs/development.md)
- [docs/development.zh.md](docs/development.zh.md)
- [docs/user/develop/basic/publish.i18n.yaml](docs/user/develop/basic/publish.i18n.yaml)
- [docs/user/develop/basic/publish.md](docs/user/develop/basic/publish.md)
- [docs/user/develop/basic/publish.zh.md](docs/user/develop/basic/publish.zh.md)
- [package.json](package.json)
- [packages/README.i18n.yaml](packages/README.i18n.yaml)
- [packages/README.md](packages/README.md)
- [packages/README.zh.md](packages/README.zh.md)
- [packages/boot/app-boot/README.i18n.yaml](packages/boot/app-boot/README.i18n.yaml)
- [packages/boot/app-boot/README.md](packages/boot/app-boot/README.md)
- [packages/boot/app-boot/README.zh.md](packages/boot/app-boot/README.zh.md)
- [packages/boot/app-boot/src/index.ts](packages/boot/app-boot/src/index.ts)
- [packages/boot/app-boot/src/profile-resolution/legacy-links.ts](packages/boot/app-boot/src/profile-resolution/legacy-links.ts)
- [packages/boot/app-boot/src/profile-resolution/resolver.ts](packages/boot/app-boot/src/profile-resolution/resolver.ts)
- [packages/boot/app-boot/src/profile-resolution/service.ts](packages/boot/app-boot/src/profile-resolution/service.ts)
- [packages/boot/app-boot/src/profile-resolution/worker-bootstrap.ts](packages/boot/app-boot/src/profile-resolution/worker-bootstrap.ts)
- [packages/boot/app-boot/src/profile.ts](packages/boot/app-boot/src/profile.ts)
- [packages/boot/app-boot/tests/app-boot.spec.ts](packages/boot/app-boot/tests/app-boot.spec.ts)
- [packages/boot/app-boot/tests/profile-resolution-service.spec.ts](packages/boot/app-boot/tests/profile-resolution-service.spec.ts)
- [packages/boot/app-boot/tests/profile-resolution-worker-bootstrap.spec.ts](packages/boot/app-boot/tests/profile-resolution-worker-bootstrap.spec.ts)
- [packages/boot/app-boot/tests/profile-resolution.spec.ts](packages/boot/app-boot/tests/profile-resolution.spec.ts)
- [packages/boot/app-boot/tests/profile.spec.ts](packages/boot/app-boot/tests/profile.spec.ts)
- [packages/boot/app-boot/tests/user-patches.spec.ts](packages/boot/app-boot/tests/user-patches.spec.ts)
- [packages/subagent/subagent-claude-code/package.json](packages/subagent/subagent-claude-code/package.json)
- [packages/subagent/subagent-codex/package.json](packages/subagent/subagent-codex/package.json)
- [scripts/build.spec.ts](scripts/build.spec.ts)
- [scripts/build.ts](scripts/build.ts)
- [scripts/ci-compatible-selfhosted.spec.ts](scripts/ci-compatible-selfhosted.spec.ts)
- [scripts/ci-verified-download.sh](scripts/ci-verified-download.sh)
- [scripts/ci-verified-download.spec.ts](scripts/ci-verified-download.spec.ts)
- [scripts/ci-workflow.spec.ts](scripts/ci-workflow.spec.ts)
- [scripts/compile-referenced-projects.ts](scripts/compile-referenced-projects.ts)
- [scripts/install-lefthook.mjs](scripts/install-lefthook.mjs)
- [scripts/install-lefthook.spec.ts](scripts/install-lefthook.spec.ts)
- [scripts/prepare-ci-bubblewrap.sh](scripts/prepare-ci-bubblewrap.sh)
- [scripts/run-gates.spec.ts](scripts/run-gates.spec.ts)
- [scripts/run-gates.ts](scripts/run-gates.ts)
- [scripts/wine-windows-gates.sh](scripts/wine-windows-gates.sh)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page provides the technical foundation for setting up, building, and developing DeepSeek Harness (`dsh`) locally. It covers monorepo prerequisites, pnpm workspace layout rules, the `dsh` CLI and profile booting system (`apps/cli/src/profile-boot.ts`) [apps/cli/src/profile-boot.ts:1-1] and `@deepseek-ai/dsh-app-boot` [packages/boot/app-boot/src/index.ts:1-1], the isolated Host vs. Client TypeScript aggregate architecture (`tsconfig.host.json` and `tsconfig.client.json`) [docs/development.md:57-65], and the bounded quality gate runner (`scripts/run-gates.ts`) [scripts/run-gates.ts:1-11].

---

## 1. Environment Prerequisites

The repository enforces strict runtime engine floors and workspace configuration rules to manage its plugin-based Cordis architecture and native binaries.

- **Node.js**: Requires Node.js `>=24.9.0` [package.json:8-10], [docs/development.md:11]. Continuous integration workflows validate compatibility across Node versions 24 and 26 [scripts/ci-workflow.spec.ts:38-41].
- **pnpm**: Version `11.28.5` is pinned via package management metadata [package.json:7]. If `pnpm --version` does not resolve directly, enable Corepack using `corepack enable` [docs/development.md:13].
- **Git**: Version 2.26 or newer is required to support worktree-specific configuration extensions [docs/development.md:14].
- **API Key**: A `DEEPSEEK_API_KEY` stored in a root `.env` file is required for live model integration tests, headless demos, and end-to-end scenarios [docs/development.md:15].

Sources: `[package.json:7-10]`, `[docs/development.md:9-16]`, `[scripts/ci-workflow.spec.ts:38-41]()`

---

## 2. Installation & Monorepo Workspace Layout

To clone the repository and install workspace dependencies:

```bash
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
pnpm install
```

### Workspace Structure

- The root `package.json` defines workspaces across `vendor/*`, `packages/*/*`, `native/system`, `native/system/packages/*`, `apps/*`, and `website` [package.json:11-18].
- `pnpm install` triggers repository setup scripts that configure worktree-local Lefthook hooks through `scripts/install-lefthook.mjs` [docs/development.md:32-35].
- A custom translation-pairing Git merge driver is registered for `.i18n.yaml` sidecar files to maintain synchronization between bilingual documentation pairs [docs/development.i18n.yaml:1-5].

If hooks are missing because dependencies were restored from cache or `postinstall` was skipped, install them manually:

```bash
node scripts/install-lefthook.mjs
```

Sources: `[package.json:11-18]`, `[docs/development.md:25-44]`, `[docs/development.i18n.yaml:1-5]()`

---

## Diagram: Natural Language Space to Code Entity Space (Setup & Boot)

The following diagram bridges natural language concepts of CLI invocation, profile booting, and quality gate execution to their concrete code entities in the repository.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["dsh CLI Command"]
        Boot["Profile Bootstrapper"]
        Gates["Quality Gate Runner"]
    end

    subgraph "CodeEntitySpace"
        Bin["apps/cli/src/bin.ts"]
        Args["apps/cli/src/args.ts"]
        ProfileBoot["apps/cli/src/profile-boot.ts"]
        AppBoot["packages/boot/app-boot/src/index.ts"]
        RunGates["scripts/run-gates.ts"]
        GateSpec["scripts/run-gates.spec.ts"]
    end

    CLI --> Bin
    CLI --> Args
    Boot --> ProfileBoot
    Boot --> AppBoot
    Gates --> RunGates
    Gates --> GateSpec
```

Sources: `[apps/cli/src/bin.ts:1-1]`, `[apps/cli/src/args.ts:1-1]`, `[apps/cli/src/profile-boot.ts:1-1]`, `[packages/boot/app-boot/src/index.ts:1-1]`, `[scripts/run-gates.ts:1-10]()`

---

## 3. The dsh CLI & Profile Booting System

The primary command-line interface entry point is defined in `apps/cli/src/bin.ts`, with argument parsing handled by `apps/cli/src/args.ts` and runtime profile loading coordinated through `apps/cli/src/profile-boot.ts` and `@deepseek-ai/dsh-app-boot` (`packages/boot/app-boot/src/index.ts`) [packages/boot/app-boot/src/index.ts:1-1].

### Profile Booting Implementation

The app-boot loader is responsible for:
- Resolving configuration layers, environment variables, and user patch files (`cordis.patch.yml`).
- Assembling ordered bundles and dependency graphs.
- Bootstrapping the Cordis service container and context tree.

| Command                                   | Purpose                                                        |
|-------------------------------------------|----------------------------------------------------------------|
| `pnpm dsh web`                            | Launches the Web UI server and client runtime [packages/boot/app-boot/README.zh.md:12-50]. |
| `pnpm dsh --profile headless "<task>"`    | Runs a single task headlessly and exits [AGENTS.md:103]. |
| `pnpm run demo:ptc -- "<task>"`            | Runs plaintext chat (PTC) headless demo [AGENTS.md:104]. |

Sources: `[AGENTS.md:101-105]`, `[packages/boot/app-boot/src/index.ts:1-1]`, `[packages/boot/app-boot/README.zh.md:12-50]()`

---

## Diagram: Natural Language Space to Code Entity Space (TypeScript & Build Aggregates)

This diagram maps the conceptual Host and Client compilation domains to their respective solution files, aggregate configurations, and builder scripts.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Solution["Solution Root"]
        HostAgg["Host Aggregate"]
        ClientAgg["Client Aggregate"]
        Compiler["Build Pipeline"]
    end

    subgraph "CodeEntitySpace"
        RootConfig["tsconfig.json"]
        BaseConfig["tsconfig.base.json"]
        HostConfig["tsconfig.host.json"]
        ClientConfig["tsconfig.client.json"]
        BuildScript["scripts/build.ts"]
        CompileScript["scripts/compile-referenced-projects.ts"]
    end

    Solution --> RootConfig
    Solution --> BaseConfig
    HostAgg --> HostConfig
    ClientAgg --> ClientConfig
    Compiler --> BuildScript
    Compiler --> CompileScript
```

Sources: `[tsconfig.json:1-1]`, `[docs/development.md:57-73]`, `[scripts/build.ts:1-1]()`

---

## 4. TypeScript Aggregates: Host vs. Client Build System & Split Packages

Because both Host (Node.js) and Client (Browser) codebases declaration-merge the Cordis `Context` interface under identical keys with different service definitions, combining them into a single `ts.Program` causes type collisions. DeepSeek Harness maintains two isolated TypeScript aggregates [docs/development.md:57-73]:

- **Host Aggregate (`tsconfig.host.json`)**: Covers Node.js runtime code, agent logic, tool execution, and server-side API remotes [docs/development.md:64].
- **Client Aggregate (`tsconfig.client.json`)**: Covers browser UI components, client runtime, and remote stubs [docs/development.md:65].
- **Shared Facade (`tsconfig.base.json`)**: Contains shared compiler options and paths mapping without an `include` field, serving as the resolution target for Vite and Vitest [docs/development.md:66].

### Split Packages

Seven packages are referenced by both aggregates with separate Host and Client entry points: `api/remotes`, `api/gateway`, `api/session-controller`, `api/workspace-controller`, `client/connection`, `session-query/session-log-export`, and `experimental/liveshare-protocol` [docs/development.md:76-82]. These split packages ensure that node-specific runtime utilities (such as archive serialization) do not leak into the browser bundle while maintaining end-to-end type safety.

### Build Pipeline & Data Flow

```mermaid
flowchart TD
    subgraph "HostAggregate"
        H_SRC["packages/*/*/src/**/*.ts"]
        H_TSC["tsc -b tsconfig.host.json"]
        H_LIB["Host lib/types + js"]
        H_TSDOWN["tsdown --env.DSH_BUILD_FACE host"]
        TYPERT["Typert RPC Graph Generator"]
        REMOTE_DECL["packages/api/remotes/src/index.ts"]
    end

    subgraph "ClientAggregate"
        C_SRC["packages/client/*/src/**/*.tsx"]
        C_TSC["tsc -b tsconfig.client.json"]
        C_LIB["Client lib/types + js"]
        C_TSDOWN["tsdown --env.DSH_BUILD_FACE client"]
        WEB_BUNDLE["apps/web/dist"]
    end

    H_SRC --> H_TSC --> H_LIB --> H_TSDOWN --> TYPERT
    TYPERT --> REMOTE_DECL
    REMOTE_DECL --> C_TSC
    C_SRC --> C_TSC --> C_LIB --> C_TSDOWN --> WEB_BUNDLE
```

Sources: `[package.json:23-28]`, `[docs/development.md:57-96]()`

---

## 5. Quality Gate System & Execution Runner

Quality gates, static analysis, unit tests, and coverage checks are orchestrated by `scripts/run-gates.ts` and validated via bounded worker scheduling [scripts/run-gates.ts:1-11].

### Gate Modes and Concurrency

- **Modes**: Named aggregates such as `ci-primary`, `ci-static`, `ci-coverage`, `ci-unit`, `ci-snapshot`, and `check-all` control which test and static verification suites execute [scripts/run-gates.ts:19-38].
- **Concurrency**: Default worker allocations are computed based on available system CPUs or overridden via `DSH_GATE_CONCURRENCY` [scripts/run-gates.ts:130-144].
- **Fail Fast**: Enabled via `DSH_GATE_FAIL_FAST=1` to abort remaining gates upon the first blocking failure [scripts/run-gates.ts:130-144].

### Diagram: Quality Gate Execution Flow

```mermaid
flowchart LR
    subgraph "GateRunner"
        M["main()"]
        P["parseMode()"]
        C["defaultConcurrency()"]
        S["runAggregate()"]
    end

    subgraph "Modes"
        STATIC["ci-static"]
        COV["ci-coverage"]
        SNAP["ci-snapshot"]
    end

    subgraph "Impl"
        OXLINT["tsx scripts/run-oxlint.ts"]
        VITEST_COV["vitest run --coverage"]
        VITEST_SNAP["vitest run --config vitest.snapshot.config.ts"]
    end

    M --> P --> C --> S
    S --> STATIC --> OXLINT
    S --> COV --> VITEST_COV
    S --> SNAP --> VITEST_SNAP
```

Sources: `[scripts/run-gates.ts:1-177]`, `[scripts/run-gates.spec.ts:1-10]()`

---

## 6. Local Development Workflow & Best Practices

- **Typecheck Verification**: Run `pnpm run typecheck` to validate the complete Host aggregate and client contracts [package.json:54-55].
- **Test Coverage**: Run `pnpm run test:coverage` to execute Vitest suites under the per-file 100% coverage requirement [package.json:62].
- **Bilingual Documentation Sync**: After updating `.i18n.yaml` translation files, synchronize pairs using:
  ```bash
  pnpm run verify-translation-pairing --write <target>
  ```
- **Cleanup**: To safely purge build artifacts and workspace residue, run `pnpm run clean` [package.json:52], [AGENTS.md:85].

Sources: `[package.json:52-62]`, `[AGENTS.md:83-105]`, `[docs/development.md:1-76]()`

---

# Page: Monorepo Structure & Package Families

# Monorepo Structure & Package Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-10-05-official-on-demand-bundles.i18n.yaml](.agents/notes/implemented/architecture/2026-10-05-official-on-demand-bundles.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-10-05-official-on-demand-bundles.md](.agents/notes/implemented/architecture/2026-10-05-official-on-demand-bundles.md)
- [.agents/notes/implemented/architecture/2026-10-05-official-on-demand-bundles.zh.md](.agents/notes/implemented/architecture/2026-10-05-official-on-demand-bundles.zh.md)
- [.agents/notes/implemented/architecture/2026-10-06-web-desktop-plugin-identity-compatibility.i18n.yaml](.agents/notes/implemented/architecture/2026-10-06-web-desktop-plugin-identity-compatibility.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-10-06-web-desktop-plugin-identity-compatibility.md](.agents/notes/implemented/architecture/2026-10-06-web-desktop-plugin-identity-compatibility.md)
- [.agents/notes/implemented/architecture/2026-10-06-web-desktop-plugin-identity-compatibility.zh.md](.agents/notes/implemented/architecture/2026-10-06-web-desktop-plugin-identity-compatibility.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.md](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.md)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.zh.md](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.zh.md)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.i18n.yaml](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.zh.md](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.zh.md)
- [.agents/notes/implemented/process/2026-08-26-published-dependency-faces.i18n.yaml](.agents/notes/implemented/process/2026-08-26-published-dependency-faces.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-26-published-dependency-faces.md](.agents/notes/implemented/process/2026-08-26-published-dependency-faces.md)
- [.agents/notes/implemented/process/2026-08-26-published-dependency-faces.zh.md](.agents/notes/implemented/process/2026-08-26-published-dependency-faces.zh.md)
- [.agents/notes/implemented/process/2026-09-28-dual-release-install-layout-work-budget.i18n.yaml](.agents/notes/implemented/process/2026-09-28-dual-release-install-layout-work-budget.i18n.yaml)
- [.agents/notes/implemented/process/2026-09-28-dual-release-install-layout-work-budget.md](.agents/notes/implemented/process/2026-09-28-dual-release-install-layout-work-budget.md)
- [.agents/notes/implemented/process/2026-09-28-dual-release-install-layout-work-budget.zh.md](.agents/notes/implemented/process/2026-09-28-dual-release-install-layout-work-budget.zh.md)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/release-vendor-publish.yml](.github/workflows/release-vendor-publish.yml)
- [.github/workflows/release-vendor.yml](.github/workflows/release-vendor.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/desktop/scripts/desktop-file-settings.mjs](apps/desktop/scripts/desktop-file-settings.mjs)
- [apps/web/tests/scaffold.ts](apps/web/tests/scaffold.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/config-catalog.i18n.yaml](docs/config-catalog.i18n.yaml)
- [docs/config-catalog.md](docs/config-catalog.md)
- [docs/config-catalog.zh.md](docs/config-catalog.zh.md)
- [docs/event-producer-consumer.i18n.yaml](docs/event-producer-consumer.i18n.yaml)
- [docs/event-producer-consumer.md](docs/event-producer-consumer.md)
- [docs/event-producer-consumer.zh.md](docs/event-producer-consumer.zh.md)
- [docs/module-graph.i18n.yaml](docs/module-graph.i18n.yaml)
- [docs/module-graph.md](docs/module-graph.md)
- [docs/module-graph.zh.md](docs/module-graph.zh.md)
- [docs/upgrade-guide/v0.2.1-alpha.1/native-subagent-bundle-tools/guide.i18n.yaml](docs/upgrade-guide/v0.2.1-alpha.1/native-subagent-bundle-tools/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.1-alpha.1/native-subagent-bundle-tools/guide.md](docs/upgrade-guide/v0.2.1-alpha.1/native-subagent-bundle-tools/guide.md)
- [docs/upgrade-guide/v0.2.1-alpha.1/native-subagent-bundle-tools/guide.zh.md](docs/upgrade-guide/v0.2.1-alpha.1/native-subagent-bundle-tools/guide.zh.md)
- [packages/client/AGENTS.md](packages/client/AGENTS.md)
- [packages/experimental/AGENTS.md](packages/experimental/AGENTS.md)
- [packages/experimental/README.i18n.yaml](packages/experimental/README.i18n.yaml)
- [packages/experimental/README.md](packages/experimental/README.md)
- [packages/experimental/README.zh.md](packages/experimental/README.zh.md)
- [packages/experimental/cua/package.json](packages/experimental/cua/package.json)
- [packages/experimental/cua/src/native-client.ts](packages/experimental/cua/src/native-client.ts)
- [packages/experimental/cua/tests/fixtures/exports.mjs](packages/experimental/cua/tests/fixtures/exports.mjs)
- [packages/experimental/cua/tests/native-client.spec.ts](packages/experimental/cua/tests/native-client.spec.ts)
- [packages/experimental/cua/tsconfig.host.json](packages/experimental/cua/tsconfig.host.json)
- [packages/experimental/cua/tsconfig.json](packages/experimental/cua/tsconfig.json)
- [packages/experimental/cua/tsdown.config.ts](packages/experimental/cua/tsdown.config.ts)
- [packages/experimental/deepseek-chat-import/package.json](packages/experimental/deepseek-chat-import/package.json)
- [packages/experimental/deepseek-chat-import/src/conversation.ts](packages/experimental/deepseek-chat-import/src/conversation.ts)
- [packages/experimental/deepseek-chat-import/src/importer.ts](packages/experimental/deepseek-chat-import/src/importer.ts)
- [packages/extensions/tool-cordis/src/api-catalog.ts](packages/extensions/tool-cordis/src/api-catalog.ts)
- [packages/fs/fs-patch/package.json](packages/fs/fs-patch/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/benchmark-next-package-dependency.spec.ts](scripts/benchmark-next-package-dependency.spec.ts)
- [scripts/benchmark-next-package-dependency.ts](scripts/benchmark-next-package-dependency.ts)
- [scripts/benchmark-npm-resolution.spec.ts](scripts/benchmark-npm-resolution.spec.ts)
- [scripts/benchmark-npm-resolution.ts](scripts/benchmark-npm-resolution.ts)
- [scripts/check-workspace-constraints.spec.ts](scripts/check-workspace-constraints.spec.ts)
- [scripts/check-workspace-constraints.ts](scripts/check-workspace-constraints.ts)
- [scripts/cua-helper/build-inputs.spec.ts](scripts/cua-helper/build-inputs.spec.ts)
- [scripts/cua-helper/build-inputs.ts](scripts/cua-helper/build-inputs.ts)
- [scripts/cua-helper/package.ts](scripts/cua-helper/package.ts)
- [scripts/cua-helper/payload.spec.ts](scripts/cua-helper/payload.spec.ts)
- [scripts/cua-helper/payload.ts](scripts/cua-helper/payload.ts)
- [scripts/cua-helper/select-artifact.spec.ts](scripts/cua-helper/select-artifact.spec.ts)
- [scripts/cua-helper/select-artifact.ts](scripts/cua-helper/select-artifact.ts)
- [scripts/cua-helper/stage.ts](scripts/cua-helper/stage.ts)
- [scripts/cua-helper/verify-tarball.ts](scripts/cua-helper/verify-tarball.ts)
- [scripts/gen-cordis-catalog.ts](scripts/gen-cordis-catalog.ts)
- [scripts/npm-platform.ts](scripts/npm-platform.ts)
- [scripts/package-dependency-policy.ts](scripts/package-dependency-policy.ts)
- [scripts/release/bump.ts](scripts/release/bump.ts)
- [scripts/release/families.spec.ts](scripts/release/families.spec.ts)
- [scripts/release/families.ts](scripts/release/families.ts)
- [scripts/release/pack.ts](scripts/release/pack.ts)
- [scripts/release/process.ts](scripts/release/process.ts)
- [scripts/release/publish.spec.ts](scripts/release/publish.spec.ts)
- [scripts/release/publish.ts](scripts/release/publish.ts)
- [scripts/release/tarball.ts](scripts/release/tarball.ts)
- [scripts/release/verify-packed-install.spec.ts](scripts/release/verify-packed-install.spec.ts)
- [scripts/release/verify-packed-install.ts](scripts/release/verify-packed-install.ts)
- [scripts/release/verify.ts](scripts/release/verify.ts)
- [scripts/tests/ci-release-selfhosted.spec.ts](scripts/tests/ci-release-selfhosted.spec.ts)
- [scripts/type-equiv.manifest.json](scripts/type-equiv.manifest.json)
- [scripts/verify-client-packages.spec.ts](scripts/verify-client-packages.spec.ts)
- [scripts/verify-client-packages.ts](scripts/verify-client-packages.ts)
- [scripts/verify-npm-install-layout.spec.ts](scripts/verify-npm-install-layout.spec.ts)
- [scripts/verify-npm-install-layout.ts](scripts/verify-npm-install-layout.ts)
- [scripts/verify-package-dependencies.spec.ts](scripts/verify-package-dependencies.spec.ts)
- [scripts/verify-package-dependencies.ts](scripts/verify-package-dependencies.ts)
- [scripts/verify-package-readme-model-experience.ts](scripts/verify-package-readme-model-experience.ts)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.host.json](tsconfig.host.json)

</details>



## Purpose and Scope

This page details the DeepSeek Harness (`dsh`) monorepo layout, describing the directory structure (`apps/`, `packages/`, `vendor/`, `examples/`, `native/`, `python/`, `scripts/`), package grouping into capability families, workspace invariant checks, dependency protocols, and publication sequences [pnpm-workspace.yaml:1-16](), [scripts/check-workspace-constraints.ts:33-41](), [THIRD_PARTY_NOTICES.md:12-27](). It governs how the core product, extensions, native components, and tooling coexist in a unified workspace.

Sources: [pnpm-workspace.yaml:1-16](), [scripts/check-workspace-constraints.ts:33-41](), [THIRD_PARTY_NOTICES.md:12-27]()

---

## Directory Layout & Workspaces

The monorepo is organized as a `pnpm` workspace defined across multiple directory trees. Workspace discovery walks configured globs in `scripts/check-workspace-constraints.ts` to validate manifest invariants [pnpm-workspace.yaml:1-16](), [scripts/check-workspace-constraints.ts:33-41](), [scripts/check-workspace-constraints.ts:133-160]().

| Directory | Role / Scope | Notable Contents |
|---|---|---|
| `apps/` | Deployable applications and runtime shells | CLI launcher (`apps/cli`), Electron desktop shell (`apps/desktop`), SPA Web UI (`apps/web`) [scripts/check-workspace-constraints.ts:40]() |
| `packages/` | Main functional npm packages organized by domain | Core logic, agent system, LLM integration, UI components, API, sandboxing, and experimental modules [scripts/check-workspace-constraints.ts:37]() |
| `vendor/` | Source-vendored and locally patched upstream dependencies | Cordis framework (`@deepseek-ai/cordis`, `@deepseek-ai/cosmokit`, etc.) forked in place [THIRD_PARTY_NOTICES.md:12-27](), [scripts/check-workspace-constraints.ts:36](), [scripts/check-workspace-constraints.ts:42-52]() |
| `examples/` | Standalone example applications and demonstration setups | Integration examples, custom adapters, and SDK usage references |
| `native/` | Platform-specific system integration layers | Node native addons, prebuild packages, and sandbox confinement binaries [scripts/check-workspace-constraints.ts:38-39](), [scripts/check-workspace-constraints.ts:53-63]() |
| `python/` | Python SDK and standalone runtime distribution | Python SDK (`deepseek-harness-sdk`) and executable build scaffolding [pnpm-workspace.yaml:13-15]() |
| `scripts/` | Developer tooling, release pipelines, and CI/CD helpers | Workspace constraint checks, release pack/publish scripts, and dependency verification tools [scripts/check-workspace-constraints.ts:1-6]() |

### Monorepo Entity Mapping: Natural Language to Code Space

This diagram links major functional domains in informal terms to precise code entities and build configuration entrypoints.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Core["Core Agent Service & Loop"]
    NL_LLM["LLM Model Adapters"]
    NL_Typert["Typert RPC & API Gateway"]
    NL_Native["Native System & Sandbox"]
  end

  subgraph "CodeEntitySpace"
    CE_Core["packages/core/agent-loop/src/index.ts"]
    CE_LLM["packages/llm/llm/src/index.ts"]
    CE_Typert["packages/api/gateway/src/index.ts"]
    CE_Native["native/system/src/main.c"]
  end

  subgraph "ArtifactSpace"
    AR_Agent["AgentService & ReactLoopAgent"]
    AR_Llm["LlmRuntime & ctx.llm"]
    AR_Api["api/remotes generated contracts"]
    AR_Bin["landlock-run (native binary)"]
  end

  NL_Core --> CE_Core
  CE_Core --> AR_Agent

  NL_LLM --> CE_LLM
  CE_LLM --> AR_Llm

  NL_Typert --> CE_Typert
  CE_Typert --> AR_Api

  NL_Native --> CE_Native
  CE_Native --> AR_Bin
```
Sources: [scripts/check-workspace-constraints.ts:33-63](), [THIRD_PARTY_NOTICES.md:12-27]()

---

## Package Families & Capability Groups

Packages within `packages/` and `vendor/` are grouped into capability families. Workspace integrity relies on clear separation between core domains, vendor foundations, and native binaries.

### 1. Core Spine & Agent Loop (`packages/core/`)
- **`dsh-core` / `dsh-agent`**: Core domain logic for agent services, session integration, and prompt compilation spine [docs/module-graph.md:48]().
- **`dsh-agent-loop`**: Implements stateful agent logic managing turn/step lifecycles and inbox execution [docs/module-graph.md:50]().
- **`dsh-tools`**: Central tool registry managing execution pipelines [docs/module-graph.md:57]().

### 2. LLM & Inference Adapters (`packages/llm/`)
- **`dsh-llm`**: Declares the `LlmRuntime` service interface abstracting streaming LLM providers [docs/module-graph.md:38]().
- **`dsh-llm-deepseek`**, **`dsh-llm-pi-ai`**: Concrete adapters implementing LLM runtimes [docs/module-graph.md:39](), [docs/module-graph.md:42](), [THIRD_PARTY_NOTICES.md:41-42]().

### 3. Execution Environments & Sandboxing (`packages/fs/`, `packages/sandbox/`)
- **`dsh-fs` / `dsh-fs-local`**: Filesystem service definitions and local OS-native implementation [docs/module-graph.md:66](), [docs/module-graph.md:67]().
- **`dsh-sandbox`**: Process confinement layer supporting Landlock on Linux and Windows ACL restrictions [docs/module-graph.md:70]().

### 4. Durable Storage & Session Retrieval (`packages/session/`)
- **`dsh-session`**: Manages append-only logs of `SessionEvent`s with SQLite and JSONL backends [packages/core/session/src/index.ts:1-86](), [docs/module-graph.md:53]().
- **`dsh-session-query`**: Logical session corpus retrieval and lineage traversal [docs/module-graph.md:113]().

### 5. API Layer & Client Runtime (`packages/api/`, `packages/client/`)
- **`dsh-api-gateway`**: HTTP/SSE gateway exposing backend services [docs/module-graph.md:120]()
- **`dsh-client-*`**: Modular browser-side UI client plugins, slot renderers, and state stores [docs/module-graph.md:153-175]().

### Capability Seam Data Flow

```mermaid
graph LR
  subgraph "ServiceDefinitionPackage"
    Def["@deepseek-ai/dsh-llm"]
    Intf["interface LlmRuntime"]
  end

  subgraph "ProviderPackage"
    ImplProvider["@deepseek-ai/dsh-llm-deepseek"]
    ImplClass["class DeepSeekAdapter extends Service"]
  end

  subgraph "ConsumerPackage"
    Consumer["@deepseek-ai/dsh-agent-loop"]
    Callsite["ctx.llm.streamChat()"]
  end

  ImplProvider -->|Implements| Intf
  Callsite -->|Invokes| Intf
  ImplProvider -->|DependsOn| Def
  Consumer -->|DependsOn| Def
```
Sources: [docs/module-graph.md:38](), [docs/module-graph.md:50](), [apps/desktop/package.json:50-56]()

---

## Workspace Constraints, Dependency Protocols & Adding New Packages

Monorepo integrity is enforced by automated constraint checks (`scripts/check-workspace-constraints.ts`) and workspace configuration rules (`pnpm-workspace.yaml`) [scripts/check-workspace-constraints.ts:1-6](), [pnpm-workspace.yaml:1-30]().

### 1. Workspace Dependency Protocols
- **Internal DSH References:** All dependencies between workspace members belonging to the `dsh` family must use exact version linking or workspace protocols (`workspace:*`).
- **Vendored & Native References:** Dependencies pointing to vendored Cordis packages or native addons use workspace reference protocols as defined in root configuration [pnpm-workspace.yaml:17-21]().

### 2. Package Separation & Publication Scopes
- **Standard Release Members:** Standard package directories under `packages/` and `apps/` participate in core product releases, excluding private utilities or special desktop build runners [scripts/check-workspace-constraints.ts:68-77]().
- **Vendored Framework (`vendor/`):** Source-vendored Cordis packages (`@deepseek-ai/cordis`, `@deepseek-ai/cosmokit`, etc.) maintain independent version and patch histories [THIRD_PARTY_NOTICES.md:12-27]().
- **Native System Packages (`native/system/packages/*`):** Platform-specific binaries with separate build workflows and publication targets [THIRD_PARTY_NOTICES.md:53-59]().

### 3. Rules for Adding New Packages
When creating a new package under `packages/` or `apps/`, contributors must comply with the following structural rules:
1. **Naming Convention:** Package names must adhere to the scoped naming standard `@deepseek-ai/dsh-<name>` (or `@deepseek-ai/dsh-experimental-<name>` if experimental).
2. **Manifest Declaration:** Each package must declare its dependencies explicitly in `package.json`, utilizing `workspace:*` protocols for internal workspace references.
3. **Constraint Validation:** The new package directory and exports must pass workspace constraint tests (`pnpm run check-workspace-constraints`) to prevent circular dependencies or broken peer relationships [scripts/check-workspace-constraints.ts:33-41]().
4. **Cordis Context Merging:** If the package exposes or injects services into the Cordis dependency injection container, it must declare its TypeScript type declarations correctly so host/client aggregate type programs (`tsconfig.host.json`, `tsconfig.client.json`) resolve service typings without collision.

Sources: [scripts/check-workspace-constraints.ts:33-80](), [pnpm-workspace.yaml:1-30](), [THIRD_PARTY_NOTICES.md:12-27](), [tsconfig.host.json:1-10]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.i18n.yaml](docs/architecture.i18n.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh.md](docs/architecture.zh.md)
- [docs/capability-seams.i18n.yaml](docs/capability-seams.i18n.yaml)
- [docs/capability-seams.md](docs/capability-seams.md)
- [docs/capability-seams.zh.md](docs/capability-seams.zh.md)
- [docs/subsystems/core.i18n.yaml](docs/subsystems/core.i18n.yaml)
- [docs/subsystems/core.md](docs/subsystems/core.md)
- [docs/subsystems/core.zh.md](docs/subsystems/core.zh.md)
- [packages/core/agent-loop/README.i18n.yaml](packages/core/agent-loop/README.i18n.yaml)
- [packages/core/agent-loop/README.md](packages/core/agent-loop/README.md)
- [packages/core/agent-loop/README.zh.md](packages/core/agent-loop/README.zh.md)
- [packages/core/agent-loop/src/agent.ts](packages/core/agent-loop/src/agent.ts)
- [packages/core/agent-loop/src/index.ts](packages/core/agent-loop/src/index.ts)
- [packages/core/agent-loop/tests/agent.spec.ts](packages/core/agent-loop/tests/agent.spec.ts)
- [packages/core/agent-loop/tests/cancel.spec.ts](packages/core/agent-loop/tests/cancel.spec.ts)
- [packages/core/agent-loop/tests/config-session-id.spec.ts](packages/core/agent-loop/tests/config-session-id.spec.ts)
- [packages/core/agent-loop/tests/contract-regressions.spec.ts](packages/core/agent-loop/tests/contract-regressions.spec.ts)
- [packages/core/agent-loop/tests/coverage-edges.spec.ts](packages/core/agent-loop/tests/coverage-edges.spec.ts)
- [packages/core/agent-loop/tests/interception.spec.ts](packages/core/agent-loop/tests/interception.spec.ts)
- [packages/core/agent-loop/tests/loop.spec.ts](packages/core/agent-loop/tests/loop.spec.ts)
- [packages/core/agent-loop/tests/resume.spec.ts](packages/core/agent-loop/tests/resume.spec.ts)
- [packages/core/agent-loop/tests/scope-lifecycle.spec.ts](packages/core/agent-loop/tests/scope-lifecycle.spec.ts)
- [packages/core/agent/README.i18n.yaml](packages/core/agent/README.i18n.yaml)
- [packages/core/agent/README.md](packages/core/agent/README.md)
- [packages/core/agent/README.zh.md](packages/core/agent/README.zh.md)
- [packages/core/agent/src/index.ts](packages/core/agent/src/index.ts)
- [packages/core/agent/src/types.ts](packages/core/agent/src/types.ts)
- [packages/core/agent/tests/agent.spec.ts](packages/core/agent/tests/agent.spec.ts)
- [scripts/gen-doc-graphs.ts](scripts/gen-doc-graphs.ts)

</details>



This page provides an overview of the core architectural foundations of DeepSeek Harness (`dsh`), powered by the **Cordis** plugin framework. Every functional subsystem—from model adapters and tool registries to session logging and the core agent loop—is implemented as a modular plugin contributing services, typed events, and reversible effects to a shared context [docs/architecture.md:9-11](). 

As a parent page, this section offers a high-level overview of the architecture. For deep technical details on each major subsystem, refer to the respective child pages:
- [Cordis Framework & Vendored Dependencies](#2.1) — Deep dive into the vendored Cordis framework: plugin lifecycle, service injection, Context declaration merging, fiber disposal, and local modifications to upstream source.
- [Plugin Composition: Profiles, Bundles & Configuration](#2.2) — How a running dsh instance is assembled from ordered patch layers. Covers profiles, bundles, cordis.yml, the config catalog, and dump-config.
- [Event Bus & Capability Seams](#2.3) — Explains the event-driven communication model: session/event, agent/pre-step, llm/stream waterfalls, and the capability seam pattern. Covers the event producer-consumer map.

Sources: [docs/architecture.md:9-11]()

---

## 2.1 Cordis Framework & Vendored Dependencies

At the core of DeepSeek Harness's extensibility lies the **Cordis** plugin framework [docs/architecture.md:9-14](). Cordis enables `dsh` to be composed entirely from plugins, each contributing typed services, typed events, and reversible side effects so that unloading a plugin cleanly removes all traces of its state and registrations [docs/architecture.md:9-14]().

Plugins declare their required dependencies and exports, leveraging TypeScript declaration merging to compose a rich, typed `Context` object representing the full runtime environment [packages/core/agent/src/types.ts:1-35](). There is no privileged monolithic core; subsystems like the model adapter, tool registry, session log, and agent loop are fully replaceable via configuration [docs/architecture.md:9-11](). For a thorough exploration of plugin lifecycles, service injection, fiber disposal, and local modifications to upstream dependencies, see [Cordis Framework & Vendored Dependencies](#2.1).

Sources: [docs/architecture.md:9-14](), [packages/core/agent/src/types.ts:1-35]()

---

## 2.2 Plugin Composition: Profiles, Bundles & Configuration

A running instance of `dsh` is assembled at startup by layering ordered patch sets into a coherent plugin tree [docs/architecture.md:15-42](). **Profiles** are named compositions (e.g., `web`, `headless`, `sdk`, `sdk-minimal`, `acp`) stored within the Harness home directory [docs/architecture.md:17-18](), while **bundles** act as distribution units of configuration rows and their corresponding code modules [docs/architecture.md:19-21]().

Patches (`cordis.patch.yml`) provide YAML overlays that selectively replace or insert config rows identified by ID [docs/architecture.md:25-27](). The boot composition order applies empty configuration first, then each bundle in the profile's order, followed by the profile patch, the home patch, and finally any CLI `--patch` overlay [docs/architecture.md:25-27](). To inspect the effective plugin tree and configuration for a profile:

```bash
dsh --profile web --dump-config
```

For detailed mechanics of profiles, bundles, patching, and the generated configuration catalog, see [Plugin Composition: Profiles, Bundles & Configuration](#2.2).

Sources: [docs/architecture.md:15-42]()

---

## 2.3 Event Bus & Capability Seams

`dsh` uses a typed, centralized event bus combined with a **capability seam** pattern to organize runtime communication and enable swappable extensions [docs/architecture.md:71-76](). **Session Events** are durable facts appended to the append-only session log and broadcast on `session/event` [docs/architecture.md:71-72](), whereas **Agent Events** (`agent/*`) convey live agent runtime information, including inbox state, step transitions, ongoing request status, and tool executions [docs/architecture.md:73-74]().

**Capability Seams** abstract core subsystems (e.g., `ctx.llm`, `ctx.tools`, `ctx.fs`) behind service interfaces allowing multiple interchangeable implementations to coexist [docs/architecture.md:75-76](). For complete details on the event model, waterfall semantics, and the event producer-consumer mappings, see [Event Bus & Capability Seams](#2.3).

Sources: [docs/architecture.md:71-76]()

---

## Subsystem Architecture & Code Mapping

This diagram bridges natural language system concepts to precise code artifacts and service names in the monorepo.

### Core Architecture Component Map
```mermaid
flowchart TD
    subgraph "Cordis_Context"
        direction LR
        svc_llm[""ctx.llm: LlmRuntime (packages/llm/llm)""]
        svc_agents[""ctx.agents: AgentRegistry (packages/core/agent)""]
        svc_tools[""ctx.tools: ToolRuntime (packages/core/tools)""]
        svc_sessions[""ctx.sessions: SessionStore (packages/core/session)""]
    end

    subgraph "Core_Packages"
        pkg_agent_loop[""packages/core/agent-loop""]
        pkg_llm[""packages/llm/llm""]
        pkg_tools[""packages/core/tools""]
        pkg_session[""packages/core/session""]
    end

    pkg_agent_loop --> svc_agents
    pkg_llm --> svc_llm
    pkg_tools --> svc_tools
    pkg_session --> svc_sessions

    svc_agents -- "drives agent instances" --> ReactLoopAgent[""ReactLoopAgent (packages/core/agent-loop/src/agent.ts)""]
    svc_llm -- "manages LLM adapters" --> LlmAdapter[""LlmAdapter (packages/llm/llm/src/types.ts)""]
    svc_tools -- "executes registered tools" --> Tool[""Tool (packages/core/tools/src/types.ts)""]
```
Sources: [docs/architecture.md:59-71](), [packages/core/agent-loop/src/agent.ts:1-100]()

---

## Turn Flow and Execution Pipeline

The core agent driver in `dsh-agent-loop` (`ReactLoopAgent`) manages interaction as a flow of turns composed of ordered steps [docs/architecture.md:86-118](), [packages/core/agent-loop/src/agent.ts:1-100]().

### Step Execution Pipeline Illustration
```mermaid
sequenceDiagram
    participant AL as "ReactLoopAgent"
    participant EV as "EventBus (ctx.emit / ctx.waterfall)"
    participant LLM as "LlmRuntime (ctx.llm)"
    participant TR as "ToolRuntime (packages/core/tools)"

    Note over AL,TR: "Turn starts on inbox claim"
    AL->>EV: "agent/pre-step (waterfall)"
    AL->>LLM: "agent/request -> prepareCall()"
    LLM-->>AL: "agent/assistant-stream (chunked token events)"
    AL->>EV: "tools/pre-execute (waterfall)"
    AL->>TR: "executeToolCalls()"
    TR-->>AL: "tool/result"
    AL->>EV: "tools/post-execute (waterfall)"
    Note over AL,TR: "Step ends; check for followup or next step"
```
Sources: [docs/architecture.md:86-118](), [packages/core/agent-loop/src/agent.ts:1-100]()

---

## Subsystem Navigation

Further exploration of each core component is available in these linked child pages:
- [Cordis Framework & Vendored Dependencies](#2.1) — Plugin lifecycle, service injection, Context declaration merging, and vendored source.
- [Plugin Composition: Profiles, Bundles & Configuration](#2.2) — Profiles, bundles, patch layering, and the configuration catalog.
- [Event Bus & Capability Seams](#2.3) — Event taxonomy, waterfall semantics, and capability seam pattern.

Sources: [docs/architecture.md:1-77](), [packages/core/agent-loop/src/agent.ts:1-100](), [packages/core/agent/src/types.ts:1-35]()

---

# Page: Cordis Framework & Vendored Dependencies

# Cordis Framework & Vendored Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/package.json](apps/web/package.json)
- [apps/web/tests/vite-entry.e2e.ts](apps/web/tests/vite-entry.e2e.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [docs/cordis-api/context.i18n.yaml](docs/cordis-api/context.i18n.yaml)
- [docs/cordis-api/context.md](docs/cordis-api/context.md)
- [docs/cordis-api/context.zh.md](docs/cordis-api/context.zh.md)
- [docs/cordis-api/fiber.i18n.yaml](docs/cordis-api/fiber.i18n.yaml)
- [docs/cordis-api/fiber.md](docs/cordis-api/fiber.md)
- [docs/cordis-api/fiber.zh.md](docs/cordis-api/fiber.zh.md)
- [docs/upgrade-guide/v0.2.2-alpha.2/cordis-loader-entry-trees/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-alpha.2/cordis-loader-entry-trees/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-alpha.2/cordis-loader-entry-trees/guide.md](docs/upgrade-guide/v0.2.2-alpha.2/cordis-loader-entry-trees/guide.md)
- [docs/upgrade-guide/v0.2.2-alpha.2/cordis-loader-entry-trees/guide.zh.md](docs/upgrade-guide/v0.2.2-alpha.2/cordis-loader-entry-trees/guide.zh.md)
- [packages/boot/app-boot/tests/loader-shape.compat.spec.ts](packages/boot/app-boot/tests/loader-shape.compat.spec.ts)
- [packages/boot/app-boot/tests/schemastery-json-schema.spec.ts](packages/boot/app-boot/tests/schemastery-json-schema.spec.ts)
- [packages/experimental/claude-code-mods/tests/loader-composition.spec.ts](packages/experimental/claude-code-mods/tests/loader-composition.spec.ts)
- [packages/preset/agent-preset-registry/src/mount.ts](packages/preset/agent-preset-registry/src/mount.ts)
- [packages/preset/agent-preset-registry/tests/mount.spec.ts](packages/preset/agent-preset-registry/tests/mount.spec.ts)
- [packages/session/session-persistence-jsonl/tests/teardown-loader.e2e.ts](packages/session/session-persistence-jsonl/tests/teardown-loader.e2e.ts)
- [scripts/attribute-chunk-bytes.mjs](scripts/attribute-chunk-bytes.mjs)
- [scripts/cordis-config-access.spec.ts](scripts/cordis-config-access.spec.ts)
- [scripts/cordis-core-lifecycle.spec.ts](scripts/cordis-core-lifecycle.spec.ts)
- [scripts/cordis-entry-commit.spec.ts](scripts/cordis-entry-commit.spec.ts)
- [scripts/cordis-include-journal.spec.ts](scripts/cordis-include-journal.spec.ts)
- [scripts/cordis-loader-resolve.spec.ts](scripts/cordis-loader-resolve.spec.ts)
- [scripts/loader-volatile-update.spec.ts](scripts/loader-volatile-update.spec.ts)
- [vendor/README.md](vendor/README.md)
- [vendor/cordis/README.md](vendor/cordis/README.md)
- [vendor/cordis/package.json](vendor/cordis/package.json)
- [vendor/cordis/src/context.ts](vendor/cordis/src/context.ts)
- [vendor/cordis/src/events.ts](vendor/cordis/src/events.ts)
- [vendor/cordis/src/fiber.ts](vendor/cordis/src/fiber.ts)
- [vendor/cordis/src/logger.ts](vendor/cordis/src/logger.ts)
- [vendor/cordis/src/reflect.ts](vendor/cordis/src/reflect.ts)
- [vendor/cordis/src/registry.ts](vendor/cordis/src/registry.ts)
- [vendor/cordis/src/service.ts](vendor/cordis/src/service.ts)
- [vendor/cosmokit/package.json](vendor/cosmokit/package.json)
- [vendor/group/package.json](vendor/group/package.json)
- [vendor/hmr/package.json](vendor/hmr/package.json)
- [vendor/hmr/src/index.ts](vendor/hmr/src/index.ts)
- [vendor/include/README.md](vendor/include/README.md)
- [vendor/include/package.json](vendor/include/package.json)
- [vendor/include/src/index.ts](vendor/include/src/index.ts)
- [vendor/loader/README.md](vendor/loader/README.md)
- [vendor/loader/package.json](vendor/loader/package.json)
- [vendor/loader/src/config/entry.ts](vendor/loader/src/config/entry.ts)
- [vendor/loader/src/config/group.ts](vendor/loader/src/config/group.ts)
- [vendor/loader/src/config/isolate.ts](vendor/loader/src/config/isolate.ts)
- [vendor/loader/src/config/tree.ts](vendor/loader/src/config/tree.ts)
- [vendor/loader/src/index.ts](vendor/loader/src/index.ts)
- [vendor/loader/src/internal.ts](vendor/loader/src/internal.ts)
- [vendor/loader/src/resolve.ts](vendor/loader/src/resolve.ts)
- [vendor/logger-console/package.json](vendor/logger-console/package.json)
- [vendor/logger-console/src/browser.ts](vendor/logger-console/src/browser.ts)
- [vendor/logger-console/src/index.ts](vendor/logger-console/src/index.ts)
- [vendor/schemastery/package.json](vendor/schemastery/package.json)
- [vendor/timer/package.json](vendor/timer/package.json)

</details>



DeepSeek Harness (`dsh`) is architected around the **Cordis** plugin framework, a modular system enabling a fully pluggable runtime via scoped `Context`s `[vendor/cordis/src/context.ts:1-40]`, plugin lifecycles, and reversible effect management. This design ensures that all subsystems—from agents and tools to event buses and configuration loaders—are implemented as composable and replaceable plugins, connected through Cordis's capability seam pattern.

To ensure auditability, deterministic behavior, and allow local patching for harness-specific requirements, the Cordis framework and its primary dependencies are **vendored** into the `vendor/` directory under the `@deepseek-ai` namespace `[vendor/README.md:3-5]`. This page provides a comprehensive deep dive into the vendored Cordis sources: detailing the plugin lifecycle and fiber disposal, service injection via `Context` declaration merging, local modifications, and the loader's configuration patching mechanisms.

---

## 1. Vendored Dependencies & Local Modifications

### 1.1 Vendored Package Catalog

The `vendor/` directory holds full source copies of the Cordis framework and foundational libraries, pinned to specific upstream commits to guarantee stability and control over the framework layer `[vendor/README.md:10-26]`.

| Directory (`vendor/`) | Scoped npm Name | Upstream Package | Version | Role in Cordis Framework |
|---|---|---|---|---|
| `cordis/` | `@deepseek-ai/cordis` | cordis | 4.1.0 | Core plugin lifecycle, DI context, fiber lifecycle, event bus `[vendor/cordis/package.json:2-4]` |
| `loader/` | `@deepseek-ai/cordis-plugin-loader` | `@cordisjs/plugin-loader` | 1.1.0 | Implements hierarchical plugin loading, config patching, entry trees `[vendor/loader/package.json:2-4]` |
| `schemastery/` | `@deepseek-ai/schemastery` | schemastery | 3.19.0 | Structural schema validation for configuration `[vendor/schemastery/package.json:2-4]` |
| `cosmokit/` | `@deepseek-ai/cosmokit` | cosmokit | 1.8.1 | General utilities like `deepEqual`, volatile refs `[vendor/README.md:13]` |
| `include/` | `@deepseek-ai/cordis-plugin-include` | `@cordisjs/plugin-include` | 1.1.1 | Entry patching engine for layered configs (`applyEntryPatches`) `[vendor/include/package.json:2-4]` |
| `group/` | `@deepseek-ai/cordis-plugin-group` | `@cordisjs/plugin-group` | 1.1.0 | Support for grouped plugin entries `[vendor/group/package.json:2-4]` |
| `timer/` | `@deepseek-ai/cordis-plugin-timer` | `@cordisjs/plugin-timer` | 1.2.0 | Timer services exposed via Cordis `[vendor/timer/package.json:2-4]` |
| `hmr/` | `@deepseek-ai/cordis-plugin-hmr` | `@cordisjs/plugin-hmr` | 1.1.0 | Hot Module Replacement (HMR) framework integration `[vendor/hmr/package.json:2-4]` |
| `logger-console/` | `@deepseek-ai/cordis-plugin-logger-console` | `@cordisjs/plugin-logger-console` | 1.1.0 | Console logging plugin service `[vendor/logger-console/package.json:2-4]` |

Third-party dependencies like `js-yaml`, `chokidar`, `picomatch`, `@standard-schema/spec`, and `supports-color` remain external on npm and are not vendored `[vendor/README.md:23]`. Certain Cordis packages (e.g., `reggol`, `@cordisjs/unyaml`) are intentionally excluded since they are unused by the harness `[vendor/README.md:25]`.

Sources: `[vendor/README.md:11-26]`, `[vendor/loader/package.json:1-45]`, `[vendor/cordis/package.json:1-51]`, `[vendor/schemastery/package.json:1-39]`

---

### 1.2 Local Modifications & Hardening

The vendored Cordis sources include extensive patches and local adaptations for lifecycle correctness and ease of integration:

- **V1 · HMR localization removal** (`[vendor/hmr/src/index.ts]()`): Removed `.yml` locale imports and i18n calls from HMR due to missing runtime YAML loader hooks (`@cordisjs/unyaml`). These only supplied config description translations which are unused in the harness context `[vendor/README.md:31]`
- **V2 & V3 · Manifest and tsconfig regeneration**: All vendored `package.json` and `tsconfig.json` files are regenerated for Harness releases, scoped under `@deepseek-ai`, with precise type declaration metadata and build outputs `[vendor/README.md:32-33]`
- **V4 · TypeScript source internal specifiers**: Local relative imports/exports use explicit `.ts` specifiers so TypeScript rewrites emitted JS to `.js` while declarations keep explicit, NodeNext-safe `.ts` specifiers `[vendor/README.md:34]`
- **V5 · Build configuration overrides**: Custom `tsdown.config.ts` files are provided for packages like `schemastery` and `logger-console` to handle dual ESM+CJS outputs and node/browser entry splits `[vendor/README.md:35]`
- **V6 · Fiber lifecycle hardening** (`[vendor/cordis/src/fiber.ts]()`): Locally closes three reentrant disposal gaps. An effect's owner-list wrapper is registered before its setup body runs, so an unload begun from inside setup awaits setup and every collected cleanup; synchronous setup failure removes the wrapper and rolls back collected cleanup. Async cleanup stays owner-visible until quiescence, and Cordis's internal effect composition joins an already-running cleanup while repeated public disposer calls retain their upstream single-shot result. Effect creation is rejected while the owner is `UNLOADING` `[vendor/README.md:36]`.

Sources: `[vendor/README.md:27-36]`, `[vendor/hmr/src/index.ts:1-40]`, `[vendor/cordis/src/fiber.ts:1-50]`

---

## 2. Cordis Plugin Lifecycle & Fiber Disposal

The fundamental runtime unit in Cordis is the **`Fiber`** (`[vendor/cordis/src/fiber.ts]()`), representing an isolated plugin instance controlling resource lifecycles and effect management.

### 2.1 Fiber State Machine & Disposal Flow

Fibers transition through explicit lifecycle states:
- `PENDING`: Setup is in progress; effect registration allowed `[vendor/README.md:36]`.
- `LOADING`: Configuration/loading phase.
- `ACTIVE`: Fully activated; normal operation.
- `UNLOADING`: Disposal has started; no new effects accepted `[vendor/README.md:36]`.
- `DISPOSED`: Final state; all resources released.

Disposal is invoked via `fiber.dispose()`. The disposal logic carefully manages reentrancy and cleanup:
- Prevents registration of new effects once unloading starts `[vendor/README.md:36]`.
- Runs cleanup callbacks in the reverse order of registration (`[vendor/cordis/src/reflect.ts]()`) to properly unwind side-effects.
- Child fibers are disposed prior to the parent fiber.
- Captures exceptions from teardown callbacks individually so one observer cannot block others `[vendor/README.md:36]`.

Title: "Cordis Fiber Disposal Sequence"
```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Fiber as "Fiber"
    participant ReflectService as "ReflectService"
    participant Service as "Service"

    Caller->>Fiber: "dispose()"
    Fiber->>Fiber: "set_state_to_UNLOADING; reject new effects"
    Fiber->>ReflectService: "run cleanup callbacks in reverse order"
    ReflectService->>Service: "unregister and stop dependent services"
    Fiber->>Fiber: "set state to DISPOSED"
    Fiber-->>Caller: "disposal promise resolves"
```

Sources: `[vendor/README.md:36]`, `[vendor/cordis/src/fiber.ts:1-50]`, `[vendor/cordis/src/reflect.ts:1-30]`, `[vendor/cordis/src/service.ts:1-40]`

---

## 3. Service Injection & Context Declaration Merging

Cordis provides a hierarchical dependency injection system centered on the **`Context`** object (`[vendor/cordis/src/context.ts:1-40]()`) which acts as a container for service instances managed by the **`Service`** base class (`[vendor/cordis/src/service.ts:1-40]()`).

- `Context` instances are layered; child contexts prototype-link to parents, supporting scoped service lifetimes (e.g., per-agent or per-fiber).
- Services declare their dependencies which Cordis resolves and injects at runtime `[vendor/cordis/src/service.ts:1-40]`.
- TypeScript **declaration merging** is used heavily to extend `Context` interfaces with subsystem-specific service keys, such as `ctx.agents`, `ctx.session`, `ctx.tools`, and `ctx.llm`.

Effect registrations (event listeners, disposers, service initializations) are managed as reversible composite effects tracked by a fiber's lifecycle through **`ReflectService`** (`[vendor/cordis/src/reflect.ts:1-30]()`), ensuring automatic cleanup on unload.

Sources: `[vendor/cordis/src/context.ts:1-40]`, `[vendor/cordis/src/service.ts:1-40]`, `[vendor/cordis/src/reflect.ts:1-30]`

---

## 4. Cordis Loader & Configuration Patching

The Cordis **Loader plugin** (`[vendor/loader/src/index.ts]()`) composes the plugin runtime tree from declarative config files written in YAML or JSON. Key aspects include:
- Defines nested plugin entries via **`Entry`** (`[vendor/loader/src/config/entry.ts:1-50]()`), **`EntryGroup`** (`[vendor/loader/src/config/group.ts]()`), and **`EntryTree`** (`[vendor/loader/src/config/tree.ts]()`) classes, enabling complex hierarchical plugin activation.
- Supports composable patch layers through the include plugin's **`applyEntryPatches`** function (`[vendor/include/src/index.ts:1-50]()`), which merges patch lists into base entries immutably using `structuredClone` and stable id mapping.
- Allows runtime evaluation of configuration using expressions against the `Context` of the loader entry via `entry.evaluate()` (`[vendor/loader/src/config/entry.ts:1-50]()`), enabling dynamic enabling/disabling and computed values.
- Implements volatile-only configuration updates via `entry._commitVolatile()` (`[vendor/loader/src/config/entry.ts:1-50]()`) to update reactive references without remounting active fibers when only volatile config fields change.

Title: "Loader Entry Tree & Patch Application"
```mermaid
graph TD
  CONFIG["LoaderConfigYAML"] --> applyEntryPatches["applyEntryPatches"]
  applyEntryPatches --> Entry["Entry"]
  Entry --> EntryGroup["EntryGroup"]
  EntryGroup --> EntryTree["EntryTree"]
  EntryTree --> Include["Include"]
  Include --> Loader["Loader"]
```

Sources: `[vendor/loader/src/index.ts:1-50]`, `[vendor/include/src/index.ts:1-50]`, `[vendor/loader/src/config/entry.ts:1-50]`, `[vendor/loader/src/config/group.ts:1-30]`, `[vendor/loader/src/config/tree.ts:1-30]`

---

## 5. Cordis Event Bus & Waterfall Semantics

Cordis includes an event bus (**`EventsService`**, `[vendor/cordis/src/events.ts]()`) that supports:
- Persistent events, such as session logs (`agent/created`) that append to durable stores.
- Transient lifecycle events (`agent/pre-step`), which repeatedly occur during agent operation.
- Capability seam events, like `llm/stream`, allowing runtime interception and gradual effect handling.

Some event classes use a **waterfall pattern**: listeners receive a `next()` callback they must call to pass control downstream, enabling interceptors to veto or augment processing. This pattern supports flexible inter-plugin cooperation and capability orchestration `[vendor/cordis/src/events.ts:1-60]`.

Sources: `[vendor/cordis/src/events.ts:1-60]`

---

## 6. Architecture Association Diagrams

The following diagrams map natural language components of the Cordis framework to the key code entities referenced in DeepSeek Harness, bridging natural language and code spaces.

Title: "Cordis Core & Fiber Plugin Structure"
```mermaid
graph TD
  Context["Context"] --> Service["Service"]
  Fiber["Fiber"] --> ReflectService["ReflectService"]
  Fiber --> Service
  Service --> EventsService["EventsService"]
  Context --> RegistryService["RegistryService"]
```

This diagram shows the central role of `Context` (`[vendor/cordis/src/context.ts:1-40]`) and `Fiber` (`[vendor/cordis/src/fiber.ts:1-50]`) in managing services, reflecting registrations, events, and plugin states.

Sources: `[vendor/cordis/src/context.ts:1-40]`, `[vendor/cordis/src/fiber.ts:1-50]`, `[vendor/cordis/src/service.ts:1-40]`, `[vendor/cordis/src/reflect.ts:1-30]`, `[vendor/cordis/src/events.ts:1-60]`, `[vendor/cordis/src/registry.ts:1-40]`

Title: "Loader Configuration & Include Pipeline"
```mermaid
graph TD
  IncludeService["Include"] --> EntryTree["EntryTree"]
  EntryTree --> EntryGroup["EntryGroup"]
  EntryGroup --> Entry["Entry"]
  Entry --> LoaderPlugin["Loader"]
```

This diagram maps configuration parsing and inclusion components (`Include`, `EntryTree`, `EntryGroup`, `Entry`) to their respective implementations in `[vendor/include/src/index.ts:1-50]()` and `[vendor/loader/src/index.ts:1-50]()`.

Sources: `[vendor/include/src/index.ts:1-50]`, `[vendor/loader/src/index.ts:1-50]`, `[vendor/loader/src/config/tree.ts:1-30]`, `[vendor/loader/src/config/group.ts:1-30]`, `[vendor/loader/src/config/entry.ts:1-50]`

---

# Page: Plugin Composition: Profiles, Bundles & Configuration

# Plugin Composition: Profiles, Bundles & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/composition.md](apps/cli/composition.md)
- [docs/subsystems/boot.i18n.yaml](docs/subsystems/boot.i18n.yaml)
- [docs/subsystems/boot.md](docs/subsystems/boot.md)
- [docs/subsystems/boot.zh.md](docs/subsystems/boot.zh.md)
- [packages/boot/plugin-manager/README.i18n.yaml](packages/boot/plugin-manager/README.i18n.yaml)
- [packages/boot/plugin-manager/README.md](packages/boot/plugin-manager/README.md)
- [packages/boot/plugin-manager/README.zh.md](packages/boot/plugin-manager/README.zh.md)
- [packages/boot/plugin-manager/src/index.ts](packages/boot/plugin-manager/src/index.ts)
- [packages/boot/plugin-manager/src/types.ts](packages/boot/plugin-manager/src/types.ts)
- [packages/boot/plugin-manager/tests/manager.spec.ts](packages/boot/plugin-manager/tests/manager.spec.ts)
- [packages/bundle/base/README.i18n.yaml](packages/bundle/base/README.i18n.yaml)
- [packages/bundle/base/README.md](packages/bundle/base/README.md)
- [packages/bundle/base/README.zh.md](packages/bundle/base/README.zh.md)
- [packages/bundle/base/cordis.patch.yml](packages/bundle/base/cordis.patch.yml)
- [packages/bundle/base/package.json](packages/bundle/base/package.json)
- [packages/bundle/base/tests/base.spec.ts](packages/bundle/base/tests/base.spec.ts)
- [packages/bundle/headless/README.i18n.yaml](packages/bundle/headless/README.i18n.yaml)
- [packages/bundle/headless/README.md](packages/bundle/headless/README.md)
- [packages/bundle/headless/README.zh.md](packages/bundle/headless/README.zh.md)
- [packages/bundle/headless/src/index.ts](packages/bundle/headless/src/index.ts)
- [packages/bundle/headless/src/json-stream.ts](packages/bundle/headless/src/json-stream.ts)
- [packages/bundle/headless/src/startup.ts](packages/bundle/headless/src/startup.ts)
- [packages/bundle/headless/tests/headless.spec.ts](packages/bundle/headless/tests/headless.spec.ts)
- [packages/bundle/headless/tests/json-stream.spec.ts](packages/bundle/headless/tests/json-stream.spec.ts)
- [packages/bundle/headless/tests/startup.spec.ts](packages/bundle/headless/tests/startup.spec.ts)
- [packages/bundle/web-app/README.i18n.yaml](packages/bundle/web-app/README.i18n.yaml)
- [packages/bundle/web-app/README.md](packages/bundle/web-app/README.md)
- [packages/bundle/web-app/README.zh.md](packages/bundle/web-app/README.zh.md)
- [packages/bundle/web-app/cordis.patch.yml](packages/bundle/web-app/cordis.patch.yml)
- [packages/bundle/web-app/package.json](packages/bundle/web-app/package.json)
- [packages/bundle/web-app/src/index.ts](packages/bundle/web-app/src/index.ts)
- [packages/bundle/web-app/tests/web-app.spec.ts](packages/bundle/web-app/tests/web-app.spec.ts)
- [tsconfig.client.json](tsconfig.client.json)

</details>



## Purpose and Scope

This page details the implementation mechanics of how a running DeepSeek Harness (`dsh`) instance is assembled from ordered patch layers organized into **profiles** and **bundles**, merged with configuration files (`cordis.yml` and `cordis.patch.yml`), and projected into the active Cordis service graph tree. It covers profile discovery, bundle patch resolution (`bundlePatchPaths`), runtime package resolution interception (`createRuntimeResolution`), plugin management (`PluginManager`), the configuration catalog, and introspection utilities such as `--dump-config` and `--dump-config-schema`.

Sources: `packages/boot/app-boot/src/index.ts:1-50`(), `packages/boot/app-boot/src/profile.ts:1-148`(), `packages/boot/plugin-manager/src/index.ts:1-100`()

---

## Composition Layers: Profiles & Bundles

A running `dsh` instance is instantiated by selecting a **Profile**, which anchors a specific configuration and plugin set, and loading an ordered list of **Bundles**, which package related plugins along with their declarative patch files (`cordis.patch.yml`).

### Profiles

- A **profile** is stored under `$DSH_HOME/profiles/<profile-name>` and contains a `package.json` declaring `dsh.profile` (with an ordered `bundles` list) alongside a user-editable `cordis.patch.yml` override file `[packages/boot/app-boot/src/profile.ts:1-14]()`.
- Profiles allow a single installation to ship multiple distinct application surfaces (e.g., `web`, `headless`, `acp`, `sdk`) `[packages/boot/app-boot/README.md:1-50]()`.
- `loadProfile()` reads the profile manifest, validates its structure, and gathers its resolved layers `[packages/boot/app-boot/src/profile.ts:67-104]()`.

### Bundles

- Bundles are npm packages declaring a `"dsh.bundle.patch"` field that references one or more patch files `[packages/boot/app-boot/src/profile.ts:58-75]()`.
- `bundlePatchFiles()` and `bundlePatchPaths()` parse and resolve these declarations into absolute filesystem paths `[packages/boot/app-boot/src/profile.ts:58-76]()`.
- Shipped bundles include `@deepseek-ai/dsh-base` (the core plugin runtime) and surface overlays like `@deepseek-ai/dsh-web-app` `[packages/bundle/base/cordis.patch.yml:1-15]`, `[packages/bundle/web-app/cordis.patch.yml:1-16]()`.

### Diagram: Composition Assembly & Profile Boot Flow

This diagram bridges natural language deployment roles (CLI Launcher, Profile Loader, Cordis Loader) to their precise code entities (`boot()`, `loadProfile()`, `bundlePatchPaths()`, `createRuntimeResolution()`).

```mermaid
graph TD
  CLI["\"dsh CLI Launcher\""] --> Boot["\"boot() @deepseek-ai/dsh-app-boot\""]
  Boot --> LoadProfile["\"loadProfile() @deepseek-ai/dsh-app-boot/profile.ts\""]
  LoadProfile --> ProfileLayer["\"Profile Layers (Bundles & cordis.patch.yml)\""]
  ProfileLayer --> BundlePaths["\"bundlePatchPaths() @deepseek-ai/dsh-app-boot\""]
  BundlePaths --> RuntimeRes["\"createRuntimeResolution() @deepseek-ai/dsh-app-boot\""]
  RuntimeRes --> CordisLoader["\"Loader @deepseek-ai/cordis-plugin-loader\""]
  CordisLoader --> RunningApp["\"Running dsh Instance\""]
```

Sources: `packages/boot/app-boot/src/index.ts:9-108`(), `packages/boot/app-boot/src/profile.ts:58-104`()

---

## Profile Resolution and Package Routing

The profile resolution subsystem isolates dependency graphs across installations and profiles:

- `createRuntimeResolution()` constructs an immutable `RuntimeResolution` structure mapping package names, physical directories, versions, and scopes (`installation` vs `profile`) `[packages/boot/app-boot/src/profile.ts:124-147]()`.
- Runtime resolution interception hooks into Node.js ESM and CommonJS loaders to route bare specifier imports to the correct physical paths without breaking fallback behavior `[packages/boot/app-boot/tests/profile-resolution.spec.ts:1-30]()`.

Sources: `packages/boot/app-boot/src/profile.ts:124-147`(), `packages/boot/app-boot/tests/profile-resolution.spec.ts:1-30`()

---

## Plugin Lifecycle, Toggles & Plugin Manager

The `@deepseek-ai/dsh-plugin-manager` package provides administrative control over running profile plugins:

- `PluginManager` handles runtime enabling, disabling, bundle installation, and removal `[packages/boot/plugin-manager/src/index.ts:1-78]()`.
- Toggling a plugin modifies the `disabled` property of the matching entry in the profile's `cordis.patch.yml` `[packages/boot/plugin-manager/README.md:36-41]()`.
- Peer dependency versions against `@deepseek-ai/dsh` are verified via `evaluatePluginCompatibility()` before loading or installing plugins `[packages/boot/app-boot/src/index.ts:22-26]()`.

### Diagram: Plugin Management and Configuration Pipeline

This diagram connects user-facing administrative surfaces (`UiPluginManager`, `plugin_manager` tool) to core backend code entities (`PluginManager`, `readProfileManifest()`, `reconcileProfilePatches()`, `generateConfigSchema()`).

```mermaid
graph LR
  subgraph "User Interface Space"
    ClientUI["\"UiPluginManager @deepseek-ai/dsh-client-ui-plugin-manager\""]
    ToolCall["\"plugin_manager @deepseek-ai/dsh-plugin-manager\""]
  end

  subgraph "Code Entity Space"
    Mgr["\"PluginManager @deepseek-ai/dsh-plugin-manager/index.ts\""]
    Manifest["\"readProfileManifest() @deepseek-ai/dsh-app-boot\""]
    Reconcile["\"reconcileProfilePatches() @deepseek-ai/dsh-app-boot\""]
    Schema["\"generateConfigSchema() @deepseek-ai/dsh-app-boot\""]
  end

  ClientUI --> Mgr
  ToolCall --> Mgr
  Mgr --> Manifest
  Mgr --> Reconcile
  Mgr --> Schema
```

Sources: `packages/boot/plugin-manager/src/index.ts:1-30`(), `packages/boot/app-boot/src/index.ts:20-33`()

---

## Configuration Mechanism, Expressions (`!!js`) & Config Catalog

Cordis Loader entries define declarative plugins with an `id`, `name`, `inject`, and a `config` block `[packages/bundle/web-app/cordis.patch.yml:1-56]()`.

- JavaScript expressions are interpolated using the `!!js` YAML tag, allowing values to dynamically access the Cordis `Context` or host environment `[packages/boot/app-boot/src/index.ts:41-45]()`.
- `generateConfigSchema()` and `createConfigProjector()` inspect loaded modules to generate JSON Schema 2020-12 representations of the configuration tree `[packages/boot/app-boot/src/index.ts:31-33]()`.

Sources: `packages/boot/app-boot/src/index.ts:31-45`(), `packages/bundle/web-app/cordis.patch.yml:40-56`()

---

## Summary

- A **Profile** serves as a personalized or deployment runtime environment wrapping ordered **Bundles**.
- `loadProfile()` and `bundlePatchPaths()` assemble patch layers into an ordered execution stack `[packages/boot/app-boot/src/profile.ts:58-104]()`.
- `createRuntimeResolution()` intercepts module resolution to ensure correct package boundaries `[packages/boot/app-boot/tests/profile-resolution.spec.ts:1-30]()`.
- `PluginManager` handles persistent state modifications, dependency validation, and HMR reloads `[packages/boot/plugin-manager/src/index.ts:1-78]()`.
- Configuration evaluation supports `!!js` expressions evaluated against the active Cordis Context `[packages/boot/app-boot/src/index.ts:41-45]()`.

Sources: `packages/boot/app-boot/src/index.ts:41-45`(), `packages/boot/app-boot/src/profile.ts:58-104`(), `packages/boot/plugin-manager/src/index.ts:1-78`()

---

# Page: Event Bus & Capability Seams

# Event Bus & Capability Seams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/web/tests/scaffold.ts](apps/web/tests/scaffold.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/capability-seams.i18n.yaml](docs/capability-seams.i18n.yaml)
- [docs/capability-seams.md](docs/capability-seams.md)
- [docs/capability-seams.zh.md](docs/capability-seams.zh.md)
- [docs/config-catalog.i18n.yaml](docs/config-catalog.i18n.yaml)
- [docs/config-catalog.md](docs/config-catalog.md)
- [docs/config-catalog.zh.md](docs/config-catalog.zh.md)
- [docs/event-producer-consumer.i18n.yaml](docs/event-producer-consumer.i18n.yaml)
- [docs/event-producer-consumer.md](docs/event-producer-consumer.md)
- [docs/event-producer-consumer.zh.md](docs/event-producer-consumer.zh.md)
- [docs/module-graph.i18n.yaml](docs/module-graph.i18n.yaml)
- [docs/module-graph.md](docs/module-graph.md)
- [docs/module-graph.zh.md](docs/module-graph.zh.md)
- [packages/extensions/tool-cordis/src/api-catalog.ts](packages/extensions/tool-cordis/src/api-catalog.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/gen-cordis-catalog.ts](scripts/gen-cordis-catalog.ts)
- [scripts/gen-doc-graphs.ts](scripts/gen-doc-graphs.ts)
- [scripts/type-equiv.manifest.json](scripts/type-equiv.manifest.json)
- [scripts/verify-package-readme-model-experience.ts](scripts/verify-package-readme-model-experience.ts)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.host.json](tsconfig.host.json)

</details>



This page explains the event-driven communication model of DeepSeek Harness (`dsh`), covering session and agent events, pre-step and stream waterfalls via the Cordis plugin framework (`vendor/cordis`), the capability seam abstraction pattern, and comprehensive event producer-consumer mappings across harness packages.

---

## 1. Event-Driven Communication Model

DeepSeek Harness employs an event-driven architecture built upon the Cordis plugin framework (`vendor/cordis`). Communication between decoupled subsystems is mediated by a central event bus supporting three primary dispatch patterns:

- **`emit`**: One-to-many notifications where multiple listeners receive the event without affecting each other.
- **`serial`**: Ordered, synchronous delivery where handlers run one after another.
- **`waterfall`**: Sequential data transformation where each handler receives input from the previous and may modify or short-circuit the flow.

This design allows structured and extensible composition of asynchronous operations in complex workflows such as agent turns and streaming LLM generation.

### 1.1 Session & Agent Events

The lifecycle of an agent and its interactions are broadcast via the event bus. The `sessions` service manages runtime state persistence and event distribution. The agent loop (`agent-loop`) emits pivotal events during its lifecycle, allowing other plugins and subsystems to listen and react accordingly.

Key events declared in `packages/core/agent/src/runtime-types.ts` include:

| Event Name | Dispatch Mode | Declared Line Range | Description |
| --- | --- | --- | --- |
| `agent/created` | `serial` | `[packages/core/agent/src/runtime-types.ts:291-299]()` | Dispatched when a new agent instance is initialized. Serves for initialization hooks. |
| `agent/pre-step` | `waterfall` | `[packages/core/agent/src/runtime-types.ts:351-360]()` | A critical waterfall where plugins inject context and modify agent steps before LLM calls execute. |
| `agent/status` | `emit` | `[packages/core/agent/src/runtime-types.ts:310-315]()` | Broadcasts state changes (`idle`, `running`) of the agent loop. |
| `agent/inbox/claimed` | `emit` | `[packages/core/agent/src/runtime-types.ts:329-336]()` | The driver claims a message from the inbox to start processing a turn. |

Packages such as `agent-instructions`, `goal-round-driver`, `hooks-codex`, and `plan-mode` listen on these events to enrich agent behavior, coordinate tooling, or adjust execution flow.

Sources:
- `[packages/core/agent/src/runtime-types.ts:291-360]()`
- `[vendor/cordis]()`

---

### Diagram 1: Agent Step Execution — From Natural Language Space to Code Entities

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Step["AgentThinkingStep"]
    Context["ContextAugmentation"]
  end

  subgraph "CodeEntitySpace"
    Loop["ReactLoopAgent\n(packages/core/agent-loop/src/agent.ts)"]
    Ctx["CordisContext\n(vendor/cordis)"]
    
    Loop -- "ctx.waterfall('agent/pre-step', PreStepContext)" --> PreStep["AgentPreStepWaterfall"]
    PreStep -- "Injects contextual data" --> Instr["AgentInstructionsPlugin\n(packages/context/agent-instructions)"]
    PreStep -- "Adds time context" --> Time["TimeContextPlugin\n(packages/context/time-context)"]
    
    Loop -- "ctx.llm.generate()" --> LLM["LlmRuntime\n(packages/llm/llm)"]
    LLM -- "Streams token chunks" --> Waterfall["LlmStreamWaterfall"]
  end

  Step --> Loop
  Context --> PreStep
```

This diagram illustrates how the agent loop interprets a conceptual step in natural language and triggers concrete code workflows using Cordis `ctx` event waterfalls and service method calls.

Sources:
- `[docs/event-producer-consumer.md:11-23]()`
- `[vendor/cordis]()`

---

## 2. LLM & Stream Waterfalls

LLM interactions are managed via the `llm` service registry, which dispatches to provider adapters (e.g., `llm-deepseek`, `llm-pi-ai`). Streaming responses occur as waterfalls over token chunks (`agent/assistant-stream`), allowing middleware such as token metering, reasoning extractors, or error recovery components (`llm-retry`) to intercept and transform streams before they arrive at clients or UI views.

Sources:
- `[docs/event-producer-consumer.md:11-30]()`
- `[packages/core/agent/src/runtime-types.ts:399-410]()`

---

## 3. Capability Seams Pattern

Capability seams are Cordis service keys representing abstract interfaces for sensitive or environment-specific functionalities. Instead of hard-coding environment dependencies, DeepSeek Harness relies on seams to supply implementations at runtime via Cordis injection.

This enables the core agent and tool loops to remain portable and environment agnostic, allowing the same plugins to operate transparently over local filesystems, sandboxes, remote APIs, or other runtime environments.

### 3.1 Key Capability Seams

| Seam (Cordis Service Key) | Purpose | Primary Implementation | Key Consumers |
|---------------------------|---------|------------------------|---------------|
| `ctx.llm` | LLM Provider Abstraction | `llm-deepseek`, `llm-pi-ai` | `agent-loop`, `compaction-basic` |
| `ctx.fs` | Filesystem Access | `fs-local` | `tool-fs`, `agent-instructions` |
| `ctx.tools` | Tool Registry & Execution | `tools` | `agent-loop`, `subagent` |
| `ctx.agents` | Agent Registry & Lifecycle | `agent` | `api-gateway`, `acp` |
| `ctx.systemPrompt` | Prompt Assembly & Injection | `system-prompt` | `agent-loop` |

Sources:
- `[docs/config-catalog.md:15-56]()`
- `[docs/module-graph.md:40-49]()`

---

### Diagram 2: Capability Seam Pattern — Mapping User Intent to Abstracted Code Entities

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserIntent["UserInstructionOrTask"]
    ToolOperation["RequestedToolOrFsOperation"]
  end

  subgraph "CodeEntitySpace"
    Ctx["CordisContext\n(vendor/cordis)"]
    LlmSeam["LlmRuntimeService\n(packages/llm/llm)"]
    ToolSeam["ToolRuntimeService\n(packages/core/tools)"]
    FsSeam["FsRuntimeService\n(packages/fs/fs-local)"]
    
    Ctx --> LlmSeam
    Ctx --> ToolSeam
    Ctx --> FsSeam
    
    LlmSeam --> ImplDeepseek["LlmDeepseekAdapter\n(packages/llm/llm-deepseek)"]
    ToolSeam --> ImplTools["ToolRegistry\n(packages/core/tools)"]
    FsSeam --> ImplFs["FsLocalImplementation\n(packages/fs/fs-local)"]
  end

  UserIntent --> LlmSeam
  ToolOperation --> ToolSeam
  ToolOperation --> FsSeam
```

This diagram shows that user or agent instructions (natural language) map to invocation of abstracted capability seams via the Cordis context, which then dispatch to runtime implementations in the codebase.

Sources:
- `[docs/config-catalog.md:15-56]()`
- `[docs/module-graph.md:40-49]()`

---

## 4. Event Producer-Consumer Map & Data Flow

Harness packages communicate strictly via events declared on the Cordis context, enabling loosely coupled and extensible integration. The complete matrix of producers and consumers is automatically verified during doc sync (`[docs/event-producer-consumer.md:4-30]()`).

### 4.1 Event Producer-Consumer Matrix Highlights

| Event | Mode | Producer Package | Consumer Packages (Listeners) |
|---|---|---|---|
| `agent/inbox/inserted` | `emit` | `agent-loop` | `goal-round-driver`, `subagent` |
| `agent/request-error` | `waterfall` | `agent-loop` | `compaction-basic`, `llm-retry` |
| `agent/pre-step` | `waterfall` | `agent-loop` | `agent-instructions`, `time-context`, `plan-mode`, `tool-skill` |
| `agent/status` | `emit` | `agent-loop` | `agent`, `goal-round-driver`, `session-controller` |
| `agent/assistant-stream` | `emit` | `agent-loop` | `headless`, `session-controller` |

Sources:
- `[docs/event-producer-consumer.md:8-30]()`

---

### 4.2 Data Flow: Tool Execution Seam & Event Interception

The invocation and execution of a tool by an agent proceeds through well-defined event waterfalls using the `tools` capability seam:

1. The `agent-loop` detects tool call requests extracted from streaming LLM output.
2. The `tools/pre-execute` waterfall runs, where interceptors like `hooks-codex` or `hooks-claude-code` can inspect or modify the call parameters.
3. The tool registry dispatches to the concrete tool implementation, which may reach into environment seams like `ctx.fs` or `ctx.shell`.
4. After execution, the `tools/post-execute` waterfall processes results for cleanup or enrichment.
5. Execution outcome events are recorded and published through the session log for consistent replay or auditing.

Sources:
- `[docs/event-producer-consumer.md:8-30]()`
- `[packages/extensions/tool-cordis/src/api-catalog.ts:15-48]()`

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.i18n.yaml](docs/architecture.i18n.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh.md](docs/architecture.zh.md)
- [docs/subsystems/core.i18n.yaml](docs/subsystems/core.i18n.yaml)
- [docs/subsystems/core.md](docs/subsystems/core.md)
- [docs/subsystems/core.zh.md](docs/subsystems/core.zh.md)
- [packages/core/agent-loop/README.i18n.yaml](packages/core/agent-loop/README.i18n.yaml)
- [packages/core/agent-loop/README.md](packages/core/agent-loop/README.md)
- [packages/core/agent-loop/README.zh.md](packages/core/agent-loop/README.zh.md)
- [packages/core/agent-loop/src/agent.ts](packages/core/agent-loop/src/agent.ts)
- [packages/core/agent-loop/src/index.ts](packages/core/agent-loop/src/index.ts)
- [packages/core/agent-loop/tests/agent.spec.ts](packages/core/agent-loop/tests/agent.spec.ts)
- [packages/core/agent-loop/tests/cancel.spec.ts](packages/core/agent-loop/tests/cancel.spec.ts)
- [packages/core/agent-loop/tests/config-session-id.spec.ts](packages/core/agent-loop/tests/config-session-id.spec.ts)
- [packages/core/agent-loop/tests/contract-regressions.spec.ts](packages/core/agent-loop/tests/contract-regressions.spec.ts)
- [packages/core/agent-loop/tests/coverage-edges.spec.ts](packages/core/agent-loop/tests/coverage-edges.spec.ts)
- [packages/core/agent-loop/tests/interception.spec.ts](packages/core/agent-loop/tests/interception.spec.ts)
- [packages/core/agent-loop/tests/loop.spec.ts](packages/core/agent-loop/tests/loop.spec.ts)
- [packages/core/agent-loop/tests/resume.spec.ts](packages/core/agent-loop/tests/resume.spec.ts)
- [packages/core/agent-loop/tests/scope-lifecycle.spec.ts](packages/core/agent-loop/tests/scope-lifecycle.spec.ts)
- [packages/core/agent/README.i18n.yaml](packages/core/agent/README.i18n.yaml)
- [packages/core/agent/README.md](packages/core/agent/README.md)
- [packages/core/agent/README.zh.md](packages/core/agent/README.zh.md)
- [packages/core/agent/src/index.ts](packages/core/agent/src/index.ts)
- [packages/core/agent/src/types.ts](packages/core/agent/src/types.ts)
- [packages/core/agent/tests/agent.spec.ts](packages/core/agent/tests/agent.spec.ts)

</details>



The Agent System is the core orchestration layer of DeepSeek Harness (`dsh`) `[packages/core/agent/src/types.ts:15-46]()`. It manages the lifecycle, creation, driving, conversation turn progression, and tool execution of autonomous agents within the modular, plugin-driven Cordis framework `[packages/core/agent-loop/src/agent.ts:70-160]()`. This system operates by composing durable session logs, live agent handles, scoped contexts, and event-driven workflows `[docs/architecture.md:74-87]()`.

This page provides a high-level overview of the key components and their relationships in the agent system. As a parent page, it summarizes subsystems and links to child pages for deep technical dives:
- [Agent Loop & Lifecycle](#3.1) — Deep dive into `ReactLoopAgent`: turn/step state machine, inbox management, cancellation, epoch headers, maintenance mode, and publication transactions.
- [Tool Registry & Execution Pipeline](#3.2) — Covers `ToolRuntime`: tool registration, pre/execute/post waterfall, Code Mode (`run_code` + SDK generation), scheduling, and SDK rendering.
- [Session Log & Persistence](#3.3) — Explains the append-only `SessionEvent` log, Surface projection, `deriveMessages()`, forking/lineage, and persistence backends.
- [Subagent Orchestration](#3.4) — How parent agents delegate to child agents: one-shot vs. continuable, in-process vs. out-of-process drivers (ACP, Codex, Claude Code, DSH SDK).
- [LLM Adapters & Streaming](#3.5) — The `LlmRuntime` seam, adapter registration, streaming protocol, retry policies, and token metering.
- [Context Compaction, Spill & Storage](#3.6) — Strategies for long conversations, compaction, spill subsystem, and the domain key-value layer.

---

## Core Components & Entity Mapping

At the heart of the agent system are agents modeled as turn-based state machines `[packages/core/agent-loop/src/agent.ts:18-37]()`. A **Turn** may consist of zero or more **Steps**, where each step typically corresponds to an LLM request and tool-call execution `[packages/core/agent-loop/README.md:11-94]()`. This flow is recorded in the durable session log and projected live for UI, plugins, and orchestrators `[docs/architecture.md:59-64]()`.

Key packages and services orchestrate the agent lifecycle and execution:

| Service / Class | Context Key | Responsibility |
|-----------------|-------------|----------------|
| `AgentRegistry` (`@deepseek-ai/dsh-agent`) `[packages/core/agent/src/types.ts:15-46]()` | `ctx.agents` | Provides live agent handles and registry. Manages creation, resuming, cancellation, and event observability for agents. |
| `AgentLoop` (`@deepseek-ai/dsh-agent-loop`) `[packages/core/agent-loop/README.md:26-38]()` | `ctx.agentLoop` | Implements the default agent driver—the event loop driving turns, steps, and requests. |
| `ReactLoopAgent` (`@deepseek-ai/dsh-agent-loop/src/agent.ts`) `[packages/core/agent-loop/src/agent.ts:98-138]()` | N/A | Concrete `Agent` implementation driving turn/step state machine, inbox management, and interaction with system prompt and runtime context projections. |
| `ReactLoopInbox` | N/A | Manages pending message queues (`next-turn` and `next-step`) for the agent `[packages/core/agent-loop/src/agent.ts:132-132]()`. |
| `Scope` (`@deepseek-ai/dsh-scope`) | Library, no key | Agent-scoped registrations and lifecycles supporting per-agent isolated registrations of tools, prompt sections, and listeners `[docs/architecture.md:64-64]()`. |

Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentInstance["Agent Instance"]
        AgentLifecycle["Agent Lifecycle Turn Step"]
        AgentInbox["Agent Inbox pending messages"]
        ExecutionScope["Execution Scope Scoped Registrations"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ReactLoopAgent["ReactLoopAgent"]
        AgentRegistry["AgentRegistry"]
        AgentEventDispatch["AgentEventDispatch"]
        AgentHandle["AgentHandle"]
        ReactLoopInbox["ReactLoopInbox"]
        ScopeInstance["Scope"]
    end

    AgentInstance --- ReactLoopAgent
    AgentInstance --- AgentRegistry
    AgentLifecycle --- AgentEventDispatch
    AgentLifecycle --- AgentHandle
    AgentInbox --- ReactLoopInbox
    ExecutionScope --- ScopeInstance
```
Sources: `[packages/core/agent-loop/src/agent.ts:98-169]()`, `[packages/core/agent/src/types.ts:15-46]()`, `[packages/core/agent/README.md:28-67]()`, `[docs/architecture.md:74-87]()`

---

## 3.1 Agent Loop & Lifecycle

The `@deepseek-ai/dsh-agent-loop` package implements the default agent lifecycle driver, realized primarily by the `ReactLoopAgent` class `[packages/core/agent-loop/src/agent.ts:98-138]()`. This driver manages session creation/resumption, turn/step state machines, pending inputs in per-agent inboxes (`next-turn` and `next-step`), prompt assemblies, and lifecycle execution flows `[packages/core/agent-loop/README.md:59-71]()`.

For detailed implementation specifics, see [Agent Loop & Lifecycle](#3.1).

Sources: `[docs/architecture.md:74-101]()`, `[packages/core/agent-loop/src/agent.ts:70-160]()`, `[packages/core/agent-loop/README.md:11-94]()`

---

## 3.2 Tool Registry & Execution Pipeline

Central to agent capabilities is the tool execution pipeline managed by the `ToolRuntime` service (`ctx.tools`) `[docs/architecture.md:61-61]()`. It provides tool scoping, a guarded pre/execute/post waterfall hook lifecycle, parallel execution limits (`maxParallelToolCalls`), and "Code Mode" capabilities `[packages/core/agent-loop/tests/contract-regressions.spec.ts:99-105]()`.

For full functional and configuration details, see [Tool Registry & Execution Pipeline](#3.2).

Sources: `[docs/architecture.md:65-65]()`, `[packages/core/agent-loop/README.md:73-74]()`, `[packages/core/agent-loop/tests/contract-regressions.spec.ts:99-105]()`

---

## 3.3 Session Log & Persistence

The session log, managed by the `SessionStore` (`ctx.sessions`), acts as the single source of truth for conversation state and tool outcomes `[docs/architecture.md:59-59]()`. It records an append-only log of `SessionEvent` items and projects live views via `deriveMessages()` `[packages/core/agent/src/types.ts:89-104]()`.

See [Session Log & Persistence](#3.3) for persistence backends (JSONL, SQLite) and lineage management.

Sources: `[docs/architecture.md:61-64]()`, `[docs/architecture.md:68-71]()`, `[packages/core/agent-loop/src/inbox.ts:10-40]()`

---

## 3.4 Subagent Orchestration

Delegation and teamwork are handled through the subagent orchestration subsystem, allowing agents to manage child agents with flexible lifecycles, whether one-shot or continuable across in-process or out-of-process drivers (ACP, Codex, Claude Code, DSH SDK) `[packages/core/agent/README.md:30-33]()`.

For a deeper understanding, see [Subagent Orchestration](#3.4).

Sources: `[packages/core/agent/README.md:28-35]()`

---

## 3.5 LLM Adapters & Streaming

The `LlmRuntime` seam (`ctx.llm`) abstracts model heterogeneity `[docs/architecture.md:65-65]()`. It manages adapter registration, prompt preparation, streaming chunk/block assembly, retry policies, and token metering `[packages/core/agent-loop/tests/loop.spec.ts:103-111]()`.

Consult [LLM Adapters & Streaming](#3.5) for detailed adapter lifecycles.

Sources: `[docs/architecture.md:60-62]()`, `[packages/core/agent-loop/src/agent.ts:19-28]()`, `[packages/core/agent-loop/tests/loop.spec.ts:103-111]()`

---

## 3.6 Context Compaction, Spill & Storage

To keep long conversations within context window limits, the agent system incorporates compaction strategies (`basic`, `image-offload`, `tool-result-pruner`), the `/compact` command, spill subsystems for oversized payloads, and a domain key-value storage layer `[docs/architecture.md:59-65]()`.

For full details, see [Context Compaction, Spill & Storage](#3.6).

Sources: `[docs/architecture.md:59-65]()`

---

## Service Interaction & Execution Mapping

Diagram: Execution Flow to Code Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Execution Concept Space"]
        PromptAssembly["Prompt & Context Assembly"]
        HistoryDerivation["Conversation History Derivation"]
        ModelStreaming["Model Response Streaming"]
        ToolExecution["Tool Guarded Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SystemPromptProjection["SystemPromptProjection"]
        SessionStore["SessionStore"]
        LlmRuntime["LlmRuntime"]
        ToolRuntime["ToolRuntime"]
        ReactLoopAgent["ReactLoopAgent"]
    end

    PromptAssembly --- SystemPromptProjection
    HistoryDerivation --- SessionStore
    ModelStreaming --- LlmRuntime
    ToolExecution --- ToolRuntime
    ReactLoopAgent --- SystemPromptProjection
    ReactLoopAgent --- SessionStore
    ReactLoopAgent --- LlmRuntime
    ReactLoopAgent --- ToolRuntime
```
Sources: `[packages/core/agent-loop/src/agent.ts:18-37]()`, `[packages/core/agent-loop/README.md:11-76]()`, `[docs/architecture.md:74-102]()`

---

# See Also

- [Agent Loop & Lifecycle](#3.1)
- [Tool Registry & Execution Pipeline](#3.2)
- [Session Log & Persistence](#3.3)
- [Subagent Orchestration](#3.4)
- [LLM Adapters & Streaming](#3.5)
- [Context Compaction, Spill & Storage](#3.6)

---
Sources:
- `docs/architecture.md:3-102`
- `packages/core/agent-loop/src/agent.ts:1-171`
- `packages/core/agent-loop/README.md:1-94`
- `packages/core/agent/src/types.ts:1-56`

---

# Page: Agent Loop & Lifecycle

# Agent Loop & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.i18n.yaml](docs/architecture.i18n.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh.md](docs/architecture.zh.md)
- [docs/subsystems/core.i18n.yaml](docs/subsystems/core.i18n.yaml)
- [docs/subsystems/core.md](docs/subsystems/core.md)
- [docs/subsystems/core.zh.md](docs/subsystems/core.zh.md)
- [packages/core/agent-loop/README.i18n.yaml](packages/core/agent-loop/README.i18n.yaml)
- [packages/core/agent-loop/README.md](packages/core/agent-loop/README.md)
- [packages/core/agent-loop/README.zh.md](packages/core/agent-loop/README.zh.md)
- [packages/core/agent-loop/src/agent.ts](packages/core/agent-loop/src/agent.ts)
- [packages/core/agent-loop/src/index.ts](packages/core/agent-loop/src/index.ts)
- [packages/core/agent-loop/tests/agent.spec.ts](packages/core/agent-loop/tests/agent.spec.ts)
- [packages/core/agent-loop/tests/cancel.spec.ts](packages/core/agent-loop/tests/cancel.spec.ts)
- [packages/core/agent-loop/tests/config-session-id.spec.ts](packages/core/agent-loop/tests/config-session-id.spec.ts)
- [packages/core/agent-loop/tests/contract-regressions.spec.ts](packages/core/agent-loop/tests/contract-regressions.spec.ts)
- [packages/core/agent-loop/tests/coverage-edges.spec.ts](packages/core/agent-loop/tests/coverage-edges.spec.ts)
- [packages/core/agent-loop/tests/interception.spec.ts](packages/core/agent-loop/tests/interception.spec.ts)
- [packages/core/agent-loop/tests/loop.spec.ts](packages/core/agent-loop/tests/loop.spec.ts)
- [packages/core/agent-loop/tests/resume.spec.ts](packages/core/agent-loop/tests/resume.spec.ts)
- [packages/core/agent-loop/tests/scope-lifecycle.spec.ts](packages/core/agent-loop/tests/scope-lifecycle.spec.ts)
- [packages/core/agent-loop/tests/tool-order.spec.ts](packages/core/agent-loop/tests/tool-order.spec.ts)
- [packages/core/agent/README.i18n.yaml](packages/core/agent/README.i18n.yaml)
- [packages/core/agent/README.md](packages/core/agent/README.md)
- [packages/core/agent/README.zh.md](packages/core/agent/README.zh.md)
- [packages/core/agent/src/index.ts](packages/core/agent/src/index.ts)
- [packages/core/agent/src/types.ts](packages/core/agent/src/types.ts)
- [packages/core/agent/tests/agent.spec.ts](packages/core/agent/tests/agent.spec.ts)
- [packages/core/system-prompt/README.i18n.yaml](packages/core/system-prompt/README.i18n.yaml)
- [packages/core/system-prompt/README.md](packages/core/system-prompt/README.md)
- [packages/core/system-prompt/README.zh.md](packages/core/system-prompt/README.zh.md)
- [packages/core/system-prompt/src/index.ts](packages/core/system-prompt/src/index.ts)
- [packages/core/system-prompt/tests/scoped.spec.ts](packages/core/system-prompt/tests/scoped.spec.ts)
- [packages/core/system-prompt/tests/system-prompt.spec.ts](packages/core/system-prompt/tests/system-prompt.spec.ts)
- [packages/core/system-prompt/tests/tool-order.spec.ts](packages/core/system-prompt/tests/tool-order.spec.ts)
- [packages/core/tools/tests/scoped.spec.ts](packages/core/tools/tests/scoped.spec.ts)

</details>



This page provides a deep technical dive into the `ReactLoopAgent` implementation within DeepSeek Harness (`dsh`), covering its internal turn/step state machine, inbox management, cancellation protocols, maintenance mode, epoch headers for request consistency, and publication transaction patterns [packages/core/agent-loop/src/agent.ts:68-170](), [packages/core/agent-loop/src/index.ts:96-146]().

---

## Overview of ReactLoopAgent

The `ReactLoopAgent` class serves as the default concrete agent driver in `dsh`, fulfilling the public `Agent` contract [packages/core/agent-loop/src/agent.ts:72](). It handles the complete lifecycle of an execution session from message intake through model requests and tool execution loops [packages/core/agent-loop/src/agent.ts:72-112]().

Key architectural characteristics include:
- Consumes incoming user messages via an append-only `ReactLoopInbox` instance backed by session projections that reflect `agent/inbox/spliced` events [packages/core/agent-loop/src/agent.ts:36,99-106]().
- Manages conversation progress across discrete `turn` and `step` boundaries, materialized as durable session log events `turn/start`, `turn/end`, `step/start`, and `step/end` [docs/architecture.zh.md:86-107]().
- Uses Cordis event taxonomies for plugin-based observation and extension, emitting `agent/*` domain events such as `agent/pre-step`, `agent/request`, `agent/assistant-stream`, and `agent/turn-stopping` [docs/architecture.md:11-14]().
- Implements cooperative cancellation of active turns and queued input via `AbortController` signals passing JSON-safe cancellation causes [packages/core/agent-loop/src/agent.ts:79-94,149-155]().
- Supports a dedicated maintenance mode to run exclusive background jobs, pausing main loop execution, latching wake requests during maintenance [packages/core/agent-loop/src/agent.ts:44-50,157-174]().

### Natural Language to Code Entity Relationship for ReactLoopAgent

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_MessageArrival["User Message Arrival"]
    NL_TurnStep["Turn & Step Lifecycle"]
    NL_Cancel["Cancellation & Maintenance"]
    NL_Publication["Agent Publication & Lifecycle"]
  end

  subgraph "Code Entity Space"
    Code_Inbox["ReactLoopInbox packages/core/agent-loop/src/inbox.ts"]
    Code_StateMachine["ReactLoopAgent.phase packages/core/agent-loop/src/agent.ts"]
    Code_Cancellation["cancel, AbortController packages/core/agent-loop/src/agent.ts"]
    Code_Maintenance["runMaintenance packages/core/agent-loop/src/agent.ts"]
    Code_Publication["Agent Creation/Registration packages/core/agent-loop/src/index.ts"]
    Code_Events["agent/* Events via AgentEventDispatch"]
  end

  NL_MessageArrival --> Code_Inbox
  NL_TurnStep --> Code_StateMachine
  NL_Cancel --> Code_Cancellation
  NL_Cancel --> Code_Maintenance
  NL_Publication --> Code_Publication
  Code_StateMachine --> Code_Events
  Code_Publication --> Code_Events
```

Sources:
- [docs/architecture.md:11-14]()
- [docs/architecture.zh.md:86-107]()
- [packages/core/agent-loop/src/agent.ts:35-50]()
- [packages/core/agent-loop/src/agent.ts:72-112]()
- [packages/core/agent-loop/src/index.ts:96-146]()

---

## Turn/Step State Machine

### Concepts
- **Turn:** A logical conversation segment spanning zero or more steps. A turn opens when the first input message is claimed and closes when no further work remains owed, coordinated by durable `turn/start` and `turn/end` events [docs/architecture.zh.md:86-107]().
- **Step:** A single request-response cycle with the LLM, including execution of any called tools; bound by `step/start` and `step/end` events [docs/architecture.zh.md:86-107]().

### Internal State Phases
`ReactLoopAgent` manages its lifecycle via a private `phase` variable representing one of three discriminated states [packages/core/agent-loop/src/agent.ts:41-50]():
- `idle`: Waiting passively for new input or maintenance wakes.
- `maintenance`: Running an exclusive maintenance job. Incoming wake requests during maintenance are latched and deferred.
- `running`: Actively processing a turn and step, including message intake, model requests, streaming, and tool execution.

### Agent Phase State Machine

```mermaid
stateDiagram-v2
    direction TB
    idle["idle"] --> running["running"] : "wakeDriver() / send(wakeup=true)"
    idle --> maintenance["maintenance"] : "runMaintenance(job)"
    running --> idle["idle"] : "turn/end"
    maintenance --> idle["idle"] : "maintenance job completion"
    maintenance --> running : "wakeup latched (wakeRequested = true)"
    running --> running : "next step / tool results"
```

Sources:
- [docs/architecture.zh.md:86-107]()
- [packages/core/agent-loop/src/agent.ts:41-50]()
- [packages/core/agent-loop/src/agent.ts:74]()
- [packages/core/agent-loop/src/agent.ts:157-174]()

---

## Inbox Management: Followup, Steer, Inject

`ReactLoopAgent` manages input via a strongly consistent durable inbox implemented by `ReactLoopInbox` [packages/core/agent-loop/src/agent.ts:36,99-106](). This inbox tracks two distinct message queues reflected as session projections, modifiable only via normalized splice operations recorded as `agent/inbox/spliced` session events [packages/core/agent-loop/README.md:71]().

### Inbox Targets
- `next-turn`: Messages intended to start a new conversation turn [packages/core/agent/src/types.ts:39]().
- `next-step`: Messages targeted at the next step inside the current turn [packages/core/agent/src/types.ts:39]().

### Public Input API

| Method | Inbox Target | Wakes Driver? | Description |
|---|---|---|---|
| `followup()` | `next-turn` | Yes | Queue a message for the next conversation turn [packages/core/agent/README.md:47]() |
| `steer()` | `next-step` | Yes | Queue a message for insertion at the next step of ongoing turn [packages/core/agent/README.md:47]() |
| `inject()` | `next-step` | No | Injects model-facing context messages without waking the driver [packages/core/agent/README.md:47]() |

All methods enqueue messages into the inbox via the `splice()` function, which normalizes all inserts, edits, and removals into `agent/inbox/spliced` events to preserve durability and enable live projections [packages/core/agent-loop/src/agent.ts:128-171]().

Sources:
- [packages/core/agent-loop/README.md:71]()
- [packages/core/agent-loop/src/agent.ts:128-171]()
- [packages/core/agent/src/types.ts:39-45]()

---

## Execution Lifecycle (Turn Flow)

The agent orchestrates a turn and step lifecycle with strict sequencing to assemble prompts, submit model requests, stream responses, perform tool execution, and log all facts durably [docs/architecture.zh.md:84-110](), [packages/core/agent-loop/src/agent.ts:39]().

### Turn & Step Flow Summary
1. **Turn Start**: Claim `next-step` input plus one queued `next-turn` message [docs/architecture.zh.md:88-89]().
2. **Prompt Assembly**: Build system prompt, tool schemas, and runtime context projections. Assemble full prompt history with `assembleContextFor()` [packages/core/agent-loop/src/agent.ts:31-33]().
3. **Pre-Step Decision**: Emit synchronous waterfall `agent/pre-step` to accept, reject, or rewrite the input batch [docs/architecture.zh.md:90-93]().
4. **Step Start**: Log `step/start`, commit `agent/request` event with the resolved LLM call configuration, and append accepted user messages [docs/architecture.zh.md:94-97]().
5. **Model Request**: Issue streaming request to the LLM adapter via `ctx.llm.prepareCall()` and `ctx.llm.stream()` [docs/architecture.zh.md:95,100]().
6. **Stream Processing**: Emit `agent/assistant-stream` lifecycle events to signal start, chunks, and completion of output [docs/architecture.zh.md:100-102]().
7. **Tool Execution**: Execute called tools through guarded pre/execute/post waterfalls (`tools/pre-execute`, `tools/execute`, `tools/post-execute`) [docs/architecture.zh.md:103]().
8. **Step End**: Log `step/end` event. If more owed work or input arrives, continue next step; otherwise, emit `agent/turn-stopping` and close turn with `turn/end` [docs/architecture.zh.md:104-107]().

### Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Turn["Start a Conversation Turn"]
        NL_Prompt["Assemble Prompt & Tool Schemas"]
        NL_PreStep["agent/pre-step Waterfall"]
        NL_Request["Invoke Language Model"]
        NL_Stream["Stream LLM Output agent/assistant-stream"]
        NL_Tools["Execute Guarded Tool Calls tools/pre-execute -> execute -> post-execute"]
        NL_StepEnd["Close Step step/end"]
        NL_TurnEnd["Close Turn agent/turn-stopping -> turn/end"]
    end

    subgraph "Code Entity Space"
        ReactLoopAgent["ReactLoopAgent packages/core/agent-loop/src/agent.ts"]
        AssembleContext["SystemPromptProjection + assembleContextFor()"]
        AgentEvents["agent/* Events agent/pre-step, agent/request, etc"]
        LlmRuntime["ctx.llm.stream() packages/llm/llm"]
        ToolCalls["executeToolCalls() packages/core/agent-loop/src/tool-calls.ts"]
    end

    NL_Turn --> ReactLoopAgent
    NL_Prompt --> AssembleContext
    AssembleContext --> AgentEvents
    NL_PreStep --> AgentEvents
    NL_Request --> AgentEvents
    AgentEvents --> LlmRuntime
    LlmRuntime --> NL_Stream
    NL_Stream --> AgentEvents
    NL_Stream --> ToolCalls
    ToolCalls --> NL_StepEnd
    NL_StepEnd --> NL_TurnEnd
```

Sources:
- [docs/architecture.zh.md:84-110]()
- [packages/core/agent-loop/src/agent.ts:31-40]()
- [packages/core/agent-loop/src/agent.ts:103-106]()

---

## Cancellation & Maintenance Mechanics

### Cooperative Cancellation via `cancel()`
The `ReactLoopAgent` provides a cancellation API that aborts current turn activities and clears or optionally preserves the inbox [packages/core/agent-loop/src/agent.ts:149-171]().

Cancellation uses an `AbortController` signal per turn, which aborts ongoing LLM streams and tool execution. Internally, `cancel()`:
- Aborts the active abort signal with a JSON-safe cancellation cause sanitized by `abortedCancelCause()` [packages/core/agent-loop/src/agent.ts:79-95]().
- Clears inbox messages unless `keepInbox` option is set [packages/core/agent-loop/README.md:75]().
- Emits `agent/inbox` events reflecting removals with `outcome: 'canceled'` [packages/core/agent/src/types.ts:101]().
- Allows application code to distinguish if cancellation was triggered by user, parent, hook, or disposal [packages/core/agent-loop/src/agent.ts:79-95]().

### Maintenance Mode via `runMaintenance()`
The agent supports an exclusive maintenance mode to run background jobs without concurrency conflicts [packages/core/agent-loop/src/agent.ts:44-50,157-174]():
- When invoked, the agent enters a `maintenance` phase with a dedicated abort controller.
- Incoming wake requests during maintenance do not start turns immediately but are latched.
- After maintenance completes successfully, if wake requests were latched, the agent transitions to running with a wakeup call.

Sources:
- [packages/core/agent-loop/src/agent.ts:80-95]()
- [packages/core/agent-loop/src/agent.ts:149-174]()
- [packages/core/agent-loop/tests/cancel.spec.ts:62-145]()

---

## Epoch Headers & Publication Transaction Pattern

### Epoch Headers: Anchoring Model Requests
Each model request starts with an immutable `EpochHeader` capturing the exact resolved call configuration and adapter defaults at that request time to ensure stable replay [packages/core/agent-loop/src/agent.ts:63-70]().
- Adapter default fields like `reasoningEffort` or `maxTokens` are removed from proposals before pre-step listeners revise to re-resolve them, preserving protocol correctness [packages/core/agent-loop/src/agent.ts:64-70]().
- The header is durably appended as a `request/header` event in the session log [packages/core/agent-loop/README.md:92]().
- `request/context` events capture provider, model, and context window, but only logged when changed [packages/core/agent-loop/README.md:92-93]().

### Atomic Publication Transaction for Agent Lifecycle
Agent creation and session registration utilize an atomic publish pattern [packages/core/agent-loop/src/index.ts:96-146]():
1. **Preparation**: Instantiate a `ReactLoopAgent` with scoped context, create a new or resume an existing session without publishing [packages/core/agent-loop/README.md:61]().
2. **Setup**: Run the optional user-supplied `setup(agentCtx, agent)` callback that configures tools, prompts, and listeners scoped to the agent [packages/core/agent/README.md:43]().
3. **Publication**: Atomically publish the agent's session to `ctx.sessions` and register the agent instance in `ctx.agents`. Duplicate session detection disallows multiple agents sharing the same session [packages/core/agent-loop/tests/config-session-id.spec.ts:112-129]().
4. **Teardown**: Disposing the agent aborts loops, unregisters events, disposes the scope, and removes it from registries, ensuring resource cleanup [packages/core/agent/README.md:40]().

### Agent & Registry Interaction Diagram

```mermaid
graph LR
    subgraph "Registry Space"
        AgentRegistry["AgentRegistry ctx.agents"]
        SessionStore["SessionStore ctx.sessions"]
    end

    subgraph "Agent Instance Space"
        ReactLoopAgent["ReactLoopAgent"]
        AgentScope["Scope ctx.scope"]
        ReactLoopInbox["ReactLoopInbox"]
        Dispatcher["AgentEventDispatch agent/* events"]
    end

    AgentRegistry -->|"tracks live agent instance"| ReactLoopAgent
    SessionStore -->|"persists session/event log"| ReactLoopAgent
    ReactLoopAgent -->|"owns"| AgentScope
    ReactLoopAgent -->|"owns"| ReactLoopInbox
    ReactLoopAgent -->|"emits"| Dispatcher
```

Sources:
- [packages/core/agent-loop/README.md:61]()
- [packages/core/agent-loop/README.md:92-94]()
- [packages/core/agent-loop/src/agent.ts:63-70]()
- [packages/core/agent-loop/src/agent.ts:96-112]()
- [packages/core/agent-loop/src/index.ts:96-146]()
- [packages/core/agent-loop/tests/config-session-id.spec.ts:112-129]()

---

# Summary

The `ReactLoopAgent` implements the core conversational lifecycle inside DeepSeek Harness using:
- A well-defined finite state machine that manages `idle`, `maintenance`, and `running` phases [packages/core/agent-loop/src/agent.ts:41-50]().
- A durable inbox based on recorded session events for consistent user and steering input management [packages/core/agent/src/types.ts:95-103]().
- A detailed turn and step lifecycle handing prompt assembly, model invocation, streaming, tool execution, and rich event hooks [docs/architecture.zh.md:84-110]().
- Cooperative cancellation and robust management of asynchronous LLM streaming and tool calls [packages/core/agent-loop/src/agent.ts:79-95]().
- Atomic transaction patterns for creation, publication, and teardown of agents to guarantee consistent system state [packages/core/agent-loop/src/index.ts:96-146]().

---

# Additional References
- For detailed implementation and dispatch logic of `ReactLoopAgent`, see [packages/core/agent-loop/src/agent.ts:68-170]().
- For agent creation, lifecycle orchestration, and projection definitions, see [packages/core/agent-loop/src/index.ts:96-146]().
- For inbox projections and message type declarations, see [packages/core/agent/src/types.ts:38-70]().

---

# Page: Tool Registry & Execution Pipeline

# Tool Registry & Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-11-09-explicit-ptc-output.i18n.yaml](.agents/notes/implemented/architecture/2026-11-09-explicit-ptc-output.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-11-09-explicit-ptc-output.md](.agents/notes/implemented/architecture/2026-11-09-explicit-ptc-output.md)
- [.agents/notes/implemented/architecture/2026-11-09-explicit-ptc-output.zh.md](.agents/notes/implemented/architecture/2026-11-09-explicit-ptc-output.zh.md)
- [.agents/notes/implemented/architecture/2026-11-09-retained-ptc-scoped-repl.i18n.yaml](.agents/notes/implemented/architecture/2026-11-09-retained-ptc-scoped-repl.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-11-09-retained-ptc-scoped-repl.md](.agents/notes/implemented/architecture/2026-11-09-retained-ptc-scoped-repl.md)
- [.agents/notes/implemented/architecture/2026-11-09-retained-ptc-scoped-repl.zh.md](.agents/notes/implemented/architecture/2026-11-09-retained-ptc-scoped-repl.zh.md)
- [.agents/skills/dsh-error-handling/SKILL.md](.agents/skills/dsh-error-handling/SKILL.md)
- [.agents/skills/dsh-error-handling/references/error-codes.md](.agents/skills/dsh-error-handling/references/error-codes.md)
- [docs/cookbook/adding-a-tool.i18n.yaml](docs/cookbook/adding-a-tool.i18n.yaml)
- [docs/cookbook/adding-a-tool.md](docs/cookbook/adding-a-tool.md)
- [docs/cookbook/adding-a-tool.zh.md](docs/cookbook/adding-a-tool.zh.md)
- [docs/cookbook/extension-cookbook.i18n.yaml](docs/cookbook/extension-cookbook.i18n.yaml)
- [docs/cookbook/extension-cookbook.md](docs/cookbook/extension-cookbook.md)
- [docs/cookbook/extension-cookbook.zh.md](docs/cookbook/extension-cookbook.zh.md)
- [docs/subsystems/tools.i18n.yaml](docs/subsystems/tools.i18n.yaml)
- [docs/subsystems/tools.md](docs/subsystems/tools.md)
- [docs/subsystems/tools.zh.md](docs/subsystems/tools.zh.md)
- [docs/tool-catalog.i18n.yaml](docs/tool-catalog.i18n.yaml)
- [docs/tool-catalog.md](docs/tool-catalog.md)
- [docs/tool-catalog.zh.md](docs/tool-catalog.zh.md)
- [docs/upgrade-guide/v0.2.2-rc.1/ptc-inspect-output/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-rc.1/ptc-inspect-output/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-rc.1/ptc-inspect-output/guide.md](docs/upgrade-guide/v0.2.2-rc.1/ptc-inspect-output/guide.md)
- [docs/upgrade-guide/v0.2.2-rc.1/ptc-inspect-output/guide.zh.md](docs/upgrade-guide/v0.2.2-rc.1/ptc-inspect-output/guide.zh.md)
- [docs/upgrade-guide/v0.2.2-rc.2/python-ptc-removal/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-rc.2/python-ptc-removal/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-rc.2/python-ptc-removal/guide.md](docs/upgrade-guide/v0.2.2-rc.2/python-ptc-removal/guide.md)
- [docs/upgrade-guide/v0.2.2-rc.2/python-ptc-removal/guide.zh.md](docs/upgrade-guide/v0.2.2-rc.2/python-ptc-removal/guide.zh.md)
- [packages/core/agent-tool-presentation/README.i18n.yaml](packages/core/agent-tool-presentation/README.i18n.yaml)
- [packages/core/agent-tool-presentation/README.md](packages/core/agent-tool-presentation/README.md)
- [packages/core/agent-tool-presentation/README.zh.md](packages/core/agent-tool-presentation/README.zh.md)
- [packages/core/tool-executor-ptc/README.i18n.yaml](packages/core/tool-executor-ptc/README.i18n.yaml)
- [packages/core/tool-executor-ptc/README.md](packages/core/tool-executor-ptc/README.md)
- [packages/core/tool-executor-ptc/README.zh.md](packages/core/tool-executor-ptc/README.zh.md)
- [packages/core/tool-executor-ptc/src/config.ts](packages/core/tool-executor-ptc/src/config.ts)
- [packages/core/tool-executor-ptc/src/errors.ts](packages/core/tool-executor-ptc/src/errors.ts)
- [packages/core/tool-executor-ptc/src/index.ts](packages/core/tool-executor-ptc/src/index.ts)
- [packages/core/tool-executor-ptc/src/ptc-calls.ts](packages/core/tool-executor-ptc/src/ptc-calls.ts)
- [packages/core/tool-executor-ptc/src/ptc.ts](packages/core/tool-executor-ptc/src/ptc.ts)
- [packages/core/tool-executor-ptc/tests/ptc-calls.spec.ts](packages/core/tool-executor-ptc/tests/ptc-calls.spec.ts)
- [packages/core/tool-executor-ptc/tests/ptc.spec.ts](packages/core/tool-executor-ptc/tests/ptc.spec.ts)
- [packages/core/tools/README.i18n.yaml](packages/core/tools/README.i18n.yaml)
- [packages/core/tools/README.md](packages/core/tools/README.md)
- [packages/core/tools/README.zh.md](packages/core/tools/README.zh.md)
- [packages/core/tools/src/contracts.ts](packages/core/tools/src/contracts.ts)
- [packages/core/tools/src/index.ts](packages/core/tools/src/index.ts)
- [packages/core/tools/src/json-schema.ts](packages/core/tools/src/json-schema.ts)
- [packages/core/tools/src/pipeline.ts](packages/core/tools/src/pipeline.ts)
- [packages/core/tools/src/schema.ts](packages/core/tools/src/schema.ts)
- [packages/core/tools/tests/gen-tool-catalog.spec.ts](packages/core/tools/tests/gen-tool-catalog.spec.ts)
- [packages/core/tools/tests/json-schema.spec.ts](packages/core/tools/tests/json-schema.spec.ts)
- [packages/core/tools/tests/schema.spec.ts](packages/core/tools/tests/schema.spec.ts)
- [packages/core/tools/tests/tools.spec.ts](packages/core/tools/tests/tools.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/README.i18n.yaml](packages/ptc-runtime/ptc-runtime-node/README.i18n.yaml)
- [packages/ptc-runtime/ptc-runtime-node/README.md](packages/ptc-runtime/ptc-runtime-node/README.md)
- [packages/ptc-runtime/ptc-runtime-node/README.zh.md](packages/ptc-runtime/ptc-runtime-node/README.zh.md)
- [packages/ptc-runtime/ptc-runtime-node/package.json](packages/ptc-runtime/ptc-runtime-node/package.json)
- [packages/ptc-runtime/ptc-runtime-node/src/bootstrap.ts](packages/ptc-runtime/ptc-runtime-node/src/bootstrap.ts)
- [packages/ptc-runtime/ptc-runtime-node/src/execution.ts](packages/ptc-runtime/ptc-runtime-node/src/execution.ts)
- [packages/ptc-runtime/ptc-runtime-node/src/index.ts](packages/ptc-runtime/ptc-runtime-node/src/index.ts)
- [packages/ptc-runtime/ptc-runtime-node/src/persistent-process.ts](packages/ptc-runtime/ptc-runtime-node/src/persistent-process.ts)
- [packages/ptc-runtime/ptc-runtime-node/src/process.ts](packages/ptc-runtime/ptc-runtime-node/src/process.ts)
- [packages/ptc-runtime/ptc-runtime-node/src/protocol.ts](packages/ptc-runtime/ptc-runtime-node/src/protocol.ts)
- [packages/ptc-runtime/ptc-runtime-node/src/worker.ts](packages/ptc-runtime/ptc-runtime-node/src/worker.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/bootstrap.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/bootstrap.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/host-failures.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/host-failures.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/output.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/output.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/persistent-host.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/persistent-host.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/persistent-process.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/persistent-process.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/persistent.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/persistent.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/process-main.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/process-main.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/runtime.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/runtime.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tests/scoped-repl-mode.spec.ts](packages/ptc-runtime/ptc-runtime-node/tests/scoped-repl-mode.spec.ts)
- [packages/ptc-runtime/ptc-runtime-node/tsdown.config.ts](packages/ptc-runtime/ptc-runtime-node/tsdown.config.ts)
- [scripts/gen-tool-catalog.ts](scripts/gen-tool-catalog.ts)
- [snapshots/sdk/background-wait-steer/tool-schemas.expected.json](snapshots/sdk/background-wait-steer/tool-schemas.expected.json)
- [snapshots/sdk/desktop-context/tool-schemas.expected.json](snapshots/sdk/desktop-context/tool-schemas.expected.json)
- [snapshots/sdk/desktop-ptc-context/system-prompt.expected.md](snapshots/sdk/desktop-ptc-context/system-prompt.expected.md)
- [snapshots/sdk/ptc-cancel/session.v4.jsonl](snapshots/sdk/ptc-cancel/session.v4.jsonl)
- [snapshots/sdk/subagent-dsh-sdk-diagnostic/tool-schemas.expected.json](snapshots/sdk/subagent-dsh-sdk-diagnostic/tool-schemas.expected.json)
- [snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.1.expected.json](snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.1.expected.json)
- [snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.expected.json](snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.expected.json)
- [snapshots/sdk/tool-error-details/system-prompt.expected.md](snapshots/sdk/tool-error-details/system-prompt.expected.md)
- [snapshots/session/advanced-toolchain/system-prompt.expected.md](snapshots/session/advanced-toolchain/system-prompt.expected.md)
- [snapshots/session/both-mode-turn/system-prompt.expected.md](snapshots/session/both-mode-turn/system-prompt.expected.md)
- [snapshots/session/cua-run-code-scoped/tool-schemas.expected.json](snapshots/session/cua-run-code-scoped/tool-schemas.expected.json)
- [snapshots/session/cua-run-code/tool-schemas.expected.json](snapshots/session/cua-run-code/tool-schemas.expected.json)
- [snapshots/session/mcp-resources-ptc/system-prompt.expected.md](snapshots/session/mcp-resources-ptc/system-prompt.expected.md)
- [snapshots/session/office-progressive-ptc/system-prompt.expected.md](snapshots/session/office-progressive-ptc/system-prompt.expected.md)
- [snapshots/session/persistent-pwsh-tool-turn/tool-schemas.expected.json](snapshots/session/persistent-pwsh-tool-turn/tool-schemas.expected.json)
- [snapshots/session/ptc-persistent-scoped/tool-schemas.expected.json](snapshots/session/ptc-persistent-scoped/tool-schemas.expected.json)
- [snapshots/session/ptc-persistent/replay.override.json](snapshots/session/ptc-persistent/replay.override.json)
- [snapshots/session/ptc-persistent/session.v4.jsonl](snapshots/session/ptc-persistent/session.v4.jsonl)
- [snapshots/session/ptc-persistent/system-prompt.expected.md](snapshots/session/ptc-persistent/system-prompt.expected.md)
- [snapshots/session/ptc-persistent/tool-schemas.expected.json](snapshots/session/ptc-persistent/tool-schemas.expected.json)
- [snapshots/session/ptc-policy-change/system-prompt.expected.md](snapshots/session/ptc-policy-change/system-prompt.expected.md)
- [snapshots/session/ptc-read-image/system-prompt.expected.md](snapshots/session/ptc-read-image/system-prompt.expected.md)
- [snapshots/session/ptc-reset/host-reset.mjs](snapshots/session/ptc-reset/host-reset.mjs)
- [snapshots/session/ptc-reset/replay.override.json](snapshots/session/ptc-reset/replay.override.json)
- [snapshots/session/ptc-reset/session.v4.jsonl](snapshots/session/ptc-reset/session.v4.jsonl)
- [snapshots/session/ptc-reset/tool-schemas.expected.json](snapshots/session/ptc-reset/tool-schemas.expected.json)
- [snapshots/session/ptc-scoped-repl/tool-schemas.expected.json](snapshots/session/ptc-scoped-repl/tool-schemas.expected.json)
- [snapshots/session/ptc-timeout-fallback/session.v4.jsonl](snapshots/session/ptc-timeout-fallback/session.v4.jsonl)
- [snapshots/session/ptc-timeout-fallback/tool-schemas.expected.json](snapshots/session/ptc-timeout-fallback/tool-schemas.expected.json)
- [snapshots/session/ptc-timeout/session.v4.jsonl](snapshots/session/ptc-timeout/session.v4.jsonl)
- [snapshots/session/ptc-tool-call-limit/runtime.cordis.yml](snapshots/session/ptc-tool-call-limit/runtime.cordis.yml)
- [snapshots/session/ptc-tool-call-limit/session.v4.jsonl](snapshots/session/ptc-tool-call-limit/session.v4.jsonl)
- [snapshots/session/ptc-turn/system-prompt.expected.md](snapshots/session/ptc-turn/system-prompt.expected.md)
- [snapshots/session/pwsh-tool-turn/tool-schemas.expected.json](snapshots/session/pwsh-tool-turn/tool-schemas.expected.json)
- [snapshots/web/fresh-round-trip/tool-schemas.expected.json](snapshots/web/fresh-round-trip/tool-schemas.expected.json)
- [snapshots/web/official-subagent-bundle/system-prompt.expected.md](snapshots/web/official-subagent-bundle/system-prompt.expected.md)
- [snapshots/web/optional-string-editor/system-prompt.expected.md](snapshots/web/optional-string-editor/system-prompt.expected.md)
- [snapshots/web/ptc-round/system-prompt.expected.md](snapshots/web/ptc-round/system-prompt.expected.md)

</details>



The `ToolRuntime` service (registered under the Cordis context key `tools` via `ToolsService` in `packages/core/tools/src/index.ts`) is the centralized subsystem in DeepSeek Harness responsible for managing the lifecycle of tools: their registration, discovery, policy enforcement, and execution [packages/core/tools/src/index.ts:32-36](), [packages/core/tools/src/index.ts:99-118](). It coordinates how tools are presented to the model (either via native Function Calling schemas or through Code Mode with SDK generation), enforces concurrent execution limits and cancellation, and exposes tool schemas into the system prompt assembly for model consumption [packages/core/tools/README.md:10-31]().

This page provides a comprehensive technical overview of the `ToolRuntime` implementation (`ToolsService`), the execution pipeline’s structured waterfall events, Code Mode orchestration, scheduling with cooperative cancellation, and the generated tool catalog which documents all shipped tools [packages/core/tools/README.md:10-85](), [docs/tool-catalog.md:1-15]().

Sources: [packages/core/tools/src/index.ts:32-118](), [packages/core/tools/README.md:10-31](), [docs/tool-catalog.md:1-15]()

---

## 1. Tool Registration & Discovery

Tools are registered as `ToolDefinition` objects that specify model-visible metadata, parameter schemas, output shapes, renderers, and core execution logic [packages/core/tools/src/index.ts:12-16](), [packages/core/tools/README.md:32-62]().

### Registration Architecture

- **Scoped Layers:** Tools are registered in scoped layers using `@deepseek-ai/dsh-scope` (`ScopedLayers`, `scopeOf`, `scopeTarget`), enabling global, per-agent, or context-sensitive overrides. An agent-local tool registration shadows global definitions of the same name [packages/core/tools/src/index.ts:63-71](), [packages/core/tools/src/index.ts:128-153]().
- **Visibility Filtering:** Using `ctx.tools.restrict(filter)` per-agent allow/deny masks can be applied dynamically, intersecting and respecting scoped registrations [packages/core/tools/README.md:83-87]().
- **Schema Projection:** The registry projects registered `ToolDefinition` objects into wire-visible `ToolSchema` objects exposing only necessary properties (`name`, `description`, `parameters`) [packages/core/tools/README.md:83-87]().
- **Schema Validation:** JSON Schemas are validated at registration time using `assertSupportedJsonSchema` to ensure correctness and compatibility [packages/core/tools/src/index.ts:11-16](), [packages/core/tools/src/index.ts:136-136]().

### Usage Example

```ts
import { readFile } from 'node:fs/promises'
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'

declare const ctx: Context

ctx.tools.register(defineTool({
  name: 'read_file',
  description: 'Read a file from disk.',
  parameters: {
    path: { type: 'string', required: true, description: 'Absolute file path' },
    offset: { type: 'number' },
    limit: { type: 'number' },
  },
  output: {
    schema: { type: 'string' },
    render: (_args, value) => [{ type: 'text', text: value }],
  },
  async execute(args, exec) {
    return readFile(args.path, { encoding: 'utf8', signal: exec.signal })
  },
}))
```

Sources: [packages/core/tools/src/index.ts:7-153](), [packages/core/tools/README.md:28-84](), [docs/tool-catalog.md:8-10]()

---

## 2. Execution Pipeline Waterfall

The tool execution pipeline is a structured waterfall sequence of asynchronous events and synchronous guards managing tool calls from model invocation through policy decisions and result finalization.

### Pipeline Stages

1. **`tools/pre-execute`** (asynchronous waterfall event): Listeners decide whether to `allow`, `deny`, or `ask` for approval via `PreToolDecision`.
2. **Monotonic Guards**: Synchronously registered via `ctx.tools.guard()` after pre-execution; only allow rejection reasons.
3. **`tools/execute`** (around-dispatch waterfall): Wraps call dispatch, supporting retries, timeout enforcement, or instrumentation.
4. **Tool Body Dispatch**: Invokes the registered tool's `execute` method with validated arguments and cancellation signal.
5. **`tools/post-execute`** (asynchronous waterfall): Allows inspection or replacement of results and attaching contextual metadata.
6. **`finalizeContent`**: The tool's optional final content normalization step producing canonical presentation content.
7. **`tools/result`** (observe-only event): Publishes the frozen final result for observers.

### Pipeline Data Flow Diagram (Natural Language to Code Entity Space)

Title: "Tool Execution Pipeline Flow"

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    LLMCall["LLMModelToolCallJson"]
  end

  subgraph "Code_Entity_Space_ToolRuntime"
    Exec["ToolsService.execute()"]
    PreExec["Event: tools/pre-execute"]
    Guards["MonotonicGuards ctx.tools.guard"]
    Dispatch["Event: tools/execute around-dispatch"]
    Body["ToolDefinition.execute()"]
    PostExec["Event: tools/post-execute"]
    Finalize["ToolDefinition.finalizeContent()"]
    Result["Event: tools/result observe-only"]
  end

  LLMCall -->|"Raw Tool Arguments"| Exec
  Exec --> PreExec
  PreExec --> Guards
  Guards --> Dispatch
  Dispatch --> Body
  Body --> PostExec
  PostExec --> Finalize
  Finalize --> Result
```

Sources: [packages/core/tools/src/index.ts:137-190](), [packages/core/tools/README.md:83-87]()

---

## 3. Code Mode (run_code + SDK Generation)

DeepSeek Harness supports an advanced Code Mode where the LLM produces programs that invoke tools indirectly.

### Core Components

- **`run_code` Tool**: A reserved tool identified by `RUN_CODE_NAME` (`'run_code'`) serving as a program execution host within the tool pipeline [packages/core/tools/src/index.ts:12-16](), [packages/core/tools/src/index.ts:145-147]().
- **SDK Generation**: Depending on the runtime language (`ctx.ptcRuntime.language`), the registry resolves SDK renderers (`renderToolsSdk` for TypeScript, `renderToolsSdkPy` for Python) to generate strongly typed SDKs injected into the system prompt [packages/core/tools/README.md:66-82]().

### SDK Renderer Dispatch Table

| Language | SDK Renderer Function | File Reference |
| --- | --- | --- |
| `typescript` | `renderToolsSdk` | `packages/core/tools/src/ts-types.ts` |
| `python` | `renderToolsSdkPy` | `packages/core/tools/src/py-types.ts` |

### Code Mode Logical Pipeline Diagram (Natural Language to Code Entity Space)

Title: "Code Mode SDK Generation and Dispatch Pipeline"

```mermaid
graph LR
  subgraph "Code_Entity_Space"
    ToolRuntime["ToolsService"]
    PtcRuntime["PtcRuntime Service"]
    TSRenderer["renderToolsSdk TypeScript"]
    PyRenderer["renderToolsSdkPy Python"]
  end

  subgraph "Natural_Language_Space"
    TS_SDK["TypeScriptSDKSystemPrompt"]
    Py_SDK["PythonSDKSystemPrompt"]
    RunCodeTool["RunCodeToolInstruction"]
  end

  ToolRuntime --> PtcRuntime
  PtcRuntime --> TSRenderer
  PtcRuntime --> PyRenderer
  TSRenderer --> TS_SDK
  PyRenderer --> Py_SDK
  ToolRuntime --> RunCodeTool
```

Sources: [packages/core/tools/src/index.ts:24-65](), [packages/core/tools/src/py-types.ts:1-101](), [packages/core/tools/README.md:66-79]()

---

## 4. Scheduling & Cooperative Cancellation

### Concurrency Control

- The configuration parameter `maxParallelSubCalls` sets the concurrency cap for overlapping sub-calls spawned by a `run_code` program [packages/core/tools/README.md:76-80]().

### Cancellation Protocol

- Every tool execution receives an `AbortSignal` (`exec.signal`) which tool bodies must observe for cooperative cancellation [packages/core/tools/README.md:124-127]().
- Early cancellation results in `TOOL_ABORTED_BEFORE_DISPATCH`, while mid-execution cancellation produces `TOOL_ABORTED` [packages/core/tools/tests/tools.spec.ts:10-15]().

Sources: [packages/core/tools/src/index.ts:149-163](), [packages/core/tools/README.md:53-56](), [packages/core/tools/tests/tools.spec.ts:10-15]()

---

## 5. Generated Tool Catalog Overview

The `docs/tool-catalog.md` file documents every model-visible tool schema delivered by shipped plugins [docs/tool-catalog.md:4-10]().

### Generation Process

- The generation script (`scripts/gen-tool-catalog.ts`) boots all declared `tool-*` plugin packages in a Cordis context to harvest runtime-assembled schemas [docs/tool-catalog.md:8-10](), [scripts/gen-tool-catalog.ts:1-128]().
- Completeness is verified in CI via `pnpm run verify-tool-catalog` [docs/tool-catalog.md:1-8]().

Sources: [docs/tool-catalog.md:1-40](), [scripts/gen-tool-catalog.ts:1-128](), [packages/core/tools/tests/gen-tool-catalog.spec.ts:25-96]()

---

# Page: Session Log & Persistence

# Session Log & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-10-session-log-version-mechanism.i18n.yaml](.agents/notes/implemented/architecture/2026-08-10-session-log-version-mechanism.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-10-session-log-version-mechanism.md](.agents/notes/implemented/architecture/2026-08-10-session-log-version-mechanism.md)
- [.agents/notes/implemented/architecture/2026-08-10-session-log-version-mechanism.zh.md](.agents/notes/implemented/architecture/2026-08-10-session-log-version-mechanism.zh.md)
- [docs/persistence-catalog.i18n.yaml](docs/persistence-catalog.i18n.yaml)
- [docs/persistence-catalog.md](docs/persistence-catalog.md)
- [docs/persistence-catalog.zh.md](docs/persistence-catalog.zh.md)
- [docs/persistence-changes/historical-formats/README.i18n.yaml](docs/persistence-changes/historical-formats/README.i18n.yaml)
- [docs/persistence-changes/historical-formats/README.md](docs/persistence-changes/historical-formats/README.md)
- [docs/persistence-changes/historical-formats/README.zh.md](docs/persistence-changes/historical-formats/README.zh.md)
- [docs/persistence-schema.json](docs/persistence-schema.json)
- [docs/subsystems/persistence.i18n.yaml](docs/subsystems/persistence.i18n.yaml)
- [docs/subsystems/persistence.md](docs/subsystems/persistence.md)
- [docs/subsystems/persistence.zh.md](docs/subsystems/persistence.zh.md)
- [docs/subsystems/session-projection.i18n.yaml](docs/subsystems/session-projection.i18n.yaml)
- [docs/subsystems/session-projection.md](docs/subsystems/session-projection.md)
- [docs/subsystems/session-projection.zh.md](docs/subsystems/session-projection.zh.md)
- [docs/subsystems/session.i18n.yaml](docs/subsystems/session.i18n.yaml)
- [docs/subsystems/session.md](docs/subsystems/session.md)
- [docs/subsystems/session.zh.md](docs/subsystems/session.zh.md)
- [packages/core/agent-loop/tests/request-reconstruction.spec.ts](packages/core/agent-loop/tests/request-reconstruction.spec.ts)
- [packages/core/session/README.i18n.yaml](packages/core/session/README.i18n.yaml)
- [packages/core/session/README.md](packages/core/session/README.md)
- [packages/core/session/README.zh.md](packages/core/session/README.zh.md)
- [packages/core/session/src/index.ts](packages/core/session/src/index.ts)
- [packages/core/session/src/surface.ts](packages/core/session/src/surface.ts)
- [packages/core/session/src/types.ts](packages/core/session/src/types.ts)
- [packages/core/session/tests/append.spec.ts](packages/core/session/tests/append.spec.ts)
- [packages/core/session/tests/append.type-test.ts](packages/core/session/tests/append.type-test.ts)
- [packages/core/session/tests/session.spec.ts](packages/core/session/tests/session.spec.ts)
- [packages/core/session/tests/surface.spec.ts](packages/core/session/tests/surface.spec.ts)
- [packages/session-query/session-query-sqlite/README.md](packages/session-query/session-query-sqlite/README.md)
- [packages/session-query/session-query-sqlite/src/index.ts](packages/session-query/session-query-sqlite/src/index.ts)
- [packages/session-query/session-query-sqlite/src/query.ts](packages/session-query/session-query-sqlite/src/query.ts)
- [packages/session-query/session-query-sqlite/src/schema.ts](packages/session-query/session-query-sqlite/src/schema.ts)
- [packages/session-query/session-query-sqlite/tests/query.spec.ts](packages/session-query/session-query-sqlite/tests/query.spec.ts)
- [packages/session-query/session-query-sqlite/tests/sqlite.spec.ts](packages/session-query/session-query-sqlite/tests/sqlite.spec.ts)
- [packages/session-query/session-query/README.i18n.yaml](packages/session-query/session-query/README.i18n.yaml)
- [packages/session-query/session-query/README.md](packages/session-query/session-query/README.md)
- [packages/session-query/session-query/README.zh.md](packages/session-query/session-query/README.zh.md)
- [packages/session-query/session-query/src/corpus.ts](packages/session-query/session-query/src/corpus.ts)
- [packages/session-query/session-query/src/index.ts](packages/session-query/session-query/src/index.ts)
- [packages/session-query/session-query/src/observation.ts](packages/session-query/session-query/src/observation.ts)
- [packages/session-query/session-query/src/tracing.ts](packages/session-query/session-query/src/tracing.ts)
- [packages/session-query/session-query/tests/observation.spec.ts](packages/session-query/session-query/tests/observation.spec.ts)
- [packages/session-query/session-query/tests/session-query.spec.ts](packages/session-query/session-query/tests/session-query.spec.ts)
- [packages/session-query/session-query/tests/tracing.spec.ts](packages/session-query/session-query/tests/tracing.spec.ts)
- [packages/session/session-persistence-jsonl/README.i18n.yaml](packages/session/session-persistence-jsonl/README.i18n.yaml)
- [packages/session/session-persistence-jsonl/README.md](packages/session/session-persistence-jsonl/README.md)
- [packages/session/session-persistence-jsonl/README.zh.md](packages/session/session-persistence-jsonl/README.zh.md)
- [packages/session/session-persistence-jsonl/src/format.ts](packages/session/session-persistence-jsonl/src/format.ts)
- [packages/session/session-persistence-jsonl/src/generation.ts](packages/session/session-persistence-jsonl/src/generation.ts)
- [packages/session/session-persistence-jsonl/src/index.ts](packages/session/session-persistence-jsonl/src/index.ts)
- [packages/session/session-persistence-jsonl/src/migration-verifier.ts](packages/session/session-persistence-jsonl/src/migration-verifier.ts)
- [packages/session/session-persistence-jsonl/src/worker.ts](packages/session/session-persistence-jsonl/src/worker.ts)
- [packages/session/session-persistence-jsonl/tests/built-migration-worker.e2e.ts](packages/session/session-persistence-jsonl/tests/built-migration-worker.e2e.ts)
- [packages/session/session-persistence-jsonl/tests/generation.spec.ts](packages/session/session-persistence-jsonl/tests/generation.spec.ts)
- [packages/session/session-persistence-jsonl/tests/jsonl.spec.ts](packages/session/session-persistence-jsonl/tests/jsonl.spec.ts)
- [packages/session/session-persistence-jsonl/tests/migration-verifier-real.spec.ts](packages/session/session-persistence-jsonl/tests/migration-verifier-real.spec.ts)
- [packages/session/session-persistence-jsonl/tests/migration-verifier.spec.ts](packages/session/session-persistence-jsonl/tests/migration-verifier.spec.ts)
- [packages/session/session-persistence-jsonl/tests/zstd.spec.ts](packages/session/session-persistence-jsonl/tests/zstd.spec.ts)
- [packages/session/session-persistence-jsonl/tsdown.config.ts](packages/session/session-persistence-jsonl/tsdown.config.ts)
- [packages/session/session-persistence/README.i18n.yaml](packages/session/session-persistence/README.i18n.yaml)
- [packages/session/session-persistence/README.md](packages/session/session-persistence/README.md)
- [packages/session/session-persistence/README.zh.md](packages/session/session-persistence/README.zh.md)
- [packages/session/session-persistence/src/index.ts](packages/session/session-persistence/src/index.ts)
- [packages/session/session-persistence/tests/storage-contract.spec.ts](packages/session/session-persistence/tests/storage-contract.spec.ts)
- [packages/session/session-projection-cache/README.i18n.yaml](packages/session/session-projection-cache/README.i18n.yaml)
- [packages/session/session-projection-cache/README.md](packages/session/session-projection-cache/README.md)
- [packages/session/session-projection-cache/README.zh.md](packages/session/session-projection-cache/README.zh.md)
- [packages/session/session-projection-cache/package.json](packages/session/session-projection-cache/package.json)
- [packages/session/session-projection-cache/src/index.ts](packages/session/session-projection-cache/src/index.ts)
- [packages/session/session-projection-cache/src/spec.ts](packages/session/session-projection-cache/src/spec.ts)
- [packages/session/session-projection-cache/tests/cache.spec.ts](packages/session/session-projection-cache/tests/cache.spec.ts)
- [packages/session/session-projection-cache/tests/fixtures.spec.ts](packages/session/session-projection-cache/tests/fixtures.spec.ts)
- [packages/session/session-projection-cache/tsconfig.json](packages/session/session-projection-cache/tsconfig.json)
- [packages/session/session-projection/README.i18n.yaml](packages/session/session-projection/README.i18n.yaml)
- [packages/session/session-projection/README.md](packages/session/session-projection/README.md)
- [packages/session/session-projection/README.zh.md](packages/session/session-projection/README.zh.md)
- [packages/session/session-projection/src/index.ts](packages/session/session-projection/src/index.ts)
- [packages/session/session-projection/tests/registry.spec.ts](packages/session/session-projection/tests/registry.spec.ts)

</details>



## Purpose and Scope
This page describes the core event-sourced session system (`@deepseek-ai/dsh-session`), the derived LLM message history projection (`@deepseek-ai/dsh-session/surface`), session forking and lineage management, persistence backends including JSONL and SQLite (`@deepseek-ai/dsh-session-persistence-jsonl`, `@deepseek-ai/dsh-session-query-sqlite`), state projections (`@deepseek-ai/dsh-session-projection`), and session-query/tracing capabilities (`@deepseek-ai/dsh-session-query`) [packages/core/session/README.md:1-13](), [packages/core/session/src/index.ts:1-7](). It details how user interactions and agent steps are durably recorded as an append-only event log, how a model-visible Surface is derived, and how events are persisted and queried.

Sources: [packages/core/session/README.md:1-13](), [packages/core/session/src/index.ts:1-7]()

---

## Session Event Log

A `Session` maintains an immutable append-only log of `SessionEvent`s, each containing a typed payload and enveloping metadata [packages/core/session/src/index.ts:1-7](), [packages/core/session/src/types.ts:31-131](). This event log serves as the single source of truth for reconstructing conversational history and agent states.

### Event Envelope Structure

Each `SessionEvent` is an envelope object structured around the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `SessionEventType` | The unique event type, e.g. `user/message`, `turn/start`. |
| `seq` | `SessionSeq` | Monotonically increasing zero-based sequence number within this session. |
| `time` | `number` | Unix epoch milliseconds timestamp of event creation. |
| `data` | `SessionEventMap[K]` | The event-specific payload data. |
| `sourceEventSeqs?` | `SessionSeq[]` | For surface events, references to prior source events affecting this event. |
| `surfaceOp?` | `SurfaceOp` | Surface projection operation metadata, indicating if the event appends or replaces part of the model-visible conversation surface. |
| `ignorable?` | `true` | Marks an event that clients can safely skip if unrecognized or unsupported. |

Every event is sequence-ordered and deeply frozen using `snapshotJsonValue()` and `deepFreeze()` utilities [packages/core/session/src/index.ts:12](). The current session format version is `4` per `SESSION_FORMAT_VERSION` [packages/core/session/src/types.ts:88-90](). Session creation headers are validated via `validateSessionHeader()` to guarantee structural integrity before entering store ownership [packages/core/session/src/index.ts:98-137]().

Title: "Natural Language Space to Code Entity Space: Event Ingestion"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLUserInput["UserPromptOrToolOutput"]
    end

    subgraph CodeEntitySpace
        NLUserInput --> SessionAppend["Session.append()"]
        SessionAppend --> ValidateData["validateSessionEventData()"]
        ValidateData --> FreezePayload["deepFreeze()"]
        FreezePayload --> SessionEventStruct["SessionEventEnvelope"]
    end
```
Sources: [packages/core/session/src/index.ts:40-137](), [packages/core/session/src/types.ts:31-131](), [packages/core/session/README.md:40-50](), [docs/persistence-catalog.md:1-12]()

---

## Surface Projection & `deriveMessages()`

The **Surface** is a specialized projection of the session log consisting only of **surface-eligible events** that produce LLM-consuming messages [packages/core/session/src/surface.ts:22-56](): 

- `system/message`
- `developer/message`
- `user/message`
- `assistant/message`
- `tool/result`

The Surface supports **positional replacement** operations over ranges of the surface (`SurfaceOp`), enabling history compaction or correction of prior entries while preserving underlying append-only log data [packages/core/session/src/surface.ts:50-56](), [packages/core/session/src/surface.ts:89-106]().

### Message Derivation with `deriveMessages()`

The session method `deriveMessages()` recomputes the current LLM-visible message array from the Surface by projecting each surface node event to a `Message` instance using `deriveEventMessage()` [packages/core/session/src/index.ts:42-47](), [packages/core/session/src/surface.ts:119-158]().

Key behaviors include:  
- Events of type `user/message` return their message content directly [packages/core/session/src/surface.ts:132-134]().  
- Empty content system, developer, and assistant messages are projected as `null` (no message) [packages/core/session/src/surface.ts:138-143]().  
- Intermediate assistant attempt events and log-only events do not produce surface messages [packages/core/session/src/surface.ts:147-151]().  
- Plugins may declare content-changing events with `@messageProjection` and register pure projection definitions via `ctx.sessions.registerMessageProjection()` [packages/core/session/README.md:58]().

Title: "Natural Language Space to Code Entity Space: Surface Derivation"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLModelTranscript["ModelMessageContext"]
    end

    subgraph CodeEntitySpace
        SessionLog["Session.snapshotEvents()"] --> FoldSurface["foldSurface()"]
        FoldSurface --> SurfaceManager["SurfaceManager"]
        SurfaceManager --> DeriveMsg["deriveEventMessage()"]
        DeriveMsg --> ProjectionRegistry["SessionProjectionRegistry"]
        ProjectionRegistry --> NLModelTranscript
    end
```
Sources: [packages/core/session/src/surface.ts:22-158](), [packages/core/session/README.md:40-56](), [packages/session/session-projection/src/index.ts:1-40]()

---

## Session Forking & Lineage

The `SessionStore` (`ctx.sessions`) manages `Session` instances, enabling creation and *forking* of sessions [packages/core/session/src/index.ts:39-41](), [packages/core/session/README.md:32-38](). Forking clones a prefix of an existing live session's event log into a new session, establishing a parent-child lineage.

### Forking Implementation Details

- **Fork Method:** `ctx.sessions.fork(sourceSession, boundary?, childSessionId?)` copies events from the parent's start up to the inclusive boundary `SessionSeq` into a new child session [packages/core/session/README.md:32-38]().  
- **Fork Seed:** The `buildForkSeed()` function (in `dsh-session/fork`) attaches an inherited marker event identifying the fork boundary, appends necessary tool result error events, and closes steps and turns inherited by the child [packages/core/session/README.md:66-69](), [packages/core/session/src/index.ts:25-27]().  
- **Session Header:** The child session header records the `parentSession` id and sets `isSeeded: true` to mark its fork provenance [packages/core/session/src/types.ts:94-131]().  

Sources: [packages/core/session/README.md:32-69](), [packages/core/session/src/index.ts:25-41](), [packages/core/session/src/types.ts:94-131]()

---

## Persistence Backends & Projections

Persistence is implemented as a plugin concern that subscribes to the session event feed (`session/event`) for live event ingestion and to the `session/flush` event for durability checkpoints [packages/core/session/src/index.ts:70-87]().

### JSONL Backend (`session-persistence-jsonl`)

- Stores event log data and session headers as compressed or plain-text JSON Lines files on disk (generation files) [packages/session/session-persistence-jsonl/tests/jsonl.spec.ts:1-24]().  
- Supports checksummed Zstandard (`zstd`) compression or plain JSONL (`none`).  
- Uses atomic renames and generation numbering to guarantee consistent durable writes.  
- The session header is a distinct JSON object stored as the first line of the log file.  

### SQLite Backend (`session-query-sqlite`)

- Provides text indexing (FTS5) and query capabilities over session events [packages/session-query/session-query-sqlite/src/index.ts]().  
- Opens a SQLite database file with a schema optimized for full-text search and event filtering across session corpora.  

### Session Projections (`dsh-session-projection`)

- The session projection registry (`ctx.sessionProjections`) hosts multiple **projection units**, each a pure synchronous fold driven over the session event stream [packages/session/session-projection/src/index.ts:1-93]().  
- Each `ProjectionDefinition` specifies a `key` namespace, JSON-schema validated `stateSchema`, initial state `init()`, pure event transition `apply(state, event)`, and an optional client-view `wire` projection [packages/session/session-projection/src/index.ts:81-131]().  

Title: "Persistence and Event Flow"
```mermaid
graph LR
    subgraph CordisContext
        SessionStore["SessionStore"] -- "session/event" --> EventBus["CordisEventBus"]
    end

    subgraph PersistenceImplementations
        EventBus --> JsonlPersistence["JsonlSessionPersistence"]
        EventBus --> SqliteQueryEngine["SqliteSessionQueryEngine"]
        EventBus --> ProjectionRegistry["SessionProjectionRegistry"]
    end

    subgraph PhysicalStorage
        JsonlPersistence --> JsonlFile["File: *.jsonl.zst / *.jsonl"]
        SqliteQueryEngine --> SqliteFile["File: search.db"]
    end
```
Sources: [packages/core/session/src/index.ts:70-87](), [packages/session/session-persistence-jsonl/tests/jsonl.spec.ts:1-24](), [packages/session-query/session-query-sqlite/src/index.ts](), [packages/session/session-projection/src/index.ts:1-131]()

---

## Format Migrations & Durability

- Session log format versioning uses a monotonic integer (`SESSION_FORMAT_VERSION` = 4), stamped into headers and emitted events [packages/core/session/src/types.ts:88-90]().  
- Appends validate event payloads to maintain backward and forward durability guarantees [packages/core/session/src/index.ts:92-135]().

Sources: [packages/core/session/src/index.ts:92-135](), [packages/core/session/src/types.ts:88-90]()

---

## Session Query & Tracing

- The SQLite-backed session query engine supports corpus-wide session querying, filtering, and event tracing [packages/session-query/session-query-sqlite/src/index.ts]().  
- Event metadata fields enable correlation, diagnostics, and tracing session lineage across runs.

Sources: [packages/session-query/session-query-sqlite/src/index.ts]()

---

# Summary Table

| Domain | Key Components | Description |
| ------ | -------------- | ----------- |
| **Session Log** | `Session`, `SessionEvent`, `SessionSeq`, `SessionId` | Append-only immutable event streams recording agent interactions. |
| **Surface Projection** | `SurfaceManager`, `deriveMessages()`, `SurfaceEvent` | Derives model-visible message history with append/replace operations. |
| **Forking & Lineage** | `SessionStore.fork()`, `buildForkSeed`, session `parentSession` header | Copies event prefixes and tracks session ancestry. |
| **Persistence Backends** | `JsonlSessionPersistence`, `SqliteSessionQueryEngine` | JSONL generation files (+ zstd compression) and SQLite full-text search storage. |
| **Projections** | `SessionProjectionRegistry`, `ProjectionDefinition` units, `SessionProjectionCache` | Pure state folds updating derived session state and views. |
| **Format Migrations** | `SESSION_FORMAT_VERSION`, migration notes/documents | Controlled evolution of storage format with backward compatibility. |
| **Session-Query & Tracing** | SQLite FTS, query API | Corpus search, event lookup, and tracing across sessions. |

Sources: [packages/core/session/README.md:1-69](), [packages/core/session/src/index.ts:1-138](), [packages/core/session/src/surface.ts:1-162](), [packages/core/session/src/types.ts:1-131](), [packages/session/session-persistence-jsonl/tests/jsonl.spec.ts:1-174](), [packages/session/session-projection/src/index.ts:1-131](), [packages/session-query/session-query-sqlite/src/index.ts](), [docs/persistence-catalog.md:1-42]()

---

# Page: Subagent Orchestration

# Subagent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-08-15-product-subagent-noninteractive-permissions.i18n.yaml](.agents/notes/implemented/feature/2026-08-15-product-subagent-noninteractive-permissions.i18n.yaml)
- [.agents/notes/implemented/feature/2026-08-15-product-subagent-noninteractive-permissions.md](.agents/notes/implemented/feature/2026-08-15-product-subagent-noninteractive-permissions.md)
- [.agents/notes/implemented/feature/2026-08-15-product-subagent-noninteractive-permissions.zh.md](.agents/notes/implemented/feature/2026-08-15-product-subagent-noninteractive-permissions.zh.md)
- [docs/subsystems/subagent.i18n.yaml](docs/subsystems/subagent.i18n.yaml)
- [docs/subsystems/subagent.md](docs/subsystems/subagent.md)
- [docs/subsystems/subagent.zh.md](docs/subsystems/subagent.zh.md)
- [packages/subagent/subagent-acp/README.i18n.yaml](packages/subagent/subagent-acp/README.i18n.yaml)
- [packages/subagent/subagent-acp/README.md](packages/subagent/subagent-acp/README.md)
- [packages/subagent/subagent-acp/README.zh.md](packages/subagent/subagent-acp/README.zh.md)
- [packages/subagent/subagent-acp/src/index.ts](packages/subagent/subagent-acp/src/index.ts)
- [packages/subagent/subagent-acp/src/run.ts](packages/subagent/subagent-acp/src/run.ts)
- [packages/subagent/subagent-acp/tests/mock-acp-server.ts](packages/subagent/subagent-acp/tests/mock-acp-server.ts)
- [packages/subagent/subagent-acp/tests/subagent-acp.spec.ts](packages/subagent/subagent-acp/tests/subagent-acp.spec.ts)
- [packages/subagent/subagent-claude-code/README.i18n.yaml](packages/subagent/subagent-claude-code/README.i18n.yaml)
- [packages/subagent/subagent-claude-code/README.md](packages/subagent/subagent-claude-code/README.md)
- [packages/subagent/subagent-claude-code/README.zh.md](packages/subagent/subagent-claude-code/README.zh.md)
- [packages/subagent/subagent-claude-code/src/index.ts](packages/subagent/subagent-claude-code/src/index.ts)
- [packages/subagent/subagent-claude-code/src/process.ts](packages/subagent/subagent-claude-code/src/process.ts)
- [packages/subagent/subagent-claude-code/src/run.ts](packages/subagent/subagent-claude-code/src/run.ts)
- [packages/subagent/subagent-claude-code/tests/messages-fixture.ts](packages/subagent/subagent-claude-code/tests/messages-fixture.ts)
- [packages/subagent/subagent-claude-code/tests/real-product.spec.ts](packages/subagent/subagent-claude-code/tests/real-product.spec.ts)
- [packages/subagent/subagent-claude-code/tests/subagent-claude-code.spec.ts](packages/subagent/subagent-claude-code/tests/subagent-claude-code.spec.ts)
- [packages/subagent/subagent-codex/README.i18n.yaml](packages/subagent/subagent-codex/README.i18n.yaml)
- [packages/subagent/subagent-codex/README.md](packages/subagent/subagent-codex/README.md)
- [packages/subagent/subagent-codex/README.zh.md](packages/subagent/subagent-codex/README.zh.md)
- [packages/subagent/subagent-codex/src/run.ts](packages/subagent/subagent-codex/src/run.ts)
- [packages/subagent/subagent-codex/src/wire.ts](packages/subagent/subagent-codex/src/wire.ts)
- [packages/subagent/subagent-codex/tests/real-deepseek.e2e.ts](packages/subagent/subagent-codex/tests/real-deepseek.e2e.ts)
- [packages/subagent/subagent-codex/tests/real-product.spec.ts](packages/subagent/subagent-codex/tests/real-product.spec.ts)
- [packages/subagent/subagent-codex/tests/responses-fixture.ts](packages/subagent/subagent-codex/tests/responses-fixture.ts)
- [packages/subagent/subagent-codex/tests/subagent-codex.spec.ts](packages/subagent/subagent-codex/tests/subagent-codex.spec.ts)
- [packages/subagent/subagent/README.i18n.yaml](packages/subagent/subagent/README.i18n.yaml)
- [packages/subagent/subagent/README.md](packages/subagent/subagent/README.md)
- [packages/subagent/subagent/README.zh.md](packages/subagent/subagent/README.zh.md)
- [packages/subagent/subagent/src/activation.ts](packages/subagent/subagent/src/activation.ts)
- [packages/subagent/subagent/src/continuation-messages.ts](packages/subagent/subagent/src/continuation-messages.ts)
- [packages/subagent/subagent/src/index.ts](packages/subagent/subagent/src/index.ts)
- [packages/subagent/subagent/src/manager.ts](packages/subagent/subagent/src/manager.ts)
- [packages/subagent/subagent/src/out-of-process.ts](packages/subagent/subagent/src/out-of-process.ts)
- [packages/subagent/subagent/src/types.ts](packages/subagent/subagent/src/types.ts)
- [packages/subagent/subagent/tests/continuation-messages-adapter.spec.ts](packages/subagent/subagent/tests/continuation-messages-adapter.spec.ts)
- [packages/subagent/subagent/tests/continuation-messages.spec.ts](packages/subagent/subagent/tests/continuation-messages.spec.ts)
- [packages/subagent/subagent/tests/continuation.spec.ts](packages/subagent/subagent/tests/continuation.spec.ts)
- [packages/subagent/subagent/tests/run-settlement.spec.ts](packages/subagent/subagent/tests/run-settlement.spec.ts)
- [packages/subagent/subagent/tests/service.spec.ts](packages/subagent/subagent/tests/service.spec.ts)
- [packages/subagent/tool-subagent/README.i18n.yaml](packages/subagent/tool-subagent/README.i18n.yaml)
- [packages/subagent/tool-subagent/README.md](packages/subagent/tool-subagent/README.md)
- [packages/subagent/tool-subagent/README.zh.md](packages/subagent/tool-subagent/README.zh.md)
- [packages/subagent/tool-subagent/src/index.ts](packages/subagent/tool-subagent/src/index.ts)
- [packages/subagent/tool-subagent/src/list-models.ts](packages/subagent/tool-subagent/src/list-models.ts)
- [packages/subagent/tool-subagent/src/model-selection.ts](packages/subagent/tool-subagent/src/model-selection.ts)
- [packages/subagent/tool-subagent/tests/list-models.spec.ts](packages/subagent/tool-subagent/tests/list-models.spec.ts)
- [packages/subagent/tool-subagent/tests/model-selection-settings.spec.ts](packages/subagent/tool-subagent/tests/model-selection-settings.spec.ts)
- [packages/subagent/tool-subagent/tests/model-selection.spec.ts](packages/subagent/tool-subagent/tests/model-selection.spec.ts)
- [packages/subagent/tool-subagent/tests/tool-subagent.spec.ts](packages/subagent/tool-subagent/tests/tool-subagent.spec.ts)
- [snapshots/sdk/subagent-continuable/session.1.v3.jsonl](snapshots/sdk/subagent-continuable/session.1.v3.jsonl)
- [snapshots/sdk/subagent-send-message/session.v3.jsonl](snapshots/sdk/subagent-send-message/session.v3.jsonl)

</details>



## Purpose and Scope

Subagent orchestration in DeepSeek Harness (`dsh`) provides a dedicated capability seam that enables parent agents to delegate tasks to child agents. This system abstracts various child execution modes—whether one-shot or continuable—and supports multiple provider backends, including in-process and out-of-process drivers such as Agent Client Protocol (ACP), Codex, Claude Code, and the DSH SDK. The orchestration layer encompasses unified lifecycle management, capability validation, policy inheritance, and result reporting [packages/subagent/subagent/src/index.ts:1-62]().

Sources:
- [packages/subagent/subagent/src/index.ts:1-62]()

---

## Overview of the Subagent Seam

The core service for delegation is `SubagentRuntime` exposed as `ctx.subagents`, which acts as a registry for named subagent providers. Each provider implements a unique backend mechanism for creating and managing child agents, and the runtime routes requests according to the selected provider name [packages/subagent/subagent/src/index.ts:1-29]().

Two principal delegation modes exist:

| Mode | Lifecycle Characteristics | Ownership Model |
| --- | --- | --- |
| **One-shot** | The child agent runs a single session to completion, produces a final result, and is then disposed. | Ownership transfers fully to the caller via a returned `SubagentRun` object [packages/subagent/subagent/README.md:12](). |
| **Continuable** | The child agent session is durable, lives across multiple turns, and processes follow-up messages or interruptions. | Managed by `SubagentManager`, which maintains an in-process activation handle representing the child [packages/subagent/subagent/README.md:12](). |

Sources:
- [packages/subagent/subagent/src/index.ts:1-29]()
- [packages/subagent/subagent/README.md:10-22]()

---

## Architecture and Data Flow

The orchestration process bridges natural language level delegation (such as a model's tool invocation) and the underlying code entities and infrastructure that execute the child run.

### Diagram 1: Subagent Delegation Entry & Provider Routing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelToolCall (prompt, description)"] -->|Calls tool-subagent tool| B["ToolDefinition: @deepseek-ai/dsh-tool-subagent"]
    end

    subgraph "CodeEntitySpace"
        B -->|ctx.subagents.start() or startContinuable()| C["SubagentRuntime (packages/subagent/subagent/src/index.ts)"]
        C -->|Delegation validation and routing| D["SubagentProvider Interface Implementations"]

        subgraph "Providers"
          D --> E["In-Process Providers"]
          D --> F["Out-of-Process Providers"]

          subgraph "In-Process"
            E1["SpawnProvider\n(packages/subagent/subagent-spawn-in-process)"]
            E2["ForkProvider\n(packages/subagent/subagent-fork-in-process)"]
          end

          subgraph "Out-of-Process"
            F1["AcpProvider\n(packages/subagent/subagent-acp)"]
            F2["ClaudeCodeProvider\n(packages/subagent/subagent-claude-code)"]
            F3["CodexProvider\n(packages/subagent/subagent-codex)"]
          end
        end

        F1 -->|spawns ACP subprocess & manages JSON-RPC protocol\n(packages/subagent/subagent-acp/src/run.ts)| G1["SubprocessHandle"]
        F2 -->|manages Anthropic Claude SDK process\n(packages/subagent/subagent-claude-code/src/run.ts)| G2["ManagedClaudeCodeProcess"]
        F3 -->|spawns codex app-server subprocess & wire protocol\n(packages/subagent/subagent-codex/src/run.ts)| G3["CodexAppServerWire"]

        E1 -->|local AgentLoop instance\n(packages/subagent/subagent-spawn-in-process)| H1["AgentLoop"]
        E2 -->|forked AgentLoop instance with inherited state\n(packages/subagent/subagent-fork-in-process)| H2["AgentLoop"]

        H1 --> I["SessionEvent Log"]
        H2 --> I
        G1 --> I
        G2 --> I
        G3 --> I
    end
```

Sources:
- [packages/subagent/tool-subagent/src/index.ts:1-23]()
- [packages/subagent/subagent/src/index.ts:1-62]()
- [packages/subagent/subagent-acp/src/run.ts:27-87]()
- [packages/subagent/subagent-claude-code/src/run.ts:39-52]()
- [packages/subagent/subagent-codex/src/run.ts:30-155]()

---

## Subagent Providers

Providers implement the `SubagentProvider` interface and register themselves under a unique symbolic name. The runtime consults provider capabilities and validates delegation requests to ensure requested features like `agentOptions`, `maxDepth`, or `toolFilter` are supported [packages/subagent/subagent/src/types.ts:1-60]().

### Types of Providers

#### 1. In-Process Providers
- **Spawn Provider**: Creates a fresh child agent running in the same Node.js process as the parent, instantiating a separate `AgentLoop` with isolated session and execution context [packages/subagent/subagent/tests/continuation.spec.ts:81-110]().
- **Fork Provider**: Creates a child agent that forks the parent's last completed turns into its context, allowing subagent lineage and state inheritance within the same process [packages/subagent/subagent/tests/continuation.spec.ts:81-110]().

#### 2. Out-of-Process Providers
- **Agent Client Protocol (ACP)**: A subprocess-based child agent that communicates using the ACP JSON-RPC protocol over stdio. It implements permission prompt auto-replies (`allow` or `reject`), graceful disposal with EOF, `SIGTERM`, and `SIGKILL` escalation, and maps ACP native stop reasons to harness stop reasons [packages/subagent/subagent-acp/src/run.ts:20-160](), [packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:1-63]().
- **Claude Code**: Wraps the official Anthropic Claude SDK, managing a native managed process, permission modes, and lifecycle with disposal including protocol closure, process termination, and result settlement [packages/subagent/subagent-claude-code/src/run.ts:40-100]().
- **Codex**: Spawns an OpenAI Codex app-server subprocess, managing communication using the `CodexAppServerWire` protocol. Implements permission modes and error diagnostics mapping native Codex failures to subagent stop reasons with safe diagnostics [packages/subagent/subagent-codex/src/run.ts:30-203]().

### Provider Capabilities and Validation

Providers declare support for capabilities including:
- `depthLimit`: Enforces maximum delegation depth settable per child through `maxDepth`.
- `toolFilter`: Filters accessible tools for child agents by allow/deny lists.
- `persona`: Allows per-child persona shadowing different from parent.
- `agentOptions`: Allows overriding child agent's model selection, token limits, and reasoning parameters.

Requests containing options unsupported by the selected provider fail promptly to prevent silent errors [packages/subagent/subagent/src/types.ts:85-92](), [packages/subagent/tool-subagent/src/index.ts:67-72]().

Sources:
- [packages/subagent/subagent/src/types.ts:1-92]()
- [packages/subagent/subagent/tests/continuation.spec.ts:81-110]()
- [packages/subagent/subagent-acp/src/run.ts:20-160]()
- [packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:1-63]()
- [packages/subagent/subagent-claude-code/src/run.ts:40-100]()
- [packages/subagent/subagent-codex/src/run.ts:30-203]()
- [packages/subagent/tool-subagent/src/index.ts:67-72]()

---

## Continuable Subagents

Continuable subagents maintain persistent child sessions that accept multiple messages and interruptions across turns, enabling sophisticated parent-child workflows [packages/subagent/subagent/README.md:59-66]().

### The Continuation Manager

The `SubagentManager` oversees continuable children with these key concepts:
- **Activation**: An in-process data structure holding the child's `AgentHandle` and managing an inbox that sequentially processes parent-to-child messages [packages/subagent/subagent/src/index.ts:14-26]().
- **Cold Resume**: If a direct continuable child is not currently resident in process, the manager loads and reconstructs the child's state from persisted session logs, then activates its `AgentHandle` [packages/subagent/subagent/README.md:61]().
- **Messaging and Interruption**: The parent calls `sendMessage()` to queue or steer messages directly at the child. Interruptions are supported, and settlement notifications from the child flow back into the parent's session log via injected events [packages/subagent/subagent/README.md:63-66]().

### Diagram 2: Continuable Subagent Message Flow & Lifecycle

```mermaid
sequenceDiagram
    participant P as "ParentAgent"
    participant CM as "SubagentManager"
    participant C as "ChildAgentActivation"

    P->>CM: "startContinuable(spec)"  
    CM->>C: "Instantiate AgentHandle & Start child Agent loop"  
    CM-->>P: "{ childId, initialPromptId }"  

    Note over P,C: "Ongoing interaction loop"

    P->>CM: "sendMessage(content, mode: queue or steer)"
    CM->>C: "Enqueue message in child inbox (Queue or Steer)"
    C->>CM: "Child generates output, notifies settlement"
    CM->>P: "Inject SubagentSettledMessage into parent's event stream"
```

Sources:
- [packages/subagent/subagent/README.md:59-66]()
- [packages/subagent/subagent/src/index.ts:14-26]()

---

## Policy Inheritance and Depth Control

To manage recursive delegation safely and enforce policy, subagents inherit and compose delegation policies from their parents [packages/subagent/subagent/src/depth.ts:1-38]().

### Delegation Depth Control

Delegation depth limits prevent runaway recursive agent invocation. The function `assertSubagentMaxDepth()` validates that the child's delegation depth does not exceed configured limits, throwing a `SubagentDepthError` on violation [packages/subagent/subagent/src/depth.ts:1-38](). Depth `0` means delegation through tools inheriting this setting is disabled [packages/subagent/subagent/README.md:49]().

### Policy Composition and Child Overrides

Policy composition occurs during child creation, merging:
- Parent's delegation policy and session metadata [packages/subagent/subagent/README.md:28]().
- Child-specific overrides such as tool filtering (whitelists or blacklists) or persona shadowing [packages/subagent/tool-subagent/src/index.ts:67-80]().
- Adjusted `maxDepth` and runtime options [packages/subagent/tool-subagent/src/index.ts:81-92]().

This is handled by `applyChildComposition()` and related utilities that produce the child's effective session metadata and delegation filters before child startup [packages/subagent/subagent/src/child-agent.ts:115-124]().

Sources:
- [packages/subagent/subagent/src/depth.ts:1-38]()
- [packages/subagent/subagent/README.md:28-49]()
- [packages/subagent/tool-subagent/src/index.ts:67-92]()
- [packages/subagent/subagent/src/child-agent.ts:115-124]()

---

## Implementation Details

### SubagentRuntime Service

`SubagentRuntime` is the core service exposing subagent orchestration APIs as `ctx.subagents` [packages/subagent/subagent/src/index.ts:131-134](). It provides:

| Method | Description |
| --- | --- |
| `start(request: SubagentStartRequest)` | Starts a one-shot child run; returns a `SubagentRun` that manages lifecycle and produces the final result asynchronously [packages/subagent/subagent/src/index.ts:14-20](). |
| `startContinuable(spec: ContinuableCreateRequest)` | Starts a durable continuable child session that persists across turns, returning child identifiers and controlling lifecycle [packages/subagent/subagent/src/index.ts:55-66](). |
| `sendMessage(options: SubagentSendMessageOptions)` | Sends a message or interrupt to a direct continuable child, utilizing a local Activation or routing via the runtime [packages/subagent/subagent/src/index.ts:64](). |
| `listChildren(parentId: SessionId)` | Enumerates direct child agents of a given parent session without needing to load or resume the child [packages/subagent/subagent/README.md:65](). |

### SubagentRun Interface

One-shot runs expose these key properties:
- `runId`: Unique string identifier for the subagent run session [packages/subagent/subagent/src/types.ts:62-63]().
- `result`: A Promise resolving to `SubagentResult` containing output content blocks, stop reason, and optional diagnostic strings [packages/subagent/subagent/src/types.ts:62-98]().
- `dispose()`: Release resources asynchronously with provider-specific logic (e.g., subprocess termination, protocol closure) [packages/subagent/subagent/README.md:69]().

Providers implement `dispose()` hooks such as:
- `disposeCodexChild(wire, childHandle)`: cleans up Codex app server subprocess and closes protocol [packages/subagent/subagent-codex/src/run.ts:190-203]().
- `disposeClaudeCodeChild(managedProcess)`: cleans up Claude Code child process and resources [packages/subagent/subagent-claude-code/src/run.ts:47-60]().
- `disposeAcpChild(childHandle)`: handles graceful and forced termination of ACP subprocesses with signal escalation and EOF grace periods [packages/subagent/subagent-acp/src/run.ts:18-66]().

### Stop Reason Mapping

Each product provider translates its native stop reasons to the harness-wide `SubagentStopReason` union:
- `completed`: Child finished successfully [packages/subagent/subagent/src/types.ts:97]().
- `aborted`: Child run was cancelled [packages/subagent/subagent/src/types.ts:97]().
- `error`: Child failed with an error [packages/subagent/subagent/src/types.ts:97]().
- `max-tokens`: Stopped due to output token limit [packages/subagent/subagent/src/types.ts:97]().
- `refusal`: Child refused to perform the task [packages/subagent/subagent/src/types.ts:97]().

Sources:
- [packages/subagent/subagent/src/index.ts:14-66]()
- [packages/subagent/subagent/src/types.ts:62-98]()
- [packages/subagent/subagent/README.md:65-69]()
- [packages/subagent/subagent-codex/src/run.ts:190-203]()
- [packages/subagent/subagent-claude-code/src/run.ts:47-60]()
- [packages/subagent/subagent-acp/src/run.ts:18-66]()

---

# Page: LLM Adapters & Streaming

# LLM Adapters & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-09-20-dynamic-tool-updates.i18n.yaml](.agents/notes/implemented/architecture/2026-09-20-dynamic-tool-updates.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-20-dynamic-tool-updates.md](.agents/notes/implemented/architecture/2026-09-20-dynamic-tool-updates.md)
- [.agents/notes/implemented/architecture/2026-09-20-dynamic-tool-updates.zh.md](.agents/notes/implemented/architecture/2026-09-20-dynamic-tool-updates.zh.md)
- [apps/cli/tests/resolved-profile-boot.spec.ts](apps/cli/tests/resolved-profile-boot.spec.ts)
- [apps/web/tests/deepseek-messages-settings.e2e.ts](apps/web/tests/deepseek-messages-settings.e2e.ts)
- [docs/deepseek-llm-api-wire-extensions.i18n.yaml](docs/deepseek-llm-api-wire-extensions.i18n.yaml)
- [docs/deepseek-llm-api-wire-extensions.md](docs/deepseek-llm-api-wire-extensions.md)
- [docs/deepseek-llm-api-wire-extensions.zh.md](docs/deepseek-llm-api-wire-extensions.zh.md)
- [docs/subsystems/llm-streaming.i18n.yaml](docs/subsystems/llm-streaming.i18n.yaml)
- [docs/subsystems/llm-streaming.md](docs/subsystems/llm-streaming.md)
- [docs/subsystems/llm-streaming.zh.md](docs/subsystems/llm-streaming.zh.md)
- [docs/upgrade-guide/v0.2.2-rc.2/deepseek-files-timeout/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-rc.2/deepseek-files-timeout/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-rc.2/deepseek-files-timeout/guide.md](docs/upgrade-guide/v0.2.2-rc.2/deepseek-files-timeout/guide.md)
- [docs/upgrade-guide/v0.2.2-rc.2/deepseek-files-timeout/guide.zh.md](docs/upgrade-guide/v0.2.2-rc.2/deepseek-files-timeout/guide.zh.md)
- [docs/user/guide/providers.i18n.yaml](docs/user/guide/providers.i18n.yaml)
- [docs/user/guide/providers.md](docs/user/guide/providers.md)
- [docs/user/guide/providers.zh.md](docs/user/guide/providers.zh.md)
- [packages/llm/llm-deepseek/README.i18n.yaml](packages/llm/llm-deepseek/README.i18n.yaml)
- [packages/llm/llm-deepseek/README.md](packages/llm/llm-deepseek/README.md)
- [packages/llm/llm-deepseek/README.zh.md](packages/llm/llm-deepseek/README.zh.md)
- [packages/llm/llm-deepseek/src/adapter.ts](packages/llm/llm-deepseek/src/adapter.ts)
- [packages/llm/llm-deepseek/src/config.ts](packages/llm/llm-deepseek/src/config.ts)
- [packages/llm/llm-deepseek/src/defaults.ts](packages/llm/llm-deepseek/src/defaults.ts)
- [packages/llm/llm-deepseek/src/file-store.ts](packages/llm/llm-deepseek/src/file-store.ts)
- [packages/llm/llm-deepseek/src/index.ts](packages/llm/llm-deepseek/src/index.ts)
- [packages/llm/llm-deepseek/src/models.ts](packages/llm/llm-deepseek/src/models.ts)
- [packages/llm/llm-deepseek/src/request-files.ts](packages/llm/llm-deepseek/src/request-files.ts)
- [packages/llm/llm-deepseek/src/serialize.ts](packages/llm/llm-deepseek/src/serialize.ts)
- [packages/llm/llm-deepseek/src/upload-index.ts](packages/llm/llm-deepseek/src/upload-index.ts)
- [packages/llm/llm-deepseek/tests/adapter.e2e.ts](packages/llm/llm-deepseek/tests/adapter.e2e.ts)
- [packages/llm/llm-deepseek/tests/adapter.spec.ts](packages/llm/llm-deepseek/tests/adapter.spec.ts)
- [packages/llm/llm-deepseek/tests/dynamic-config.spec.ts](packages/llm/llm-deepseek/tests/dynamic-config.spec.ts)
- [packages/llm/llm-deepseek/tests/file-store.spec.ts](packages/llm/llm-deepseek/tests/file-store.spec.ts)
- [packages/llm/llm-deepseek/tests/files.spec.ts](packages/llm/llm-deepseek/tests/files.spec.ts)
- [packages/llm/llm-deepseek/tests/runtime.spec.ts](packages/llm/llm-deepseek/tests/runtime.spec.ts)
- [packages/llm/llm-deepseek/tests/serialize.spec.ts](packages/llm/llm-deepseek/tests/serialize.spec.ts)
- [packages/llm/llm-pi-ai/README.i18n.yaml](packages/llm/llm-pi-ai/README.i18n.yaml)
- [packages/llm/llm-pi-ai/README.md](packages/llm/llm-pi-ai/README.md)
- [packages/llm/llm-pi-ai/README.zh.md](packages/llm/llm-pi-ai/README.zh.md)
- [packages/llm/llm-pi-ai/src/adapter.ts](packages/llm/llm-pi-ai/src/adapter.ts)
- [packages/llm/llm-pi-ai/src/catalog.ts](packages/llm/llm-pi-ai/src/catalog.ts)
- [packages/llm/llm-pi-ai/src/config.ts](packages/llm/llm-pi-ai/src/config.ts)
- [packages/llm/llm-pi-ai/src/context.ts](packages/llm/llm-pi-ai/src/context.ts)
- [packages/llm/llm-pi-ai/src/index.ts](packages/llm/llm-pi-ai/src/index.ts)
- [packages/llm/llm-pi-ai/src/replay.ts](packages/llm/llm-pi-ai/src/replay.ts)
- [packages/llm/llm-pi-ai/src/stream.ts](packages/llm/llm-pi-ai/src/stream.ts)
- [packages/llm/llm-pi-ai/tests/adapter.e2e.ts](packages/llm/llm-pi-ai/tests/adapter.e2e.ts)
- [packages/llm/llm-pi-ai/tests/adapter.spec.ts](packages/llm/llm-pi-ai/tests/adapter.spec.ts)
- [packages/llm/llm-pi-ai/tests/catalog.spec.ts](packages/llm/llm-pi-ai/tests/catalog.spec.ts)
- [packages/llm/llm-pi-ai/tests/context.spec.ts](packages/llm/llm-pi-ai/tests/context.spec.ts)
- [packages/llm/llm-pi-ai/tests/conversation-updates.spec.ts](packages/llm/llm-pi-ai/tests/conversation-updates.spec.ts)
- [packages/llm/llm-pi-ai/tests/convert.spec.ts](packages/llm/llm-pi-ai/tests/convert.spec.ts)
- [packages/llm/llm-pi-ai/tests/dynamic-config.spec.ts](packages/llm/llm-pi-ai/tests/dynamic-config.spec.ts)
- [packages/llm/llm/README.i18n.yaml](packages/llm/llm/README.i18n.yaml)
- [packages/llm/llm/README.md](packages/llm/llm/README.md)
- [packages/llm/llm/README.zh.md](packages/llm/llm/README.zh.md)
- [packages/llm/llm/src/adapter-failure.ts](packages/llm/llm/src/adapter-failure.ts)
- [packages/llm/llm/src/content.ts](packages/llm/llm/src/content.ts)
- [packages/llm/llm/src/index.ts](packages/llm/llm/src/index.ts)
- [packages/llm/llm/src/types.ts](packages/llm/llm/src/types.ts)
- [packages/llm/llm/tests/content.spec.ts](packages/llm/llm/tests/content.spec.ts)
- [packages/llm/llm/tests/service.spec.ts](packages/llm/llm/tests/service.spec.ts)

</details>



## Purpose and Scope

This page provides a deep technical overview of the Large Language Model (LLM) subsystem in DeepSeek Harness (DSH). It covers the `LlmRuntime` service seam, adapter registration mechanics, the streaming protocol for model output, retry policies for robust request handling, token metering, and the detailed implementations of the two primary adapter plugins: DeepSeek’s official adapter (`@deepseek-ai/dsh-llm-deepseek`) and the multi-provider Pi.ai adapter (`@deepseek-ai/dsh-llm-pi-ai`).

This is a leaf page with no children, focused on explaining the full data flow, key classes/functions, protocol semantics, and configuration details.

Sources:  
[packages/llm/llm/src/index.ts:1-87](),  
[packages/llm/llm-deepseek/README.md:10-83](),  
[packages/llm/llm-pi-ai/README.md:10-102]()

---

## LlmRuntime & Adapter Registration

The `LlmRuntime` is the core LLM service seam registered into the Cordis plugin framework that acts as the centralized registry for model provider adapters and the orchestrator of LLM calls [packages/llm/llm/src/index.ts:40-100]().

### Key Concepts

- **LlmRuntime Service:**  
  Exposes the main interface for streaming model requests and manages provider adapters. It allows registering adapters to named provider routes, resolving and validating model metadata, executing streams with retry policies, and listing configurable provider routes [packages/llm/llm/src/index.ts:167-178]().

- **Adapter Registration:**  
  Adapters implementing the `LlmAdapter` abstract class are mounted for specific route identifiers (e.g., `deepseek-official`, `pi-ai`), guaranteeing exclusive ownership. Registration captures the provider’s retry policy for the runtime to apply during execution [packages/llm/llm/src/index.ts:167-178]().

- **Prepare Call:**  
  The `prepareCall(config, signal, configure?)` method pre-resolves the exact model info, the retry policy, and the bound adapter stream execution function, forming an immutable executable representation of the request context [packages/llm/llm/src/index.ts:63-64]().

- **Stream:**  
  The main runtime entry point is a streaming invocation returning an asynchronous iterable of `StreamChunk`s representing incremental tokens, reasoning, tool calls, usage, and finish events [packages/llm/llm/src/index.ts:71-78]().

### Diagram: Adapter Registration Flow Between Natural Language and Code Entities

Title: "Adapter Registration Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Config[""Provider Configuration (YAML / GUI)""]
        AdapterImpl[""LLM Adapter Implementation""]
    end

    subgraph "CodeEntitySpace"
        LRT[""LlmRuntime Service (packages/llm/llm/src/index.ts)""]
        ARH[""AdapterRegistrationHandle""]
        PAA[""PiAiAdapter Class (packages/llm/llm-pi-ai/src/adapter.ts)""]
        DSA[""DeepSeekAdapter Class (packages/llm/llm-deepseek/src/adapter.ts)""]
        ProfileResolver[""resolveProfiles() / resolveAdapterOptions()""]
    end

    Config -->|"Parses & resolves"| ProfileResolver
    ProfileResolver -->|"Instantiates"| PAA
    ProfileResolver -->|"Instantiates"| DSA
    PAA -->|"registerAdapter()"| LRT
    DSA -->|"registerAdapter()"| LRT
    LRT --> ARH
    ARH -.->|"Disposed on fiber exit"| FiberDispose[""Fiber Disposal""]
```

Sources:  
[packages/llm/llm/src/index.ts:167-178](),  
[packages/llm/llm-pi-ai/src/adapter.ts:84-115](),  
[packages/llm/llm-deepseek/src/adapter.ts:20-46]()

---

## Streaming Protocol & Chunk Assembly

Streaming completions from all adapters flow over a common protocol: an async iterable yielding fine-grained, *normalized* `StreamChunk` objects which represent fragments of a message or control signals. This protocol abstracts away provider-specific wire formats.

### StreamChunk Types

- **block-start / block-end:** Mark boundaries of logical content blocks (e.g., text blocks, reasoning steps, tool calls) [packages/llm/llm/src/types.ts:110-120]().
- **text-delta:** Contains incremental text fragment data from the model’s output [packages/llm/llm/src/types.ts:122-126]().
- **reasoning-delta:** Represents incremental internal reasoning text emitted by the model [packages/llm/llm/src/types.ts:128-132]().
- **usage:** Reports token usage metrics including input tokens, output tokens, total tokens [packages/llm/llm/src/types.ts:152-162]().
- **finish:** Denotes stream termination with success (`stop`), length cutoffs (`length`), content filter triggers, or errors (`error`, `aborted`) [packages/llm/llm/src/types.ts:164-184]().

### BlockAssembler

The raw `StreamChunk`s are processed by the `BlockAssembler` class to reconstruct full `Message` objects reflecting complete assistant/user/system turns. It maintains a state machine across chunk iteration and properly sequences block boundaries, handling potentially interleaved block types [packages/llm/llm/src/assembler.ts:49-65]().

### Diagram: Streaming Execution Flow with Retry Integration

Title: "Streaming Execution Flow"
```mermaid
sequenceDiagram
    participant NL as ""User or Agent: Natural Language Model Request""
    participant LRT as ""LlmRuntime.stream() (packages/llm/llm/src/index.ts)""
    participant RTY as ""llm-retry Middleware (packages/llm/llm-retry/src/index.ts)""
    participant ADP as ""Adapter Stream (DeepSeekAdapter / PiAiAdapter)""
    participant ASM as ""BlockAssembler (packages/llm/llm/src/assembler.ts)""

    NL->>RTY: "Request model generation stream"
    RTY->>LRT: "Intercept and start llm/stream waterfall"
    LRT->>ADP: "Execute requested adapter with bound options"
    ADP->>RTY: "Yield StreamChunk events"
    RTY->>ASM: "Assemble chunks into complete messages"
```

Sources:  
[packages/llm/llm/src/index.ts:71-78](),  
[packages/llm/llm/src/assembler.ts:49-65]()

---

## Implementation: DeepSeek Adapter

The `DeepSeekAdapter` provides direct integration with DeepSeek’s official API route `deepseek-official` [packages/llm/llm-deepseek/src/adapter.ts:20-28](). It is implemented in the package `@deepseek-ai/dsh-llm-deepseek` and typically configured with an API key environment variable.

### Key Features

- Uses **HTTP fetch** calls to the DeepSeek Messages endpoint (`/v1/messages`) and Files API (`/v1/files`) for attachments and uploads [packages/llm/llm-deepseek/README.md:79-83]().
- Implements streaming via Server-Sent Events (SSE) using a custom SSE parser to handle incremental message chunks [packages/llm/llm-deepseek/src/adapter.ts:15-16]().
- Supports rich data types such as text segments, reasoning blocks, tool calls and results, and image inputs via `DeepSeekFileStore` file upload offloading with fallback to inline base64 encoding [packages/llm/llm-deepseek/README.md:92-100]().
- Injects request metadata headers such as `userAgent()`, session identifiers, and timeout watchdogs (`idleWatchdog`) for robustness [packages/llm/llm-deepseek/src/adapter.ts:51-68]().

Sources:  
[packages/llm/llm-deepseek/README.md:12-83](),  
[packages/llm/llm-deepseek/src/adapter.ts:20-75](),  
[packages/llm/llm-deepseek/tests/adapter.spec.ts:66-133]()

---

## Implementation: Pi.ai Adapter

The `PiAiAdapter` integrates multiple LLM providers and OpenAI-compatible gateways under one roof via the `pi-ai` library, enabling routing, catalog merging, and unified streaming [packages/llm/llm-pi-ai/README.md:12-28]().

### Key Features

- Supports multiple provider routes configured dynamically, each with its own endpoint, models, and credentials [packages/llm/llm-pi-ai/README.md:12-102]().
- Resolves provider profiles and credentials on each request, supporting OAuth and interactive key sign-in flows [packages/llm/llm-pi-ai/README.md:90-110]().
- Maps reasoning effort levels (`off`, `low`, `high`, `max`) to provider-specific wire spellings [packages/llm/llm-pi-ai/src/config.ts:38-40]().
- Includes dynamic model catalog discovery and normalization, supporting built-in and hand-declared models together [packages/llm/llm-pi-ai/src/index.ts:70-90]().

### Diagram: Mapping Natural Language Provider Routing to Code Entities

Title: "Pi.ai Provider Routing Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Config[""Profile Providers Config (YAML/GUI)""]
        CredentialStore[""Credentials (OAuth, API Keys)""]
        ModelRequests[""User / Agent Model Call Requests""]
    end

    subgraph "CodeEntitySpace"
        Resolution[""Profile Resolver (resolveProfiles in src/config.ts)""]
        AuthResolver[""Credential Resolver (resolveApiKey in PiAiAdapter)""]
        PiAiAdpt[""PiAiAdapter Class (packages/llm/llm-pi-ai/src/adapter.ts)""]
        PiAiLibrary[""pi-ai Provider Library""]
        LlmRt[""LlmRuntime (packages/llm/llm/src/index.ts)""]
    end

    Config --> Resolution
    CredentialStore --> AuthResolver
    ModelRequests --> LlmRt
    LlmRt --> PiAiAdpt
    PiAiAdpt --> AuthResolver
    PiAiAdpt --> PiAiLibrary
    PiAiLibrary --> PiAiAdpt
```

Sources:  
[packages/llm/llm-pi-ai/README.md:12-102](),  
[packages/llm/llm-pi-ai/src/adapter.ts:84-145](),  
[packages/llm/llm-pi-ai/tests/adapter.spec.ts:70-130]()

---

## Retry Policies & Error Handling

The LLM subsystem implements robust retry capabilities structured in two layers:

1. **Provider-Level Retry Policy:** Each adapter declares a `RetryPolicy` in its provider info, capturing its own recommended retry modes, delay patterns, and max retries [packages/llm/llm/src/retry-policy.ts:39-55]().
2. **Retry Middleware:** Implemented as a Cordis waterfall extension on the `llm/stream` event, wrapping the `stream` call, intercepting failures, and retrying according to the resolved policy [packages/llm/llm/src/index.ts:62-78]().

### Error Normalization

Adapters normalize HTTP or protocol-specific errors into stable `LlmError` codes [packages/llm/llm/src/index.ts:96-131]():

| Error Code | Meaning | Source |
|---|---|---|
| `INVALID_CREDENTIAL` | Malformed API key or invalid credential format | [packages/llm/llm/src/error.ts:32-40]() |
| `MISSING_CREDENTIAL` | No API key found for the route | [packages/llm/llm/src/index.ts:151-160]() |
| `RATE_LIMIT` | Provider responded HTTP 429 | [packages/llm/llm/src/types.ts:197-200]() |
| `CONTEXT_WINDOW_EXCEEDED` | Request token count exceeds model limit | [packages/llm/llm/src/types.ts:198-202]() |

Sources:  
[packages/llm/llm/src/index.ts:80-131](),  
[packages/llm/llm/src/types.ts:194-205]()

---

## Token Metering and Request Limits

Both adapters enforce configurable caps on output tokens (`maxTokens`), image payload byte sizes and counts, request timeout limits (`streamIdleTimeoutMs`), and file upload expiry & quota cleanup for images uploaded to file endpoints. Usage statistics are tracked in `usage` chunks for accounting and operational telemetry [packages/llm/llm/src/types.ts:152-162]().

Sources:  
[packages/llm/llm/src/types.ts:152-162](),  
[packages/llm/llm-deepseek/README.md:54-74](),  
[packages/llm/llm-pi-ai/README.md:75-90]()

---

# Summary

- `LlmRuntime` is the core seam that registers and dispatches among multiple adapters, offers a unified streaming interface via `StreamChunk`, and enforces retry policies.
- The DeepSeek Adapter provides direct integration with the DeepSeek official API, including rich image input support and a custom SSE streaming protocol.
- The Pi.ai Adapter multiplexes multiple providers under the pi-ai ecosystem, supports dynamic routing and catalogs, and interfaces with OAuth and API key credentials.
- Retry policies are configured on registration and executed via middleware to allow transparent robust recovery.
- The streaming protocol normalizes all output into incremental `StreamChunk` events assembled by `BlockAssembler` into fully typed messages.

Sources:  
[packages/llm/llm/src/index.ts:1-87](),  
[packages/llm/llm-deepseek/README.md:10-83](),  
[packages/llm/llm-pi-ai/README.md:10-102]()

---

# Page: Context Compaction, Spill & Storage

# Context Compaction, Spill & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/persistence-catalog.i18n.yaml](docs/persistence-catalog.i18n.yaml)
- [docs/persistence-catalog.md](docs/persistence-catalog.md)
- [docs/persistence-catalog.zh.md](docs/persistence-catalog.zh.md)
- [docs/persistence-changes/historical-formats/README.i18n.yaml](docs/persistence-changes/historical-formats/README.i18n.yaml)
- [docs/persistence-changes/historical-formats/README.md](docs/persistence-changes/historical-formats/README.md)
- [docs/persistence-changes/historical-formats/README.zh.md](docs/persistence-changes/historical-formats/README.zh.md)
- [docs/persistence-schema.json](docs/persistence-schema.json)
- [docs/subsystems/session.i18n.yaml](docs/subsystems/session.i18n.yaml)
- [docs/subsystems/session.md](docs/subsystems/session.md)
- [docs/subsystems/session.zh.md](docs/subsystems/session.zh.md)
- [packages/core/agent-loop/tests/request-reconstruction.spec.ts](packages/core/agent-loop/tests/request-reconstruction.spec.ts)
- [packages/core/session/README.i18n.yaml](packages/core/session/README.i18n.yaml)
- [packages/core/session/README.md](packages/core/session/README.md)
- [packages/core/session/README.zh.md](packages/core/session/README.zh.md)
- [packages/core/session/src/index.ts](packages/core/session/src/index.ts)
- [packages/core/session/src/surface.ts](packages/core/session/src/surface.ts)
- [packages/core/session/src/types.ts](packages/core/session/src/types.ts)
- [packages/core/session/tests/append.spec.ts](packages/core/session/tests/append.spec.ts)
- [packages/core/session/tests/append.type-test.ts](packages/core/session/tests/append.type-test.ts)
- [packages/core/session/tests/session.spec.ts](packages/core/session/tests/session.spec.ts)
- [packages/core/session/tests/surface.spec.ts](packages/core/session/tests/surface.spec.ts)

</details>



This section details how long conversations stay within model context bounds in DeepSeek Harness (`dsh`), covering the compaction seam and its built-in strategies, the `/compact` user command, the spill subsystem for handling oversized payloads, and the persistence key-value storage layer used across plugins.

## 1. Purpose & Scope

As agent conversations grow, token counts eventually exceed context window limits or increase inference latency and cost. DeepSeek Harness provides a structured mechanism to prune, compact, spill large payloads to external references, and persist state safely via an event-sourced session ledger [`packages/core/session/src/index.ts:1-7`].

Sources:
- `packages/core/session/src/index.ts:1-7`

---

## 2. The Compaction Seam & Strategies

The compaction seam allows pluggable strategies to summarize or prune conversation history without destroying the underlying append-only `Session` log [`packages/core/session/README.md:10-14`] or breaking derived message projection (`deriveMessages()`) [`packages/core/session/src/surface.ts:120-152`]. Compaction relies on specific event types such as `compaction/start`, `compaction/summary`, `compaction/end`, and `compaction/prune` declared in the session event map [`docs/persistence-catalog.md:34-37`].

### Architecture of Compaction Strategies (Code Entity Bridge)

```mermaid
graph TD
  SessionStore["SessionStore"] --> Session["Session"]
  Session --> CompactionSeam["CompactionSeam"]
  CompactionSeam --> BasicStrategy["BasicCompactionStrategy"]
  CompactionSeam --> ImageOffload["ImageOffloadStrategy"]
  CompactionSeam --> ToolPruner["ToolResultPruner"]
  BasicStrategy --> SurfaceManager["SurfaceManager"]
  SurfaceManager --> foldSurface["foldSurface()"]
  Session --> deriveMessages["deriveEventMessage()"]
```
Sources:
- `packages/core/session/src/index.ts:38-42`
- `packages/core/session/src/surface.ts:18-20`
- `docs/persistence-catalog.md:34-37`

### Strategies
- **Basic Compaction**: Summarizes older turns into a checkpoint message while retaining recent history.
- **Image-Offload Strategy**: Extracts bulky base64 image attachments or file blobs from user/assistant messages and replaces them with storage references or lightweight stubs.
- **Tool-Result-Pruner Strategy**: Strips verbose tool output bodies from older `tool/result` events while preserving their success/failure status and call IDs.

Sources:
- `packages/core/session/README.md:10-14`
- `packages/core/session/src/types.ts:95-136`

---

## 3. The `/compact` Command & Surface Replacement Flow

Users and automated agents can trigger compaction via the `/compact` command. This issues surface replacement operations (`SurfaceOp`) in the session log [`packages/core/session/src/surface.ts:18-20`].

### Surface Replacement Data Flow

```mermaid
sequenceDiagram
  participant User as "UserCommand"
  participant Session as "Session"
  participant SurfaceManager as "SurfaceManager"
  participant SurfaceFold as "foldSurface()"
  
  User->>Session: append("compaction/start", data, {surfaceOp})
  Session->>SurfaceManager: validateSurfaceMetadata()
  SurfaceManager->>SurfaceFold: foldSurface(events)
  SurfaceFold-->>Session: projectedMessages & nodes
  Session->>Session: deriveMessages()
```
Sources:
- `packages/core/session/src/index.ts:40-76`
- `packages/core/session/src/surface.ts:110-152`

---

## 4. The Spill Subsystem for Oversized Payloads

When tool outputs or user attachments exceed safe inline JSON sizes, the spill subsystem intercepts them. Oversized payloads are written to local blob storage or SQLite tables, leaving a lightweight reference pointer in the `SessionEvent` data structure (`tool/result` or `user/message`) [`packages/core/session/src/types.ts:123-133`].

Sources:
- `packages/core/session/src/types.ts:123-133`

---

## 5. Storage Key-Value Layer (JSON/SQLite/Domain) Used by Plugins

Plugins and persistence layers utilize a multi-backend storage abstraction supporting JSON file stores, SQLite databases (`@deepseek-ai/dsh-session-persistence-jsonl`), and domain-specific key-value scopes [`packages/core/session/src/types.ts:93-136`].

```mermaid
graph TD
  PluginService["PluginService"] --> KeyValueLayer["KeyValueStore"]
  KeyValueLayer --> JsonPersistence["JsonlSessionPersistence"]
  KeyValueLayer --> SqliteStore["SqliteSessionHandle"]
  KeyValueLayer --> DomainStore["DomainScopeStore"]
```
Sources:
- `packages/core/session/src/types.ts:93-136`
- `packages/core/session/src/index.ts:9-16`

---

# Page: Execution Environment

# Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/filesystem.i18n.yaml](docs/subsystems/filesystem.i18n.yaml)
- [docs/subsystems/filesystem.md](docs/subsystems/filesystem.md)
- [docs/subsystems/filesystem.zh.md](docs/subsystems/filesystem.zh.md)
- [packages/fs/fs-local/README.i18n.yaml](packages/fs/fs-local/README.i18n.yaml)
- [packages/fs/fs-local/README.md](packages/fs/fs-local/README.md)
- [packages/fs/fs-local/README.zh.md](packages/fs/fs-local/README.zh.md)
- [packages/fs/fs-local/src/fsio.ts](packages/fs/fs-local/src/fsio.ts)
- [packages/fs/fs-local/src/index.ts](packages/fs/fs-local/src/index.ts)
- [packages/fs/fs-local/tests/filesystem.spec.ts](packages/fs/fs-local/tests/filesystem.spec.ts)
- [packages/fs/fs-local/tests/fsio.spec.ts](packages/fs/fs-local/tests/fsio.spec.ts)
- [packages/fs/fs/README.i18n.yaml](packages/fs/fs/README.i18n.yaml)
- [packages/fs/fs/README.md](packages/fs/fs/README.md)
- [packages/fs/fs/README.zh.md](packages/fs/fs/README.zh.md)
- [packages/fs/fs/src/index.ts](packages/fs/fs/src/index.ts)
- [packages/fs/fs/src/types.ts](packages/fs/fs/src/types.ts)
- [packages/fs/fs/tests/service.spec.ts](packages/fs/fs/tests/service.spec.ts)
- [packages/subprocess/subprocess-local/README.i18n.yaml](packages/subprocess/subprocess-local/README.i18n.yaml)
- [packages/subprocess/subprocess-local/README.md](packages/subprocess/subprocess-local/README.md)
- [packages/subprocess/subprocess-local/README.zh.md](packages/subprocess/subprocess-local/README.zh.md)
- [packages/subprocess/subprocess-local/src/index.ts](packages/subprocess/subprocess-local/src/index.ts)
- [packages/subprocess/subprocess-local/src/linux-scope.ts](packages/subprocess/subprocess-local/src/linux-scope.ts)
- [packages/subprocess/subprocess-local/src/managed-owner.ts](packages/subprocess/subprocess-local/src/managed-owner.ts)
- [packages/subprocess/subprocess-local/src/process-inspector.ts](packages/subprocess/subprocess-local/src/process-inspector.ts)
- [packages/subprocess/subprocess-local/src/runner-launch.ts](packages/subprocess/subprocess-local/src/runner-launch.ts)
- [packages/subprocess/subprocess-local/src/spawn-runner.ts](packages/subprocess/subprocess-local/src/spawn-runner.ts)
- [packages/subprocess/subprocess-local/src/spawn.ts](packages/subprocess/subprocess-local/src/spawn.ts)
- [packages/subprocess/subprocess-local/src/terminal.ts](packages/subprocess/subprocess-local/src/terminal.ts)
- [packages/subprocess/subprocess-local/src/windows-inspector.ts](packages/subprocess/subprocess-local/src/windows-inspector.ts)
- [packages/subprocess/subprocess-local/src/windows-job.ts](packages/subprocess/subprocess-local/src/windows-job.ts)
- [packages/subprocess/subprocess-local/tests/linux-scope.spec.ts](packages/subprocess/subprocess-local/tests/linux-scope.spec.ts)
- [packages/subprocess/subprocess-local/tests/local.spec.ts](packages/subprocess/subprocess-local/tests/local.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-containment.spec.ts](packages/subprocess/subprocess-local/tests/native-containment.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-windows.spec.ts](packages/subprocess/subprocess-local/tests/native-windows.spec.ts)
- [packages/subprocess/subprocess-local/tests/process-inspector.spec.ts](packages/subprocess/subprocess-local/tests/process-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts](packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn.spec.ts](packages/subprocess/subprocess-local/tests/spawn.spec.ts)
- [packages/subprocess/subprocess-local/tests/terminal.spec.ts](packages/subprocess/subprocess-local/tests/terminal.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts](packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-job.spec.ts](packages/subprocess/subprocess-local/tests/windows-job.spec.ts)
- [packages/subprocess/win32-process/README.i18n.yaml](packages/subprocess/win32-process/README.i18n.yaml)
- [packages/subprocess/win32-process/README.md](packages/subprocess/win32-process/README.md)
- [packages/subprocess/win32-process/README.zh.md](packages/subprocess/win32-process/README.zh.md)
- [packages/subprocess/win32-process/src/abi.ts](packages/subprocess/win32-process/src/abi.ts)
- [packages/subprocess/win32-process/src/ffi.ts](packages/subprocess/win32-process/src/ffi.ts)
- [packages/subprocess/win32-process/src/index.ts](packages/subprocess/win32-process/src/index.ts)
- [packages/subprocess/win32-process/src/process.ts](packages/subprocess/win32-process/src/process.ts)
- [packages/subprocess/win32-process/tests/ordinary-process.spec.ts](packages/subprocess/win32-process/tests/ordinary-process.spec.ts)
- [packages/subprocess/win32-process/verify/abi-probe.cpp](packages/subprocess/win32-process/verify/abi-probe.cpp)

</details>



The **Execution Environment** in `dsh` manages how the system interacts with the host filesystem, spawns native processes, applies security policies, and distributes native platform binaries or remote execution targets. It is built on the **Capability Seam** pattern, where high-level tools and agents interact with abstract interfaces (`ctx.fs`, `ctx.subprocess`, `ctx.sandbox`, `ctx.ssh`) that are fulfilled by specific provider plugins [packages/fs/fs-local/src/fsio.ts:2-5]().

This is a parent overview page. For granular details on specific sub-topics, see the child pages:
- [Filesystem Tools & Observation](#4.1) — Covers the `ctx.fs` capability seam, local filesystem provider (`fs-local`), read/write/edit tools, glob and ripgrep search tools, observation policies, attachments, and the string-replace editor.
- [Shell, Subprocess & Terminal](#4.2) — Covers the subprocess seam, local spawning mechanics, Windows job objects, bash/pwsh tools, persistent PTY sessions, terminal tools, and cloud sandbox backends.
- [Sandboxing & Security](#4.3) — Covers the sandbox seam, local sandboxing (Landlock on Linux), Windows ACL restricted tokens, `landlock-run`, the approval seam, and sandbox policy configuration.
- [Native System Packages & Platform Binaries](#4.4) — Covers the `native/` sub-workspace, launcher binaries, the `flock` native addon, prebuilt packages, CLI and flock contracts, release scripts, and native pickers.
- [SSH & Remote Execution Backends](#4.5) — Covers the `packages/ssh` family, remote ssh services, helper runtimes, and remote execution providers (`fs-ssh`, `subprocess-ssh`, `sandbox-ssh`) targeting remote hosts and LSP integration.

Sources: [packages/fs/fs-local/src/fsio.ts:2-5]()

---

## 4.1 Filesystem Tools & Observation

The filesystem layer offers a unified interface for file operations focusing on safety, atomicity, and observation tracking. Writes use a write-then-rename pattern inside private sibling directories, preventing partial file corruption and ensuring consistency by atomic replacement [packages/fs/fs-local/src/fsio.ts:2-5](). Files are resolved to realpath-based target keys (`FsTargetKey`) so aliases share a single backing store state [packages/fs/fs-local/src/fsio.ts:106-111](). 

For granular details on the filesystem capability seam (`ctx.fs`), local provider implementations (`LocalFileSystem`), file search tools (`tool-fs-search`), observation policies, and the string-replace editor, see the dedicated child page [Filesystem Tools & Observation](#4.1).

Sources: [packages/fs/fs-local/src/fsio.ts:1-152]()

---

## 4.2 Shell, Subprocess & Terminal

The `dsh` subprocess layer manages detached and well-contained OS process trees, ensuring descendant processes do not outlive their parent handles. It relies on POSIX process groups and Windows Job objects (`spawnCurrentTokenJobProcess`) to maintain containment [packages/subprocess/subprocess-local/src/spawn.ts:2-6](), [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts:97-101](). The local subprocess runtime (`LocalSubprocessRuntime`) supports spawning ordinary child processes with flexible stdio dispositions, bounded output collection via `OutputCollector`, and complex process lifecycle management including signal delivery ordering [packages/subprocess/subprocess-local/src/index.ts:64-100](), [packages/subprocess/subprocess-local/src/spawn.ts:126-143]().

For a deep dive into spawning, job object support, persistent PTY sessions, terminal tool support, and cloud sandbox backends, see [Shell, Subprocess & Terminal](#4.2).

Sources: [packages/subprocess/subprocess-local/src/index.ts:37-156](), [packages/subprocess/subprocess-local/src/spawn.ts:1-160](), [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts:97-101]()

---

## 4.3 Sandboxing & Security

The execution environment enforces isolation and security boundaries by sandboxing subprocess execution. On Linux, Landlock-based restrictions are implemented via native bindings (`probeLinuxNative`, `launchLinuxScope`) to confine filesystem access and capabilities [packages/subprocess/subprocess-local/src/linux-scope.ts:158-164](). On Windows, sandboxing uses restricted security tokens and DACL modifiers for access control list enforcement. High-risk filesystem mutations and external subprocesses are gated by user approval flows.

For detailed coverage of sandbox policy construction, Landlock rule configuration, Windows ACL handling, and approval seam integration, see [Sandboxing & Security](#4.3).

Sources: [packages/subprocess/subprocess-local/src/linux-scope.ts:158-164](), [packages/subprocess/subprocess-local/src/spawn.ts:43-53]()

---

## 4.4 Native System Packages & Platform Binaries

Native system packages and platform binaries live in the `native/` sub-workspace and include platform-specific launcher executables, native addons like `flock`, and prebuilt packages targeting combinations of `linux` and `darwin` on `x64` and `arm64` architectures. These components enforce CLI contracts and packager scripts to build, release, and publish platform-specific binaries, alongside native-command and directory pickers.

See [Native System Packages & Platform Binaries](#4.4) for full exposition on launcher binaries, prebuild package management, and release automation.

Sources: [packages/subprocess/subprocess-local/README.md:10-57]()

---

## 4.5 SSH & Remote Execution Backends

The `packages/ssh` family provides remote execution capabilities by wiring remote providers into the standard capability seams. It includes the ssh service, helper runtime, `fs-ssh`, `subprocess-ssh`, and `sandbox-ssh` providers that allow `ctx.fs`, `ctx.subprocess`, and `ctx.sandbox` to transparently target a remote host, alongside LSP integration packages.

For details on remote provider setup, tunnel protocols, and cross-host routing, see [SSH & Remote Execution Backends](#4.5).

Sources: [packages/subprocess/subprocess-local/src/index.ts:64-100]()

---

## Execution Lifecycle Overview

The execution environment coordinates subprocess startup, lifecycle, output collection, and teardown through a well-defined multi-stage lifecycle. This process ensures subprocess containment, reliable output retrieval, and proper resource release, especially during host shutdown.

Subprocess Lifecycle & Cleanup
```mermaid
sequenceDiagram
    participant C as "Context"
    participant R as "LocalSubprocessRuntime"
    participant S as "spawn.ts"
    participant P as "OSProcess"

    C->>R: "spawn(spec)"
    R->>S: "spawnSubprocess()"
    S->>P: "child_process.spawn()"
    R->>R: "live.add(handle)"
    
    alt Host Exit (SIGINT/SIGTERM)
        R->>R: "terminateForHostExit()"
        R->>P: "terminate (SIGTERM -> SIGKILL)"
    else Normal Disposal
        C->>R: "dispose()"
        R->>P: "terminate()"
        P-->>R: "waitForExit()"
        R->>R: "live.delete(handle)"
    end
```
Sources: [packages/subprocess/subprocess-local/src/index.ts:49-105](), [packages/subprocess/subprocess-local/src/spawn.ts:132-157]()

---

## Bridging Natural Language Tools to Code Entities in the Execution Environment

The following diagrams illustrate how `dsh` translates natural language tool requests into concrete code entities responsible for filesystem and subprocess management.

Tool to Execution Flow Mapping
```mermaid
graph TD
  subgraph NaturalLanguageSpace
    A["Agent -> ToolRuntime"] -- "read/write/edit files" --> B["tool-fs"]
    A -- "search files (glob, ripgrep)" --> C["tool-fs-search"]
    A -- "bash command or shell script" --> D["tool-bash"]
  end

  subgraph CapabilitySeams
    B --> E["Filesystem Capability Seam (ctx.fs)"]
    C --> E
    D --> F["Subprocess Capability Seam (ctx.subprocess)"]
  end

  subgraph PlatformProviders
    E --> G["LocalFileSystem (fs-local)"]
    F --> H["LocalSubprocessRuntime (subprocess-local)"]
  end

  subgraph OSOperations
    G --> I["Host Filesystem APIs"]
    H --> J["Child Process & PTY APIs"]
  end
```
Sources: [packages/subprocess/subprocess-local/src/index.ts:37-156]()

Key Code Entities and Providers
```mermaid
graph LR
  LocalSubprocessRuntime["LocalSubprocessRuntime\n(packages/subprocess/subprocess-local/src/index.ts)"]
  spawnTS["spawn.ts\n(packages/subprocess/subprocess-local/src/spawn.ts)"]
  runnerLaunchTS["runner-launch.ts\n(packages/subprocess/subprocess-local/src/runner-launch.ts)"]
  runnerProtocolTS["runner-protocol.ts\n(packages/subprocess/subprocess-local/src/runner-protocol.ts)"]

  LocalFileSystem["LocalFileSystem\n(packages/fs/fs-local/src/index.ts)"]
  fsioTS["fsio.ts\n(packages/fs/fs-local/src/fsio.ts)"]

  LocalSubprocessRuntime --> spawnTS
  spawnTS --> runnerLaunchTS
  spawnTS --> runnerProtocolTS

  LocalFileSystem --> fsioTS
```
Sources: [packages/subprocess/subprocess-local/src/index.ts:20-47](), [packages/fs/fs-local/src/index.ts:1-20]()

---

# Page: Filesystem Tools & Observation

# Filesystem Tools & Observation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/filesystem.i18n.yaml](docs/subsystems/filesystem.i18n.yaml)
- [docs/subsystems/filesystem.md](docs/subsystems/filesystem.md)
- [docs/subsystems/filesystem.zh.md](docs/subsystems/filesystem.zh.md)
- [docs/upgrade-guide/v0.2.2-rc.1/attachment-error-codes/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-rc.1/attachment-error-codes/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-rc.1/attachment-error-codes/guide.md](docs/upgrade-guide/v0.2.2-rc.1/attachment-error-codes/guide.md)
- [docs/upgrade-guide/v0.2.2-rc.1/attachment-error-codes/guide.zh.md](docs/upgrade-guide/v0.2.2-rc.1/attachment-error-codes/guide.zh.md)
- [docs/upgrade-guide/v0.2.2-rc.2/shell-fs-tool-error-codes/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-rc.2/shell-fs-tool-error-codes/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-rc.2/shell-fs-tool-error-codes/guide.md](docs/upgrade-guide/v0.2.2-rc.2/shell-fs-tool-error-codes/guide.md)
- [docs/upgrade-guide/v0.2.2-rc.2/shell-fs-tool-error-codes/guide.zh.md](docs/upgrade-guide/v0.2.2-rc.2/shell-fs-tool-error-codes/guide.zh.md)
- [packages/fs/fs-local/README.i18n.yaml](packages/fs/fs-local/README.i18n.yaml)
- [packages/fs/fs-local/README.md](packages/fs/fs-local/README.md)
- [packages/fs/fs-local/README.zh.md](packages/fs/fs-local/README.zh.md)
- [packages/fs/fs-local/src/fsio.ts](packages/fs/fs-local/src/fsio.ts)
- [packages/fs/fs-local/src/index.ts](packages/fs/fs-local/src/index.ts)
- [packages/fs/fs-local/tests/filesystem.spec.ts](packages/fs/fs-local/tests/filesystem.spec.ts)
- [packages/fs/fs-local/tests/fsio.spec.ts](packages/fs/fs-local/tests/fsio.spec.ts)
- [packages/fs/fs/README.i18n.yaml](packages/fs/fs/README.i18n.yaml)
- [packages/fs/fs/README.md](packages/fs/fs/README.md)
- [packages/fs/fs/README.zh.md](packages/fs/fs/README.zh.md)
- [packages/fs/fs/src/index.ts](packages/fs/fs/src/index.ts)
- [packages/fs/fs/src/types.ts](packages/fs/fs/src/types.ts)
- [packages/fs/fs/tests/service.spec.ts](packages/fs/fs/tests/service.spec.ts)
- [packages/fs/tool-fs-search/README.i18n.yaml](packages/fs/tool-fs-search/README.i18n.yaml)
- [packages/fs/tool-fs-search/README.md](packages/fs/tool-fs-search/README.md)
- [packages/fs/tool-fs-search/README.zh.md](packages/fs/tool-fs-search/README.zh.md)
- [packages/fs/tool-fs-search/src/glob.ts](packages/fs/tool-fs-search/src/glob.ts)
- [packages/fs/tool-fs-search/src/grep.ts](packages/fs/tool-fs-search/src/grep.ts)
- [packages/fs/tool-fs-search/src/index.ts](packages/fs/tool-fs-search/src/index.ts)
- [packages/fs/tool-fs-search/src/search-core.ts](packages/fs/tool-fs-search/src/search-core.ts)
- [packages/fs/tool-fs-search/tests/integration.spec.ts](packages/fs/tool-fs-search/tests/integration.spec.ts)
- [packages/fs/tool-fs-search/tests/tools.spec.ts](packages/fs/tool-fs-search/tests/tools.spec.ts)
- [packages/fs/tool-fs/README.i18n.yaml](packages/fs/tool-fs/README.i18n.yaml)
- [packages/fs/tool-fs/README.md](packages/fs/tool-fs/README.md)
- [packages/fs/tool-fs/README.zh.md](packages/fs/tool-fs/README.zh.md)
- [packages/fs/tool-fs/package.json](packages/fs/tool-fs/package.json)
- [packages/fs/tool-fs/src/edit.ts](packages/fs/tool-fs/src/edit.ts)
- [packages/fs/tool-fs/src/image-error.ts](packages/fs/tool-fs/src/image-error.ts)
- [packages/fs/tool-fs/src/index.ts](packages/fs/tool-fs/src/index.ts)
- [packages/fs/tool-fs/src/read-image.ts](packages/fs/tool-fs/src/read-image.ts)
- [packages/fs/tool-fs/src/read.ts](packages/fs/tool-fs/src/read.ts)
- [packages/fs/tool-fs/src/sandbox.ts](packages/fs/tool-fs/src/sandbox.ts)
- [packages/fs/tool-fs/src/session-cwd.ts](packages/fs/tool-fs/src/session-cwd.ts)
- [packages/fs/tool-fs/src/write.ts](packages/fs/tool-fs/src/write.ts)
- [packages/fs/tool-fs/tests/integration.spec.ts](packages/fs/tool-fs/tests/integration.spec.ts)
- [packages/fs/tool-fs/tests/read-image.spec.ts](packages/fs/tool-fs/tests/read-image.spec.ts)
- [packages/fs/tool-fs/tests/tools.spec.ts](packages/fs/tool-fs/tests/tools.spec.ts)
- [packages/fs/tool-fs/tsconfig.json](packages/fs/tool-fs/tsconfig.json)
- [snapshots/session/read-image-text-route/session.v4.jsonl](snapshots/session/read-image-text-route/session.v4.jsonl)

</details>



This page covers the filesystem subsystem of the DeepSeek Harness (DSH), providing a technical breakdown of the `ctx.fs` capability seam, the host-local filesystem backend (`@deepseek-ai/dsh-fs-local`), model-facing filesystem tools (`@deepseek-ai/dsh-tool-fs`), filesystem search capabilities (`@deepseek-ai/dsh-tool-fs-search`), observation policies, durable attachments, and string-replacement editor mechanics.

Sources: `[packages/fs/fs-local/README.md:10-13]()`, `[packages/fs/tool-fs/README.md:10-13]()`

---

## 1. Filesystem Capability Seam (`ctx.fs`)

The central abstraction for all file operations in DSH is defined by the abstract `FileSystem` class acting as the `ctx.fs` capability seam. This class provides a unified interface for path resolution, metadata inspection, file reading/streaming, and atomic mutations.

### Core Primitives

- **`resolve(path, opts)`**: Maps a logical path to an `FsTarget`, encapsulating a stable `targetKey` (typically the file's `realpath`) and a `displayPath` for user surfaces `[packages/fs/fs-local/src/fsio.ts:112-117]`, `[packages/fs/fs-local/src/index.ts:147-152]()`.
- **`stat(target, signal?)` / `lstat(path, opts?, signal?)`**: Retrieves file metadata including an opaque version token `FsVersion` encoding device, inode, size, and nanosecond timestamps for optimistic concurrency checks `[packages/fs/fs-local/src/fsio.ts:76-78]`, `[packages/fs/fs-local/src/index.ts:171-182]()`.
- **`readText(target, signal?)` / `streamText(target, signal?)`**: Reads or streams UTF-8 files while rejecting binary payloads via early sampling `[packages/fs/fs-local/src/fsio.ts:18-21]()`.
- **`writeText(target, content, intent?)` / `editText(target, edit, expected?, signal?, sandbox?)`**: Performs atomic mutations guarded by optional intent-based concurrency checks, serializing concurrent writes via per-target FIFO locks `[packages/fs/fs-local/src/index.ts:107-145]()`.

Title: "Natural Language Path Resolution to Code Entities"
```mermaid
graph TD
    UserRequestedPath["UserRequestedPath"] --> LocalFileSystemresolve["LocalFileSystem.resolve()"]
    LocalFileSystemresolve --> resolveLocalTarget["resolveLocalTarget()"]
    resolveLocalTarget --> expandHomePrefix["expandHomePrefix()"]
    expandHomePrefix --> realpath["realpath()"]
    realpath --> FsTarget["FsTarget"]
    FsTarget --> LocalFileSystemlocks["LocalFileSystem.locks"]
```
Sources: `[packages/fs/fs-local/src/index.ts:124-145]()`, `[packages/fs/fs-local/src/fsio.ts:112-151]()`

Sources: `[packages/fs/fs-local/src/index.ts:74-145]()`, `[packages/fs/fs-local/src/fsio.ts:76-151]()`

---

## 2. Local Filesystem Implementation (`fs-local`)

The `LocalFileSystem` class implements the `ctx.fs` seam over the host filesystem `[packages/fs/fs-local/src/index.ts:74-78]()`.

### Path Resolution and Realpath Identity

Relative paths resolve against a configurable `cwd` (defaulting to `process.cwd()`), while absolute paths ignore it. Symlinks are resolved to their physical targets to maintain stable identities across creates and modifications `[packages/fs/fs-local/src/index.ts:51-53]`, `[packages/fs/fs-local/src/index.ts:147-152]()`.

### Atomic Writes and Edits

Mutations follow a safe multi-step lifecycle implemented in `src/fsio.ts`:
1. **Private Staging**: Writes stage into a temporary file inside a private sibling directory next to the target path `[packages/fs/fs-local/src/fsio.ts:4-5]()`.
2. **Security Descriptor Preservation**: POSIX permissions are preserved; Windows ACLs and DACLs are retained using specialized Win32 helpers (`copyFileDaclWin32` and `replaceFileWin32`) `[packages/fs/fs-local/src/fsio.ts:16]()`.
3. **Fsync and Atomic Publish**: The temp file is flushed and atomically renamed to replace the target `[packages/fs/fs-local/src/index.ts:46]()`.
4. **Edits**: Literal edits parse content under version locks, apply string substitutions with LF normalization, restore dominant line endings, and republish atomically `[packages/fs/fs-local/src/index.ts:30-47]()`.

### Watching Filesystem Changes

The backend utilizes `chokidar` to monitor file and directory mutations, establishing scoped watchers that track creations, updates, and removals efficiently `[packages/fs/fs-local/src/index.ts:75-96]()`.

Sources: `[packages/fs/fs-local/src/index.ts:74-175]()`, `[packages/fs/fs-local/src/fsio.ts:1-153]()`

---

## 3. Model-Facing Filesystem Tools (`tool-fs`)

The `@deepseek-ai/dsh-tool-fs` package provides model-facing tools for reading, writing, editing, and patching files `[packages/fs/tool-fs/README.md:10-13]()`.

### Tool Suite

| Tool | Arguments | Behavior |
|---|---|---|
| `read` | `file_path`, `offset?`, `limit?` | Returns line-numbered UTF-8 text with pagination controls and streaming support for large files `[packages/fs/tool-fs/README.md:48]()` |
| `read_image` | `file_path` | Inspects and persists PNG, JPEG, WebP, or GIF images via durable attachment stores `[packages/fs/tool-fs/README.md:49]()` |
| `write` | `file_path`, `content` | Creates or atomically replaces files with optional version guards `[packages/fs/tool-fs/README.md:50]()` |
| `edit` | `file_path`, `old_string`, `new_string`, `replace_all?` | Executes unique literal text substitutions under concurrency guards `[packages/fs/tool-fs/README.md:51]()` |
| `apply_patch` | `input`, sandbox escalation fields | Add/update/delete/move hunks with whole-patch admission `[packages/fs/tool-fs/README.md:52]()` |

### Tool Behavior and Observation

- **Path Context**: Relative paths resolve against the active session's working directory `[packages/fs/tool-fs/README.md:28]()`.
- **Read Operations**: Perform a single backend `stat` to check file type, size routing, and version `[packages/fs/tool-fs/README.md:107]()`.
- **Mutation Guards**: Writes and edits request permission via intent slots (`ctx.waterfall('fs/write-intent'|'fs/edit-intent')`) provided by the observation policy `[packages/fs/tool-fs/README.md:78-80]()`.
- **Observed Events**: Successful reads and mutations trigger `fs/observed` events to record version history `[packages/fs/tool-fs/README.md:74]()`.

Sources: `[packages/fs/tool-fs/README.md:25-87]()`, `[packages/fs/tool-fs/tests/tools.spec.ts:1-127]()`

---

## 4. Filesystem Search Tools (`tool-fs-search`)

The `@deepseek-ai/dsh-tool-fs-search` package equips agents with discovery tools for finding files and matching patterns `[packages/fs/tool-fs-search/tests/tools.spec.ts:1-11]()`.

### Features

- **Glob**: Locates files matching glob patterns while ignoring version control directories like `.git` (`GLOB_VCS_EXCLUDES`) `[packages/fs/tool-fs-search/src/glob.ts:28-37]()`.
- **Ripgrep Search**: Executes fast regular expression searches inside files using the packaged `rg` binary (`@vscode/ripgrep`) `[packages/fs/tool-fs-search/src/grep.ts]()`.

### Execution Pipeline

Search tool invocations are managed through `ToolRuntime`, which parses arguments, generates CLI command vectors, and spawns subprocesses via `SubprocessRuntime` `[packages/fs/tool-fs-search/tests/tools.spec.ts:22-165]()`.

Title: "Natural Language Search Query to Ripgrep Execution"
```mermaid
graph TD
    NaturalLanguageSearchQuery["NaturalLanguageSearchQuery"] --> parseGlobArgsparsedGrepArgs["parseGlobArgs() / parseGrepArgs()"]
    parseGlobArgsparsedGrepArgs --> buildGlobCommandbuildGrepCommand["buildGlobCommand() / buildGrepCommand()"]
    buildGlobCommandbuildGrepCommand --> runRipgrep["runRipgrep()"]
    runRipgrep --> SubprocessRuntimespawn["SubprocessRuntime.spawn()"]
    SubprocessRuntimespawn --> SubprocessHandle["SubprocessHandle"]
    SubprocessHandle --> SubprocessCollectedOutputs["SubprocessCollectedOutputs"]
```
Sources: `[packages/fs/tool-fs-search/src/glob.ts:57-122]()`, `[packages/fs/tool-fs-search/tests/tools.spec.ts:109-165]()`

Sources: `[packages/fs/tool-fs-search/src/glob.ts:1-122]()`, `[packages/fs/tool-fs-search/tests/tools.spec.ts:1-167]()`

---

## 5. Observation Policy, Attachments & Editors

### Observation Enforcement Policy (`fs-observation-policy`)

The observation policy plugin enforces read-before-write/edit invariants:
- Files must be previously observed (read) at their exact version before mutations are permitted `[packages/fs/tool-fs/README.md:74-80]()`.
- Stale versions or unobserved targets trigger structured errors such as `FS_NOT_OBSERVED` or `FS_STALE_VERSION` with recovery instructions `[packages/fs/tool-fs/README.md:80-86]()`.

### Durable Attachments (`attachment-local`)

The `read_image` tool relies on a durable local attachment store (`attachment-local`) to persist images under `DSH_HOME`, sniff content signatures regardless of extensions, and downscale large images to optimize token consumption `[packages/fs/tool-fs/README.md:49]()`.

### String-Replacement Editor (`str-replace-editor`)

String-replacement tools perform precise literal edits:
- Enforce unique text matching unless global replacement is specified `[packages/fs/tool-fs/README.md:51]()`.
- Maintain line endings and indentation consistency.
- Generate diff metadata for UI trajectory rendering `[packages/fs/tool-fs/README.md:54]()`.

Sources: `[packages/fs/tool-fs/README.md:44-54]()`, `[packages/fs/tool-fs/README.md:74-87]()`

---

# Page: Shell, Subprocess & Terminal

# Shell, Subprocess & Terminal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-07-16-persistent-pty-sessions.i18n.yaml](.agents/notes/implemented/feature/2026-07-16-persistent-pty-sessions.i18n.yaml)
- [.agents/notes/implemented/feature/2026-07-16-persistent-pty-sessions.md](.agents/notes/implemented/feature/2026-07-16-persistent-pty-sessions.md)
- [.agents/notes/implemented/feature/2026-07-16-persistent-pty-sessions.zh.md](.agents/notes/implemented/feature/2026-07-16-persistent-pty-sessions.zh.md)
- [.agents/notes/implemented/feature/2026-09-09-web-sidebar-terminal.i18n.yaml](.agents/notes/implemented/feature/2026-09-09-web-sidebar-terminal.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-09-web-sidebar-terminal.md](.agents/notes/implemented/feature/2026-09-09-web-sidebar-terminal.md)
- [.agents/notes/implemented/feature/2026-09-09-web-sidebar-terminal.zh.md](.agents/notes/implemented/feature/2026-09-09-web-sidebar-terminal.zh.md)
- [apps/web/tests/sidebar-terminal.e2e.ts](apps/web/tests/sidebar-terminal.e2e.ts)
- [packages/api/terminal-controller/README.i18n.yaml](packages/api/terminal-controller/README.i18n.yaml)
- [packages/api/terminal-controller/README.md](packages/api/terminal-controller/README.md)
- [packages/api/terminal-controller/README.zh.md](packages/api/terminal-controller/README.zh.md)
- [packages/api/terminal-controller/src/agent.ts](packages/api/terminal-controller/src/agent.ts)
- [packages/api/terminal-controller/src/client/index.ts](packages/api/terminal-controller/src/client/index.ts)
- [packages/api/terminal-controller/src/client/inventory.ts](packages/api/terminal-controller/src/client/inventory.ts)
- [packages/api/terminal-controller/src/client/model.ts](packages/api/terminal-controller/src/client/model.ts)
- [packages/api/terminal-controller/src/client/roster.ts](packages/api/terminal-controller/src/client/roster.ts)
- [packages/api/terminal-controller/src/index.ts](packages/api/terminal-controller/src/index.ts)
- [packages/api/terminal-controller/src/screen.ts](packages/api/terminal-controller/src/screen.ts)
- [packages/api/terminal-controller/src/terminal.ts](packages/api/terminal-controller/src/terminal.ts)
- [packages/api/terminal-controller/src/types.ts](packages/api/terminal-controller/src/types.ts)
- [packages/api/terminal-controller/tests/controller.spec.ts](packages/api/terminal-controller/tests/controller.spec.ts)
- [packages/api/terminal-controller/tests/inventory.client.spec.ts](packages/api/terminal-controller/tests/inventory.client.spec.ts)
- [packages/api/terminal-controller/tests/model.client.spec.ts](packages/api/terminal-controller/tests/model.client.spec.ts)
- [packages/api/terminal-controller/tests/recovery.client.spec.ts](packages/api/terminal-controller/tests/recovery.client.spec.ts)
- [packages/api/terminal-controller/tests/roster.client.spec.ts](packages/api/terminal-controller/tests/roster.client.spec.ts)
- [packages/api/terminal-controller/tests/screen.spec.ts](packages/api/terminal-controller/tests/screen.spec.ts)
- [packages/api/terminal-controller/tests/terminal.spec.ts](packages/api/terminal-controller/tests/terminal.spec.ts)
- [packages/api/terminal-controller/tsconfig.client.json](packages/api/terminal-controller/tsconfig.client.json)
- [packages/client/ui-sidebar-terminal/README.i18n.yaml](packages/client/ui-sidebar-terminal/README.i18n.yaml)
- [packages/client/ui-sidebar-terminal/README.md](packages/client/ui-sidebar-terminal/README.md)
- [packages/client/ui-sidebar-terminal/README.zh.md](packages/client/ui-sidebar-terminal/README.zh.md)
- [packages/client/ui-sidebar-terminal/src/client/AgentTerminalOpener.tsx](packages/client/ui-sidebar-terminal/src/client/AgentTerminalOpener.tsx)
- [packages/client/ui-sidebar-terminal/src/client/TerminalTitle.module.css](packages/client/ui-sidebar-terminal/src/client/TerminalTitle.module.css)
- [packages/client/ui-sidebar-terminal/src/client/TerminalTitle.tsx](packages/client/ui-sidebar-terminal/src/client/TerminalTitle.tsx)
- [packages/client/ui-sidebar-terminal/src/client/index.ts](packages/client/ui-sidebar-terminal/src/client/index.ts)
- [packages/client/ui-sidebar-terminal/src/client/locales.ts](packages/client/ui-sidebar-terminal/src/client/locales.ts)
- [packages/client/ui-sidebar-terminal/src/client/terminal.tsx](packages/client/ui-sidebar-terminal/src/client/terminal.tsx)
- [packages/client/ui-sidebar-terminal/tests/apply.client.spec.ts](packages/client/ui-sidebar-terminal/tests/apply.client.spec.ts)
- [packages/client/ui-sidebar-terminal/tests/terminal-body.client.spec.tsx](packages/client/ui-sidebar-terminal/tests/terminal-body.client.spec.tsx)
- [packages/subprocess/subprocess-local/README.i18n.yaml](packages/subprocess/subprocess-local/README.i18n.yaml)
- [packages/subprocess/subprocess-local/README.md](packages/subprocess/subprocess-local/README.md)
- [packages/subprocess/subprocess-local/README.zh.md](packages/subprocess/subprocess-local/README.zh.md)
- [packages/subprocess/subprocess-local/src/index.ts](packages/subprocess/subprocess-local/src/index.ts)
- [packages/subprocess/subprocess-local/src/linux-scope.ts](packages/subprocess/subprocess-local/src/linux-scope.ts)
- [packages/subprocess/subprocess-local/src/managed-owner.ts](packages/subprocess/subprocess-local/src/managed-owner.ts)
- [packages/subprocess/subprocess-local/src/process-inspector.ts](packages/subprocess/subprocess-local/src/process-inspector.ts)
- [packages/subprocess/subprocess-local/src/runner-launch.ts](packages/subprocess/subprocess-local/src/runner-launch.ts)
- [packages/subprocess/subprocess-local/src/spawn-runner.ts](packages/subprocess/subprocess-local/src/spawn-runner.ts)
- [packages/subprocess/subprocess-local/src/spawn.ts](packages/subprocess/subprocess-local/src/spawn.ts)
- [packages/subprocess/subprocess-local/src/terminal.ts](packages/subprocess/subprocess-local/src/terminal.ts)
- [packages/subprocess/subprocess-local/src/windows-inspector.ts](packages/subprocess/subprocess-local/src/windows-inspector.ts)
- [packages/subprocess/subprocess-local/src/windows-job.ts](packages/subprocess/subprocess-local/src/windows-job.ts)
- [packages/subprocess/subprocess-local/tests/linux-scope.spec.ts](packages/subprocess/subprocess-local/tests/linux-scope.spec.ts)
- [packages/subprocess/subprocess-local/tests/local.spec.ts](packages/subprocess/subprocess-local/tests/local.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-containment.spec.ts](packages/subprocess/subprocess-local/tests/native-containment.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-windows.spec.ts](packages/subprocess/subprocess-local/tests/native-windows.spec.ts)
- [packages/subprocess/subprocess-local/tests/process-inspector.spec.ts](packages/subprocess/subprocess-local/tests/process-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts](packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn.spec.ts](packages/subprocess/subprocess-local/tests/spawn.spec.ts)
- [packages/subprocess/subprocess-local/tests/terminal.spec.ts](packages/subprocess/subprocess-local/tests/terminal.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts](packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-job.spec.ts](packages/subprocess/subprocess-local/tests/windows-job.spec.ts)
- [packages/subprocess/win32-process/README.i18n.yaml](packages/subprocess/win32-process/README.i18n.yaml)
- [packages/subprocess/win32-process/README.md](packages/subprocess/win32-process/README.md)
- [packages/subprocess/win32-process/README.zh.md](packages/subprocess/win32-process/README.zh.md)
- [packages/subprocess/win32-process/src/abi.ts](packages/subprocess/win32-process/src/abi.ts)
- [packages/subprocess/win32-process/src/ffi.ts](packages/subprocess/win32-process/src/ffi.ts)
- [packages/subprocess/win32-process/src/index.ts](packages/subprocess/win32-process/src/index.ts)
- [packages/subprocess/win32-process/src/process.ts](packages/subprocess/win32-process/src/process.ts)
- [packages/subprocess/win32-process/tests/ordinary-process.spec.ts](packages/subprocess/win32-process/tests/ordinary-process.spec.ts)
- [packages/subprocess/win32-process/verify/abi-probe.cpp](packages/subprocess/win32-process/verify/abi-probe.cpp)
- [packages/terminal/terminal-bash/tests/local.spec.ts](packages/terminal/terminal-bash/tests/local.spec.ts)
- [snapshots/session/persistent-pwsh-tool-turn/session.v2.jsonl](snapshots/session/persistent-pwsh-tool-turn/session.v2.jsonl)
- [snapshots/session/persistent-pwsh-tool-turn/system-prompt.expected.md](snapshots/session/persistent-pwsh-tool-turn/system-prompt.expected.md)
- [snapshots/session/pwsh-tool-turn/session.v2.jsonl](snapshots/session/pwsh-tool-turn/session.v2.jsonl)
- [snapshots/session/pwsh-tool-turn/system-prompt.expected.md](snapshots/session/pwsh-tool-turn/system-prompt.expected.md)

</details>



The Shell, Subprocess, and Terminal subsystems provide DeepSeek Harness (`dsh`) with the capability to execute code, manage subprocess lifecycles, and maintain interactive terminal sessions. This is achieved via a **Capability Seam** pattern (`SubprocessRuntime`), allowing the system to flexibly run processes either locally (`LocalSubprocessRuntime`) or in cloud sandbox backends while presenting a uniform interface.

This page details the subprocess seam, implementation of local process spawning, Windows job object containment, bash and PowerShell terminal tools (`tool-bash-persistent`, `tool-pwsh-persistent`), persistent PTY sessions, terminal utilities, and cloud sandbox backends.

Sources: [packages/subprocess/subprocess-local/src/index.ts:1-156]()

---

## 1. Overview of the Subprocess Seam & Data Flow

The core abstract service `SubprocessRuntime` defines the interface to spawn one-shot processes or allocate persistent terminal sessions. There are multiple runtime implementations:

- **`LocalSubprocessRuntime`**: Manages native local subprocesses with OS-level controls.
- **Remote / Cloud Backends**: Projects subprocess capabilities onto remote environments.

### Key Entities & Structures

| Entity | Description | Code Reference |
|---|---|---|
| `SubprocessSpawnSpec` | Specifies the command-line, working directory, environment, stdio dispositions (pipe, collect, inherit), and timeouts for subprocess creation. | [packages/subprocess/subprocess-local/src/spawn.ts:17-23]() |
| `SubprocessHandle` | Represents a running process: exposes stdin/write access, stdout/stderr streams, and a `done` Promise signaling exit. | [packages/subprocess/subprocess-local/tests/spawn.spec.ts:15-18]() |
| `SubprocessOutcome` | Final completion result indicating exit code or termination signal. | [packages/subprocess/subprocess-local/src/spawn.ts:19-21]() |
| `SubprocessTerminalHandle` | Represents a persistent PTY terminal session, exposing streams and control APIs for terminal lifecycle and signaling. | [packages/subprocess/subprocess-local/src/index.ts:24-27]() |

### Spawn Data Flow Diagram (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant NL1 as "AgentSubprocessRequest"
    participant CE1 as "SubprocessRuntime"
    participant CE2 as "LocalSubprocessRuntime"
    participant CE3 as "spawnSubprocess"

    NL1->>CE1: "resolveExecutable(command, env, signal)"
    CE1->>CE2: "resolveExecutable()"
    CE2-->>NL1: "absolutePath"

    NL1->>CE1: "spawn(spec)"
    CE1->>CE2: "spawnSubprocess(spec, env, internals)"
    CE2->>CE3: "bindManagedProcess()"
    CE3-->>CE1: "SubprocessHandle"
    CE1-->>NL1: "SubprocessHandle"
```

This sequence illustrates how tooling commands are resolved and executed on the chosen backend, bridging high-level agent requests to concrete code entities like `LocalSubprocessRuntime` and `spawnSubprocess`.

Sources: [packages/subprocess/subprocess-local/src/index.ts:53-155](), [packages/subprocess/subprocess-local/src/spawn.ts:11-35]()

---

## 2. Local Subprocess Spawning & Windows Job Objects

The `LocalSubprocessRuntime` implements subprocess spawning on the host OS, managing process lifetimes within OS-level containment to avoid orphaned subprocesses.

### Process Ownership & Lifetime Management

- **POSIX/Linux/macOS**: Uses either process groups or transient *user-systemd scopes* — systemd-managed cgroups with guaranteed cleanup — to own subprocesses and their descendants. The `launchLinuxScope` and related functions in `packages/subprocess/subprocess-local/src/linux-scope.ts` probe and operate these scopes, launching subprocesses within user-scopes and observing them via `/proc` and systemd interfaces. Signals are sent by group or by direct PID injection, with careful rejection handling for inaccessible process groups. [packages/subprocess/subprocess-local/src/linux-scope.ts:6-180]()

- **Windows**: Uses Windows Job Objects to contain the process tree. Spawning occurs via the `spawnCurrentTokenJobProcess` API from the internal `@deepseek-ai/dsh-win32-process` package, which ensures all processes in the job terminate when the job handle closes. The helper process is spawned with windows hidden (`windowsHide`) to avoid UI disruption. Job termination is performed with `taskkill /PID <pid> /T /F` as a fallback. The spawn runner isolates `fd 0-2`, reserves `fd 3` for internal IPC, and passes stdio carriers on `fd 4-6`, closing extraneous descriptors after launch. [packages/subprocess/subprocess-local/src/spawn-runner.ts:40-213](), [packages/subprocess/subprocess-local/src/spawn.ts:110-138]()

### Output Collection & Spill Files

To handle potentially large outputs without exhausting memory, output collecting follows this scheme:

1. **In-memory tail buffer:** Keeps the most recent `maxBytes` of the output stream for quick access.
2. **Spill files:** Optionally spills the complete output to a per-process private directory under the OS temp directory, with secure permissions (directory `0700`, files `0600`). This prevents symlink attacks and ensures privacy.
3. **Fail-safe spill:** On spill failures (e.g., directory removed, permission errors, full disk, or `EMFILE`), the spill is disabled but the memory tail collection continues, ensuring no exceptions propagate to the host causing process kill. An error is logged through the plugin logger once per failure. The result then shows a truncated tail with no spill path. [packages/subprocess/subprocess-local/src/spawn.ts:15-72](), [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts:130-170]()

### Host-Exit Cleanup Flow

The `LocalSubprocessRuntime` installs a process `exit` handler with the highest priority (prepended) to synchronously terminate and clean live subprocess handles and terminal sessions on host process exit. This prevents process leakage on abnormal termination. The termination semantics are platform-specific:

- POSIX sends `TERM` signal before escalating to `KILL` if necessary.
- Windows immediately terminates the job and all children with `taskkill`.

The exit finalizer owns no Promises or timers to guarantee synchronous execution. After termination, handles and terminals are cleaned from live sets. This cleanup is invoked both on process exit event and normal disposal of the runtime instance. [packages/subprocess/subprocess-local/src/index.ts:75-105](), [packages/subprocess/subprocess-local/tests/local.spec.ts:120-167]()

Sources:  
- [packages/subprocess/subprocess-local/src/index.ts:59-105]()  
- [packages/subprocess/subprocess-local/src/spawn-runner.ts:40-213]()  
- [packages/subprocess/subprocess-local/src/spawn.ts:110-160]()  
- [packages/subprocess/subprocess-local/src/linux-scope.ts:6-180]()  
- [packages/subprocess/subprocess-local/tests/local.spec.ts:110-167]()  
- [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts:130-170]()

---

## 3. Persistent PTY Sessions & Terminal Tools

Interactive terminal sessions allow stateful, persistent shells with pseudo-terminal (PTY) allocation and control, backed by packages such as `@deepseek-ai/dsh-tool-bash-persistent` and `@deepseek-ai/dsh-tool-pwsh-persistent`.

### Terminal Session Overview

- Allocated PTYs are handled with the `node-pty` native pseudo-terminal library, lazily required to avoid startup costs on hosts not needing terminals.
- Terminal sessions are represented by `LocalTerminalHandle` which manages lifecycle, UTF-8 bridging, and provides methods for sending signals and termination.
- The service can detect the default terminal shell environment dynamically:
  - On POSIX platforms it reads non-empty `SHELL` environment or falls back to the user login shell via `os.userInfo()`.
  - On Windows, it reads non-empty `ComSpec` environment or falls back silently.
- Terminal readiness involves detecting terminal control sequences and prompt readiness reported by supported shells like bash and zsh.
- On Linux, detailed process inspection via `/proc` extracts information about session foreground processes, their syscall states, and input readiness to drive robust terminal activity detection.
- Windows terminals handle signals like Ctrl-C by sending terminal input events; unsupported signals like SIGHUP and SIGTSTP remain unimplemented. Process table polling confirms shell process termination when PTY exit events are unreliable.

This functionality is centered in `packages/subprocess/subprocess-local/src/terminal.ts` and integrated into the local runtime as persistent terminal handles. [packages/subprocess/subprocess-local/src/index.ts:59-90](), [packages/subprocess/subprocess-local/tests/local.spec.ts:60-110]()

### Terminal Capability Mapping Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["OpenATerminalSession"]
        T2["RunPythonInPersistentShell"]
        T3["SendCtrlCSignal"]
    end

    subgraph "CodeEntitySpace"
        SubprocessRuntime["LocalSubprocessRuntime"]
        TerminalHandle["LocalTerminalHandle"]
        LinuxScope["launchLinuxScope"]
        WindowsJob["launchWindowsJob"]
    end

    T1 --> SubprocessRuntime
    T2 --> SubprocessRuntime
    T3 --> SubprocessRuntime

    SubprocessRuntime --> TerminalHandle
    TerminalHandle --> LinuxScope
    TerminalHandle --> WindowsJob
```

This diagram demonstrates the mapping from user-level concepts (open terminal, run shell commands, send signals) to concrete classes (`LocalSubprocessRuntime`, `LocalTerminalHandle`) and OS-containment mechanisms (`launchLinuxScope`, `launchWindowsJob`).

Sources:  
- [packages/subprocess/subprocess-local/src/index.ts:59-90]()  
- [packages/subprocess/subprocess-local/tests/local.spec.ts:60-110]()

---

## 4. Cloud Sandbox Backends & Remote Runtimes

DeepSeek Harness supports sandboxed subprocess execution across remote backends:

- Runs code on cloud-hosted or remote ephemeral sandboxes.
- Enforces environment isolation and serializes the execution environment across the network boundary.
- Pipes outputs through stream encoder/decoder chains to maintain data integrity and encoding.
- Supports persistent PTY sessions allocated remotely but streamed back.
- Remote backends translate local subprocess semantics to remote API calls, providing near-transparent usage to the rest of the agent system.

Though distinct from local subprocess packages, remote and sandbox runtimes integrate via the same `SubprocessRuntime` seam, allowing seamless backend switching without tool-level changes.

Sources:  
- [packages/subprocess/subprocess-local/src/spawn.ts:44-54]()  
- [packages/subprocess/subprocess-local/src/runner-launch.ts:68-86]()

---

## Summary Table: System Components & Responsibilities

| Component | Role | Location | Notes |
|---|---|---|---|
| `SubprocessRuntime` | Abstract subprocess seam | `@deepseek-ai/dsh-subprocess` | Interface to spawn processes or terminals |
| `LocalSubprocessRuntime` | Local OS subprocess management | `packages/subprocess/subprocess-local/src/index.ts` | Handles native execution, containment, lifecycle, terminal sessions |
| `spawnSubprocess` | Platform-aware process spawning | `packages/subprocess/subprocess-local/src/spawn.ts` | Low-level spawning with stdio and spill files |
| `LinuxScopeOwner` | Linux user-systemd scope management | `packages/subprocess/subprocess-local/src/linux-scope.ts` | Creates transient systemd scopes ensuring cleanup |
| `WindowsJobRunner` | Windows Job object helper | `packages/subprocess/subprocess-local/src/windows-job.ts` | Spawns and manages Windows Job for containment |
| `LocalTerminalHandle` | Represents PTY terminal session | `packages/subprocess/subprocess-local/src/index.ts` | Manages pty allocation, I/O bridging, lifecycle |
| `OutputCollector` | Stream output buffering & spill | `packages/subprocess/subprocess-local/src/spawn.ts` | Tail buffer plus spill file management |
| `SpawnRunner` | Windows/Linux subprocess bootstrap helper | `packages/subprocess/subprocess-local/src/spawn-runner.ts` | Handles native exec calls and Windows Job runner IPC |

Sources:  
- [packages/subprocess/subprocess-local/src/index.ts:1-156]()  
- [packages/subprocess/subprocess-local/src/spawn.ts:1-167]()  
- [packages/subprocess/subprocess-local/src/spawn-runner.ts:1-213]()  
- [packages/subprocess/subprocess-local/src/linux-scope.ts:1-180]()  
- [packages/subprocess/subprocess-local/tests/local.spec.ts:1-169]()  
- [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts:1-182]()

---

# Page: Sandboxing & Security

# Sandboxing & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.i18n.yaml](.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.i18n.yaml)
- [.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md](.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md)
- [.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.zh.md](.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.zh.md)
- [apps/desktop/tests/acl-skill.built.e2e.ts](apps/desktop/tests/acl-skill.built.e2e.ts)
- [packages/sandbox/sandbox-windows-acl/README.i18n.yaml](packages/sandbox/sandbox-windows-acl/README.i18n.yaml)
- [packages/sandbox/sandbox-windows-acl/README.md](packages/sandbox/sandbox-windows-acl/README.md)
- [packages/sandbox/sandbox-windows-acl/README.zh.md](packages/sandbox/sandbox-windows-acl/README.zh.md)
- [packages/sandbox/sandbox-windows-acl/assets/diagnose-windows-sandbox-acl/SKILL.md](packages/sandbox/sandbox-windows-acl/assets/diagnose-windows-sandbox-acl/SKILL.md)
- [packages/sandbox/sandbox-windows-acl/assets/diagnose-windows-sandbox-acl/scripts/diagnose-windows-sandbox-acl.ps1](packages/sandbox/sandbox-windows-acl/assets/diagnose-windows-sandbox-acl/scripts/diagnose-windows-sandbox-acl.ps1)
- [packages/sandbox/sandbox-windows-acl/src/acl.ts](packages/sandbox/sandbox-windows-acl/src/acl.ts)
- [packages/sandbox/sandbox-windows-acl/src/grant.ts](packages/sandbox/sandbox-windows-acl/src/grant.ts)
- [packages/sandbox/sandbox-windows-acl/src/index.ts](packages/sandbox/sandbox-windows-acl/src/index.ts)
- [packages/sandbox/sandbox-windows-acl/src/token.ts](packages/sandbox/sandbox-windows-acl/src/token.ts)
- [packages/sandbox/sandbox-windows-acl/src/win32-abi.ts](packages/sandbox/sandbox-windows-acl/src/win32-abi.ts)
- [packages/sandbox/sandbox-windows-acl/tests/acl-failure-paths.spec.ts](packages/sandbox/sandbox-windows-acl/tests/acl-failure-paths.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/acl-skill.spec.ts](packages/sandbox/sandbox-windows-acl/tests/acl-skill.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/acl.spec.ts](packages/sandbox/sandbox-windows-acl/tests/acl.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/diagnose-script.spec.ts](packages/sandbox/sandbox-windows-acl/tests/diagnose-script.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/grant-failure-paths.spec.ts](packages/sandbox/sandbox-windows-acl/tests/grant-failure-paths.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/index-failure-paths.spec.ts](packages/sandbox/sandbox-windows-acl/tests/index-failure-paths.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/runner.spec.ts](packages/sandbox/sandbox-windows-acl/tests/runner.spec.ts)
- [packages/sandbox/sandbox-windows-acl/tests/token-failure-paths.spec.ts](packages/sandbox/sandbox-windows-acl/tests/token-failure-paths.spec.ts)
- [packages/subprocess/subprocess-local/README.i18n.yaml](packages/subprocess/subprocess-local/README.i18n.yaml)
- [packages/subprocess/subprocess-local/README.md](packages/subprocess/subprocess-local/README.md)
- [packages/subprocess/subprocess-local/README.zh.md](packages/subprocess/subprocess-local/README.zh.md)
- [packages/subprocess/subprocess-local/src/index.ts](packages/subprocess/subprocess-local/src/index.ts)
- [packages/subprocess/subprocess-local/src/linux-scope.ts](packages/subprocess/subprocess-local/src/linux-scope.ts)
- [packages/subprocess/subprocess-local/src/managed-owner.ts](packages/subprocess/subprocess-local/src/managed-owner.ts)
- [packages/subprocess/subprocess-local/src/process-inspector.ts](packages/subprocess/subprocess-local/src/process-inspector.ts)
- [packages/subprocess/subprocess-local/src/runner-launch.ts](packages/subprocess/subprocess-local/src/runner-launch.ts)
- [packages/subprocess/subprocess-local/src/spawn-runner.ts](packages/subprocess/subprocess-local/src/spawn-runner.ts)
- [packages/subprocess/subprocess-local/src/spawn.ts](packages/subprocess/subprocess-local/src/spawn.ts)
- [packages/subprocess/subprocess-local/src/terminal.ts](packages/subprocess/subprocess-local/src/terminal.ts)
- [packages/subprocess/subprocess-local/src/windows-inspector.ts](packages/subprocess/subprocess-local/src/windows-inspector.ts)
- [packages/subprocess/subprocess-local/src/windows-job.ts](packages/subprocess/subprocess-local/src/windows-job.ts)
- [packages/subprocess/subprocess-local/tests/linux-scope.spec.ts](packages/subprocess/subprocess-local/tests/linux-scope.spec.ts)
- [packages/subprocess/subprocess-local/tests/local.spec.ts](packages/subprocess/subprocess-local/tests/local.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-containment.spec.ts](packages/subprocess/subprocess-local/tests/native-containment.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-windows.spec.ts](packages/subprocess/subprocess-local/tests/native-windows.spec.ts)
- [packages/subprocess/subprocess-local/tests/process-inspector.spec.ts](packages/subprocess/subprocess-local/tests/process-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts](packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn.spec.ts](packages/subprocess/subprocess-local/tests/spawn.spec.ts)
- [packages/subprocess/subprocess-local/tests/terminal.spec.ts](packages/subprocess/subprocess-local/tests/terminal.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts](packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-job.spec.ts](packages/subprocess/subprocess-local/tests/windows-job.spec.ts)
- [packages/subprocess/win32-process/README.i18n.yaml](packages/subprocess/win32-process/README.i18n.yaml)
- [packages/subprocess/win32-process/README.md](packages/subprocess/win32-process/README.md)
- [packages/subprocess/win32-process/README.zh.md](packages/subprocess/win32-process/README.zh.md)
- [packages/subprocess/win32-process/src/abi.ts](packages/subprocess/win32-process/src/abi.ts)
- [packages/subprocess/win32-process/src/ffi.ts](packages/subprocess/win32-process/src/ffi.ts)
- [packages/subprocess/win32-process/src/index.ts](packages/subprocess/win32-process/src/index.ts)
- [packages/subprocess/win32-process/src/process.ts](packages/subprocess/win32-process/src/process.ts)
- [packages/subprocess/win32-process/tests/ordinary-process.spec.ts](packages/subprocess/win32-process/tests/ordinary-process.spec.ts)
- [packages/subprocess/win32-process/tests/process-allocation-failure.spec.ts](packages/subprocess/win32-process/tests/process-allocation-failure.spec.ts)
- [packages/subprocess/win32-process/tests/process-failure-paths.spec.ts](packages/subprocess/win32-process/tests/process-failure-paths.spec.ts)
- [packages/subprocess/win32-process/tests/process.spec.ts](packages/subprocess/win32-process/tests/process.spec.ts)
- [packages/subprocess/win32-process/verify/abi-probe.cpp](packages/subprocess/win32-process/verify/abi-probe.cpp)
- [snapshots/session/windows-acl-skill/session.v4.jsonl](snapshots/session/windows-acl-skill/session.v4.jsonl)

</details>



This page covers the execution environment's sandboxing strategy within DeepSeek Harness (`dsh`), detailing the sandbox seam, platform-specific sandbox providers (`@deepseek-ai/dsh-sandbox-local`), the native Linux `landlock-run` binary, the Windows restricted-token ACL backend (`@deepseek-ai/dsh-sandbox-windows-acl`), the approval seam, and sandbox policy configuration.

---

Sandboxing confines subprocesses (mainly `bash` and `pwsh` tools) to strict file system write boundaries aligned with the `dsh` sandbox vocabulary modes: `read-only` and `workspace-write`. It uses platform-specific mechanisms:

- **Linux**: Landlock with fallback to Bubblewrap (`bwrap`).
- **macOS**: Seatbelt profiles via `sandbox-exec`.
- **Windows**: Restricted Tokens with write ACL enforcement (`WRITE_RESTRICTED` + Low integrity).

The system integrates seamlessly with the approval seam and the broader configuration model in the harness monorepo.

Sources:
[packages/sandbox/sandbox-local/src/index.ts:1-22](),
[.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md:1-13]()

---

## Sandbox Seam and `sandbox-local` Provider

The sandboxing foundation is the Cordis plugin package `@deepseek-ai/dsh-sandbox-local`. Its core service is exposed via the `ctx.sandbox` context variable. The `LocalSandboxProvider` class implements the sandbox seam and selects the appropriate platform confinement strategy dynamically at runtime based on the OS environment.

### Key Types & Configuration

- **`Config`**: Plugin configuration, including:
  - `runnerCommand` — path or command to spawn a confined subprocess [packages/sandbox/sandbox-local/src/index.ts:55-55]().
  - `runnerFailureSignatures` — strings to recognize runner failure messages [packages/sandbox/sandbox-local/src/index.ts:63-63]().
  - `probeTimeoutMs` — timeouts for probing sandbox availability [packages/sandbox/sandbox-local/src/index.ts:65-65]().

- **`SandboxMode`** (union type):
  - `read-only`
  - `workspace-write`
  - `danger-full-access` (unconfined)

- **`SandboxEnforcement`**: Capability enforcement completeness [packages/sandbox/sandbox-local/src/index.ts:38-38]().

### Data Flow: Subprocess Confinement

The sandbox seam sits between the shell executor and raw OS process spawning. The agent's turn executes a command via a shell executor, which asks the sandbox provider to confine the subprocess arguments.

Title: "Subprocess Confinement Data Flow"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentTurn"] --> Shell["ShellExecution"]
        Shell --> Sandbox["SandboxConfinement"]
    end

    subgraph "CodeEntitySpace"
        ReactLoopAgent["ReactLoopAgent"] -- "exec(cmd)" --> LocalBash["LocalBashExecutor"]
        LocalBash -- "confine(argv, policy)" --> SandboxProvider["LocalSandboxProvider"]
        SandboxProvider -- "Returns wrappedArgv" --> LocalBash
        LocalBash -- "spawn(wrappedArgv)" --> OSProcess["OSSubprocess"]
    end

    Agent -.-> ReactLoopAgent
    Shell -.-> LocalBash
    Sandbox -.-> SandboxProvider
```

Sources:
[packages/sandbox/sandbox-local/src/index.ts:1-75]()

---

## Linux Sandboxing: Landlock & Bubblewrap

The `LocalSandboxProvider` prefers to use `bwrap` (Bubblewrap) for sandboxing on Linux if available (`defaultProbeBwrap`), otherwise it falls back to the native `landlock-run` binary.

### `landlock-run` Native Binary

- Implemented in C11, located in the `native/system` workspace.
- Installs Landlock rulesets via syscalls on Linux kernels ≥ 5.13.
- Accepts `--ro <path>` and `--rw <path>` arguments to set read-only or writable paths.
- Features a `--probe` mode (`defaultProbeLandlock`) which returns exit 0 if Landlock kernel support and ruleset creation succeed.
- On launcher failure, outputs a line prefixed with `landlock-run:` and exits with a special code `LAUNCHER_FAILURE_EXIT = 125`, which is recognized separately from child process failures by the runner wrapper.

Sources:
[packages/sandbox/sandbox-local/src/index.ts:28-35](),
[packages/sandbox/sandbox-local/src/index.ts:69-75]()

---

## macOS Sandboxing: Seatbelt

On macOS, `LocalSandboxProvider` uses the system `sandbox-exec` utility with dynamically generated Seatbelt profiles via `seatbeltProfileArgs`.

- The `read-only` profile denies all file system writes except to `/dev/null`.
- The `workspace-write` profile allows recursive write access to the canonical workspace root and the OS temp locations.
- Probing calls `sandbox-exec -p` with a test profile (`defaultProbeSeatbelt`) [packages/sandbox/sandbox-local/src/index.ts:86-92]().
- If `sandbox-exec` is unavailable or if the kernel refuses the profile, it fails closed.

Sources:
[packages/sandbox/sandbox-local/src/index.ts:78-93]()

---

## Windows Sandboxing: Restricted Tokens (`sandbox-windows-acl`)

### Overview & Mechanism

Windows sandboxing uses the `WRITE_RESTRICTED` token capability coupled with ACL (Access Control List) management to restrict subprocess writes and deletions only to authorized directories: the workspace root and a private temporary directory.

The implementation is encapsulated in the `@deepseek-ai/dsh-sandbox-windows-acl` package. It is the default backend selected when mounting `dsh-sandbox-local` on Windows.

1. **Token Duplication**  
   The caller’s token is duplicated into a `WRITE_RESTRICTED` restricted token (`CreateRestrictedToken` with `WRITE_RESTRICTED + DISABLE_MAX_PRIVILEGE`, omitting `LUA_TOKEN`) [.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md:12-13]().
2. **Capability SIDs**  
   - **Workspace Write SID**: Deterministically derived from the canonical workspace path (`workspaceWriteSid`) [packages/sandbox/sandbox-windows-acl/src/index.ts:16-18]().
   - **Temp Write SID**: A random SID specific to the private temp directory, generated per live session (`tempWriteSid`) [packages/sandbox/sandbox-windows-acl/src/index.ts:20-22]().
3. **Integrity Label & Delete Deny**  
   The token is lowered to Low integrity, and every granted directory receives a Low no-write-up label along with a world SID deny for `FILE_DELETE_CHILD` to prevent cross-root or unauthorized deletions [.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md:12-13]().

### The Confinement Runner and Lifecycle

The runner executable uses the `AclSandbox` class [packages/sandbox/sandbox-windows-acl/src/index.ts:63-102]() to initialize grants and spawn the child process under the lowered restricted token, throwing `Win32Error` on any API failure to prevent unsafe execution [packages/sandbox/sandbox-windows-acl/src/index.ts:23-24]().

### Example Usage

```ts
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { AclSandbox, tempWriteSid, workspaceWriteSid } from '@deepseek-ai/dsh-sandbox-windows-acl'

const workspaceRoot = process.cwd()
const tempDir = mkdtempSync(join(tmpdir(), 'dsh-'))

const sandbox = new AclSandbox({
  writableDirs: [workspaceRoot],
  tempDir,
  writeSid: workspaceWriteSid(workspaceRoot),
  tempWriteSid: tempWriteSid(tempDir),
  mode: 'workspace-write',
})

await sandbox.init() // throws on any failure

const child = sandbox.spawn({
  command: 'pwsh',
  args: ['-NoProfile', '-Command', 'your commands here'],
  cwd: workspaceRoot,
})

const { stdout, stderr, exitCode } = await child.wait()

sandbox.dispose() // removes revocable grants and cleans up
rmSync(tempDir, { recursive: true, force: true })
```

### ACL Diagnosis and Recovery Skill

When unexpected permission denials occur on Windows, the bundled skill `diagnose-windows-sandbox-acl` (`packages/sandbox/sandbox-windows-acl/assets/diagnose-windows-sandbox-acl/SKILL.md:1-30`) inspects ancestor chains, repairs missing `WRITE_DAC` or `WRITE_OWNER` permissions, removes conflicting AppContainer package allow ACEs, and backs up changes with automated rollbacks.

Sources:
[packages/sandbox/sandbox-windows-acl/src/index.ts:1-134](),
[.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md:1-20](),
[packages/sandbox/sandbox-windows-acl/assets/diagnose-windows-sandbox-acl/SKILL.md:1-30]()

---

## Approval Seam and Escalation

The deep layering of sandbox confinement supports an **approval seam** for user-mediated security escalation:

- When a sandbox denies a requested operation, the approval seam may prompt the user for consent to widen access or relax the sandbox policy.
- After user approval, the agent can retry the operation under a more permissive policy.
- This is integrated via `ctx.approval` (`ApprovalService`) and `ShellExecRequest.sandboxPolicy` tracking.

Title: "Approval Seam and Policy Execution"

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["UserApprovalPrompt"]
        Retry["RetryDeniedOperation"]
        User --> Retry
    end

    subgraph "CodeEntitySpace"
        ApprovalSeam["ApprovalService"]
        ShellReq["ShellExecRequest"]
        SandboxExec["SandboxExecutionPolicy"]
        LocalSandProv["LocalSandboxProvider"]

        ApprovalSeam --> ShellReq
        ShellReq --> SandboxExec
        SandboxExec --> LocalSandProv
    end

    User -.-> ApprovalSeam
    Retry -.-> ShellReq
```

Sources:
[packages/sandbox/sandbox-local/src/index.ts:35-43]()

---

## Sandbox Policy Configuration

Sandbox policies and modes are configured declaratively in the monorepo's Cordis plugin manifests (`cordis.yml`):

```yaml
- id: sandbox
  name: '@deepseek-ai/dsh-sandbox-local'

- id: bash
  name: '@deepseek-ai/dsh-bash-sandbox'
  config:
    mode: workspace-write
    workspaceRoot: !!js process.cwd()

- id: approval
  name: '@deepseek-ai/dsh-user-approval'
  config:
    policy: ask
```

This configuration ensures consistent policy control and sandbox backend selection, integrated with the approval seam for dynamic escalation.

Sources:
[packages/sandbox/sandbox-local/src/index.ts:35-66]()

---

## Security Boundaries and Limitations

| Feature               | Linux (Landlock/Bubblewrap)                                   | Windows (`sandbox-windows-acl`)                          |
|-----------------------|---------------------------------------------------------------|----------------------------------------------------------|
| **Write Restriction**  | Full (or partial fallback on older kernels)                   | Partial:<br>- Write allowed only in workspace & temp grants<br>- Hard links aliasing can bypass | 
| **Read Restriction**   | Supported (via Landlock rulesets)                             | Not enforced (ambient SIDs allow reads)                   |
| **Network Restriction**| Not enforced                                                  | Not enforced                                             |
| **Process Visibility** | Not enforced                                                  | Not enforced                                             |
| **Console Isolation**  | Supported (isolated consoles)                                 | Unavailable:<br>- Children share host console<br>- `CREATE_NO_WINDOW` children fail | 

The Windows sandbox implementation carefully limits writes and deletes but cannot fully prohibit aliasing via NTFS hard links. Both platforms fail closed on API call errors.

Sources:
[packages/sandbox/sandbox-windows-acl/README.md:70-76](),
[.agents/notes/implemented/feature/2026-08-08-windows-acl-restricted-token-sandbox.md:33-36]()

---

# Page: Native System Packages & Platform Binaries

# Native System Packages & Platform Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.md](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.md)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.zh.md](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.zh.md)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.i18n.yaml](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.zh.md](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.zh.md)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/release-vendor-publish.yml](.github/workflows/release-vendor-publish.yml)
- [.github/workflows/release-vendor.yml](.github/workflows/release-vendor.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/desktop/scripts/desktop-file-settings.mjs](apps/desktop/scripts/desktop-file-settings.mjs)
- [packages/api/workspace-controller/src/default-directory.ts](packages/api/workspace-controller/src/default-directory.ts)
- [packages/api/workspace-controller/tests/default-directory.host.spec.ts](packages/api/workspace-controller/tests/default-directory.host.spec.ts)
- [packages/experimental/README.i18n.yaml](packages/experimental/README.i18n.yaml)
- [packages/experimental/README.md](packages/experimental/README.md)
- [packages/experimental/README.zh.md](packages/experimental/README.zh.md)
- [packages/host/open-in-app/src/icons.ts](packages/host/open-in-app/src/icons.ts)
- [packages/util/native-command/README.i18n.yaml](packages/util/native-command/README.i18n.yaml)
- [packages/util/native-command/README.md](packages/util/native-command/README.md)
- [packages/util/native-command/README.zh.md](packages/util/native-command/README.zh.md)
- [packages/util/native-command/src/desktop-entry.ts](packages/util/native-command/src/desktop-entry.ts)
- [packages/util/native-command/src/file-applications-linux.ts](packages/util/native-command/src/file-applications-linux.ts)
- [packages/util/native-command/src/file-applications-windows.ts](packages/util/native-command/src/file-applications-windows.ts)
- [packages/util/native-command/src/file-applications.ts](packages/util/native-command/src/file-applications.ts)
- [packages/util/native-command/src/index.ts](packages/util/native-command/src/index.ts)
- [packages/util/native-command/src/path-opener.ts](packages/util/native-command/src/path-opener.ts)
- [packages/util/native-command/src/runner.ts](packages/util/native-command/src/runner.ts)
- [packages/util/native-command/src/types.ts](packages/util/native-command/src/types.ts)
- [packages/util/native-command/tests/file-applications-linux-native.spec.ts](packages/util/native-command/tests/file-applications-linux-native.spec.ts)
- [packages/util/native-command/tests/file-applications-linux.spec.ts](packages/util/native-command/tests/file-applications-linux.spec.ts)
- [packages/util/native-command/tests/file-applications-windows.spec.ts](packages/util/native-command/tests/file-applications-windows.spec.ts)
- [packages/util/native-command/tests/file-applications.spec.ts](packages/util/native-command/tests/file-applications.spec.ts)
- [packages/util/native-command/tests/path-opener.spec.ts](packages/util/native-command/tests/path-opener.spec.ts)
- [scripts/cua-helper/build-inputs.spec.ts](scripts/cua-helper/build-inputs.spec.ts)
- [scripts/cua-helper/build-inputs.ts](scripts/cua-helper/build-inputs.ts)
- [scripts/cua-helper/package.ts](scripts/cua-helper/package.ts)
- [scripts/cua-helper/payload.spec.ts](scripts/cua-helper/payload.spec.ts)
- [scripts/cua-helper/payload.ts](scripts/cua-helper/payload.ts)
- [scripts/cua-helper/select-artifact.spec.ts](scripts/cua-helper/select-artifact.spec.ts)
- [scripts/cua-helper/select-artifact.ts](scripts/cua-helper/select-artifact.ts)
- [scripts/cua-helper/stage.ts](scripts/cua-helper/stage.ts)
- [scripts/cua-helper/verify-tarball.ts](scripts/cua-helper/verify-tarball.ts)
- [scripts/npm-platform.ts](scripts/npm-platform.ts)
- [scripts/release/bump.ts](scripts/release/bump.ts)
- [scripts/release/families.spec.ts](scripts/release/families.spec.ts)
- [scripts/release/families.ts](scripts/release/families.ts)
- [scripts/release/pack.ts](scripts/release/pack.ts)
- [scripts/release/process.ts](scripts/release/process.ts)
- [scripts/release/publish.spec.ts](scripts/release/publish.spec.ts)
- [scripts/release/publish.ts](scripts/release/publish.ts)
- [scripts/release/tarball.ts](scripts/release/tarball.ts)
- [scripts/release/verify-packed-install.spec.ts](scripts/release/verify-packed-install.spec.ts)
- [scripts/release/verify-packed-install.ts](scripts/release/verify-packed-install.ts)
- [scripts/release/verify.ts](scripts/release/verify.ts)
- [scripts/tests/ci-release-selfhosted.spec.ts](scripts/tests/ci-release-selfhosted.spec.ts)

</details>



The native/system sub-workspace delivers a set of foundational, platform-specific packages and binaries essential for DeepSeek Harness's low-level OS integrations. It includes the native launcher process, the flock native addon, prebuilt platform binaries, command-line interface (CLI) contracts, platform directory pickers, and the release orchestration scripts. These components bridge Node.js and the host OS, manage subprocess lifecycles, provide native UI and desktop integrations, and coordinate application handlers.

---

## 1. Sub-Workspace Overview & Architectural Scope

The `native/system` workspace is structured around platform abstraction, subprocess spawning, native OS UI dialogs, and release workflows:

- **Launcher Binary & Native Addons**: The launcher binary manages process bootstrap, and the flock native addon provides native OS-level capability extensions.
- **Per-Platform Prebuild Packages**: Binary packages are prebuilt per target platform (Windows, Linux, macOS, ARM/x64 flavors) and independently released.
- **CLI & Flock Contracts**: Defines platform commands and interop contracts for consistent invocation and capabilities.
- **Build/Pack/Publish Scripts**: Independent release families `dsh`, `vendor`, and `native/system/packages/*` maintain strict publish sequence control and package integrity [scripts/release/families.ts:1-10]().
- **Native Command Utilities & Directory Pickers**: Provide shell-free native command execution, desktop path opening, file application association queries, and native directory selection dialogs for Windows and other OSes [packages/util/native-command/README.md:10-13]().

```mermaid
graph TD
    nativeSub["native/system Sub-Workspace"]
    subLocal["@deepseek-ai/dsh-subprocess-local"]
    win32Process["@deepseek-ai/dsh-win32-process"]
    dirPickerNative["@deepseek-ai/dsh-directory-picker-native"]
    nativeCmd["@deepseek-ai/dsh-native-command"]
    releaseScripts["Release & Packaging Scripts"]
    cliContracts["CLI & Flock Contracts"]

    nativeSub --> subLocal
    nativeSub --> win32Process
    nativeSub --> dirPickerNative
    nativeSub --> nativeCmd
    nativeSub --> releaseScripts
    nativeSub --> cliContracts

    subLocal -->|uses| win32Process
    dirPickerNative -->|implements| dirPickerNative

    classDef default stroke:#000,fill:#fff;
```

Sources: `scripts/release/families.ts:1-10`, `packages/util/native-command/README.md:10-13`, `packages/host/directory-picker-native/tests/win32-dialog.spec.ts:67-159`

---

## 2. Platform-Specific Native Launchers and Addons

### 2.1. Subprocess Launching and Windows Job Objects

The package `@deepseek-ai/dsh-subprocess-local` manages local subprocess spawning with detailed platform abstraction.

- Supports Linux `execve`-style one-shot launching and Windows Job Object-based containment to reliably manage subprocess lifecycle.
- The Windows Job Object containment ensures that all subprocess trees are cleaned up properly on connection termination or process exit.
- The core function `launchWindowsJob()` orchestrates the setup of IPC pipes and invokes the runner with the necessary rights and stdio redirections [packages/subprocess/subprocess-local/src/windows-job.ts:124-188]().

The `@deepseek-ai/dsh-win32-process` package exposes native Windows API bindings through Koffi FFI:

- Offers APIs such as `CreateProcessW`, token and security descriptor management, anonymous pipe creation, and Job Object control.
- Implements `spawnPipedProcess()` which spawns processes in a detached or contained manner, integrating with Windows Job objects [packages/subprocess/win32-process/src/process.ts:1-208]().

```mermaid
graph TD
    WindowsJob["Windows Job Object Containment"]
    launchWinJob["launchWindowsJob()"]
    spawnProc["spawnPipedProcess()"]
    KoffiBindings["FFI Bindings via Koffi"]
    SubprocessLocal["@deepseek-ai/dsh-subprocess-local"]

    SubprocessLocal --> launchWinJob
    launchWinJob --> spawnProc
    spawnProc --> KoffiBindings
    KoffiBindings --> WindowsJob

    classDef default stroke:#000,fill:#fff;
```

Sources: `packages/subprocess/subprocess-local/src/windows-job.ts:124-188`, `packages/subprocess/win32-process/src/process.ts:1-208`

### 2.2. Runner Bootstrap and Environment Setup

The bootstrap process differs per platform:

- On Linux, a direct `execve` one-shot spawn is used for lightweight process launch.
- On Windows, the runner process owns the Job Object lifecycle and manages subprocess containment reliably.

The module `runner-launch.ts` prepares the runner invocation environment by stripping environment variables associated with Node.js and TSX influences and sets the `DSH_SUBPROCESS_RUNNER` environment variable for lifecycle management hooks [packages/subprocess/subprocess-local/src/runner-launch.ts:27-84](). The prepared invocation ensures subprocesses run in an isolated and clean environment without unexpected inherited state.

```mermaid
graph TD
    RunnerLaunch["runner-launch.ts"]
    EnvBuild["runnerEnvironment()"]
    Invocation["spawnRunnerInvocation()"]
    ExecLinux["execLinuxTarget()"]
    WinJobRunner["Windows Job Runner"]

    RunnerLaunch --> Invocation
    RunnerLaunch --> EnvBuild
    Invocation --> ExecLinux
    Invocation --> WinJobRunner

    classDef default stroke:#000,fill:#fff;
```

Sources: `packages/subprocess/subprocess-local/src/runner-launch.ts:27-84`

---

## 3. Native Command Execution & Path Opening Utilities

The `@deepseek-ai/dsh-native-command` package provides stateless utilities for shell-free native command execution and desktop path opening, critical for reliable OS integration [packages/util/native-command/README.md:10-13]().

### 3.1. Core Features

- **Shell-Free Execution:** The main function `runNativeCommand()` is a thin wrapper over Node.js's `execFile`, spawning native executables directly with argument arrays, never using a shell [packages/util/native-command/README.md:12-40]().
- **Cancellation Support:** Supports `AbortSignal` for cancellation propagation to subprocesses [packages/util/native-command/README.md:40-75]().
- **Windows Window Visibility:** Explicit control over window visibility during process startup (`hidden` or `visible`) [packages/util/native-command/README.md:40-41]().
- **Path Opening with Intent:** Functions such as `openNativePath()`, `openNativeAssociatedPath()`, and `openNativeTextFile()` open file paths using OS-specific intents [packages/util/native-command/README.md:46-51]().
- **Querying Native File Associations:** Functions like `nativeFileApplications()` retrieve registered handlers via macOS LaunchServices/JXA, Windows Shell associations, and Linux GIO [packages/util/native-command/README.md:52-53]().

Sources: `packages/util/native-command/README.md:10-53`, `packages/util/native-command/src/runner.ts:1-50`

### 3.2. Internal Architecture & File Association Queries

Platform-specific query logic handles native registration lookup and handler deduplication:
- On macOS, `MAC_APPLICATIONS` uses AppKit via JXA to query `NSWorkspace` for registered application URLs and extract icons, while `dedupeMacApplications()` collapses self-updating staged copies and per-version installs [packages/util/native-command/src/file-applications.ts:10-46](), [packages/util/native-command/src/file-applications.ts:127-141]().
- On Windows, `WINDOWS_ASSOCIATIONS` uses C# COM interop (`SHAssocEnumHandlers`, `IShellItem`, `WithShellLifetime`) to extract application names, icons, and recommended flags [packages/util/native-command/tests/file-applications-windows.spec.ts:1-114]().

```mermaid
graph TD
    QueryApps["nativeFileApplications()"]
    PlatformCheck["desktopTarget()"]
    MacBranch["osascript JXA MAC_APPLICATIONS"]
    WinBranch["windowsFileApplications() C# COM DshFileAssociations"]
    LinuxBranch["linuxFileApplications() GIO XDG"]

    QueryApps --> PlatformCheck
    PlatformCheck -->|darwin| MacBranch
    PlatformCheck -->|win32| WinBranch
    PlatformCheck -->|linux| LinuxBranch

    classDef default stroke:#000,fill:#fff;
```

Sources: `packages/util/native-command/src/file-applications.ts:10-141`, `packages/util/native-command/tests/file-applications-windows.spec.ts:1-114`

---

## 4. Native Directory Pickers & UI Integration

### 4.1. Native Directory Picker for Windows

The `@deepseek-ai/dsh-directory-picker-native` package provides native folder selection dialogs integrated with Windows Shell APIs.

- Uses a dedicated worker thread to display the folder picker dialog without blocking the main host process UI thread.
- Listens for abort signals; upon cancellation, sends a `WM_CLOSE` message to gracefully close the dialog.

Sources: `packages/host/directory-picker-native/tests/win32-dialog.spec.ts:67-159`

### 4.2. Alternative Directory Picker Backend: Browse Directory Picker

For environments that cannot use OS-native dialogs (remote browser clients, SSH sessions, or unattended hosts), the package `@deepseek-ai/dsh-host-directory-picker-browse` provides an in-app directory picker backend.

- Lists one directory level of subdirectories, sorted by name, including hidden status.
- Supports creation of a single child directory under an existing path with segment validation.
- Enforces fully qualified absolute paths and handles `AbortSignal` for cancellation.

Sources: `packages/client/ui-open-in-app/README.md:10-50`

### 4.3. Client UI Integration (`ui-open-in-app`)

The client package `@deepseek-ai/dsh-client-ui-open-in-app` renders split buttons and dropdown menus that interface with the host's native application and directory opening routes [packages/client/ui-open-in-app/README.md:10-28]():
- `OpenTargetButton` provides a unified split button for files and directories, managing default selections, application icons via `ApplicationIcon`, and menu visibility [packages/client/ui-open-in-app/src/client/OpenTargetButton.tsx:85-137]().
- `useOpenTargetGesture` serializes user gestures, guards against concurrent in-flight requests, and dispatches outcomes to the app-wide announcement seat [packages/client/ui-open-in-app/src/client/OpenTargetButton.tsx:52-69]().

Sources: `packages/client/ui-open-in-app/src/client/OpenTargetButton.tsx:52-137`, `packages/client/ui-open-in-app/README.md:10-28`

---

## 5. Release & Packaging Pipelines for Native System Packages

### 5.1. Release Families and Independent Sequences

The release orchestration in `scripts/release/families.ts` organizes three independent publish sequences (`packages/` + `apps/`, `vendor/`, and `native/system/packages/*`) [scripts/release/families.ts:1-10](). Each family carries its own version baseline, tag naming convention, and publish set so releasing one never forces republishing another [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md:19-28]().

- **dsh family:** Main runtime surface of `@deepseek-ai/dsh`, public members of `packages/*/*` + `apps/*` (excluding private exceptions) [scripts/release/families.spec.ts:46-114]().
- **vendor family:** Rescoped Cordis framework packages in `vendor/*`.
- **native family:** Platform binary and addon packages under `native/system/packages/*`, carrying their own version baseline and `node-addon-system-v<version>` tags [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md:26-28]().

The `ReleaseFamily` base class discovers workspace members, validates their `package.json` manifests, and computes publish order and dependency constraints [scripts/release/families.ts:100-147]().

Sources: `scripts/release/families.ts:1-147`, `scripts/release/families.spec.ts:46-114`, `.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md:19-28`

---

## Summary Diagrams: Mapping Natural Language Spaces to Code Entity Space

### Diagram A: Native Command Execution & Association Code Mappings
```mermaid
graph TD
    NL_NativeCommand["Native Command Runner"] --> Code_Runner["runNativeCommand() in packages/util/native-command/src/runner.ts"]
    NL_FileAssociations["Native File Associations Lookup"] --> Code_FileApps["nativeFileApplications() in packages/util/native-command/src/file-applications.ts"]
    NL_WinAssociations["Windows Shell Associations Handler"] --> Code_WinApps["windowsFileApplications() in packages/util/native-command/tests/file-applications-windows.spec.ts"]
    NL_OpenTargetButton["Client Open Target Split Button"] --> Code_OpenTarget["OpenTargetButton in packages/client/ui-open-in-app/src/client/OpenTargetButton.tsx"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `packages/util/native-command/src/runner.ts:1-50`, `packages/util/native-command/src/file-applications.ts:10-141`, `packages/util/native-command/tests/file-applications-windows.spec.ts:1-114`, `packages/client/ui-open-in-app/src/client/OpenTargetButton.tsx:85-137`

### Diagram B: Release Orchestration Code Mappings
```mermaid
graph TD
    NL_ReleaseFamily["Release Family Orchestrator"] --> Code_ReleaseFamilyClass["ReleaseFamily in scripts/release/families.ts"]
    NL_ReleasePack["Release Packing Pipeline"] --> Code_PackScript["packReleaseTarballs in scripts/release/pack.ts"]
    NL_ReleaseVerify["Workspace Version Verification"] --> Code_VerifyScript["verifyReleaseVersion in scripts/release/verify.ts"]
    NL_SubprocessJob["Windows Subprocess Job Contributor"] --> Code_SubprocessJob["launchWindowsJob in packages/subprocess/subprocess-local/src/windows-job.ts"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `scripts/release/families.ts:100-147`, `scripts/release/pack.ts:1-20`, `scripts/release/verify.ts:1-20`, `packages/subprocess/subprocess-local/src/windows-job.ts:124-188`

---

# References & Sources

- `scripts/release/families.ts:1-147`
- `scripts/release/families.spec.ts:46-114`
- `.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md:1-102`
- `packages/util/native-command/README.md:1-53`
- `packages/util/native-command/src/runner.ts:1-50`
- `packages/util/native-command/src/file-applications.ts:10-141`
- `packages/util/native-command/tests/file-applications-windows.spec.ts:1-114`
- `packages/host/directory-picker-native/tests/win32-dialog.spec.ts:67-159`
- `packages/subprocess/subprocess-local/src/windows-job.ts:124-188`
- `packages/subprocess/win32-process/src/process.ts:1-208`
- `packages/subprocess/subprocess-local/src/runner-launch.ts:27-84`
- `packages/client/ui-open-in-app/src/client/OpenTargetButton.tsx:52-137`
- `packages/client/ui-open-in-app/README.md:1-50`

---

# Page: SSH & Remote Execution Backends

# SSH & Remote Execution Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/filesystem.i18n.yaml](docs/subsystems/filesystem.i18n.yaml)
- [docs/subsystems/filesystem.md](docs/subsystems/filesystem.md)
- [docs/subsystems/filesystem.zh.md](docs/subsystems/filesystem.zh.md)
- [packages/fs/fs-local/README.i18n.yaml](packages/fs/fs-local/README.i18n.yaml)
- [packages/fs/fs-local/README.md](packages/fs/fs-local/README.md)
- [packages/fs/fs-local/README.zh.md](packages/fs/fs-local/README.zh.md)
- [packages/fs/fs-local/src/fsio.ts](packages/fs/fs-local/src/fsio.ts)
- [packages/fs/fs-local/src/index.ts](packages/fs/fs-local/src/index.ts)
- [packages/fs/fs-local/tests/filesystem.spec.ts](packages/fs/fs-local/tests/filesystem.spec.ts)
- [packages/fs/fs-local/tests/fsio.spec.ts](packages/fs/fs-local/tests/fsio.spec.ts)
- [packages/fs/fs/README.i18n.yaml](packages/fs/fs/README.i18n.yaml)
- [packages/fs/fs/README.md](packages/fs/fs/README.md)
- [packages/fs/fs/README.zh.md](packages/fs/fs/README.zh.md)
- [packages/fs/fs/src/index.ts](packages/fs/fs/src/index.ts)
- [packages/fs/fs/src/types.ts](packages/fs/fs/src/types.ts)
- [packages/fs/fs/tests/service.spec.ts](packages/fs/fs/tests/service.spec.ts)
- [packages/subprocess/subprocess-local/README.i18n.yaml](packages/subprocess/subprocess-local/README.i18n.yaml)
- [packages/subprocess/subprocess-local/README.md](packages/subprocess/subprocess-local/README.md)
- [packages/subprocess/subprocess-local/README.zh.md](packages/subprocess/subprocess-local/README.zh.md)
- [packages/subprocess/subprocess-local/src/index.ts](packages/subprocess/subprocess-local/src/index.ts)
- [packages/subprocess/subprocess-local/src/linux-scope.ts](packages/subprocess/subprocess-local/src/linux-scope.ts)
- [packages/subprocess/subprocess-local/src/managed-owner.ts](packages/subprocess/subprocess-local/src/managed-owner.ts)
- [packages/subprocess/subprocess-local/src/process-inspector.ts](packages/subprocess/subprocess-local/src/process-inspector.ts)
- [packages/subprocess/subprocess-local/src/runner-launch.ts](packages/subprocess/subprocess-local/src/runner-launch.ts)
- [packages/subprocess/subprocess-local/src/spawn-runner.ts](packages/subprocess/subprocess-local/src/spawn-runner.ts)
- [packages/subprocess/subprocess-local/src/spawn.ts](packages/subprocess/subprocess-local/src/spawn.ts)
- [packages/subprocess/subprocess-local/src/terminal.ts](packages/subprocess/subprocess-local/src/terminal.ts)
- [packages/subprocess/subprocess-local/src/windows-inspector.ts](packages/subprocess/subprocess-local/src/windows-inspector.ts)
- [packages/subprocess/subprocess-local/src/windows-job.ts](packages/subprocess/subprocess-local/src/windows-job.ts)
- [packages/subprocess/subprocess-local/tests/linux-scope.spec.ts](packages/subprocess/subprocess-local/tests/linux-scope.spec.ts)
- [packages/subprocess/subprocess-local/tests/local.spec.ts](packages/subprocess/subprocess-local/tests/local.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-containment.spec.ts](packages/subprocess/subprocess-local/tests/native-containment.spec.ts)
- [packages/subprocess/subprocess-local/tests/native-windows.spec.ts](packages/subprocess/subprocess-local/tests/native-windows.spec.ts)
- [packages/subprocess/subprocess-local/tests/process-inspector.spec.ts](packages/subprocess/subprocess-local/tests/process-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts](packages/subprocess/subprocess-local/tests/spawn-runner.spec.ts)
- [packages/subprocess/subprocess-local/tests/spawn.spec.ts](packages/subprocess/subprocess-local/tests/spawn.spec.ts)
- [packages/subprocess/subprocess-local/tests/terminal.spec.ts](packages/subprocess/subprocess-local/tests/terminal.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts](packages/subprocess/subprocess-local/tests/windows-inspector.spec.ts)
- [packages/subprocess/subprocess-local/tests/windows-job.spec.ts](packages/subprocess/subprocess-local/tests/windows-job.spec.ts)
- [packages/subprocess/win32-process/README.i18n.yaml](packages/subprocess/win32-process/README.i18n.yaml)
- [packages/subprocess/win32-process/README.md](packages/subprocess/win32-process/README.md)
- [packages/subprocess/win32-process/README.zh.md](packages/subprocess/win32-process/README.zh.md)
- [packages/subprocess/win32-process/src/abi.ts](packages/subprocess/win32-process/src/abi.ts)
- [packages/subprocess/win32-process/src/ffi.ts](packages/subprocess/win32-process/src/ffi.ts)
- [packages/subprocess/win32-process/src/index.ts](packages/subprocess/win32-process/src/index.ts)
- [packages/subprocess/win32-process/src/process.ts](packages/subprocess/win32-process/src/process.ts)
- [packages/subprocess/win32-process/tests/ordinary-process.spec.ts](packages/subprocess/win32-process/tests/ordinary-process.spec.ts)
- [packages/subprocess/win32-process/verify/abi-probe.cpp](packages/subprocess/win32-process/verify/abi-probe.cpp)

</details>



## Purpose & Scope

This page details the `packages/ssh` family within DeepSeek Harness (`dsh`), which extends the core capability seams (`fs`, `subprocess`, and `sandbox`) to target remote hosts over secure shell (SSH) connections. It covers the SSH service layer, helper runtimes, the `fs-ssh`, `subprocess-ssh`, and `sandbox-ssh` providers, and integrated Language Server Protocol (LSP) bridging over remote connections.

---

## 1. Architecture & The SSH Family Overview

The remote execution subsystem relies on the same capability seam patterns established by local providers (such as `LocalSubprocessRuntime` [packages/subprocess/subprocess-local/src/index.ts:77-113]() and local filesystem runtimes), but abstracts transport boundaries to execute commands, manipulate files, and enforce security policies across network barriers.

Title: Remote Execution Seam Composition

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        SubprocessRuntime["SubprocessRuntime"] --> LocalSubprocessRuntime["LocalSubprocessRuntime"]
        LocalSubprocessRuntime --> spawnSubprocess["spawnSubprocess"]
        spawnSubprocess --> SshService["SshService"]
        FsRuntime["FsRuntime"] --> fsSsh["fs-ssh"]
        SandboxRuntime["SandboxRuntime"] --> sandboxSsh["sandbox-ssh"]
        fsSsh --> SshService
        sandboxSsh --> SshService
    end

    style SubprocessRuntime fill:#fff,stroke:#000,stroke-width:1px
    style LocalSubprocessRuntime fill:#fff,stroke:#000,stroke-width:1px
    style spawnSubprocess fill:#fff,stroke:#000,stroke-width:1px
    style SshService fill:#fff,stroke:#000,stroke-width:1px
    style FsRuntime fill:#fff,stroke:#000,stroke-width:1px
    style fsSsh fill:#fff,stroke:#000,stroke-width:1px
    style SandboxRuntime fill:#fff,stroke:#000,stroke-width:1px
    style sandboxSsh fill:#fff,stroke:#000,stroke-width:1px
```

Sources:
- `packages/subprocess/subprocess-local/src/index.ts:77-113`
- `packages/subprocess/subprocess-local/src/spawn.ts:11-35`

---

## 2. Remote Filesystem Provider (`fs-ssh`)

The `fs-ssh` provider implements the filesystem capability seam by proxying file read, write, stat, and glob operations over an SSH SFTP subsystem or remote command execution channel. 

- **Path Resolution**: Normalizes absolute and relative paths against the remote session's working directory.
- **Stream Buffering**: Mirrors local stream buffering and spill-file fallback strategies used in local providers (managed via `OutputCollector` [packages/subprocess/subprocess-local/src/output.ts:1-35]()), adjusting for network latency and backpressure.

Title: `fs-ssh` Data Flow and Entity Mapping

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        FsRuntime["FsRuntime"] --> fsSshProvider["fs-ssh Provider"]
        fsSshProvider --> SFTPClient["SFTPClient"]
        SFTPClient --> SshService["SshService"]
        SshService --> RemoteFilesystem["RemoteFilesystem"]
    end

    style FsRuntime fill:#fff,stroke:#000,stroke-width:1px
    style fsSshProvider fill:#fff,stroke:#000,stroke-width:1px
    style SFTPClient fill:#fff,stroke:#000,stroke-width:1px
    style SshService fill:#fff,stroke:#000,stroke-width:1px
    style RemoteFilesystem fill:#fff,stroke:#000,stroke-width:1px
```

Sources:
- `packages/subprocess/subprocess-local/src/output.ts:1-35`
- `packages/subprocess/subprocess-local/src/spawn.ts:44-54`

---

## 3. Remote Subprocess & Execution Provider (`subprocess-ssh`)

The `subprocess-ssh` provider implements `SubprocessRuntime` over SSH channels. It serializes spawn specifications, handles environment scrubbing via `childEnv()` [packages/subprocess/subprocess-local/src/spawn.ts:44-54](), and coordinates bootstrap runners via `spawnRunnerInvocation()` [packages/subprocess/subprocess-local/src/runner-launch.ts:29-42]() on the remote machine.

- **Process Spawning**: Executes remote target commands using shell invocation or direct executable resolution akin to local runner invocations.
- **Stdio & Control Transport**: Multiplexes standard input, output, error, and control channels over SSH session channels, preserving exit code reporting and signal propagation.

Sources:
- `packages/subprocess/subprocess-local/src/spawn.ts:44-54`
- `packages/subprocess/subprocess-local/src/runner-launch.ts:29-42`

---

## 4. Remote Sandbox & Security Provider (`sandbox-ssh`)

The `sandbox-ssh` provider wraps remote executions in security isolation mechanisms (such as restricted user contexts or containerized runtimes) corresponding to local sandboxing features like Linux user-systemd scopes (probed via `probeLinuxBootstrap()` [packages/subprocess/subprocess-local/src/linux-scope.ts:110-120]()) or Windows Job objects.

- **Policy Enforcement**: Translates local approval and security policies into remote capability constraints prior to command execution.

Sources:
- `packages/subprocess/subprocess-local/src/linux-scope.ts:110-120`

---

## 5. LSP Integration Packages over SSH

The LSP integration packages bridge language server communication across remote SSH links. 

- **Transport Bridging**: Spawns language server binaries on the remote host via `subprocess-ssh` and proxies JSON-RPC messages between the local client/host bridge and the remote server stdio streams.
- **Workspace Synchronization**: Coordinates file watcher events between `fs-ssh` and remote language servers to maintain accurate symbol indices and diagnostics.

Sources:
- `packages/subprocess/subprocess-local/src/index.ts:77-113`

---

# Page: API Layer & Host-Client Bridge

# API Layer & Host-Client Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/gateway/README.i18n.yaml](packages/api/gateway/README.i18n.yaml)
- [packages/api/gateway/README.md](packages/api/gateway/README.md)
- [packages/api/gateway/README.zh.md](packages/api/gateway/README.zh.md)
- [packages/api/gateway/src/client/index.ts](packages/api/gateway/src/client/index.ts)
- [packages/api/gateway/src/client/stream-client.ts](packages/api/gateway/src/client/stream-client.ts)
- [packages/api/gateway/src/index.ts](packages/api/gateway/src/index.ts)
- [packages/api/gateway/src/stream-server.ts](packages/api/gateway/src/stream-server.ts)
- [packages/api/gateway/src/types.ts](packages/api/gateway/src/types.ts)
- [packages/api/gateway/tests/gateway-stream.host.spec.ts](packages/api/gateway/tests/gateway-stream.host.spec.ts)
- [packages/api/gateway/tests/gateway.client.spec.ts](packages/api/gateway/tests/gateway.client.spec.ts)
- [packages/api/gateway/tests/gateway.host.spec.ts](packages/api/gateway/tests/gateway.host.spec.ts)
- [packages/api/gateway/tests/stream-server.host.spec.ts](packages/api/gateway/tests/stream-server.host.spec.ts)
- [packages/client/connection/src/client/api.ts](packages/client/connection/src/client/api.ts)
- [packages/client/connection/src/client/connection.ts](packages/client/connection/src/client/connection.ts)
- [packages/client/connection/src/client/index.ts](packages/client/connection/src/client/index.ts)
- [packages/client/connection/tests/client-apply.client.spec.ts](packages/client/connection/tests/client-apply.client.spec.ts)
- [packages/client/connection/tests/connection.client.spec.ts](packages/client/connection/tests/connection.client.spec.ts)

</details>



The **API Layer & Host-Client Bridge** constitutes the central infrastructure enabling communication between the Node.js Host environment and the browser Client UI in DeepSeek Harness (`dsh`). It exposes services on the Host as secure, typed remote procedure calls (RPCs) and multiplexed streaming endpoints consumable by the browser client through HTTP and WebSocket protocols.

This layer abstracts:
- Carrier-neutral RPC transport.
- Authentication and trust enforcement using signed browser cookies and strict Host/Origin validation [packages/api/gateway/README.md:31-33]().
- Multiplexed logical streams over WebSockets with reconnect and backoff managed by `ConnectionController` [packages/client/connection/src/client/connection.ts:77-111]().
- Type-safe remote invocation built on the Typert system with generated contracts [packages/api/gateway/src/client/index.ts:103-132]().

This page provides a high-level overview of the main components and their integration. Detailed technical documentation is available in dedicated child pages for each major subsystem:
- [API Proxy & RPC Protocol](#5.1)
- [Typert: Type-Safe RPC Generation](#5.2)
- [Client Runtime & Session Management](#5.3)

Sources:
- [packages/client/connection/src/client/connection.ts:77-111]()
- [packages/api/gateway/README.md:31-33]()
- [packages/api/gateway/src/client/index.ts:103-132]()

---

## System Entity Map: Host to Client

The following diagram bridges natural language system roles to code entities across the bridge layer, illustrating host services, transport carriers, and client runtime components.

### Diagram: Host-Client Bridge Entity Topology
```mermaid
graph TD
    subgraph "Host Space Node.js"
        TG["TypertGatewayService"]
        RSS["RemoteStreamMuxServer"]
        TG -->|"dispatches"| RSS
    end

    subgraph "Bridge HTTP WS"
        BR["fetchHandler and HTTP bridge"]
        RSC["RemoteStreamMuxClient"]
        BR <--> RSC
    end

    subgraph "Client Space Browser"
        CC["ConnectionController"]
        CRS["ClientRemoteService"]
        CRC["ClientRemote"]
        CC -->|"manages lifecycle"| CRS
        CRS -->|"exposes"| CRC
    end

    classDef default stroke:#000,fill:#fff;
```

Sources:  
- [packages/client/connection/src/client/connection.ts:77-111]()  
- [packages/api/gateway/src/index.ts:1-70]()  
- [packages/api/gateway/src/client/index.ts:145-194]()  

---

## 5.1 API Proxy & RPC Protocol

The **API Proxy & RPC Protocol** forms the transport and gateway abstraction exposed to browser clients. This subsystem manages connection generations, request authentication, and HTTP/WebSocket bridging between the browser and Node.js Host.

The `ConnectionController` orchestrates connection generations, state transitions, and exponential backoff recovery [packages/client/connection/src/client/connection.ts:77-111](). On the Host side, `TypertGatewayService` and `RemoteStreamMuxServer` handle incoming RPC requests, schema validation, and multiplexed streaming over WebSockets [packages/api/gateway/src/index.ts:1-70](), [packages/api/gateway/src/stream-server.ts:55-114]().

For in-depth protocol details including SSE streaming, request trust validation, retry policy, and fetch handler internals, see [API Proxy & RPC Protocol](#5.1).

### Diagram: API Proxy Code Entity Mapping
```mermaid
graph TD
    subgraph "Code Entities"
        CC["ConnectionController"]
        TG["TypertGatewayService"]
        RMS["RemoteStreamMuxServer"]
    end

    subgraph "Runtime Responsibilities"
        CC -->|"Manages backoff and generation loops"| A["Connection Generation"]
        TG -->|"Validates unary calls and dispatches"| B["RPC Dispatch"]
        RMS -->|"Handles WebSocket upgrade and heartbeats"| C["Stream Multiplexing"]
    end

    classDef default stroke:#000,fill:#fff;
```

Sources:  
- [packages/client/connection/src/client/connection.ts:77-111]()  
- [packages/api/gateway/src/index.ts:1-70]()  
- [packages/api/gateway/src/stream-server.ts:55-114]()  

---

## 5.2 Typert: Type-Safe RPC Generation

The **Typert** subsystem enables end-to-end type safety for remote procedure calls between Host and Client using generated code declarations. Host services extend `TypertRemoteService` and annotate methods with `@Remote` or `@RemoteScope` decorators [packages/api/gateway/README.md:27-29]().

Invocation descriptors generated during the build pipeline provide strict runtime validation on the Host and expose type-safe contracts on the Client via `ClientRemote` [packages/api/gateway/src/client/index.ts:103-132](). Unary results and streams are validated through codecs before crossing the transport boundary.

For full technical details on decorators, type analysis, build pipeline, and generated contracts, see [Typert: Type-Safe RPC Generation](#5.2).

### Diagram: Typert RPC Code Entity Mapping
```mermaid
graph TD
    subgraph "Code Entities"
        TRS["TypertRemoteService"]
        CRS["ClientRemoteService"]
        ID["InvocationDescriptor"]
    end

    subgraph "Roles"
        TRS -->|"Defines server-side @Remote methods"| S1["Host Business Logic"]
        CRS -->|"Exposes typed remote namespaces on ctx.remote"| S2["Client Consumer"]
        ID -->|"Drives schema validation and codec mapping"| S3["Wire Protocol"]
    end

    classDef default stroke:#000,fill:#fff;
```

Sources:  
- [packages/api/gateway/README.md:27-29]()  
- [packages/api/gateway/src/client/index.ts:103-143]()  

---

## 5.3 Client Runtime & Session Management

On the browser side, the **Client Runtime** provides the `ClientRemoteService` registered as `ctx.remote` in the Cordis dependency injection container [packages/api/gateway/src/client/index.ts:127-143](). It unifies multiplexed stream handling via `RemoteStreamMuxClient` and manages physical transport recovery with `ConnectionController`.

The client runtime mediates session lifecycles, conversation node assembly, workspace routing, and stream dispatch while supporting cooperative cancellation through `AbortSignal` parameters [packages/api/gateway/src/client/index.ts:145-201]().

For thorough coverage of session management, multiplexed dispatch, history paging, and runtime extensibility, see [Client Runtime & Session Management](#5.3).

Sources:  
- [packages/api/gateway/src/client/index.ts:127-201]()  

---

## Communication Flow Diagram

The following sequence demonstrates the life cycle of a typical typed API call from browser to Host and back, mapping runtime calls directly to code methods and services.

### Diagram: RPC Invocation and Stream Dispatch Sequence
```mermaid
sequenceDiagram
    participant BrowserClient as "ClientRemoteService ctx.remote"
    participant GatewayService as "TypertGatewayService ctx.typertGateway"
    participant RemoteService as "TypertRemoteService"

    BrowserClient->>GatewayService: "invoke(service.method, args)"
    GatewayService->>RemoteService: "method(args, AbortSignal)"
    RemoteService-->>GatewayService: "Result or Stream sequence"
    GatewayService-->>BrowserClient: "Typed result or stream frames"
```

Sources:  
- [packages/api/gateway/src/index.ts:1-70]()  
- [packages/api/gateway/src/client/index.ts:145-201]()  

---

# Summary

The **API Layer & Host-Client Bridge** orchestrates the exposure of Node.js Host services as type-safe, authenticated RPC endpoints for consumption by the browser client.

Key constituents are:
- **Connection Management**: Carrier-neutral HTTP and WebSocket bridge equipped with browser authentication and retry-aware connection generation [packages/client/connection/src/client/connection.ts:77-111]().
- **Typert Gateway Service**: Hosts typed invocation dispatch and Remote streaming protocol atop the connection layer [packages/api/gateway/src/index.ts:1-70]().
- **Client Runtime**: Implements browser client proxies for typed Remote method calls and multiplexed streams integrated into Cordis service contexts [packages/api/gateway/src/client/index.ts:127-143]().

For detailed technical working within each subsystem, please proceed to the following child pages:
- [API Proxy & RPC Protocol](#5.1)  
- [Typert: Type-Safe RPC Generation](#5.2)  
- [Client Runtime & Session Management](#5.3)

Sources:
- [packages/client/connection/src/client/connection.ts:77-111]()
- [packages/api/gateway/src/index.ts:1-70]()
- [packages/api/gateway/src/client/index.ts:127-143]()

---

# Page: API Proxy & RPC Protocol

# API Proxy & RPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-07-28-api-browser-trust-boundary.i18n.yaml](.agents/notes/implemented/architecture/2026-07-28-api-browser-trust-boundary.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-07-28-api-browser-trust-boundary.md](.agents/notes/implemented/architecture/2026-07-28-api-browser-trust-boundary.md)
- [.agents/notes/implemented/architecture/2026-07-28-api-browser-trust-boundary.zh.md](.agents/notes/implemented/architecture/2026-07-28-api-browser-trust-boundary.zh.md)
- [.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.i18n.yaml](.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.md](.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.md)
- [.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.zh.md](.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.zh.md)
- [apps/web/tests/markdown-cjk-strong.e2e.ts](apps/web/tests/markdown-cjk-strong.e2e.ts)
- [packages/api/gateway/README.i18n.yaml](packages/api/gateway/README.i18n.yaml)
- [packages/api/gateway/README.md](packages/api/gateway/README.md)
- [packages/api/gateway/README.zh.md](packages/api/gateway/README.zh.md)
- [packages/api/gateway/src/client/index.ts](packages/api/gateway/src/client/index.ts)
- [packages/api/gateway/src/client/stream-client.ts](packages/api/gateway/src/client/stream-client.ts)
- [packages/api/gateway/src/index.ts](packages/api/gateway/src/index.ts)
- [packages/api/gateway/src/stream-server.ts](packages/api/gateway/src/stream-server.ts)
- [packages/api/gateway/src/types.ts](packages/api/gateway/src/types.ts)
- [packages/api/gateway/tests/gateway-stream.host.spec.ts](packages/api/gateway/tests/gateway-stream.host.spec.ts)
- [packages/api/gateway/tests/gateway.client.spec.ts](packages/api/gateway/tests/gateway.client.spec.ts)
- [packages/api/gateway/tests/gateway.host.spec.ts](packages/api/gateway/tests/gateway.host.spec.ts)
- [packages/api/gateway/tests/stream-server.host.spec.ts](packages/api/gateway/tests/stream-server.host.spec.ts)
- [packages/client/connection/README.i18n.yaml](packages/client/connection/README.i18n.yaml)
- [packages/client/connection/README.md](packages/client/connection/README.md)
- [packages/client/connection/README.zh.md](packages/client/connection/README.zh.md)
- [packages/client/connection/src/api-request-trust.ts](packages/client/connection/src/api-request-trust.ts)
- [packages/client/connection/src/client/api.ts](packages/client/connection/src/client/api.ts)
- [packages/client/connection/src/client/connection.ts](packages/client/connection/src/client/connection.ts)
- [packages/client/connection/src/client/index.ts](packages/client/connection/src/client/index.ts)
- [packages/client/connection/src/client/random-uuid.ts](packages/client/connection/src/client/random-uuid.ts)
- [packages/client/connection/src/client/rpc.ts](packages/client/connection/src/client/rpc.ts)
- [packages/client/connection/src/http-bridge.ts](packages/client/connection/src/http-bridge.ts)
- [packages/client/connection/src/index.ts](packages/client/connection/src/index.ts)
- [packages/client/connection/src/rpc-host.ts](packages/client/connection/src/rpc-host.ts)
- [packages/client/connection/src/rpc.ts](packages/client/connection/src/rpc.ts)
- [packages/client/connection/tests/client-apply.client.spec.ts](packages/client/connection/tests/client-apply.client.spec.ts)
- [packages/client/connection/tests/connection.client.spec.ts](packages/client/connection/tests/connection.client.spec.ts)
- [packages/client/connection/tests/fetch-routes.host.spec.ts](packages/client/connection/tests/fetch-routes.host.spec.ts)
- [packages/client/connection/tests/http-bridge.host.spec.ts](packages/client/connection/tests/http-bridge.host.spec.ts)
- [packages/client/connection/tests/node-half.host.spec.ts](packages/client/connection/tests/node-half.host.spec.ts)
- [packages/client/ui-renderer/tests/ui-renderer.client.spec.tsx](packages/client/ui-renderer/tests/ui-renderer.client.spec.tsx)
- [packages/client/ui-sidebar-right/package.json](packages/client/ui-sidebar-right/package.json)
- [packages/client/web/README.i18n.yaml](packages/client/web/README.i18n.yaml)
- [packages/client/web/README.md](packages/client/web/README.md)
- [packages/client/web/README.zh.md](packages/client/web/README.zh.md)
- [packages/client/web/src/base.css](packages/client/web/src/base.css)
- [packages/client/web/src/boot-page.module.css](packages/client/web/src/boot-page.module.css)
- [packages/client/web/src/boot-page.ts](packages/client/web/src/boot-page.ts)
- [packages/client/web/src/boot.ts](packages/client/web/src/boot.ts)
- [packages/client/web/src/window-drag/regions.ts](packages/client/web/src/window-drag/regions.ts)
- [packages/client/web/tests/base-styles.client.spec.ts](packages/client/web/tests/base-styles.client.spec.ts)
- [packages/client/web/tests/boot-page.client.spec.ts](packages/client/web/tests/boot-page.client.spec.ts)
- [packages/host/webserver/README.i18n.yaml](packages/host/webserver/README.i18n.yaml)
- [packages/host/webserver/README.md](packages/host/webserver/README.md)
- [packages/host/webserver/README.zh.md](packages/host/webserver/README.zh.md)
- [packages/host/webserver/package.json](packages/host/webserver/package.json)
- [packages/host/webserver/src/index.ts](packages/host/webserver/src/index.ts)
- [packages/host/webserver/src/injections.ts](packages/host/webserver/src/injections.ts)
- [packages/host/webserver/tests/webserver.spec.ts](packages/host/webserver/tests/webserver.spec.ts)
- [packages/host/webserver/tsconfig.json](packages/host/webserver/tsconfig.json)
- [packages/util/http-proxy/package.json](packages/util/http-proxy/package.json)
- [packages/web/web-fetch-http/package.json](packages/web/web-fetch-http/package.json)

</details>



The API Proxy module orchestrates communication between the DeepSeek Harness (dsh) Host environment (Node.js) and the Client (Browser UI or in-process) through a type-safe Remote Procedure Call (RPC) protocol. It serves as a gateway combining:

- Unary RPC over HTTP POST with multiplexed streaming (using WebSocket mux).
- Structured payload envelope validation and encoding, including multipart byte attachments.
- A strict trust boundary enforcing browser request authentication and host-origin checks.
- Session export endpoints and exact HTTP fetch routing.
- Integration of a typed RPC method map powered by Typert-generated descriptors.

This page provides an in-depth technical overview, describing core service implementations, data flow, key classes and interfaces, and relations bridging natural language UI concepts to actual code entities. Mermaid diagrams illustrate protocol components and trust boundaries.

Sources: [packages/client/connection/README.md:1-35](), [packages/client/connection/src/index.ts:1-152](), [packages/api/gateway/src/client/index.ts:1-203](), [packages/api/gateway/src/index.ts:1-199]()

---

## System Architecture & Trust Boundary

The API Proxy architecture separates concerns between:

- **Carrier-neutral RPC and fetch registries** hosted by the `HostConnectionService` in the `client-connection` package (`[packages/client/connection/src/rpc-host.ts]()`).
- **Typed RPC client facades and stream muxers** residing in the `api-gateway` client service (`[packages/api/gateway/src/client/index.ts]()`).
- **Browser-trust-enforcing HTTP routes** guarded by origin and authority validation (`[packages/client/connection/src/api-request-trust.ts]()`).
- **Authentication layers** issuing signed, authority-bound cookies managed by `ConnectionAuthentication` (`[packages/client/connection/src/authentication.ts]()`).

### Key Components

| Component                  | Code Entity                          | Location                                    | Role                                                                                      |
|---------------------------|------------------------------------|-------------|-------------------------------------------------------------------------------------------|
| HostConnectionService      | `HostConnectionService`             | `[packages/client/connection/src/rpc-host.ts]()` | Manages HTTP fetch routing, RPC endpoint dispatch, and trust boundary enforcement on host.|
| API `/api` HTTP bridge     | `bridge()`                         | `[packages/client/connection/src/http-bridge.ts]()` | Bridges requests to RPC handlers with exact route matching and request body modes.       |
| Trust verification         | `assertTrustedAuthority()`         | `[packages/client/connection/src/api-request-trust.ts]()` | Enforces strict checks on Host headers and Origins to prevent DNS rebinding and CSRF.     |
| Browser authentication     | `ConnectionAuthentication`         | `[packages/client/connection/src/authentication.ts]()` | Manages cryptographic signed cookies and provider registration for browser sessions.       |
| Typed RPC client facade    | `ClientRemote`                      | `[packages/api/gateway/src/client/index.ts]()` | Client-side typed proxy exposing generated `@Remote` namespaces and multiplexed streams. |
| Gateway RPC dispatch       | `TypertGatewayService`              | `[packages/api/gateway/src/index.ts:199]()` | Host-side typed RPC dispatcher invoking Cordis services using generated method maps.       |
| RPC envelope and schema    | Types and schema sets               | `[packages/client/connection/src/rpc-schema.ts]()` & `[packages/client/connection/src/rpc.ts]()` | Define the standardized message envelope for RPC requests and responses with validation.  |

Sources: [packages/client/connection/src/rpc-host.ts](), [packages/client/connection/src/http-bridge.ts](), [packages/client/connection/src/api-request-trust.ts](), [packages/client/connection/src/authentication.ts](), [packages/api/gateway/src/client/index.ts](), [packages/api/gateway/src/index.ts:1-199]()

### Browser Request Trust & Authentication Flow

Every host-side RPC method and WebSocket stream requires an authenticated Peer. This is established using a signed cookie whose secret key is provisioned by the authentication provider:

- Incoming requests first pass through `assertTrustedAuthority` which verifies:
  - The `Host` is either a recognized loopback address, matches the bind IP, or matches an explicit trusted entry (`[packages/client/connection/README.md:41-47]()`).
  - The `Origin` header matches the `Host` authority when present (`[packages/client/connection/README.md:41-47]()`).
  - Requests with cross-site `sec-fetch-site` headers are refused (`[packages/client/connection/README.md:41-47]()`).
- Requests without a valid signed cookie return HTTP `401 Unauthorized` (`[packages/client/connection/README.md:41-47]()`).
- Requests failing trust checks return HTTP `403 Forbidden` (`[packages/client/connection/README.md:41-47]()`).

This trust boundary protects the API gateway against DNS rebinding and cross-site request forgery attacks.

#### Diagram: RPC Request & Trust Verification Flow

```mermaid
sequenceDiagram
    participant Client as "ClientRemote"
    participant WebServer as "WebServer"
    participant ApiTrust as "assertTrustedAuthority"
    participant HostConnection as "HostConnectionService"
    participant Cordis as "CordisService"
    participant Auth as "ConnectionAuthentication"

    Client->>WebServer: "HTTP POST /api/<endpoint>"
    WebServer->>ApiTrust: "assertTrustedAuthority(host, origin)"
    ApiTrust-->>WebServer: "trusted or reject (403)"
    alt trusted
      WebServer->>Auth: "authenticate request"
      Auth-->>WebServer: "PeerAdmission or reject (401)"
      WebServer->>HostConnection: "bridge request"
      HostConnection->>Cordis: "invoke registered @Remote method"
      Cordis-->>HostConnection: "return result"
      HostConnection-->>WebServer: "respond with RpcResult"
      WebServer-->>Client: "HTTP Response"
    else reject
      WebServer-->>Client: "HTTP 401 or 403"
    end
```

Sources: [packages/client/connection/src/api-request-trust.ts](), [packages/client/connection/src/authentication.ts](), [packages/client/connection/src/index.ts:136-146](), [packages/client/connection/README.md:41-47]()

---

## RPC Protocol Definition & Typert Gateway

The system uses Typert-generated invocation descriptors combined with Cordis services to implement typed RPC on both Host and Client sides.

- The **API Gateway Host service** (`TypertGatewayService`, `[packages/api/gateway/src/index.ts:199]()`) manages invocation dispatch:
  - Validates payloads against generated codecs and parameter lookup contexts (`[packages/api/gateway/README.md:27-30]()`).
  - Supports cancellation-aware methods with `AbortSignal` (`[packages/api/gateway/README.md:37]()`).
  - Implements unary calls and stream invocations over the WebSocket mux (`[packages/api/gateway/README.md:39-43]()`).
- The **Client Remote facade** (`ClientRemote`, `[packages/api/gateway/src/client/index.ts]()`) exposes typed namespaces accessible via generated proxies:
  - Manages multiplexed logical streams over WebSocket `/api/remote.mux` (`[packages/api/gateway/README.md:39-43]()`).
  - Provides streaming capabilities for reconnecting typed streams.

The RPC envelope includes:

- A unique RPC ID (`rpcId`) for correlation.
- Typed result or error payloads.
- Support for multipart MIME encoding with binary attachments encoded separately (`[packages/client/connection/README.md:32]()`).
- Strict client- and server-side validation schemas (`[packages/client/connection/src/index.ts:4]()`).

Sources: [packages/api/gateway/src/index.ts:199](), [packages/api/gateway/src/client/index.ts](), [packages/client/connection/README.md:32](), [packages/client/connection/src/index.ts:4]()

### RPC Transport Model

| Transport Mode         | Protocol     | Location                              | Description                                                        |
|-----------------------|--------------|-------------------------------------|--------------------------------------------------------------------|
| Unary JSON calls       | HTTP POST    | `/api/<endpoint>` routes             | JSON request/response with typed envelopes and binary attachments (`[packages/client/connection/README.md:32]`).|
| Streaming RPC          | WebSocket    | `/api/remote.mux` multiplexed stream | Logical streams multiplexed over a single WebSocket connection (`[packages/api/gateway/README.md:39]`). |
| In-process Carrier     | Direct call  | Within Node.js via `connection.rpc.open` | Bypasses WebSocket, uses direct iterable streams for flow control (`[packages/client/connection/README.md:34]`). |

Sources: [packages/client/connection/README.md:32-34](), [packages/api/gateway/README.md:39]()

#### Diagram: Client to Host RPC Bridges & Components

```mermaid
graph TD
    subgraph ClientSpace ["Client Space"]
        CRS[ClientRemote]
        RSM[RemoteStreamMuxClient]
        CC[ConnectionHandle]
    end

    subgraph HostSpace ["Host Space"]
        HCS[HostConnectionService]
        ART[assertTrustedAuthority]
        AUTH[ConnectionAuthentication]
    end

    CRS -->|"creates streams with"| RSM
    CC -->|"manages connection generation"| CRS
    HCS -->|"routes via"| ART
    HCS -->|"validates sessions with"| AUTH
```

Sources: [packages/api/gateway/src/index.ts:1-199](), [packages/api/gateway/src/client/index.ts]()

---

## Session Export Endpoint & Exact Fetch Routes

The proxy exposes exact Fetch routes for session export and other file-related REST endpoints besides the main RPC `/api` path (`[packages/client/connection/README.md:34]()`).

- The `HostConnectionService` registers exact HTTP verbs and paths with the Host web server (`[packages/client/connection/README.md:34]()`).
- Request bodies are either fully buffered or streamed, depending on route definitions (`[packages/client/connection/README.md:34]()`).
- Non-JSON payloads like session logs or file uploads are handled in specialized endpoints (`[packages/client/connection/README.md:34]()`).
- Request size limits ensure in-memory buffering is safe, with a default maximum request size of 300 MiB (configurable via `maxRequestBodyBytes`, `[packages/client/connection/README.md:80-81]()`).

Sources: [packages/client/connection/README.md:34](), [packages/client/connection/README.md:80-81]()

---

## Streaming & Event Multiplexing

Beyond unary RPC, real-time synchronization and eventing leverage streaming:

- The client opens a shared WebSocket `/api/remote.mux` owned by the API Gateway (`[packages/api/gateway/README.md:39-43]()`).
- Logical streams multiplex over this socket, identified by stream IDs.
- The Gateway hosts event streams (`$events`) that continuously publish Host-side Cordis events (`[packages/api/gateway/README.md:47-50]()`).
- The `RemoteStreamMuxClient` on Client side manages stream lifecycle, delivery, backpressure, and retries.
- Stream uplinks carry client-to-host input events; downlinks carry server responses or events (`[packages/api/gateway/README.md:43-46]()`).

### Connection Generations & Recovery

The Client-Connection controller tracks connection generations for resilience (`[packages/client/connection/README.md:56-65]()`):

- Registered generation sources report readiness with an initial `{ type: 'ready', clientId, host }` event (`[packages/client/connection/README.md:56-65]()`).
- Upon readiness, a new generation is published making that connection available (`[packages/client/connection/README.md:56-65]()`).
- In case of network failure or server disconnect, exponential backoff with jitter governs automatic reconnect retries (`[packages/client/connection/README.md:56-65]()`).
- A manual `ctx.connection.reconnect()` triggers restart and state reset (`[packages/client/connection/README.md:56-65]()`).
- Browser offline/online events toggle auto reconnect strategies (`[packages/client/connection/README.md:56-65]()`).

Sources: [packages/api/gateway/README.md:39-50](), [packages/client/connection/README.md:56-65]()

---

## Summary Table of Key Classes and Interfaces

| Name                    | Description                                                                                          | Location                                              |
|-------------------------|--------------------------------------------------------------------------------------------------|-------------------------------------------------------|
| `HostConnectionService` | Core host-side service managing HTTP API routing, RPC endpoints, and authentication enforcement. | `[packages/client/connection/src/rpc-host.ts]()`            |
| `ClientRemote`          | Client-side implementation exposing typed RPC facade and managing multiplexed streams.            | `[packages/api/gateway/src/client/index.ts]()`               |
| `TypertGatewayService`  | Host-side supervisor resolving descriptors, dispatching @Remote methods, validating calls.        | `[packages/api/gateway/src/index.ts]()`                      |
| `assertTrustedAuthority`| Function enforcing network-level browser request trust boundaries.                               | `[packages/client/connection/src/api-request-trust.ts]()`    |
| `ConnectionAuthentication`| Service class managing signed browser session cookies and authentication providers.           | `[packages/client/connection/src/authentication.ts]()`         |
| `bridge`                | HTTP bridge function routing `/api` requests to RPC handlers with exact Fetch routing logic.     | `[packages/client/connection/src/http-bridge.ts]()`          |
| `RpcId`                 | Type branding RPC request identifiers for correlation tracking.                                  | `[packages/client/connection/src/rpc.ts]()`                   |

Sources: [packages/client/connection/src/rpc-host.ts](), [packages/api/gateway/src/client/index.ts](), [packages/api/gateway/src/index.ts](), [packages/client/connection/src/api-request-trust.ts](), [packages/client/connection/src/authentication.ts](), [packages/client/connection/src/http-bridge.ts](), [packages/client/connection/src/rpc.ts]()

---

## Natural Language to Code Entity Space Diagrams

### Diagram 1: API Proxy Core Components and Relations

```mermaid
flowchart TB
    UI["BrowserUI"] -->|"calls"| CRS["ClientRemote"]
    CRS -->|"uses"| CC["ConnectionHandle"]
    CC -->|"opens streams"| RSM["RemoteStreamMuxClient"]
    CC --- HCS["HostConnectionService"]

    subgraph HostSide
      HCS --> ART["assertTrustedAuthority"]
      HCS --> AUTH["ConnectionAuthentication"]
      HCS --> RPCM["TypertGatewayService"]
      RPCM --> Cordis["CordisRemoteServices"]
    end

    subgraph ClientSide
      CRS --> RSM
      RSM -.-> CC
    end

    UI -.->|"Fetch / WebSocket"| HCS
```

Sources: [packages/client/connection/src/index.ts](), [packages/client/connection/README.md](), [packages/api/gateway/src/index.ts](), [packages/api/gateway/src/client/index.ts]()

### Diagram 2: Browser Request Trust and Authentication Layers

```mermaid
flowchart LR
    BrowserRequest["BrowserHTTPRequest"]
    BrowserRequest -->|"Host header + Origin"| ART["assertTrustedAuthority"]
    ART -->|"pass"| AUTH["ConnectionAuthentication"]
    AUTH -->|"valid"| HCS["HostConnectionService"]
    ART -->|"fail"| Reject403["HTTP403"]
    AUTH -->|"fail"| Reject401["HTTP401"]
    HCS --> RPC["TypertGatewayService"]
    RPC --> HostServices["CordisRemoteServices"]
```

Sources: [packages/client/connection/src/api-request-trust.ts](), [packages/client/connection/src/authentication.ts](), [packages/client/connection/src/rpc-host.ts]()

---

# Page: Typert: Type-Safe RPC Generation

# Typert: Type-Safe RPC Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/web/tests/client-plugin-live.e2e.ts](apps/web/tests/client-plugin-live.e2e.ts)
- [apps/web/tests/fixtures/plugins/fixture-live-client/client.js](apps/web/tests/fixtures/plugins/fixture-live-client/client.js)
- [apps/web/tests/scaffold.ts](apps/web/tests/scaffold.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/config-catalog.i18n.yaml](docs/config-catalog.i18n.yaml)
- [docs/config-catalog.md](docs/config-catalog.md)
- [docs/config-catalog.zh.md](docs/config-catalog.zh.md)
- [docs/event-producer-consumer.i18n.yaml](docs/event-producer-consumer.i18n.yaml)
- [docs/event-producer-consumer.md](docs/event-producer-consumer.md)
- [docs/event-producer-consumer.zh.md](docs/event-producer-consumer.zh.md)
- [docs/module-graph.i18n.yaml](docs/module-graph.i18n.yaml)
- [docs/module-graph.md](docs/module-graph.md)
- [docs/module-graph.zh.md](docs/module-graph.zh.md)
- [packages/client/ui-workspace/README.i18n.yaml](packages/client/ui-workspace/README.i18n.yaml)
- [packages/client/ui-workspace/README.md](packages/client/ui-workspace/README.md)
- [packages/client/ui-workspace/README.zh.md](packages/client/ui-workspace/README.zh.md)
- [packages/client/ui-workspace/src/client/contract/slots.ts](packages/client/ui-workspace/src/client/contract/slots.ts)
- [packages/client/ui-workspace/src/client/index.ts](packages/client/ui-workspace/src/client/index.ts)
- [packages/client/ui-workspace/src/client/locales.ts](packages/client/ui-workspace/src/client/locales.ts)
- [packages/client/ui-workspace/src/client/navigation.ts](packages/client/ui-workspace/src/client/navigation.ts)
- [packages/client/ui-workspace/src/client/rows/Rows.module.css](packages/client/ui-workspace/src/client/rows/Rows.module.css)
- [packages/client/ui-workspace/src/client/rows/Rows.tsx](packages/client/ui-workspace/src/client/rows/Rows.tsx)
- [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.module.css](packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.module.css)
- [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx](packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx)
- [packages/client/ui-workspace/src/client/session-actions/RowActionToast.tsx](packages/client/ui-workspace/src/client/session-actions/RowActionToast.tsx)
- [packages/client/ui-workspace/src/client/stores.ts](packages/client/ui-workspace/src/client/stores.ts)
- [packages/client/ui-workspace/src/client/tree.ts](packages/client/ui-workspace/src/client/tree.ts)
- [packages/client/ui-workspace/tests/apply.client.spec.ts](packages/client/ui-workspace/tests/apply.client.spec.ts)
- [packages/client/ui-workspace/tests/rename-assembly.client.spec.tsx](packages/client/ui-workspace/tests/rename-assembly.client.spec.tsx)
- [packages/client/ui-workspace/tests/rows.client.spec.tsx](packages/client/ui-workspace/tests/rows.client.spec.tsx)
- [packages/client/ui-workspace/tests/session-actions.client.spec.tsx](packages/client/ui-workspace/tests/session-actions.client.spec.tsx)
- [packages/client/ui-workspace/tests/tree.client.spec.ts](packages/client/ui-workspace/tests/tree.client.spec.ts)
- [packages/client/ui-workspace/tests/workspace-browser.client.spec.tsx](packages/client/ui-workspace/tests/workspace-browser.client.spec.tsx)
- [packages/client/ui-workspace/tests/workspaces-service.client.spec.ts](packages/client/ui-workspace/tests/workspaces-service.client.spec.ts)
- [packages/extensions/cordis-client-runner/src/client/api-catalog.ts](packages/extensions/cordis-client-runner/src/client/api-catalog.ts)
- [packages/extensions/cordis-client-runner/tests/api-catalog.client.spec.ts](packages/extensions/cordis-client-runner/tests/api-catalog.client.spec.ts)
- [packages/extensions/tool-cordis/src/api-catalog.ts](packages/extensions/tool-cordis/src/api-catalog.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/gen-cordis-catalog.ts](scripts/gen-cordis-catalog.ts)
- [scripts/type-equiv.manifest.json](scripts/type-equiv.manifest.json)
- [scripts/verify-package-readme-model-experience.ts](scripts/verify-package-readme-model-experience.ts)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.host.json](tsconfig.host.json)

</details>



Typert is the type-safe Remote Procedure Call (RPC) generation system within DeepSeek Harness (`dsh`) that enables seamless, type-safe interaction between the Node.js Host environment and the browser Client runtime. It automates the transformation of decorated Host service classes into remote callable contracts and client proxies, ensuring compile-time type safety without manual proxy boilerplate.

Sources: `[packages/typert/generator/src/analyzer.ts:1-82](), [packages/typert/protocol/src/index.ts:1-35]()`

---

## 5.2.1 Purpose and Scope

Typert bridges the API surface of Host Cordis services to the browser Client transparently and type-safely. Instead of importing Host code directly into the Client, Typert generates a set of platform-neutral contracts describing remote callable APIs with analyzed argument and return types.

This architectural separation guarantees:
- **Strong type safety** bridging Host implementations and Client usage.
- **Simplified client code** with zero runtime dependency on upstream Host source files.
- **Automatic synchronization** of service API surfaces and underlying transport contracts.

Sources: `[packages/typert/generator/src/analyzer.ts:1-44](), [packages/typert/protocol/src/index.ts:1-25]()`

---

## 5.2.2 Decorators for Host Service Annotation: `@Remote` and `@RemoteScope`

Typert leverages the Cordis plugin system and TypeScript decorators to mark Host-side service classes and methods as remotely accessible.

### `@Remote`

- Applied at the **method** level of a service class.
- Marks that the Host method is accessible over the RPC gateway.
- Supports unary and streaming RPC calls (using `Iterable`, `AsyncIterable`, or `RemoteStream<Out, In>` return types via `RemoteMethodOptions`).
- Attaches metadata including unique method identifiers, parameter types, codec validation schemas, and optional resource readers.

### `@RemoteScope`

- Applied at the **class** or **method** level.
- Specifies a named contextual resolution scope for the receiver service.
- Used to resolve execution identities via context adapters before accessing the service instance and invoking the targeted method.

These decorators provide the static metadata that `WorkspaceAnalyzer` (`[packages/typert/generator/src/analyzer.ts:67-93]`) discovers for RPC contract generation.

Sources: `[packages/typert/generator/src/analyzer.ts:67-93](), [packages/typert/protocol/src/index.ts:1-50]()`

---

## 5.2.3 `TypertRemoteService`: The Runtime Remote Service Host Facade

`TypertRemoteService` is a base class specialized for remote services in Typert. It standardizes the binding of service implementations, offering:

- Registration keys to identify implementations in Cordis contexts.
- Default namespaces for Remote method resolution.
- Support for alternative inheritance hierarchies via helper registrations (`bindTypertRemote`).
- Tight integration with gateway services to manage:
  - Parameter decoding (`method.input(options)` supporting normal and strict parsing).
  - Scoped container resolution.
  - Execution lifecycle and `AbortSignal` cancellation management.

This base class encapsulates conventions and runtime helpers to expose Cordis services as remotely callable endpoints.

Sources: `[packages/typert/protocol/src/index.ts:109-142]()`

---

## 5.2.4 Build Pipeline: Analysis and Emission of RPC Contracts

### Analyzer (`WorkspaceAnalyzer`)

`WorkspaceAnalyzer` (`[packages/typert/generator/src/analyzer.ts:67-93]`) scans the Host TypeScript program (`ts.Program`) for classes and methods decorated with `@Remote` and `@RemoteScope`. It constructs an in-memory graph of metadata objects that describe every remote callable method, including:

- Method identifiers and dispatch patterns.
- Parameter schemas, names, and mapping sources (normal vs. strict Zod codecs via `createTypertRemoteInfo`).
- Return types and streaming classifications (`mode: 'stream'`).
- Cancellation support modeling (`AbortSignal`).

### Emitter (`FaceModelEmitter` & `WorkspaceTypertGenerator`)

Using information from the analyzer, `FaceModelEmitter` (`[packages/typert/generator/src/emitter.ts:90-128]`) generates:

- Static TypeScript declaration files (`.d.ts`), describing the remote API contracts.
- Source maps (`.d.ts.map`) for debugging (`[packages/typert/generator/src/emitter.ts:43-48]`).
- Runtime JavaScript files (`.js`) for client proxies and server dispatch registration.

Additionally, build tools integrate this process to automatically emit artifacts at package roots (`lib/typert.host.js`, `lib/typert.host.d.ts`, and `lib/typert.remote-client.js`).

Sources: `[packages/typert/generator/src/analyzer.ts:67-93](), [packages/typert/generator/src/emitter.ts:33-48]()`

---

## 5.2.5 `api/remotes`: Generated Contracts and Runtime Metadata

The registry service (`TypertRegistry`) aggregates selected Host business packages that employ Typert and manages runtime contributions.

### Key RPC Descriptor Fields (`InvocationDescriptor`)

| Field        | Description                                                                                   |
|--------------|-----------------------------------------------------------------------------------------------|
| `id`         | Unique remote method identifier (`<package>#<namespace>/<method>`)                            |
| `service`    | Underlying Cordis service key or explicit namespace string                                    |
| `namespace`  | Logical grouping namespace for client dispatch routing                                       |
| `method`     | Remote method name on the target service                                                     |
| `invocation` | Invocation pattern indicating direct call or scoped context resolution                        |
| `parameters` | Array of parameter descriptors with names, wire keys, sources, and codec validation schemas |
| `cancellation` | Optional configuration for supporting `AbortSignal` propagation                            |
| `result`     | Result codec descriptor, including streaming flags and optional byte serialization            |

Sources: `[packages/typert/generator/README.md:46-58](), [packages/typert/registry/src/service.ts:11-35]()`

---

## Typert Architecture and Data Flow

Title: "Typert Build and Runtime Execution Pipeline"
```mermaid
graph TD
    HostEnvironment["Node.js Host Environment"]
    ServiceClass["TypertRemoteService subclass"]
    Decorators["@Remote and @RemoteScope decorators"]
    GatewayService["TypertGatewayService"]
    
    Decorators -->|"annotates"| ServiceClass
    ServiceClass -->|"registers with"| GatewayService

    BuildPipeline["Build Pipeline"]
    Analyzer["WorkspaceAnalyzer"]
    Emitter["FaceModelEmitter"]
    InvocationDescriptor["InvocationDescriptor metadata"]

    ServiceClass -->|"scanned by"| Analyzer
    Analyzer -->|"extracts"| InvocationDescriptor
    InvocationDescriptor -->|"emitted as JS or d.ts via"| Emitter

    ClientEnvironment["Browser Client Environment"]
    ClientRemote["ClientRemote"]
    ConnectionHandle["ctx.connection.rpc"]
    
    Emitter -->|"generates contracts for"| ClientRemote
    ClientRemote -->|"dispatches via"| ConnectionHandle

    ConnectionHandle -->|"RPC over API channel"| GatewayService
    GatewayService -->|"resolves and invokes"| ServiceClass
```

Sources: `[packages/typert/generator/src/analyzer.ts:67-93](), [packages/typert/generator/src/emitter.ts:33-48]()`

---

## Natural Language Space to Code Entity Space Bridges

Title: "Bridge: API Surface to Metadata Contracts"
```mermaid
graph TB
    subgraph NaturalLanguageSpace1["Natural Language Space"]
        NLService["Remote Service API"]
        NLMethod["Targeted Method Call"]
        NLProxy["Client Proxy Invocation"]
    end

    subgraph CodeEntitySpace1["Code Entity Space"]
        CService["TypertRemoteService subclasses in protocol"]
        CMethod["Methods annotated with @Remote or @RemoteScope"]
        CDescriptor["InvocationDescriptor in typert protocol"]
        CClient["ClientRemote methods on ctx.remote"]

        CService -->|"contains"| CMethod
        CMethod -->|"compiles to"| CDescriptor
        CDescriptor -->|"materializes as"| CClient
    end

    NLService --- CService
    NLMethod --- CMethod
    NLProxy --- CClient
```

Sources: `[packages/typert/generator/src/analyzer.ts:67-93](), [packages/typert/protocol/src/index.ts:36-142]()`

Title: "Bridge: Session Identity and Access Policy Resolution"
```mermaid
graph TB
    subgraph NaturalLanguageSpace2["Natural Language Space"]
        NLRequest["Incoming Remote Invocation"]
        NLResolver["Resource Resolver"]
        NLAccess["Access Control Check"]
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
        CResolve["resolveSessionResource function"]
        CBind["RemoteAccessBinding in api/remote-access"]
        CGate["TypertGatewayService"]

        CResolve -->|"supplies identity to"| CBind
        CBind -->|"validated by"| CGate
    end

    NLRequest --- CGate
    NLResolver --- CResolve
    NLAccess --- CBind
```

Sources: `[packages/typert/registry/src/service.ts:186-215]()`

---

## 5.2.6 End-to-End RPC Usage Example

### Host-Side Service Definition

```ts
class FixtureProbeService extends TypertRemoteService {
  constructor(ctx: Context) {
    super(ctx, 'fixtures')
  }

  @Remote('create')
  async create(agentId: string): Promise<string> {
    return 'probe-created'
  }
}
```

Here, `FixtureProbeService` extends `TypertRemoteService` with the service key `'fixtures'`. The `create` method is decorated with `@Remote`, exposing it as a callable remote method.

Sources: `[packages/typert/protocol/src/index.ts:109-142]()`

### Client-Side Invocation

```ts
const result = await ctx.remote['fixtures'].create('agent-123')
```

On the browser Client, the generated contract exposes the remote service on `ctx.remote['fixtures']`. Invoking `create` acts as a native asynchronous function call, carrying fully typed parameters and return values with transparent RPC communication to the Host gateway.

Sources: `[packages/typert/protocol/src/index.ts:1-50]()`

---

# Summary

Typert provides a robust architecture for generating type-safe, platform-neutral, and strongly typed RPC contracts that expose Host Cordis services to the browser Client without direct dependency. Its decorator-driven Host annotations, combined with `WorkspaceAnalyzer` (`[packages/typert/generator/src/analyzer.ts:67-93]`) and `FaceModelEmitter` (`[packages/typert/generator/src/emitter.ts:90-128]`), produce precise invocation metadata and client proxies. This system enhances developer experience by eliminating boilerplate and runtime errors, maintaining full type safety across the Host-Client boundary.

Sources: `[packages/typert/generator/src/analyzer.ts:67-93](), [packages/typert/generator/src/emitter.ts:90-128](), [packages/typert/generator/README.md:10-58]()`

---

# Page: Client Runtime & Session Management

# Client Runtime & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-07-23-client-plugin-loading-model.i18n.yaml](.agents/notes/implemented/architecture/2026-07-23-client-plugin-loading-model.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-07-23-client-plugin-loading-model.md](.agents/notes/implemented/architecture/2026-07-23-client-plugin-loading-model.md)
- [.agents/notes/implemented/architecture/2026-07-23-client-plugin-loading-model.zh.md](.agents/notes/implemented/architecture/2026-07-23-client-plugin-loading-model.zh.md)
- [.agents/notes/implemented/architecture/2026-08-25-session-observations-and-projection-owned-client-state.i18n.yaml](.agents/notes/implemented/architecture/2026-08-25-session-observations-and-projection-owned-client-state.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-25-session-observations-and-projection-owned-client-state.md](.agents/notes/implemented/architecture/2026-08-25-session-observations-and-projection-owned-client-state.md)
- [.agents/notes/implemented/architecture/2026-08-25-session-observations-and-projection-owned-client-state.zh.md](.agents/notes/implemented/architecture/2026-08-25-session-observations-and-projection-owned-client-state.zh.md)
- [.agents/notes/implemented/architecture/2026-10-19-client-plugin-package-assets.i18n.yaml](.agents/notes/implemented/architecture/2026-10-19-client-plugin-package-assets.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-10-19-client-plugin-package-assets.md](.agents/notes/implemented/architecture/2026-10-19-client-plugin-package-assets.md)
- [.agents/notes/implemented/architecture/2026-10-19-client-plugin-package-assets.zh.md](.agents/notes/implemented/architecture/2026-10-19-client-plugin-package-assets.zh.md)
- [docs/subsystems/client-modules.i18n.yaml](docs/subsystems/client-modules.i18n.yaml)
- [docs/subsystems/client-modules.md](docs/subsystems/client-modules.md)
- [docs/subsystems/client-modules.zh.md](docs/subsystems/client-modules.zh.md)
- [packages/api/gateway/package.json](packages/api/gateway/package.json)
- [packages/api/gateway/tsconfig.host.json](packages/api/gateway/tsconfig.host.json)
- [packages/api/session-controller/README.i18n.yaml](packages/api/session-controller/README.i18n.yaml)
- [packages/api/session-controller/README.md](packages/api/session-controller/README.md)
- [packages/api/session-controller/README.zh.md](packages/api/session-controller/README.zh.md)
- [packages/api/session-controller/package.json](packages/api/session-controller/package.json)
- [packages/api/session-controller/src/client/contract/session.ts](packages/api/session-controller/src/client/contract/session.ts)
- [packages/api/session-controller/src/client/contract/sessions.ts](packages/api/session-controller/src/client/contract/sessions.ts)
- [packages/api/session-controller/src/client/contract/snapshot.ts](packages/api/session-controller/src/client/contract/snapshot.ts)
- [packages/api/session-controller/src/client/index.ts](packages/api/session-controller/src/client/index.ts)
- [packages/api/session-controller/src/client/sessions/lineage.ts](packages/api/session-controller/src/client/sessions/lineage.ts)
- [packages/api/session-controller/src/client/sessions/manager.ts](packages/api/session-controller/src/client/sessions/manager.ts)
- [packages/api/session-controller/src/client/sessions/projection-store.ts](packages/api/session-controller/src/client/sessions/projection-store.ts)
- [packages/api/session-controller/src/client/sessions/service.ts](packages/api/session-controller/src/client/sessions/service.ts)
- [packages/api/session-controller/src/client/sessions/session.ts](packages/api/session-controller/src/client/sessions/session.ts)
- [packages/api/session-controller/src/commands.ts](packages/api/session-controller/src/commands.ts)
- [packages/api/session-controller/src/index.ts](packages/api/session-controller/src/index.ts)
- [packages/api/session-controller/src/types.ts](packages/api/session-controller/src/types.ts)
- [packages/api/session-controller/tests/client-apply.client.spec.ts](packages/api/session-controller/tests/client-apply.client.spec.ts)
- [packages/api/session-controller/tests/inbox-projection.client.spec.ts](packages/api/session-controller/tests/inbox-projection.client.spec.ts)
- [packages/api/session-controller/tests/manager.client.spec.ts](packages/api/session-controller/tests/manager.client.spec.ts)
- [packages/api/session-controller/tests/projection-store.client.spec.ts](packages/api/session-controller/tests/projection-store.client.spec.ts)
- [packages/api/session-controller/tests/session-pending-submissions.client.spec.ts](packages/api/session-controller/tests/session-pending-submissions.client.spec.ts)
- [packages/api/session-controller/tests/session.client.spec.ts](packages/api/session-controller/tests/session.client.spec.ts)
- [packages/api/session-controller/tests/sessions-service.client.spec.ts](packages/api/session-controller/tests/sessions-service.client.spec.ts)
- [packages/api/session-controller/tsconfig.host.json](packages/api/session-controller/tsconfig.host.json)
- [packages/client/connection/package.json](packages/client/connection/package.json)
- [packages/client/modules/README.i18n.yaml](packages/client/modules/README.i18n.yaml)
- [packages/client/modules/README.md](packages/client/modules/README.md)
- [packages/client/modules/README.zh.md](packages/client/modules/README.zh.md)
- [packages/client/modules/src/index.ts](packages/client/modules/src/index.ts)
- [packages/client/modules/tests/node-half.client.spec.ts](packages/client/modules/tests/node-half.client.spec.ts)
- [packages/client/modules/tests/package-assets.client.spec.ts](packages/client/modules/tests/package-assets.client.spec.ts)
- [packages/client/tsdown.client.ts](packages/client/tsdown.client.ts)
- [packages/experimental/webworker-runtime/tests/package-assets.spec.ts](packages/experimental/webworker-runtime/tests/package-assets.spec.ts)
- [packages/test-support/client-runtime/src/sessions.ts](packages/test-support/client-runtime/src/sessions.ts)
- [scripts/client-bundle-css.spec.ts](scripts/client-bundle-css.spec.ts)
- [scripts/client-bundle-purity.spec.ts](scripts/client-bundle-purity.spec.ts)

</details>



The purpose of this page is to detail the browser-side client runtime of DeepSeek Harness (`dsh`), covering conversation session orchestration (`SessionManager`, `Session`), workspace integration, multiplexed event stream dispatch, history paging, gap repair, and client-side dynamic module loading with Hot Module Replacement (HMR). Leveraging the Cordis dependency injection framework, it exposes services that isolate session data flow from UI composition, ensuring the React layer operates on consistent snapshot projections.

Sources: `packages/api/session-controller/README.md:1-14()`, `packages/client/modules/README.md:1-12()`, `packages/api/session-controller/src/client/sessions/manager.ts:89-140()`

---

## Overview & Service Architecture

The client runtime declares core services into the browser context, notably session and module registries. This architecture abstracts raw event streams and projections from UI components, providing reactive, consistent snapshots for consumption.

### Primary Runtime Services

| Service/Component           | Role/Responsibility                                                                                          | File & Lines                                              |
|----------------------------|-------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **SessionManager**          | Routes incoming host multiplexed frames to sessions, manages session instances and projections              | `packages/api/session-controller/src/client/sessions/manager.ts:89-140()` |
| **Session**                 | Represents one conversation session; manages in-memory event windows, history paging, and projection states| `packages/api/session-controller/src/client/sessions/session.ts:94-153()` |
| **ClientModuleSystem**      | Browser-side loader scanning host declarations for client module plugins and managing lazy CJS execution    | `packages/client/modules/README.md:10-43()`               |

These services compose a layered runtime separating concerns of session state, persistence projections, event folding, and dynamic client module loading.

Sources: `packages/api/session-controller/README.md:11-14()`, `packages/api/session-controller/src/client/sessions/manager.ts:89-140()`, `packages/client/modules/README.md:10-43()`

---

## Session Management, History Paging & Gap Repair

### Session Model

A `Session` models a conversation thread as an append-only event log. It maintains an in-memory sliding window of events streamed from Host, including history pagination state, pending submissions, and projection caches (`packages/api/session-controller/src/client/sessions/session.ts:94-153()`).

**Key Fields & Concepts (in `Session` class):**

- `baseSeq`: Lowest sequence offset for loaded events (`packages/api/session-controller/src/client/sessions/session.ts:106-106()`).
- `hasMore`: Indicator if backward paging is still possible (`packages/api/session-controller/src/client/sessions/session.ts:107-107()`).
- `openState`: Session open lifecycle state (`cold`, `loading`, `ready`, or `error`) (`packages/api/session-controller/src/client/sessions/session.ts:109-110()`).
- `pendingHistory`: Batched older pages awaiting incorporation (`packages/api/session-controller/src/client/sessions/session.ts:122-122()`).
- `assistantStream`: Handles incremental assistant message streaming (`packages/api/session-controller/src/client/sessions/session.ts:124-124()`).
- `pendingSubmissions`: Local synchronous echoes of user input prior to host confirmation (`packages/api/session-controller/src/client/sessions/session.ts:141-141()`).

These are modulated by paging options such as `PAGE_MESSAGES = 50` for normal pages and larger page sizes for jump paging (`JUMP_PAGE_MESSAGES = 200`) (`packages/api/session-controller/src/client/sessions/session.ts:51-62()`).

Sources: `packages/api/session-controller/src/client/sessions/session.ts:51-153()`

### Opening & Validation

Sessions open by either creating a new session or resuming an existing one through the `session.create` or `session.resume` commands. Before emitting updates from history pages or live event streams, the client journal applies precise envelope validation using browser-safe validators to ensure event integrity and consistency (`packages/api/session-controller/README.md:34-37()`).

Sources: `packages/api/session-controller/README.md:34-37()`

### History Paging

Two paging verbs support backward navigation:

- `loadOlder()`: Fetches a fixed-size older page of events aligned to turn boundaries (`packages/api/session-controller/src/client/sessions/session.ts:104-104()`).
- `loadThrough(seq)`: Iteratively fetches history pages until a target sequence number (cursor) is covered, supporting turn jump scrolling (`packages/api/session-controller/src/client/sessions/session.ts:106-108()`).

Paging maintains partial pages to splice live frames into consistent views and supports mid-history reconnection gap repair (`packages/api/session-controller/README.md:38-39()`).

Sources: `packages/api/session-controller/src/client/sessions/session.ts:104-108()`, `packages/api/session-controller/README.md:38-39()`

### Submission Echoes & Retirements

`session.beginSubmission` allows synchronous publishing of a local echo for user input before asynchronous serialization and dispatch, improving UI responsiveness. Echoes keep insertion order and map to eventual durable event settlements. Failed or abandoned submissions are promptly retired locally (`packages/api/session-controller/src/client/sessions/session.ts:127-149()` via `Session`).

Sources: `packages/api/session-controller/src/client/sessions/session.ts:127-149()`

---

## Host Stream Dispatch & Multiplexing

Sessions receive multiplexed event streams from the Host API gateway. The `SessionManager` is the core dispatcher (`packages/api/session-controller/src/client/sessions/manager.ts:89-140()`):

- Inspects incoming multiplexed frames and identifies the target `Session` instance (`packages/api/session-controller/src/client/sessions/manager.ts:89-115()`).
- Routes payload and event data to the corresponding `Session` instance or retains in cache if not active (`packages/api/session-controller/src/client/sessions/manager.ts:89-118()`).
- Manages connection lifecycles with automatic retries and event listener cleanup (`packages/api/session-controller/src/client/sessions/manager.ts:112-140()`).

Sources: `packages/api/session-controller/src/client/sessions/manager.ts:89-140()`

---

## Client Module Loading & Hot Module Replacement (HMR)

The client module system (`@deepseek-ai/dsh-client-modules`) takes host-side Cordis plugin loader declarations with attribute `dsh.client` and produces a browser-side boot graph (`packages/client/modules/README.md:10-43()`):

- Scans the host module loader entries for all client-enabled plugins (`packages/client/modules/README.md:10-14()`).
- Constructs a dependency-ordered graph of plugin chunks (`window.__DSH_BOOT__`) (`packages/client/modules/README.md:71-75()`).
- Provides endpoints under `/plugins` that serve revisioned single/multi-plugin JavaScript bundles with source maps (`packages/client/modules/README.md:37-43()`).
- Integrates incremental HMR by polling file baseline manifests for bundle hash changes and reloading affected row entries (`packages/client/modules/README.md:45-47()`).

Sources: `packages/client/modules/README.md:10-47()`

---

## Architecture & Code Entity Diagrams

### Diagram 1: Client Runtime Service Architecture

```mermaid
graph TD
    subgraph ClientRuntimeCodeSpace ["Client Runtime Code Entities"]
        SessionManager["SessionManager\npackages/api/session-controller/src/client/sessions/manager.ts"]
        Session["Session\npackages/api/session-controller/src/client/sessions/session.ts"]
        ClientModuleSystem["ClientModuleSystem\npackages/client/modules/src/index.ts"]
        ProjectionValueStore["ProjectionValueStore\npackages/api/session-controller/src/client/sessions/projection-store.ts"]
    end

    SessionManager -->|"dispatches events to"| Session
    Session -->|"reads/writes projections"| ProjectionValueStore
    ClientModuleSystem -->|"loads plugin bundles into"| SessionManager
```

Sources: `packages/api/session-controller/src/client/sessions/manager.ts:89-140()`, `packages/api/session-controller/src/client/sessions/session.ts:94-153()`, `packages/client/modules/src/index.ts:1-59()`

---

### Diagram 2: Stream Dispatch & Event Processing Pipeline

```mermaid
graph LR
    subgraph StreamProcessingSpace ["Server-to-Client Event Stream Handling"]
        HostStream["HostMuxStream\nMuxFrame"]
        SessionManager["SessionManager\npackages/api/session-controller/src/client/sessions/manager.ts"]
        Session["Session\npackages/api/session-controller/src/client/sessions/session.ts"]
        UI["ChatView / UI Components\nui-conversation"]
    end

    HostStream -->|"incoming frame with sessionId"| SessionManager
    SessionManager -->|"dispatches frame to session by ID"| Session
    Session -->|"snapshot state updates"| UI
```

Sources: `packages/api/session-controller/src/client/sessions/manager.ts:89-140()`, `packages/api/session-controller/src/client/sessions/session.ts:94-153()`

---

### Diagram 3: Client Module Loader & HMR Workflow

```mermaid
graph TD
    subgraph ClientModuleLoading ["Client Module System & HMR"]
        HostLoader["CordisPluginLoader\nmanifest declarations"]
        Scan["ModuleGraphScanner\npackages/client/modules/README.md"]
        BootGraph["window.__DSH_BOOT__\nboot graph entries"]
        BundleEndpoint["ComboBundleEndpoints\n/plugins"]
        Loader["ClientModuleSystem\nload and materialize"]
    end

    HostLoader --> Scan
    Scan --> BootGraph
    BootGraph --> BundleEndpoint
    BundleEndpoint --> Loader
```

Sources: `packages/client/modules/README.md:10-47()`

---

# Summary

The DeepSeek Harness client runtime composes a robust and modular system that:

- Manages session lifecycle as append-only, event-sourced logs with paging and gap repair (`packages/api/session-controller/src/client/sessions/session.ts:94-153()`).
- Routes multiplexed frames from the host to session instances efficiently (`packages/api/session-controller/src/client/sessions/manager.ts:89-140()`).
- Provides incremental client module loading with complex combo bundles and HMR (`packages/client/modules/README.md:10-47()`).

Sources: `packages/api/session-controller/src/client/sessions/session.ts:94-153()`, `packages/api/session-controller/src/client/sessions/manager.ts:89-140()`, `packages/client/modules/README.md:10-47()`

---

**End of Section 5.3: Client Runtime & Session Management**

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.i18n.yaml](.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.md](.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.md)
- [.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.zh.md](.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.zh.md)
- [apps/web/tests/chat-scroll-contract.e2e.ts](apps/web/tests/chat-scroll-contract.e2e.ts)
- [apps/web/tests/turn-tail-actions.e2e.ts](apps/web/tests/turn-tail-actions.e2e.ts)
- [docs/subsystems/slots.i18n.yaml](docs/subsystems/slots.i18n.yaml)
- [docs/subsystems/slots.md](docs/subsystems/slots.md)
- [docs/subsystems/slots.zh.md](docs/subsystems/slots.zh.md)
- [packages/client/ui-chat/README.i18n.yaml](packages/client/ui-chat/README.i18n.yaml)
- [packages/client/ui-chat/README.md](packages/client/ui-chat/README.md)
- [packages/client/ui-chat/README.zh.md](packages/client/ui-chat/README.zh.md)
- [packages/client/ui-chat/package.json](packages/client/ui-chat/package.json)
- [packages/client/ui-chat/src/client/apply.ts](packages/client/ui-chat/src/client/apply.ts)
- [packages/client/ui-chat/src/client/chat/ChatGroupSeat.module.css](packages/client/ui-chat/src/client/chat/ChatGroupSeat.module.css)
- [packages/client/ui-chat/src/client/chat/ChatNodeSeat.tsx](packages/client/ui-chat/src/client/chat/ChatNodeSeat.tsx)
- [packages/client/ui-chat/src/client/chat/ChatView.module.css](packages/client/ui-chat/src/client/chat/ChatView.module.css)
- [packages/client/ui-chat/src/client/chat/ChatView.tsx](packages/client/ui-chat/src/client/chat/ChatView.tsx)
- [packages/client/ui-chat/src/client/chat/MessageItem.tsx](packages/client/ui-chat/src/client/chat/MessageItem.tsx)
- [packages/client/ui-chat/src/client/chat/TurnProcessNodeView.module.css](packages/client/ui-chat/src/client/chat/TurnProcessNodeView.module.css)
- [packages/client/ui-chat/src/client/chat/register-node-renderers.ts](packages/client/ui-chat/src/client/chat/register-node-renderers.ts)
- [packages/client/ui-chat/src/client/chat/use-chat-viewport.ts](packages/client/ui-chat/src/client/chat/use-chat-viewport.ts)
- [packages/client/ui-chat/src/client/contract/slots.ts](packages/client/ui-chat/src/client/contract/slots.ts)
- [packages/client/ui-chat/src/client/conversation-nodes/README.i18n.yaml](packages/client/ui-chat/src/client/conversation-nodes/README.i18n.yaml)
- [packages/client/ui-chat/src/client/conversation-nodes/README.md](packages/client/ui-chat/src/client/conversation-nodes/README.md)
- [packages/client/ui-chat/src/client/conversation-nodes/README.zh.md](packages/client/ui-chat/src/client/conversation-nodes/README.zh.md)
- [packages/client/ui-chat/src/client/index.ts](packages/client/ui-chat/src/client/index.ts)
- [packages/client/ui-chat/src/client/locale.ts](packages/client/ui-chat/src/client/locale.ts)
- [packages/client/ui-chat/tests/apply-inject.client.spec.tsx](packages/client/ui-chat/tests/apply-inject.client.spec.tsx)
- [packages/client/ui-chat/tests/chat-apply.client.spec.tsx](packages/client/ui-chat/tests/chat-apply.client.spec.tsx)
- [packages/client/ui-chat/tests/chat-view.client.spec.tsx](packages/client/ui-chat/tests/chat-view.client.spec.tsx)
- [packages/client/ui-chat/tests/chat-viewport.client.spec.ts](packages/client/ui-chat/tests/chat-viewport.client.spec.ts)
- [packages/client/ui-chat/tests/conversation-node-definitions.client.spec.ts](packages/client/ui-chat/tests/conversation-node-definitions.client.spec.ts)
- [packages/client/ui-chat/tests/turn-tail-spacing.client.spec.ts](packages/client/ui-chat/tests/turn-tail-spacing.client.spec.ts)
- [packages/client/ui-chat/tsconfig.json](packages/client/ui-chat/tsconfig.json)
- [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts](packages/extensions/cordis-client-runner/src/client/slot-catalog.ts)

</details>



The DeepSeek Harness (`dsh`) Web UI is a modular, plugin-based React application built on the **Cordis** framework. It provides an extensible environment for interacting with AI agents, managing code workspaces, and inspecting execution trajectories. The architecture emphasizes a strict separation between browser-side presentation logic and host-side execution, bridged by a type-safe RPC layer. Theme-facing colors and styles rely on `--dsw-*` design tokens [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:67-75]().

This page acts as a parent overview. For specific subsystem details, refer to the child pages:
- [Conversation UI & Chat View](#6.1) — The ui-conversation package: ConversationRoot skeleton, ChatView, slot-based extensibility, InputBar, streaming, steering, queue dock, and markdown rendering.
- [Workspace Browser & Sidebar](#6.2) — The ui-workspace package (WorkspaceBrowser, WorkspacePicker, session tree), ui-sidebar (SidebarRoot states), ui-layout (AppFrame columns), document preview, and directory pickers.
- [UI Primitives, Trajectory & Tool Views](#6.3) — Shared UI primitives (icons, markdown, code blocks, file-type icons), the theme/design tokens, the trajectory inspection ledger, deliverables/present cards, user questions, and tool-call rendering via ui-tool.
- [Settings, Agent Presets & Onboarding](#6.4) — The settings UI (models, account, general, plugins), agent preset authoring, plugin manager page, onboarding flow, model selection, plan mode control, and settings chrome.
- [Desktop App & Web Shell Packaging](#6.5) — The Electron desktop app (apps/desktop, desktop-host): host process management, project manager, packaging/signing/notarization targets and auto-updates; plus the apps/web Vite shell and boot graph.

---

## Plugin Architecture & Slot System

The Web UI is assembled from independent packages that contribute UI components via a slot-based plugin system. Browser-half packages register React components into named slots exposed by the Cordis client runtime using `ctx.slots.register()` and `ctx.slots.inject()` [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:67-75](). This mechanism enables flexible dynamic UI composition without hard dependencies or imports of implementation internals, preserving decoupling between packages.

Slots have a compile-time contract specifying the slot key name, cardinality (`single`, `list`, `keyed`, or `chain`), data scope (`root`, `session`, or `session-maybe`), exposed props, and owning component entry requirements. The slot catalog source is generated and forms the definitive contract between the shell and dynamic packages [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:1-75]().

### UI Slot Registration and Composition Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInterface["BrowserClientUIComposition"]
    end

    subgraph "CodeEntitySpace"
        SlotRegister["ctx.slots.register()"]
        SlotInject["ctx.slots.inject()"]
        ClientSlotApi["CLIENT_SLOT_API (slot-catalog.ts)"]
    end

    subgraph "UIImplementations"
        ChatView["ChatView (ChatView.tsx)"]
        InputBar["InputBar (ui-conversation)"]
        Primitives["FenceCodeBlock (ui-primitives)"]
    end

    UserInterface --> SlotRegister
    SlotRegister --> SlotInject
    SlotInject --> ClientSlotApi
    ClientSlotApi --> ChatView
    ClientSlotApi --> InputBar
    ChatView --> Primitives
```
Sources: [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:1-75](), [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:67-75]()

---

## Key UI Subdomains & Child Pages

### 1. Conversation UI & Chat View  
The `ui-conversation` package provides the core conversation skeleton (`ConversationRoot`), the `ChatView` component for rendering conversation nodes [packages/client/ui-chat/src/client/chat/ChatView.tsx:60-64](), the input bar with a Lexical editor, and integrates features like streaming assistant messages, steering commands, and queue docking. It uses a slot-based extensibility model to allow plugins to augment or replace UI pieces dynamically.  
For details, see [Conversation UI & Chat View](#6.1).

### 2. Workspace Browser & Sidebar  
The `ui-workspace` package handles browsing and selecting workspaces, rendering the session tree hierarchy, and managing directory pickers. It cooperates closely with the `ui-sidebar` package, which maintains sidebar states, and `ui-layout` which manages the overall app frame layout including column partitioning and document preview panes.  
For details, see [Workspace Browser & Sidebar](#6.2).

### 3. UI Primitives, Trajectory & Tool Views  
Shared UI primitives (`ui-primitives`) provide essential UI building blocks like icons, markdown renderers, syntax-highlighted code blocks, and file-type icons that all other UI packages consume. The `ui-tool` package renders tool-call details, deliverables, present cards, and user questions within the trajectory inspection ledger. These packages are designed to avoid importing the Cordis plugin runtime to remain lightweight and reusable.  
For details, see [UI Primitives, Trajectory & Tool Views](#6.3).

### 4. Settings, Agent Presets & Onboarding  
User configurability is handled by the `ui-settings` package family, which manages model and account settings, general preferences, and plugin toggles. It also includes the UI for authoring agent presets and the onboarding flow that new users see.  
For details, see [Settings, Agent Presets & Onboarding](#6.4).

### 5. Desktop App & Web Shell Packaging  
The desktop Electron app packages the Web UI with additional host capabilities like process and project management, packaging, signing, and auto-updates through `apps/desktop` and `desktop-host`. The Web shell is built with Vite under `apps/web`, which provides the runtime boot graph and client entrypoints.  
For details, see [Desktop App & Web Shell Packaging](#6.5).

Sources: [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:67-75](), [packages/client/ui-chat/src/client/chat/ChatView.tsx:60-64]()

---

## Component & Data Flow Mapping

The Web UI consumes session controller events and related backend services exposed over a type-safe RPC API proxy. These feeds are projected via observable snapshot stores and selector hooks into React components that render the UI state and respond to interactions [packages/client/ui-chat/src/client/chat/ChatView.tsx:60-70]().

The `ChatView` component maps conversation view snapshot data into keyed React node renderer seats and integrates features like turn navigation, running status indicators, and client-side link handlers [packages/client/ui-chat/src/client/chat/ChatView.tsx:60-75]().

### Web UI Component and Data Flow Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SessionEventSpace["SessionEventStream"]
    end

    subgraph "CodeEntitySpace"
        ChatViewComp["ChatView (ChatView.tsx)"]
        ChatNodeSeatComp["ChatNodeSeat (ChatNodeSeat.tsx)"]
        MarkdownDelegate["MarkdownDelegateProvider (ChatView.tsx)"]
        UiPrims["ui-primitives (FenceCodeBlock)"]
    end

    SessionEventSpace --> ChatViewComp
    ChatViewComp --> ChatNodeSeatComp
    ChatNodeSeatComp --> MarkdownDelegate
    MarkdownDelegate --> UiPrims
```
Sources: [packages/client/ui-chat/src/client/chat/ChatView.tsx:60-75](), [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:67-75]()

---

## Summary

The DeepSeek Harness Web UI embraces plugin-driven composition via a robust slot architecture defined by compile-time contracts. It divides concerns cleanly across conversation, workspace management, basic UI primitives, settings, and desktop app packaging. Observables and selector hooks tightly couple backend session state streams to React renderers, ensuring scalable, maintainable UI logic. This parent page orients new contributors to the broad design and provides links to detailed documentation of each core UI sub-area.

Sources: [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:1-75](), [packages/client/ui-chat/src/client/chat/ChatView.tsx:60-64]()

---

## Child Pages

- [Conversation UI & Chat View](#6.1) — The ui-conversation package: ConversationRoot skeleton, ChatView, slot-based extensibility, InputBar, streaming, steering, queue dock, and markdown rendering.
- [Workspace Browser & Sidebar](#6.2) — The ui-workspace package (WorkspaceBrowser, WorkspacePicker, session tree), ui-sidebar (SidebarRoot states), ui-layout (AppFrame columns), document preview, and directory pickers.
- [UI Primitives, Trajectory & Tool Views](#6.3) — Shared UI primitives (icons, markdown, code blocks, file-type icons), the theme/design tokens, the trajectory inspection ledger, deliverables/present cards, user questions, and tool-call rendering via ui-tool.
- [Settings, Agent Presets & Onboarding](#6.4) — The settings UI (models, account, general, plugins), agent preset authoring, plugin manager page, onboarding flow, model selection, plan mode control, and settings chrome.
- [Desktop App & Web Shell Packaging](#6.5) — The Electron desktop app (apps/desktop, desktop-host): host process management, project manager, packaging/signing/notarization targets and auto-updates; plus the apps/web Vite shell and boot graph.

---

# Page: Conversation UI & Chat View

# Conversation UI & Chat View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.i18n.yaml](.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.md](.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.md)
- [.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.zh.md](.agents/notes/implemented/architecture/2026-10-16-steering-batch-start-in-definition-state.zh.md)
- [apps/web/stress-tests/reasoning-chunks.stress.ts](apps/web/stress-tests/reasoning-chunks.stress.ts)
- [apps/web/tests/chat-scroll-contract.e2e.ts](apps/web/tests/chat-scroll-contract.e2e.ts)
- [apps/web/tests/expected/goal-bar/active.expected.md](apps/web/tests/expected/goal-bar/active.expected.md)
- [apps/web/tests/expected/goal-bar/blocked.expected.md](apps/web/tests/expected/goal-bar/blocked.expected.md)
- [apps/web/tests/expected/goal-bar/inactive.expected.md](apps/web/tests/expected/goal-bar/inactive.expected.md)
- [apps/web/tests/feedback-release.e2e.ts](apps/web/tests/feedback-release.e2e.ts)
- [apps/web/tests/github-ready-review.e2e.ts](apps/web/tests/github-ready-review.e2e.ts)
- [apps/web/tests/goal-bar.e2e.ts](apps/web/tests/goal-bar.e2e.ts)
- [apps/web/tests/goal-bar.overlay.yml](apps/web/tests/goal-bar.overlay.yml)
- [apps/web/tests/queue-actions.e2e.ts](apps/web/tests/queue-actions.e2e.ts)
- [apps/web/tests/queue-image.e2e.ts](apps/web/tests/queue-image.e2e.ts)
- [apps/web/tests/turn-tail-actions.e2e.ts](apps/web/tests/turn-tail-actions.e2e.ts)
- [apps/web/tests/workspace-management.e2e.ts](apps/web/tests/workspace-management.e2e.ts)
- [docs/subsystems/slots.i18n.yaml](docs/subsystems/slots.i18n.yaml)
- [docs/subsystems/slots.md](docs/subsystems/slots.md)
- [docs/subsystems/slots.zh.md](docs/subsystems/slots.zh.md)
- [packages/client/ui-chat/README.i18n.yaml](packages/client/ui-chat/README.i18n.yaml)
- [packages/client/ui-chat/README.md](packages/client/ui-chat/README.md)
- [packages/client/ui-chat/README.zh.md](packages/client/ui-chat/README.zh.md)
- [packages/client/ui-chat/package.json](packages/client/ui-chat/package.json)
- [packages/client/ui-chat/src/client/apply.ts](packages/client/ui-chat/src/client/apply.ts)
- [packages/client/ui-chat/src/client/chat/ChatGroupSeat.module.css](packages/client/ui-chat/src/client/chat/ChatGroupSeat.module.css)
- [packages/client/ui-chat/src/client/chat/ChatNodeSeat.tsx](packages/client/ui-chat/src/client/chat/ChatNodeSeat.tsx)
- [packages/client/ui-chat/src/client/chat/ChatView.module.css](packages/client/ui-chat/src/client/chat/ChatView.module.css)
- [packages/client/ui-chat/src/client/chat/ChatView.tsx](packages/client/ui-chat/src/client/chat/ChatView.tsx)
- [packages/client/ui-chat/src/client/chat/MessageItem.tsx](packages/client/ui-chat/src/client/chat/MessageItem.tsx)
- [packages/client/ui-chat/src/client/chat/TurnProcessNodeView.module.css](packages/client/ui-chat/src/client/chat/TurnProcessNodeView.module.css)
- [packages/client/ui-chat/src/client/chat/register-node-renderers.ts](packages/client/ui-chat/src/client/chat/register-node-renderers.ts)
- [packages/client/ui-chat/src/client/chat/use-chat-viewport.ts](packages/client/ui-chat/src/client/chat/use-chat-viewport.ts)
- [packages/client/ui-chat/src/client/contract/slots.ts](packages/client/ui-chat/src/client/contract/slots.ts)
- [packages/client/ui-chat/src/client/conversation-nodes/README.i18n.yaml](packages/client/ui-chat/src/client/conversation-nodes/README.i18n.yaml)
- [packages/client/ui-chat/src/client/conversation-nodes/README.md](packages/client/ui-chat/src/client/conversation-nodes/README.md)
- [packages/client/ui-chat/src/client/conversation-nodes/README.zh.md](packages/client/ui-chat/src/client/conversation-nodes/README.zh.md)
- [packages/client/ui-chat/src/client/index.ts](packages/client/ui-chat/src/client/index.ts)
- [packages/client/ui-chat/src/client/locale.ts](packages/client/ui-chat/src/client/locale.ts)
- [packages/client/ui-chat/tests/apply-inject.client.spec.tsx](packages/client/ui-chat/tests/apply-inject.client.spec.tsx)
- [packages/client/ui-chat/tests/chat-apply.client.spec.tsx](packages/client/ui-chat/tests/chat-apply.client.spec.tsx)
- [packages/client/ui-chat/tests/chat-view.client.spec.tsx](packages/client/ui-chat/tests/chat-view.client.spec.tsx)
- [packages/client/ui-chat/tests/chat-viewport.client.spec.ts](packages/client/ui-chat/tests/chat-viewport.client.spec.ts)
- [packages/client/ui-chat/tests/conversation-node-definitions.client.spec.ts](packages/client/ui-chat/tests/conversation-node-definitions.client.spec.ts)
- [packages/client/ui-chat/tests/turn-tail-spacing.client.spec.ts](packages/client/ui-chat/tests/turn-tail-spacing.client.spec.ts)
- [packages/client/ui-chat/tsconfig.json](packages/client/ui-chat/tsconfig.json)
- [packages/client/ui-commands/tests/browser-plugin.client.spec.ts](packages/client/ui-commands/tests/browser-plugin.client.spec.ts)
- [packages/client/ui-conversation/README.i18n.yaml](packages/client/ui-conversation/README.i18n.yaml)
- [packages/client/ui-conversation/README.md](packages/client/ui-conversation/README.md)
- [packages/client/ui-conversation/README.zh.md](packages/client/ui-conversation/README.zh.md)
- [packages/client/ui-conversation/src/client/apply.ts](packages/client/ui-conversation/src/client/apply.ts)
- [packages/client/ui-conversation/src/client/contract/input.ts](packages/client/ui-conversation/src/client/contract/input.ts)
- [packages/client/ui-conversation/src/client/contract/slots.ts](packages/client/ui-conversation/src/client/contract/slots.ts)
- [packages/client/ui-conversation/src/client/index.ts](packages/client/ui-conversation/src/client/index.ts)
- [packages/client/ui-conversation/src/client/input/facade.ts](packages/client/ui-conversation/src/client/input/facade.ts)
- [packages/client/ui-conversation/src/client/input/hub.ts](packages/client/ui-conversation/src/client/input/hub.ts)
- [packages/client/ui-conversation/src/client/queue/QueueDock.module.css](packages/client/ui-conversation/src/client/queue/QueueDock.module.css)
- [packages/client/ui-conversation/src/client/queue/QueueDock.tsx](packages/client/ui-conversation/src/client/queue/QueueDock.tsx)
- [packages/client/ui-conversation/src/client/skeleton/ConversationRoot.module.css](packages/client/ui-conversation/src/client/skeleton/ConversationRoot.module.css)
- [packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx](packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx)
- [packages/client/ui-conversation/src/client/skeleton/ConversationSession.tsx](packages/client/ui-conversation/src/client/skeleton/ConversationSession.tsx)
- [packages/client/ui-conversation/src/client/skeleton/InputBar.module.css](packages/client/ui-conversation/src/client/skeleton/InputBar.module.css)
- [packages/client/ui-conversation/src/client/skeleton/InputBar.tsx](packages/client/ui-conversation/src/client/skeleton/InputBar.tsx)
- [packages/client/ui-conversation/src/client/skeleton/TodoPanel.module.css](packages/client/ui-conversation/src/client/skeleton/TodoPanel.module.css)
- [packages/client/ui-conversation/src/client/skeleton/TodoPanel.tsx](packages/client/ui-conversation/src/client/skeleton/TodoPanel.tsx)
- [packages/client/ui-conversation/tests/apply-inject.client.spec.tsx](packages/client/ui-conversation/tests/apply-inject.client.spec.tsx)
- [packages/client/ui-conversation/tests/input-bar.client.spec.tsx](packages/client/ui-conversation/tests/input-bar.client.spec.tsx)
- [packages/client/ui-conversation/tests/input-matrix.client.spec.tsx](packages/client/ui-conversation/tests/input-matrix.client.spec.tsx)
- [packages/client/ui-conversation/tests/input-scenarios.client.spec.tsx](packages/client/ui-conversation/tests/input-scenarios.client.spec.tsx)
- [packages/client/ui-conversation/tests/queue-dock.client.spec.tsx](packages/client/ui-conversation/tests/queue-dock.client.spec.tsx)
- [packages/client/ui-conversation/tests/skeleton.client.spec.tsx](packages/client/ui-conversation/tests/skeleton.client.spec.tsx)
- [packages/client/ui-goal/README.i18n.yaml](packages/client/ui-goal/README.i18n.yaml)
- [packages/client/ui-goal/README.md](packages/client/ui-goal/README.md)
- [packages/client/ui-goal/README.zh.md](packages/client/ui-goal/README.zh.md)
- [packages/client/ui-goal/src/client/GoalBar.module.css](packages/client/ui-goal/src/client/GoalBar.module.css)
- [packages/client/ui-goal/src/client/GoalBar.tsx](packages/client/ui-goal/src/client/GoalBar.tsx)
- [packages/client/ui-goal/src/client/index.ts](packages/client/ui-goal/src/client/index.ts)
- [packages/client/ui-goal/src/client/locales.ts](packages/client/ui-goal/src/client/locales.ts)
- [packages/client/ui-goal/src/client/slots.ts](packages/client/ui-goal/src/client/slots.ts)
- [packages/client/ui-goal/tests/browser-plugin.client.spec.tsx](packages/client/ui-goal/tests/browser-plugin.client.spec.tsx)
- [packages/client/ui-goal/tests/goalbar.client.spec.tsx](packages/client/ui-goal/tests/goalbar.client.spec.tsx)
- [packages/extensions/cordis-client-runner/src/client/slot-catalog.ts](packages/extensions/cordis-client-runner/src/client/slot-catalog.ts)
- [snapshots/web/queue-actions/goal-stop.expected.md](snapshots/web/queue-actions/goal-stop.expected.md)
- [vitest.web-stress.config.ts](vitest.web-stress.config.ts)

</details>



The purpose and scope of this leaf page is to provide a full technical detail of the `ui-conversation` package and the related `ui-chat` package, which together implement the conversation UI experience of DeepSeek Harness (`dsh`). This includes target-neutral conversation assembly, the `ConversationRoot` layout skeleton, slot-based extensibility architecture, the main `InputBar` with its internal Lexical editor and attachment handling, streaming delta reconciliation, steering input management, queue dock integration, and markdown rendering within the chat transcript.

Sources:
- `packages/client/ui-conversation/README.md:12-15`()
- `packages/client/ui-chat/README.md:11-14`()

---

## Conversation Skeleton & Root

The `ConversationRoot` component (`packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx`) forms the core layout shell of the interface. It manages presentation phases such as empty hero states and active conversation sessions, orchestrating transitions between session lifecycle states and active conversation targets.

### Implementation Details

- The presentation phase is computed using session lifecycle data and the active conversation target `[packages/client/ui-conversation/README.md:39](), [packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx:1-13]`.
- The content width of the conversation transcript and composer is controlled via CSS custom properties supporting dynamic scaling and user drag adjustments `[packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx:13]()`.
- When no active session exists, the root renders an inert editor and a workspace picker component (via the hero state) to prompt workspace selection `[packages/client/ui-conversation/README.md:41](), [packages/client/ui-conversation/src/client/skeleton/ConversationRoot.module.css:31-40]()`.
- The `ConversationRoot` layout nests a header (`ConversationSessionHeader`), body (`ConversationSession`), a flexible view area for conversation views, and a composer seat supporting a slot chain for input bar extensibility `[packages/client/ui-conversation/src/client/skeleton/ConversationRoot.module.css:193-246]()`.

### Component Hierarchy Diagram

```mermaid
graph TD
  CR["ConversationRoot (packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx)"] --> Header["ConversationSessionHeader (packages/client/ui-conversation/src/client/skeleton/ConversationSession.tsx)"]
  CR --> Body["ConversationSession (packages/client/ui-conversation/src/client/skeleton/ConversationSession.tsx)"]
  Body --> ViewArea["ViewArea (.viewArea CSS)"]
  ViewArea --> SlotView["Slot: conversation.view (slot list)"]
  Body --> ComposerSeat["Composer Seat (.composerSeat CSS)"]
  ComposerSeat --> ComposerChain["Slot: conversation.composer (chain slot)"]
  ComposerChain --> InputBar["InputBar (packages/client/ui-conversation/src/client/skeleton/InputBar.tsx)"]
  ComposerSeat --> InputDock["Slot: conversation.input.dock (list slot)"]
  InputDock --> QueueDock["QueueDock (packages/client/ui-conversation/src/client/queue/QueueDock.tsx)"]
```

Sources:
- `packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx:1-70`()
- `packages/client/ui-conversation/src/client/skeleton/ConversationRoot.module.css:1-35`()
- `packages/client/ui-conversation/README.md:39-41`()
- `packages/client/ui-conversation/src/client/contract/slots.ts:118-152`()

---

## Conversation Assembly & Streaming

The `UiConversation` service provides the foundation for target-neutral conversation assembly from incoming session event streams.

### Key Concepts and Features

- The service consumes a feed of `SessionEventLikeEntry` objects from the Session Controller and incrementally assembles a coherent, session-wide state of conversation targets without UI assumptions `[packages/client/ui-conversation/README.md:28-35]()`.
- `UiConversation.events` is the single registry for event Definitions—these decode and match events into context for targets `[packages/client/ui-conversation/README.md:31]()`.
- `UiConversation.views` registers target snapshot builders that materialize target-specific views from the core context state `[packages/client/ui-conversation/README.md:31]()`.
- Incremental assembly handles live appends, historical prepends, and settlement of transient assistant deltas, rebuilding contexts as necessary `[packages/client/ui-conversation/README.md:35]()`.
- An image URL cache bound to the session supplies durable, session-authorized URLs for message attachments with automatic revocation upon session binding disposal `[packages/client/ui-conversation/README.md:14]()`.

Sources:
- `packages/client/ui-conversation/README.md:28-35`()
- `packages/client/ui-conversation/src/client/apply.ts:135-142`()

---

## Composer & Input System

The conversation input system is built around a slot chain allowing temporary capability takeover (e.g., approval UI). The default input area is the `InputBar` backed by the Lexical editor runtime.

### InputBar - Default Composer

- The `InputBar` component (`packages/client/ui-conversation/src/client/skeleton/InputBar.tsx`) is the default `conversation.composer.bar` slot entry `[packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:1-14]()`.
- It receives machine state through the standard hook interface `useInput` plus `inputActions` `[packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:46-54]()`.
- The underlying text surface uses the `DraftEditor` component which attaches to a Lexical editor instance supporting decorator portals and rich editor commands `[packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:32-36]()`.
- It handles file and image attachments, asynchronous image dimension probing, upload lifecycle state tracking, and recovery from failures `[packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:76-130]()`.

### Composer Takeover Mechanism

```mermaid
sequenceDiagram
  participant BusinessPackage as "Business Package"
  participant SlotsService as "Slots Service"
  participant ConversationShell as "Conversation Shell"

  BusinessPackage->>SlotsService: "register(options, Component)"
  Note over BusinessPackage, SlotsService: "Activation condition met"
  ConversationShell->>SlotsService: "select top-priority composer entry"
  SlotsService-->>ConversationShell: "isolate matched Business Component"
  ConversationShell->>ConversationShell: "render takeover UI (approval/question prompt)"
  BusinessPackage->>SlotsService: "dispose() upon completion"
  ConversationShell->>ConversationShell: "restore default InputBar composer"
```

Sources:
- `packages/client/ui-conversation/README.md:41-80`()
- `packages/client/ui-conversation/src/client/contract/slots.ts:68-76`()
- `packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:1-130`()

---

## Extensibility via Slots

The `ui-conversation` package employs slot-based UI extensibility with SlotMap declarations that allow plugins or packages to register composable UI fragments.

### Key Slot Declarations

| Slot Name | Kind | Scope | Description |
|---|---|---|---|
| `main.conversation` | single | session-maybe | Root shell container for the conversation UI `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |
| `conversation.session` | single | session | Strict per-Session conversation body component `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |
| `conversation.header` | single | session-maybe | Resident navigation header container `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |
| `conversation.view` | list | session | Registered conversation views/tabs (e.g., chat) `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |
| `conversation.composer` | chain | session | Composer input chain slot for multiple composer UIs `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |
| `conversation.composer.bar` | single | session | The default composer input bar (`InputBar` component) `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |
| `conversation.input.dock` | list | session | Panels docked beneath the input bar (`QueueDock`) `[packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125]()` |

Sources:
- `packages/client/ui-conversation/src/client/contract/slots.ts:128-152`()
- `packages/extensions/cordis-client-runner/src/client/slot-catalog.ts:81-125`()

---

## Chat View & Markdown Rendering

The `ui-chat` package specializes in rendering the conversation transcript as a chat interface, registering a primary chat view under the `conversation.view` slot.

### Features

- The `ChatView` component (`packages/client/ui-chat/src/client/chat/ChatView.tsx`) renders conversation nodes with histories, image previews, and action handlers `[packages/client/ui-chat/README.md:11-14]()`.
- Supports streaming updates, folding of turn processes, and token usage statistics `[packages/client/ui-chat/README.md:13-28]()`.
- Integrates with markdown delegates to provide file and HTTP(S) link navigation within messages, sidebar previews, and attachment lightboxes `[packages/client/ui-chat/README.md:38-48]()`.
- Implements scroll ownership rules to preserve user reading position and support bottom-following scroll modes `[packages/client/ui-chat/README.md:13]()`.

Sources:
- `packages/client/ui-chat/src/client/chat/ChatView.tsx:1-40`()
- `packages/client/ui-chat/README.md:11-63`()

---

## Natural Language to Code Entity Mappings

### Diagram 1: Architectural Components
```mermaid
graph TD
  NL_ConvAssembly["Natural Language: Conversation Assembly"] --> UiConversation["UiConversation (packages/client/ui-conversation/src/client/conversation/assembly.ts)"]
  NL_InputBar["Natural Language: Default Input Composer / InputBar"] --> InputBarComp["InputBar (packages/client/ui-conversation/src/client/skeleton/InputBar.tsx)"]
  NL_Root["Natural Language: Conversation Layout Shell (ConversationRoot)"] --> ConversationRootComp["ConversationRoot (packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx)"]
  NL_Slots["Natural Language: Slot Declarations (SlotMap)"] --> SlotDeclarations["slots (packages/client/ui-conversation/src/client/contract/slots.ts)"]
  NL_ChatView["Natural Language: Chat Transcript View (ChatView)"] --> ChatViewComp["ChatView (packages/client/ui-chat/src/client/chat/ChatView.tsx)"]
```

### Diagram 2: Input and Execution Pipeline
```mermaid
graph TD
  NL_DraftEditor["Natural Language: Lexical Draft Editor Runtime"] --> DraftEditorComp["DraftEditor (packages/client/ui-conversation/src/client/input/editor/DraftEditor.tsx)"]
  NL_SubmissionPolicy["Natural Language: Submission Policy & Enter Behavior"] --> SubmissionPolicyComp["ComposerSubmissionPolicy (packages/client/ui-conversation/src/client/input/submission-policy.ts)"]
  NL_QueueDock["Natural Language: Queue Dock & Submission Queue"] --> QueueDockComp["QueueDock (packages/client/ui-conversation/src/client/queue/QueueDock.tsx)"]
```

Sources:
- `packages/client/ui-conversation/README.md:12-34`()
- `packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx:10-13`()
- `packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:40-50`()
- `packages/client/ui-conversation/src/client/contract/slots.ts:118-135`()
- `packages/client/ui-chat/src/client/chat/ChatView.tsx:1-20`()

---

## Conversation UI Data Flow & Composition

```mermaid
flowchart TD
  subgraph SessionController["Session Controller Stream"]
    SC["SessionEventLikeEntry Streams"]
  end

  SC -->|feeds| UiConvBinding["UiConversation.binding(sessionId)"]
  UiConvBinding -->|assembles| ConversationSnapshot["ConversationSnapshot (target-neutral)"]
  ConversationSnapshot --> ChatView["ChatView (conversation.view slot)"]

  UiConvBinding --> InputHub["InputHub (manages input state & actions)"]
  InputHub --> InputBar["InputBar (conversation.composer.bar slot)"]

  ConversationRoot["ConversationRoot Layout Shell"] --> ConversationSnapshot
  ConversationRoot --> InputBar
  ConversationRoot --> SlotRenderer["Slot Renderer: conversation.view, conversation.composer, input.dock"]
  SlotRenderer --> ChatView
  SlotRenderer --> QueueDock["QueueDock (packages/client/ui-conversation/src/client/skeleton/QueueDock.tsx)"]
```

Sources:
- `packages/client/ui-conversation/README.md:12-32`()
- `packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx:1-47`()
- `packages/client/ui-conversation/src/client/skeleton/InputBar.tsx:40-90`()
- `packages/client/ui-conversation/src/client/contract/slots.ts:118-160`()
- `packages/client/ui-chat/src/client/chat/ChatView.tsx:1-20`()

---

# Summary

The `ui-conversation` package implements a target-neutral conversation assembly and shell framework, exposing flexible slot-based extensibility and robust input state management. The `ConversationRoot` component provides the structural skeleton for conversation presentation and user interaction. The `InputBar` leverages a Lexical-based rich text editor with attachment management and submission policies.

The `ui-chat` package builds upon this foundation to provide a feature-complete conversation transcript view including streaming message updates, tool-call rendering, markdown navigation, process folding, and token usage display.

Sources:
- `packages/client/ui-conversation/README.md:12-15`()
- `packages/client/ui-chat/README.md:11-14`()

---

# References

- `packages/client/ui-conversation/README.md`()
- `packages/client/ui-conversation/src/client/skeleton/ConversationRoot.tsx`()
- `packages/client/ui-conversation/src/client/skeleton/InputBar.tsx`()
- `packages/client/ui-conversation/src/client/contract/slots.ts`()
- `packages/client/ui-conversation/src/client/apply.ts`()
- `packages/client/ui-chat/src/client/chat/ChatView.tsx`()
- `packages/client/ui-chat/README.md`()
- `packages/extensions/cordis-client-runner/src/client/slot-catalog.ts`()

---

# Page: Workspace Browser & Sidebar

# Workspace Browser & Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/feature/2026-09-16-browser-excel-preview.i18n.yaml](.agents/notes/implemented/feature/2026-09-16-browser-excel-preview.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-16-browser-excel-preview.md](.agents/notes/implemented/feature/2026-09-16-browser-excel-preview.md)
- [.agents/notes/implemented/feature/2026-09-16-browser-excel-preview.zh.md](.agents/notes/implemented/feature/2026-09-16-browser-excel-preview.zh.md)
- [.agents/notes/implemented/feature/2026-10-21-floating-window-edge-recovery.i18n.yaml](.agents/notes/implemented/feature/2026-10-21-floating-window-edge-recovery.i18n.yaml)
- [.agents/notes/implemented/feature/2026-10-21-floating-window-edge-recovery.md](.agents/notes/implemented/feature/2026-10-21-floating-window-edge-recovery.md)
- [.agents/notes/implemented/feature/2026-10-21-floating-window-edge-recovery.zh.md](.agents/notes/implemented/feature/2026-10-21-floating-window-edge-recovery.zh.md)
- [apps/web/tests/client-plugin-live.e2e.ts](apps/web/tests/client-plugin-live.e2e.ts)
- [apps/web/tests/context-meter.e2e.ts](apps/web/tests/context-meter.e2e.ts)
- [apps/web/tests/document-preview.e2e.ts](apps/web/tests/document-preview.e2e.ts)
- [apps/web/tests/expected/office-font-notice.md](apps/web/tests/expected/office-font-notice.md)
- [apps/web/tests/fixtures/plugins/fixture-live-client/client.js](apps/web/tests/fixtures/plugins/fixture-live-client/client.js)
- [apps/web/tests/sidebar-drawer.e2e.ts](apps/web/tests/sidebar-drawer.e2e.ts)
- [apps/web/tests/sidebar-right.e2e.ts](apps/web/tests/sidebar-right.e2e.ts)
- [apps/web/tests/window-drag-coverage.e2e.ts](apps/web/tests/window-drag-coverage.e2e.ts)
- [packages/client/ui-dockkit/README.i18n.yaml](packages/client/ui-dockkit/README.i18n.yaml)
- [packages/client/ui-dockkit/README.md](packages/client/ui-dockkit/README.md)
- [packages/client/ui-dockkit/README.zh.md](packages/client/ui-dockkit/README.zh.md)
- [packages/client/ui-dockkit/src/components/DockSurface.tsx](packages/client/ui-dockkit/src/components/DockSurface.tsx)
- [packages/client/ui-dockkit/src/components/FloatLayer.tsx](packages/client/ui-dockkit/src/components/FloatLayer.tsx)
- [packages/client/ui-dockkit/src/components/TabLayout.tsx](packages/client/ui-dockkit/src/components/TabLayout.tsx)
- [packages/client/ui-dockkit/src/components/TabPanel.tsx](packages/client/ui-dockkit/src/components/TabPanel.tsx)
- [packages/client/ui-dockkit/src/components/dockkit.module.css](packages/client/ui-dockkit/src/components/dockkit.module.css)
- [packages/client/ui-dockkit/src/components/render.ts](packages/client/ui-dockkit/src/components/render.ts)
- [packages/client/ui-dockkit/src/engine/geometry.ts](packages/client/ui-dockkit/src/engine/geometry.ts)
- [packages/client/ui-dockkit/tests/app-region-styles.client.spec.ts](packages/client/ui-dockkit/tests/app-region-styles.client.spec.ts)
- [packages/client/ui-dockkit/tests/components.client.spec.tsx](packages/client/ui-dockkit/tests/components.client.spec.tsx)
- [packages/client/ui-dockkit/tests/float-bounds.client.spec.ts](packages/client/ui-dockkit/tests/float-bounds.client.spec.ts)
- [packages/client/ui-dockkit/tests/float-recovery.client.spec.tsx](packages/client/ui-dockkit/tests/float-recovery.client.spec.tsx)
- [packages/client/ui-dockkit/tests/tab-layout.client.spec.tsx](packages/client/ui-dockkit/tests/tab-layout.client.spec.tsx)
- [packages/client/ui-layout/README.i18n.yaml](packages/client/ui-layout/README.i18n.yaml)
- [packages/client/ui-layout/README.md](packages/client/ui-layout/README.md)
- [packages/client/ui-layout/README.zh.md](packages/client/ui-layout/README.zh.md)
- [packages/client/ui-layout/src/client/AppFrame.module.css](packages/client/ui-layout/src/client/AppFrame.module.css)
- [packages/client/ui-layout/src/client/AppFrame.tsx](packages/client/ui-layout/src/client/AppFrame.tsx)
- [packages/client/ui-layout/src/client/columns.ts](packages/client/ui-layout/src/client/columns.ts)
- [packages/client/ui-layout/src/client/index.ts](packages/client/ui-layout/src/client/index.ts)
- [packages/client/ui-layout/src/client/service.ts](packages/client/ui-layout/src/client/service.ts)
- [packages/client/ui-layout/src/client/stores.ts](packages/client/ui-layout/src/client/stores.ts)
- [packages/client/ui-layout/tests/app-frame.client.spec.tsx](packages/client/ui-layout/tests/app-frame.client.spec.tsx)
- [packages/client/ui-layout/tests/apply.client.spec.ts](packages/client/ui-layout/tests/apply.client.spec.ts)
- [packages/client/ui-layout/tests/service.client.spec.ts](packages/client/ui-layout/tests/service.client.spec.ts)
- [packages/client/ui-settings-account/src/client/PlatformOverlay.tsx](packages/client/ui-settings-account/src/client/PlatformOverlay.tsx)
- [packages/client/ui-sidebar-documentpreview/README.i18n.yaml](packages/client/ui-sidebar-documentpreview/README.i18n.yaml)
- [packages/client/ui-sidebar-documentpreview/README.md](packages/client/ui-sidebar-documentpreview/README.md)
- [packages/client/ui-sidebar-documentpreview/README.zh.md](packages/client/ui-sidebar-documentpreview/README.zh.md)
- [packages/client/ui-sidebar-documentpreview/src/client/TextPreview.module.css](packages/client/ui-sidebar-documentpreview/src/client/TextPreview.module.css)
- [packages/client/ui-sidebar-documentpreview/src/client/TextPreview.tsx](packages/client/ui-sidebar-documentpreview/src/client/TextPreview.tsx)
- [packages/client/ui-sidebar-documentpreview/src/client/document/contract.ts](packages/client/ui-sidebar-documentpreview/src/client/document/contract.ts)
- [packages/client/ui-sidebar-documentpreview/src/client/excel/ExcelBody.module.css](packages/client/ui-sidebar-documentpreview/src/client/excel/ExcelBody.module.css)
- [packages/client/ui-sidebar-documentpreview/src/client/excel/excel.tsx](packages/client/ui-sidebar-documentpreview/src/client/excel/excel.tsx)
- [packages/client/ui-sidebar-documentpreview/src/client/excel/locales.ts](packages/client/ui-sidebar-documentpreview/src/client/excel/locales.ts)
- [packages/client/ui-sidebar-documentpreview/src/client/excel/xls.ts](packages/client/ui-sidebar-documentpreview/src/client/excel/xls.ts)
- [packages/client/ui-sidebar-documentpreview/src/client/pdf/PdfBody.module.css](packages/client/ui-sidebar-documentpreview/src/client/pdf/PdfBody.module.css)
- [packages/client/ui-sidebar-documentpreview/src/client/pdf/document.ts](packages/client/ui-sidebar-documentpreview/src/client/pdf/document.ts)
- [packages/client/ui-sidebar-documentpreview/src/client/pdf/pdf.tsx](packages/client/ui-sidebar-documentpreview/src/client/pdf/pdf.tsx)
- [packages/client/ui-sidebar-documentpreview/src/client/text/TextBody.tsx](packages/client/ui-sidebar-documentpreview/src/client/text/TextBody.tsx)
- [packages/client/ui-sidebar-documentpreview/src/client/text/lines.ts](packages/client/ui-sidebar-documentpreview/src/client/text/lines.ts)
- [packages/client/ui-sidebar-documentpreview/tests/excel-body.client.spec.tsx](packages/client/ui-sidebar-documentpreview/tests/excel-body.client.spec.tsx)
- [packages/client/ui-sidebar-documentpreview/tests/excel-convert.client.spec.ts](packages/client/ui-sidebar-documentpreview/tests/excel-convert.client.spec.ts)
- [packages/client/ui-sidebar-documentpreview/tests/excel-fixture.ts](packages/client/ui-sidebar-documentpreview/tests/excel-fixture.ts)
- [packages/client/ui-sidebar-documentpreview/tests/excel-formats.client.spec.ts](packages/client/ui-sidebar-documentpreview/tests/excel-formats.client.spec.ts)
- [packages/client/ui-sidebar-documentpreview/tests/excel-registration.client.spec.ts](packages/client/ui-sidebar-documentpreview/tests/excel-registration.client.spec.ts)
- [packages/client/ui-sidebar-documentpreview/tests/pdf-body.client.spec.tsx](packages/client/ui-sidebar-documentpreview/tests/pdf-body.client.spec.tsx)
- [packages/client/ui-sidebar-documentpreview/tests/text-preview.client.spec.tsx](packages/client/ui-sidebar-documentpreview/tests/text-preview.client.spec.tsx)
- [packages/client/ui-sidebar-documentpreview/tests/zoom-viewport.client.spec.tsx](packages/client/ui-sidebar-documentpreview/tests/zoom-viewport.client.spec.tsx)
- [packages/client/ui-sidebar-right/README.i18n.yaml](packages/client/ui-sidebar-right/README.i18n.yaml)
- [packages/client/ui-sidebar-right/README.md](packages/client/ui-sidebar-right/README.md)
- [packages/client/ui-sidebar-right/README.zh.md](packages/client/ui-sidebar-right/README.zh.md)
- [packages/client/ui-sidebar-right/src/client/contract/seed.ts](packages/client/ui-sidebar-right/src/client/contract/seed.ts)
- [packages/client/ui-sidebar-right/src/client/index.ts](packages/client/ui-sidebar-right/src/client/index.ts)
- [packages/client/ui-sidebar-right/src/client/service.ts](packages/client/ui-sidebar-right/src/client/service.ts)
- [packages/client/ui-sidebar-right/src/client/shell/ExpandButton.module.css](packages/client/ui-sidebar-right/src/client/shell/ExpandButton.module.css)
- [packages/client/ui-sidebar-right/src/client/shell/ExpandButton.tsx](packages/client/ui-sidebar-right/src/client/shell/ExpandButton.tsx)
- [packages/client/ui-sidebar-right/src/client/shell/SidebarRight.module.css](packages/client/ui-sidebar-right/src/client/shell/SidebarRight.module.css)
- [packages/client/ui-sidebar-right/src/client/shell/SidebarRight.tsx](packages/client/ui-sidebar-right/src/client/shell/SidebarRight.tsx)
- [packages/client/ui-sidebar-right/src/client/shortcuts.ts](packages/client/ui-sidebar-right/src/client/shortcuts.ts)
- [packages/client/ui-sidebar-right/tests/apply.client.spec.ts](packages/client/ui-sidebar-right/tests/apply.client.spec.ts)
- [packages/client/ui-sidebar-right/tests/expand-button.client.spec.tsx](packages/client/ui-sidebar-right/tests/expand-button.client.spec.tsx)
- [packages/client/ui-sidebar-right/tests/focus.client.spec.ts](packages/client/ui-sidebar-right/tests/focus.client.spec.ts)
- [packages/client/ui-sidebar-right/tests/guide-body.client.spec.tsx](packages/client/ui-sidebar-right/tests/guide-body.client.spec.tsx)
- [packages/client/ui-sidebar-right/tests/seat.client.spec.tsx](packages/client/ui-sidebar-right/tests/seat.client.spec.tsx)
- [packages/client/ui-sidebar-right/tests/service.client.spec.ts](packages/client/ui-sidebar-right/tests/service.client.spec.ts)
- [packages/client/ui-sidebar-right/tests/sidebar-right-styles.client.spec.ts](packages/client/ui-sidebar-right/tests/sidebar-right-styles.client.spec.ts)
- [packages/client/ui-sidebar-right/tests/tab-domain.client.spec.ts](packages/client/ui-sidebar-right/tests/tab-domain.client.spec.ts)
- [packages/client/ui-sidebar-terminal/tests/terminal-guide.client.spec.tsx](packages/client/ui-sidebar-terminal/tests/terminal-guide.client.spec.tsx)
- [packages/client/ui-sidebar/README.i18n.yaml](packages/client/ui-sidebar/README.i18n.yaml)
- [packages/client/ui-sidebar/README.md](packages/client/ui-sidebar/README.md)
- [packages/client/ui-sidebar/README.zh.md](packages/client/ui-sidebar/README.zh.md)
- [packages/client/ui-sidebar/src/client/HeaderLeadingControls.tsx](packages/client/ui-sidebar/src/client/HeaderLeadingControls.tsx)
- [packages/client/ui-sidebar/src/client/SidebarRoot.module.css](packages/client/ui-sidebar/src/client/SidebarRoot.module.css)
- [packages/client/ui-sidebar/src/client/SidebarRoot.tsx](packages/client/ui-sidebar/src/client/SidebarRoot.tsx)
- [packages/client/ui-sidebar/tests/__snapshots__/sidebar-snapshot.client.spec.tsx.snap](packages/client/ui-sidebar/tests/__snapshots__/sidebar-snapshot.client.spec.tsx.snap)
- [packages/client/ui-sidebar/tests/sidebar-root.client.spec.tsx](packages/client/ui-sidebar/tests/sidebar-root.client.spec.tsx)
- [packages/client/ui-workspace/README.i18n.yaml](packages/client/ui-workspace/README.i18n.yaml)
- [packages/client/ui-workspace/README.md](packages/client/ui-workspace/README.md)
- [packages/client/ui-workspace/README.zh.md](packages/client/ui-workspace/README.zh.md)
- [packages/client/ui-workspace/src/client/contract/slots.ts](packages/client/ui-workspace/src/client/contract/slots.ts)
- [packages/client/ui-workspace/src/client/index.ts](packages/client/ui-workspace/src/client/index.ts)
- [packages/client/ui-workspace/src/client/locales.ts](packages/client/ui-workspace/src/client/locales.ts)
- [packages/client/ui-workspace/src/client/navigation.ts](packages/client/ui-workspace/src/client/navigation.ts)
- [packages/client/ui-workspace/src/client/rows/Rows.module.css](packages/client/ui-workspace/src/client/rows/Rows.module.css)
- [packages/client/ui-workspace/src/client/rows/Rows.tsx](packages/client/ui-workspace/src/client/rows/Rows.tsx)
- [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.module.css](packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.module.css)
- [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx](packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx)
- [packages/client/ui-workspace/src/client/session-actions/RowActionToast.tsx](packages/client/ui-workspace/src/client/session-actions/RowActionToast.tsx)
- [packages/client/ui-workspace/src/client/stores.ts](packages/client/ui-workspace/src/client/stores.ts)
- [packages/client/ui-workspace/src/client/tree.ts](packages/client/ui-workspace/src/client/tree.ts)
- [packages/client/ui-workspace/tests/apply.client.spec.ts](packages/client/ui-workspace/tests/apply.client.spec.ts)
- [packages/client/ui-workspace/tests/rename-assembly.client.spec.tsx](packages/client/ui-workspace/tests/rename-assembly.client.spec.tsx)
- [packages/client/ui-workspace/tests/rows.client.spec.tsx](packages/client/ui-workspace/tests/rows.client.spec.tsx)
- [packages/client/ui-workspace/tests/session-actions.client.spec.tsx](packages/client/ui-workspace/tests/session-actions.client.spec.tsx)
- [packages/client/ui-workspace/tests/tree.client.spec.ts](packages/client/ui-workspace/tests/tree.client.spec.ts)
- [packages/client/ui-workspace/tests/workspace-browser.client.spec.tsx](packages/client/ui-workspace/tests/workspace-browser.client.spec.tsx)
- [packages/client/ui-workspace/tests/workspaces-service.client.spec.ts](packages/client/ui-workspace/tests/workspaces-service.client.spec.ts)
- [packages/extensions/cordis-client-runner/src/client/api-catalog.ts](packages/extensions/cordis-client-runner/src/client/api-catalog.ts)
- [packages/extensions/cordis-client-runner/tests/api-catalog.client.spec.ts](packages/extensions/cordis-client-runner/tests/api-catalog.client.spec.ts)
- [snapshots/web/document-preview/document.expected.md](snapshots/web/document-preview/document.expected.md)

</details>



The Workspace Browser and Sidebar system is the central navigation and workspace/session management interface in the DeepSeek Harness (`dsh`) web client. It orchestrates the display and interaction of sessions grouped into workspaces, supports searching across sessions, manages operations such as add, rename, reorder, fork, archive, and handles layout transitions between expanded and collapsed (rail) sidebar states. The system spans multiple UI packages, combining reactive state management, slot-based UI composition, host API data, capability-based directory picking, and document preview engines.

Sources: [packages/client/ui-sidebar/src/client/SidebarRoot.tsx:1-222](), [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:1-12](), [packages/client/ui-layout/src/client/AppFrame.tsx:1-140](), [packages/client/ui-workspace/src/client/contract/slots.ts:1-75]()

---

## 1. Sidebar Lifecycle & Layout (`ui-sidebar` & `ui-layout`)

The `ui-sidebar` package provides the main Sidebar container component `SidebarRoot` that hosts the Workspace Browser and related UI regions. It manages three primary visual states via CSS class toggling and React state:

| State            | Description                                                                                         | CSS Class                         |
|------------------|-------------------------------------------------------------------------------------------------|----------------------------------|
| Expanded         | Full-width sidebar (~260px width) showing all contents, branding, workspace tree, and controls.  | `.wide` [packages/client/ui-sidebar/src/client/SidebarRoot.module.css:147-150]()  |
| Fading           | Transition phase during collapse: freezes width and fades out content opacity over 150ms without reflow. | `.fading` [packages/client/ui-sidebar/src/client/SidebarRoot.module.css:141-144]() |
| Collapsed (Rail) | Narrow rail mode (56px width) showing only icons; controls centered in 36px rail with padding.   | `.collapsed` [packages/client/ui-sidebar/src/client/SidebarRoot.module.css:38-43]() |

### SidebarRoot Component Structure & Transition

- `SidebarRoot` contains several logical regions including the brand/logo row, new session button, region area (workspace browser), and footer.
- The layout is coordinated alongside `ui-layout` (`AppFrame`), which manages application columns via CSS grid and informs components of layout shifts.

```mermaid
%% Title: "SidebarRoot Component Layout and State Architecture"
graph TD
  "SidebarRoot"["SidebarRoot"] --> "LogoRow"["LogoRow (.logoRow)"]
  "SidebarRoot" --> "BrandToggle"["Brand + Toggle (.brand)"]
  "SidebarRoot" --> "NewSessionBtn"["NewSessionButton (.newSession)"]
  "SidebarRoot" --> "RegionArea"["RegionArea (.regionArea)"]
  "RegionArea" --> "WorkspacesSlot"["WorkspaceBrowser (sidebar.workspaces)"]
  "SidebarRoot" --> "FootArea"["FootArea (.footArea)"]
```
Sources: [packages/client/ui-sidebar/src/client/SidebarRoot.tsx:1-222](), [packages/client/ui-sidebar/src/client/SidebarRoot.module.css:1-207](), [packages/client/ui-layout/src/client/AppFrame.tsx:1-140]()

---

## 2. Workspace Browser & Tree Management (`ui-workspace`)

The `ui-workspace` package implements the Workspace Browser UI which displays and manages Workspace and Session lists. It handles grouping modes, ordering, searching, and session operations. The main components include `WorkspaceBrowser` and `WorkspacePicker` [packages/client/ui-workspace/src/client/contract/slots.ts:1-15]().

### 2.1 Data Model & Presentation Tree

- Sessions are organized into Workspaces identified by `workspaceId`; sessions not assigned to any workspace fall under the special **Ungrouped** bucket [packages/client/ui-workspace/src/client/tree.ts:1-35]().
- Watermarks manage pagination per workspace: an open workspace shows sessions up to a per-workspace watermark (initially `SESSION_WATERMARK_BASE` = 5) which rises dynamically to cover active, running, or unread sessions up to `SESSION_WATERMARK_AUTO_MAX` (50) [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:55-106]().
- Ordering modes include **Manual** (user-dragged sequence persisted to workspace view accounts) and **Last Updated** (sorted by last user prompt or steering time descending) [packages/client/ui-workspace/README.md:38-44]().

### Data Flow and Derivation

```mermaid
%% Title: "Workspace Data Flow and Derivation Pipeline"
graph TD
  "HostAPI"["Host API: Workspace & Session snapshots"] --> "UseWorkspaces"["useWorkspaces() hook"]
  "UseWorkspaces" --> "TreeDerive"["deriveGroups() / deriveFlat()"]
  "TreeDerive" --> "WorkspaceBrowser"["WorkspaceBrowser.tsx"]
  "WorkspaceBrowser" --> "Rows"["Rows.tsx (Row components)"]
```
Sources: [packages/client/ui-workspace/src/client/tree.ts:1-172](), [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:1-12]()

### 2.2 Search Functionality

- Search expands across the header when activated [packages/client/ui-workspace/README.md:54-59]().
- Case-insensitive title and workspace substring matches appear immediately, while a 250ms debounced Host request via `sanitizeSearchQuery()` queries content matches and snippets [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:50-117]().
- Choosing an unarchived result clears search, opens the session, and scrolls its row into view [packages/client/ui-workspace/README.md:58-60]().

Sources: [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:39-117](), [packages/client/ui-workspace/README.md:54-60]()

### 2.3 Row Components & User Interactions (`Rows.tsx`)

- Session rows include status dots, rename/fork/archive actions, and slot-composed menu items (`sidebar.workspaces.session.menu.item` and `sidebar.workspaces.session.row.action`) [packages/client/ui-workspace/src/client/rows/Rows.tsx:1-12]().
- Titles wider than one-line cells marquee programmatically on hover via `useTitleMarquee` to reveal clipped text (such as incremented fork titles) while ignoring tiny offsets below `MIN_TITLE_REVEAL_PX` [packages/client/ui-workspace/src/client/rows/Rows.tsx:59-149]().

Sources: [packages/client/ui-workspace/src/client/rows/Rows.tsx:1-149](), [packages/client/ui-workspace/src/client/contract/slots.ts:25-40]()

---

## 3. Directory Flow & Workspace Pickers

- Directory picking for adding new workspaces is handled by child slot areas declared as `sidebar.workspaces.directoryFlow` and `conversation.hero.workspace.directoryFlow` [packages/client/ui-workspace/src/client/contract/slots.ts:1-125]().
- These slots host implementations from either native directory choosers or in-app browse dialogs.
- The directory picker component reports the picked absolute host path back to the Workspace Browser via `DirectoryFlowOwnerProps`, which invokes `createWorkspace({ path })` and establishes a blank session [packages/client/ui-workspace/src/client/contract/slots.ts:60-87]().

```mermaid
%% Title: "Directory Flow Slot Composition"
graph TD
  "SidebarHole"["sidebar.workspaces.directoryFlow"] --> "NativePicker"["directory-picker-native"]
  "SidebarHole" --> "BrowsePicker"["directory-picker-browse"]
  "HeroHole"["conversation.hero.workspace.directoryFlow"] --> "NativePicker"
  "HeroHole" --> "BrowsePicker"
  "SidebarHole" --> "WorkspaceBrowser"["WorkspaceBrowser"]
  "HeroHole" --> "WorkspacePicker"["WorkspacePicker"]
```
Sources: [packages/client/ui-workspace/README.md:1-50](), [packages/client/ui-workspace/src/client/contract/slots.ts:1-75]()

---

## 4. Document Preview System

- The `ui-sidebar-documentpreview` package delivers specialized document preview renderers within the sidebar and file inspection views.
- Supports PDF rendering with selection overlay alignment, office document text extraction, tabular spreadsheet inspection (Excel/XLS), and media rendering with fallback native application controls [apps/web/tests/document-preview.e2e.ts:1-110]().

Sources: [packages/client/ui-sidebar-documentpreview/README.md:1-40](), [apps/web/tests/document-preview.e2e.ts:1-110]()

---

## 5. Natural Language to Code Entity Space Mappings

### UI Architecture to Code Entity Mapping

```mermaid
%% Title: "Mapping Natural Language Architecture Concepts to UI Code Entities"
graph TD
  "NaturalBrowser"["Workspace Browser & Sidebar UI"] --> "CodeBrowser"["WorkspaceBrowser.tsx & Rows.tsx"]
  "NaturalSidebar"["Sidebar Rail & States"] --> "CodeSidebar"["SidebarRoot.tsx & SidebarRoot.module.css"]
  "NaturalLayout"["App Grid Layout"] --> "CodeLayout"["AppFrame.tsx"]
  "NaturalPicker"["Directory Picker Backends"] --> "CodePicker"["WorkspacePicker.tsx & DirectoryFlowOwnerProps"]
```
Sources: [packages/client/ui-sidebar/src/client/SidebarRoot.tsx:1-222](), [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:1-12](), [packages/client/ui-workspace/src/client/contract/slots.ts:1-75](), [packages/client/ui-layout/src/client/AppFrame.tsx:1-140]()

### Tree Derivation & View State to Code Mapping

```mermaid
%% Title: "Mapping Tree Derivation and State Storage to Code Entities"
graph TD
  "NaturalTree"["Session Grouping & Ordering Tree"] --> "CodeTree"["tree.ts deriveGroups / deriveFlat"]
  "NaturalSearch"["Hybrid Search & Debounce"] --> "CodeSearch"["WorkspaceBrowser.tsx search handler"]
  "NaturalStores"["View State Persistence"] --> "CodeStores"["stores.ts createWorkspaceViewStore"]
  "NaturalRows"["Project and Session Rows"] --> "CodeRows"["Rows.tsx ProjectRowItem & SessionNodeItem"]
```
Sources: [packages/client/ui-workspace/src/client/tree.ts:1-172](), [packages/client/ui-workspace/src/client/stores.ts:1-35](), [packages/client/ui-workspace/src/client/rows/Rows.tsx:1-144](), [packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:1-12]()

---

## Known Limitations and Deferred Work

- The current search implementation supports literal substring matching and token matching only; fuzzy or semantic search is deferred.
- Permanent deletion or restoration of archived sessions from the UI is restricted; archive remains a soft state.
- The native OS directory chooser operates locally and is disabled in remote or browser-only execution environments.

Sources: [packages/client/ui-workspace/README.md:1-50]()

---

# Page: UI Primitives, Trajectory & Tool Views

# UI Primitives, Trajectory & Tool Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/tests/changed-files-turn.e2e.ts](apps/web/tests/changed-files-turn.e2e.ts)
- [apps/web/tests/cua-run-code.e2e.ts](apps/web/tests/cua-run-code.e2e.ts)
- [apps/web/tests/expected/markdown-cjk-strong/ui.expected.md](apps/web/tests/expected/markdown-cjk-strong/ui.expected.md)
- [apps/web/tests/expected/markdown-images/ui.expected.md](apps/web/tests/expected/markdown-images/ui.expected.md)
- [apps/web/tests/expected/markdown-inline-code-links/ui.expected.md](apps/web/tests/expected/markdown-inline-code-links/ui.expected.md)
- [apps/web/tests/markdown-image-refresh.e2e.ts](apps/web/tests/markdown-image-refresh.e2e.ts)
- [apps/web/tests/markdown-inline-code-links.e2e.ts](apps/web/tests/markdown-inline-code-links.e2e.ts)
- [apps/web/tests/open-in-app-ssh.e2e.ts](apps/web/tests/open-in-app-ssh.e2e.ts)
- [apps/web/tests/present.e2e.ts](apps/web/tests/present.e2e.ts)
- [apps/web/tests/produced-file-mentions.e2e.ts](apps/web/tests/produced-file-mentions.e2e.ts)
- [apps/web/tests/question-composer.e2e.ts](apps/web/tests/question-composer.e2e.ts)
- [apps/web/tests/tool-details.e2e.ts](apps/web/tests/tool-details.e2e.ts)
- [packages/client/locale/src/locales/en.ts](packages/client/locale/src/locales/en.ts)
- [packages/client/locale/src/locales/zh.ts](packages/client/locale/src/locales/zh.ts)
- [packages/client/ui-conversation/src/client/locales.ts](packages/client/ui-conversation/src/client/locales.ts)
- [packages/client/ui-deliverables/README.i18n.yaml](packages/client/ui-deliverables/README.i18n.yaml)
- [packages/client/ui-deliverables/README.md](packages/client/ui-deliverables/README.md)
- [packages/client/ui-deliverables/README.zh.md](packages/client/ui-deliverables/README.zh.md)
- [packages/client/ui-deliverables/src/client/ChangedFiles.module.css](packages/client/ui-deliverables/src/client/ChangedFiles.module.css)
- [packages/client/ui-deliverables/src/client/ChangedFiles.tsx](packages/client/ui-deliverables/src/client/ChangedFiles.tsx)
- [packages/client/ui-deliverables/src/client/Deliverables.module.css](packages/client/ui-deliverables/src/client/Deliverables.module.css)
- [packages/client/ui-deliverables/src/client/Deliverables.tsx](packages/client/ui-deliverables/src/client/Deliverables.tsx)
- [packages/client/ui-deliverables/src/client/PresentedFileCard.tsx](packages/client/ui-deliverables/src/client/PresentedFileCard.tsx)
- [packages/client/ui-deliverables/src/client/ReviewTab.module.css](packages/client/ui-deliverables/src/client/ReviewTab.module.css)
- [packages/client/ui-deliverables/src/client/ReviewTab.tsx](packages/client/ui-deliverables/src/client/ReviewTab.tsx)
- [packages/client/ui-deliverables/src/client/file-actions.ts](packages/client/ui-deliverables/src/client/file-actions.ts)
- [packages/client/ui-deliverables/src/client/index.ts](packages/client/ui-deliverables/src/client/index.ts)
- [packages/client/ui-deliverables/src/client/locales.ts](packages/client/ui-deliverables/src/client/locales.ts)
- [packages/client/ui-deliverables/src/client/present-open.ts](packages/client/ui-deliverables/src/client/present-open.ts)
- [packages/client/ui-deliverables/src/client/turn-deliverables.ts](packages/client/ui-deliverables/src/client/turn-deliverables.ts)
- [packages/client/ui-deliverables/src/index.ts](packages/client/ui-deliverables/src/index.ts)
- [packages/client/ui-deliverables/tests/changes-open.host.spec.ts](packages/client/ui-deliverables/tests/changes-open.host.spec.ts)
- [packages/client/ui-deliverables/tests/deliverables.client.spec.tsx](packages/client/ui-deliverables/tests/deliverables.client.spec.tsx)
- [packages/client/ui-deliverables/tests/file-actions.tsx](packages/client/ui-deliverables/tests/file-actions.tsx)
- [packages/client/ui-deliverables/tests/present-open.client.spec.ts](packages/client/ui-deliverables/tests/present-open.client.spec.ts)
- [packages/client/ui-deliverables/tests/presented-file-card.client.spec.tsx](packages/client/ui-deliverables/tests/presented-file-card.client.spec.tsx)
- [packages/client/ui-deliverables/tests/review-tab.client.spec.tsx](packages/client/ui-deliverables/tests/review-tab.client.spec.tsx)
- [packages/client/ui-open-in-app/src/client/file-applications.ts](packages/client/ui-open-in-app/src/client/file-applications.ts)
- [packages/client/ui-primitives/README.i18n.yaml](packages/client/ui-primitives/README.i18n.yaml)
- [packages/client/ui-primitives/README.md](packages/client/ui-primitives/README.md)
- [packages/client/ui-primitives/README.zh.md](packages/client/ui-primitives/README.zh.md)
- [packages/client/ui-primitives/package.json](packages/client/ui-primitives/package.json)
- [packages/client/ui-primitives/src/HoverCard.module.css](packages/client/ui-primitives/src/HoverCard.module.css)
- [packages/client/ui-primitives/src/HoverCard.tsx](packages/client/ui-primitives/src/HoverCard.tsx)
- [packages/client/ui-primitives/src/index.ts](packages/client/ui-primitives/src/index.ts)
- [packages/client/ui-primitives/src/markdown/MarkdownDelegate.tsx](packages/client/ui-primitives/src/markdown/MarkdownDelegate.tsx)
- [packages/client/ui-primitives/src/markdown/MarkdownText.tsx](packages/client/ui-primitives/src/markdown/MarkdownText.tsx)
- [packages/client/ui-primitives/src/markdown/render.tsx](packages/client/ui-primitives/src/markdown/render.tsx)
- [packages/client/ui-primitives/tests/hover-card.client.spec.tsx](packages/client/ui-primitives/tests/hover-card.client.spec.tsx)
- [packages/client/ui-primitives/tests/markdown-image-entries.client.spec.tsx](packages/client/ui-primitives/tests/markdown-image-entries.client.spec.tsx)
- [packages/client/ui-primitives/tests/markdown-path-images.client.spec.tsx](packages/client/ui-primitives/tests/markdown-path-images.client.spec.tsx)
- [packages/client/ui-schedule/src/client/ScheduleEmptyIllustration.tsx](packages/client/ui-schedule/src/client/ScheduleEmptyIllustration.tsx)
- [packages/client/ui-settings/README.i18n.yaml](packages/client/ui-settings/README.i18n.yaml)
- [packages/client/ui-settings/README.md](packages/client/ui-settings/README.md)
- [packages/client/ui-settings/README.zh.md](packages/client/ui-settings/README.zh.md)
- [packages/client/ui-settings/src/client/contract/slots.ts](packages/client/ui-settings/src/client/contract/slots.ts)
- [packages/client/ui-settings/src/client/developer-tools.ts](packages/client/ui-settings/src/client/developer-tools.ts)
- [packages/client/ui-settings/src/client/index.ts](packages/client/ui-settings/src/client/index.ts)
- [packages/client/ui-settings/src/developer-tools-settings.ts](packages/client/ui-settings/src/developer-tools-settings.ts)
- [packages/client/ui-settings/tests/developer-tools.client.spec.ts](packages/client/ui-settings/tests/developer-tools.client.spec.ts)
- [packages/client/ui-settings/tests/plugin.client.spec.ts](packages/client/ui-settings/tests/plugin.client.spec.ts)
- [packages/client/ui-sidebar-documentpreview/src/client/LoadingIndicator.tsx](packages/client/ui-sidebar-documentpreview/src/client/LoadingIndicator.tsx)
- [packages/client/ui-sidebar-documentpreview/tests/loading-indicator.client.spec.tsx](packages/client/ui-sidebar-documentpreview/tests/loading-indicator.client.spec.tsx)
- [packages/client/ui-theme/README.i18n.yaml](packages/client/ui-theme/README.i18n.yaml)
- [packages/client/ui-theme/README.md](packages/client/ui-theme/README.md)
- [packages/client/ui-theme/README.zh.md](packages/client/ui-theme/README.zh.md)
- [packages/client/ui-theme/src/client/index.ts](packages/client/ui-theme/src/client/index.ts)
- [packages/client/ui-theme/src/styles/design-platform.css](packages/client/ui-theme/src/styles/design-platform.css)
- [packages/client/ui-theme/tests/illustration-colors.client.spec.ts](packages/client/ui-theme/tests/illustration-colors.client.spec.ts)
- [packages/client/ui-tool/README.i18n.yaml](packages/client/ui-tool/README.i18n.yaml)
- [packages/client/ui-tool/README.md](packages/client/ui-tool/README.md)
- [packages/client/ui-tool/README.zh.md](packages/client/ui-tool/README.zh.md)
- [packages/client/ui-tool/src/client/tool/components/ToolDetails.module.css](packages/client/ui-tool/src/client/tool/components/ToolDetails.module.css)
- [packages/client/ui-tool/src/client/tool/components/ToolDetails.tsx](packages/client/ui-tool/src/client/tool/components/ToolDetails.tsx)
- [packages/client/ui-tool/src/client/tool/components/ToolRow.tsx](packages/client/ui-tool/src/client/tool/components/ToolRow.tsx)
- [packages/client/ui-tool/src/client/tool/models/control-details-model.ts](packages/client/ui-tool/src/client/tool/models/control-details-model.ts)
- [packages/client/ui-tool/src/client/tool/models/details-card-model.ts](packages/client/ui-tool/src/client/tool/models/details-card-model.ts)
- [packages/client/ui-tool/src/client/tool/models/diff-card-model.ts](packages/client/ui-tool/src/client/tool/models/diff-card-model.ts)
- [packages/client/ui-tool/src/client/tool/models/inspection-details-model.ts](packages/client/ui-tool/src/client/tool/models/inspection-details-model.ts)
- [packages/client/ui-tool/src/client/tool/models/raw-tool-call.ts](packages/client/ui-tool/src/client/tool/models/raw-tool-call.ts)
- [packages/client/ui-tool/src/client/tool/models/terminal-card-model.ts](packages/client/ui-tool/src/client/tool/models/terminal-card-model.ts)
- [packages/client/ui-tool/src/client/tool/models/todo-diff-model.ts](packages/client/ui-tool/src/client/tool/models/todo-diff-model.ts)
- [packages/client/ui-tool/src/client/tool/models/todo-history.ts](packages/client/ui-tool/src/client/tool/models/todo-history.ts)
- [packages/client/ui-tool/src/client/tool/models/tool-call-model.ts](packages/client/ui-tool/src/client/tool/models/tool-call-model.ts)
- [packages/client/ui-tool/src/client/tool/toolviews/GenericToolCard.tsx](packages/client/ui-tool/src/client/tool/toolviews/GenericToolCard.tsx)
- [packages/client/ui-tool/src/client/tool/toolviews/bash-sample.tsx](packages/client/ui-tool/src/client/tool/toolviews/bash-sample.tsx)
- [packages/client/ui-tool/src/client/tool/toolviews/details-row.tsx](packages/client/ui-tool/src/client/tool/toolviews/details-row.tsx)
- [packages/client/ui-tool/tests/details-models.client.spec.ts](packages/client/ui-tool/tests/details-models.client.spec.ts)
- [packages/client/ui-tool/tests/details-row.client.spec.tsx](packages/client/ui-tool/tests/details-row.client.spec.tsx)
- [packages/client/ui-tool/tests/diff-card.client.spec.tsx](packages/client/ui-tool/tests/diff-card.client.spec.tsx)
- [packages/client/ui-tool/tests/terminal-card.client.spec.tsx](packages/client/ui-tool/tests/terminal-card.client.spec.tsx)
- [packages/client/ui-tool/tests/tool-row.client.spec.tsx](packages/client/ui-tool/tests/tool-row.client.spec.tsx)
- [packages/client/ui-trajectory/README.i18n.yaml](packages/client/ui-trajectory/README.i18n.yaml)
- [packages/client/ui-trajectory/README.md](packages/client/ui-trajectory/README.md)
- [packages/client/ui-trajectory/README.zh.md](packages/client/ui-trajectory/README.zh.md)
- [packages/client/ui-trajectory/src/client/TrajectoryCell.module.css](packages/client/ui-trajectory/src/client/TrajectoryCell.module.css)
- [packages/client/ui-trajectory/src/client/TrajectoryCell.tsx](packages/client/ui-trajectory/src/client/TrajectoryCell.tsx)
- [packages/client/ui-trajectory/src/client/TrajectoryTable.module.css](packages/client/ui-trajectory/src/client/TrajectoryTable.module.css)
- [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx](packages/client/ui-trajectory/src/client/TrajectoryTable.tsx)
- [packages/client/ui-trajectory/src/client/TrajectoryTimeline.module.css](packages/client/ui-trajectory/src/client/TrajectoryTimeline.module.css)
- [packages/client/ui-trajectory/src/client/TrajectoryTimeline.tsx](packages/client/ui-trajectory/src/client/TrajectoryTimeline.tsx)
- [packages/client/ui-trajectory/src/client/TrajectoryToolbar.module.css](packages/client/ui-trajectory/src/client/TrajectoryToolbar.module.css)
- [packages/client/ui-trajectory/src/client/TrajectoryToolbar.tsx](packages/client/ui-trajectory/src/client/TrajectoryToolbar.tsx)
- [packages/client/ui-trajectory/src/client/TrajectoryView.tsx](packages/client/ui-trajectory/src/client/TrajectoryView.tsx)
- [packages/client/ui-trajectory/src/client/index.ts](packages/client/ui-trajectory/src/client/index.ts)
- [packages/client/ui-trajectory/src/client/layout.ts](packages/client/ui-trajectory/src/client/layout.ts)
- [packages/client/ui-trajectory/src/client/locales.ts](packages/client/ui-trajectory/src/client/locales.ts)
- [packages/client/ui-trajectory/src/client/timeline.ts](packages/client/ui-trajectory/src/client/timeline.ts)
- [packages/client/ui-trajectory/src/client/trajectory-record.ts](packages/client/ui-trajectory/src/client/trajectory-record.ts)
- [packages/client/ui-trajectory/src/client/views.module.css](packages/client/ui-trajectory/src/client/views.module.css)
- [packages/client/ui-trajectory/tests/conversation-definitions.client.spec.ts](packages/client/ui-trajectory/tests/conversation-definitions.client.spec.ts)
- [packages/client/ui-trajectory/tests/layout.client.spec.tsx](packages/client/ui-trajectory/tests/layout.client.spec.tsx)
- [packages/client/ui-trajectory/tests/table.client.spec.tsx](packages/client/ui-trajectory/tests/table.client.spec.tsx)
- [packages/client/ui-trajectory/tests/views.client.spec.tsx](packages/client/ui-trajectory/tests/views.client.spec.tsx)
- [packages/client/ui-user-questions/README.i18n.yaml](packages/client/ui-user-questions/README.i18n.yaml)
- [packages/client/ui-user-questions/README.md](packages/client/ui-user-questions/README.md)
- [packages/client/ui-user-questions/README.zh.md](packages/client/ui-user-questions/README.zh.md)
- [packages/client/ui-user-questions/package.json](packages/client/ui-user-questions/package.json)
- [packages/client/ui-user-questions/src/client/QuestionComposer.module.css](packages/client/ui-user-questions/src/client/QuestionComposer.module.css)
- [packages/client/ui-user-questions/src/client/QuestionComposer.tsx](packages/client/ui-user-questions/src/client/QuestionComposer.tsx)
- [packages/client/ui-user-questions/src/client/contract/slots.ts](packages/client/ui-user-questions/src/client/contract/slots.ts)
- [packages/client/ui-user-questions/src/client/index.ts](packages/client/ui-user-questions/src/client/index.ts)
- [packages/client/ui-user-questions/src/client/locales.ts](packages/client/ui-user-questions/src/client/locales.ts)
- [packages/client/ui-user-questions/tests/browser-plugin.client.spec.ts](packages/client/ui-user-questions/tests/browser-plugin.client.spec.ts)
- [packages/client/ui-user-questions/tests/plan-review-panel.client.spec.tsx](packages/client/ui-user-questions/tests/plan-review-panel.client.spec.tsx)
- [packages/client/ui-user-questions/tests/question-composer-styles.client.spec.ts](packages/client/ui-user-questions/tests/question-composer-styles.client.spec.ts)
- [packages/client/ui-user-questions/tests/user-questions-composer.client.spec.tsx](packages/client/ui-user-questions/tests/user-questions-composer.client.spec.tsx)
- [packages/client/ui-user-questions/tsconfig.json](packages/client/ui-user-questions/tsconfig.json)
- [packages/interaction/user-questions/src/projection.ts](packages/interaction/user-questions/src/projection.ts)
- [packages/interaction/user-questions/tests/projection.spec.ts](packages/interaction/user-questions/tests/projection.spec.ts)
- [snapshots/web/cua-run-code/ui.expected.md](snapshots/web/cua-run-code/ui.expected.md)
- [snapshots/web/open-in-app-ssh/header.expected.md](snapshots/web/open-in-app-ssh/header.expected.md)
- [snapshots/web/open-in-app-ssh/snapshot.yml](snapshots/web/open-in-app-ssh/snapshot.yml)
- [snapshots/web/present/ui.expected.md](snapshots/web/present/ui.expected.md)
- [snapshots/web/question-composer/composed.expected.md](snapshots/web/question-composer/composed.expected.md)
- [snapshots/web/question-composer/ui.expected.md](snapshots/web/question-composer/ui.expected.md)
- [snapshots/web/seeded-history/file-preview.expected.md](snapshots/web/seeded-history/file-preview.expected.md)
- [snapshots/web/tool-details/ui.expected.md](snapshots/web/tool-details/ui.expected.md)

</details>



This leaf wiki page details the shared UI foundation in the DeepSeek Harness (`dsh`) web client. It covers atomic React controls, icons, markdown/code renderers, the turn-aware trajectory inspection ledger, deliverables/present cards, user question composers, and tool-call view rendering across packages `@deepseek-ai/dsh-client-ui-primitives`, `ui-trajectory`, `ui-deliverables`, `ui-user-questions`, and `ui-tool` [packages/client/ui-primitives/README.md:1-13](), [packages/client/ui-trajectory/README.md:1-12](), [packages/client/ui-deliverables/README.md:1-15](), [packages/client/ui-tool/README.md:1-15]().

---

## 1. UI Primitives (`@deepseek-ai/dsh-client-ui-primitives`)

The `@deepseek-ai/dsh-client-ui-primitives` package provides a pure, Cordis-free React component library styled exclusively through `--dsw-*` design tokens [packages/client/ui-primitives/README.md:1-13](). 

### 1.1 Architecture & Security Rules
- **Zero Cordis Runtime:** Components import no runtime services or state managers; callers supply localized labels and callbacks [packages/client/ui-primitives/README.md:10-13]().
- **Untrusted Output Defense:** Renderers drop raw HTML, restrict HTTP(S) links, and safely parse ANSI escape codes [packages/client/ui-primitives/README.md:10-13]().
- **Styling Seam:** The components rely on design tokens (`--dsw-*`), enabling seamless adaptation across plugins and themes [packages/client/ui-primitives/README.md:10-13]().
- **Component Portability:** Components render through React only and take tokens from the theme without importing slot systems or parent state trees [packages/client/ui-primitives/README.md:36-37]().

Sources: [packages/client/ui-primitives/README.md:1-37]()

### 1.2 Core Component Catalog
The package exports standard controls, overlays, icons, and specialized agent output blocks:

| Export | Role / Implementation |
|---|---|
| `Button`, `Switch`, `Checkbox`, `Input` | Interactive form primitives with focus ring management via `focusWithoutRing` [packages/client/ui-primitives/README.md:41-49]() |
| `SegmentedControl`, `SegmentedTabs` | Mode switchers with sliding indicators and ARIA bindings [packages/client/ui-primitives/README.md:47-55]() |
| `Menu`, `MenuItemButton`, `Modal` | Overlay components managed by `useModalLayer` and keyboard trap handlers [packages/client/ui-primitives/README.md:28-33]() |
| `MarkdownText`, `CodeBlock` | GFM parser enhanced with KaTeX math and Shiki code highlighting [packages/client/ui-primitives/README.md:12-13]() |
| `JsonTree`, `JsonBlock` | Read-only structured JSON viewers with collapsible nodes [packages/client/ui-primitives/README.md:74-74]() |

Sources: [packages/client/ui-primitives/README.md:43-74]()

## Diagram 1: Natural Language Space to Code Entity Space (UI Rendering)
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RawModelOutput["RawModelTokenStreamAndToolPayload"]
        UserInteraction["BrowserPointerAndKeyboardActions"]
    end

    subgraph "CodeEntitySpace"
        UiPrimitives["@deepseek-ai/dsh-client-ui-primitives\n[packages/client/ui-primitives/README.md:1-13]"]
        MarkdownRenderer["MarkdownTextAndCodeBlock\n[packages/client/ui-primitives/README.md:12-13]"]
        ModalLayer["useModalLayer()\n[packages/client/ui-primitives/README.md:28-33]"]
        FormControls["ButtonAndSwitchAndCheckbox\n[packages/client/ui-primitives/README.md:41-49]"]
    end

    RawModelOutput --> MarkdownRenderer
    UserInteraction --> ModalLayer
    UserInteraction --> FormControls
    FormControls --> UiPrimitives
```
Sources: [packages/client/ui-primitives/README.md:1-49]()

---

## 2. Trajectory Inspection Ledger (`ui-trajectory`)

The `ui-trajectory` package converts linear session event logs into a turn-aware, virtualized inspection matrix [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1-10](), [packages/client/ui-trajectory/README.md:1-13]().

### 2.1 Layout Folding & Data Flow
Raw event nodes, partial tool outputs, and running calls are folded into hierarchical structures via `deriveTrajectoryLayout()` [packages/client/ui-trajectory/src/client/TrajectoryView.tsx:20-22](). Selection, timeline navigation, folding, and search cover the React-visible window, while request numbers and cumulative usage cover the complete resident snapshot [packages/client/ui-trajectory/README.md:34-35]().

Sources: [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1-54](), [packages/client/ui-trajectory/src/client/TrajectoryView.tsx:1-30]()

### 2.2 Table Virtualization & Inspection
- **Virtualization:** Uses `@tanstack/react-virtual` via `useVirtualizer` in `TrajectoryTable` to render only visible items with overscan rows [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:7-53]().
- **Event Kinds:** Categorizes entries into `system`, `user`, `context`, `compacted`, `message`, `tool`, and `subtool`, mapped to dedicated SVG icons [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:55-134]().
- **Detail Panes:** Selecting any row opens a split inspector tab with raw JSON, timing profiles, diffs, and schema inspection [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:172-185]().

Sources: [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1-227](), [packages/client/ui-trajectory/src/client/TrajectoryTable.module.css:1-50]()

Sources for section 2: [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1-227](), [packages/client/ui-trajectory/src/client/TrajectoryView.tsx:1-30](), [packages/client/ui-trajectory/src/client/TrajectoryTable.module.css:1-50]()

---

## 3. Deliverables and Present Cards (`ui-deliverables`)

The `ui-deliverables` package renders the artifacts produced during an agent turn [packages/client/ui-deliverables/README.md:1-15]().

### 3.1 Changed-Files Card & Review Tab
- **Workspace Changes:** Reads server-served summaries of `workspace/changes` announcements [packages/client/ui-deliverables/README.md:41-47]().
- **Interactive Review:** Clicking a changed file opens the `changes-review` sidebar tab, utilizing structured diff patches (`structuredPatch`) with Shiki token highlighting [packages/client/ui-deliverables/README.zh.md:47-51]().
- **Explicit Deliveries:** Parses `present` tool calls (`files: [{ path, description? }]`) to render delivery cards equipped with file-type icons and native open/reveal controls [packages/client/ui-deliverables/README.md:37-40]().

Sources: [packages/client/ui-deliverables/README.md:1-47](), [packages/client/ui-deliverables/README.zh.md:47-54]()

---

## 4. User Questions & Interactive Prompts (`ui-user-questions`)

The `ui-user-questions` package manages interactive user prompt flows, pairing questions with submitted answers and integrating with the agent inbox [packages/client/ui-user-questions/src/client/QuestionComposer.tsx:1-10](). Question rows support inline submission, delayed response tracking, and read-only settlement states [packages/client/ui-user-questions/src/client/QuestionComposer.tsx:1-50]().

Sources: [packages/client/ui-user-questions/src/client/QuestionComposer.tsx:1-50]()

---

## 5. Tool-Call Rendering via `ui-tool`

The `ui-tool` package bridges raw tool executions to structured visualization cards [packages/client/ui-tool/README.md:1-30]().

### 5.1 Rendering Pipeline & Dispatch
- **Tree Resolution:** Decodes nested tool execution trees, including PTC (Programmatic Tool Calling) subcalls [packages/client/ui-tool/README.md:10-13]().
- **Slot Registration:** Dispatches tool view rendering via slot bindings to dedicated tool cards [packages/client/ui-tool/README.md:12-13](). Owning business packages register wire tool names into `tool.call.toolview` [packages/client/ui-tool/README.md:40-48]().

Sources: [packages/client/ui-tool/README.md:1-48]()

## Diagram 2: Natural Language Space to Code Entity Space (Tool & Trajectory Rendering)
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        ToolExecutionResult["ToolExecutionOutputAndArguments"]
        SessionEventLog["AppendOnlySessionEventLog"]
    end

    subgraph "CodeEntitySpace"
        TrajectoryTable["TrajectoryTable\n[packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1-10]"]
        DeriveLayout["deriveTrajectoryLayout()\n[packages/client/ui-trajectory/src/client/TrajectoryView.tsx:20-22]"]
        ToolRow["ToolRow\n[packages/client/ui-tool/src/client/tool/components/ToolRow.tsx:1-10]"]
        CodeProgram["codeProgram()\n[packages/client/ui-trajectory/src/client/code-program.ts:45]"]
    end

    SessionEventLog --> DeriveLayout
    DeriveLayout --> TrajectoryTable
    ToolExecutionResult --> ToolRow
    ToolExecutionResult --> CodeProgram
```
Sources: [packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1-10](), [packages/client/ui-trajectory/src/client/TrajectoryView.tsx:20-22](), [packages/client/ui-tool/src/client/tool/components/ToolRow.tsx:1-10](), [packages/client/ui-trajectory/src/client/code-program.ts:45]()

---

# Page: Settings, Agent Presets & Onboarding

# Settings, Agent Presets & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/tests/agent-preset-authoring.e2e.ts](apps/web/tests/agent-preset-authoring.e2e.ts)
- [apps/web/tests/agent-preset-selection.e2e.ts](apps/web/tests/agent-preset-selection.e2e.ts)
- [apps/web/tests/agent-team-panel.e2e.ts](apps/web/tests/agent-team-panel.e2e.ts)
- [apps/web/tests/default-model.e2e.ts](apps/web/tests/default-model.e2e.ts)
- [apps/web/tests/developer-tools-settings.e2e.ts](apps/web/tests/developer-tools-settings.e2e.ts)
- [apps/web/tests/expected/agent-preset-authoring/section.expected.md](apps/web/tests/expected/agent-preset-authoring/section.expected.md)
- [apps/web/tests/expected/agent-preset-selection/menu.expected.md](apps/web/tests/expected/agent-preset-selection/menu.expected.md)
- [apps/web/tests/expected/declared-reasoning/pointer-menu.expected.md](apps/web/tests/expected/declared-reasoning/pointer-menu.expected.md)
- [apps/web/tests/expected/declared-reasoning/ui.expected.md](apps/web/tests/expected/declared-reasoning/ui.expected.md)
- [apps/web/tests/expected/deepseek-messages-settings/cards.expected.md](apps/web/tests/expected/deepseek-messages-settings/cards.expected.md)
- [apps/web/tests/expected/deepseek-messages-settings/picker.expected.md](apps/web/tests/expected/deepseek-messages-settings/picker.expected.md)
- [apps/web/tests/expected/default-model/search.expected.md](apps/web/tests/expected/default-model/search.expected.md)
- [apps/web/tests/expected/default-model/unselected.expected.md](apps/web/tests/expected/default-model/unselected.expected.md)
- [apps/web/tests/expected/desktop-locale/automatic.expected.md](apps/web/tests/expected/desktop-locale/automatic.expected.md)
- [apps/web/tests/expected/desktop-locale/selected.expected.md](apps/web/tests/expected/desktop-locale/selected.expected.md)
- [apps/web/tests/expected/models-settings/catalog-inputs.expected.md](apps/web/tests/expected/models-settings/catalog-inputs.expected.md)
- [apps/web/tests/expected/models-settings/declared-edit.expected.md](apps/web/tests/expected/models-settings/declared-edit.expected.md)
- [apps/web/tests/expected/models-settings/image-only.expected.md](apps/web/tests/expected/models-settings/image-only.expected.md)
- [apps/web/tests/expected/onboarding-deepseek-config/default-models.expected.md](apps/web/tests/expected/onboarding-deepseek-config/default-models.expected.md)
- [apps/web/tests/expected/onboarding-deepseek-config/models.expected.md](apps/web/tests/expected/onboarding-deepseek-config/models.expected.md)
- [apps/web/tests/expected/plugin-config/official.expected.md](apps/web/tests/expected/plugin-config/official.expected.md)
- [apps/web/tests/expected/plugin-install-registry/installed.expected.md](apps/web/tests/expected/plugin-install-registry/installed.expected.md)
- [apps/web/tests/expected/plugin-install-registry/picker.expected.md](apps/web/tests/expected/plugin-install-registry/picker.expected.md)
- [apps/web/tests/expected/plugin-manager/live-enabled.expected.md](apps/web/tests/expected/plugin-manager/live-enabled.expected.md)
- [apps/web/tests/expected/plugin-manager/manager.expected.md](apps/web/tests/expected/plugin-manager/manager.expected.md)
- [apps/web/tests/expected/plugin-manager/refresh.expected.md](apps/web/tests/expected/plugin-manager/refresh.expected.md)
- [apps/web/tests/expected/settings-chrome/dialog-en.expected.md](apps/web/tests/expected/settings-chrome/dialog-en.expected.md)
- [apps/web/tests/expected/settings-chrome/dialog-no-browser.expected.md](apps/web/tests/expected/settings-chrome/dialog-no-browser.expected.md)
- [apps/web/tests/expected/settings-chrome/dialog.expected.md](apps/web/tests/expected/settings-chrome/dialog.expected.md)
- [apps/web/tests/expected/settings-chrome/plugin-instances.expected.md](apps/web/tests/expected/settings-chrome/plugin-instances.expected.md)
- [apps/web/tests/expected/settings-chrome/plugins.expected.md](apps/web/tests/expected/settings-chrome/plugins.expected.md)
- [apps/web/tests/model-menu-observer.e2e.ts](apps/web/tests/model-menu-observer.e2e.ts)
- [apps/web/tests/models-settings.e2e.ts](apps/web/tests/models-settings.e2e.ts)
- [apps/web/tests/onboarding-deepseek-config.e2e.ts](apps/web/tests/onboarding-deepseek-config.e2e.ts)
- [apps/web/tests/plugin-install-registry.e2e.ts](apps/web/tests/plugin-install-registry.e2e.ts)
- [apps/web/tests/plugin-manager.e2e.ts](apps/web/tests/plugin-manager.e2e.ts)
- [apps/web/tests/settings-chrome.e2e.ts](apps/web/tests/settings-chrome.e2e.ts)
- [docs/subsystems/plan.i18n.yaml](docs/subsystems/plan.i18n.yaml)
- [docs/subsystems/plan.md](docs/subsystems/plan.md)
- [docs/subsystems/plan.zh.md](docs/subsystems/plan.zh.md)
- [packages/client/ui-agent-preset/README.i18n.yaml](packages/client/ui-agent-preset/README.i18n.yaml)
- [packages/client/ui-agent-preset/README.md](packages/client/ui-agent-preset/README.md)
- [packages/client/ui-agent-preset/README.zh.md](packages/client/ui-agent-preset/README.zh.md)
- [packages/client/ui-agent-preset/src/client/AgentPresetSeat.tsx](packages/client/ui-agent-preset/src/client/AgentPresetSeat.tsx)
- [packages/client/ui-agent-preset/src/client/AgentPresetSection.module.css](packages/client/ui-agent-preset/src/client/AgentPresetSection.module.css)
- [packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx](packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx)
- [packages/client/ui-agent-preset/src/client/index.ts](packages/client/ui-agent-preset/src/client/index.ts)
- [packages/client/ui-agent-preset/src/client/locales.ts](packages/client/ui-agent-preset/src/client/locales.ts)
- [packages/client/ui-agent-preset/src/client/seat-store.ts](packages/client/ui-agent-preset/src/client/seat-store.ts)
- [packages/client/ui-agent-preset/src/client/section-store.ts](packages/client/ui-agent-preset/src/client/section-store.ts)
- [packages/client/ui-agent-preset/src/client/settings-store.ts](packages/client/ui-agent-preset/src/client/settings-store.ts)
- [packages/client/ui-agent-preset/tests/apply.client.spec.ts](packages/client/ui-agent-preset/tests/apply.client.spec.ts)
- [packages/client/ui-agent-preset/tests/components.client.spec.tsx](packages/client/ui-agent-preset/tests/components.client.spec.tsx)
- [packages/client/ui-agent-preset/tests/section-store.client.spec.ts](packages/client/ui-agent-preset/tests/section-store.client.spec.ts)
- [packages/client/ui-agent-preset/tests/section.client.spec.tsx](packages/client/ui-agent-preset/tests/section.client.spec.tsx)
- [packages/client/ui-agent-preset/tests/settings-store.client.spec.ts](packages/client/ui-agent-preset/tests/settings-store.client.spec.ts)
- [packages/client/ui-agent-team/README.i18n.yaml](packages/client/ui-agent-team/README.i18n.yaml)
- [packages/client/ui-agent-team/README.md](packages/client/ui-agent-team/README.md)
- [packages/client/ui-agent-team/README.zh.md](packages/client/ui-agent-team/README.zh.md)
- [packages/client/ui-agent-team/src/client/TeamModeToggle.tsx](packages/client/ui-agent-team/src/client/TeamModeToggle.tsx)
- [packages/client/ui-agent-team/tests/team-mode.client.spec.tsx](packages/client/ui-agent-team/tests/team-mode.client.spec.tsx)
- [packages/client/ui-model-selection/README.i18n.yaml](packages/client/ui-model-selection/README.i18n.yaml)
- [packages/client/ui-model-selection/README.md](packages/client/ui-model-selection/README.md)
- [packages/client/ui-model-selection/README.zh.md](packages/client/ui-model-selection/README.zh.md)
- [packages/client/ui-model-selection/src/client/ModelSelect.module.css](packages/client/ui-model-selection/src/client/ModelSelect.module.css)
- [packages/client/ui-model-selection/src/client/ModelSelect.tsx](packages/client/ui-model-selection/src/client/ModelSelect.tsx)
- [packages/client/ui-model-selection/src/client/catalog.ts](packages/client/ui-model-selection/src/client/catalog.ts)
- [packages/client/ui-model-selection/src/client/directory.ts](packages/client/ui-model-selection/src/client/directory.ts)
- [packages/client/ui-model-selection/src/client/index.ts](packages/client/ui-model-selection/src/client/index.ts)
- [packages/client/ui-model-selection/src/client/locales.ts](packages/client/ui-model-selection/src/client/locales.ts)
- [packages/client/ui-model-selection/src/client/service.ts](packages/client/ui-model-selection/src/client/service.ts)
- [packages/client/ui-model-selection/src/client/slots.ts](packages/client/ui-model-selection/src/client/slots.ts)
- [packages/client/ui-model-selection/tests/browser-plugin.client.spec.ts](packages/client/ui-model-selection/tests/browser-plugin.client.spec.ts)
- [packages/client/ui-model-selection/tests/expected/unselected-model.txt](packages/client/ui-model-selection/tests/expected/unselected-model.txt)
- [packages/client/ui-model-selection/tests/model-select.client.spec.tsx](packages/client/ui-model-selection/tests/model-select.client.spec.tsx)
- [packages/client/ui-plugin-manager/README.i18n.yaml](packages/client/ui-plugin-manager/README.i18n.yaml)
- [packages/client/ui-plugin-manager/README.md](packages/client/ui-plugin-manager/README.md)
- [packages/client/ui-plugin-manager/README.zh.md](packages/client/ui-plugin-manager/README.zh.md)
- [packages/client/ui-plugin-manager/src/client/PluginManagerPage.module.css](packages/client/ui-plugin-manager/src/client/PluginManagerPage.module.css)
- [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx](packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx)
- [packages/client/ui-plugin-manager/src/client/locales.ts](packages/client/ui-plugin-manager/src/client/locales.ts)
- [packages/client/ui-plugin-manager/src/client/manager-store.ts](packages/client/ui-plugin-manager/src/client/manager-store.ts)
- [packages/client/ui-plugin-manager/src/client/presentation.ts](packages/client/ui-plugin-manager/src/client/presentation.ts)
- [packages/client/ui-plugin-manager/tests/components.client.spec.tsx](packages/client/ui-plugin-manager/tests/components.client.spec.tsx)
- [packages/client/ui-plugin-manager/tests/manager-store.client.spec.ts](packages/client/ui-plugin-manager/tests/manager-store.client.spec.ts)
- [packages/client/ui-settings-account/README.i18n.yaml](packages/client/ui-settings-account/README.i18n.yaml)
- [packages/client/ui-settings-account/README.md](packages/client/ui-settings-account/README.md)
- [packages/client/ui-settings-account/README.zh.md](packages/client/ui-settings-account/README.zh.md)
- [packages/client/ui-settings-account/src/client/AccountMenu.module.css](packages/client/ui-settings-account/src/client/AccountMenu.module.css)
- [packages/client/ui-settings-account/src/client/AccountMenu.tsx](packages/client/ui-settings-account/src/client/AccountMenu.tsx)
- [packages/client/ui-settings-account/src/client/AccountSection.tsx](packages/client/ui-settings-account/src/client/AccountSection.tsx)
- [packages/client/ui-settings-account/src/client/SignOutDialog.tsx](packages/client/ui-settings-account/src/client/SignOutDialog.tsx)
- [packages/client/ui-settings-account/src/client/index.ts](packages/client/ui-settings-account/src/client/index.ts)
- [packages/client/ui-settings-account/src/client/locales.ts](packages/client/ui-settings-account/src/client/locales.ts)
- [packages/client/ui-settings-account/tests/account.client.spec.tsx](packages/client/ui-settings-account/tests/account.client.spec.tsx)
- [packages/client/ui-settings-account/tests/apply.client.spec.ts](packages/client/ui-settings-account/tests/apply.client.spec.ts)
- [packages/client/ui-settings-account/tests/expected/account-en.txt](packages/client/ui-settings-account/tests/expected/account-en.txt)
- [packages/client/ui-settings-account/tests/expected/account-zh.txt](packages/client/ui-settings-account/tests/expected/account-zh.txt)
- [packages/client/ui-settings-account/tests/expected/bonus-en.txt](packages/client/ui-settings-account/tests/expected/bonus-en.txt)
- [packages/client/ui-settings-account/tests/expected/details-en.txt](packages/client/ui-settings-account/tests/expected/details-en.txt)
- [packages/client/ui-settings-account/tests/expected/details-zh.txt](packages/client/ui-settings-account/tests/expected/details-zh.txt)
- [packages/client/ui-settings-account/tests/expected/profile-before-balance.txt](packages/client/ui-settings-account/tests/expected/profile-before-balance.txt)
- [packages/client/ui-settings-models/README.i18n.yaml](packages/client/ui-settings-models/README.i18n.yaml)
- [packages/client/ui-settings-models/README.md](packages/client/ui-settings-models/README.md)
- [packages/client/ui-settings-models/README.zh.md](packages/client/ui-settings-models/README.zh.md)
- [packages/client/ui-settings-models/src/client/CustomProviderCard.tsx](packages/client/ui-settings-models/src/client/CustomProviderCard.tsx)
- [packages/client/ui-settings-models/src/client/DeepSeekModelsEditor.tsx](packages/client/ui-settings-models/src/client/DeepSeekModelsEditor.tsx)
- [packages/client/ui-settings-models/src/client/ModelListEditor.tsx](packages/client/ui-settings-models/src/client/ModelListEditor.tsx)
- [packages/client/ui-settings-models/src/client/ModelReasoningEfforts.tsx](packages/client/ui-settings-models/src/client/ModelReasoningEfforts.tsx)
- [packages/client/ui-settings-models/src/client/ModelRow.tsx](packages/client/ui-settings-models/src/client/ModelRow.tsx)
- [packages/client/ui-settings-models/src/client/ModelsSection.module.css](packages/client/ui-settings-models/src/client/ModelsSection.module.css)
- [packages/client/ui-settings-models/src/client/ModelsSection.tsx](packages/client/ui-settings-models/src/client/ModelsSection.tsx)
- [packages/client/ui-settings-models/src/client/ProviderEditor.tsx](packages/client/ui-settings-models/src/client/ProviderEditor.tsx)
- [packages/client/ui-settings-models/src/client/locales.ts](packages/client/ui-settings-models/src/client/locales.ts)
- [packages/client/ui-settings-models/src/client/useModelRows.ts](packages/client/ui-settings-models/src/client/useModelRows.ts)
- [packages/client/ui-settings-models/tests/components.client.spec.tsx](packages/client/ui-settings-models/tests/components.client.spec.tsx)
- [packages/client/ui-settings-models/tests/model-order.client.spec.tsx](packages/client/ui-settings-models/tests/model-order.client.spec.tsx)
- [packages/client/ui-settings-models/tests/model-reasoning-efforts.client.spec.tsx](packages/client/ui-settings-models/tests/model-reasoning-efforts.client.spec.tsx)
- [packages/client/ui-settings-models/tests/provider-form.client.spec.tsx](packages/client/ui-settings-models/tests/provider-form.client.spec.tsx)
- [packages/client/ui-settings-plugin-inventory/README.i18n.yaml](packages/client/ui-settings-plugin-inventory/README.i18n.yaml)
- [packages/client/ui-settings-plugin-inventory/README.md](packages/client/ui-settings-plugin-inventory/README.md)
- [packages/client/ui-settings-plugin-inventory/README.zh.md](packages/client/ui-settings-plugin-inventory/README.zh.md)
- [packages/client/ui-settings-plugin-inventory/src/client/PluginInventorySettingsTab.module.css](packages/client/ui-settings-plugin-inventory/src/client/PluginInventorySettingsTab.module.css)
- [packages/client/ui-settings-plugin-inventory/src/client/PluginInventorySettingsTab.tsx](packages/client/ui-settings-plugin-inventory/src/client/PluginInventorySettingsTab.tsx)
- [packages/client/ui-settings-plugin-inventory/src/client/locales.ts](packages/client/ui-settings-plugin-inventory/src/client/locales.ts)
- [packages/client/ui-settings-plugin-inventory/tests/components.client.spec.tsx](packages/client/ui-settings-plugin-inventory/tests/components.client.spec.tsx)
- [packages/credentials/deepseek-account/src/types.ts](packages/credentials/deepseek-account/src/types.ts)
- [packages/interaction/user-questions/package.json](packages/interaction/user-questions/package.json)
- [packages/plan/plan-mode/README.i18n.yaml](packages/plan/plan-mode/README.i18n.yaml)
- [packages/plan/plan-mode/README.md](packages/plan/plan-mode/README.md)
- [packages/plan/plan-mode/README.zh.md](packages/plan/plan-mode/README.zh.md)
- [packages/plan/plan-mode/package.json](packages/plan/plan-mode/package.json)
- [packages/plan/plan-mode/src/error.ts](packages/plan/plan-mode/src/error.ts)
- [packages/plan/plan-mode/src/index.ts](packages/plan/plan-mode/src/index.ts)
- [packages/plan/plan-mode/tests/initialization.spec.ts](packages/plan/plan-mode/tests/initialization.spec.ts)
- [packages/plan/plan-mode/tests/plan-mode.spec.ts](packages/plan/plan-mode/tests/plan-mode.spec.ts)
- [packages/plan/plan-mode/tsconfig.json](packages/plan/plan-mode/tsconfig.json)

</details>



This page provides a comprehensive technical overview of the user settings interface, agent preset authoring system, the plugin manager page, onboarding flows, model selection, and plan mode control in DeepSeek Harness (`dsh`). It covers the architecture and code entities involved in presenting and managing application settings (models, account, general preferences, plugins), preset configurations, session plan modes, and the settings chrome.

---

## Settings UI & General Chrome

The settings UI is structured as a modular shell where multiple feature areas register cards and controls. The main shell module resides in the `ui-settings-general` package. It manages the overall settings modal frame, navigation tabs, and anchors the onboarding and plan mode ledgers.

### Settings Shell Architecture

- **Hosting & Slots**: The settings UI mounts into the sidebar’s `sidebar.settings` slot.
- **Ledger Structure**:
  - **`settings.section` ledger**: Renders the side navigation sections for different settings categories.
  - **`settings.general.item` slot**: Hosts individual preference controls such as toggles, input fields, and selectors.
  - **`settings.onboarding` ledger**: Drives the sequential onboarding flow UI steps.
- **Host RPC Integration**: Privileged actions invoke Host RPC calls (`settings/openSettingsDocument`) to open host-side YAML configuration files during local development or loopback mode [apps/web/tests/settings-chrome.e2e.ts:98-126]().
- **E2E Validation**: The `apps/web/tests/settings-chrome.e2e.ts` test ensures modal open/close flows, navigation among settings sections, and preference interactions [apps/web/tests/settings-chrome.e2e.ts:71-131]().

### Mirror and Scoped Views

- **SettingsDescribeMirror**: Subscribes once to the host's settings describe API to cache the entire settings catalog and current values, reducing repeated RPC calls [packages/client/ui-plugin-manager/tests/components.client.spec.tsx:9-9]().
- **SettingsScopeController**: Creates filtered, scoped settings views by namespace (e.g., agent-presets), enabling fine-grained UI binding and editing [packages/client/ui-plugin-manager/tests/components.client.spec.tsx:9-9]().
- **Write Synchronization**: Uses revision fences to serialize write operations and avoid conflicting updates. Upon conflict detection, the mirror updates and reloads UI views [packages/client/ui-plugin-manager/tests/components.client.spec.tsx:9-9]().

### Language Preference

- **LocaleRuntime** manages UI localization strings [packages/client/ui-plugin-manager/tests/components.client.spec.tsx:6-6]().
- Language preference is resolved from multiple sources including browser settings and host overrides [apps/web/tests/plugin-manager.e2e.ts:68-82]().
- UI updates the `<html lang>` attribute dynamically for accessibility and compliance [apps/web/tests/plugin-manager.e2e.ts:68-70]().
- Locale bindings are injected into UI packages to localize controls and text [packages/client/ui-plugin-manager/src/client/locales.ts:1-30]().

Sources:
- [packages/client/ui-plugin-manager/tests/components.client.spec.tsx:6-10]()
- [packages/client/ui-plugin-manager/src/client/locales.ts:1-30]()
- [apps/web/tests/plugin-manager.e2e.ts:68-82]()
- [apps/web/tests/settings-chrome.e2e.ts:71-131]()

---

## Agent Preset Authoring (`ui-agent-preset`)

Agent presets define agent runtime compositions: plugins, tools, skills, and prompts configured for sessions. Presets are immutable once bound to running sessions.

### Core Concepts & User Interaction

- **Preset Storage**: Each preset is backed by a directory containing composition YAML (`agent.cordis.yml`) [apps/web/tests/agent-preset-selection.e2e.ts:1-12]().
- **UI**: The preset roster lists system presets and user-created custom copies [apps/web/tests/agent-preset-selection.e2e.ts:1-12]().
- **Authoring**: Duplication of existing presets is supported via UI. Editing occurs on the preset directory YAML via native editor opened through RPC [apps/web/tests/agent-preset-selection.e2e.ts:1-12]().
- **Default Preset**: Users can configure a default preset for new sessions, stored persistently in the `agent-presets` settings namespace [apps/web/tests/agent-preset-selection.e2e.ts:1-12]().

### Key Code Components

| Feature | Entity & Location | Description |
| :-------------------------------- | :------------------------------------------------------------------------------------------------------ | :---------------------------------------------------------------- |
| Roster Management | `AgentPresetSectionController` <br/>[packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx]() | Loads, manages, allows copy/delete dialogs, default toggle. |
| Copy Dialog Validation | `draftBlocker` validation rules in section store <br/>[packages/client/ui-agent-preset/src/client/seat-store.ts]() | Client-side validity and uniqueness checks for new preset IDs. |
| Default Preset Persistence | `writeDefaultPreset()` <br/>[packages/client/ui-agent-preset/src/client/settings-store.ts]() | Writes default preset `id` to host user settings storage. |
| Main UI Component | `AgentPresetSection` React component <br/>[packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx]() | Presents list, dialogs, copy/create UI for presets. |
| Session-global Preset Chooser | `AgentPresetSeatController` <br/>[packages/client/ui-agent-preset/src/client/AgentPresetSeat.tsx]() | Controls preset selection chip on new session screen and header. |

Sources:
- [packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx]()
- [packages/client/ui-agent-preset/src/client/seat-store.ts]()
- [packages/client/ui-agent-preset/src/client/settings-store.ts]()
- [packages/client/ui-agent-preset/src/client/AgentPresetSeat.tsx]()
- [apps/web/tests/agent-preset-selection.e2e.ts:1-30]()

---

## Plugin Manager Page (`ui-plugin-manager`)

The plugin manager UI (`ui-plugin-manager`) provides interactive management for plugin bundles, their component rows, and plugin configuration pages [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:1-9]().

### Key Features

- **Bundle Listings**: Shows installed bundles and official bundles shipped with the installation that can be enabled or disabled [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:100-135]().

- **Registry Probing**:
  - Probes various npm registries (e.g., official npm registry and Chinese mirror `npmmirror`) in parallel [packages/client/ui-plugin-manager/README.md:51-53]() [packages/client/ui-plugin-manager/src/client/locales.ts:90-100]().
  - Uses HTTPS pings with race conditions; the first successful response selects the preferred registry [packages/client/ui-plugin-manager/README.md:51-53]().
  - Cache and timeout configuration optimizes UX during first use [packages/client/ui-plugin-manager/README.md:53-53]().

- **Installation Flow**:
  - Accepts package names, Git addresses, tarballs, or local directory paths [packages/client/ui-plugin-manager/README.md:54-55]() [packages/client/ui-plugin-manager/src/client/locales.ts:74-78]().
  - Performs spec inspection via Host RPC (`pluginManager.inspect`) to validate install targets [packages/client/ui-plugin-manager/src/client/manager-store.ts:135-145]().
  - Integrates with `pnpm` for package management [packages/client/ui-plugin-manager/README.md:54-55]().
  - Displays install progress and deferred authorization for build scripts [packages/client/ui-plugin-manager/README.md:54-55]().
  - Handles cancellation, rollbacks, and retries with clear UI feedback [packages/client/ui-plugin-manager/README.md:56-58]().

- **Component Row Toggling**:
  - Each bundle contains multiple plugin "rows" that can be enabled or disabled individually [packages/client/ui-plugin-manager/README.md:68-69]().
  - Toggling writes patch overrides to the user profile (`cordis.patch.yml`) [packages/client/ui-plugin-manager/README.md:68-69]().
  - UI reflects fiber loading states from the host: `pending`, `loading`, `active`, `failed`, `unloading` [packages/client/ui-plugin-manager/src/client/locales.ts:59-64]().
  - Includes filtering, sorting, statuses, and badges for clarity [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:50-70]().

Sources:
- [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:1-135]()
- [packages/client/ui-plugin-manager/README.md:30-58]()
- [packages/client/ui-plugin-manager/src/client/manager-store.ts:1-145]()
- [packages/client/ui-plugin-manager/src/client/locales.ts:1-100]()

---

## Onboarding Flow

Onboarding in DeepSeek Harness is implemented as a dedicated ledger-driven UI flow, mounted in the settings system [packages/client/ui-settings-account/README.md:30-31]() [packages/client/ui-settings-account/README.zh.md:30-31]().

### Behavior and Features

- Only one onboarding UI step is shown at a time, controlled by the `settings.onboarding` ledger [packages/client/ui-settings-account/README.md:30-31]() [packages/client/ui-settings-account/README.zh.md:30-31]().
- While onboarding is active, the main UI (`app-root`) is made inert to prevent background interactions [packages/client/ui-settings-account/README.md:30-31]() [packages/client/ui-settings-account/README.zh.md:30-31]().
- Onboarding progress is persisted using public settings, enabling multi-session and deployment-wide continuity [packages/client/ui-settings-account/README.md:30-31]() [packages/client/ui-settings-account/README.zh.md:30-31]().
- Typical onboarding includes versioned welcome dialogs, initial configuration prompts (such as API credential input), and readiness checks [packages/client/ui-settings-account/README.md:30-31]() [packages/client/ui-settings-account/README.zh.md:30-31]().

### Desktop Onboarding

The `ui-settings-account` package handles the Desktop onboarding flow [packages/client/ui-settings-account/README.md:28-29]().

- **Activation**: Enabled when Desktop preload detects stored account credentials [packages/client/ui-settings-account/README.md:60-60]().
- **Persistence**: Progress is stored in local Host settings, not Platform account, allowing resumption after restart [packages/client/ui-settings-account/README.md:60-60]().
- **API Key Handling**: If an API Key is configured but not logged in, the onboarding flow is bypassed [packages/client/ui-settings-account/README.md:62-63]().
- **Steps**: Includes a welcome page, credit page (with top-up options), and usage preference questions [packages/client/ui-settings-account/README.md:64-65]().

Sources:
- [packages/client/ui-settings-account/README.md:1-116]()
- [packages/client/ui-settings-account/README.zh.md:1-77]()

---

## Model Selection & Settings

Model selection is a critical part of configuring agent behavior, allowing users to choose which LLM powers their sessions.

### UI Component (`ui-model-selection`)

The `ui-model-selection` package provides the `ModelSelect` React component for model selection [packages/client/ui-model-selection/src/client/ModelSelect.tsx]().

- **Purpose**: Allows users to choose an LLM from available providers.
- **Integration**: Typically used within agent preset configuration or session creation flows.
- **E2E Testing**: `apps/web/tests/models-settings.e2e.ts` includes tests for model selection within the settings UI.

### Model Settings (`ui-settings-models`)

The `ui-settings-models` package provides the settings page for configuring LLM providers and models.

- **Provider Configuration**: Users can add and manage API keys for various LLM providers (e.g., DeepSeek, OpenAI) [packages/client/ui-settings-models/README.md:14-15]().
- **Model Management**: Displays available models, their capabilities, and allows enabling/disabling them [packages/client/ui-settings-models/README.md:16-17]().

Sources:
- [packages/client/ui-model-selection/src/client/ModelSelect.tsx]()
- [packages/client/ui-settings-models/README.md:1-20]()
- [apps/web/tests/models-settings.e2e.ts]()

---

## Plan Mode Control

Plan mode introduces a structured interaction pattern where the agent first produces a plan before executing any tools or code.

### Functional Overview

- Implements a system prompt injection phase for plan guidance owned by deployment policies.
- Tools execution is filtered based on session events tagged with `plan/mode`.
- State updates for plan mode (entering, blocking, exiting) are appended to the session event log for persistence and resumption.
- The exit plan mode tool displays the plan content and prompts for user approval before continuing execution.

Sources:
- [apps/web/tests/agent-preset-selection.e2e.ts:1-30]()

---

## Architecture Diagrams

### System Architecture: Settings, Presets, and Onboarding

Bridging Natural Language User Interactions to Code Entities in Settings, Agent Presets, Plugin Management, and Onboarding:

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    USettings["User opens Settings UI"]
    UOnboard["User starts Onboarding"]
    UPresets["User manages Agent Presets"]
    UPlugins["User manages Plugin Bundles"]
    UModels["User configures Models"]
  end

  subgraph "Code_Entity_Space"
    SettingsShell["ui-settings-general Shell"]
    OnboardingLedger["settings.onboarding Ledger\n(ui-settings-account)"]
    AgentPresetSection["AgentPresetSection component\npackages/client/ui-agent-preset/src/client/AgentPresetSection.tsx"]
    PluginManagerPage["PluginManagerPage component\npackages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx"]
    ManagerStore["PluginManagerController\npackages/client/ui-plugin-manager/src/client/manager-store.ts"]
    SettingsMirror["SettingsDescribeMirror"]
    ModelSettings["ui-settings-models"]
    ModelSelect["ModelSelect component\npackages/client/ui-model-selection/src/client/ModelSelect.tsx"]
  end

  subgraph "Host_Persistence_Space"
    SettingsFile["Host settings.yaml"]
    PresetDirs["Agent Preset directories"]
    HostRPC["Host RPC endpoints"]
    ModelConfig["Model Configuration"]
  end

  USettings --> SettingsShell
  SettingsShell --> SettingsMirror
  SettingsMirror --> SettingsFile
  SettingsShell --> OnboardingLedger
  SettingsShell --> AgentPresetSection
  SettingsShell --> PluginManagerPage
  SettingsShell --> ModelSettings
  AgentPresetSection --> HostRPC
  PluginManagerPage --> ManagerStore
  ManagerStore --> HostRPC
  ModelSettings --> HostRPC
  ModelSettings --> ModelConfig
  ModelSelect --> ModelConfig

  UOnboard --> OnboardingLedger
  UPresets --> AgentPresetSection
  UPlugins --> PluginManagerPage
  UModels --> ModelSettings
  UModels --> ModelSelect
```

Sources:
- [packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx]()
- [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx]()
- [packages/client/ui-plugin-manager/src/client/manager-store.ts]()
- [packages/client/ui-settings-account/README.md]()
- [packages/client/ui-settings-models/README.md]()
- [packages/client/ui-model-selection/src/client/ModelSelect.tsx]()

### Sequence Diagram: Agent Preset Duplication & Management

Browser-host interaction flow when duplicating an agent preset and opening its folder:

```mermaid
sequenceDiagram
  participant User as "User(UI)"
  participant Section as "AgentPresetSection"
  participant Controller as "AgentPresetSectionController"
  participant Host as "Host(Node.js)"
  participant FS as "FileSystem"

  User->>Section: "Click Duplicate on preset from"
  Section->>Controller: "beginCopy(fromId)"
  Controller->>Section: "update copy dialog state"
  User->>Section: "Enter new id and name"
  Section->>Controller: "confirmCopy()"
  Controller->>Host: "RPC agentPresets.duplicate(id, from)"
  Host->>FS: "clone preset directory"
  Host-->>Controller: "success"
  Controller->>Controller: "refresh roster with load()"
  Controller->>Section: "update state and refresh UI"
  User->>Section: "Click Open Folder"
  Section->>Controller: "openLocation(id)"
  Controller->>Host: "RPC agentPresets.openDocument(id)"
  Host->>FS: "Open native editor to preset directory"
```

Sources:
- [packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx]()
- [apps/web/tests/agent-preset-selection.e2e.ts]()

---

### Sources

- [apps/web/tests/agent-preset-selection.e2e.ts:1-76]()
- [apps/web/tests/models-settings.e2e.ts]()
- [apps/web/tests/plugin-manager.e2e.ts:68-82]()
- [apps/web/tests/settings-chrome.e2e.ts:71-131]()
- [packages/client/ui-agent-preset/src/client/AgentPresetSection.tsx]()
- [packages/client/ui-agent-preset/src/client/seat-store.ts]()
- [packages/client/ui-agent-preset/src/client/settings-store.ts]()
- [packages/client/ui-agent-preset/src/client/AgentPresetSeat.tsx]()
- [packages/client/ui-model-selection/src/client/ModelSelect.tsx]()
- [packages/client/ui-plugin-manager/README.md:1-58]()
- [packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:1-135]()
- [packages/client/ui-plugin-manager/src/client/locales.ts:1-100]()
- [packages/client/ui-plugin-manager/src/client/manager-store.ts:1-145]()
- [packages/client/ui-plugin-manager/tests/components.client.spec.tsx:6-10]()
- [packages/client/ui-settings-account/README.md:1-116]()
- [packages/client/ui-settings-account/README.zh.md:1-77]()
- [packages/client/ui-settings-models/README.md:1-20]()

---

# Page: Desktop App & Web Shell Packaging

# Desktop App & Web Shell Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.i18n.yaml](.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md](.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md)
- [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.zh.md](.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.zh.md)
- [.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.i18n.yaml](.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.md](.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.md)
- [.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.zh.md](.agents/notes/implemented/architecture/2026-09-19-window-drag-coverage-contract.zh.md)
- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/workflows/desktop-publish.yml](.github/workflows/desktop-publish.yml)
- [.github/workflows/desktop-rollout.yml](.github/workflows/desktop-rollout.yml)
- [.github/workflows/macos-intel-package.yml](.github/workflows/macos-intel-package.yml)
- [.github/workflows/macos-package.yml](.github/workflows/macos-package.yml)
- [.github/workflows/windows-package.yml](.github/workflows/windows-package.yml)
- [apps/desktop-host/package.json](apps/desktop-host/package.json)
- [apps/desktop-host/src/index.ts](apps/desktop-host/src/index.ts)
- [apps/desktop-publisher/src/desktop-publish-config.ts](apps/desktop-publisher/src/desktop-publish-config.ts)
- [apps/desktop-publisher/src/publish-desktop-rollout-ci.ts](apps/desktop-publisher/src/publish-desktop-rollout-ci.ts)
- [apps/desktop-publisher/src/publish-website-ci.ts](apps/desktop-publisher/src/publish-website-ci.ts)
- [apps/desktop-publisher/tests/desktop-publish-config.spec.ts](apps/desktop-publisher/tests/desktop-publish-config.spec.ts)
- [apps/desktop-publisher/tests/publish-website-ci.spec.ts](apps/desktop-publisher/tests/publish-website-ci.spec.ts)
- [apps/desktop/.env.macos.example](apps/desktop/.env.macos.example)
- [apps/desktop/.env.windows.example](apps/desktop/.env.windows.example)
- [apps/desktop/README.i18n.yaml](apps/desktop/README.i18n.yaml)
- [apps/desktop/README.md](apps/desktop/README.md)
- [apps/desktop/README.zh.md](apps/desktop/README.zh.md)
- [apps/desktop/config/publishing/macos/production.json.example](apps/desktop/config/publishing/macos/production.json.example)
- [apps/desktop/config/publishing/windows/production.json.example](apps/desktop/config/publishing/windows/production.json.example)
- [apps/desktop/electron-builder.config.d.mts](apps/desktop/electron-builder.config.d.mts)
- [apps/desktop/electron-builder.config.mjs](apps/desktop/electron-builder.config.mjs)
- [apps/desktop/packaging/README.i18n.yaml](apps/desktop/packaging/README.i18n.yaml)
- [apps/desktop/packaging/README.md](apps/desktop/packaging/README.md)
- [apps/desktop/packaging/README.zh.md](apps/desktop/packaging/README.zh.md)
- [apps/desktop/publishing/ci/README.i18n.yaml](apps/desktop/publishing/ci/README.i18n.yaml)
- [apps/desktop/publishing/ci/README.md](apps/desktop/publishing/ci/README.md)
- [apps/desktop/publishing/ci/README.zh.md](apps/desktop/publishing/ci/README.zh.md)
- [apps/desktop/scripts/archive-desktop-ci.ts](apps/desktop/scripts/archive-desktop-ci.ts)
- [apps/desktop/scripts/desktop-package-environment.d.mts](apps/desktop/scripts/desktop-package-environment.d.mts)
- [apps/desktop/scripts/desktop-package-environment.mjs](apps/desktop/scripts/desktop-package-environment.mjs)
- [apps/desktop/scripts/desktop-publication-summary.ts](apps/desktop/scripts/desktop-publication-summary.ts)
- [apps/desktop/scripts/electron-builder-config.mjs](apps/desktop/scripts/electron-builder-config.mjs)
- [apps/desktop/scripts/package-target.ts](apps/desktop/scripts/package-target.ts)
- [apps/desktop/scripts/publish-desktop-ci.ts](apps/desktop/scripts/publish-desktop-ci.ts)
- [apps/desktop/scripts/smoke-packaged-runtime.ts](apps/desktop/scripts/smoke-packaged-runtime.ts)
- [apps/desktop/src/host-process.ts](apps/desktop/src/host-process.ts)
- [apps/desktop/src/locale.ts](apps/desktop/src/locale.ts)
- [apps/desktop/src/main.ts](apps/desktop/src/main.ts)
- [apps/desktop/src/welcome-backend.ts](apps/desktop/src/welcome-backend.ts)
- [apps/desktop/tests/desktop-package-environment.spec.ts](apps/desktop/tests/desktop-package-environment.spec.ts)
- [apps/desktop/tests/desktop-publication-preflight.spec.ts](apps/desktop/tests/desktop-publication-preflight.spec.ts)
- [apps/desktop/tests/desktop-publication-summary.spec.ts](apps/desktop/tests/desktop-publication-summary.spec.ts)
- [apps/desktop/tests/desktop-publish-preflight.spec.ts](apps/desktop/tests/desktop-publish-preflight.spec.ts)
- [apps/desktop/tests/desktop-rollout.spec.ts](apps/desktop/tests/desktop-rollout.spec.ts)
- [apps/desktop/tests/expected/publication-mac-arm64.md](apps/desktop/tests/expected/publication-mac-arm64.md)
- [apps/desktop/tests/expected/publication-production-website.md](apps/desktop/tests/expected/publication-production-website.md)
- [apps/desktop/tests/expected/publication-production.md](apps/desktop/tests/expected/publication-production.md)
- [apps/desktop/tests/expected/publication-win-x64.md](apps/desktop/tests/expected/publication-win-x64.md)
- [apps/desktop/tests/host-process.spec.ts](apps/desktop/tests/host-process.spec.ts)
- [apps/desktop/tests/installer-packaging.spec.ts](apps/desktop/tests/installer-packaging.spec.ts)
- [apps/desktop/tests/macos-signature.spec.ts](apps/desktop/tests/macos-signature.spec.ts)
- [apps/desktop/tests/main-startup.spec.ts](apps/desktop/tests/main-startup.spec.ts)
- [apps/desktop/tests/package-target-stages.spec.ts](apps/desktop/tests/package-target-stages.spec.ts)
- [apps/desktop/tests/preload.e2e.ts](apps/desktop/tests/preload.e2e.ts)
- [apps/desktop/tests/retain-desktop-ci.spec.ts](apps/desktop/tests/retain-desktop-ci.spec.ts)
- [apps/desktop/tests/welcome-host.spec.ts](apps/desktop/tests/welcome-host.spec.ts)
- [apps/desktop/tests/welcome-startup.spec.ts](apps/desktop/tests/welcome-startup.spec.ts)
- [apps/web/tests/markdown-cjk-strong.e2e.ts](apps/web/tests/markdown-cjk-strong.e2e.ts)
- [packages/client/ui-renderer/tests/ui-renderer.client.spec.tsx](packages/client/ui-renderer/tests/ui-renderer.client.spec.tsx)
- [packages/client/ui-settings-general/README.i18n.yaml](packages/client/ui-settings-general/README.i18n.yaml)
- [packages/client/ui-settings-general/README.md](packages/client/ui-settings-general/README.md)
- [packages/client/ui-settings-general/README.zh.md](packages/client/ui-settings-general/README.zh.md)
- [packages/client/ui-settings-general/package.json](packages/client/ui-settings-general/package.json)
- [packages/client/ui-settings-general/src/client/DesktopUpdateIndicator.module.css](packages/client/ui-settings-general/src/client/DesktopUpdateIndicator.module.css)
- [packages/client/ui-settings-general/src/client/DesktopUpdateIndicator.tsx](packages/client/ui-settings-general/src/client/DesktopUpdateIndicator.tsx)
- [packages/client/ui-settings-general/src/client/SettingsRoot.module.css](packages/client/ui-settings-general/src/client/SettingsRoot.module.css)
- [packages/client/ui-settings-general/src/client/SettingsRoot.tsx](packages/client/ui-settings-general/src/client/SettingsRoot.tsx)
- [packages/client/ui-settings-general/src/client/index.ts](packages/client/ui-settings-general/src/client/index.ts)
- [packages/client/ui-settings-general/src/client/locales.ts](packages/client/ui-settings-general/src/client/locales.ts)
- [packages/client/ui-settings-general/src/client/shell-contract.ts](packages/client/ui-settings-general/src/client/shell-contract.ts)
- [packages/client/ui-settings-general/tests/apply.client.spec.ts](packages/client/ui-settings-general/tests/apply.client.spec.ts)
- [packages/client/ui-settings-general/tests/components.client.spec.tsx](packages/client/ui-settings-general/tests/components.client.spec.tsx)
- [packages/client/ui-settings-general/tests/desktop-update.client.spec.tsx](packages/client/ui-settings-general/tests/desktop-update.client.spec.tsx)
- [packages/client/ui-settings-general/tests/settings-root.client.spec.tsx](packages/client/ui-settings-general/tests/settings-root.client.spec.tsx)
- [packages/client/ui-settings-general/tests/shell.client.spec.ts](packages/client/ui-settings-general/tests/shell.client.spec.ts)
- [packages/client/ui-settings-general/tsconfig.json](packages/client/ui-settings-general/tsconfig.json)
- [packages/client/ui-sidebar-right/package.json](packages/client/ui-sidebar-right/package.json)
- [packages/client/web/README.i18n.yaml](packages/client/web/README.i18n.yaml)
- [packages/client/web/README.md](packages/client/web/README.md)
- [packages/client/web/README.zh.md](packages/client/web/README.zh.md)
- [packages/client/web/src/base.css](packages/client/web/src/base.css)
- [packages/client/web/src/boot-page.module.css](packages/client/web/src/boot-page.module.css)
- [packages/client/web/src/boot-page.ts](packages/client/web/src/boot-page.ts)
- [packages/client/web/src/boot.ts](packages/client/web/src/boot.ts)
- [packages/client/web/src/window-drag/regions.ts](packages/client/web/src/window-drag/regions.ts)
- [packages/client/web/tests/base-styles.client.spec.ts](packages/client/web/tests/base-styles.client.spec.ts)
- [packages/client/web/tests/boot-page.client.spec.ts](packages/client/web/tests/boot-page.client.spec.ts)
- [packages/host/webserver/README.i18n.yaml](packages/host/webserver/README.i18n.yaml)
- [packages/host/webserver/README.md](packages/host/webserver/README.md)
- [packages/host/webserver/README.zh.md](packages/host/webserver/README.zh.md)
- [packages/host/webserver/package.json](packages/host/webserver/package.json)
- [packages/host/webserver/src/index.ts](packages/host/webserver/src/index.ts)
- [packages/host/webserver/src/injections.ts](packages/host/webserver/src/injections.ts)
- [packages/host/webserver/tests/webserver.spec.ts](packages/host/webserver/tests/webserver.spec.ts)
- [packages/host/webserver/tsconfig.json](packages/host/webserver/tsconfig.json)
- [packages/skill/skill-office/package.json](packages/skill/skill-office/package.json)
- [packages/skill/skill-office/tests/skill-office.spec.ts](packages/skill/skill-office/tests/skill-office.spec.ts)
- [packages/util/http-proxy/package.json](packages/util/http-proxy/package.json)
- [packages/web/web-fetch-http/package.json](packages/web/web-fetch-http/package.json)
- [scripts/desktop-publish-workflow.spec.ts](scripts/desktop-publish-workflow.spec.ts)
- [scripts/macos-package-workflow.spec.ts](scripts/macos-package-workflow.spec.ts)
- [scripts/windows-package-workflow.spec.ts](scripts/windows-package-workflow.spec.ts)

</details>



This page covers the architecture, packaging, and boot mechanics of the Electron desktop application (`apps/desktop`, `desktop-host`) and the Vite web shell (`apps/web`). It details host process management, exclusive profile ownership, platform-specific packaging, signing, notarization, auto-updates, bundled runtime dependencies, and the client module loader boot graph.

---

## 1. Electron Desktop Shell & Host Process Management

The desktop application wraps the `dsh` web application inside an Electron container without opening any listening network port. Electron's main process (`apps/desktop/src/main.ts`) initializes the environment, registers privileged custom URI schemes via `protocol.registerSchemesAsPrivileged()` to secure the `dsh-app://` scheme, enforces single-instance locks, and spawns a private upstream Node.js child process (`DesktopHostProcess`) that boots the installed project [apps/desktop/README.md:35-40](), [apps/desktop/src/main.ts:25-40](), [apps/desktop/src/main.ts:134-144]().

```mermaid
graph TD
  subgraph "Code Entity Space: Electron Main & Host"
  MainTS["apps/desktop/src/main.ts"] -->|Registers Scheme| Protocol["protocol.registerSchemesAsPrivileged(SCHEME)"]
  MainTS -->|Claims Single Instance Lock| SingleInstance["claimDesktopSingleInstance()"]
  MainTS -->|Spawns Host Process| HostProcess["DesktopHostProcess (Node Child Process)"]
  MainTS -->|Manages Profile| ProjectManager["DesktopProjectManager"]
  HostProcess -->|Runs Runtime| CordisHost["Cordis Core Host Profile"]
  end
```
*Figure 1: Code entity mapping of Electron main process, single-instance enforcement, and host process boot.*

Sources:
- `apps/desktop/README.md` [apps/desktop/README.md:35-43]()
- `apps/desktop/src/main.ts` [apps/desktop/src/main.ts:25-45]()
- `apps/desktop/tests/main-startup.spec.ts` [apps/desktop/tests/main-startup.spec.ts:35-45]()

### Host Process Lifecycle & IPC

- **Single-Instance Enforcement**: The desktop shell ensures only one instance runs by acquiring a lock on the desktop profile directory (`$DSH_HOME/profiles/desktop/lock`). This prevents conflicting modifications or multiple active hosts [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md:25-30]() [apps/desktop/src/main.ts:35]().
- **Custom Protocols & Asset Forwarding**: The Electron shell registers the `dsh-app` URL scheme with privileged permissions, including support for CORS, streaming responses, fetch API, and code caching [apps/desktop/src/main.ts:134-144]().
- **Renderer Process Security**: All renderer windows are created with `nodeIntegration: false`, `contextIsolation: true`, and `sandbox: true` to prevent Node.js access in the browser context [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md:40-45]() [apps/desktop/README.md:35-45]().

Sources:
- `apps/desktop/README.md` [apps/desktop/README.md:35-45]()
- `apps/desktop/src/main.ts` [apps/desktop/src/main.ts:134-144]()
- `.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md` [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md:25-45]()

---

## 2. Profile Activation & Package Management

The Electron desktop shell exclusively owns the desktop profile directory (`$DSH_HOME/profiles/desktop`) and its package manager state [.agents/notes/implemented/architecture/2026-08-25-electron-desktop-packaging-and-updates.md:20-30]() [apps/desktop/src/project-manager.ts:1-30]().

### `DesktopProjectManager` Responsibilities

The class `DesktopProjectManager` orchestrates profile activation and recovery in the Electron environment:

1. **Profile Initialization**: Sets up a baseline profile with required manifests and package references [apps/desktop/src/project-manager.ts:60-90]().
2. **Release Application (`applyRelease`)**: Prepares the production release profile by validating and cleaning application packages [apps/desktop/src/project-manager.ts:80-100]().
3. **Profile Locking**: Applies file locks to prevent race conditions during profile mutations [apps/desktop/src/project-manager.ts:90-120]().
4. **Plugin Disabling & Recovery**: Provides a safe recovery path by disabling third-party bundles and backing up patch files (`cordis.patch.yml`) [apps/desktop/src/project-manager.ts:100-140]().

```mermaid
graph TD
  subgraph "Profile Activation"
  ProjectManager["DesktopProjectManager"] --> ApplyRelease["applyRelease()"]
  ApplyRelease --> Validate["Validate Runtime and Profiles"]
  Validate --> CreateProfile["Create Plugin Profile"]
  CreateProfile --> RemoveLinks["removeLinkProjections()"]
  ProjectManager --> DisablePlugins["disableAllPlugins()"]
  DisablePlugins --> Backup["Backup cordis.patch.yml"]
  ProjectManager --> Locking["withLock()"]
  end
```
*Figure 2: Desktop profile lifecycle management within Electron shell.*

Sources:
- `apps/desktop/README.md` [apps/desktop/README.md:15-25]()
- `apps/desktop/src/project-manager.ts` [apps/desktop/src/project-manager.ts:60-140]()
- `apps/desktop/tests/project-manager.spec.ts` [apps/desktop/tests/project-manager.spec.ts:1-50]()

---

## 3. Packaging, Code Signing & Notarization Targets

The desktop app packaging process uses `electron-builder` configured via `apps/desktop/scripts/electron-builder-config.mjs` and orchestrated through `apps/desktop/scripts/package-target.ts` [apps/desktop/scripts/package-target.ts:50-85](), [apps/desktop/scripts/electron-builder-config.mjs:46-70]().

### Configuration & Automation

- **Platform Targets**: Supports `mac-arm64`, `mac-x64`, and `win-x64` targets [apps/desktop/scripts/package-target.ts:50-85]().
- **Windows Token Signing**: Uses `signtool` via helper utilities to sign PE executables and NSIS installers [apps/desktop/scripts/electron-builder-config.mjs:75-95]().
- **macOS Notarization**: Applies entitlements, rigid code-signing rules (`signIgnore`), and submits artifacts for Apple notarization [apps/desktop/tests/macos-signature.spec.ts:48-95]().

```mermaid
graph TD
  subgraph "Packaging & Signing"
  TargetScript["package-target.ts"] -->|Builds Config| BuilderConfig["electron-builder-config.mjs"]
  BuilderConfig -->|Windows Target| WinSign["windows-sign.mjs & signtool"]
  BuilderConfig -->|macOS Target| MacSign["Desktop Signing & notarizeMacOS"]
  BuilderConfig -->|Produces Artifacts| ArtifactOutput["desktopArtifactOutput()"]
  end
```
*Figure 3: Code entity flow for target packaging, signing, and artifact generation.*

Sources:
- `apps/desktop/scripts/package-target.ts` [apps/desktop/scripts/package-target.ts:50-85]()
- `apps/desktop/scripts/electron-builder-config.mjs` [apps/desktop/scripts/electron-builder-config.mjs:46-95]()
- `apps/desktop/tests/macos-signature.spec.ts` [apps/desktop/tests/macos-signature.spec.ts:48-95]()

---

## 4. Auto-Updates & Local Runtime Environments

The desktop application integrates an update coordinator (`DesktopUpdateCoordinator`) that manages staging, verifying checksums, downloading updates via `electron-updater`, and prompting users before restarting [apps/desktop/README.md:70-75](). Furthermore, the application ships with a pinned `pnpm` distribution (`resources/runtime/primary-runtime/dependencies/pnpm`) to handle dependency operations without relying on host environments [apps/desktop/README.md:43-45]().

Sources:
- `apps/desktop/README.md` [apps/desktop/README.md:43-45]()
- `apps/desktop/README.md` [apps/desktop/README.md:70-75]()

---

## 5. Web Shell, Vite Bundle Pipeline, and Client Boot Graph

The browser UI app is served from inside the Electron shell via the custom `dsh-app://` protocol and is built using Vite [apps/web/package.json:1-35]().

```mermaid
graph TD
  subgraph "Code Entity Space: Browser Client Boot"
  AppWebEntry["AppWebEntry (Entry Point)"] -->|Await Readiness| BootPayload["WindowBootPayload"]
  AppWebEntry -->|Initialize Module Loader| ClientModuleSystem["ClientModuleSystem"]
  ClientModuleSystem -->|Get Static Modules| GetStaticModules["getStaticModules()"]
  ClientModuleSystem -->|Load Bundles| LoadBundle["loadBundle()"]
  AppWebEntry -->|Invoke bootClient| BootClient["bootClient()"]
  BootClient -->|Activate Cordis Context| CordisContext["Context"]
  CordisContext -->|Mount UI| MountClient["mountClient()"]
  end
```
*Figure 4: Code entity flow from browser entry point through module loading and UI rendering.*

Sources:
- `apps/web/package.json` [apps/web/package.json:1-35]()

---

## Summary Diagram: Natural Language System Names to Core Code Entities

```mermaid
graph TD
  subgraph "Desktop App & Process"
  ElectronShell["Electron Shell apps/desktop"]
  DesktopHost["DesktopHostProcess desktop-host"]
  DesktopManager["DesktopProjectManager project-manager.ts"]
  end

  subgraph "Boot & Packaging"
  ElectronBuild["electron-builder electron-builder-config.mjs"]
  SignVerification["Code Signing & Notarization"]
  AutoUpdate["DesktopUpdateCoordinator update-coordinator.ts"]
  end

  subgraph "Browser App & Client"
  WebShell["Web Shell apps/web"]
  CordisBoot["Cordis Patch Layers"]
  BootClient["bootClient() & mountClient()"]
  end

  ElectronShell -->|spawns| DesktopHost
  ElectronShell -->|owns| DesktopManager
  ElectronBuild -->|builds and packages| ElectronShell
  ElectronBuild -->|handles signing| SignVerification
  ElectronShell -->|integrates| AutoUpdate
  DesktopHost -->|serves| WebShell
  WebShell --> CordisBoot
  CordisBoot --> BootClient
```
*Figure 5: Bridging natural language subsystems to concrete code entities and processes.*

Sources:
- `apps/desktop/README.md` [apps/desktop/README.md:1-45]()
- `apps/desktop/src/main.ts` [apps/desktop/src/main.ts:25-144]()

---

## References

| Topic | Files |
|---|---|
| Electron shell and host main process | `apps/desktop/src/main.ts` |
| Profile management and recovery | `apps/desktop/src/project-manager.ts` |
| Electron packaging and signing | `apps/desktop/scripts/electron-builder-config.mjs` |
| Target packaging logic | `apps/desktop/scripts/package-target.ts` |
| Web client boot and build config | `apps/web/package.json` |

Sources:  
- `apps/desktop/README.md` [apps/desktop/README.md:1-45]()  
- `apps/desktop/src/main.ts` [apps/desktop/src/main.ts:25-144]()  
- `apps/desktop/src/project-manager.ts` [apps/desktop/src/project-manager.ts:60-140]()  
- `apps/desktop/scripts/package-target.ts` [apps/desktop/scripts/package-target.ts:50-85]()  
- `apps/desktop/scripts/electron-builder-config.mjs` [apps/desktop/scripts/electron-builder-config.mjs:46-95]()  
- `apps/desktop/tests/macos-signature.spec.ts` [apps/desktop/tests/macos-signature.spec.ts:48-95]()  
- `apps/web/package.json` [apps/web/package.json:1-35]()

---

# Page: Extensions & Integrations

# Extensions & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/mcp-client/README.i18n.yaml](packages/mcp/mcp-client/README.i18n.yaml)
- [packages/mcp/mcp-client/README.md](packages/mcp/mcp-client/README.md)
- [packages/mcp/mcp-client/README.zh.md](packages/mcp/mcp-client/README.zh.md)
- [packages/mcp/mcp-client/package.json](packages/mcp/mcp-client/package.json)
- [packages/mcp/mcp-client/src/connection.ts](packages/mcp/mcp-client/src/connection.ts)
- [packages/mcp/mcp-client/src/diagnostic.ts](packages/mcp/mcp-client/src/diagnostic.ts)
- [packages/mcp/mcp-client/src/index.ts](packages/mcp/mcp-client/src/index.ts)
- [packages/mcp/mcp-client/src/probe.ts](packages/mcp/mcp-client/src/probe.ts)
- [packages/mcp/mcp-client/src/status.ts](packages/mcp/mcp-client/src/status.ts)
- [packages/mcp/mcp-client/src/tools.ts](packages/mcp/mcp-client/src/tools.ts)
- [packages/mcp/mcp-client/tests/apply.spec.ts](packages/mcp/mcp-client/tests/apply.spec.ts)
- [packages/mcp/mcp-client/tests/diagnostic.spec.ts](packages/mcp/mcp-client/tests/diagnostic.spec.ts)
- [packages/mcp/mcp-client/tests/fixture-server.ts](packages/mcp/mcp-client/tests/fixture-server.ts)
- [packages/mcp/mcp-client/tests/mcp-client.e2e.ts](packages/mcp/mcp-client/tests/mcp-client.e2e.ts)
- [packages/mcp/mcp-client/tests/mcp-client.spec.ts](packages/mcp/mcp-client/tests/mcp-client.spec.ts)
- [packages/mcp/mcp-client/tests/probe.spec.ts](packages/mcp/mcp-client/tests/probe.spec.ts)
- [packages/mcp/mcp-client/tests/reconnect.spec.ts](packages/mcp/mcp-client/tests/reconnect.spec.ts)
- [packages/mcp/mcp-client/tests/status.spec.ts](packages/mcp/mcp-client/tests/status.spec.ts)
- [packages/mcp/mcp-client/tsconfig.json](packages/mcp/mcp-client/tsconfig.json)

</details>



The DeepSeek Harness (DSH) architecture supports extensibility through optional extension packages and standardized protocols. This page provides a high-level overview of optional extension packages that bridge DSH with external tool ecosystems, automation clients, and high-level task management frameworks.

These extensions enable integration with external Model Context Protocol (MCP) servers, programmatic agent control via standard protocols, advanced goal and workflow management, Python bindings, LiveShare tunneling, and experimental desktop automation environments.

For details on specific subsystems, consult the child pages:
- [ACP Protocol & Agent Communication](#7.1) — The Agent Client Protocol (ACP) for external agent automation and subagent orchestration `[packages/acp/acp/src/index.ts:1-175]()`.
- [MCP Client, Hooks & Skills](#7.2) — The MCP client for tool bridging, pre-tool interception hooks, and instruction set loading `[packages/mcp/mcp-client/src/index.ts:1-14]()`.
- [Goals, Todos, Workflows & Web Tools](#7.3) — Goal domains, todo tracking, workflow background runs, and web fetch/search tools `[packages/acp/acp/src/index.ts:12-115]()`.
- [Python SDK & Runtime Distribution](#7.4) — The Python SDK client and single-file binary distribution `[packages/acp/acp/src/index.ts:1-175]()`.
- [Experimental Packages: Agent Teams, WebWorker Runtime & Inspector](#7.5) — Experimental agent teams, browser WebWorker runtimes, and diagnostic tools `[packages/acp/acp/src/index.ts:1-175]()`.
- [LiveShare: Session Sharing & Tunnel Protocol](#7.6) — Secure tunnel frames and sharing protocols for collaborative sessions `[packages/acp/acp/src/index.ts:1-175]()`.
- [Computer Use (CUA): Desktop Automation](#7.7) — Desktop automation subsystem including tool registration, accessibility workers, and permission panels `[packages/acp/acp/src/index.ts:1-175]()`.

---

## 7.1 ACP Protocol & Agent Communication

The Agent Client Protocol (ACP) plugin (`acp`) implements a JSON-RPC stdio server exposing DeepSeek Harness sessions to programmatic clients. This automation interface allows external controllers—such as test runners, subagents, or scripted automation clients—to drive persistent agents without relying on the browser UI.

Key components include:
- **Session Management:** Creation, listing, resuming, and closure of persistent agent sessions managed via `AcpSession` `[packages/acp/acp/src/session.ts:101-142]()`.
- **Turn Codec & Lifecycle:** Conversion of internal agent `SessionEvent` streams into ACP protocol messages, ensuring committed outputs are relayed `[packages/acp/acp/src/index.ts:134-137]()`.
- **Cancellation & Disposal:** Orderly shutdown by cancelling ongoing prompts and draining continuable subagents before releasing session resources `[packages/acp/acp/tests/dispose.spec.ts:20-88]()`.

For details, see [ACP Protocol & Agent Communication](#7.1).

Sources: `[packages/acp/acp/src/index.ts:134-137]()`, `[packages/acp/acp/src/session.ts:101-142]()`, `[packages/acp/acp/tests/dispose.spec.ts:20-88]()`

---

## 7.2 MCP Client, Hooks & Skills

DeepSeek Harness connects to external Model Context Protocol (MCP) servers through the `@deepseek-ai/dsh-mcp-client` plugin, mounting servers as namespaces under the global tool registry (`ctx.tools`) `[packages/mcp/mcp-client/src/index.ts:1-14]()`.

### MCP Client Bridge
- Supports multiple transport methods, including standard IO child processes and Streamable HTTP `[packages/mcp/mcp-client/src/index.ts:75-137]()`.
- Tools are discovered through paginated calls to MCP's `tools/list`, then registered under normalized public tool names via `publicToolName()` `[packages/mcp/mcp-client/src/tools.ts:100-106]()`.
- Synchronization follows a two-phase process (Fetch and Swap phases) in `syncTools()` to atomically update tool catalogs `[packages/mcp/mcp-client/src/tools.ts:135-151]()`, managed by the connection supervisor `[packages/mcp/mcp-client/src/connection.ts:130-142]()`.

### Hooks & Skills
- **Hooks protocols** (`hooks-codex`, `hooks-claude-code`) facilitate dynamic interception of agent turns before tool execution.
- The **Skills system** (`@deepseek-ai/dsh-skill`) manages a registry of curated agent instruction sets `[packages/skill/skill/src/index.ts:1-110]()`.
- The `@deepseek-ai/dsh-tool-skill` package exposes a `skill` loader tool for agent instruction integration `[packages/skill/tool-skill/src/index.ts:81-161]()`.

For details, see [MCP Client, Hooks & Skills](#7.2).

Sources: `[packages/mcp/mcp-client/src/index.ts:1-14]()`, `[packages/mcp/mcp-client/src/tools.ts:100-151]`, `[packages/mcp/mcp-client/src/connection.ts:130-142]()`

---

## 7.3 Goals, Todos, Workflows & Web Tools

DSH extends agent orchestration beyond conversation turns through specialized packages:
- **Goal System:** Persistent tracking of multi-turn objectives via `tool-goal` and `goal-round-driver`.
- **Todo Tracking:** Structured task breakdown and progress tracking via `tool-todo`.
- **Workflows:** Long-running, multi-step processes managed using background workers (`workflow-worker-thread`) and `ui-workflow-run`.
- **Web Tools:** Web fetch and search capabilities supported by schedule and time-context plugins.

For details, see [Goals, Todos, Workflows & Web Tools](#7.3).

Sources: `[packages/acp/acp/src/index.ts:12-115]()`

---

## 7.4 Python SDK & Runtime Distribution

The **Python SDK** (`deepseek-harness-sdk`) exposes DeepSeek Harness functionality to Python applications:
- Provides a JSON-RPC client compatible with the host API.
- Implements a Turns API enabling programmatic creation and control of agent turns.

The **runtime package** (`deepseek-harness-runtime-bin`) bundles DSH as a single-file executable for distribution and deployment.

For details, see [Python SDK & Runtime Distribution](#7.4).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## 7.5 Experimental Packages: Agent Teams, WebWorker Runtime & Inspector

The `packages/experimental` workspace hosts emerging modules:
- **Agent Teams:** Defines profiles and coordination rules for multi-agent collaboration.
- **WebWorker Runtime:** Browser-compatible WebWorker runtime with Node builtin shims and storage Virtual File System (VFS).
- **Code Runtime Python & Cordis Inspector:** Experimental sandboxes and diagnostic inspection tools for Cordis plugin graphs.

For details, see [Experimental Packages: Agent Teams, WebWorker Runtime & Inspector](#7.5).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## 7.6 LiveShare: Session Sharing & Tunnel Protocol

The experimental `liveshare` and `liveshare-protocol` packages establish secure tunnel frames, viewer carrier channels, IPC tokens, and share access modes. They enable relay and gateway roles to expose shared sessions either read-only or interactively across remote boundaries.

For details, see [LiveShare: Session Sharing & Tunnel Protocol](#7.6).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## 7.7 Computer Use (CUA): Desktop Automation

The Computer Use Agent (CUA) subsystem enables desktop automation capabilities via the shared `@deepseek-ai/dsh-cua` package. It provides tool registration, user consent management, and the `cua_run_code` REPL environment, backed by platform-specific helpers such as the macOS Swift helper (`AXWorker`) and Windows providers.

For details, see [Computer Use (CUA): Desktop Automation](#7.7).

Sources: `[packages/acp/acp/src/index.ts:1-175]()`

---

## Architecture Overview: Integration Space

Below are diagrams illustrating how natural language interactions and external protocols bridge to code entities within the harness.

### Diagram: ProtocolAndAgentIntegration
```mermaid
graph TD
    NLS["ExternalAgentPrompts"] --> ACP_PLUGIN["AcpPlugin (@deepseek-ai/dsh-acp)"]
    MCP_PROMPTS["ExternalMcpServerStream"] --> MCP_CLIENT["McpClientPlugin (@deepseek-ai/dsh-mcp-client)"]
    ACP_PLUGIN --> AGENTS["AgentRegistry (ctx.agents)"]
    MCP_CLIENT --> TOOLS["ToolRuntime (ctx.tools)"]
    AGENTS --> SESSION_LOG["SessionEventLog"]
    ACP_PLUGIN --> SESSION_LOG
```
Sources: `[packages/acp/acp/src/index.ts:12-115]()`, `[packages/mcp/mcp-client/src/index.ts:1-14]()`

### Diagram: McpToolDiscoveryAndExecution
```mermaid
sequenceDiagram
    participant Natural_Language_Space as "ExternalMcpServer"
    participant Code_Entity_Space as "McpClientPlugin [packages/mcp/mcp-client/src/index.ts]"
    participant ToolRegistry as "ToolRuntime [ctx.tools]"
    participant AgentRuntime as "ReactLoopAgent"

    Note over Code_Entity_Space, ToolRegistry: "Fetch Phase"
    Code_Entity_Space->>Natural_Language_Space: "tools/list (listToolsUncached)"
    Natural_Language_Space-->>Code_Entity_Space: "list of tools (name, schema)"

    Note over Code_Entity_Space, ToolRegistry: "Swap Phase"
    Code_Entity_Space->>Code_Entity_Space: "publicToolName(serverName, rawName)"
    Code_Entity_Space->>ToolRegistry: "syncTools() -> register new tools"

    Note over AgentRuntime, ToolRegistry: "Execution Phase"
    AgentRuntime->>ToolRegistry: "execute('mcp__server__toolname', args)"
    ToolRegistry->>Code_Entity_Space: "callToolUncached(args)"
    Code_Entity_Space->>Natural_Language_Space: "tools/call"
    Natural_Language_Space-->>Code_Entity_Space: "McpResult (content)"
    Code_Entity_Space-->>ToolRegistry: "ToolExecutionResult"
    ToolRegistry-->>AgentRuntime: "Result to Model"
```
Sources: `[packages/mcp/mcp-client/src/tools.ts:135-151]`, `[packages/mcp/mcp-client/README.md:28-85]()`

---

For technical details and usage guides, see the child pages:
- [ACP Protocol & Agent Communication](#7.1)
- [MCP Client, Hooks & Skills](#7.2)
- [Goals, Todos, Workflows & Web Tools](#7.3)
- [Python SDK & Runtime Distribution](#7.4)
- [Experimental Packages: Agent Teams, WebWorker Runtime & Inspector](#7.5)
- [LiveShare: Session Sharing & Tunnel Protocol](#7.6)
- [Computer Use (CUA): Desktop Automation](#7.7)

---

# Page: ACP Protocol & Agent Communication

# ACP Protocol & Experiment & Agent Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.i18n.yaml](.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.i18n.yaml)
- [.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.md](.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.md)
- [.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.zh.md](.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.zh.md)
- [packages/compaction/compaction-basic/src/region.ts](packages/compaction/compaction-basic/src/region.ts)
- [packages/subagent/subagent-acp/README.i18n.yaml](packages/subagent/subagent-acp/README.i18n.yaml)
- [packages/subagent/subagent-acp/README.md](packages/subagent/subagent-acp/README.md)
- [packages/subagent/subagent-acp/README.zh.md](packages/subagent/subagent-acp/README.zh.md)
- [packages/subagent/subagent-acp/src/index.ts](packages/subagent/subagent-acp/src/index.ts)
- [packages/subagent/subagent-acp/src/run.ts](packages/subagent/subagent-acp/src/run.ts)
- [packages/subagent/subagent-acp/tests/mock-acp-server.ts](packages/subagent/subagent-acp/tests/mock-acp-server.ts)
- [packages/subagent/subagent-acp/tests/subagent-acp.spec.ts](packages/subagent/subagent-acp/tests/subagent-acp.spec.ts)
- [packages/test-support/session-snapshot/README.i18n.yaml](packages/test-support/session-snapshot/README.i18n.yaml)
- [packages/test-support/session-snapshot/README.md](packages/test-support/session-snapshot/README.md)
- [packages/test-support/session-snapshot/README.zh.md](packages/test-support/session-snapshot/README.zh.md)
- [packages/test-support/session-snapshot/src/harness.ts](packages/test-support/session-snapshot/src/harness.ts)
- [packages/test-support/session-snapshot/src/index.ts](packages/test-support/session-snapshot/src/index.ts)
- [packages/test-support/session-snapshot/src/normalize.ts](packages/test-support/session-snapshot/src/normalize.ts)
- [packages/test-support/session-snapshot/src/suite.ts](packages/test-support/session-snapshot/src/suite.ts)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.jsonl)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.v3.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.v3.jsonl)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.v3.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.v3.jsonl)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-pin/session.1.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-pin/session.1.jsonl)
- [packages/test-support/session-snapshot/tests/harness.spec.ts](packages/test-support/session-snapshot/tests/harness.spec.ts)
- [packages/test-support/session-snapshot/tests/normalize.spec.ts](packages/test-support/session-snapshot/tests/normalize.spec.ts)
- [packages/test-support/session-snapshot/tests/storage-policy.spec.ts](packages/test-support/session-snapshot/tests/storage-policy.spec.ts)
- [packages/test-support/session-snapshot/tests/suite.spec.ts](packages/test-support/session-snapshot/tests/suite.spec.ts)
- [snapshots/acp/acp.snapshot.ts](snapshots/acp/acp.snapshot.ts)
- [snapshots/sdk/sdk.snapshot.ts](snapshots/sdk/sdk.snapshot.ts)
- [snapshots/session/empty-response-retry-current/snapshot.yml](snapshots/session/empty-response-retry-current/snapshot.yml)
- [snapshots/session/empty-response-retry/snapshot.yml](snapshots/session/empty-response-retry/snapshot.yml)
- [snapshots/session/headless.snapshot.ts](snapshots/session/headless.snapshot.ts)
- [snapshots/session/pi-ai-replay-metadata/session.v2.jsonl](snapshots/session/pi-ai-replay-metadata/session.v2.jsonl)
- [snapshots/session/text-turn/snapshot.yml](snapshots/session/text-turn/snapshot.yml)
- [snapshots/session/tool-call-turn/snapshot.yml](snapshots/session/tool-call-turn/snapshot.yml)
- [snapshots/web/minimal-preset/session.v2.jsonl](snapshots/web/minimal-preset/session.v2.jsonl)

</details>



The Agent Client Protocol (ACP) is a JSON-RPC 2.0-based automation protocol used in DeepSeek Harness (`dsh`) via `@deepseek-ai/dsh-subagent-acp` (`packages/subagent/subagent-acp`) to enable programmatic communication with agents `packages/subagent/subagent-acp/src/index.ts:1-8()`. It defines a strict streaming wire protocol for parent-child agent interactions, subagent orchestration, and integration with external ACP-compatible agent processes `packages/subagent/subagent-acp/README.md:10-13()`.

This page provides an in-depth technical overview of ACP in DeepSeek Harness, focusing on the turn codec, dispose semantics, the mock ACP server example, and how ACP is employed for subagent orchestration and external agent integration.

---

## 1. Overview of ACP in DeepSeek Harness

DeepSeek Harness uses ACP as a dedicated automation protocol with the following characteristics:

- **Stream-based JSON-RPC**: ACP operates over newline-delimited JSON frames on standard I/O streams (`stdin`/`stdout`), with unrelated logs strictly segregated to `stderr` to guarantee protocol purity `packages/subagent/subagent-acp/README.md:10-13()`.
- **Process Isolation**: Each child agent using ACP runs in a distinct subprocess with its own session, model instantiation, tools, and runtime environment `packages/subagent/subagent-acp/README.md:12-32()`.
- **Automation-Only Boundary**: ACP acts as an automation transport rather than an interactive UI. It manages persistent sessions, model options, stdio/HTTP MCP mounts, prompt submission, committed updates, cancellation, and one-shot permissions `packages/subagent/subagent-acp/README.md:10-13()`.

### Diagram: Natural Language to Code Entity Space Bridge for ACP Startup

```mermaid
graph TD
    subgraph "Natural Language Space"
        ExternalClient["External ACP Client Process"]
        ServerBridge["ACP Server Bridge & Stdio Transport"]
        SessionRecord["Session Record Manager"]
    end

    subgraph "Code Entity Space"
        SDKClient["Client `@agentclientprotocol/sdk`"]
        ApplyFn["`apply()` in `packages/subagent/subagent-acp/src/index.ts`"]
        AcpProvider["`AcpProvider` in `packages/subagent/subagent-acp/src/index.ts`"]
        StartAcpRun["`startAcpRun()` in `packages/subagent/subagent-acp/src/run.ts`"]
    end

    ExternalClient --> SDKClient
    ServerBridge --> ApplyFn
    SessionRecord --> AcpProvider
    
    SDKClient -- "JSON-RPC stdio" --> ApplyFn
    ApplyFn -- "registers" --> AcpProvider
    AcpProvider -- "calls" --> StartAcpRun
```

Sources: `packages/subagent/subagent-acp/src/index.ts:20-129()`, `packages/subagent/subagent-acp/src/run.ts:1-79()`, `packages/subagent/subagent-acp/README.md:10-32()`

---

## 2. Turn Codec & Lifecycle Management

ACP encapsulates agent interactions as discrete prompt-response turns with fine-grained lifecycle and cancellation semantics managed per session `packages/subagent/subagent-acp/src/run.ts:29-79()`.

### Turn Correlation and Control Flow

- The client calls prompt operations over the established ACP session `packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:150-168()`.
- The per-session module snapshots the selected model route, validates raster images, and manages prompt admission `packages/subagent/subagent-acp/src/run.ts:72-120()`.
- Permission requests (`session/request_permission`) sent by the child are wired to one-shot allow/reject options via `PermissionPolicy` in `packages/subagent/subagent-acp/src/run.ts:26-27()`.

### Internal Codec: Mapping DSH to ACP Content Blocks

The plugin employs a configuration and run specification layer (`packages/subagent/subagent-acp/src/run.ts`) that converts internal session event types to ACP-compliant content blocks on the wire:

| DSH Internal Type           | ACP Message Type              | Description                                 |
|----------------------------|------------------------------|---------------------------------------------|
| `assistant_message_chunk`   | `agent_message_chunk` (text) | Streamed assistant text blocks in sequence `packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:147-149()` |
| `StopReason` enum          | ACP `StopReason` strings      | Mapped stop reasons for agent termination (`end_turn`, `max_tokens`, `refusal`, `cancelled`) `packages/subagent/subagent-acp/README.md:65()` |

### Diagram: Natural Language to Code Entity Space Bridge for Stop Reasons

```mermaid
graph LR
    subgraph "Natural Language Space"
        StopReasonConcept["Agent Termination Reason Concept"]
    end

    subgraph "Code Entity Space"
        StopReasonType["`StopReason` from `@agentclientprotocol/sdk`"]
        RunSpec["`AcpRunSpec` in `packages/subagent/subagent-acp/src/run.ts`"]
        WireStop["ACP wire message mapping"]
    end

    StopReasonConcept --> StopReasonType
    StopReasonType --> RunSpec
    RunSpec --> WireStop
```

Sources: `packages/subagent/subagent-acp/src/run.ts:16-79()`, `packages/subagent/subagent-acp/README.md:65()`, `packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:145-150()`

---

## 3. Dispose Semantics & Controlled Teardown

ACP connections and agent lifecycles observe strict dispose protocols for clean shutdown, resource reclamation, and failure handling `packages/subagent/subagent-acp/src/run.ts:55-66()`.

### Dispose Sequence

Disposal proceeds as follows upon client disconnect or plugin shutdown:

1. **Cancel Active Prompts:** Ongoing prompt turns receive cancellation signals to abort futures gracefully `packages/subagent/subagent-acp/tests/mock-acp-server.ts:114-116()`.
2. **Close Stdin EOF:** Input streams receive EOF to trigger graceful flushing (`disposeEofGraceMs`, default `6000` ms) `packages/subagent/subagent-acp/src/run.ts:57()`.
3. **Escalate to Signals:** Process observation waits for structured exit facts, escalating through `SIGTERM` to `SIGKILL` after `disposeGraceMs` (default `3000` ms) on POSIX platforms `packages/subagent/subagent-acp/src/run.ts:63-66()`.
4. **Aggregate & Report Errors:** Disposal errors are logged without blocking the overall dispose process `packages/subagent/subagent-acp/src/index.ts:113-117()`.

### Diagram: Dispose Flow

```mermaid
sequenceDiagram
    participant Client as "Parent Harness"
    participant RunModule as "AcpRunSpec in packages/subagent/subagent-acp/src/run.ts"
    participant Subprocess as "SubprocessHandle via dsh-subprocess"
    participant Child as "Child ACP Agent Process"

    Client->>RunModule: "dispose() triggered"
    RunModule->>Subprocess: "close stdin EOF"
    Subprocess->>Child: "EOF stream delivered"
    Note over Child: "Flush state (disposeEofGraceMs)"
    alt Does not exit
        RunModule->>Subprocess: "terminate() [SIGTERM]"
        Note over Child: "Grace period (disposeGraceMs)"
        RunModule->>Subprocess: "force kill [SIGKILL]"
    end
    Subprocess-->>RunModule: "process exit confirmed"
    RunModule-->>Client: "disposal complete"
```

Sources: `packages/subagent/subagent-acp/src/run.ts:55-79()`, `packages/subagent/subagent-acp/src/index.ts:113-117()`, `packages/subagent/subagent-acp/tests/mock-acp-server.ts:41-55()`

---

## 4. The `subagent-acp` Provider & Out-of-Process Orchestration

The package `@deepseek-ai/dsh-subagent-acp` implements an ACP client-backed out-of-process subagent provider that allows spawning and controlling child agents in separate processes `packages/subagent/subagent-acp/src/index.ts:80-121()`.

### Features and Implementation

- **Spawn Fresh Processes Per Run:** Spawns a new process with configured command, arguments, environment, and working directory `packages/subagent/subagent-acp/src/index.ts:104-112()`.
- **ACP Client Lifecycle Driving:** Uses the official ACP client SDK to perform session handshakes, prompt exchanges, and stdio JSON-RPC communication `packages/subagent/subagent-acp/src/index.ts:119()`.
- **Permission Auto-Answer:** Automatically answers permission requests based on configuration (`allow` or `reject`) `packages/subagent/subagent-acp/src/index.ts:60()`.
- **Stop Reason Translation:** Maps ACP stop reasons to standardized stop reasons (`completed`, `max-tokens`, `refusal`, `aborted`, `error`) `packages/subagent/subagent-acp/README.md:65()`.

### Diagram: Subagent Orchestration Architecture

```mermaid
graph LR
    subgraph "Parent Agent Scope"
        ParentAgent["Parent Agent Instance"]
        SubagentService["`ctx.subagents` Service"]
    end

    subgraph "Out-of-Process Child Agent"
        AcpProviderClass["`AcpProvider` in `packages/subagent/subagent-acp/src/index.ts`"]
        AcpRunSpec["`AcpRunSpec` in `packages/subagent/subagent-acp/src/run.ts`"]
        ChildProcess["Child ACP Process (stdio transport)"]
    end

    ParentAgent --> SubagentService
    SubagentService -- "start()" --> AcpProviderClass
    AcpProviderClass -- "invokes" --> AcpRunSpec
    AcpRunSpec -- "spawns" --> ChildProcess
```

Sources: `packages/subagent/subagent-acp/src/index.ts:25-129()`, `packages/subagent/subagent-acp/src/run.ts:29-79()`, `packages/subagent/subagent-acp/README.md:26-61()`

---

## 5. Testing & Wire Protocol Verification

Robust ACP implementation is validated through dedicated test suites verifying wire protocol correctness, codec mappings, and disposal invariants.

### Test Coverage Highlights

- **Keyless Integration Tests (`packages/subagent/subagent-acp/tests/subagent-acp.spec.ts`):** Spawns a real subprocess running the scripted mock server (`packages/subagent/subagent-acp/tests/mock-acp-server.ts`) to exercise connection setup, client callbacks, prompt round-trips, stop reasons, cancellation, and quiescent disposal end-to-end without requiring model API keys `packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:22-30()`.
- **Mock Server Scripting (`packages/subagent/subagent-acp/tests/mock-acp-server.ts`):** Utilizes environment variables (`MOCK_TEXT`, `MOCK_STOP`, `MOCK_HANG`, `MOCK_PERMISSION`, `MOCK_FLUSH_ON_EOF`) to script mock behaviors and test edge cases like non-cooperative children and EOF-driven flushes `packages/subagent/subagent-acp/tests/mock-acp-server.ts:6-55()`.

Sources: `packages/subagent/subagent-acp/tests/subagent-acp.spec.ts:1-63()`, `packages/subagent/subagent-acp/tests/mock-acp-server.ts:1-61()`

---

# Page: MCP Client, Hooks & Skills

# MCP Client, Hooks & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/client/ui-deliverables/src/client/PresentRow.tsx](packages/client/ui-deliverables/src/client/PresentRow.tsx)
- [packages/client/ui-deliverables/tests/present-row.client.spec.tsx](packages/client/ui-deliverables/tests/present-row.client.spec.tsx)
- [packages/client/ui-skill/README.i18n.yaml](packages/client/ui-skill/README.i18n.yaml)
- [packages/client/ui-skill/README.md](packages/client/ui-skill/README.md)
- [packages/client/ui-skill/README.zh.md](packages/client/ui-skill/README.zh.md)
- [packages/client/ui-skill/src/client/index.ts](packages/client/ui-skill/src/client/index.ts)
- [packages/client/ui-skill/tests/browser-plugin.client.spec.ts](packages/client/ui-skill/tests/browser-plugin.client.spec.ts)
- [packages/client/ui-skill/tests/skill-row.client.spec.tsx](packages/client/ui-skill/tests/skill-row.client.spec.tsx)
- [packages/extensions/ui-cordis/src/client/CordisPreparingRow.tsx](packages/extensions/ui-cordis/src/client/CordisPreparingRow.tsx)
- [packages/extensions/ui-cordis/tests/status-icons.client.spec.tsx](packages/extensions/ui-cordis/tests/status-icons.client.spec.tsx)
- [packages/mcp/mcp-client/README.i18n.yaml](packages/mcp/mcp-client/README.i18n.yaml)
- [packages/mcp/mcp-client/README.md](packages/mcp/mcp-client/README.md)
- [packages/mcp/mcp-client/README.zh.md](packages/mcp/mcp-client/README.zh.md)
- [packages/mcp/mcp-client/package.json](packages/mcp/mcp-client/package.json)
- [packages/mcp/mcp-client/src/connection.ts](packages/mcp/mcp-client/src/connection.ts)
- [packages/mcp/mcp-client/src/diagnostic.ts](packages/mcp/mcp-client/src/diagnostic.ts)
- [packages/mcp/mcp-client/src/index.ts](packages/mcp/mcp-client/src/index.ts)
- [packages/mcp/mcp-client/src/probe.ts](packages/mcp/mcp-client/src/probe.ts)
- [packages/mcp/mcp-client/src/status.ts](packages/mcp/mcp-client/src/status.ts)
- [packages/mcp/mcp-client/src/tools.ts](packages/mcp/mcp-client/src/tools.ts)
- [packages/mcp/mcp-client/tests/apply.spec.ts](packages/mcp/mcp-client/tests/apply.spec.ts)
- [packages/mcp/mcp-client/tests/diagnostic.spec.ts](packages/mcp/mcp-client/tests/diagnostic.spec.ts)
- [packages/mcp/mcp-client/tests/fixture-server.ts](packages/mcp/mcp-client/tests/fixture-server.ts)
- [packages/mcp/mcp-client/tests/mcp-client.e2e.ts](packages/mcp/mcp-client/tests/mcp-client.e2e.ts)
- [packages/mcp/mcp-client/tests/mcp-client.spec.ts](packages/mcp/mcp-client/tests/mcp-client.spec.ts)
- [packages/mcp/mcp-client/tests/probe.spec.ts](packages/mcp/mcp-client/tests/probe.spec.ts)
- [packages/mcp/mcp-client/tests/reconnect.spec.ts](packages/mcp/mcp-client/tests/reconnect.spec.ts)
- [packages/mcp/mcp-client/tests/status.spec.ts](packages/mcp/mcp-client/tests/status.spec.ts)
- [packages/mcp/mcp-client/tsconfig.json](packages/mcp/mcp-client/tsconfig.json)
- [packages/skill/skill/README.i18n.yaml](packages/skill/skill/README.i18n.yaml)
- [packages/skill/skill/README.md](packages/skill/skill/README.md)
- [packages/skill/skill/README.zh.md](packages/skill/skill/README.zh.md)
- [packages/skill/skill/package.json](packages/skill/skill/package.json)
- [packages/skill/skill/src/error.ts](packages/skill/skill/src/error.ts)
- [packages/skill/skill/src/index.ts](packages/skill/skill/src/index.ts)
- [packages/skill/skill/tests/skill.spec.ts](packages/skill/skill/tests/skill.spec.ts)
- [packages/skill/skill/tsconfig.json](packages/skill/skill/tsconfig.json)
- [packages/skill/tool-skill/README.i18n.yaml](packages/skill/tool-skill/README.i18n.yaml)
- [packages/skill/tool-skill/README.md](packages/skill/tool-skill/README.md)
- [packages/skill/tool-skill/README.zh.md](packages/skill/tool-skill/README.zh.md)
- [packages/skill/tool-skill/src/index.ts](packages/skill/tool-skill/src/index.ts)
- [packages/skill/tool-skill/tests/tool-skill.spec.ts](packages/skill/tool-skill/tests/tool-skill.spec.ts)

</details>



The DeepSeek Harness (`dsh`) integrates external tools, pre-tool interception protocols, and durable instruction sets through three core extension subsystems: the **Model Context Protocol (MCP)** client bridge (`@deepseek-ai/dsh-mcp-client`), the **Hook Protocol** (`@deepseek-ai/dsh-hooks-codex`, `@deepseek-ai/dsh-hooks-claude-code`, and `@deepseek-ai/dsh-hook-protocol`), and the **Skill System** (`@deepseek-ai/dsh-skill`, `@deepseek-ai/dsh-tool-skill`, and `@deepseek-ai/dsh-client-ui-skill`).

---

## 1. MCP Client Bridge

The `mcp-client` plugin connects `dsh` to external MCP servers, projecting remote tools into the local `ctx.tools` registry `[packages/mcp/mcp-client/src/index.ts:1-144]()`. Each plugin instance manages one connection to a specific MCP server, enabling external tool capabilities to be seamlessly integrated into the agent environment.

### 1.1 Implementation & Tool Namespacing

To prevent naming collisions when multiple MCP clients connect to different servers, remote tools are registered under a deterministic namespaced identifier:

```
mcp__<serverName>__<rawToolName>
```

The `publicToolName(serverName: string, rawName: string): string` function enforces DeepSeek's function-name constraints on resulting tool names `[packages/mcp/mcp-client/src/tools.ts:100-106]()`:

- Allowed characters: `[A-Za-z0-9_-]`
- Maximum length: 64 characters

If the raw normalized name exceeds 64 characters or differs after normalization, it is truncated and suffixed by a 12-character SHA-256 hash derived from `(serverName, rawName)` to guarantee uniqueness and stability `[packages/mcp/mcp-client/src/tools.ts:100-106]()`.

Sources:
- `[packages/mcp/mcp-client/src/tools.ts:100-106]()`

### 1.2 Connection Lifecycle, Transport & Reconnection

The MCP client supports multiple transport methods `[packages/mcp/mcp-client/src/index.ts:76-137]()`:

- **Stdio**: Spawns an MCP server subprocess, communicating over stdin/stdout with scrubbed ambient environment.
- **Streamable HTTP**: Opens a persistent HTTP or Server-Sent Events (SSE) connection with optional headers.

Plugin startup and supervision flow:
1. The configured server namespace is reserved via `SERVER_NAME_PATTERN` matching to ensure no duplicates in the scope `[packages/mcp/mcp-client/src/index.ts:54-61]()`.
2. `startConnection()` instantiates the connection supervisor, handling client generations and transport setup `[packages/mcp/mcp-client/src/connection.ts:130-142]()`.
3. Reconnection is governed by `ReconnectConfig` policies (exponential backoff with default `initialDelayMs: 500`, `maxDelayMs: 30000`, and `maxAttempts: 10`) `[packages/mcp/mcp-client/src/connection.ts:35-52]()`.
4. Discovered tools are synced atomically into the local tool registry via `syncTools()` `[packages/mcp/mcp-client/src/tools.ts:135-141]()`.

Sources:
- `[packages/mcp/mcp-client/src/index.ts:54-137]()`
- `[packages/mcp/mcp-client/src/connection.ts:35-52]()`
- `[packages/mcp/mcp-client/src/connection.ts:130-142]()`
- `[packages/mcp/mcp-client/src/tools.ts:135-141]()`

### 1.3 Data Flow Architecture

Title: "MCP Client Bridge Architecture & Code Mapping"

```mermaid
graph TD
    subgraph "Code Entity Space"
        HostEnv["HostEnvironmentNodeJS"]
        MCPPlugin["mcpClientApply"]
        StartConn["startConnection"]
        MCPSDK["ModelContextProtocolClient"]
        SyncTools["syncTools"]
        ToolsRegistry["ToolRuntimeRegistry"]
    end

    subgraph "Natural Language Space"
        MCPServer["ExternalMCPServerProcess"]
        AgentSystem["ReactLoopAgent"]
    end

    HostEnv --> MCPPlugin
    MCPPlugin --> StartConn
    StartConn --> MCPSDK
    MCPSDK -.-> MCPServer
    MCPSDK --> SyncTools
    SyncTools --> ToolsRegistry
    AgentSystem --> ToolsRegistry
```

**Explanation:**
- The MCP client plugin initializes in the host environment via `apply()` `[packages/mcp/mcp-client/src/index.ts:1-144]()`.
- It invokes `startConnection()` to instantiate the MCP SDK client connected to the remote MCP server `[packages/mcp/mcp-client/src/connection.ts:130-142]()`.
- Retrieved tools are synchronized and registered into the global tool runtime registry (`ctx.tools`) via `syncTools()` `[packages/mcp/mcp-client/src/tools.ts:135-141]()`.

Sources:
- `[packages/mcp/mcp-client/src/index.ts:1-144]()`
- `[packages/mcp/mcp-client/src/tools.ts:100-106]()`
- `[packages/mcp/mcp-client/src/tools.ts:135-141]()`
- `[packages/mcp/mcp-client/src/connection.ts:130-142]()`

---

## 2. Hook Protocol

The Hook Protocol enables pre-tool and lifecycle interception through external command hooks. Two dialects support popular use cases:

- **hooks-codex**: Implements Codex's `hooks.json` hook format `[packages/hooks/hooks-codex/src/index.ts:113-160]()`.
- **hooks-claude-code**: Implements Claude Code's hook dialect.

Both dialects share base semantics and runtime from the `@deepseek-ai/dsh-hook-protocol` package `[packages/hooks/hook-protocol/README.md:1-85]()`.

### 2.1 Dialect Bridge: Codex Hooks (`hooks-codex`)

The `hooks-codex` plugin loads a `hooks.json` file defining externally executable command hooks for agent lifecycle and tool execution interception `[packages/hooks/hooks-codex/src/index.ts:130-157]()`:

| Hook Event    | Harness Extension Point  | Functionality                         |
| ------------- | ----------------------- | ----------------------------------- |
| `SessionStart`| Detached Session Start  | Attach context during session init  |
| `UserPromptSubmit` | `agent/pre-step` waterfall | Intercept and rewrite user prompts  |
| `PreToolUse`  | `tools/pre-execute` waterfall | Optionally block tool execution     |
| `PostToolUse` | `tools/post-execute` waterfall | Amend context or veto tool results  |
| `Stop`        | `agent/turn-stopping` listener | Influence turn stop behavior        |

Hooks run synchronously as shell commands in the session cwd using the harness shell executor (`dsh-shell`). Input data is serialized as JSON with snake_case fields and no trailing newlines `[packages/hooks/hook-protocol/README.md:20-80]()`.

Exit codes determine hook behavior:
- Exit code **2**: block the operation. The hook's stderr is used as a blocking message.
- Other nonzero codes: logged as warnings but non-blocking.
- Hooks can add context via stdout that is appended to the next prompt as injected instructions `[packages/hooks/hook-protocol/README.md:65-75]()`.

Sources:
- `[packages/hooks/hooks-codex/src/index.ts:113-160]()`
- `[packages/hooks/hooks-codex/src/index.ts:130-157]()`
- `[packages/hooks/hook-protocol/README.md:1-85]()`

### 2.2 Outcome Integration with Agent Lifecycle

When hooks deny agent actions (prompt or tool call), the agent run aborts the step and emits a detailed error message to the session log.

Context provided by hooks is appended as durable injected instructions before the model prompt or tool invocation. The bridge emits paired durable session events `hook/invoked` and `hook/result` for audit and traceability `[packages/hooks/hooks-codex/tests/bridge.spec.ts:69-88]()`.

Sources:
- `[packages/hooks/hooks-codex/tests/bridge.spec.ts:69-88]()`

### 2.3 Example Hook Interception Flow

Title: "Hook Interception Sequence Flow"

```mermaid
sequenceDiagram
    participant AgentLoop as "ReactLoopAgent"
    participant ToolRuntime as "ToolRuntime"
    participant HooksCodex as "hooksCodexPlugin"
    participant HookProcess as "HookCommandShell"

    AgentLoop->>ToolRuntime: "execute(tool_call)"
    ToolRuntime->>HooksCodex: "waterfall(tools/pre-execute)"
    HooksCodex->>HookProcess: "runHook(stdin: JSON payload)"
    HookProcess-->>HooksCodex: "exit 2 + stderr message"
    HooksCodex-->>ToolRuntime: "PreToolDecision.deny"
    ToolRuntime-->>AgentLoop: "fail tool call"
```

**Explanation:**
- When `ToolRuntime` processes an incoming tool execution, it triggers the `tools/pre-execute` waterfall intercepted by `hooks-codex`.
- The external shell command receives the serialized payload and exits with code 2, resulting in a denial decision that aborts tool execution.

Sources:
- `[packages/hooks/hooks-codex/src/index.ts:113-160]()`
- `[packages/hooks/hooks-codex/src/index.ts:130-157]()`
- `[packages/hooks/hook-protocol/README.md:1-85]()`
- `[packages/hooks/hooks-codex/tests/bridge.spec.ts:69-88]()`

---

## 3. Skill System

The Skill System manages durable, reusable instruction sets called *skills* that define agent behaviors and instructions, authored as Markdown with frontmatter metadata.

### 3.1 Skill Registry Core (`@deepseek-ai/dsh-skill`)

The core skill package owns the Service Definition role of the skill capability seam `[packages/skill/skill/src/index.ts:1-11]()`. It provides:
- Aggregated skill catalogs from multiple providers (filesystem, runtime, bundled) for dynamic extensibility `[packages/skill/skill/src/index.ts:35-74]()`.
- Conflict resolution by rank ordering and registration sequence.
- Validation that skill names are kebab-case identifiers via `isSkillName(name)` `[packages/skill/tool-skill/src/index.ts:129-133]()`.
- Metadata describing invocation policies (`isModelInvocable`, `isUserInvocable`), resource bases (`directory`, `url`, `opaque`), and origin information `[packages/skill/tool-skill/src/index.ts:140-151]()`.

Sources:
- `[packages/skill/skill/src/index.ts:1-11]()`
- `[packages/skill/skill/src/index.ts:35-74]()`
- `[packages/skill/tool-skill/src/index.ts:129-133]()`
- `[packages/skill/tool-skill/src/index.ts:140-151]()`

### 3.2 Durable Skill Catalog & `tool-skill` Plugin

The `@deepseek-ai/dsh-tool-skill` plugin `[packages/skill/tool-skill/src/index.ts:1-27]()` registers a `skill` tool with the `ToolRuntime` `[packages/skill/tool-skill/src/index.ts:82-165]()` that:
- Requires an exact skill name parameter `[packages/skill/tool-skill/src/index.ts:83-89]()`.
- Validates the skill is model-invocable via `isModelInvocable(summary)` before loading `[packages/skill/tool-skill/src/index.ts:140-144]()`.
- Returns full skill instructions, provider name, and resource base `[packages/skill/tool-skill/src/index.ts:152-160]()`.
- Renders skill content as Markdown in the tool output for the model `[packages/skill/tool-skill/src/index.ts:128]()`.

In addition, it maintains a durable session skill catalog emitted into sessions via annotated `user/message` events with source `skill-catalog` `[packages/skill/tool-skill/src/index.ts:35-50]()`.

Sources:
- `[packages/skill/tool-skill/src/index.ts:1-27]()`
- `[packages/skill/tool-skill/src/index.ts:35-50]()`
- `[packages/skill/tool-skill/src/index.ts:82-165]()`
- `[packages/skill/tool-skill/src/index.ts:83-89]()`
- `[packages/skill/tool-skill/src/index.ts:128]()`
- `[packages/skill/tool-skill/src/index.ts:140-144]()`
- `[packages/skill/tool-skill/src/index.ts:152-160]()`

### 3.3 User-Explicit Skill Invocation & Client UI (`ui-skill`)

User messages beginning with `/` or matching `/name` where `name` corresponds to a user-invocable skill are detected deterministically as explicit skill invocation gestures.

The browser half (`@deepseek-ai/dsh-client-ui-skill`) manages suggestion fetching from the `skills/list` Remote, maintaining a session-keyed catalog cache with single-flight promises `[packages/client/ui-skill/src/client/index.ts:1-137]()`. It renders dedicated skill tool rows (`SkillRow.tsx`) and handles selection gestures `[packages/client/ui-skill/src/client/index.ts:89-92]()`.

Sources:
- `[packages/client/ui-skill/src/client/index.ts:1-137]()`
- `[packages/client/ui-skill/src/client/index.ts:89-92]()`

### 3.4 Skill System Architecture Diagram

Title: "Skill System Architecture & Integration"

```mermaid
graph TD
    subgraph "Code Entity Space"
        SkillFileSystem["SkillFileSystemProvider"]
        RuntimeProvider["RuntimeSkillProvider"]
        SkillRegistry["SkillRegistryService"]
        ToolSkillPlugin["ToolSkillPlugin"]
        ToolRuntime["ToolRuntimeRegistry"]
        ClientUISkill["ClientUISkillPlugin"]
    end

    subgraph "Natural Language Space"
        AgentLoop["ReactLoopAgent"]
        SessionStore["SessionEventLogCatalog"]
    end

    SkillFileSystem --> SkillRegistry
    RuntimeProvider --> SkillRegistry
    SkillRegistry --> ToolSkillPlugin
    ToolSkillPlugin --> SessionStore
    ToolSkillPlugin --> ToolRuntime
    AgentLoop --> ToolRuntime
    ClientUISkill -.-> SkillRegistry
```

**Explanation:**
- Providers contribute skill candidates to `SkillRegistry`.
- `tool-skill` registers the model-facing `skill` tool into `ToolRuntime` and logs `skill-catalog` message sources into session history.
- `ui-skill` connects the browser client to remote skill listing and UI rendering.

Sources:
- `[packages/skill/skill/src/index.ts:1-11]()`
- `[packages/skill/tool-skill/src/index.ts:1-171]()`
- `[packages/skill/tool-skill/src/index.ts:35-50]()`
- `[packages/skill/tool-skill/src/index.ts:82-165]()`
- `[packages/skill/tool-skill/src/index.ts:140-144]()`
- `[packages/client/ui-skill/src/client/index.ts:1-137]()`
- `[packages/client/ui-skill/src/client/index.ts:89-92]()`

---

## Sources

- `[packages/mcp/mcp-client/src/index.ts:1-144]()`
- `[packages/mcp/mcp-client/src/tools.ts:100-106]()`
- `[packages/mcp/mcp-client/src/tools.ts:135-141]()`
- `[packages/mcp/mcp-client/src/connection.ts:35-52]()`
- `[packages/mcp/mcp-client/src/connection.ts:130-142]()`
- `[packages/hooks/hooks-codex/src/index.ts:113-160]()`
- `[packages/hooks/hooks-codex/src/index.ts:130-157]()`
- `[packages/hooks/hook-protocol/README.md:1-85]()`
- `[packages/hooks/hooks-codex/tests/bridge.spec.ts:69-88]()`
- `[packages/skill/skill/src/index.ts:1-11]()`
- `[packages/skill/skill/src/index.ts:35-74]()`
- `[packages/skill/tool-skill/src/index.ts:1-27]()`
- `[packages/skill/tool-skill/src/index.ts:35-50]()`
- `[packages/skill/tool-skill/src/index.ts:82-165]()`
- `[packages/skill/tool-skill/src/index.ts:83-89]()`
- `[packages/skill/tool-skill/src/index.ts:128]()`
- `[packages/skill/tool-skill/src/index.ts:129-133]()`
- `[packages/skill/tool-skill/src/index.ts:140-144]()`
- `[packages/skill/tool-skill/src/index.ts:140-151]()`
- `[packages/skill/tool-skill/src/index.ts:152-160]()`
- `[packages/client/ui-skill/src/client/index.ts:1-137]()`
- `[packages/client/ui-skill/src/client/index.ts:89-92]()`

---

# Page: Goals, Todos, Workflows & Web Tools

# Goals, Todos, Workflows & Web Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.i18n.yaml](.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.md](.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.md)
- [.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.zh.md](.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.zh.md)
- [.agents/notes/implemented/feature/2026-07-19-model-facing-goal-tools.i18n.yaml](.agents/notes/implemented/feature/2026-07-19-model-facing-goal-tools.i18n.yaml)
- [.agents/notes/implemented/feature/2026-07-19-model-facing-goal-tools.md](.agents/notes/implemented/feature/2026-07-19-model-facing-goal-tools.md)
- [.agents/notes/implemented/feature/2026-07-19-model-facing-goal-tools.zh.md](.agents/notes/implemented/feature/2026-07-19-model-facing-goal-tools.zh.md)
- [.agents/notes/proposed/architecture/2026-07-27-session-projection-and-command-log.i18n.yaml](.agents/notes/proposed/architecture/2026-07-27-session-projection-and-command-log.i18n.yaml)
- [.agents/notes/proposed/architecture/2026-07-27-session-projection-and-command-log.md](.agents/notes/proposed/architecture/2026-07-27-session-projection-and-command-log.md)
- [.agents/notes/proposed/architecture/2026-07-27-session-projection-and-command-log.zh.md](.agents/notes/proposed/architecture/2026-07-27-session-projection-and-command-log.zh.md)
- [apps/web/tests/file-browser.e2e.ts](apps/web/tests/file-browser.e2e.ts)
- [apps/web/tests/schedule-after.e2e.ts](apps/web/tests/schedule-after.e2e.ts)
- [apps/web/tests/schedule-manual.e2e.ts](apps/web/tests/schedule-manual.e2e.ts)
- [packages/client/ui-chat/tests/chat-branch-tails.client.spec.tsx](packages/client/ui-chat/tests/chat-branch-tails.client.spec.tsx)
- [packages/client/ui-primitives/src/clipboard.ts](packages/client/ui-primitives/src/clipboard.ts)
- [packages/client/ui-primitives/tests/terminal-block.client.spec.tsx](packages/client/ui-primitives/tests/terminal-block.client.spec.tsx)
- [packages/client/ui-schedule/README.i18n.yaml](packages/client/ui-schedule/README.i18n.yaml)
- [packages/client/ui-schedule/README.md](packages/client/ui-schedule/README.md)
- [packages/client/ui-schedule/README.zh.md](packages/client/ui-schedule/README.zh.md)
- [packages/client/ui-schedule/package.json](packages/client/ui-schedule/package.json)
- [packages/client/ui-schedule/src/client/DeleteToast.tsx](packages/client/ui-schedule/src/client/DeleteToast.tsx)
- [packages/client/ui-schedule/src/client/ScheduleCatalogAction.module.css](packages/client/ui-schedule/src/client/ScheduleCatalogAction.module.css)
- [packages/client/ui-schedule/src/client/ScheduleCatalogAction.tsx](packages/client/ui-schedule/src/client/ScheduleCatalogAction.tsx)
- [packages/client/ui-schedule/src/client/TaskDetail.tsx](packages/client/ui-schedule/src/client/TaskDetail.tsx)
- [packages/client/ui-schedule/src/client/TaskEditorFields.tsx](packages/client/ui-schedule/src/client/TaskEditorFields.tsx)
- [packages/client/ui-schedule/src/client/TaskManagerPage.module.css](packages/client/ui-schedule/src/client/TaskManagerPage.module.css)
- [packages/client/ui-schedule/src/client/TaskManagerPage.tsx](packages/client/ui-schedule/src/client/TaskManagerPage.tsx)
- [packages/client/ui-schedule/src/client/clear-ended.ts](packages/client/ui-schedule/src/client/clear-ended.ts)
- [packages/client/ui-schedule/src/client/editor-timing.ts](packages/client/ui-schedule/src/client/editor-timing.ts)
- [packages/client/ui-schedule/src/client/index.ts](packages/client/ui-schedule/src/client/index.ts)
- [packages/client/ui-schedule/src/client/task-manager-locales.ts](packages/client/ui-schedule/src/client/task-manager-locales.ts)
- [packages/client/ui-schedule/tests/browser-plugin.client.spec.ts](packages/client/ui-schedule/tests/browser-plugin.client.spec.ts)
- [packages/client/ui-schedule/tests/delete-toast.client.spec.tsx](packages/client/ui-schedule/tests/delete-toast.client.spec.tsx)
- [packages/client/ui-schedule/tests/host-task-editor.client.spec.tsx](packages/client/ui-schedule/tests/host-task-editor.client.spec.tsx)
- [packages/client/ui-schedule/tests/schedule-catalog-action.client.spec.tsx](packages/client/ui-schedule/tests/schedule-catalog-action.client.spec.tsx)
- [packages/client/ui-schedule/tests/schedule-task-tab.client.spec.tsx](packages/client/ui-schedule/tests/schedule-task-tab.client.spec.tsx)
- [packages/client/ui-schedule/tests/task-manager-page.client.spec.tsx](packages/client/ui-schedule/tests/task-manager-page.client.spec.tsx)
- [packages/context/time-context/src/request-zone.ts](packages/context/time-context/src/request-zone.ts)
- [packages/context/time-context/tests/request-zone.spec.ts](packages/context/time-context/tests/request-zone.spec.ts)
- [packages/goal/command-goal/README.i18n.yaml](packages/goal/command-goal/README.i18n.yaml)
- [packages/goal/command-goal/README.md](packages/goal/command-goal/README.md)
- [packages/goal/command-goal/README.zh.md](packages/goal/command-goal/README.zh.md)
- [packages/goal/command-goal/src/index.ts](packages/goal/command-goal/src/index.ts)
- [packages/goal/command-goal/tests/command-goal.spec.ts](packages/goal/command-goal/tests/command-goal.spec.ts)
- [packages/goal/goal/README.i18n.yaml](packages/goal/goal/README.i18n.yaml)
- [packages/goal/goal/README.md](packages/goal/goal/README.md)
- [packages/goal/goal/README.zh.md](packages/goal/goal/README.zh.md)
- [packages/goal/goal/src/domain.ts](packages/goal/goal/src/domain.ts)
- [packages/goal/goal/src/fold.ts](packages/goal/goal/src/fold.ts)
- [packages/goal/goal/src/index.ts](packages/goal/goal/src/index.ts)
- [packages/goal/goal/src/runtime.ts](packages/goal/goal/src/runtime.ts)
- [packages/goal/goal/src/types.ts](packages/goal/goal/src/types.ts)
- [packages/goal/goal/tests/goal.spec.ts](packages/goal/goal/tests/goal.spec.ts)
- [packages/goal/goal/tests/projection.spec.ts](packages/goal/goal/tests/projection.spec.ts)
- [packages/goal/tool-goal/README.i18n.yaml](packages/goal/tool-goal/README.i18n.yaml)
- [packages/goal/tool-goal/README.md](packages/goal/tool-goal/README.md)
- [packages/goal/tool-goal/README.zh.md](packages/goal/tool-goal/README.zh.md)
- [packages/goal/tool-goal/package.json](packages/goal/tool-goal/package.json)
- [packages/goal/tool-goal/src/authority.ts](packages/goal/tool-goal/src/authority.ts)
- [packages/goal/tool-goal/src/index.ts](packages/goal/tool-goal/src/index.ts)
- [packages/goal/tool-goal/tests/tool-goal.spec.ts](packages/goal/tool-goal/tests/tool-goal.spec.ts)
- [packages/plan/plan-mode/src/client.ts](packages/plan/plan-mode/src/client.ts)
- [packages/plan/plan-mode/src/types.ts](packages/plan/plan-mode/src/types.ts)
- [packages/plan/plan-mode/tests/projection.spec.ts](packages/plan/plan-mode/tests/projection.spec.ts)
- [packages/schedule/schedule/src/domain.ts](packages/schedule/schedule/src/domain.ts)
- [packages/schedule/schedule/src/index.ts](packages/schedule/schedule/src/index.ts)
- [packages/schedule/schedule/tests/cron.spec.ts](packages/schedule/schedule/tests/cron.spec.ts)
- [packages/schedule/schedule/tests/daily.spec.ts](packages/schedule/schedule/tests/daily.spec.ts)
- [packages/schedule/schedule/tests/domain.spec.ts](packages/schedule/schedule/tests/domain.spec.ts)
- [packages/schedule/schedule/tests/weekly.spec.ts](packages/schedule/schedule/tests/weekly.spec.ts)
- [packages/util/time/README.i18n.yaml](packages/util/time/README.i18n.yaml)
- [packages/util/time/README.md](packages/util/time/README.md)
- [packages/util/time/README.zh.md](packages/util/time/README.zh.md)
- [packages/util/time/src/duration.ts](packages/util/time/src/duration.ts)
- [packages/util/time/src/index.ts](packages/util/time/src/index.ts)
- [packages/util/time/src/instant.ts](packages/util/time/src/instant.ts)
- [packages/util/time/tests/duration.spec.ts](packages/util/time/tests/duration.spec.ts)
- [packages/util/time/tests/instant.spec.ts](packages/util/time/tests/instant.spec.ts)

</details>



This page documents the systems and tools for managing goals, todos, workflow runs, web environment observation, and temporal scheduling in DeepSeek Harness (`dsh`). Together, these subsystems enable autonomous agent planning, progress tracking, multi-step orchestration, external knowledge retrieval, and timed actions.

---

## 1. Goal System

The goal domain implements durable long-running objectives that agents autonomously advance through multiple conversational rounds. This system maintains persistent goal state with phases and revision control supporting concurrency and human-agent collaboration.

### Implementation & Components

- The goal system is implemented as the `@deepseek-ai/dsh-goal` plugin, initialized in `[packages/goal/goal/src/index.ts:1-184]()`. It registers three core tools in the global tool registry (`ctx.tools`) via the companion package `@deepseek-ai/dsh-tool-goal` `[packages/goal/tool-goal/src/index.ts:1-324]()`:
  - `create_goal`: initializes a new goal.
  - `get_goal`: retrieves the current goal state and metadata.
  - `update_goal`: manages transitions across goal phases (`edit`, `pause`, `resume`, `complete`, `blocked`).

- Core data constructs:
  - **GoalRef**: an identifier with ID and revision for concurrency control `[packages/goal/goal/src/types.ts:1-120]()`.
  - **GoalProjectionState**: maintained via session projections for current goal state and validation `[packages/goal/goal/src/index.ts:162-169]()`.
  - **GoalRuntimeState**: holds process-local activation and revision state `[packages/goal/goal/src/index.ts:180-184]()`.

- Session events of type `goal/change` are strictly folded `[packages/goal/goal/src/index.ts:146-159]()` ensuring invariants on phases, rounds, and input validation to produce consistent goal state projections.

- Input validation includes:
  - Rejecting empty or whitespace-only objectives.
  - Enforcing positive integer round caps and validating max rounds.
  - Enforcing exclusive tool execution mode to ensure serialized state updates `[packages/goal/tool-goal/tests/tool-goal.spec.ts:152-167]()`.

### Usage & Behavior

- Goals evolve through multiple agent turns/rounds advancing phases `[packages/goal/goal/tests/goal.spec.ts:103-153]()`.
- The system emits durable goal change events, from which goal state snapshots are derived.
- Process-local activations (e.g., armed, disarmed) manage continuation and steering states.
- The UI component `GoalBar` (client-side React) presents goal status inline with rich iconography and editing capabilities, utilizing projected goal snapshots and injected activations `[packages/client/ui-goal/src/client/GoalBar.tsx:1-100]()`.

```mermaid
graph TD
    subgraph Natural_Language_Space
        GoalNL["User defines a long-running objective"]
    end

    subgraph Code_Entity_Space
        GoalPlugin["@deepseek-ai/dsh-goal"]
        GoalToolPkg["@deepseek-ai/dsh-tool-goal"]
        GoalSvc["GoalService class"]
        GoalProj["goalProjectionDefinition"]
        ToolsReg["ctx.tools registry"]
    end

    GoalNL --> GoalPlugin
    GoalPlugin --> GoalProj
    GoalPlugin --> GoalSvc
    GoalSvc --> GoalToolPkg
    GoalToolPkg --> ToolsReg
```
Sources:  
[packages/goal/goal/src/index.ts:1-184]()  
[packages/goal/goal/src/index.ts:146-169]()  
[packages/goal/goal/src/index.ts:180-184]()  
[packages/goal/tool-goal/src/index.ts:1-324]()  
[packages/goal/goal/tests/goal.spec.ts:103-153]()  
[packages/goal/tool-goal/tests/tool-goal.spec.ts:152-167]()  
[packages/client/ui-goal/src/client/GoalBar.tsx:1-100]()  
[packages/goal/goal/src/types.ts:1-120]()

---

## 2. Todo Tracking & Standing Plans

The Todo system offers agents a structured task list interface, which they update as a whole snapshot to plan and track progress through multi-step tasks.

### Core Tool: `todo_write`

- Registered by the `@deepseek-ai/dsh-tool-todo` package which depends on session projections for the `todos` state `[packages/todo/tool-todo/src/index.ts:1-100]()`.
- The tool expects a complete list of TodoItems each with:
  - `content`: non-empty, trimmed string.
  - `status`: one of `'pending'`, `'in_progress'`, or `'completed'`.
- Validation enforces uniqueness of content strings and concurrency rules:
  - One or several `in_progress` items allowed depending on the deployment flag `allowParallelInProgress`.
- Calls append a `todo/write` event to the Session, and replay is last-write-wins.
- Todo state resets to `null` on each `turn/start` to indicate a new cycle `[packages/todo/tool-todo/src/index.ts:1-100]()`.

### UI Integration

- The Todo list is surfaced in the conversation view via a `TodoPanel` React component.
- It displays counts of todo statuses and supports collapsed/expanded views.
- Tools middleware owns presentation rows keyed to each `todo_write` call, enabling consistent replay.
- The design favors session event-backed rendering rather than embedding todos as direct Surface nodes for composability and traceability.

Sources:  
[packages/todo/tool-todo/src/index.ts:1-100]()

---

## 3. Workflow Runs & UI

Workflows enable live monitoring and management of multi-step or multi-agent orchestration runs.

### WorkflowRunPanel (React Component)

- Displays workflow run phases, member session states, and overall status.
- Uses internal enums (`WorkflowRunStatus`) for consistent UI states (e.g., running, completed, failed).
- Auto-expands phases containing active or abnormal workflow members.
- Clicking a workflow member focuses the associated subagent session.
- Implementation located at `[packages/client/ui-workflow-run/src/client/WorkflowRunPanel.tsx]()`, with supporting model types in the same package.

### Data Model & Mapping

- Workflow run members are identified via subagent SessionIds.
- Workflow state is captured by `WorkflowRunStatus` enum and `WorkflowRunMemberData` models.
- Disclosure rows (`DisclosureRow`) provide phased UI expand/collapse behavior.

```mermaid
graph TD
    subgraph Natural_Language_Space
        User["User views Workflow progress"]
    end

    subgraph Code_Entity_Space
        WRPanel["WorkflowRunPanel.tsx"]
        WRStatus["WorkflowRunStatus enum"]
        WRMember["WorkflowRunMemberData model"]
        SessionId["SessionId subagent"]
        Disclosure["DisclosureRow for phased expansion"]
    end

    User --> WRPanel
    WRPanel -->|renders status via| WRStatus
    WRPanel -->|iterates over members| WRMember
    WRMember -->|links to| SessionId
    WRPanel -->|uses DisclosureRow for phase expansion| Disclosure
```
Sources:  
[packages/client/ui-workflow-run/src/client/WorkflowRunPanel.tsx]()

---

## 4. Web Fetch & Search Tools

The web search and fetch subsystem provides model-facing tools and a web capability seam to query and retrieve web content, integrated with session events and UI cards.

### Web Tools & Capability

- The `@deepseek-ai/dsh-tool-web` package registers two tools:  
  - `web_search`: accepts multiple queries, queries multiple providers concurrently, merges results, disables failing providers, and emits session events for UI cards.  
  - `web_fetch`: fetches raw URLs, converts HTML to Markdown, caps output size, and emits session events presenting fetched content as cards.

- Events emitted have card types `card: 'web'` and kinds `search` or `fetch` for specialized client rendering `[packages/web/tool-web/src/search.ts:1-100]`, `[packages/web/tool-web/src/fetch.ts:1-100]()`.

### DeepSeek Search Provider

- Provided by `@deepseek-ai/dsh-web-search-deepseek` as `DeepSeekSearchProvider`.
- Integrates DeepSeek's native server tool identified as `web_search_20250305` `[packages/web/web-search-deepseek/src/provider.ts:15-174]()`.
- Calls Anthropic's "Messages" API with formatted requests; maps results into standard `WebSearchResult` format including snippets and answer text.
- Detects availability based on presence of API key or account token resolver `[packages/web/web-search-deepseek/tests/deepseek.spec.ts:164-173]()`.
- Maintains secret-free LLM request logs for debugging `[packages/web/web-search-deepseek/src/provider.ts:55-77]()`.

### Architecture Diagram

```mermaid
graph LR
    UserQuery["User Message Agent Model"]
    WebCapability["ctx.web capability seam"]
    SearchTool["web_search Tool"]
    FetchTool["web_fetch Tool"]
    DeepSeekSearchProvider["DeepSeekSearchProvider"]
    SearchAPIs["Other Search Providers"]
    FetchAPI["Raw URL Fetch + Turndown"]
    Results["Session Events & Projections"]
    UI["Client Tool Views card: 'web'"]

    UserQuery --> WebCapability
    WebCapability --> SearchTool
    WebCapability --> FetchTool
    SearchTool --> DeepSeekSearchProvider
    SearchTool --> SearchAPIs
    DeepSeekSearchProvider -->|Anthropic Messages API| DeepSeekSearchAPI["DeepSeek Search API"]
    FetchTool --> FetchAPI
    DeepSeekSearchAPI --> DeepSeekSearchProvider
    DeepSeekSearchProvider --> Results
    SearchAPIs --> SearchTool
    FetchAPI --> FetchTool
    SearchTool --> Results
    FetchTool --> Results
    Results --> UI
```

Sources:  
[packages/web/tool-web/src/search.ts:1-100]()  
[packages/web/tool-web/src/fetch.ts:1-100]()  
[packages/web/web-search-deepseek/src/provider.ts:15-174]()  
[packages/web/web-search-deepseek/src/provider.ts:55-77]()  
[packages/web/web-search-deepseek/tests/deepseek.spec.ts:164-173]()

---

## 5. Schedule & Time Context System

The scheduling and time context subsystem combines temporal reasoning, durable reminders, and explicit time zone awareness integrated within conversation sessions. This functionality is optionally bundled and must be explicitly enabled.

### Time Context Plugin (`@deepseek-ai/dsh-time-context`)

- Injects durable clock readings as user messages into session logs per request step, providing timestamps and time zone context `[packages/context/time-context/src/index.ts:1-120]()`.

- Computes derived information:
  - Browser or configured IANA time zone for display and interpretation `[packages/context/time-context/src/request-zone.ts:1-80]()`.
  - Duration elapsed since previous model-visible user/assistant message for temporal awareness `[packages/context/time-context/src/index.ts:1-120]()`.

- Registers a `timeContext` session projection maintaining timestamps and enforcing monotonicity and formatting invariants `[packages/context/time-context/src/invariant.ts:1-90]()`.

- Clock readings are visible to models and durable, participating in replay, compaction, and export `[packages/experimental/schedule-bundle/README.md:1-100]()`.

### Shared Time Vocabulary (`@deepseek-ai/dsh-util-time`)

- Handles parsing, validation, and domain translation of wall-clock selectors, offsets, and instants across schedule boundaries and time context components `[.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.md:1-32]()`.
- `Duration` is implemented as an immutable class providing millisecond spans and whole-part decomposition (`decompose()`) `[.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.md:21]()`.
- Parsers such as `parseOffsetInstant`, `parseLocalCalendar`, and `canonicalizeTimeZone` return discriminated results rather than raising errors directly across wire boundaries `[.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.md:15]()`.

### Durable Scheduling (`@deepseek-ai/dsh-schedule`)

- Implements durable reminders of several kinds, persisted via `schedule/change` session events `[packages/schedule/schedule/src/index.ts:1-150]()`:
  - `after`: reminders delayed some seconds after creation.
  - `at`: reminders scheduled at an absolute time with explicit time zone.
  - `every`: fixed-rate recurring reminders aligned on creation or update.

- Provides strict validation for dates, times, daylight-saving gaps, and progression of scheduled instants.

- A Schedule owner agent manages timers for root agent sessions and injects follow-ups when reminders become due `[packages/schedule/schedule/src/index.ts:1-150]()`.

- Schedule tools (`schedule_create`, `schedule_list`, `schedule_update`, `schedule_delete`) are registered within agents' presets only if the schedule service is available `[packages/schedule/tool-schedule/README.md:1-118]`, `[packages/experimental/schedule-bundle/README.md:1-100]()`.

- Client UI integration is tested extensively via React client specifications `[packages/client/ui-schedule/tests/task-manager-page.client.spec.tsx:1-138]()` and web e2e scenarios `[apps/web/tests/schedule-after.e2e.ts:1-151]()`.

### Time Context & Schedule Data Flow Diagram

```mermaid
graph LR
    UserMsg["User Message + clientTimeZone"]
    TimeContext["@deepseek-ai/dsh-time-context Plugin"]
    Invariant["Temporal Monotonicity & Format Checks"]
    ScheduleTools["schedule_create schedule_list schedule_update schedule_delete Tools"]
    EventLog["schedule/change Event Log"]
    OwnerAgent["Schedule Owner Agent Timer + followup"]
    FollowupQueue["agent.followup() Queue"]

    UserMsg --> TimeContext
    TimeContext --> Invariant
    ScheduleTools --> EventLog
    EventLog --> OwnerAgent
    OwnerAgent --> FollowupQueue
```

Sources:  
[packages/context/time-context/src/index.ts:1-120]()  
[packages/context/time-context/src/request-zone.ts:1-80]()  
[packages/context/time-context/src/invariant.ts:1-90]()  
[packages/schedule/schedule/src/index.ts:1-150]()  
[packages/schedule/tool-schedule/README.md:1-118]()  
[packages/experimental/schedule-bundle/README.md:1-100]()  
[packages/client/ui-schedule/tests/task-manager-page.client.spec.tsx:1-138]()  
[apps/web/tests/schedule-after.e2e.ts:1-151]()  
[.agents/notes/implemented/architecture/2026-09-24-shared-time-vocabulary.md:1-32]()

---

## Summary Diagram: System Bridging Natural Language Space to Code Entities

```mermaid
graph TD
    subgraph Natural_Language_Space
        GoalNL["Manage Long-Running Goals"]
        TodoNL["Track and Update Todos"]
        WorkflowNL["Monitor Workflow Runs"]
        WebFetchNL["Search and Fetch Web Data"]
        ScheduleNL["Temporal Scheduling & Reminders"]
    end

    subgraph Code_Entities
        GoalPlugin["@deepseek-ai/dsh-goal"]
        GoalTools["create_goal get_goal update_goal Tools dsh-tool-goal"]
        TodoPlugin["@deepseek-ai/dsh-tool-todo"]
        TodoToolWrite["todo_write Tool"]
        TodoUI["TodoPanel Component"]
        WorkflowUI["ui-workflow-run/WorkflowRunPanel.tsx"]
        WorkflowData["WorkflowRunStatus Enum & WorkflowRunMember Data"]
        WebPlugin["@deepseek-ai/dsh-tool-web"]
        WebSearch["web_search Tool & search.ts"]
        WebFetch["web_fetch Tool & fetch.ts"]
        DeepSeekSearchProvider["DeepSeekSearchProvider"]
        TimeContextPlugin["@deepseek-ai/dsh-time-context"]
        SchedulePlugin["@deepseek-ai/dsh-schedule"]
        ScheduleEvent["schedule/change Event Fold & Owner Agent"]
        ScheduleBundle["@deepseek-ai/dsh-experimental-schedule-bundle"]
    end

    GoalNL --> GoalPlugin
    GoalPlugin --> GoalTools

    TodoNL --> TodoPlugin
    TodoPlugin --> TodoToolWrite
    TodoToolWrite --> TodoUI

    WorkflowNL --> WorkflowUI
    WorkflowUI --> WorkflowData

    WebFetchNL --> WebPlugin
    WebPlugin --> WebSearch
    WebPlugin --> WebFetch
    WebSearch --> DeepSeekSearchProvider

    ScheduleNL --> ScheduleBundle
    ScheduleBundle --> TimeContextPlugin
    ScheduleBundle --> SchedulePlugin
    SchedulePlugin --> ScheduleEvent
```

Sources:  
[packages/goal/goal/src/index.ts:1-184]()  
[packages/goal/tool-goal/src/index.ts:1-324]()  
[packages/todo/tool-todo/src/index.ts:1-100]()  
[packages/client/ui-workflow-run/src/client/WorkflowRunPanel.tsx]()  
[packages/web/tool-web/src/search.ts:1-100]()  
[packages/web/tool-web/src/fetch.ts:1-100]()  
[packages/web/web-search-deepseek/src/provider.ts:15-174]()  
[packages/context/time-context/src/index.ts:1-120]()  
[packages/schedule/schedule/src/index.ts:1-150]()  
[packages/experimental/schedule-bundle/README.md:1-100]()

---

# Page: Python SDK & Runtime Distribution

# Python SDK & Runtime Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.i18n.yaml](.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md](.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md)
- [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.zh.md](.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.zh.md)
- [.agents/notes/implemented/bug-fix/2026-11-01-locked-python-runtime-deploy.i18n.yaml](.agents/notes/implemented/bug-fix/2026-11-01-locked-python-runtime-deploy.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-11-01-locked-python-runtime-deploy.md](.agents/notes/implemented/bug-fix/2026-11-01-locked-python-runtime-deploy.md)
- [.agents/notes/implemented/bug-fix/2026-11-01-locked-python-runtime-deploy.zh.md](.agents/notes/implemented/bug-fix/2026-11-01-locked-python-runtime-deploy.zh.md)
- [.github/workflows/python-release.yml](.github/workflows/python-release.yml)
- [packages/boot/app-boot/src/package-meta.ts](packages/boot/app-boot/src/package-meta.ts)
- [packages/boot/app-boot/tests/hooks-thread-stack.ts](packages/boot/app-boot/tests/hooks-thread-stack.ts)
- [packages/boot/app-boot/tests/package-meta.spec.ts](packages/boot/app-boot/tests/package-meta.spec.ts)
- [packages/core/agent-loop/tests/resource-lifecycle.spec.ts](packages/core/agent-loop/tests/resource-lifecycle.spec.ts)
- [packages/sdk/client/README.i18n.yaml](packages/sdk/client/README.i18n.yaml)
- [packages/sdk/client/README.md](packages/sdk/client/README.md)
- [packages/sdk/client/README.zh.md](packages/sdk/client/README.zh.md)
- [packages/sdk/protocol/README.i18n.yaml](packages/sdk/protocol/README.i18n.yaml)
- [packages/sdk/protocol/README.md](packages/sdk/protocol/README.md)
- [packages/sdk/protocol/README.zh.md](packages/sdk/protocol/README.zh.md)
- [packages/sdk/protocol/src/types.ts](packages/sdk/protocol/src/types.ts)
- [packages/sdk/server/README.i18n.yaml](packages/sdk/server/README.i18n.yaml)
- [packages/sdk/server/README.md](packages/sdk/server/README.md)
- [packages/sdk/server/README.zh.md](packages/sdk/server/README.zh.md)
- [packages/sdk/server/src/index.ts](packages/sdk/server/src/index.ts)
- [packages/sdk/server/src/server.ts](packages/sdk/server/src/server.ts)
- [packages/sdk/server/tests/built-scope-carrier.e2e.ts](packages/sdk/server/tests/built-scope-carrier.e2e.ts)
- [packages/sdk/server/tests/plugin-apply.spec.ts](packages/sdk/server/tests/plugin-apply.spec.ts)
- [packages/sdk/server/tests/server.spec.ts](packages/sdk/server/tests/server.spec.ts)
- [python/development.i18n.yaml](python/development.i18n.yaml)
- [python/development.md](python/development.md)
- [python/development.zh.md](python/development.zh.md)
- [python/sdk-runtime/README.i18n.yaml](python/sdk-runtime/README.i18n.yaml)
- [python/sdk-runtime/README.md](python/sdk-runtime/README.md)
- [python/sdk-runtime/README.zh.md](python/sdk-runtime/README.zh.md)
- [python/sdk-runtime/hatch_build.py](python/sdk-runtime/hatch_build.py)
- [python/sdk-runtime/src/deepseek_harness_runtime/__init__.py](python/sdk-runtime/src/deepseek_harness_runtime/__init__.py)
- [python/sdk/README.i18n.yaml](python/sdk/README.i18n.yaml)
- [python/sdk/README.md](python/sdk/README.md)
- [python/sdk/README.zh.md](python/sdk/README.zh.md)
- [python/sdk/src/deepseek_harness/api.py](python/sdk/src/deepseek_harness/api.py)
- [python/sdk/src/deepseek_harness/client.py](python/sdk/src/deepseek_harness/client.py)
- [python/sdk/tests/manual_sdk_agent_smoke.py](python/sdk/tests/manual_sdk_agent_smoke.py)
- [python/sdk/tests/test_bundled_runtime.py](python/sdk/tests/test_bundled_runtime.py)
- [python/sdk/tests/test_client.py](python/sdk/tests/test_client.py)
- [python/sdk/tests/test_release_version.py](python/sdk/tests/test_release_version.py)
- [python/sdk/tests/test_runtime_resolution.py](python/sdk/tests/test_runtime_resolution.py)
- [python/sdk/tests/test_smoke_model.py](python/sdk/tests/test_smoke_model.py)
- [scripts/build-exe-for-python-sdk-staging.spec.ts](scripts/build-exe-for-python-sdk-staging.spec.ts)
- [scripts/build-exe-for-python-sdk-staging.ts](scripts/build-exe-for-python-sdk-staging.ts)
- [scripts/build-exe-for-python-sdk.spec.ts](scripts/build-exe-for-python-sdk.spec.ts)
- [scripts/build-exe-for-python-sdk.ts](scripts/build-exe-for-python-sdk.ts)
- [scripts/build-python-release.py](scripts/build-python-release.py)
- [scripts/executable-packaging.spec.ts](scripts/executable-packaging.spec.ts)
- [scripts/executable-packaging.ts](scripts/executable-packaging.ts)
- [scripts/no-unknown-casts.baseline.json](scripts/no-unknown-casts.baseline.json)
- [scripts/python-runtime-deploy.pnpmfile.d.mts](scripts/python-runtime-deploy.pnpmfile.d.mts)
- [scripts/python-runtime-deploy.spec.ts](scripts/python-runtime-deploy.spec.ts)
- [scripts/smoke-python-runtime.py](scripts/smoke-python-runtime.py)
- [scripts/verify-package-meta.spec.ts](scripts/verify-package-meta.spec.ts)
- [scripts/verify-package-meta.ts](scripts/verify-package-meta.ts)
- [scripts/verify-runtime-closure.ts](scripts/verify-runtime-closure.ts)

</details>



The Python SDK (`deepseek-harness-sdk`) and runtime binary distribution (`deepseek-harness-runtime-bin`) enable Python users to programmatically interact with the DeepSeek Harness (DSH) agent system, which is natively implemented in Node.js [python/sdk-runtime/README.md:5-6](). This ecosystem comprises two tightly coupled components that allow Python developers to invoke advanced agent workflows without requiring a manual Node.js installation [python/sdk-runtime/README.md:5-13]().

Sources: [python/sdk-runtime/README.md:5-13]()

---

## Architecture & Data Flow

The Python SDK acts as client software that lazily spawns the embedded Node.js runtime executable as a subprocess [python/sdk-runtime/README.md:9-10](). Communication occurs over a JSON-RPC protocol tunneled on the subprocess's standard IO streams (`stdin/stdout`) [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:9-10](). The runtime subprocess embeds Cordis—the plugin-centric framework powering DSH—including the core agent loop, LLM adapters, and registered tools [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:34-41]().

### Diagram: Python SDK & Runtime Component Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserSessionRun["UserSessionRun"] -->|invokes| DeepSeekHarnessClient["DeepSeekHarnessClient"]
        DeepSeekHarnessClient -->|spawns| HarnessSubprocessRuntime["HarnessSubprocessRuntime"]
        HarnessSubprocessRuntime -->|JSON-RPC over stdio| SingleFileExecutable["SingleFileExecutable"]
    end

    subgraph "CodeEntitySpace"
        DeepSeekHarnessClient ---|"Defined in python/sdk/src/deepseek_harness/client.py"|
        DeepSeekHarnessAPI["DeepSeekHarness"] ---|"Defined in python/sdk/src/deepseek_harness/api.py"|
        RuntimeModuleAPI["bundled_runtime_path"] ---|"Defined in python/sdk-runtime/src/deepseek_harness_runtime/__init__.py"|
        SingleFileExecutable ---|"Built by scripts/build-exe-for-python-sdk.ts"|
    end

    subgraph "DistributionSpace"
        PkgSDK["deepseek-harness-sdk"] -->|depends on| PkgRuntime["deepseek-harness-runtime-bin"]
    end
```
Sources:  
[python/sdk/src/deepseek_harness/api.py:16-40](), [python/sdk/src/deepseek_harness/client.py:10-100](),  
[python/sdk-runtime/src/deepseek_harness_runtime/__init__.py:49-118](), [scripts/build-exe-for-python-sdk.ts:1-150]()

---

## Runtime Distribution (`deepseek-harness-runtime-bin`) & Resource Management

The runtime package delivers a self-contained Node.js executable embedded in a Python wheel, supporting Linux (x64, arm64), macOS (arm64, x64), and Windows (x64) [python/sdk-runtime/README.md:5-12]().

### Runtime Carriers

| Carrier Type | Description | Use Case |
| --- | --- | --- |
| **Single-File Executable (SEA)** | Native executable (`deepseek-harness-sdk-runtime-<platform>-<arch>`) bundling the Node runtime with a virtual filesystem (`/snapshot/`) of ESM modules [python/sdk-runtime/README.md:11-12](), [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:17-20](). | Production runtime [python/sdk-runtime/README.md:39-41]() |
| **Node.js Closure (Development)** | Unpacked Node.js closure under `runtime/node/`; requires system Node.js ≥22 [python/sdk-runtime/README.md:39-41](). | Development and debugging [python/sdk-runtime/README.md:39-41](), [python/sdk-runtime/src/deepseek_harness_runtime/__init__.py:11-15]() |

The SEA executable is built using [@yao-pkg/pkg](https://github.com/yao-pkg/pkg) in enhanced SEA mode [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:17-20](). This mode embeds a snapshot virtual filesystem while preserving Node ESM loader behavior, supporting dynamic imports and top-level `await` with no ESM-to-CJS transpilation [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:17-20]().

### Module API & Resource Resolution

The runtime module exposes helpers to locate bundles, manage resource downloads, and execute launcher logic [python/sdk-runtime/README.md:43-51]():
- `bundled_package_dir() -> Path` returns the installed module-data root and verifies release metadata [python/sdk-runtime/README.md:45](), [python/sdk-runtime/src/deepseek_harness_runtime/__init__.py:49-55]().
- `bundled_runtime_path() -> Path` returns the platform executable path after validating sidecars (such as ripgrep and spawn helpers) [python/sdk-runtime/README.md:46](), [python/sdk-runtime/src/deepseek_harness_runtime/__init__.py:58-95]().
- `resolve_bundled_launch_args(mode=None) -> tuple[str, ...]` selects between `exe` and `node` modes based on explicit arguments or `DSH_RUNTIME_MODE` [python/sdk-runtime/README.md:47](), [python/sdk-runtime/src/deepseek_harness_runtime/__init__.py:98-118]().
- `download_office() -> Path` and `download_primary_runtime() -> Path` explicitly fetch optional authoring environments and Office sidecars with integrity hashing [python/sdk-runtime/README.md:24-27,48-49]().

Sources:  
[python/sdk-runtime/README.md:5-54](), [python/sdk-runtime/src/deepseek_harness_runtime/__init__.py:1-159](),  
[.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:17-41]()

---

## Internal Python Code Runtime Protocol (`code-runtime-python`)

The runtime supports executing Python code inside an agent turn (e.g., via the `run_code` tool) by forking a CPython subprocess. This subprocess communicates via a custom JSON-lines protocol over a separate file descriptor (`fd 3`), distinct from standard `stdin/stdout`.

### Protocol Frame Types

| Frame Type | Purpose |
| --- | --- |
| **BootMessage** | Host initiates boot parameters including resource policies. |
| **BootAckMessage** | Python process confirms readiness. |
| **CallMessage** | Python requests a remote method invocation in the runtime host. |
| **ReplyMessage** | Runtime host replies to Python call messages. |
| **LogMessage** | Streamed logs (partial or complete), including truncation indicators. |
| **DoneMessage** | Indicates completion, containing return values or error info. |

### Diagram: Python Code Runtime Protocol Data Flow
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        HostNode["NodejsHostProcess"] -. spawns .-> PythonChild["PythonSubprocess"]
        HostNode -->|BootMessageFd3| PythonChild
        PythonChild -->|BootAckMessageFd3| HostNode
        PythonChild -->|CallMessageFd3| HostNode
        HostNode -->|ReplyMessageFd3| PythonChild
        PythonChild -->|LogMessageFd3| HostNode
        PythonChild -->|DoneMessageFd3| HostNode
    end

    subgraph "CodeEntitySpace"
        ProtocolDef["ProtocolDefinitions"] ---|"Defined in packages/experimental/code-runtime-python/src/protocol.ts"|
        ProtocolSpec["ProtocolTests"] ---|"Tested in packages/experimental/code-runtime-python/tests/protocol.spec.ts"|
    end
```
Sources:  
[packages/experimental/code-runtime-python/src/protocol.ts:1-155](),  
[packages/experimental/code-runtime-python/tests/protocol.spec.ts:11-110]()

---

## Build & Release Workflow

The build and release pipeline produces versioned Python wheels for `deepseek-harness-sdk` and `deepseek-harness-runtime-bin` [python/sdk-runtime/README.md:5-6](), [python/sdk-runtime/README.md:11-12](). It builds native Node.js single-file executable runtime binaries targeting Linux (x64, arm64), macOS (arm64, x64), and Windows (x64) [python/sdk-runtime/README.md:11-12](), [scripts/build-exe-for-python-sdk.ts:75-78]().

### Diagram: Build & Release Pipeline
```mermaid
graph TD
    subgraph "BuildSpace"
        RootPkgJson["RootPackageJson"] -->|version info| BuildPythonRelease["scripts/build-python-release.py"]
        SdkRuntimePkgJson["RuntimeClosureManifest"] -->|defines dependencies| BuildExeScript["scripts/build-exe-for-python-sdk.ts"]
    end

    subgraph "ExecutionSpace"
        WorkflowBuildExe["GitHubActionWorkflow"] -->|invokes| BuildExeScript
        BuildExeScript -->|pnpm deploy --legacy| ClosureDir["ClosureDeploymentTree"]
        ClosureDir -->|pkg --sea| SEABinary["SingleFileExecutableBinary"]
        WorkflowBuildExe -->|uv build| PythonWheelArtifacts["PythonWheelArtifacts"]
    end

    subgraph "ArtifactSpace"
        SEABinary -->|packaged into| RuntimeWheel["deepseek-harness-runtime-bin"]
        SDKWheel["deepseek-harness-sdk"]
    end
```

### Implementation Details

- Target triples like `node24-linux-x64` are parsed and validated by `Target` in `scripts/build-exe-for-python-sdk.ts` [scripts/build-exe-for-python-sdk.ts:91-156]().
- Uses `pnpm deploy --legacy` to create a symlink-free closure deploy tree [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:50-52]().
- Native addons (`node-pty`, ripgrep binaries) are bundled or rebuilt for compatibility [.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:50-52]().
- `scripts/build-python-release.py` stages release-form wheels and pins `deepseek-harness-sdk` to the exact runtime version [scripts/build-python-release.py:20-97]().

Sources:  
[scripts/build-exe-for-python-sdk.ts:1-156](), [scripts/build-python-release.py:20-97](),  
[.agents/notes/implemented/architecture/2026-07-10-single-file-executable-sdk-runtime-distribution.md:49-52]()

---

# Page: Experimental Packages: Agent Teams, WebWorker Runtime & Inspector

# Experimental Packages: Agent Teams, WebWorker Runtime & Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/tests/forge-panel.e2e.ts](apps/web/tests/forge-panel.e2e.ts)
- [apps/web/tests/question-composer-recommended.e2e.ts](apps/web/tests/question-composer-recommended.e2e.ts)
- [docs/subsystems/forge.i18n.yaml](docs/subsystems/forge.i18n.yaml)
- [docs/subsystems/forge.md](docs/subsystems/forge.md)
- [docs/subsystems/forge.zh.md](docs/subsystems/forge.zh.md)
- [packages/boot/hmr/tests/modules.spec.ts](packages/boot/hmr/tests/modules.spec.ts)
- [packages/client/ui-sidebar-documentpreview/tests/document-preview-license-bundle.client.spec.ts](packages/client/ui-sidebar-documentpreview/tests/document-preview-license-bundle.client.spec.ts)
- [packages/client/ui-sidebar-terminal/tests/bundle-split.client.spec.ts](packages/client/ui-sidebar-terminal/tests/bundle-split.client.spec.ts)
- [packages/experimental/client-ui-forge/README.i18n.yaml](packages/experimental/client-ui-forge/README.i18n.yaml)
- [packages/experimental/client-ui-forge/README.md](packages/experimental/client-ui-forge/README.md)
- [packages/experimental/client-ui-forge/README.zh.md](packages/experimental/client-ui-forge/README.zh.md)
- [packages/experimental/client-ui-forge/package.json](packages/experimental/client-ui-forge/package.json)
- [packages/experimental/client-ui-forge/src/client/ChangesTab.module.css](packages/experimental/client-ui-forge/src/client/ChangesTab.module.css)
- [packages/experimental/client-ui-forge/src/client/ChangesTab.tsx](packages/experimental/client-ui-forge/src/client/ChangesTab.tsx)
- [packages/experimental/client-ui-forge/src/client/DiffFile.tsx](packages/experimental/client-ui-forge/src/client/DiffFile.tsx)
- [packages/experimental/client-ui-forge/src/client/locales.ts](packages/experimental/client-ui-forge/src/client/locales.ts)
- [packages/experimental/client-ui-forge/src/client/mount.ts](packages/experimental/client-ui-forge/src/client/mount.ts)
- [packages/experimental/client-ui-forge/src/index.ts](packages/experimental/client-ui-forge/src/index.ts)
- [packages/experimental/client-ui-forge/src/lens-version.ts](packages/experimental/client-ui-forge/src/lens-version.ts)
- [packages/experimental/client-ui-forge/src/local-diff.ts](packages/experimental/client-ui-forge/src/local-diff.ts)
- [packages/experimental/client-ui-forge/src/panel.ts](packages/experimental/client-ui-forge/src/panel.ts)
- [packages/experimental/client-ui-forge/src/types.ts](packages/experimental/client-ui-forge/src/types.ts)
- [packages/experimental/client-ui-forge/tests/changes-tab.client.spec.tsx](packages/experimental/client-ui-forge/tests/changes-tab.client.spec.tsx)
- [packages/experimental/client-ui-forge/tests/controller.host.spec.ts](packages/experimental/client-ui-forge/tests/controller.host.spec.ts)
- [packages/experimental/client-ui-forge/tests/diff-review.client.spec.tsx](packages/experimental/client-ui-forge/tests/diff-review.client.spec.tsx)
- [packages/experimental/client-ui-forge/tests/local-diff.host.spec.ts](packages/experimental/client-ui-forge/tests/local-diff.host.spec.ts)
- [packages/experimental/client-ui-forge/tests/mount.client.spec.ts](packages/experimental/client-ui-forge/tests/mount.client.spec.ts)
- [packages/experimental/client-ui-forge/tsconfig.client.json](packages/experimental/client-ui-forge/tsconfig.client.json)
- [packages/experimental/client-ui-forge/tsconfig.host.json](packages/experimental/client-ui-forge/tsconfig.host.json)
- [packages/experimental/creation-recommendations/README.i18n.yaml](packages/experimental/creation-recommendations/README.i18n.yaml)
- [packages/experimental/creation-recommendations/README.md](packages/experimental/creation-recommendations/README.md)
- [packages/experimental/creation-recommendations/README.zh.md](packages/experimental/creation-recommendations/README.zh.md)
- [packages/experimental/creation-recommendations/skills/personalized-pages.md](packages/experimental/creation-recommendations/skills/personalized-pages.md)
- [packages/experimental/creation-recommendations/src/index.ts](packages/experimental/creation-recommendations/src/index.ts)
- [packages/experimental/creation-recommendations/src/skill.ts](packages/experimental/creation-recommendations/src/skill.ts)
- [packages/experimental/creation-recommendations/src/types.ts](packages/experimental/creation-recommendations/src/types.ts)
- [packages/experimental/creation-recommendations/tests/__snapshots__/creation.spec.ts.snap](packages/experimental/creation-recommendations/tests/__snapshots__/creation.spec.ts.snap)
- [packages/experimental/creation-recommendations/tests/creation.spec.ts](packages/experimental/creation-recommendations/tests/creation.spec.ts)
- [packages/experimental/forge-github/README.i18n.yaml](packages/experimental/forge-github/README.i18n.yaml)
- [packages/experimental/forge-github/README.md](packages/experimental/forge-github/README.md)
- [packages/experimental/forge-github/README.zh.md](packages/experimental/forge-github/README.zh.md)
- [packages/experimental/forge-github/src/graphql.ts](packages/experimental/forge-github/src/graphql.ts)
- [packages/experimental/forge-github/src/index.ts](packages/experimental/forge-github/src/index.ts)
- [packages/experimental/forge-github/src/provider.ts](packages/experimental/forge-github/src/provider.ts)
- [packages/experimental/forge-github/tests/fixtures.ts](packages/experimental/forge-github/tests/fixtures.ts)
- [packages/experimental/forge-github/tests/graphql.spec.ts](packages/experimental/forge-github/tests/graphql.spec.ts)
- [packages/experimental/forge-github/tests/plugin.spec.ts](packages/experimental/forge-github/tests/plugin.spec.ts)
- [packages/experimental/forge-github/tests/provider.spec.ts](packages/experimental/forge-github/tests/provider.spec.ts)
- [packages/experimental/forge-github/tests/review.spec.ts](packages/experimental/forge-github/tests/review.spec.ts)
- [packages/experimental/forge/README.i18n.yaml](packages/experimental/forge/README.i18n.yaml)
- [packages/experimental/forge/README.md](packages/experimental/forge/README.md)
- [packages/experimental/forge/README.zh.md](packages/experimental/forge/README.zh.md)
- [packages/experimental/forge/src/index.ts](packages/experimental/forge/src/index.ts)
- [packages/experimental/forge/src/types.ts](packages/experimental/forge/src/types.ts)
- [packages/experimental/forge/tests/registry.spec.ts](packages/experimental/forge/tests/registry.spec.ts)
- [packages/experimental/forge/tests/watch.spec.ts](packages/experimental/forge/tests/watch.spec.ts)
- [packages/experimental/plugin-recommendations/README.i18n.yaml](packages/experimental/plugin-recommendations/README.i18n.yaml)
- [packages/experimental/plugin-recommendations/README.md](packages/experimental/plugin-recommendations/README.md)
- [packages/experimental/plugin-recommendations/README.zh.md](packages/experimental/plugin-recommendations/README.zh.md)
- [packages/experimental/plugin-recommendations/src/index.ts](packages/experimental/plugin-recommendations/src/index.ts)
- [packages/experimental/plugin-recommendations/tests/__snapshots__/recommendations.spec.ts.snap](packages/experimental/plugin-recommendations/tests/__snapshots__/recommendations.spec.ts.snap)
- [packages/experimental/plugin-recommendations/tests/recommendations.spec.ts](packages/experimental/plugin-recommendations/tests/recommendations.spec.ts)
- [packages/experimental/webworker-packer/README.i18n.yaml](packages/experimental/webworker-packer/README.i18n.yaml)
- [packages/experimental/webworker-packer/README.md](packages/experimental/webworker-packer/README.md)
- [packages/experimental/webworker-packer/README.zh.md](packages/experimental/webworker-packer/README.zh.md)
- [packages/experimental/webworker-packer/src/pack.ts](packages/experimental/webworker-packer/src/pack.ts)
- [packages/experimental/webworker-packer/tests/exports.spec.ts](packages/experimental/webworker-packer/tests/exports.spec.ts)
- [packages/experimental/webworker-packer/tests/lazy-chunks.spec.ts](packages/experimental/webworker-packer/tests/lazy-chunks.spec.ts)
- [packages/experimental/webworker-runtime/README.i18n.yaml](packages/experimental/webworker-runtime/README.i18n.yaml)
- [packages/experimental/webworker-runtime/README.md](packages/experimental/webworker-runtime/README.md)
- [packages/experimental/webworker-runtime/README.zh.md](packages/experimental/webworker-runtime/README.zh.md)
- [packages/experimental/webworker-runtime/src/module-proxies.ts](packages/experimental/webworker-runtime/src/module-proxies.ts)
- [packages/experimental/webworker-runtime/src/module-system/module-loader.ts](packages/experimental/webworker-runtime/src/module-system/module-loader.ts)
- [packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/assert/strict.ts](packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/assert/strict.ts)
- [packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/module.ts](packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/module.ts)
- [packages/experimental/webworker-runtime/src/node/builtin_modules/mock/https.ts](packages/experimental/webworker-runtime/src/node/builtin_modules/mock/https.ts)
- [packages/experimental/webworker-runtime/src/node/builtins.ts](packages/experimental/webworker-runtime/src/node/builtins.ts)
- [packages/experimental/webworker-runtime/src/node/external_packages/got.ts](packages/experimental/webworker-runtime/src/node/external_packages/got.ts)
- [packages/experimental/webworker-runtime/src/node/external_packages/replaced-externals.ts](packages/experimental/webworker-runtime/src/node/external_packages/replaced-externals.ts)
- [packages/experimental/webworker-runtime/tests/node/assert-strict.spec.ts](packages/experimental/webworker-runtime/tests/node/assert-strict.spec.ts)
- [packages/experimental/webworker-runtime/tests/node/builtins-table.spec.ts](packages/experimental/webworker-runtime/tests/node/builtins-table.spec.ts)
- [packages/experimental/webworker-runtime/tests/node/node-stubs.spec.ts](packages/experimental/webworker-runtime/tests/node/node-stubs.spec.ts)
- [snapshots/web/creation-recommendations/session.v4.jsonl](snapshots/web/creation-recommendations/session.v4.jsonl)
- [snapshots/web/creation-recommendations/tool-schemas.expected.json](snapshots/web/creation-recommendations/tool-schemas.expected.json)
- [snapshots/web/plugin-recommendations/session.v4.jsonl](snapshots/web/plugin-recommendations/session.v4.jsonl)
- [snapshots/web/plugin-recommendations/system-prompt.expected.md](snapshots/web/plugin-recommendations/system-prompt.expected.md)
- [snapshots/web/plugin-recommendations/tool-schemas.expected.json](snapshots/web/plugin-recommendations/tool-schemas.expected.json)
- [snapshots/web/question-composer-recommended/session.v4.jsonl](snapshots/web/question-composer-recommended/session.v4.jsonl)
- [snapshots/web/question-composer-recommended/snapshot.yml](snapshots/web/question-composer-recommended/snapshot.yml)
- [snapshots/web/question-composer-recommended/ui.expected.md](snapshots/web/question-composer-recommended/ui.expected.md)

</details>



## Purpose and Scope

This page provides a technical overview of experimental packages located under `packages/experimental` in the DeepSeek Harness (`dsh`) monorepo. It covers:

- The **Agent Teams** system (`@deepseek-ai/dsh-experimental-agent-team` and `@deepseek-ai/dsh-experimental-tool-agent-team`), which enables a single coding session to act as a Lead managing a team of named teammates, with durable messaging and a shared persistent task board for collaboration [packages/experimental/agent-team/README.md:10-13]().
- The **WebWorker Runtime** (`@deepseek-ai/dsh-experimental-webworker-runtime`), a specialized harness runtime hosting the entire plugin tree inside a browser dedicated Web Worker, using a virtual filesystem (VFS), Node builtin shims, a CommonJS loader, and a postMessage-based HTTP tunnel for page communication [packages/experimental/webworker-runtime/README.md:10-33]().
- The **Forge Suite & Client UI Forge** (`@deepseek-ai/dsh-experimental-client-ui-forge`, `forge-bundle`, `forge-github`), providing GitHub-integrated change request tracking, Git worktree isolation for new sessions, and diff-view capabilities [packages/experimental/client-ui-forge/README.md:10-13]().
- The **Creation & Plugin Recommendations** (`@deepseek-ai/dsh-experimental-creation-recommendations`, `@deepseek-ai/dsh-experimental-plugin-recommendations`), providing personalized assistant suggestions and plugin recommendation tooling [snapshots/web/creation-recommendations/session.v4.jsonl:1-11]().
- The **Code Runtime Python** (`packages/experimental/code-runtime-python`), providing runtime facilities for executing Python code alongside the TypeScript harness [scripts/check-workspace-constraints.ts:162-165]().
- The **Cordis Inspector** (`packages/experimental/inspector`), a diagnostics tool for runtime introspection of the Cordis plugin framework [packages/experimental/inspector/tests/integration.host.spec.ts]().

Sources:
`packages/experimental/agent-team/README.md:10-13`
`packages/experimental/webworker-runtime/README.md:10-33`
`packages/experimental/client-ui-forge/README.md:10-13`
`snapshots/web/creation-recommendations/session.v4.jsonl:1-11`
`scripts/check-workspace-constraints.ts:162-165`

---

## 1. Agent Teams (`@deepseek-ai/dsh-experimental-agent-team` & `tool-agent-team`)

### Overview

The Agent Teams package implements a model where a single coding session acts as a **Lead** that can spawn named **teammates** (agents) which work collaboratively. This enables the transformation of a coding session into a small persistent team with durable message passing and task coordination. The system persists team member identities, messages, and task states durably in the append-only session log, ensuring recovery after crashes, reloads, or interruptions [packages/experimental/agent-team/README.md:10-13]().

This package does not include tools natively; related tooling resides in `dsh-experimental-tool-agent-team` to enable teammate creation, messaging, and task operations driven by model agents.

### Implementation Architecture & Source Map

| Module | Responsibilities |
|---|---|
| `src/index.ts` | Plugin entry point; defines configuration schema (`TeamService`), registers services, and manages recovery scheduling [packages/experimental/agent-team/README.zh.md:115]() |
| `src/roster.ts` | Manages Team identity model, member resolution (`TeamMemberSnapshot`), provisioning lifecycle, and container cleanup [packages/experimental/agent-team/README.zh.md:116]() |
| `src/task-board.ts` | Implements Compare-And-Set (CAS) operations for task mutations, revision tracking, Directed Acyclic Graph (DAG) dependency validation, and task tombstone retention [packages/experimental/agent-team/README.zh.md:117]() |
| `src/journal.ts` | Serializes Lead log transactions and provides commit notification APIs [packages/experimental/agent-team/README.zh.md:118]() |
| `src/projection.ts` | Implements a strict replay projection for the `agentTeam` session projection to decode and validate team events and provide a client state view [packages/experimental/agent-team/README.zh.md:119]() |

Sources:
`packages/experimental/agent-team/README.md:10-13`
`packages/experimental/agent-team/README.zh.md:115-119`

### Data Flow & Teammate Lifecycle

```mermaid
graph TD
  LeadAgent["Agent (Lead)"]
  RosterMgr["TeamService.spawnTeammate()"]
  SessionLog["Session Log (Lead SessionId)"]
  ChildAgent["Agent (Teammate)"]
  Mailbox["TeamMailbox"]
  TaskBoard["TeamTaskBoard"]

  LeadAgent -->|"spawnTeammate()"| RosterMgr
  RosterMgr -->|"append 'team/member' provisioning event"| SessionLog
  SessionLog -->|"start continuable child session"| ChildAgent
  LeadAgent -->|"sendMessage()"| Mailbox
  Mailbox -->|"append 'team/message/queued' event"| SessionLog
  Mailbox -->|"deliver via Agent.steer()"| ChildAgent
  LeadAgent -->|"create/update task"| TaskBoard
  TaskBoard -->|"append 'team/task' CAS events"| SessionLog
```

Sources:
`packages/experimental/agent-team/src/index.ts`
`packages/experimental/agent-team/src/task-board.ts`

### Natural Language Concepts to Code Entities (Agent Teams)

```mermaid
graph LR
  NL_TeamLead[""Lead Agent (Team Leader Concept)""]
  NL_Roster[""Named Teammates Roster""]
  NL_Mailbox[""Durable Cross-Agent Mailbox""]
  NL_TaskBoard[""Shared Task Board""]
  
  Code_AgentLoop["AgentLoop / Agent"]
  Code_TeamService["TeamService (packages/experimental/agent-team/src/index.ts)"]
  Code_Roster["Roster Management (packages/experimental/agent-team/src/roster.ts)"]
  Code_TaskBoard["TeamTaskBoard (packages/experimental/agent-team/src/task-board.ts)"]
  Code_SessionLog["Session Log Projection"]

  NL_TeamLead --> Code_AgentLoop
  NL_TeamLead --> Code_TeamService
  NL_Roster --> Code_Roster
  NL_TaskBoard --> Code_TaskBoard

  Code_Roster --> Code_SessionLog
  Code_TaskBoard --> Code_SessionLog
```

Sources:
`packages/experimental/agent-team/src/index.ts`
`packages/experimental/agent-team/src/roster.ts`
`packages/experimental/agent-team/src/task-board.ts`

---

## 2. Browser WebWorker Runtime (`@deepseek-ai/dsh-experimental-webworker-runtime`)

### Overview

This package hosts the entire harness plugin tree inside a dedicated **browser Web Worker**. It is designed for preview deployments and regression testing scenarios where no Node.js host environment is available. The worker inflates a packed Virtual FileSystem (VFS) image downloaded over the network, mounts it in memory, runs modules via a CommonJS wrapper loader, and serves the page backend via a postMessage tunnel speaking plain HTTP [packages/experimental/webworker-runtime/README.md:10-33]().

### Core Components

| Artifact | Role |
|---|---|
| **Assembly library (`lib/index.js`)** | Exposes `createWorkerHost` and `startWorkerHost` APIs. Mounts the base VFS image and ordered data overlays (`storage/`), installs the module loader (`module-system/`), and boots the plugin tree using the embedded `dsh-app-boot`. After booting, hands the HTTP-over-postMessage tunnel its serving seams. Manages `profileContext` for editable profiles under `home/profiles/preview/` supporting on-the-fly profile patch overlay and ConfigEditor integration [packages/experimental/webworker-runtime/README.md:30]() |
| **Worker bundle (`lib/worker.js`)** | Combines the assembly with Node compatibility layer. Includes a module proxy table (`module-proxies.ts`) that provides Node builtin modules (`node:*`) over the VFS, tunnel, and browser primitives or as structural stubs that explicitly fail unsupported calls with console errors. Supplies `node:module` with `createRequire().resolve()` and `.resolve.paths()` facilitating unmodified package manifest resolution [packages/experimental/webworker-runtime/README.md:31]() |
| **Shell subsystem (`src/shell/`)** | Implements a subprocess shim for `node:child_process`. Since browser workers cannot fork, `spawn()` launches a command inside a nested Web Worker running the same bundle but flagged as a shell worker. Supports `SIGKILL` termination and communicates with the parent worker over message passing to access the VFS [packages/experimental/webworker-runtime/README.md:32]() |
| **Page client connector (`lib/client.js`)** | Manages startup process in two independent stages: `chooseWorkerHostSource()` to select from configuration/fixture manifests or allow source selection UI; and `connectWorkerHost()` to establish the connection with the worker supplying base and ordered overlays [packages/experimental/webworker-runtime/README.md:33]() |

Sources:
`packages/experimental/webworker-runtime/README.md:30-33`

### Natural Language Concepts to Code Entities (WebWorker Runtime)

```mermaid
graph TD
  NL_BrowserHost[""Browser Web Worker Host""]
  NL_VFS[""Virtual Filesystem Image""]
  NL_NodeShims[""Node Builtin Shims""]
  NL_Shell[""Shell Process Web Worker""]
  NL_Tunnel[""postMessage HTTP Tunnel""]

  Code_WorkerHost["packages/experimental/webworker-runtime/src/worker-host.ts"]
  Code_ImagePacker["packages/experimental/webworker-packer"]
  Code_ModuleProxies["packages/experimental/webworker-runtime/src/module-proxies.ts"]
  Code_VirtualExec["packages/experimental/webworker-runtime/src/shell/process/virtual-executables.ts"]
  Code_Tunnel["packages/experimental/webworker-runtime/src/transport/tunnel.ts"]

  NL_BrowserHost --> Code_WorkerHost
  NL_VFS --> Code_ImagePacker
  NL_NodeShims --> Code_ModuleProxies
  NL_Shell --> Code_VirtualExec
  NL_Tunnel --> Code_Tunnel

  Code_WorkerHost --> Code_ModuleProxies
  Code_WorkerHost --> Code_Tunnel
  Code_ModuleProxies --> Code_VirtualExec
```

Sources:
`packages/experimental/webworker-runtime/README.md:30-33`
`packages/experimental/webworker-runtime/src/module-proxies.ts`
`packages/experimental/webworker-runtime/src/transport/tunnel.ts`

---

## 3. Forge Suite & Client UI Forge (`@deepseek-ai/dsh-experimental-client-ui-forge`)

### Overview

The client UI forge package (`@deepseek-ai/dsh-experimental-client-ui-forge`) provides interface panels for change requests created or pushed by a session, enabling git worktree isolation for new sessions and rich diff/review capabilities [packages/experimental/client-ui-forge/README.md:10-13](). It is integrated via the `forge-bundle` plugin, which composes the registry, GitHub provider, session bindings, and worktree service [packages/experimental/client-ui-forge/README.md:28]().

### Key UI and Host Services

- **Worktree Option & Lifecycle**: On the New Session screen, users can check "New worktree" to isolate session changes into a dedicated Git worktree under `.agents/worktrees/` [packages/experimental/client-ui-forge/README.md:32](). Archiving a session invokes the worktree service to reclaim clean, unreferenced worktrees while retaining branches [packages/experimental/client-ui-forge/README.md:33]().
- **Changes Tab & Diff Viewer (`ChangesTab.tsx`)**: Renders local changes or pull request diffs as unified or split diffs with collapsible unchanged lines (`DiffFile.tsx`) [packages/experimental/client-ui-forge/src/client/ChangesTab.tsx:1-11](). Features file trees (`FileTreePane.tsx`), lens filtering (`lens-filter.ts`), view annotations, and code host review threads (`ReviewThread.tsx`).
- **Toolbar & Fold Rules (`observeToolbarFold`)**: Adapts toolbar layout across breakpoints by folding secondary controls (such as test switches, line counts, and wrap toggles) into a "More" menu as the pane narrows [packages/experimental/client-ui-forge/src/client/ChangesTab.module.css:280-292]().

Sources:
`packages/experimental/client-ui-forge/README.md:10-33`
`packages/experimental/client-ui-forge/src/client/ChangesTab.tsx:1-11`
`packages/experimental/client-ui-forge/src/client/ChangesTab.module.css:280-292`

---

## 4. Creation & Plugin Recommendations (`@deepseek-ai/dsh-experimental-creation-recommendations`)

### Overview

The experimental creation and plugin recommendations packages analyze session context, user prompts, and workspace state to recommend personalized creation options or plugins. For instance, `creation-recommendations` monitors initial user messages and session configuration to inject contextual prompt suggestions or starter presets [snapshots/web/creation-recommendations/session.v4.jsonl:1-11]().

Sources:
`snapshots/web/creation-recommendations/session.v4.jsonl:1-11`

---

## 5. Code Runtime Python & Cordis Inspector

### Code Runtime Python (`packages/experimental/code-runtime-python`)
Provides experimental Python runtime execution facilities for running Python snippets and tools alongside the TypeScript harness [scripts/check-workspace-constraints.ts:162-165]().

### Cordis Inspector (`packages/experimental/inspector`)
An experimental runtime diagnostic tool based on the Cordis plugin framework. It provides detailed introspection and visualization of live plugin hierarchies, service bindings, session state projections, and agent event stream inspections [packages/experimental/inspector/tests/integration.host.spec.ts]().

Sources:
`scripts/check-workspace-constraints.ts:162-165`
`packages/experimental/inspector/tests/integration.host.spec.ts`

---

## Summary Table of Experimental Packages

| Package Name | Purpose | Key Implementation Location |
|---|---|---|
| `@deepseek-ai/dsh-experimental-agent-team` | Implements a durable multi-agent roster, mailbox, and task board for team collaboration | `packages/experimental/agent-team/src/index.ts` |
| `@deepseek-ai/dsh-experimental-tool-agent-team` | Tool definitions scoped for agent teams interactions | `packages/experimental/tool-agent-team/src/index.ts` |
| `@deepseek-ai/dsh-experimental-webworker-runtime` | Browser Web Worker harness runtime with VFS and Node builtin shim support | `packages/experimental/webworker-runtime/src/worker-host.ts` |
| `@deepseek-ai/dsh-experimental-client-ui-forge` | UI panels for change requests, git worktrees, and diff views | `packages/experimental/client-ui-forge/src/client/ChangesTab.tsx` |
| `@deepseek-ai/dsh-experimental-creation-recommendations` | Session creation recommendations and contextual assistant suggestions | `packages/experimental/creation-recommendations/src/index.ts` |
| `@deepseek-ai/dsh-experimental-plugin-recommendations` | Plugin recommendation engine | `packages/experimental/plugin-recommendations/src/index.ts` |
| `@deepseek-ai/dsh-experimental-code-runtime-python` | Python runtime execution facilities | `packages/experimental/code-runtime-python/py/` |
| `@deepseek-ai/dsh-experimental-inspector` | Cordis plugin tree runtime diagnostics and introspection | `packages/experimental/inspector/` |

Sources:
`packages/experimental/agent-team/src/index.ts`
`packages/experimental/tool-agent-team/src/index.ts`
`packages/experimental/webworker-runtime/src/worker-host.ts`
`packages/experimental/client-ui-forge/src/client/ChangesTab.tsx`
`packages/experimental/creation-recommendations/src/index.ts`
`packages/experimental/plugin-recommendations/src/index.ts`
`scripts/check-workspace-constraints.ts:162-165`
`packages/experimental/inspector/tests/integration.host.spec.ts`

---

# Page: LiveShare: Session Sharing & Tunnel Protocol

# LiveShare: Session Sharing & Tunnel Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/gateway/README.i18n.yaml](packages/api/gateway/README.i18n.yaml)
- [packages/api/gateway/README.md](packages/api/gateway/README.md)
- [packages/api/gateway/README.zh.md](packages/api/gateway/README.zh.md)
- [packages/api/gateway/src/client/index.ts](packages/api/gateway/src/client/index.ts)
- [packages/api/gateway/src/client/stream-client.ts](packages/api/gateway/src/client/stream-client.ts)
- [packages/api/gateway/src/index.ts](packages/api/gateway/src/index.ts)
- [packages/api/gateway/src/stream-server.ts](packages/api/gateway/src/stream-server.ts)
- [packages/api/gateway/src/types.ts](packages/api/gateway/src/types.ts)
- [packages/api/gateway/tests/gateway-stream.host.spec.ts](packages/api/gateway/tests/gateway-stream.host.spec.ts)
- [packages/api/gateway/tests/gateway.client.spec.ts](packages/api/gateway/tests/gateway.client.spec.ts)
- [packages/api/gateway/tests/gateway.host.spec.ts](packages/api/gateway/tests/gateway.host.spec.ts)
- [packages/api/gateway/tests/stream-server.host.spec.ts](packages/api/gateway/tests/stream-server.host.spec.ts)
- [packages/boot/hmr/tests/modules.spec.ts](packages/boot/hmr/tests/modules.spec.ts)
- [packages/client/connection/src/client/api.ts](packages/client/connection/src/client/api.ts)
- [packages/client/connection/src/client/connection.ts](packages/client/connection/src/client/connection.ts)
- [packages/client/connection/src/client/index.ts](packages/client/connection/src/client/index.ts)
- [packages/client/connection/tests/client-apply.client.spec.ts](packages/client/connection/tests/client-apply.client.spec.ts)
- [packages/client/connection/tests/connection.client.spec.ts](packages/client/connection/tests/connection.client.spec.ts)
- [packages/client/ui-sidebar-documentpreview/tests/document-preview-license-bundle.client.spec.ts](packages/client/ui-sidebar-documentpreview/tests/document-preview-license-bundle.client.spec.ts)
- [packages/client/ui-sidebar-terminal/tests/bundle-split.client.spec.ts](packages/client/ui-sidebar-terminal/tests/bundle-split.client.spec.ts)
- [packages/experimental/webworker-packer/README.i18n.yaml](packages/experimental/webworker-packer/README.i18n.yaml)
- [packages/experimental/webworker-packer/README.md](packages/experimental/webworker-packer/README.md)
- [packages/experimental/webworker-packer/README.zh.md](packages/experimental/webworker-packer/README.zh.md)
- [packages/experimental/webworker-packer/src/pack.ts](packages/experimental/webworker-packer/src/pack.ts)
- [packages/experimental/webworker-packer/tests/exports.spec.ts](packages/experimental/webworker-packer/tests/exports.spec.ts)
- [packages/experimental/webworker-packer/tests/lazy-chunks.spec.ts](packages/experimental/webworker-packer/tests/lazy-chunks.spec.ts)
- [packages/experimental/webworker-runtime/README.i18n.yaml](packages/experimental/webworker-runtime/README.i18n.yaml)
- [packages/experimental/webworker-runtime/README.md](packages/experimental/webworker-runtime/README.md)
- [packages/experimental/webworker-runtime/README.zh.md](packages/experimental/webworker-runtime/README.zh.md)
- [packages/experimental/webworker-runtime/src/module-proxies.ts](packages/experimental/webworker-runtime/src/module-proxies.ts)
- [packages/experimental/webworker-runtime/src/module-system/module-loader.ts](packages/experimental/webworker-runtime/src/module-system/module-loader.ts)
- [packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/assert/strict.ts](packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/assert/strict.ts)
- [packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/module.ts](packages/experimental/webworker-runtime/src/node/builtin_modules/implemented/module.ts)
- [packages/experimental/webworker-runtime/src/node/builtin_modules/mock/https.ts](packages/experimental/webworker-runtime/src/node/builtin_modules/mock/https.ts)
- [packages/experimental/webworker-runtime/src/node/builtins.ts](packages/experimental/webworker-runtime/src/node/builtins.ts)
- [packages/experimental/webworker-runtime/src/node/external_packages/got.ts](packages/experimental/webworker-runtime/src/node/external_packages/got.ts)
- [packages/experimental/webworker-runtime/src/node/external_packages/replaced-externals.ts](packages/experimental/webworker-runtime/src/node/external_packages/replaced-externals.ts)
- [packages/experimental/webworker-runtime/tests/node/assert-strict.spec.ts](packages/experimental/webworker-runtime/tests/node/assert-strict.spec.ts)
- [packages/experimental/webworker-runtime/tests/node/builtins-table.spec.ts](packages/experimental/webworker-runtime/tests/node/builtins-table.spec.ts)
- [packages/experimental/webworker-runtime/tests/node/node-stubs.spec.ts](packages/experimental/webworker-runtime/tests/node/node-stubs.spec.ts)

</details>



## Purpose and Scope

The `dsh-experimental-liveshare-protocol` package (`packages/experimental/liveshare-protocol/`) implements the underlying wire and IPC frame protocols, identity contracts, and browser-side carriers required to securely expose a running DeepSeek Harness session to remote viewers. It establishes a strict boundary between the owner host instance, its gateway worker process, the central Relay server, and the browser viewer client. 

This page details the implementation of the tunnel protocol, gateway frame codecs, IPC correlation tokens (`TunnelRequestToken` and `TunnelRegistrationToken`), viewer carrier injection (`installViewerCarrier`), and access control modes (`view` vs. `write`, `open` vs. `selected`) that dictate whether shared sessions are exposed read-only or interactively.

Sources: [packages/experimental/liveshare-protocol/package.json:1-37](), [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:1-168](), [packages/experimental/liveshare-protocol/src/viewer-carrier.ts:1-43]()

---

## 1. System Architecture & Component Mapping

LiveShare decouples the owner's core execution environment from external traffic by interposing a Relay server and a dedicated gateway worker. The architecture coordinates across four primary execution domains: the **Owner Host Plugin** running inside the main DSH Node process (`OwnerHostPlugin`), the **Gateway Worker** handling isolated socket forwarding (`TunnelWorker`), the **Relay Server** orchestrating discovery and TLS termination (`RelayServer`), and the **Viewer Browser** executing the injected carrier script (`installViewerCarrier`).

```mermaid
graph TD
  subgraph OwnerProcess ["Owner Host Process (Node.js)"]
    HostPlugin["OwnerHostPlugin"]
    WorkerProc["TunnelWorker Process"]
  end

  subgraph RelayServer ["Relay / Gateway Router"]
    Relay["RelayServer"]
  end

  subgraph ViewerClient ["Viewer Browser (Client)"]
    Carrier["installViewerCarrier()"]
    ViewerApp["WorkspaceRuntime / SessionRuntime"]
  end

  HostPlugin -->|"add-share / remove-share"| WorkerProc
  WorkerProc -->|"WebSocket (TunnelShareSpec)"| Relay
  ViewerApp -->|"fetch POST /__share/rpc"| Carrier
  Carrier -->|"JSON Wire Frames"| Relay
  Relay -->|"ShareRpcFrame"| WorkerProc
```
*Figure 1.1: Code-entity mapping of the LiveShare transport topology linking `OwnerHostPlugin`, `TunnelWorker`, `RelayServer`, and `installViewerCarrier`.*

Sources: [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:54-97](), [packages/experimental/liveshare-protocol/src/viewer-carrier.ts:20-104]()

---

## 2. Tunnel Frame Protocol & IPC Architecture

Communication between the main DSH owner host and its gateway worker utilizes structured IPC commands and events. To prevent resource leakage and maintain secure request lineage across process restarts, two distinct token types are enforced via brand branding [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:7-11]().

### IPC Tokens and Correlators

1. **`TunnelRegistrationToken` (`Branded<'TunnelRegistrationToken'>`)**: A supervisor-issued UUID-v4 assigned to a logical share addition. It is retained across worker restarts and invalidated only upon explicit removal. It never traverses the Relay wire [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:10]().
2. **`TunnelRequestToken` (`Branded<'TunnelRequestToken'>`)**: A worker-issued identifier for a single request, never reused across sockets or worker processes [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:7-8]().

### Tunnel Commands and Events

The host commands the worker via `TunnelWorkerCommand`, which include adding shares, removing shares, or responding to RPC calls:

```ts
export type TunnelWorkerCommand =
  | { readonly type: 'add-share'; readonly registrationToken: TunnelRegistrationToken; readonly share: TunnelShareSpec }
  | { readonly type: 'remove-share'; readonly shareId: string }
  | {
    readonly type: 'share-rpc-response'
    readonly registrationToken: TunnelRegistrationToken
    readonly token: TunnelRequestToken
    readonly id: number
    readonly shareId: string
    readonly status: number
    readonly body?: unknown
  }
  | { readonly type: 'shutdown' }
```
[packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:100-113]()

Conversely, worker events (`TunnelWorkerEvent`) report readiness, incoming RPC requests, cancellations, and connection health back to the host [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:121-144]().

```mermaid
sequenceDiagram
  participant Host as OwnerHostPlugin
  participant Worker as TunnelWorker
  participant Relay as RelayServer
  participant Viewer as installViewerCarrier

  Host->>Worker: TunnelWorkerCommand (add-share, registrationToken)
  Worker->>Relay: WebSocket Connection & TunnelShareSpec
  Viewer->>Relay: POST /__share/rpc (ShareRpcFrame)
  Relay->>Worker: share-rpc (body + verified ShareRpcActor)
  Worker->>Host: TunnelWorkerEvent (share-rpc-request)
  Host->>Worker: TunnelWorkerCommand (share-rpc-response)
  Worker->>Relay: Gateway RPC Response
  Relay->>Viewer: JSON HTTP Response
```
*Figure 2.1: Sequence diagram of IPC and Relay frame routing between `OwnerHostPlugin`, `TunnelWorker`, `RelayServer`, and `installViewerCarrier`.*

Sources: [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:7-144](), [packages/experimental/liveshare-protocol/tests/ipc-token.spec.ts:1-78]()

---

## 3. Gateway Wire Protocol & Share Specifications

When a session is shared, the owner publishes a `TunnelShareSpec` containing authorization parameters, tenant information, and access limits.

```ts
export interface TunnelShareSpec extends SharePermissions {
  readonly connection?: ShareConnection
  readonly shareId: string
  readonly sessionId: string
  readonly sessionTitle: string
  readonly accessMode: 'open' | 'selected'
  readonly relay: string
  readonly gatewayToken: string
  readonly ownerProviderId?: string
  readonly ownerTenantId?: string
  readonly ownerDisplayName: string
  readonly dshVersion?: string
  readonly ownerInstanceId?: string
  readonly allowsFork?: boolean
  readonly sessionMode?: 'view' | 'write'
  readonly ownerCredential?: string
  readonly allowedSubjectIds: readonly string[]
  readonly expiresAt?: string
}
```
[packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:55-97]()

### Versioning and Compatibility
The wire protocol operates under `LIVESHARE_PROTOCOL_VERSION = 1` [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:14](). Optional peer capabilities are explicitly declared via `LIVESHARE_CAPABILITIES` to avoid unbounded release-matching shims:

```ts
export const LIVESHARE_CAPABILITIES = [
  'session-mode',
  'fork',
  'acl-subjects',
  'expiry',
  'owner-credential',
  'scoped-rpc-response',
  'unsupported-frame-refusal',
  'share-access-state',
  'actor-credential',
  'direct-connection',
] as const
```
[packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:23-34]()

Sources: [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:14-97](), [packages/experimental/liveshare-protocol/tests/frames/v1/host-to-worker--add-share.json:1-30]()

---

## 4. Viewer Carrier & Browser Transport

The browser viewer runs an injected script managed by `installViewerCarrier` [packages/experimental/liveshare-protocol/src/viewer-carrier.ts:20-43](). It hooks `globalThis.__DSH_TRANSPORT__` to translate client-side RPC calls and streaming queries into Relay POST requests.

```ts
export function installViewerCarrier(options: ViewerCarrierOptions): void {
  // ... installs window.__DSH_LIVESHARE_VIEWER__ and window.__DSH_TRANSPORT__
}
```
[packages/experimental/liveshare-protocol/src/viewer-carrier.ts:40-43]()

### Stream Numbering and Error Classification
* **Stream Windows**: Each viewer page initializes its stream ID counter from a pseudo-random cryptographic draw (`crypto.getRandomValues`) within a non-overlapping window, preventing stream collisions when multiple viewers inspect the same share [packages/experimental/liveshare-protocol/src/viewer-carrier.ts:56]() (see also [packages/experimental/liveshare-protocol/tests/viewer-carrier.client.spec.ts:129-158]()).
* **Failure Classification**: The carrier categorizes network responses into *carrier loss* (retryable HTTP codes `408, 429, 502, 503, 504` or codes like `stream-not-found`) versus *terminal refusals* (such as `liveshare/read-refused` or `remote-access/denied`), which surface immediately to the user without infinite reconnection loops [packages/experimental/liveshare-protocol/src/viewer-carrier.ts:44-84]().

Sources: [packages/experimental/liveshare-protocol/src/viewer-carrier.ts:1-138](), [packages/experimental/liveshare-protocol/tests/viewer-carrier.client.spec.ts:1-127]()

---

## 5. Share Access Modes & Session Exposure

Shared sessions can be exposed under different privilege tiers governed by `SharePermissions` [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:40-52]():

```ts
export interface SharePermissions {
  readonly accessMode: 'open' | 'selected'
  readonly allowedSubjectIds: readonly string[]
  readonly sessionMode?: 'view' | 'write'
  readonly allowsFork?: boolean
  readonly expiresAt?: string
}
```
[packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:46-52]()

### Access Tier Semantics
1. **`sessionMode` ('view' vs. 'write')**:
   * **`view`**: Reads the shared session and drives execution state inside the granted workspace without modifying backing files on disk [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:86-87]().
   * **`write`**: Grants permission to modify files and execute tools within the shared workspace container [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:87]().
2. **`accessMode` ('open' vs. 'selected')**:
   * **`open`**: Permits any authenticated subject through the Relay to access the session.
   * **`selected`**: Restricts access strictly to subject IDs listed in `allowedSubjectIds` [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:47-48]().
3. **Forking Control (`allowsFork`)**:
   * An independent boolean flag determining whether an admitted viewer is permitted to branch the shared session lineage into their own isolated workspace, regardless of whether the primary session tier is `view` or `write` [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:78-81]().

Sources: [packages/experimental/liveshare-protocol/src/tunnel-protocol.ts:40-97](), [packages/experimental/liveshare-protocol/tests/share-access-state.spec.ts:1-24]()

---

# Page: Computer Use (CUA): Desktop Automation

# Computer Use (CUA): Desktop Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-11-09-computer-use-mcp-server.i18n.yaml](.agents/notes/implemented/architecture/2026-11-09-computer-use-mcp-server.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-11-09-computer-use-mcp-server.md](.agents/notes/implemented/architecture/2026-11-09-computer-use-mcp-server.md)
- [.agents/notes/implemented/architecture/2026-11-09-computer-use-mcp-server.zh.md](.agents/notes/implemented/architecture/2026-11-09-computer-use-mcp-server.zh.md)
- [.agents/notes/implemented/architecture/2026-11-09-cua-program-tool.i18n.yaml](.agents/notes/implemented/architecture/2026-11-09-cua-program-tool.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-11-09-cua-program-tool.md](.agents/notes/implemented/architecture/2026-11-09-cua-program-tool.md)
- [.agents/notes/implemented/architecture/2026-11-09-cua-program-tool.zh.md](.agents/notes/implemented/architecture/2026-11-09-cua-program-tool.zh.md)
- [apps/cli/tests/profiles/cua-mcp/cua-mcp.expected.e2e.ts](apps/cli/tests/profiles/cua-mcp/cua-mcp.expected.e2e.ts)
- [apps/cli/tests/profiles/cua-mcp/expected/tools.json](apps/cli/tests/profiles/cua-mcp/expected/tools.json)
- [apps/web/tests/cot-translation-paid.e2e.ts](apps/web/tests/cot-translation-paid.e2e.ts)
- [apps/web/tests/cot-translation.e2e.ts](apps/web/tests/cot-translation.e2e.ts)
- [apps/web/tests/cua-optin.e2e.ts](apps/web/tests/cua-optin.e2e.ts)
- [apps/web/tests/cua-permissions.e2e.ts](apps/web/tests/cua-permissions.e2e.ts)
- [apps/web/tests/expected/cot-translation-paid/paid-choices.expected.md](apps/web/tests/expected/cot-translation-paid/paid-choices.expected.md)
- [apps/web/tests/expected/cot-translation/preferences.expected.md](apps/web/tests/expected/cot-translation/preferences.expected.md)
- [apps/web/tests/expected/cua-permissions/enabling.expected.md](apps/web/tests/expected/cua-permissions/enabling.expected.md)
- [apps/web/tests/expected/cua-permissions/missing.expected.md](apps/web/tests/expected/cua-permissions/missing.expected.md)
- [apps/web/tests/expected/plugin-install-cancel/highlight.expected.md](apps/web/tests/expected/plugin-install-cancel/highlight.expected.md)
- [apps/web/tests/expected/plugin-manager/exports-en.expected.md](apps/web/tests/expected/plugin-manager/exports-en.expected.md)
- [apps/web/tests/expected/plugin-manager/exports.expected.md](apps/web/tests/expected/plugin-manager/exports.expected.md)
- [apps/web/tests/expected/plugin-manager/missing-bundle.expected.md](apps/web/tests/expected/plugin-manager/missing-bundle.expected.md)
- [apps/web/tests/expected/plugin-manager/preview.expected.md](apps/web/tests/expected/plugin-manager/preview.expected.md)
- [apps/web/tests/expected/shared-inspector/metadata-en.expected.md](apps/web/tests/expected/shared-inspector/metadata-en.expected.md)
- [apps/web/tests/expected/shared-inspector/metadata-zh.expected.md](apps/web/tests/expected/shared-inspector/metadata-zh.expected.md)
- [apps/web/tests/shared-inspector.e2e.ts](apps/web/tests/shared-inspector.e2e.ts)
- [docs/upgrade-guide/v0.2.2-rc.2/cua-partial-observations/guide.i18n.yaml](docs/upgrade-guide/v0.2.2-rc.2/cua-partial-observations/guide.i18n.yaml)
- [docs/upgrade-guide/v0.2.2-rc.2/cua-partial-observations/guide.md](docs/upgrade-guide/v0.2.2-rc.2/cua-partial-observations/guide.md)
- [docs/upgrade-guide/v0.2.2-rc.2/cua-partial-observations/guide.zh.md](docs/upgrade-guide/v0.2.2-rc.2/cua-partial-observations/guide.zh.md)
- [packages/client/ui-plugin-manager/src/client/index.ts](packages/client/ui-plugin-manager/src/client/index.ts)
- [packages/client/ui-plugin-manager/src/client/slot-contract.ts](packages/client/ui-plugin-manager/src/client/slot-contract.ts)
- [packages/client/ui-plugin-manager/tests/browser-plugin.client.spec.tsx](packages/client/ui-plugin-manager/tests/browser-plugin.client.spec.tsx)
- [packages/experimental/cua-bundle/README.i18n.yaml](packages/experimental/cua-bundle/README.i18n.yaml)
- [packages/experimental/cua-bundle/README.md](packages/experimental/cua-bundle/README.md)
- [packages/experimental/cua-bundle/README.zh.md](packages/experimental/cua-bundle/README.zh.md)
- [packages/experimental/cua-bundle/cordis.patch.yml](packages/experimental/cua-bundle/cordis.patch.yml)
- [packages/experimental/cua-bundle/docs/DETAIL.md](packages/experimental/cua-bundle/docs/DETAIL.md)
- [packages/experimental/cua-bundle/docs/DETAIL.zh.md](packages/experimental/cua-bundle/docs/DETAIL.zh.md)
- [packages/experimental/cua-bundle/docs/preview.svg](packages/experimental/cua-bundle/docs/preview.svg)
- [packages/experimental/cua-bundle/docs/preview.zh.svg](packages/experimental/cua-bundle/docs/preview.zh.svg)
- [packages/experimental/cua-bundle/icon.svg](packages/experimental/cua-bundle/icon.svg)
- [packages/experimental/cua-bundle/locale/en.json](packages/experimental/cua-bundle/locale/en.json)
- [packages/experimental/cua-bundle/locale/zh.json](packages/experimental/cua-bundle/locale/zh.json)
- [packages/experimental/cua-bundle/package.json](packages/experimental/cua-bundle/package.json)
- [packages/experimental/cua-bundle/src/index.ts](packages/experimental/cua-bundle/src/index.ts)
- [packages/experimental/cua-bundle/tsconfig.json](packages/experimental/cua-bundle/tsconfig.json)
- [packages/experimental/cua-macos/README.i18n.yaml](packages/experimental/cua-macos/README.i18n.yaml)
- [packages/experimental/cua-macos/README.md](packages/experimental/cua-macos/README.md)
- [packages/experimental/cua-macos/README.zh.md](packages/experimental/cua-macos/README.zh.md)
- [packages/experimental/cua-macos/native/README.i18n.yaml](packages/experimental/cua-macos/native/README.i18n.yaml)
- [packages/experimental/cua-macos/native/README.md](packages/experimental/cua-macos/native/README.md)
- [packages/experimental/cua-macos/native/README.zh.md](packages/experimental/cua-macos/native/README.zh.md)
- [packages/experimental/cua-macos/native/Sources/CuaNative/AXAccess.swift](packages/experimental/cua-macos/native/Sources/CuaNative/AXAccess.swift)
- [packages/experimental/cua-macos/native/Sources/CuaNative/AXObservedChildren.swift](packages/experimental/cua-macos/native/Sources/CuaNative/AXObservedChildren.swift)
- [packages/experimental/cua-macos/native/Sources/CuaNative/AXWorker.swift](packages/experimental/cua-macos/native/Sources/CuaNative/AXWorker.swift)
- [packages/experimental/cua-macos/native/Sources/CuaNative/NativeProtocol.generated.swift](packages/experimental/cua-macos/native/Sources/CuaNative/NativeProtocol.generated.swift)
- [packages/experimental/cua-macos/native/protocol.schema.json](packages/experimental/cua-macos/native/protocol.schema.json)
- [packages/experimental/cua-macos/native/tests/ChildProjectionFixture.swift](packages/experimental/cua-macos/native/tests/ChildProjectionFixture.swift)
- [packages/experimental/cua-macos/native/tests/swift/AXObservedChildrenTests.swift](packages/experimental/cua-macos/native/tests/swift/AXObservedChildrenTests.swift)
- [packages/experimental/cua-macos/native/tests/swift/AXRootDiscoveryTests.swift](packages/experimental/cua-macos/native/tests/swift/AXRootDiscoveryTests.swift)
- [packages/experimental/cua-macos/native/tests/swift/ClipboardPasteTests.swift](packages/experimental/cua-macos/native/tests/swift/ClipboardPasteTests.swift)
- [packages/experimental/cua-macos/native/tests/swift/WindowCaptureTests.swift](packages/experimental/cua-macos/native/tests/swift/WindowCaptureTests.swift)
- [packages/experimental/cua-macos/native/tests/test_ax_projection.py](packages/experimental/cua-macos/native/tests/test_ax_projection.py)
- [packages/experimental/cua-macos/src/guidance.ts](packages/experimental/cua-macos/src/guidance.ts)
- [packages/experimental/cua-macos/tests/guidance.spec.ts](packages/experimental/cua-macos/tests/guidance.spec.ts)
- [packages/experimental/cua-macos/tests/loader-composition.spec.ts](packages/experimental/cua-macos/tests/loader-composition.spec.ts)
- [packages/experimental/cua-macos/tests/persistent-bridge.built.e2e.ts](packages/experimental/cua-macos/tests/persistent-bridge.built.e2e.ts)
- [packages/experimental/cua-macos/tests/provider-lifecycle.spec.ts](packages/experimental/cua-macos/tests/provider-lifecycle.spec.ts)
- [packages/experimental/cua-mcp/README.i18n.yaml](packages/experimental/cua-mcp/README.i18n.yaml)
- [packages/experimental/cua-mcp/README.md](packages/experimental/cua-mcp/README.md)
- [packages/experimental/cua-mcp/README.zh.md](packages/experimental/cua-mcp/README.zh.md)
- [packages/experimental/cua-mcp/cordis.patch.yml](packages/experimental/cua-mcp/cordis.patch.yml)
- [packages/experimental/cua-mcp/package.json](packages/experimental/cua-mcp/package.json)
- [packages/experimental/cua-mcp/src/server.ts](packages/experimental/cua-mcp/src/server.ts)
- [packages/experimental/cua-mcp/tests/bundle.spec.ts](packages/experimental/cua-mcp/tests/bundle.spec.ts)
- [packages/experimental/cua-mcp/tests/composition.spec.ts](packages/experimental/cua-mcp/tests/composition.spec.ts)
- [packages/experimental/cua-mcp/tests/server.spec.ts](packages/experimental/cua-mcp/tests/server.spec.ts)
- [packages/experimental/cua-mcp/tests/startup.spec.ts](packages/experimental/cua-mcp/tests/startup.spec.ts)
- [packages/experimental/cua-windows/README.i18n.yaml](packages/experimental/cua-windows/README.i18n.yaml)
- [packages/experimental/cua-windows/README.md](packages/experimental/cua-windows/README.md)
- [packages/experimental/cua-windows/README.zh.md](packages/experimental/cua-windows/README.zh.md)
- [packages/experimental/cua-windows/native/cua-windows.slnx](packages/experimental/cua-windows/native/cua-windows.slnx)
- [packages/experimental/cua-windows/native/entry/Accessibility.cs](packages/experimental/cua-windows/native/entry/Accessibility.cs)
- [packages/experimental/cua-windows/native/entry/AccessibilityActions.cs](packages/experimental/cua-windows/native/entry/AccessibilityActions.cs)
- [packages/experimental/cua-windows/native/entry/Applications.cs](packages/experimental/cua-windows/native/entry/Applications.cs)
- [packages/experimental/cua-windows/native/entry/ClipboardPaste.cs](packages/experimental/cua-windows/native/entry/ClipboardPaste.cs)
- [packages/experimental/cua-windows/native/entry/DesktopExecutor.cs](packages/experimental/cua-windows/native/entry/DesktopExecutor.cs)
- [packages/experimental/cua-windows/native/entry/DesktopWindows.cs](packages/experimental/cua-windows/native/entry/DesktopWindows.cs)
- [packages/experimental/cua-windows/native/entry/Dispatchers.cs](packages/experimental/cua-windows/native/entry/Dispatchers.cs)
- [packages/experimental/cua-windows/native/entry/Input.cs](packages/experimental/cua-windows/native/entry/Input.cs)
- [packages/experimental/cua-windows/native/entry/PatternActions.cs](packages/experimental/cua-windows/native/entry/PatternActions.cs)
- [packages/experimental/cua-windows/native/entry/ShellBroker.cs](packages/experimental/cua-windows/native/entry/ShellBroker.cs)
- [packages/experimental/cua-windows/native/entry/Win32.cs](packages/experimental/cua-windows/native/entry/Win32.cs)
- [packages/experimental/cua-windows/native/entry/WindowCapture.cs](packages/experimental/cua-windows/native/entry/WindowCapture.cs)
- [packages/experimental/cua-windows/native/entry/Windows.cs](packages/experimental/cua-windows/native/entry/Windows.cs)
- [packages/experimental/cua-windows/native/protocol.schema.json](packages/experimental/cua-windows/native/protocol.schema.json)
- [packages/experimental/cua-windows/native/protocol/AccessibilityText.cs](packages/experimental/cua-windows/native/protocol/AccessibilityText.cs)
- [packages/experimental/cua-windows/native/protocol/KeyChord.cs](packages/experimental/cua-windows/native/protocol/KeyChord.cs)
- [packages/experimental/cua-windows/native/tests/Program.cs](packages/experimental/cua-windows/native/tests/Program.cs)
- [packages/experimental/cua-windows/src/guidance.ts](packages/experimental/cua-windows/src/guidance.ts)
- [packages/experimental/cua-windows/src/index.ts](packages/experimental/cua-windows/src/index.ts)
- [packages/experimental/cua-windows/src/native-build.ts](packages/experimental/cua-windows/src/native-build.ts)
- [packages/experimental/cua-windows/src/native-runtime.ts](packages/experimental/cua-windows/src/native-runtime.ts)
- [packages/experimental/cua-windows/tests/desktop-runtime.spec.ts](packages/experimental/cua-windows/tests/desktop-runtime.spec.ts)
- [packages/experimental/cua-windows/tests/desktop-tool.spec.ts](packages/experimental/cua-windows/tests/desktop-tool.spec.ts)
- [packages/experimental/cua-windows/tests/native-build.spec.ts](packages/experimental/cua-windows/tests/native-build.spec.ts)
- [packages/experimental/cua-windows/tests/native-runtime.spec.ts](packages/experimental/cua-windows/tests/native-runtime.spec.ts)
- [packages/experimental/cua-windows/tests/protocol.spec.ts](packages/experimental/cua-windows/tests/protocol.spec.ts)
- [packages/experimental/cua-windows/tests/provider-lifecycle.spec.ts](packages/experimental/cua-windows/tests/provider-lifecycle.spec.ts)
- [packages/experimental/cua/README.i18n.yaml](packages/experimental/cua/README.i18n.yaml)
- [packages/experimental/cua/README.md](packages/experimental/cua/README.md)
- [packages/experimental/cua/README.zh.md](packages/experimental/cua/README.zh.md)
- [packages/experimental/cua/src/access-types.ts](packages/experimental/cua/src/access-types.ts)
- [packages/experimental/cua/src/access.ts](packages/experimental/cua/src/access.ts)
- [packages/experimental/cua/src/api.ts](packages/experimental/cua/src/api.ts)
- [packages/experimental/cua/src/client/PermissionPanel.module.css](packages/experimental/cua/src/client/PermissionPanel.module.css)
- [packages/experimental/cua/src/client/PermissionPanel.tsx](packages/experimental/cua/src/client/PermissionPanel.tsx)
- [packages/experimental/cua/src/client/controller.ts](packages/experimental/cua/src/client/controller.ts)
- [packages/experimental/cua/src/client/locales.ts](packages/experimental/cua/src/client/locales.ts)
- [packages/experimental/cua/src/config.ts](packages/experimental/cua/src/config.ts)
- [packages/experimental/cua/src/guidance.ts](packages/experimental/cua/src/guidance.ts)
- [packages/experimental/cua/src/index.ts](packages/experimental/cua/src/index.ts)
- [packages/experimental/cua/src/native-build.ts](packages/experimental/cua/src/native-build.ts)
- [packages/experimental/cua/src/native-observation.ts](packages/experimental/cua/src/native-observation.ts)
- [packages/experimental/cua/src/protocol.ts](packages/experimental/cua/src/protocol.ts)
- [packages/experimental/cua/src/tool-registration.ts](packages/experimental/cua/src/tool-registration.ts)
- [packages/experimental/cua/src/types.ts](packages/experimental/cua/src/types.ts)
- [packages/experimental/cua/tests/access.spec.ts](packages/experimental/cua/tests/access.spec.ts)
- [packages/experimental/cua/tests/agent-scopes.spec.ts](packages/experimental/cua/tests/agent-scopes.spec.ts)
- [packages/experimental/cua/tests/api.spec.ts](packages/experimental/cua/tests/api.spec.ts)
- [packages/experimental/cua/tests/controller.client.spec.ts](packages/experimental/cua/tests/controller.client.spec.ts)
- [packages/experimental/cua/tests/export-types.spec.ts](packages/experimental/cua/tests/export-types.spec.ts)
- [packages/experimental/cua/tests/mount.client.spec.ts](packages/experimental/cua/tests/mount.client.spec.ts)
- [packages/experimental/cua/tests/native-build.spec.ts](packages/experimental/cua/tests/native-build.spec.ts)
- [packages/experimental/cua/tests/native-schema.spec.ts](packages/experimental/cua/tests/native-schema.spec.ts)
- [packages/experimental/cua/tests/panel.client.spec.tsx](packages/experimental/cua/tests/panel.client.spec.tsx)
- [packages/experimental/cua/tests/protocol.spec.ts](packages/experimental/cua/tests/protocol.spec.ts)
- [snapshots/session/cua-native/replay.override.json](snapshots/session/cua-native/replay.override.json)
- [snapshots/session/cua-native/session.v4.jsonl](snapshots/session/cua-native/session.v4.jsonl)
- [snapshots/session/cua-native/system-prompt.expected.md](snapshots/session/cua-native/system-prompt.expected.md)
- [snapshots/session/cua-native/tool-schemas.expected.json](snapshots/session/cua-native/tool-schemas.expected.json)
- [snapshots/session/cua-native/workspace/native-helper.mjs](snapshots/session/cua-native/workspace/native-helper.mjs)
- [snapshots/session/cua-ptc/consent-fixture.mjs](snapshots/session/cua-ptc/consent-fixture.mjs)
- [snapshots/session/cua-ptc/replay.override.json](snapshots/session/cua-ptc/replay.override.json)
- [snapshots/session/cua-ptc/session.v4.jsonl](snapshots/session/cua-ptc/session.v4.jsonl)
- [snapshots/session/cua-ptc/system-prompt.expected.md](snapshots/session/cua-ptc/system-prompt.expected.md)
- [snapshots/session/ptc-script-retained/system-prompt.expected.md](snapshots/session/ptc-script-retained/system-prompt.expected.md)

</details>



This page documents the Computer Use Agent (CUA) subsystem of DeepSeek Harness (`deepseek-ai/deepseek-harness`). The CUA subsystem enables AI agents to inspect native desktop applications, read accessibility (AX) trees, capture window screenshots, and dispatch authorized keyboard and mouse inputs across macOS and Windows operating systems.

---

## 1. Shared CUA Architecture & Package (`@deepseek-ai/dsh-cua`)

The core abstractions for desktop automation are centralized in the shared `@deepseek-ai/dsh-cua` package. Providers install the application and window object APIs via `installCua`, while callers and agents connect through `connectCua` or execute operations using the specialized `cua_run_code` REPL tool [packages/experimental/cua/README.md:10-15]().

```
+-------------------------------------------------------+
|                   Agent Runtime                       |
|          (ReactLoopAgent / cua_run_code)              |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|              @deepseek-ai/dsh-cua                     |
|  - Tool Registration (installCua / connectCua)        |
|  - Consent Enforcement & Locales (src/locales.ts)     |
|  - Surface Abstractions (CuaApp, CuaWindow)          |
+---------------------------+---------------------------+
                            |
      +---------------------+---------------------+
      | (macOS Provider)                          | (Windows Provider)
      v                                           v
+---------------------------+               +---------------------------+
| @deepseek-ai/dsh-cua-macos|               | @deepseek-ai/dsh-cua-win  |
| - Swift Helper (AX/CG)    |               | - C# Provider (Win32)     |
+---------------------------+               +---------------------------+
```

Sources: [packages/experimental/cua/README.md:10-47]()

- **`CuaApp` and `CuaWindow`**: Both classes extend `CuaSurface`. `CuaApp` manages application-level actions (activation, window enumeration, process IDs), while explicit `CuaWindow` objects own screenshots and coordinate-based pointer input [packages/experimental/cua/README.md:10-11]().
- **Consent Management**: Application consent checks display localized strings (English, Chinese, Japanese) from `src/locales.ts`, utilizing the fixed approval presentation of User Questions independently of session-level tool approval policies [packages/experimental/cua/README.md:25]().

Sources: [packages/experimental/cua/README.md:10-26]()

---

## 2. Platform Providers: macOS Swift Helper & Windows C# Provider

Platform-specific execution is handled by dedicated native provider packages that communicate with host processes over secure IPC channels.

### macOS Provider (`@deepseek-ai/dsh-cua-macos`)
The macOS provider utilizes an independent helper application (`DSH Computer Use.app` for releases, `DSH Computer Use Dev.app` for development builds) running through LaunchServices [packages/experimental/cua-macos/README.md:25](). 
- **AXWorker & Native Frameworks**: Written in Swift 6, the helper directly integrates AppKit, Accessibility (AX), CoreGraphics, and ScreenCaptureKit [packages/experimental/cua-macos/native/README.md:12]().
- **IPC Protocol**: Communication occurs over a Unix domain socket located at `/tmp/dsh-cua-<uid>` using a strict JSON-lines protocol framed by request IDs and method names [packages/experimental/cua-macos/native/README.md:54-64]().
- **Security & Signing**: Supports ad-hoc signing or explicit developer certificate signatures via `sourceSigning: { identity, keychain }` [packages/experimental/cua-macos/README.md:46-56]().

```
+------------------+         Unix Domain Socket         +-----------------------+
|  Node.js Host    | <--------------------------------> | DSH Computer Use.app  |
|  (TypeScript)    |         (/tmp/dsh-cua-<uid>)       | (Swift AX/CG Worker)  |
+------------------+                                    +-----------------------+
```

Sources: [packages/experimental/cua-macos/README.md:25-56](), [packages/experimental/cua-macos/native/README.md:12-57]()

---

## 3. CUA Execution Pipeline & `cua_run_code` REPL

Non-PTC presets and specialized coding agents interact with CUA through `cua_run_code`, which runs TypeScript statements in a separate persistent Node REPL environment per agent [packages/experimental/cua/README.md:34]().

```mermaid
sequenceDiagram
    participant Model as LLM Agent
    participant REPL as cua_run_code REPL
    participant CuaAPI as CUA Facade
    participant Native as Platform Helper

    Model->>REPL: Call cua_run_code(script)
    Note over REPL: Global `cua` object pre-initialized
    REPL->>CuaAPI: cua.getApp("com.apple.Safari")
    CuaAPI->>Native: getApp request (Consent check)
    Native-->>CuaAPI: AppHandle & PID
    CuaAPI-->>REPL: Return CuaApp instance
    REPL->>CuaAPI: app.getWindow(id).getScreenshot()
    CuaAPI->>Native: screenshot request
    Native-->>CuaAPI: Image buffer & dimensions
    CuaAPI-->>REPL: Return Image attachment ref
    REPL-->>Model: inspect(...) output / Result
```

Sources: [packages/experimental/cua/README.md:34-47]()

- **REPL Scope**: The global `cua` object is injected before program execution. Top-level `await` and `inspect(...values)` are supported to render text and image attachments directly into the agent's observation stream [packages/experimental/cua/README.md:34]().
- **Error Handling**: Native and host rejections return structured `NativeError` objects with standardized error codes (e.g., `APP_ACCESS_DENIED`, `NATIVE_TIMEOUT`, `SESSION_LOCKED`) [packages/experimental/cua/README.md:48]().

Sources: [packages/experimental/cua/README.md:34-48]()

---

## 4. MCP Integration & Bundle Opt-In (`cua-mcp` & `cua-bundle`)

CUA capabilities can be exposed externally or bundled into standard DeepSeek Harness profiles via opt-in packages:

- **`cua-mcp`**: Implements a Model Context Protocol (MCP) server wrapping CUA services, allowing external MCP clients to interact with desktop automation tools.
- **`cua-bundle`**: Combines the CUA package and platform providers into a single opt-in configuration layer. Enabling Computer Use in the Web UI plugins panel mounts the bundle, provisions local binaries, and configures default session presets [packages/experimental/cua/README.md:64-70]().

Sources: [packages/experimental/cua/README.md:64-70](), [packages/experimental/cua-mcp/README.md:1-15]()

---

## 5. Permission Panel UI & Consent Management

The browser-side control panel manages user consent, application permissions, and execution settings [packages/experimental/cua/README.md:58-74]().

- **Permission Panel (`PermissionPanel.tsx`)**: Renders permission cards with risk indicators, allows granting or revoking application access, and provides direct links to system settings for Accessibility and Screen Recording permissions [packages/experimental/cua/README.md:58-72]().
- **Persistent Storage**: Authorization grants, denials, and re-enable records are persisted via the `storageDomain` subsystem (defaulting to JSON storage under `$DSH_HOME/storages/cua_permissions_<sha256>.json`) [packages/experimental/cua/README.md:88-91]().

Sources: [packages/experimental/cua/README.md:58-91](), [packages/experimental/cua/src/client/PermissionPanel.tsx:1-30]()

---

# Page: Testing & Quality Infrastructure

# Testing & Quality Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md)
- [.github/workflows/build-exe-for-python-sdk.yml](.github/workflows/build-exe-for-python-sdk.yml)
- [.github/workflows/ci-master.yml](.github/workflows/ci-master.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [AGENTS.md](AGENTS.md)
- [docs/development.i18n.yaml](docs/development.i18n.yaml)
- [docs/development.md](docs/development.md)
- [docs/development.zh.md](docs/development.zh.md)
- [package.json](package.json)
- [packages/README.i18n.yaml](packages/README.i18n.yaml)
- [packages/README.md](packages/README.md)
- [packages/README.zh.md](packages/README.zh.md)
- [scripts/build.spec.ts](scripts/build.spec.ts)
- [scripts/build.ts](scripts/build.ts)
- [scripts/ci-compatible-selfhosted.spec.ts](scripts/ci-compatible-selfhosted.spec.ts)
- [scripts/ci-verified-download.sh](scripts/ci-verified-download.sh)
- [scripts/ci-verified-download.spec.ts](scripts/ci-verified-download.spec.ts)
- [scripts/ci-workflow.spec.ts](scripts/ci-workflow.spec.ts)
- [scripts/compile-referenced-projects.ts](scripts/compile-referenced-projects.ts)
- [scripts/install-lefthook.mjs](scripts/install-lefthook.mjs)
- [scripts/install-lefthook.spec.ts](scripts/install-lefthook.spec.ts)
- [scripts/prepare-ci-bubblewrap.sh](scripts/prepare-ci-bubblewrap.sh)
- [scripts/run-gates.spec.ts](scripts/run-gates.spec.ts)
- [scripts/run-gates.ts](scripts/run-gates.ts)
- [scripts/wine-windows-gates.sh](scripts/wine-windows-gates.sh)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



The DeepSeek Harness (`dsh`) incorporates a comprehensive testing and quality infrastructure to ensure robust correctness, cross-platform consistency, and high code quality [docs/development.md:1-5](). Its strategy enforces a strict per-file 100% coverage requirement on core packages, efficiently balances fast developer feedback with reliable end-to-end testing, and orchestrates a resilient CI/CD pipeline with failover capabilities and multi-platform validation [.github/workflows/ci.yml:27-41]().

This parent page provides a high-level overview of the testing tiers and quality gates, detailing how they interconnect within the development and CI environments. Detailed technical treatments are delegated to the child pages.

Sources: [docs/development.md:1-5](), [.github/workflows/ci.yml:27-41]()

---

## Unit & Integration Testing

Core correctness guarantees come from a Vitest-based test framework that enforces 100% line coverage in every source file across packages [vitest.config.ts:10-14](). The testing configuration carefully distinguishes thread-safe tests from those requiring a process-bound environment due to global state or side-effect sensitivities. Custom reporters output precise locations for uncovered code, while partitioned test execution shards suites within CI jobs using environment variables like `DSH_COVERAGE_PARTITIONS` [scripts/run-gates.spec.ts:167-175]().

For detailed configuration, thread-safe vs. process-bound splits, per-file coverage rules, snapshot testing, and test-support packages, see [Unit & Integration Testing](#8.1).

Sources: [vitest.config.ts:10-14](), [scripts/run-gates.spec.ts:167-175]()

---

## Browser E2E Testing

Higher-level validations are conducted via Playwright-driven end-to-end browser tests. These run in the hermetic `launchWebScaffold` environment which composes minimal web apps using layered patches and the vendored loader for deterministic UI behavior. Key aspects include a determinism barrier that synchronizes host idle waits with browser polling, and aria snapshot goldens to maintain UI consistency.

For further details on the E2E framework, test modes, and web snapshot CI gates, see [Browser E2E Testing](#8.2).

Sources: [package.json:62-81]()

---

## CI/CD Pipeline & Quality Gates

The CI/CD pipeline leverages GitHub Actions extensively, focusing on low-latency feedback and robustness via dedicated enterprise runners with transparent failover to on-premises self-hosted pools [.github/workflows/ci.yml:27-41](). The pipeline runs static gates (`node-24`), coverage sharding (`node-24-coverage`), consumer builds, and multi-platform validation including Wine and native Windows gates [scripts/run-gates.ts:18-37]().

For complete details on workflow structures, coverage partitions, failover runbooks, and release pipelines, see [CI/CD Pipeline](#8.3).

Sources: [.github/workflows/ci.yml:27-41](), [scripts/run-gates.ts:18-37]()

---

## Performance Benchmarks & Budgets

Performance management relies on dedicated benchmark suites housed in the `benchmarks/` workspace, covering agent-continuation, session-open, conversation-fold, and long-session-browser scenarios [AGENTS.md:72](). These are paired with frontend performance budgets and runtime performance gates to prevent regressions.

For details on benchmark suites, memory pressure tests, and performance gates, see [Performance Benchmarks & Budgets](#8.4).

Sources: [AGENTS.md:72](), [package.json:63-65]()

---

## Quality Infrastructure Architecture

The diagrams below bridge natural language intent to code entities and configuration files within the testing and CI infrastructure.

### Quality Gate Flow Overview

```mermaid
graph TD
  subgraph "Natural Language Space"
    DEV_CMD["Developer Command (`pnpm run check:ci`, `test:coverage`)"]
    CI_V["CI Aggregate Verdict (`all-checks-passed`)"]
  end

  subgraph "Code Entity Space (Scripts & Configs)"
    V_CFG["`vitest.config.ts`"]
    RUN_G["`scripts/run-gates.ts` (`Mode`, `Gate`, `runGates`)"]
    CI_SPEC["`scripts/ci-workflow.spec.ts`"]
  end

  subgraph "CI/CD Infrastructure (.github/workflows/)"
    CI_MAIN["`.github/workflows/ci.yml`"]
    JOB_N24["Job: `node-24` (static analysis)"]
    JOB_COV["Job: `node-24-coverage` (coverage partitions)"]
    JOB_CONS["Job: `node-24-consumers`"]
    JOB_VERDICT["Verdict Aggregation"]
  end

  DEV_CMD --> RUN_G
  RUN_G --> V_CFG
  V_CFG --> JOB_N24
  CI_SPEC --> CI_MAIN
  JOB_N24 --> JOB_VERDICT
  JOB_COV --> JOB_VERDICT
  JOB_CONS --> JOB_VERDICT
  JOB_VERDICT --> CI_V
```

This diagram maps developer commands and CI aggregates to runner scripts (`scripts/run-gates.ts`), Vitest configurations (`vitest.config.ts`), and workflow definitions (`.github/workflows/ci.yml`).

Sources: [scripts/run-gates.ts:18-58](), [scripts/ci-workflow.spec.ts:72-92](), [.github/workflows/ci.yml:42-134]()

### CI Failover & Worker Environment Mapping

```mermaid
graph LR
  subgraph "Natural Language Space"
    FAILOVER_REQ["Failover Request (Runner Outage)"]
    COVERAGE_SHARD["Coverage Sharding Configuration"]
  end

  subgraph "Code Entity Space (Environment & Configs)"
    FAIL_L["`DSH_CI_FAILOVER_LINUX` repository variable"]
    FAIL_W["`DSH_CI_FAILOVER_WINDOWS` repository variable"]
    WORKER_ENV["`ciWorkerEnvironment()` in `scripts/run-gates.ts`"]
    TIMEOUT_ENV["`DSH_COVERAGE_TEST_TIMEOUT_MS`"]
  end

  subgraph "CI Job Entities (.github/workflows/ci.yml)"
    JOB_NODE24["`node-24` job"]
    JOB_COV["`node-24-coverage` job"]
  end

  FAILOVER_REQ --> FAIL_L
  FAILOVER_REQ --> FAIL_W
  FAIL_L --> JOB_NODE24
  FAIL_L --> JOB_COV
  WORKER_ENV --> JOB_COV
  TIMEOUT_ENV --> JOB_COV
```

This diagram illustrates how repository-level variables (`DSH_CI_FAILOVER_LINUX`) and environment adjusters (`ciWorkerEnvironment()`, `DSH_COVERAGE_TEST_TIMEOUT_MS`) configure workflow execution for resilience and sharding.

Sources: [.github/workflows/ci.yml:27-56,111-133](), [scripts/run-gates.ts:100-103]()

---

## Related Pages

- [Unit & Integration Testing](#8.1) — Vitest configuration, thread-safe vs. process-bound project split, 100% perFile coverage, snapshot testing for session logs, the ACP snapshot harness, and test-support packages.
- [Browser E2E Testing](#8.2) — The launchWebScaffold hermetic test environment, replay/record/refresh modes, Playwright scenarios, aria snapshot goldens, the determinism barrier, and the web snapshot CI gate.
- [CI/CD Pipeline](#8.3) — GitHub Actions workflow structure: node-24 primary job, coverage partitions, consumers, Wine and native Windows gates, failover runbook, release/publish workflows, issue and review-ownership automation.
- [Performance Benchmarks & Budgets](#8.4) — The benchmarks/ workspace: agent-continuation, session-open, conversation-fold, long-session-browser suites; frontend performance budgets and the session-open performance gate.

Sources: [AGENTS.md:68-72](), [package.json:58-81]()

---

# Page: Unit & Integration Testing

# Unit & Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md)
- [.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.i18n.yaml](.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.i18n.yaml)
- [.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.md](.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.md)
- [.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.zh.md](.agents/notes/implemented/testing/2026-08-24-session-log-snapshot-corpus.zh.md)
- [.github/workflows/build-exe-for-python-sdk.yml](.github/workflows/build-exe-for-python-sdk.yml)
- [.github/workflows/ci-master.yml](.github/workflows/ci-master.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [AGENTS.md](AGENTS.md)
- [docs/development.i18n.yaml](docs/development.i18n.yaml)
- [docs/development.md](docs/development.md)
- [docs/development.zh.md](docs/development.zh.md)
- [package.json](package.json)
- [packages/README.i18n.yaml](packages/README.i18n.yaml)
- [packages/README.md](packages/README.md)
- [packages/README.zh.md](packages/README.zh.md)
- [packages/compaction/compaction-basic/src/region.ts](packages/compaction/compaction-basic/src/region.ts)
- [packages/test-support/session-snapshot/README.i18n.yaml](packages/test-support/session-snapshot/README.i18n.yaml)
- [packages/test-support/session-snapshot/README.md](packages/test-support/session-snapshot/README.md)
- [packages/test-support/session-snapshot/README.zh.md](packages/test-support/session-snapshot/README.zh.md)
- [packages/test-support/session-snapshot/src/harness.ts](packages/test-support/session-snapshot/src/harness.ts)
- [packages/test-support/session-snapshot/src/index.ts](packages/test-support/session-snapshot/src/index.ts)
- [packages/test-support/session-snapshot/src/normalize.ts](packages/test-support/session-snapshot/src/normalize.ts)
- [packages/test-support/session-snapshot/src/suite.ts](packages/test-support/session-snapshot/src/suite.ts)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.jsonl)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.v3.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.1.v3.jsonl)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.v3.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-child/session.v3.jsonl)
- [packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-pin/session.1.jsonl](packages/test-support/session-snapshot/tests/fixtures/record-suite/rec-pin/session.1.jsonl)
- [packages/test-support/session-snapshot/tests/harness.spec.ts](packages/test-support/session-snapshot/tests/harness.spec.ts)
- [packages/test-support/session-snapshot/tests/normalize.spec.ts](packages/test-support/session-snapshot/tests/normalize.spec.ts)
- [packages/test-support/session-snapshot/tests/storage-policy.spec.ts](packages/test-support/session-snapshot/tests/storage-policy.spec.ts)
- [packages/test-support/session-snapshot/tests/suite.spec.ts](packages/test-support/session-snapshot/tests/suite.spec.ts)
- [scripts/build.spec.ts](scripts/build.spec.ts)
- [scripts/build.ts](scripts/build.ts)
- [scripts/ci-compatible-selfhosted.spec.ts](scripts/ci-compatible-selfhosted.spec.ts)
- [scripts/ci-verified-download.sh](scripts/ci-verified-download.sh)
- [scripts/ci-verified-download.spec.ts](scripts/ci-verified-download.spec.ts)
- [scripts/ci-workflow.spec.ts](scripts/ci-workflow.spec.ts)
- [scripts/compile-referenced-projects.ts](scripts/compile-referenced-projects.ts)
- [scripts/install-lefthook.mjs](scripts/install-lefthook.mjs)
- [scripts/install-lefthook.spec.ts](scripts/install-lefthook.spec.ts)
- [scripts/prepare-ci-bubblewrap.sh](scripts/prepare-ci-bubblewrap.sh)
- [scripts/run-gates.spec.ts](scripts/run-gates.spec.ts)
- [scripts/run-gates.ts](scripts/run-gates.ts)
- [scripts/wine-windows-gates.sh](scripts/wine-windows-gates.sh)
- [snapshots/acp/acp.snapshot.ts](snapshots/acp/acp.snapshot.ts)
- [snapshots/sdk/sdk.snapshot.ts](snapshots/sdk/sdk.snapshot.ts)
- [snapshots/session/empty-response-retry-current/snapshot.yml](snapshots/session/empty-response-retry-current/snapshot.yml)
- [snapshots/session/empty-response-retry/snapshot.yml](snapshots/session/empty-response-retry/snapshot.yml)
- [snapshots/session/headless.snapshot.ts](snapshots/session/headless.snapshot.ts)
- [snapshots/session/pi-ai-replay-metadata/session.v2.jsonl](snapshots/session/pi-ai-replay-metadata/session.v2.jsonl)
- [snapshots/session/text-turn/snapshot.yml](snapshots/session/text-turn/snapshot.yml)
- [snapshots/session/tool-call-turn/snapshot.yml](snapshots/session/tool-call-turn/snapshot.yml)
- [snapshots/web/minimal-preset/session.v2.jsonl](snapshots/web/minimal-preset/session.v2.jsonl)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



The DeepSeek Harness (`dsh`) testing infrastructure uses Vitest as the core test runner to enforce rigorous quality assurance across the monorepo’s packages [package.json:58-72](). Its testing strategy emphasizes deterministic reproducibility, concurrency management, and comprehensive coverage enforcement. Key components include:

- A Vitest configuration that splits tests into thread-safe and process-bound projects for safe concurrency [vitest.config.ts:1-160]().
- A strict per-file 100% coverage gate to identify dead code or uncovered paths [vitest.config.ts:10-14]().
- Snapshot testing of session event logs to verify agent interactions, using domain-specific normalization and redaction [packages/test-support/session-snapshot/src/normalize.ts:1-115]().
- An ACP-specific snapshot harness that runs real subprocesses to exercise the ACP protocol end-to-end [packages/test-support/session-snapshot/tests/harness.spec.ts:1-150]().
- Dedicated test-support packages for LLM mocking, replaying, and session snapshot management [packages/test-support/session-snapshot/README.md:1-76]().

This page details the implementation, data flows, and key functions/classes underpinning these features.

Sources:  
[package.json:58-72](),  
[vitest.config.ts:1-160](),  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[packages/test-support/session-snapshot/tests/harness.spec.ts:1-150](),  
[packages/test-support/session-snapshot/README.md:1-76]()

---

## Vitest Configuration & Project Split

### Test Runner Setup

The main test configuration is defined in `vitest.config.ts`, which establishes project partitions based on test concurrency and isolation requirements [vitest.config.ts:1-160](). It configures `tsconfig-paths` using `./tsconfig.base.json` as a resolution facade so that workspace imports resolve cleanly to source files [vitest.config.ts:16-21]().

- **Thread-Safe Project:** Runs tests in parallel using Vitest’s worker threads across general packages (e.g., core agent loop logic, utility libraries, and Cordis plugin lifecycle tests).
- **Process-bound / Platform-filtered Tests:** Runs suites requiring exclusive access to process-global state, or those with strict platform constraints (e.g., POSIX shell dependent suites or Windows-only modules).

### Platform-Specific Test Filtering

The configuration explicitly filters out platform-incompatible packages or tests based on `process.platform` [vitest.config.ts:22-75]():

- **Windows Unsupported Packages:** Excludes POSIX shell-dependent packages like `packages/shell/bash-local`, `packages/shell/bash-sandbox`, and `packages/ssh/*` when running on Win32 [vitest.config.ts:22-41]().
- **Windows Unsupported Tests:** Excludes process inspector and spawn tests that rely on POSIX process modeling [vitest.config.ts:43-63]().
- **Coverage Exclusions:** Exempts platform-specific code (such as `packages/sandbox/sandbox-windows-acl/src/**/*.ts` on non-Windows hosts) from failing the per-file 100% coverage gate [vitest.config.ts:84-92]().

Sources:  
[vitest.config.ts:1-123]()

---

### Vitest Execution Flow Diagram

```mermaid
graph TD
  Config["vitest.config.ts"] --> Projects["Vitest Configuration Facade"]
  Projects --> PlatformCheck["process.platform Evaluation"]
  PlatformCheck -->|Win32 vs Linux| FilterSuites["Platform-Specific Test Filtering"]
  FilterSuites --> ThreadSafe["Thread-Safe Worker Threads"]
  FilterSuites --> ProcessBound["Process-Bound / Serialized Execution"]
  ThreadSafe --> CoverageCollector["V8 Coverage Collector"]
  ProcessBound --> CoverageCollector
  CoverageCollector --> QualityGate["Per-File 100% Coverage Gate"]
```

This diagram illustrates how `vitest.config.ts` evaluates platform constraints, filters suites, and dispatches tests to thread-safe or process-bound execution pools before feeding V8 coverage data into the quality gate.

Sources:  
[vitest.config.ts:1-160]()

---

## Quality Gates & Coverage Requirements

### Per-File 100% Coverage Policy

DeepSeek Harness enforces a strict **100% coverage requirement** per source file for lines, statements, branches, and functions [package.json:59](). 

- Enforced via `pnpm run test:coverage`, which executes Vitest with V8 coverage enabled [package.json:59]() (`vitest run --coverage`).
- A custom uncovered locations reporter (`scripts/coverage-uncovered-locations.cjs`, loaded in `vitest.config.ts:14`) prints exact `path:line:col` records for any uncovered statement or branch path when a file misses the per-file 100% threshold [vitest.config.ts:10-15]().
- Heavy or platform-exempt suites can be excluded using membership contracts defined in `scripts/coverage-exempt.ts` [vitest.config.ts:7-8]().

| Attribute | Details |
|---|---|
| Coverage Command | `pnpm run test:coverage` (`package.json`) |
| Threshold Requirement | 100% lines, statements, functions, branches per file under `src`|
| Custom Reporting | `scripts/coverage-uncovered-locations.cjs` |

Sources:  
[package.json:58-61](),  
[vitest.config.ts:1-15]()

---

## Snapshot Testing & Session Logs

### Session Event Snapshots

The system uses snapshot testing for session event logs, recording append-only interactions of the agent loop (turns, steps, messages, tool calls, and tool outputs).

- Snapshot suites are invoked via specific Vitest configuration files like `vitest.snapshot.config.ts` [package.json:70-72]().
- Controlled via the `DSH_SNAPSHOT` environment variable:
  - `replay` (default): Run against existing snapshots verifying identical output.
  - `record`: Generate fresh snapshots by calling live LLM models (`DSH_SNAPSHOT=record` via `package.json:71`).
  - `refresh`: Re-run replay inputs and update snapshots after code changes (`DSH_SNAPSHOT=refresh` via `package.json:72`).

The `packages/test-support/session-snapshot` package provides the core utilities for managing these snapshots [packages/test-support/session-snapshot/README.md:1-76](). It handles closed manifests, typed identity redaction, normalization, workspace comparison, fixture guards, and protocol adapters for various execution environments (headless, SDK, ACP, Web) [packages/test-support/session-snapshot/README.md:12]().

The `normalizeSessionSnapshot` function [packages/test-support/session-snapshot/src/normalize.ts:9]() is crucial for ensuring snapshot stability. It retains the complete session header and event payloads but omits top-level `seq`/`time` envelopes from committed fixtures after normalizing paths and scrubbing system-prompt text and tool schemas [packages/test-support/session-snapshot/README.md:73](). It also normalizes embedded stream clocks and historical packed-row `seq0`/`time0` envelopes, and catalog child-creation clocks [packages/test-support/session-snapshot/README.md:73]().

The `snapshots/` corpus contains the golden files for these tests. For example, `snapshots/session/headless.snapshot.ts` defines a recorded-session replay through the shipped headless `dsh` profile [snapshots/session/headless.snapshot.ts:1](). This file uses `defineAcpSnapshotSuite` to set up the test scenarios [packages/test-support/session-snapshot/README.md:58]().

Sources:  
[package.json:70-72](),  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[packages/test-support/session-snapshot/README.md:1-76](),  
[packages/test-support/session-snapshot/README.md:12](),  
[packages/test-support/session-snapshot/README.md:73](),  
[snapshots/session/headless.snapshot.ts:1]()

---

### ACP Snapshot Harness

The ACP snapshot harness, implemented in `@deepseek-ai/dsh-session-snapshot`, defines suites that spawn real subprocesses running tested ACP profiles [packages/test-support/session-snapshot/tests/harness.spec.ts:1-150](). It exercises scenario scripts through the Agent Client Protocol, collects session logs, and verifies them against committed snapshots.

- **Normalization:** `normalizeSessionSnapshot()` in `packages/test-support/session-snapshot/src/normalize.ts` strips dynamic timestamps, variable PIDs, and local filesystem paths to ensure reproducible snapshot comparisons [packages/test-support/session-snapshot/src/normalize.ts:1-115]().
- **Tool Catalog Generation:** The `scripts/gen-tool-catalog.ts` script generates `docs/tool-catalog.md` by booting each tool plugin and collecting its runtime-computed schemas [scripts/gen-tool-catalog.ts:1-7](). This process is critical because tool schemas are not statically knowable due to runtime-spread enums, concatenated descriptions, and config-driven names [docs/tool-catalog.md:8](). The `collectToolCatalog` function in `scripts/gen-tool-catalog.ts` is responsible for this collection [packages/core/tools/tests/gen-tool-catalog.spec.ts:9](). The generated catalog is then used in system prompts and tool schema snapshots, such as `snapshots/web/fresh-round-trip/tool-schemas.expected.json` [snapshots/web/fresh-round-trip/tool-schemas.expected.json:1-154]().

Sources:  
[package.json:70-72](),  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[packages/test-support/session-snapshot/tests/harness.spec.ts:1-150](),  
[scripts/gen-tool-catalog.ts:1-7](),  
[docs/tool-catalog.md:8](),  
[packages/core/tools/tests/gen-tool-catalog.spec.ts:9](),  
[snapshots/web/fresh-round-trip/tool-schemas.expected.json:1-154]()

---

### ACP Snapshot Architecture Diagram

```mermaid
graph LR
  subgraph TestSuite ["Test Runner"]
        DefineSuite["defineAcpSnapshotSuite()"]
        RunScenario["runScenario()"]
  end

  subgraph Execution ["Subprocess Execution"]
        RunScenario --> SpawnAgent["spawn() Agent Binary"]
        SpawnAgent --> ACPProto["ACP Protocol Stream"]
        SpawnAgent --> SessionLog["Output session.jsonl"]
  end

  subgraph Verification ["Normalization & Assertion"]
        SessionLog --> Normalize["normalizeSessionSnapshot() in src/normalize.ts"]
        Normalize --> VitestAssert["Vitest expect() Assertions"]
        VitestAssert --> SnapshotFiles["snapshots/*.jsonl Golden Files"]
  end

  DefineSuite --> RunScenario
```

**Explanation:**
- The suite builder initializes scenarios that spawn the agent CLI binary [packages/test-support/session-snapshot/tests/harness.spec.ts:1-150]().
- Execution produces JSONL session logs.
- `normalizeSessionSnapshot()` sanitizes volatile fields before Vitest compares them against committed golden files [packages/test-support/session-snapshot/src/normalize.ts:1-115]().

Sources:  
[package.json:70-72](),  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[packages/test-support/session-snapshot/tests/harness.spec.ts:1-150]()

---

## Test Support Packages

| Package / Utility | Role & Implementation Details |
|---|---|
| `llm-mock-server` | Simulated local LLM API server for deterministic, offline testing [package.json:58-72](). |
| `llm-replay` | HTTP proxy that replays recorded dialog transcripts for snapshot testing [package.json:70-72](). |
| `dsh-session-snapshot` | Provides normalization, redaction, and snapshot suite adapters (`src/normalize.ts`) [packages/test-support/session-snapshot/src/normalize.ts:1-115](). |
| `gen-tool-catalog.ts` | Script to generate `docs/tool-catalog.md` by booting tool plugins and harvesting their runtime schemas [scripts/gen-tool-catalog.ts:1-7](). |

Sources:  
[package.json:58-72](),  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[scripts/gen-tool-catalog.ts:1-7]()

---

# Bridging Concepts: Natural Language to Code Entities

### Diagram 1: Vitest Project & Coverage Architecture

```mermaid
graph TD
  NL["Natural Language: Per-File 100% Coverage Enforcement"] -->|Configures Rules| VitestConfig["vitest.config.ts"]
  VitestConfig -->|Splits execution| ThreadSafeProject["Thread-Safe Project Worker Threads"]
  VitestConfig -->|Splits execution| ProcessBoundProject["Process-Bound Project Forks"]

  ThreadSafeProject -->|Measures execution| V8CoverageCollector["V8 Coverage Collector"]
  ProcessBoundProject -->|Measures execution| V8CoverageCollector

  V8CoverageCollector -->|Reports absolute gaps| UncoveredReporter["scripts/coverage-uncovered-locations.cjs"]
  UncoveredReporter -->|Fails gate on missing coverage| QualityGate["pnpm run test:coverage"]
```

This diagram bridges the natural language coverage mandate to the specific configuration (`vitest.config.ts`), V8 coverage collection, and the uncovered locations reporter script.

Sources:  
[vitest.config.ts:1-160](),  
[package.json:58-61]()

---

### Diagram 2: ACP Snapshot Execution Pipeline

```mermaid
graph LR
  NL["Natural Language: ACP Session Snapshot Regression Test"] --> AcpSuite["defineAcpSnapshotSuite() in @deepseek-ai/dsh-session-snapshot"]
  AcpSuite --> RunScenario["runScenario() - Scenario Dispatch"]
  RunScenario --> SpawnAgent["spawn() Agent Binary apps/cli/src/bin.ts"]
  SpawnAgent --> ACPProto["ACP Protocol Handshake"]
  SpawnAgent --> SessionLogOutput["Output session.jsonl"]

  SessionLogOutput --> Normalize["normalizeSessionSnapshot() in src/normalize.ts"]
  Normalize --> VitestAssertion["Vitest expect() Assertions"]
  VitestAssertion --> SnapshotFiles["snapshots/*.jsonl Golden Files"]

  VitestAssertion --> NL_Validated["Natural Language: Deterministic Protocol Behavior Verified"]
```

This diagram connects the natural language requirement of deterministic ACP protocol regression testing to the concrete helper functions (`defineAcpSnapshotSuite`, `normalizeSessionSnapshot`) and golden files.

Sources:  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[packages/test-support/session-snapshot/tests/harness.spec.ts:1-150]()

---

# References

- [`vitest.config.ts`](vitest.config.ts)
- [`package.json`](package.json)
- [`scripts/coverage-exempt.ts`](scripts/coverage-exempt.ts)
- [`packages/test-support/session-snapshot/src/normalize.ts`](packages/test-support/session-snapshot/src/normalize.ts)
- [`packages/test-support/session-snapshot/tests/harness.spec.ts`](packages/test-support/session-snapshot/tests/harness.spec.ts)
- [`scripts/gen-tool-catalog.ts`](scripts/gen-tool-catalog.ts)
- [`docs/tool-catalog.md`](docs/tool-catalog.md)

Sources:  
[vitest.config.ts:1-160](),  
[package.json:58-72](),  
[scripts/coverage-exempt.ts:1-59](),  
[packages/test-support/session-snapshot/src/normalize.ts:1-115](),  
[packages/test-support/session-snapshot/tests/harness.spec.ts:1-150](),  
[scripts/gen-tool-catalog.ts:1-7](),  
[docs/tool-catalog.md:1-30]()

---

# Page: Browser E2E Testing

# Browser E2E Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.i18n.yaml](.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.i18n.yaml)
- [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md](.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md)
- [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.zh.md](.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.zh.md)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/tests/agent-team-headless.e2e.ts](apps/cli/tests/agent-team-headless.e2e.ts)
- [apps/cli/tests/profiles/headless/tests/fixtures/team-llm.mjs](apps/cli/tests/profiles/headless/tests/fixtures/team-llm.mjs)
- [apps/cli/tests/profiles/headless/tests/headless.expected.e2e.ts](apps/cli/tests/profiles/headless/tests/headless.expected.e2e.ts)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/web/tests/README.i18n.yaml](apps/web/tests/README.i18n.yaml)
- [apps/web/tests/README.md](apps/web/tests/README.md)
- [apps/web/tests/README.zh.md](apps/web/tests/README.zh.md)
- [apps/web/tests/chat-continuous-conversation.e2e.ts](apps/web/tests/chat-continuous-conversation.e2e.ts)
- [apps/web/tests/chat-long-interactions.e2e.ts](apps/web/tests/chat-long-interactions.e2e.ts)
- [apps/web/tests/chat-scroll-fixture.ts](apps/web/tests/chat-scroll-fixture.ts)
- [apps/web/tests/clickable-links-gallery.e2e.ts](apps/web/tests/clickable-links-gallery.e2e.ts)
- [apps/web/tests/complex-history.perf.ts](apps/web/tests/complex-history.perf.ts)
- [apps/web/tests/declared-reasoning.e2e.ts](apps/web/tests/declared-reasoning.e2e.ts)
- [apps/web/tests/details-session-lifecycle.e2e.ts](apps/web/tests/details-session-lifecycle.e2e.ts)
- [apps/web/tests/expected/clickable-links-gallery/ui.expected.md](apps/web/tests/expected/clickable-links-gallery/ui.expected.md)
- [apps/web/tests/expected/composer-tab-geometry/geometry.expected.md](apps/web/tests/expected/composer-tab-geometry/geometry.expected.md)
- [apps/web/tests/expected/cordis-history/ui.expected.md](apps/web/tests/expected/cordis-history/ui.expected.md)
- [apps/web/tests/expected/onboarding-native/models.expected.md](apps/web/tests/expected/onboarding-native/models.expected.md)
- [apps/web/tests/expected/steer-all/settled-expanded.expected.md](apps/web/tests/expected/steer-all/settled-expanded.expected.md)
- [apps/web/tests/expected/steer-all/settled.expected.md](apps/web/tests/expected/steer-all/settled.expected.md)
- [apps/web/tests/expected/thinking-markdown/ui.expected.md](apps/web/tests/expected/thinking-markdown/ui.expected.md)
- [apps/web/tests/goal-command-presentation.e2e.ts](apps/web/tests/goal-command-presentation.e2e.ts)
- [apps/web/tests/hmr-live.e2e.ts](apps/web/tests/hmr-live.e2e.ts)
- [apps/web/tests/idle-submission-handoff.e2e.ts](apps/web/tests/idle-submission-handoff.e2e.ts)
- [apps/web/tests/lifecycle-chrome.e2e.ts](apps/web/tests/lifecycle-chrome.e2e.ts)
- [apps/web/tests/live-interactions.e2e.ts](apps/web/tests/live-interactions.e2e.ts)
- [apps/web/tests/markdown-images.e2e.ts](apps/web/tests/markdown-images.e2e.ts)
- [apps/web/tests/markdown-wide-table.e2e.ts](apps/web/tests/markdown-wide-table.e2e.ts)
- [apps/web/tests/message-actions.e2e.ts](apps/web/tests/message-actions.e2e.ts)
- [apps/web/tests/navigation-panes.e2e.ts](apps/web/tests/navigation-panes.e2e.ts)
- [apps/web/tests/present-svg.e2e.ts](apps/web/tests/present-svg.e2e.ts)
- [apps/web/tests/preview-boot.e2e.ts](apps/web/tests/preview-boot.e2e.ts)
- [apps/web/tests/reference-composer.e2e.ts](apps/web/tests/reference-composer.e2e.ts)
- [apps/web/tests/scaffold.ts](apps/web/tests/scaffold.ts)
- [apps/web/tests/seeded-history.e2e.ts](apps/web/tests/seeded-history.e2e.ts)
- [apps/web/tests/shortcuts-panels.e2e.ts](apps/web/tests/shortcuts-panels.e2e.ts)
- [apps/web/tests/smoke-real.e2e.ts](apps/web/tests/smoke-real.e2e.ts)
- [apps/web/tests/startup-auto-selection.e2e.ts](apps/web/tests/startup-auto-selection.e2e.ts)
- [apps/web/tests/steering.e2e.ts](apps/web/tests/steering.e2e.ts)
- [apps/web/tests/support.ts](apps/web/tests/support.ts)
- [apps/web/tests/thinking-markdown.e2e.ts](apps/web/tests/thinking-markdown.e2e.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/config-catalog.i18n.yaml](docs/config-catalog.i18n.yaml)
- [docs/config-catalog.md](docs/config-catalog.md)
- [docs/config-catalog.zh.md](docs/config-catalog.zh.md)
- [docs/event-producer-consumer.i18n.yaml](docs/event-producer-consumer.i18n.yaml)
- [docs/event-producer-consumer.md](docs/event-producer-consumer.md)
- [docs/event-producer-consumer.zh.md](docs/event-producer-consumer.zh.md)
- [docs/module-graph.i18n.yaml](docs/module-graph.i18n.yaml)
- [docs/module-graph.md](docs/module-graph.md)
- [docs/module-graph.zh.md](docs/module-graph.zh.md)
- [packages/client/ui-agent-preset/src/client/AgentPresetSeat.module.css](packages/client/ui-agent-preset/src/client/AgentPresetSeat.module.css)
- [packages/client/ui-commands/src/client/presentation.ts](packages/client/ui-commands/src/client/presentation.ts)
- [packages/client/ui-commands/src/client/resolution.ts](packages/client/ui-commands/src/client/resolution.ts)
- [packages/client/ui-conversation/src/client/skeleton/EmptyHero.tsx](packages/client/ui-conversation/src/client/skeleton/EmptyHero.tsx)
- [packages/client/ui-conversation/src/client/skeleton/HeroShell.module.css](packages/client/ui-conversation/src/client/skeleton/HeroShell.module.css)
- [packages/client/ui-primitives/src/ImageLightbox.module.css](packages/client/ui-primitives/src/ImageLightbox.module.css)
- [packages/client/ui-primitives/src/ImageLightbox.tsx](packages/client/ui-primitives/src/ImageLightbox.tsx)
- [packages/client/ui-primitives/src/icons/index.tsx](packages/client/ui-primitives/src/icons/index.tsx)
- [packages/client/ui-primitives/src/markdown/MarkdownText.module.css](packages/client/ui-primitives/src/markdown/MarkdownText.module.css)
- [packages/client/ui-primitives/tests/icons.client.spec.tsx](packages/client/ui-primitives/tests/icons.client.spec.tsx)
- [packages/client/ui-primitives/tests/image-lightbox.client.spec.tsx](packages/client/ui-primitives/tests/image-lightbox.client.spec.tsx)
- [packages/experimental/webworker-packer/src/bin.ts](packages/experimental/webworker-packer/src/bin.ts)
- [packages/experimental/webworker-packer/src/repository.ts](packages/experimental/webworker-packer/src/repository.ts)
- [packages/experimental/webworker-runtime/tests/node/crypto-globals.spec.ts](packages/experimental/webworker-runtime/tests/node/crypto-globals.spec.ts)
- [packages/extensions/tool-cordis/src/api-catalog.ts](packages/extensions/tool-cordis/src/api-catalog.ts)
- [packages/schedule/schedule/tests/runtime.spec.ts](packages/schedule/schedule/tests/runtime.spec.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/gen-cordis-catalog.ts](scripts/gen-cordis-catalog.ts)
- [scripts/run-web-snapshots.ts](scripts/run-web-snapshots.ts)
- [scripts/type-equiv.manifest.json](scripts/type-equiv.manifest.json)
- [scripts/verify-package-readme-model-experience.ts](scripts/verify-package-readme-model-experience.ts)
- [snapshots/web/changed-files-turn/ui.expected.md](snapshots/web/changed-files-turn/ui.expected.md)
- [snapshots/web/details-session-lifecycle/sidebar.expected.md](snapshots/web/details-session-lifecycle/sidebar.expected.md)
- [snapshots/web/feedback-command/ack-expanded.expected.md](snapshots/web/feedback-command/ack-expanded.expected.md)
- [snapshots/web/feedback-release/ack-expanded.expected.md](snapshots/web/feedback-release/ack-expanded.expected.md)
- [snapshots/web/file-upload-round/ui.expected.md](snapshots/web/file-upload-round/ui.expected.md)
- [snapshots/web/fresh-round-trip/ui-expanded.expected.md](snapshots/web/fresh-round-trip/ui-expanded.expected.md)
- [snapshots/web/goal-multi-turn-actions/ui-expanded.expected.md](snapshots/web/goal-multi-turn-actions/ui-expanded.expected.md)
- [snapshots/web/goal-multi-turn-actions/ui.expected.md](snapshots/web/goal-multi-turn-actions/ui.expected.md)
- [snapshots/web/lifecycle-chrome/connection-error.expected.md](snapshots/web/lifecycle-chrome/connection-error.expected.md)
- [snapshots/web/lifecycle-chrome/hero.expected.md](snapshots/web/lifecycle-chrome/hero.expected.md)
- [snapshots/web/lifecycle-chrome/plan-active-zh.expected.md](snapshots/web/lifecycle-chrome/plan-active-zh.expected.md)
- [snapshots/web/lifecycle-chrome/plan-active.expected.md](snapshots/web/lifecycle-chrome/plan-active.expected.md)
- [snapshots/web/lifecycle-chrome/reloaded-expanded.expected.md](snapshots/web/lifecycle-chrome/reloaded-expanded.expected.md)
- [snapshots/web/live-interactions/retry-expanded.expected.md](snapshots/web/live-interactions/retry-expanded.expected.md)
- [snapshots/web/live-interactions/retry.expected.md](snapshots/web/live-interactions/retry.expected.md)
- [snapshots/web/minimal-read-image/ui.expected.md](snapshots/web/minimal-read-image/ui.expected.md)
- [snapshots/web/plan-review/approved-expanded.expected.md](snapshots/web/plan-review/approved-expanded.expected.md)
- [snapshots/web/plan-review/approved.expected.md](snapshots/web/plan-review/approved.expected.md)
- [snapshots/web/present-svg/ui.expected.md](snapshots/web/present-svg/ui.expected.md)
- [snapshots/web/question-composer/answered-expanded.expected.md](snapshots/web/question-composer/answered-expanded.expected.md)
- [snapshots/web/question-composer/answered.expected.md](snapshots/web/question-composer/answered.expected.md)
- [snapshots/web/question-composer/cancelled.expected.md](snapshots/web/question-composer/cancelled.expected.md)
- [snapshots/web/steering/settled-expanded.expected.md](snapshots/web/steering/settled-expanded.expected.md)
- [snapshots/web/steering/settled.expected.md](snapshots/web/steering/settled.expected.md)
- [snapshots/web/turn-tail-actions/completed.expected.md](snapshots/web/turn-tail-actions/completed.expected.md)
- [snapshots/web/turn-tail-actions/focused.expected.md](snapshots/web/turn-tail-actions/focused.expected.md)
- [snapshots/web/turn-tail-actions/settled.expected.md](snapshots/web/turn-tail-actions/settled.expected.md)
- [snapshots/web/turn-tail-actions/usage-expanded.expected.md](snapshots/web/turn-tail-actions/usage-expanded.expected.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.host.json](tsconfig.host.json)

</details>



## Purpose and Scope

This page documents the browser-based end-to-end (E2E) testing infrastructure for DeepSeek Harness (`dsh`), located in `apps/web/tests/` [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:1-10](). This testing layer validates the full software stack—from the Playwright browser automation layer and React client runtime through the host-side Cordis container, API proxy, agent loop, tool execution engine, and session persistence layer.

Sources: [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:1-10]()

---

## The Web Scaffold (`launchWebScaffold`)

The core driver for browser E2E tests is `launchWebScaffold()`, defined in `apps/web/tests/scaffold.ts` [apps/web/tests/scaffold.ts:1-24](). This utility boots a real, fully composed web stack over an isolated temporary profile root.

Rather than mocking internal layers, `launchWebScaffold()` boots the real web composition using the shipped bundle configuration via the vendored Cordis Loader's include mechanism [apps/web/tests/scaffold.ts:3-7](). It applies specific test-time overrides:
- Configures a temporary persistence root (`persistenceRoot`) [apps/web/tests/scaffold.ts:13-16]().
- Confines host-level skill paths to the temporary workspace while retaining real project skill discovery [apps/web/tests/scaffold.ts:16-18]().
- Disables `agent-instructions` and `session-title-llm` to prevent background tasks from racing the replay cursor [apps/web/tests/scaffold.ts:18-20]().
- Binds the webserver (`@deepseek-ai/dsh-host-webserver`) to port 0 using the built frontend distribution [apps/web/tests/scaffold.ts:20-22]().
- Installs `installLlmReplay` from `@deepseek-ai/dsh-llm-replay` on the settled root context to intercept model requests deterministically [apps/web/tests/scaffold.ts:21-24]().

Cold sessions are initialized via `seedSession()` through the real persistence API—mounting `SessionStore` and `JsonlSessionPersistence` against the host root—to guarantee valid durable state before the browser navigates to the authenticated URL [apps/web/tests/scaffold.ts:38-60]().

### Scaffold Initialization Architecture

```mermaid
graph TD
    HostProcess["HostProcessNodeJs"] -->|Calls| LaunchWebScaffold["launchWebScaffold"]
    LaunchWebScaffold -->|Initializes| CordisContext["CordisContextInitialization"]
    CordisContext -->|Applies Patches| IncludePatching["IncludePatchingCordisPatchYml"]
    IncludePatching -->|Sets up| TempRoot["TemporaryPersistenceRoot"]
    IncludePatching -->|Disables| DisableFlags["DisableAgentInstructionsAndTitleLlm"]
    CordisContext -->|Installs| InstallLlmReplay["installLlmReplayDshLlmReplay"]
    CordisContext -->|Binds| WebServer["WebServerPort0"]
    CordisContext -->|Seeds| SeedSession["seedSessionJsonlSessionPersistence"]

    BrowserProcess["BrowserProcessPlaywright"] -->|Launches| ChromiumLaunch["chromiumLaunch"]
    ChromiumLaunch -->|Navigates| PageGoto["PageGotoAuthenticatedUrl"]
    PageGoto -->|Initializes| ClientRuntime["ClientRuntimeInitialization"]

    WebServer -->|Serves RPC/WS| PageGoto
    InstallLlmReplay -->|Supplies LLM Responses| ReplayHandle["ReplayHandle"]
```
Sources: [apps/web/tests/scaffold.ts:1-60](), [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:15-24]()

---

## Replay, Record, and Refresh Modes

Test execution behavior is governed by `webSnapshotMode()`, which inspects the `DSH_SNAPSHOT` environment variable [apps/web/tests/scaffold.ts:134-139]().

| Mode | Behavior & Description |
| :--- | :--- |
| `replay` | **Default/CI Mode:** Uses `dsh-llm-replay` to intercept model calls and feed prerecorded session fixture logs. Asserts 100% fixture consumption via `assertConsumed()` [apps/web/tests/scaffold.ts:1-24](). |
| `record` | **Recording Mode:** Connects real model adapters and live credentials to harvest fixtures from live session execution [apps/web/tests/scaffold.ts:1-24](). |
| `refresh` | **Refresh Mode:** Replays tests deterministically while updating ARIA snapshot goldens without executing network model calls [apps/web/tests/scaffold.ts:1-24](). |

Sources: [apps/web/tests/scaffold.ts:125-139](), [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:43-45]()

---

## Determinism Barrier

Asynchronous agent loops in browser tests require a strict two-phase synchronization barrier to eliminate race conditions between backend task completion and frontend React rendering:

1. **Host-Side Barrier:** Await `scaffold.whenTurnSettled()` (or `agent.whenIdle()`) under a timeout. This monitors the in-process `turn/end` event to verify that the agent loop has terminated and all state has flushed to disk [apps/web/tests/scaffold.ts:1-24]().
2. **Browser-Side Barrier:** Poll until streaming selectors (such as `[data-streaming]`) detach and expected elements are fully visible in the DOM, confirming React has committed the render tree.

Relying on arbitrary timeouts, `page.waitForLoadState('networkidle')`, or direct file polling is strictly forbidden due to asynchronous SSE connections and persistence writes [apps/web/tests/scaffold.ts:1-24]().

### Determinism Barrier Flow

```mermaid
sequenceDiagram
    participant VitestSuite as VitestTestSuite
    participant PlaywrightPage as PlaywrightPage
    participant CordisContextHost as CordisContextHost

    VitestSuite->>PlaywrightPage: "UserActionInputSubmit"
    PlaywrightPage->>CordisContextHost: "HttpRpcWebSocketMessage"
    CordisContextHost->>CordisContextHost: "AgentLoopExecutionPersistenceFlush"
    VitestSuite->>CordisContextHost: "scaffold.whenTurnSettled()"
    CordisContextHost-->>VitestSuite: "turn/end Emitted HostIdle"
    VitestSuite->>PlaywrightPage: "PollUntilDataStreamingDetached"
    PlaywrightPage-->>VitestSuite: "UISettledStable"
    VitestSuite->>VitestSuite: "captureStableAriaAccessibilitySnapshot"
```
Sources: [apps/web/tests/scaffold.ts:1-24](), [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:27]()

---

## Playwright-based E2E Scenario Suites

Browser E2E suites validate user journeys across dedicated test files:

- **Lifecycle & Chrome:** Validates workspace-aware first-send flows, reload recovery, and dark-mode token cascade [apps/web/tests/lifecycle-chrome.e2e.ts:1-49]().
- **Seeded History:** Renders recorded sessions purely from the log without model calls, covering cold sidebar listing, paged history, and `/compact` lifecycles [apps/web/tests/seeded-history.e2e.ts:1-31]().
- **Navigation & Panes:** Tests the Trajectory view, timing overview, inspector details, and sidebar search [apps/web/tests/navigation-panes.e2e.ts:1-36]().
- **Steering:** Exercises QueueDock and composer steering gestures, using the question tool for deterministic pending states [apps/web/tests/steering.e2e.ts:1-37]().
- **Live Interactions:** Validates draft submission, turn cancellation, error reporting, and transient retry recovery [apps/web/tests/live-interactions.e2e.ts:1-46]().
- **Subagent Conversation:** Verifies persisted subagent conversations, nesting, child catalog pushes, and branching lineage [apps/web/tests/subagent-conversation.e2e.ts:1-30]().

Sources: [apps/web/tests/lifecycle-chrome.e2e.ts:1-49](), [apps/web/tests/seeded-history.e2e.ts:1-31](), [apps/web/tests/navigation-panes.e2e.ts:1-36](), [apps/web/tests/steering.e2e.ts:1-37](), [apps/web/tests/live-interactions.e2e.ts:1-46](), [apps/web/tests/subagent-conversation.e2e.ts:1-30]()

---

## ARIA Accessibility Snapshot Goldens

To prevent brittle pixel-comparison failures, the test framework captures structured **ARIA accessibility trees** via `accessibility.snapshot()` serialized into markdown format [apps/web/tests/scaffold.ts:12-13](). These snapshots capture accessible roles, names, expanded states, and text content while remaining independent of screen resolution and color themes. Any deviation from the committed `.expected.md` golden files causes test failures unless explicitly updated via `DSH_SNAPSHOT=refresh` [apps/web/tests/scaffold.ts:12-13]().

Sources: [apps/web/tests/scaffold.ts:12-13](), [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:37-39]()

---

## Web Snapshot CI Gate

Browser E2E suites execute within GitHub Actions CI environments on Node.js 24 Linux runners. They run sequentially in replay mode, enforce strict verification of fixture consumption via `ReplayHandle.assertConsumed()`, and monitor page console errors and network warnings to catch regressions prior to merging [apps/web/tests/scaffold.ts:1-24]().

Sources: [apps/web/tests/scaffold.ts:1-24](), [.agents/notes/implemented/testing/2026-07-24-web-gui-browser-e2e-lane.md:53]()

---

## Natural Language to Code Entity Mapping

### System Components to Code Identifiers

```mermaid
graph TD
    VitestTestSuite["Vitest"] -->|Drives| PlaywrightPage["Page"]
    PlaywrightPage -->|RequestsURL| ApiProxyGateway["launchWebScaffold"]
    ApiProxyGateway -->|Dispatches| CordisContextHost["Context"]
    CordisContextHost -->|Interception| InstallLlmReplay["installLlmReplay"]
    CordisContextHost -->|Durability| JsonlSessionPersistence["JsonlSessionPersistence"]
    PlaywrightPage -->|Captures| AccessibilitySnapshot["accessibility.snapshot"]
    AccessibilitySnapshot -->|Compares| CompareOrRefreshGolden["compareOrRefreshGolden"]
```
Sources: [apps/web/tests/scaffold.ts:1-143](), [apps/web/tests/lifecycle-chrome.e2e.ts:1-68]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.md](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.md)
- [.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.zh.md](.agents/notes/implemented/bug-fix/2026-09-06-packed-install-private-npm-cache.zh.md)
- [.agents/notes/implemented/process/2026-07-21-serial-cross-platform-ci-reference.i18n.yaml](.agents/notes/implemented/process/2026-07-21-serial-cross-platform-ci-reference.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-21-serial-cross-platform-ci-reference.md](.agents/notes/implemented/process/2026-07-21-serial-cross-platform-ci-reference.md)
- [.agents/notes/implemented/process/2026-07-21-serial-cross-platform-ci-reference.zh.md](.agents/notes/implemented/process/2026-07-21-serial-cross-platform-ci-reference.zh.md)
- [.agents/notes/implemented/process/2026-07-26-ci-failover-runbook.i18n.yaml](.agents/notes/implemented/process/2026-07-26-ci-failover-runbook.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-26-ci-failover-runbook.md](.agents/notes/implemented/process/2026-07-26-ci-failover-runbook.md)
- [.agents/notes/implemented/process/2026-07-26-ci-failover-runbook.zh.md](.agents/notes/implemented/process/2026-07-26-ci-failover-runbook.zh.md)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.md)
- [.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md](.agents/notes/implemented/process/2026-07-27-worktree-local-lefthook.zh.md)
- [.agents/notes/implemented/process/2026-07-30-generated-third-party-notices.i18n.yaml](.agents/notes/implemented/process/2026-07-30-generated-third-party-notices.i18n.yaml)
- [.agents/notes/implemented/process/2026-07-30-generated-third-party-notices.md](.agents/notes/implemented/process/2026-07-30-generated-third-party-notices.md)
- [.agents/notes/implemented/process/2026-07-30-generated-third-party-notices.zh.md](.agents/notes/implemented/process/2026-07-30-generated-third-party-notices.zh.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.md)
- [.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md](.agents/notes/implemented/process/2026-08-08-native-windows-pull-request-ci.zh.md)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.i18n.yaml](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.md)
- [.agents/notes/implemented/process/2026-08-10-npm-release-sequences.zh.md](.agents/notes/implemented/process/2026-08-10-npm-release-sequences.zh.md)
- [.agents/notes/implemented/process/2026-10-20-weighted-approval-status-gate-with-check-run-label.i18n.yaml](.agents/notes/implemented/process/2026-10-20-weighted-approval-status-gate-with-check-run-label.i18n.yaml)
- [.agents/notes/implemented/process/2026-10-20-weighted-approval-status-gate-with-check-run-label.md](.agents/notes/implemented/process/2026-10-20-weighted-approval-status-gate-with-check-run-label.md)
- [.agents/notes/implemented/process/2026-10-20-weighted-approval-status-gate-with-check-run-label.zh.md](.agents/notes/implemented/process/2026-10-20-weighted-approval-status-gate-with-check-run-label.zh.md)
- [.github/review-ownership/README.md](.github/review-ownership/README.md)
- [.github/review-ownership/check-approval.mjs](.github/review-ownership/check-approval.mjs)
- [.github/review-ownership/check-approval.test.mjs](.github/review-ownership/check-approval.test.mjs)
- [.github/workflows/build-exe-for-python-sdk.yml](.github/workflows/build-exe-for-python-sdk.yml)
- [.github/workflows/ci-master.yml](.github/workflows/ci-master.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/pi-ai-provider-e2e.yml](.github/workflows/pi-ai-provider-e2e.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/release-vendor-publish.yml](.github/workflows/release-vendor-publish.yml)
- [.github/workflows/release-vendor.yml](.github/workflows/release-vendor.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sandbox.yml](.github/workflows/sandbox.yml)
- [.github/workflows/weighted-approval.yml](.github/workflows/weighted-approval.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [AGENTS.md](AGENTS.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/scripts/desktop-file-settings.mjs](apps/desktop/scripts/desktop-file-settings.mjs)
- [apps/desktop/tests/desktop-bundle-imports.spec.ts](apps/desktop/tests/desktop-bundle-imports.spec.ts)
- [apps/desktop/tsdown.config.ts](apps/desktop/tsdown.config.ts)
- [docs/development.i18n.yaml](docs/development.i18n.yaml)
- [docs/development.md](docs/development.md)
- [docs/development.zh.md](docs/development.zh.md)
- [lefthook.yml](lefthook.yml)
- [package.json](package.json)
- [packages/README.i18n.yaml](packages/README.i18n.yaml)
- [packages/README.md](packages/README.md)
- [packages/README.zh.md](packages/README.zh.md)
- [packages/experimental/README.i18n.yaml](packages/experimental/README.i18n.yaml)
- [packages/experimental/README.md](packages/experimental/README.md)
- [packages/experimental/README.zh.md](packages/experimental/README.zh.md)
- [packages/fs/fs-local/package.json](packages/fs/fs-local/package.json)
- [packages/host/directory-picker-native/package.json](packages/host/directory-picker-native/package.json)
- [packages/host/directory-picker-native/tsconfig.json](packages/host/directory-picker-native/tsconfig.json)
- [packages/host/directory-picker-native/tsdown.config.ts](packages/host/directory-picker-native/tsdown.config.ts)
- [packages/llm/llm-pi-ai/package.json](packages/llm/llm-pi-ai/package.json)
- [packages/llm/llm-pi-ai/tests/provider-apis.e2e.ts](packages/llm/llm-pi-ai/tests/provider-apis.e2e.ts)
- [packages/llm/llm-pi-ai/tests/sdk-options.spec.ts](packages/llm/llm-pi-ai/tests/sdk-options.spec.ts)
- [packages/sandbox/sandbox-local/tests/packed-install.e2e.ts](packages/sandbox/sandbox-local/tests/packed-install.e2e.ts)
- [packages/sandbox/sandbox-windows-acl/package.json](packages/sandbox/sandbox-windows-acl/package.json)
- [packages/session/session-persistence-jsonl/package.json](packages/session/session-persistence-jsonl/package.json)
- [packages/subprocess/subprocess-local/package.json](packages/subprocess/subprocess-local/package.json)
- [packages/subprocess/win32-process/package.json](packages/subprocess/win32-process/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/build.spec.ts](scripts/build.spec.ts)
- [scripts/build.ts](scripts/build.ts)
- [scripts/ci-compatible-selfhosted.spec.ts](scripts/ci-compatible-selfhosted.spec.ts)
- [scripts/ci-verified-download.sh](scripts/ci-verified-download.sh)
- [scripts/ci-verified-download.spec.ts](scripts/ci-verified-download.spec.ts)
- [scripts/ci-workflow.spec.ts](scripts/ci-workflow.spec.ts)
- [scripts/compile-referenced-projects.ts](scripts/compile-referenced-projects.ts)
- [scripts/cua-helper/build-inputs.spec.ts](scripts/cua-helper/build-inputs.spec.ts)
- [scripts/cua-helper/build-inputs.ts](scripts/cua-helper/build-inputs.ts)
- [scripts/cua-helper/package.ts](scripts/cua-helper/package.ts)
- [scripts/cua-helper/payload.spec.ts](scripts/cua-helper/payload.spec.ts)
- [scripts/cua-helper/payload.ts](scripts/cua-helper/payload.ts)
- [scripts/cua-helper/select-artifact.spec.ts](scripts/cua-helper/select-artifact.spec.ts)
- [scripts/cua-helper/select-artifact.ts](scripts/cua-helper/select-artifact.ts)
- [scripts/cua-helper/stage.ts](scripts/cua-helper/stage.ts)
- [scripts/cua-helper/verify-tarball.ts](scripts/cua-helper/verify-tarball.ts)
- [scripts/gen-third-party-notices.spec.ts](scripts/gen-third-party-notices.spec.ts)
- [scripts/gen-third-party-notices.ts](scripts/gen-third-party-notices.ts)
- [scripts/install-lefthook.mjs](scripts/install-lefthook.mjs)
- [scripts/install-lefthook.spec.ts](scripts/install-lefthook.spec.ts)
- [scripts/npm-platform.ts](scripts/npm-platform.ts)
- [scripts/prepare-ci-bubblewrap.sh](scripts/prepare-ci-bubblewrap.sh)
- [scripts/release/bump.ts](scripts/release/bump.ts)
- [scripts/release/families.spec.ts](scripts/release/families.spec.ts)
- [scripts/release/families.ts](scripts/release/families.ts)
- [scripts/release/pack.ts](scripts/release/pack.ts)
- [scripts/release/process.ts](scripts/release/process.ts)
- [scripts/release/publish.spec.ts](scripts/release/publish.spec.ts)
- [scripts/release/publish.ts](scripts/release/publish.ts)
- [scripts/release/tarball.ts](scripts/release/tarball.ts)
- [scripts/release/verify-packed-install.spec.ts](scripts/release/verify-packed-install.spec.ts)
- [scripts/release/verify-packed-install.ts](scripts/release/verify-packed-install.ts)
- [scripts/release/verify.ts](scripts/release/verify.ts)
- [scripts/run-gates.spec.ts](scripts/run-gates.spec.ts)
- [scripts/run-gates.ts](scripts/run-gates.ts)
- [scripts/tests/ci-release-selfhosted.spec.ts](scripts/tests/ci-release-selfhosted.spec.ts)
- [scripts/verify-runtime-closure.spec.ts](scripts/verify-runtime-closure.spec.ts)
- [scripts/wine-windows-gates.sh](scripts/wine-windows-gates.sh)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



The DeepSeek Harness (DSH) CI/CD infrastructure provides a multi-platform verification system driven by GitHub Actions workflows. It balances throughput, verification fidelity, and resource efficiency by orchestrating concurrent Linux and Windows jobs across hosted and self-hosted runner pools. Low-latency feedback loops are enforced via strict quality gates, including per-file test coverage, failover runners, and automated review/issue governance.

---

## Pipeline Architecture & Triggering

The primary CI orchestration is defined in `.github/workflows/ci.yml` `[.github/workflows/ci.yml:1-76]()`. Linux verification consolidates into concurrent runner jobs, while Windows verification uses dual-path execution consisting of Wine-based compatibility checks on Linux runners and native Windows tests on dedicated hosts.

- **Triggers:** The main validation workflow runs on pull requests (`pull_request` event) `[.github/workflows/ci.yml:3-4]()`.
- **Concurrency Control:** Executions are grouped by workflow and git reference (`${{ github.workflow }}-${{ github.ref }}`) `[.github/workflows/ci.yml:17-19]()`. Superseded runs are automatically cancelled to reduce runner queue congestion `[.github/workflows/ci.yml:14-19]()`.
- **Environment Settings:** `PRIMARY_NODE_VERSION` is pinned to `'24'` `[.github/workflows/ci.yml:9]()`, and `DSH_TELEMETRY_DISABLED` is set to `'1'` to prevent telemetry emission in CI `[.github/workflows/ci.yml:11-12]()`.

| Variable | Purpose |
| --- | --- |
| `PRIMARY_NODE_VERSION` | Fixed Node.js version (`24`) enforced across CI jobs `[.github/workflows/ci.yml:9]()` |
| `DSH_TELEMETRY_DISABLED` | Disables telemetry reporting inside tests and build artifacts (`1`) `[.github/workflows/ci.yml:11-12]()` |
| `DSH_CI_FAILOVER_LINUX` | Retargets Linux jobs onto self-hosted (`selfhosted`) or Blacksmith pools (`blacksmith`) `[.github/workflows/ci.yml:27-41]()` |
| `DSH_CI_FAILOVER_WINDOWS` | Switches native Windows jobs to internal self-hosted runner pools `[.github/workflows/ci.yml:39-40]()` |

Sources:
- `[.github/workflows/ci.yml:1-57]()`
- `[scripts/ci-workflow.spec.ts:47-54]()`

---

## Key CI Jobs & Execution Topology

Verification splits execution into distinct enterprise jobs that isolate static analysis, coverage partitions, and consumer builds. Workflow structure and active worker ceilings are asserted by `scripts/ci-workflow.spec.ts` `[scripts/ci-workflow.spec.ts:18-101]()`.

| Job | Platform | Functionality | Blocking for Merge |
| --- | --- | --- | --- |
| `publisher-isolated` | Linux / macOS | Validates isolated publisher package installation `[.github/workflows/ci.yml:22-57]()` | Yes `[scripts/ci-workflow.spec.ts:128]()` |
| `node-24` | Linux (16-core) | Static analysis, linting, typechecks, and docs verification `[.github/workflows/ci.yml:77-143]()` | Yes `[scripts/ci-workflow.spec.ts:126]()` |
| `node-24-coverage` | Linux (16-core) | Partitioned test execution enforcing 100% per-file coverage `[.github/workflows/ci.yml:144-154]()` | Yes `[scripts/ci-workflow.spec.ts:125]()` |

### Publisher Isolated Job (`publisher-isolated`)
- **Matrix Strategy:** Runs on both `linux` and `macos` using `max-parallel: 1` `[.github/workflows/ci.yml:23-27]()`.
- **Preflights & Installation:** Executes `node apps/desktop-publisher/tests/preinstall.mjs` before installing `@deepseek-ai/dsh-desktop-publisher` production dependencies with frozen lockfiles `[.github/workflows/ci.yml:44-53]()`.

### Linux Primary Job (`node-24`)
- **Runner:** Executes on `dsh-ubuntu-24-04-16core` (or failover pools) `[.github/workflows/ci.yml:79-84]()`.
- **Configuration:** Sets `DSH_GATE_CONCURRENCY=8` and `DSH_GATE_FAIL_FAST=1` to abort early on blocking failures `[.github/workflows/ci.yml:88-91]()`.
- **Execution:** Fetches full commit history (`fetch-depth: 0`) and runs `pnpm run check:ci:static` `[.github/workflows/ci.yml:99-142]()`.

Sources:
- `[.github/workflows/ci.yml:22-154]()`
- `[scripts/ci-workflow.spec.ts:18-135]()`

---

## Gate Orchestration (`scripts/run-gates.ts`)

The gate orchestrator `scripts/run-gates.ts` manages aggregate execution modes, dependency resolution, and process diagnostics `[scripts/run-gates.ts:1-6]`.

- **Modes:** Defines explicit execution aggregates such as `ci-primary`, `ci-static`, `ci-coverage`, `ci-unit`, `ci-bench`, and `check-all` `[scripts/run-gates.ts:19-39]()`.
- **Scheduler:** Executes registered `Gate` definitions using `runAggregate()` and `runGates()`, respecting worker concurrency limits set by `DSH_GATE_CONCURRENCY` `[scripts/run-gates.ts:130-141]()`.
- **Fail-Fast:** When `DSH_GATE_FAIL_FAST=1` or `cliGateOptions()` is invoked with `failFast: true`, the scheduler aborts pending tasks and cleans up child processes upon the first blocking failure `[scripts/run-gates.ts:136-156]()`.

Sources:
- `[scripts/run-gates.ts:1-180]()`
- `[scripts/run-gates.spec.ts:1-182]()`

---

## Wine and Native Windows Gates

`vitest.config.ts` partitions test execution across platforms, isolating environment-specific suites:

- **Platform Exclusions:** Platform-conditional arrays filter out suites that require POSIX shells or Unix sockets when running natively on Windows (`windowsUnsupportedPackages`, `windowsUnsupportedTests`) `[vitest.config.ts:24-64]()`.
- **Coverage Exclusions:** Excludes native Windows-only dynamic libraries (e.g., `sandbox-windows-acl`) and isolated child-process runners from Linux per-file coverage requirements `[vitest.config.ts:77-120]()`.
- **Wine Gates:** `scripts/wine-windows-gates.sh` executes Windows test suites inside a Wine container wrapper when verifying compatibility locally `[package.json:99]()`.

Sources:
- `[vitest.config.ts:1-126]()`
- `[package.json:99-101]()`

---

## Failover and Resilience Runbook

Failover is implemented via repository variables to handle interruptions in hosted runner availability.

- **Linux Failover (`DSH_CI_FAILOVER_LINUX`):** Setting this repository variable to `'selfhosted'` routes Linux jobs (`node-24`, `node-24-coverage`, `node-24-consumers`) to the `vm-backup` pool `[.github/workflows/ci.yml:27-34, 80-84]()`. Setting it to `'blacksmith'` routes jobs to Blacksmith's hosted runners `[.github/workflows/ci.yml:30, 80]()`.
- **Windows Failover (`DSH_CI_FAILOVER_WINDOWS`):** Retargets native Windows execution to internal standby infrastructure.
- **Standby Validation:** Master push pipelines continuously run serial selfhosted standby lanes to guarantee failover pool readiness `[.github/workflows/ci.yml:74-76]()`.

Sources:
- `[.github/workflows/ci.yml:27-76]()`

---

## Release and Publish Workflows

Publishing and distribution are handled by specialized GitHub Actions workflows:

- **Official Builds:** Workflows like `release.yml` invoke `pnpm run build:official` or `pnpm run build:artifacts --profile official` to compile verified binaries `[package.json:21-25]()`.
- **Vendor Libraries:** Reference libraries are compiled via `pnpm run build:lib:host` `[package.json:27]()`.
- **Python SDK Executable Builder (`build-exe-for-python-sdk.yml`):** Orchestrates a multi-stage workflow consisting of `plan`, `sdk-wheel`, and a matrix-driven `build` job to produce standalone Python SDK executables `[scripts/ci-workflow.spec.ts:75-90]()`.

Sources:
- `[package.json:21-51]()`
- `[scripts/ci-workflow.spec.ts:75-91]()`

---

## Lefthook Hooks and Local Quality Gates

Local hooks enforce style, linter, and type checks before code is committed or pushed.

- **Hook Installation:** During `pnpm install`, `scripts/install-lefthook.mjs` configures worktree-local Lefthook hooks `[docs/development.md:33-35]()`. If required, hooks can be re-installed manually via `node scripts/install-lefthook.mjs` `[docs/development.md:39-43]()`.
- **Configuration:** `lefthook.yml` maps git lifecycle events (such as `pre-commit` and `pre-push`) to linter and typecheck commands.

Sources:
- `[docs/development.md:33-44]()`
- `[lefthook.yml]()`

---

## Third-Party Notices Generation

The pipeline ensures legal compliance and dependency transparency through automated notice verification.

- **Generator:** `scripts/gen-third-party-notices.ts` compiles direct dependencies, runtime npm closures, and vendored code licenses into `THIRD_PARTY_NOTICES.md` `[THIRD_PARTY_NOTICES.md:1-10]()`.
- **Test Assertion:** `scripts/gen-third-party-notices.spec.ts` enforces that committed documentation matches generated outputs during CI check runs `[THIRD_PARTY_NOTICES.md:8]()`.

Sources:
- `[THIRD_PARTY_NOTICES.md:1-15]()`
- `[scripts/gen-third-party-notices.ts]()`
- `[scripts/gen-third-party-notices.spec.ts]()`

---

## Issue and Review-Ownership Automation

Repository governance is maintained via automated test suites located in `.github/review-ownership/` and `.github/issue-management/`.

- **Approval Policy Tests:** `pnpm test:approval-policy` executes `check-approval.test.mjs`, `blame-ownership.test.mjs`, and `author-weight.test.mjs` to validate review ownership `[package.json:70]()`.
- **Issue Policy Tests:** `pnpm test:issue-management` runs `policy.test.mjs` to ensure issue triage and labelling conform to repository rules `[package.json:71]()`.

Sources:
- `[package.json:70-72]()`

---

## Natural Language to Code Entity Mapping Diagrams

Diagram 1: Pipeline Job to Gate Orchestrator Mapping
```mermaid
graph TD
  publisherIsolatedJob["publisherIsolatedJob"] -->|"RunsPreflights"| preinstallScript["apps/desktop-publisher/tests/preinstall.mjs"]
  node24Job["node24Job"] -->|"Invokes"| runAggregateFunc["runAggregate()"]
  gateRunner["gateRunner"] -->|"Executes"| gatesForMode["gatesForMode()"]
  vitestRunner["vitestRunner"] -->|"AppliesFilters"| vitestConfig["vitest.config.ts"]

  subgraph "Code Entity Space"
    preinstallScript
    runAggregateFunc
    gatesForMode
    vitestConfig
  end

  style publisherIsolatedJob stroke-width: 2px
  style node24Job stroke-width: 2px
  style gateRunner stroke-width: 2px
  style vitestRunner stroke-width: 2px
  style preinstallScript stroke-width: 2px
  style runAggregateFunc stroke-width: 2px
  style gatesForMode stroke-width: 2px
  style vitestConfig stroke-width: 2px
```
Sources:
- `[.github/workflows/ci.yml:44-46]()`
- `[scripts/run-gates.ts:116-141]()`
- `[vitest.config.ts:1-126]()`

Diagram 2: CI Configuration and Scripts to Implementation Modules
```mermaid
graph LR
  ciWorkflow[".github/workflows/ci.yml"] -->|"SpawnsJobs"| ciJobMap["node-24, node-24-coverage"]
  ciSpec[".github/scripts/ci-workflow.spec.ts"] -->|"AssertsInvariants"| workflowJobFn["workflowJob()"]
  noticeScript["scripts/gen-third-party-notices.ts"] -->|"Generates"| noticesFile["THIRD_PARTY_NOTICES.md"]
  packageConfig["package.json"] -->|"DefinesGates"| checkCiStatic["check:ci:static"]

  subgraph "Code Entity Space"
    workflowJobFn
    noticesFile
    checkCiStatic
  end

  style ciWorkflow stroke-width: 2px
  style ciSpec stroke-width: 2px
  style noticeScript stroke-width: 2px
  style packageConfig stroke-width: 2px
  style workflowJobFn stroke-width: 2px
  style noticesFile stroke-width: 2px
  style checkCiStatic stroke-width: 2px
```
Sources:
- `[.github/workflows/ci.yml:77-154]()`
- `[scripts/ci-workflow.spec.ts:17-45]()`
- `[package.json:91]()`
- `[scripts/gen-third-party-notices.ts]()`

---

## Summary

The DeepSeek Harness CI/CD pipeline enforces high-reliability software delivery through:
- Multi-platform GitHub Actions workflows with concurrency cancellation `[.github/workflows/ci.yml:14-19]()`.
- Partitioned per-file 100% test coverage checks `[scripts/run-gates.ts:130-141]()`.
- Configurable failover pools for Linux and Windows runners `[.github/workflows/ci.yml:27-41]()`.
- Programmatic gate scheduling via `scripts/run-gates.ts` `[scripts/run-gates.ts:1-180]()`.
- Integrated release packaging, Lefthook pre-commit protection, automated third-party notice generation, and review governance `[package.json:70-72]()`.

Sources:
- `[.github/workflows/ci.yml:1-154]()`
- `[scripts/run-gates.ts:1-180]()`
- `[package.json:21-72]()`

---

# Page: Performance Benchmarks & Budgets

# Performance Benchmarks & Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.i18n.yaml](.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.i18n.yaml)
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md](.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md)
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.zh.md](.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.zh.md)
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.i18n.yaml](.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.i18n.yaml)
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md](.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md)
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.zh.md](.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.zh.md)
- [.agents/notes/implemented/testing/2026-10-07-scaled-benchmark-report.i18n.yaml](.agents/notes/implemented/testing/2026-10-07-scaled-benchmark-report.i18n.yaml)
- [.agents/notes/implemented/testing/2026-10-07-scaled-benchmark-report.md](.agents/notes/implemented/testing/2026-10-07-scaled-benchmark-report.md)
- [.agents/notes/implemented/testing/2026-10-07-scaled-benchmark-report.zh.md](.agents/notes/implemented/testing/2026-10-07-scaled-benchmark-report.zh.md)
- [benchmarks/AGENTS.md](benchmarks/AGENTS.md)
- [benchmarks/active-stream-reconnect/README.i18n.yaml](benchmarks/active-stream-reconnect/README.i18n.yaml)
- [benchmarks/active-stream-reconnect/README.md](benchmarks/active-stream-reconnect/README.md)
- [benchmarks/active-stream-reconnect/README.zh.md](benchmarks/active-stream-reconnect/README.zh.md)
- [benchmarks/active-stream-reconnect/reconnect.bench.client.ts](benchmarks/active-stream-reconnect/reconnect.bench.client.ts)
- [benchmarks/conversation-fold/conversation-fold.bench.client.ts](benchmarks/conversation-fold/conversation-fold.bench.client.ts)
- [benchmarks/conversation-fold/conversation-fold.worker.client.ts](benchmarks/conversation-fold/conversation-fold.worker.client.ts)
- [benchmarks/long-session-browser/README.i18n.yaml](benchmarks/long-session-browser/README.i18n.yaml)
- [benchmarks/long-session-browser/README.md](benchmarks/long-session-browser/README.md)
- [benchmarks/long-session-browser/README.zh.md](benchmarks/long-session-browser/README.zh.md)
- [benchmarks/long-session-browser/long-session.bench.ts](benchmarks/long-session-browser/long-session.bench.ts)
- [benchmarks/long-session-browser/synthetic-history.ts](benchmarks/long-session-browser/synthetic-history.ts)
- [benchmarks/session-corpus/projection-list.bench.ts](benchmarks/session-corpus/projection-list.bench.ts)
- [benchmarks/session-open/session-open.bench.ts](benchmarks/session-open/session-open.bench.ts)
- [benchmarks/session-open/synthetic-released-v0-session.ts](benchmarks/session-open/synthetic-released-v0-session.ts)
- [benchmarks/support/machine-profiles.ts](benchmarks/support/machine-profiles.ts)
- [benchmarks/support/scaling-report.ts](benchmarks/support/scaling-report.ts)
- [benchmarks/terminal-io/terminal-io.bench.ts](benchmarks/terminal-io/terminal-io.bench.ts)
- [vitest.bench.config.ts](vitest.bench.config.ts)

</details>



This page documents the performance benchmark suites and budgets implemented in the DeepSeek Harness (`dsh`) codebase, primarily under the `benchmarks/` workspace. It covers benchmark categories including backend agent continuation, session opening, conversation folding, and frontend long-session browser interaction. This page also explains the architecture of the benchmark infrastructure, the performance gate enforcement, and the frontend performance budgets including the session-open performance gate.

---

## 1. Purpose and Scope

The DeepSeek Harness project includes several explicit benchmark suites measuring key user-path performance scenarios in isolation and under CI. These benchmarks quantify runtime and resource usage of backend and frontend components relating to user interaction with Sessions, Agents, and Conversations.

- **Backend benchmarks**: Validate efficient handling of long session histories, cold tool-heavy agent continuation, and catalog processing [benchmarks/AGENTS.md:1-18]().
- **Session open benchmarks**: Critical CI gate enforcing that large Sessions can open within strict time and memory budgets [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:7-15]().
- **Conversation fold benchmarks**: Measure folding (reduction) of large conversation histories for display or processing [benchmarks/session-open/session-open.bench.ts:32-33]().
- **Frontend long-session browser benchmarks**: Measure browser rendering and responsiveness in interactive conversation use cases including streaming replies and pagination [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:13-19]().

Budgets are established as upper bounds on timing, heap retention, and other memory metrics and are enforced within CI to prevent regressions.

Sources:
- [benchmarks/AGENTS.md:1-18]()
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:7-15]()
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:13-19]()

---

## 2. Benchmarks Overview and Workspace Layout

All benchmark code and related fixtures reside under the top-level `benchmarks/` directory, grouped by scenario:

- `agent-continuation/`: Benchmarks backend Agent continuation performance involving large histories, tool pipelines, and catalog processing [benchmarks/AGENTS.md:1-18]().
- `session-open/`: Benchmarks the performance of opening large Session persistence data, including migration, reading, Session state restoration, and data projections [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:27-31]().
- `conversation-fold/`: Measures folding performance of large conversation histories via the real `ConversationNodeAssembler` and chat definitions in Node.js [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:32]().
- `long-session-browser/`: Executes a Chromium-based browser workflow measuring interactive performance of opening, navigating, and interacting with long conversation sessions in the real UI [benchmarks/long-session-browser/long-session.bench.ts:28-32]().
- `active-stream-reconnect/`: Measures production client folding when a reconnect carries an unfinished reasoning prefix [benchmarks/active-stream-reconnect/README.md:1-6]().

Key design points:
- Backend benchmarks run on compiled JavaScript under plain Node without `NODE_OPTIONS` or TypeScript runtime overhead [benchmarks/AGENTS.md:7]().
- Frontend benchmarks run with Playwright against fully built Web app bundles in headless Chromium [benchmarks/long-session-browser/long-session.bench.ts:5-9]().
- Each benchmark spawns fresh child processes or browser instances per sample to avoid state leakage [benchmarks/AGENTS.md:10]().
- Measurements include wall-clock time endpoints, forced GC and heap snapshots, and memory RSS metrics [benchmarks/AGENTS.md:10-11]().

Sources:
- [benchmarks/AGENTS.md:1-18]()
- [benchmarks/long-session-browser/long-session.bench.ts:1-33]()
- [benchmarks/active-stream-reconnect/README.md:1-7]()
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:27-32]()

---

## 3. Agent Continuation Benchmarks

### 3.1 Purpose

The `agent-continuation` benchmark suite measures backend performance of resuming Agents with large session histories and tool execution workflows, including discovering inactive fork child Agents without reliance on network or real users [benchmarks/AGENTS.md:1-18]().

### 3.2 Implementation Details

- Synthetic workloads seed persistent data directories with Sessions of 100+ turns and tool calls to create realistic load [benchmarks/AGENTS.md:9]().
- Benchmark workers run via `runBuiltBenchmarkWorker()` which spawns isolated Node child processes [benchmarks/AGENTS.md:7]().
- Timings recorded include scenarios like request history, catalog processing, and tool continuation.
- Budgets enforce strict CPU time ceilings and retained heap limits after forced garbage collection [benchmarks/AGENTS.md:10-11]().

### 3.3 Data Flow and Key Entities

Title: "Agent Continuation Execution Flow"
```mermaid
sequenceDiagram
  participant Vitest as "VitestTestRunner"
  participant Main as "MainBenchmarkThread"
  participant Worker as "BenchmarkWorkerSubprocess"
  
  Vitest->>Main: "Invoke agent-continuation suite"
  Main->>Worker: "Spawn worker process via runBuiltBenchmarkWorker"
  Worker->>CoreAPIs: "Run synthetic Agent continuation workload"
  Worker-->>Main: "Report timing and heap metrics"
  Main-->>Vitest: "Assert metrics within budgets"
```
Sources:
- [benchmarks/AGENTS.md:1-18]()

---

## 4. Session Open Benchmarks and Performance Gate

### 4.1 Purpose

This suite benchmarks the time and memory costs of opening large Sessions from disk, including migrating from earlier formats, reading persistence stores, restoring Session state, and constructing client-visible data projections [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:7-9]().

It is a required CI gate preventing regressions that might increase first-open times from ~35 ms to multiple seconds on large 127,400-event synthetic logs [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:7-9]().

### 4.2 Benchmark Description

- Uses synthetic released-v0 session data with 127,400 logical events constructed deterministically [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:19]().
- Benchmarks two lifecycle points: `first-open` (includes migration and initial read) and `post-upgrade-reopen` (simulates subsequent open reading migrated data without migration overhead) [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:20-22]().
- Measures timings for `openMs`, `readMs`, `sessionRestoreMs`, and `projectionMs` individually [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:28-29]().

### 4.3 Data Flow Diagram

Title: "Session Open Persistence Data Flow"
```mermaid
graph TD
  FS["FileSystemSessionData"] -->|Reads| SP["JsonlSessionPersistence.open"]
  SP --> SH["SessionHandle.read"]
  SH --> SR["Session.restore"]
  SR --> PC["ProjectionConstruction"]
  PC --> UI["UIAndAgentAPIs"]
```
Sources:
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:7-32]()
- [benchmarks/session-open/session-open.bench.ts:1-35]()

---

## 5. Conversation Fold Benchmarks

### 5.1 Purpose

Measure efficiency in folding large conversation histories to reduce data size for UI rendering and processing [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:32]().

### 5.2 Implementation Details

- Uses the real `ConversationNodeAssembler` and full Chat Definition to fold conversation chat history [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:32]().
- Benchmarks fold both small and large V2 history windows for accurate scaling measurement [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:32]().
- Runs in Node.js without UI rendering to isolate computation time [benchmarks/AGENTS.md:7]().

Sources:
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:32]()
- [benchmarks/AGENTS.md:7]()

---

## 6. Frontend Long-Session Browser Benchmarks and Budgets

### 6.1 Purpose

Validate browser responsiveness and rendering performance during realistic user workflows involving long conversation opening, older-page pagination, Trajectory activation, chat return, streamed partial replies, and trusted draft typing [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:13-17]().

### 6.2 Implementation Details

- Runs fully built Web shell artifacts loaded in headless Chromium via Playwright [benchmarks/long-session-browser/long-session.bench.ts:5-9]().
- Sequential workflow involves cold open, older page navigation to nine earlier pages, trajectory activation, chat return, and paced, trusted keyboard reply entry [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:13-17]().
- Input dataset contains 240 closed turns, 40 tool results, 20 code fences, mixed language prose, and reasoning events [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:17]().

### 6.3 Data Flow Diagram

Title: "Browser Workflow Architecture and Execution"
```mermaid
graph LR
  subgraph BrowserWorkflow["Browser Workflow"]
    Chromium["chromium.launch"]
    WebShell["launchWebScaffold"]
    SyntheticInput["syntheticHistory"]
    UIRendering["ConversationRootAndChatView"]
    PerfCapture["performance.now"]
    Vitest["vitest.bench.config.ts"]
  
    Chromium --> WebShell
    WebShell --> SyntheticInput
    SyntheticInput --> UIRendering
    UIRendering --> PerfCapture
    PerfCapture --> Vitest
  end
```
Sources:
- [benchmarks/long-session-browser/long-session.bench.ts:1-120]()
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:13-19]()

---

## 7. Performance Gate Enforcement and CI Integration

- Benchmarks run in a dedicated CI job on Linux hosted runners [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:15]().
- Enforce median timing and heap budgets calibrated from reference hardware and prior CI data [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:40]().
- Vitest runs each benchmark file independently, launching multiple fresh-process samples per test to ensure isolation [benchmarks/AGENTS.md:10]().
- Forced garbage collection before and after measurement isolates heap used by live Session data from transient allocations [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:36]().

Sources:
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:15-40]()
- [benchmarks/AGENTS.md:10-18]()

---

## 8. Glossary: Natural Language Terms to Code Entities

These diagrams bridge user-facing concepts to concrete code entities and benchmark files across the benchmark suites.

Title: "Concept to Code Mapping Part 1"
```mermaid
graph LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    LS["LargeSessionOpen"]
    AC["AgentContinuation"]
    CF["ConversationFold"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    SOBench["sessionOpenBench"]
    SOWorker["sessionOpenWorker"]
    ACB["agentContinuationBench"]
    CFBench["conversationFoldBench"]
  end

  LS --- SOBench
  SOBench --- SOWorker
  AC --- ACB
  CF --- CFBench
```

Title: "Concept to Code Mapping Part 2"
```mermaid
graph LR
  subgraph NaturalLanguageSpace2["Browser & Reconnect Space"]
    LB["LongBrowserSession"]
    AR["ActiveReconnect"]
  end

  subgraph CodeEntitySpace2["Browser & Worker Entity Space"]
    LSBench["longSessionBrowserBench"]
    ARBench["reconnectBench"]
    WebScaffold["launchWebScaffold"]
  end

  LB --- LSBench
  LSBench --- WebScaffold
  AR --- ARBench
```
Sources:
- [benchmarks/session-open/session-open.bench.ts:1-30]()
- [benchmarks/long-session-browser/long-session.bench.ts:1-35]()

---

## 9. Summary Table of Benchmarks and Budgets

| Benchmark Suite | Context | Environment | Key Metrics | Typical Budget (Median) |
|---|---|---|---|---|
| Agent Continuation | Backend agent resume | Node.js workers | CPU time (ms), heap retention (MB) | ~900 ms for continuation, ~23 MB heap |
| Session Open | Large Session disk open | Node.js workers | `openMs`, `readMs`, `sessionRestoreMs`, `projectionMs` | ~550 ms (first-open `openMs`), 63 ms (current generation `openMs`), 20 ms (read), 60 ms (restore), 35 ms (projection) |
| Conversation Fold | Conversation folding in Node | Node.js client files | Fold time (ms) | 40 ms (absolute), 3.125x delta scaling |
| Long-Session Browser | Browser rendering & input | Headless Chromium | Wall time, main thread tasks, typing latency | 1125 ms (open), 875 ms (slowest page), 650 ms (trajectory), 2750 ms (first reply) |
| Active Reconnect | Client stream reconstruction | Node.js child workers | Replacement time (ms), retained heap (MiB) | 40 ms (replacement), 30 MiB (heap) |

Sources:
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:27-37]()
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:65-75]()

---

## 10. Further Reading

- Backend continuation benchmarks and infrastructure: `benchmarks/agent-continuation/README.md`
- Session open CI gate and detailed benchmarks: [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:1-125]()
- Frontend browser performance budgets and workflow: [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:1-107]()

Sources:
- [benchmarks/AGENTS.md:1-18]()
- [.agents/notes/implemented/testing/2026-09-04-session-open-performance-gate.md:1-125]()
- [.agents/notes/implemented/testing/2026-09-06-frontend-performance-budgets.md:1-107]()

---

# Page: Documentation & Internationalization

# Documentation & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/cookbook/adding-a-package.i18n.yaml](docs/cookbook/adding-a-package.i18n.yaml)
- [docs/cookbook/adding-a-package.md](docs/cookbook/adding-a-package.md)
- [docs/cookbook/adding-a-package.zh.md](docs/cookbook/adding-a-package.zh.md)
- [docs/cookbook/adding-a-vendored-package.i18n.yaml](docs/cookbook/adding-a-vendored-package.i18n.yaml)
- [docs/cookbook/adding-a-vendored-package.zh.md](docs/cookbook/adding-a-vendored-package.zh.md)
- [docs/glossary.i18n.yaml](docs/glossary.i18n.yaml)
- [docs/glossary.md](docs/glossary.md)
- [docs/glossary.zh.md](docs/glossary.zh.md)
- [docs/testing.i18n.yaml](docs/testing.i18n.yaml)
- [docs/testing.md](docs/testing.md)
- [docs/testing.zh.md](docs/testing.zh.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [scripts/doc-budgets.manifest.json](scripts/doc-budgets.manifest.json)

</details>



The DeepSeek Harness (`dsh`) documentation system is designed for a bilingual environment supporting collaboration between human engineers and AI agents. It enforces a rigorous **Bilingual Pairing contract** and incorporates automated quality gates, ensuring that all technical documentation, type declarations, and translations remain consistent and accurate throughout development [docs/i18n/README.md:1-5]().

This parent page provides a high-level overview of the main components of the documentation system: bilingual pairing, type equivalence verification, the VitePress doc site, and the use of agent notes as canonical records. Detailed explanations and technical specifics reside in linked child pages [docs/AGENTS.md:1-4]().

Sources: [docs/i18n/README.md:1-5](), [docs/AGENTS.md:1-4]()

---

## Bilingual Documentation & Translation Pairing

DeepSeek Harness maintains all in-scope documentation (including READMEs, architecture files, and Agent Notes) strictly in two languages: English and Simplified Chinese. Both languages have equal authority; a document may originate in either language and the counterpart is translated accordingly [docs/i18n/README.md:9-10](). The bilingual pairing consists of a *triplet* of files in the same directory [docs/i18n/README.md:10-10]():

- The English source: `foo.md` [docs/i18n/README.md:10-10]()
- Its Chinese counterpart: `foo.zh.md` [docs/i18n/README.md:10-10]()
- A consistency record: `foo.i18n.yaml` [docs/i18n/README.md:10-10]()

This triplet ensures that both language versions say exactly the same thing, preserving the document’s structure and semantic integrity [docs/i18n/README.md:11-12](). The `.i18n.yaml` consistency record stores Git blob hashes of each side’s content from the last confirmed state to detect out-of-sync translations [docs/i18n/README.md:13-18](). A custom Git merge driver (`scripts/translation-pairing-git.ts`) automates conflict resolution for these records with three-way merges over the recorded blobs [scripts/translation-pairing-git.ts:1-10]().

Structural checks in `scripts/verify-translation-pairing.ts` ensure strict equivalence of headings, list items, table dimensions, link targets, and byte-identical fenced code blocks between language pairs [docs/i18n/README.md:26-27](). Additionally, the agent skill `dsh-translate-docs` supports minimal, patch-based bilingual updates [.agents/skills/dsh-translate-docs/SKILL.md:20-30]().

### Diagram: Bilingual Pairing Workflow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN["EnglishSource_foo_md"]
        CN["ChineseCounterpart_foo_zh_md"]
        TERM["Terminology_docs_i18n_terminology_md"]
    end

    subgraph "Code_Entity_Space"
        VERIFY["scripts_verify_translation_pairing_ts"]
        RECORD["foo_i18n_yaml"]
        GITBLOB["refs_dsh_translation_pairing_snapshots"]
        MERGEDRIVER["scripts_translation_pairing_git_ts"]
        SKILL["dsh_translate_docs_skill"]
    end

    EN <--> VERIFY
    CN <--> VERIFY
    TERM -.-> VERIFY
    VERIFY --> RECORD
    RECORD --> GITBLOB
    MERGEDRIVER -- "resolves conflicts" --> RECORD
    SKILL -- "generates briefs" --> EN
    SKILL -- "generates briefs" --> CN
```
Sources: [docs/i18n/README.md:9-27](), [docs/i18n/terminology.md:1-10](), [.agents/skills/dsh-translate-docs/SKILL.md:20-30](), [scripts/verify-translation-pairing.ts:1-11](), [scripts/translation-pairing-git.ts:1-10]()

For details, see [Bilingual Documentation & Translation Pairing](#9.1).

---

## Type Equivalence & Documentation Verification Gates

To maintain accurate, up-to-date documentation tightly coupled to the code, `dsh` employs *Type Equivalence* gates. Developers embed TypeScript declarations directly in Markdown files as fenced code blocks tagged with attributes like `ts type-equiv` or `ts public-api` [docs/AGENTS.md:42-42](). The script `scripts/doc-typecheck.ts` continuously checks that these snippets exactly match authoritative workspace declarations from the coordinated build, preventing documentation drift [scripts/doc-typecheck.ts:1-127]().

Additional verification tools enforce quality and structural correctness:
- **Wordcount budgets** in `scripts/doc-budgets.manifest.json` limit file lengths to avoid excessive verbosity [scripts/doc-budgets.manifest.json:1-9]().
- **Markdown verification scripts** (`verify-md-links`, `verify-md-wrap`, and `verify-md-mermaid`) check links, line wraps, and diagram correctness [docs/i18n/README.md:27-27]().
- **Publint-all** aggregates all these checks alongside linting.

The entire documentation corpus is projected into a bilingual VitePress website using `website/docs.ts` and `scripts/project-doc-site.ts` [website/docs.ts:1-44](), [scripts/project-doc-site.ts:1-17]().

### Diagram: Documentation Verification & Site Build Pipeline
```mermaid
graph TD
    subgraph "Markdown_Sources"
        MD["MarkdownFiles_md_zh_md"]
        TSB["ts_type_equiv_Fence_Blocks"]
    end

    subgraph "Verification_And_Projection"
        VTE["scripts_doc_typecheck_ts"]
        VMD["verify_md_links_ts"]
        PDS["scripts_project_doc_site_ts"]
        MANIFEST["website_docs_ts"]
    end

    subgraph "Build_Output"
        VITE["VitePressSite_dist"]
        PUBLINT["publint_all_gate"]
    end

    MD --> VMD
    MD --> MANIFEST
    TSB --> VTE
    MANIFEST --> PDS
    PDS --> VITE
    VMD --> VITE
    PUBLINT --> VMD
    PUBLINT --> VTE
```
Sources: [website/docs.ts:1-44](), [scripts/project-doc-site.ts:1-17](), [scripts/verify-translation-pairing.ts:22-33](), [scripts/doc-typecheck.ts:1-127](), [docs/i18n/README.md:27-27](), [scripts/doc-budgets.manifest.json:1-9]()

For details, see [Type Equivalence & Doc Verification Gates](#9.2).

---

## Documentation Tiers and Agent Notes

The `dsh` documentation system uses a clear and precise stratification of content types to avoid duplication and confusion—maintaining exactly one authoritative home per fact or contract [docs/AGENTS.md:16-16]().

| Tier | Purpose | File/Path |
|---|---|---|
| **Standing Orders** | Essential rules for agent behavior across all sessions | `docs/AGENTS.md` [docs/AGENTS.md:1-21]() |
| **Architecture Docs** | Conceptual overviews of seams, loops, and core packages | `docs/architecture.md` [docs/AGENTS.md:23-23]() |
| **Terminology Source**| Centralized bilingual terminology definitions and style conventions | `docs/i18n/terminology.md` |
| **Agent Notes** | Authoritative records of implemented and proposed decisions, rationale | `.agents/notes/` directory [docs/AGENTS.md:25-25]() |
| **Package Contracts** | Configuration semantics and README for individual packages | `packages/**/README.md` [docs/AGENTS.md:31-31]() |
| **Website Manifest** | Structured manifest controlling docs published to the bilingual site | `website/docs.ts` [website/docs.ts:1-44]() |

Agent Notes are themselves bilingual paired documents that serve as formal, trackable decisions and history logs for the project’s design and implementation rationale [docs/AGENTS.md:25-25]().

Sources: [docs/AGENTS.md:16-32](), [docs/i18n/README.md:5-5]()

---

## Summary Diagram: Bridging Natural Language & Code Spaces across the Doc System
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN_SRC["EnglishSource_md"]
        CN_SRC["ChineseSource_zh_md"]
        AGNT_NOTE["AgentNote_md"]
        TERM_DICT["TerminologyDictionary_terminology_md"]
    end

    subgraph "Code_Verification_Tools"
        VERIFY_PAIR["scripts_verify_translation_pairing_ts"]
        VERIFY_TYPE["scripts_doc_typecheck_ts"]
        VERIFY_MD["verify_md_links_ts"]
        PUBLINT["publint_all_gate"]
    end

    subgraph "Consistency_Records_And_Git"
        I18N_YAML["foo_i18n_yaml"]
        TYPE_FENCE["ts_type_equiv_Blocks"]
        GIT_BLOBS["refs_dsh_translation_pairing_snapshots"]
    end

    subgraph "Doc_Site_Projection"
        DOC_MANIFEST["website_docs_ts"]
        DOC_PROJECT["scripts_project_doc_site_ts"]
        VITEPRESS_SITE["VitePressSite_dist"]
    end

    EN_SRC ---|paired_with| CN_SRC
    EN_SRC -.-> TERM_DICT
    CN_SRC -.-> TERM_DICT
    AGNT_NOTE ---|bilingual_pairing| I18N_YAML

    EN_SRC --> VERIFY_PAIR
    CN_SRC --> VERIFY_PAIR
    VERIFY_PAIR --> I18N_YAML
    I18N_YAML --> GIT_BLOBS

    TYPE_FENCE --> VERIFY_TYPE
    EN_SRC --> TYPE_FENCE

    EN_SRC --> VERIFY_MD
    CN_SRC --> VERIFY_MD

    VERIFY_PAIR --> DOC_MANIFEST
    VERIFY_TYPE --> DOC_MANIFEST
    VERIFY_MD --> DOC_MANIFEST

    DOC_MANIFEST --> DOC_PROJECT
    DOC_PROJECT --> VITEPRESS_SITE

    PUBLINT --> VERIFY_TYPE
    PUBLINT --> VERIFY_MD
    PUBLINT --> VERIFY_PAIR
```
Sources: [docs/i18n/README.md:9-39](), [docs/i18n/terminology.md:1-154](), [docs/AGENTS.md:16-45](), [scripts/verify-translation-pairing.ts:1-45](), [scripts/translation-pairing-git.ts:1-10](), [scripts/doc-budgets.manifest.json:1-9](), [scripts/project-doc-site.ts:1-17](), [website/docs.ts:1-44](), [.agents/skills/dsh-translate-docs/SKILL.md:20-30]()

---

## Child Pages for Deep Dive

- [Bilingual Documentation & Translation Pairing](#9.1) — Explore the `.i18n.yaml` sidecar format, the detailed `verify-translation-pairing` gate mechanics, the custom Git merge driver for paired docs, translation rules and style guides, and the `dsh-translate-docs` agent skill workflow [docs/i18n/README.md:1-45]().
- [Type Equivalence & Doc Verification Gates](#9.2) — Learn about type equivalence checks via `scripts/doc-typecheck.ts` which ensures embedded TypeScript declarations remain equivalent to source; doc budgets and linting; Markdown verification tools; and the VitePress documentation site build process [script/doc-typecheck.ts:1-127]().
- [User Guides & Cookbooks](#9.3) — Discover the end-user documentation sets including user guides for providers and development, plus practical cookbook-style recipes for adding packages, tools, and vendored dependencies [docs/AGENTS.md:28-30]().

Sources: [docs/AGENTS.md:28-44](), [docs/i18n/README.md:1-45]()

---

# Page: Bilingual Documentation & Translation Pairing

# Bilingual Documentation & Translation Pairing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dsh-translate-docs/SKILL.md](.agents/skills/dsh-translate-docs/SKILL.md)
- [README.i18n.yaml](README.i18n.yaml)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/i18n/README.i18n.yaml](docs/i18n/README.i18n.yaml)
- [docs/i18n/README.md](docs/i18n/README.md)
- [docs/i18n/README.zh.md](docs/i18n/README.zh.md)
- [docs/i18n/style-samples.md](docs/i18n/style-samples.md)
- [docs/i18n/terminology.md](docs/i18n/terminology.md)
- [docs/i18n/translation-rules.i18n.yaml](docs/i18n/translation-rules.i18n.yaml)
- [docs/i18n/translation-rules.md](docs/i18n/translation-rules.md)
- [docs/i18n/translation-rules.zh.md](docs/i18n/translation-rules.zh.md)
- [scripts/doc-typecheck.ts](scripts/doc-typecheck.ts)
- [scripts/markdown.spec.ts](scripts/markdown.spec.ts)
- [scripts/markdown.ts](scripts/markdown.ts)
- [scripts/persistence-artifacts.ts](scripts/persistence-artifacts.ts)
- [scripts/snapshots/translation-prompt-v4/request-response.expected.json](scripts/snapshots/translation-prompt-v4/request-response.expected.json)
- [scripts/translation-links.spec.ts](scripts/translation-links.spec.ts)
- [scripts/translation-links.ts](scripts/translation-links.ts)
- [scripts/translation-pairing-git.ts](scripts/translation-pairing-git.ts)
- [scripts/translation-pairing-record.ts](scripts/translation-pairing-record.ts)
- [scripts/translation-pairing.manifest.json](scripts/translation-pairing.manifest.json)
- [scripts/translation-pairing.spec.ts](scripts/translation-pairing.spec.ts)
- [scripts/translation-pairing.ts](scripts/translation-pairing.ts)
- [scripts/type-equiv-prefilter.spec.ts](scripts/type-equiv-prefilter.spec.ts)
- [scripts/type-equiv-prefilter.ts](scripts/type-equiv-prefilter.ts)
- [scripts/verify-package-readme-limitations.ts](scripts/verify-package-readme-limitations.ts)
- [scripts/verify-translation-pairing.ts](scripts/verify-translation-pairing.ts)
- [scripts/verify-type-equiv.ts](scripts/verify-type-equiv.ts)

</details>



DeepSeek Harness (`dsh`) implements a rigorous bilingual documentation methodology where English and Simplified Chinese documents maintain equal authority and are mechanically enforced for consistency through a specialized sidecar system and a dedicated verification gate [docs/i18n/README.md:9-38](). This page details the sidecar `.i18n.yaml` pairing system, the `verify-translation-pairing` gate, the custom Git merge driver for pairing records, the translation rules and style guide, and the advanced `dsh-translate-docs` agent skill for managing bilingual document workflows [.agents/skills/dsh-translate-docs/SKILL.md:1-6]().

Sources: [docs/i18n/README.md:9-38](), [.agents/skills/dsh-translate-docs/SKILL.md:1-6]()

---

## The Sidecar System & Pairing Contract

Bilingual documentation units are organized as triplets of sibling files co-located in the same directory [docs/i18n/README.md:10-10]():

- English Markdown source: `foo.md` [docs/i18n/README.md:10-10]()
- Simplified Chinese Markdown counterpart: `foo.zh.md` [docs/i18n/README.md:10-10]()
- Consistency record sidecar: `foo.i18n.yaml` [docs/i18n/README.md:10-10]()

Each triplet forms a bilingual pairing unit that maintains the **semantic and structural equivalence** of the two language versions, with signing hashes recorded in the sidecar for mechanical consistency verification [docs/i18n/README.md:10-18]().

### Consistency Record (.i18n.yaml)

The `.i18n.yaml` sidecar stores the **Git blob hashes** of the paired English and Chinese files at the last confirmed consistent state per heading section [docs/i18n/README.md:11-13](). The format keys are section slugs (derived from English headings), each containing an `en` and `zh` hash, for example [docs/i18n/README.md:11-18]():

```yaml
/foo:
  en: 41d772192075e133
  zh: dda91c6c670cfd9d
/foo/usage:
  en: 86940bea4a3c7ed6
  zh: de78429597783c7f
```

- These hashes cover all top-level Markdown blocks in the section **excluding fenced code blocks and generated regions**, which must be identical on both sides and are therefore omitted from the hash [docs/i18n/README.md:11-22](), [scripts/translation-pairing.ts:20-172]().
- This signing mechanism ensures granular content coherence [docs/i18n/README.md:11-22]().
- If a section lacks language-specific content after excluding fences and generated regions, it receives no hash entry [docs/i18n/README.md:22-22]().
- The system uses these hashes to detect out-of-sync pairs and restricts PRs that break pairing consistency without updating the record [docs/i18n/README.md:22-25]().

Sources: [docs/i18n/README.md:11-25](), [scripts/translation-pairing.ts:20-172]()

### Sidecar Triplet Cohesion

- The three files—English `.md`, Chinese `.zh.md`, and `.i18n.yaml`—must exist together in the same directory [docs/i18n/README.md:10-10]().
- Pull requests modifying one side must update the others and the `.i18n.yaml` record atomically [docs/i18n/README.md:10-24]().
- This strategy prevents orphaned or inconsistent translations [docs/i18n/README.md:10-24]().

Sources: [docs/i18n/README.md:10-24]()

### Language Switcher Lines

To provide clear bidirectional navigation between language versions, each document includes a **language switcher line** located immediately below the top-level heading (`#` header) [docs/i18n/README.md:25-25]():

| Language | Switcher Line Syntax | Notes |
|----------|----------------------|-------|
| Chinese  | `[English](foo.md) \| 中文` | Always links back to the English source file [README.zh.md:23]() |
| English  | `English \| [中文](foo.zh.md)` | Links to Chinese counterpart; omitted for generated English docs [docs/i18n/README.md:25]() |

These lines are required for all authored documents and support both human readers and tooling for navigation and pairing [docs/i18n/README.md:25-25]().

Sources: [README.zh.md:23](), [docs/i18n/README.md:25-25]()

### Structural Mirroring Rules

The bilingual pair system enforces **strict structural parity** between the English and Chinese Markdown files [docs/i18n/README.md:26-26](). This ensures that tooling can treat identical constructs (especially fenced code blocks) as line-to-line derivatives, facilitating tooling like code compilation and coverage [docs/i18n/README.md:26](), [scripts/translation-pairing.spec.ts:36-58]().

Key enforced structural equivalences include [docs/i18n/README.md:26-26]():

- Heading depth and order [docs/i18n/README.md:26-26]()
- List types (ordered/unordered), start indices, and item counts [docs/i18n/README.md:26-26]()
- Table rows and column counts [docs/i18n/README.md:26-26]()
- Verbatim fenced code blocks — info strings and exact byte-for-byte content (including comments) [docs/i18n/README.md:26-26]()
- Semantic relative document links must use locale-appropriate targets (`.md` for English, `.zh.md` for Chinese), preserving query and fragment suffixes [docs/i18n/README.md:26-26]()

This strict mirroring maintains sentence-level bilingual synchrony and enables tooling optimizations such as treating Chinese fenced blocks as byte-exact copies of English code fences, avoiding duplication of work [docs/i18n/README.md:26]().

Sources: [docs/i18n/README.md:26-26](), [scripts/translation-pairing.spec.ts:36-58]()

---

## Quality Gates & Verification

### The `verify-translation-pairing` Gate

The `verify-translation-pairing` CLI tool is a core element of the `doc-sync` quality gate [docs/i18n/README.md:29-32](). Contributors run it locally when modifying documentation, and CI runs it thoroughly on the entire corpus [docs/i18n/README.md:29-40](), [scripts/verify-translation-pairing.ts:1-100]().

This tool performs the following verifications per paired document triplet [docs/i18n/README.md:32-34]():

- **Completeness Check**: Ensures every in-scope Markdown document has the complete bilingual triple: `.md`, `.zh.md`, `.i18n.yaml` [docs/i18n/README.md:32-33]().
- **Blob Hash Validation**: Computes Git blob hashes of current English and Chinese file contents using `readGitIndexBlob()` / `git hash-object` and compares with the recorded `.i18n.yaml` hashes [docs/i18n/README.md:33-33](), [scripts/translation-pairing-git.ts:1-50](). Any mismatch indicates out-of-sync content.
- **Structural Signature Comparison**: Compares the detailed Markdown structural signatures of the two files via `translationStructureSignature()` and `parseTranslationMarkdown()` — headings, lists, tables, code fences, semantic links — ensuring exact parity [docs/i18n/README.md:33-33](), [scripts/translation-pairing.ts:20-172]().
- **Language Switcher Validation**: Checks the presence and correctness of language switcher lines using `languageSwitcherTargets()`, excluding generated English sources [docs/i18n/README.md:33-33](), [scripts/translation-pairing.ts:20-172]().
- **Scope and Exclusion Enforcement**: Respects explicit exclusions declared in `scripts/translation-pairing.manifest.json`, parsed via `parseTranslationPairingManifest()` [scripts/translation-pairing.manifest.json:1-13](), [scripts/translation-pairing.ts:20-172]().

The CLI supports:
- Listing pairing status of all documents (`--list`) [docs/i18n/README.md:40-40]().
- Writing updated pairing records (`--write <pair>`) [docs/i18n/README.md:24-42]().
- Scoping checks to specific pairs or staged git snapshots [docs/i18n/README.md:40-42]().

Sources: [docs/i18n/README.md:29-42](), [scripts/verify-translation-pairing.ts:1-100](), [scripts/translation-pairing.ts:20-172](), [scripts/translation-pairing-git.ts:1-50](), [scripts/translation-pairing.manifest.json:1-13]()

### verify-translation-pairing Gate Data Flow Diagram

Diagram mapping Natural Language files to Code Entity Space verification functions:

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    F1["foo.md"]
    F2["foo.zh.md"]
    SCi18n["foo.i18n.yaml"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    VTP["verify-translation-pairing.ts"]
    GHO["git hash-object / readGitIndexBlob()"]
    TSS["translationStructureSignature()"]
    PTM["parseTranslationMarkdown()"]
  end

  F1 -->|"content"| VTP
  F2 -->|"content"| VTP
  SCi18n -->|"blob hashes"| VTP
  VTP -->|"calls"| GHO
  VTP -->|"calls"| TSS
  TSS -->|"parses via"| PTM
  GHO -->|"produces hashes"| VTP
  VTP -->|"compare"| Decision{"Hashes & structure match?"}
  Decision -- yes --> Pass["Gate Pass"]
  Decision -- no --> Fail["Gate Fail (Out-of-sync)"]
```

Sources: [docs/i18n/README.md:29-42](), [scripts/verify-translation-pairing.ts:1-100](), [scripts/translation-pairing.ts:20-172](), [scripts/translation-pairing-git.ts:1-50]()

---

## Custom Git Merge Driver for `.i18n.yaml`

Concurrent edits on `.i18n.yaml` pairing records commonly produce merge conflicts. DeepSeek Harness integrates a **custom Git merge driver**, registered as `dsh-translation-pairing`, to facilitate automatic and safe merging of these sidecar files [docs/i18n/README.md:20-22]().

### How the Merge Driver Works

- When a `.i18n.yaml` file conflict arises during a Git merge, the driver triggers automatically [docs/i18n/README.md:20-22]().
- It reads the three-way merge versions (base, current, and incoming branches) of the `.i18n.yaml` records and their referenced `.md` and `.zh.md` files [docs/i18n/README.md:20-22]().
- The driver performs Git’s textual merge on the English and Chinese Markdown files independently [docs/i18n/README.md:20-22]().
- It then validates that the merged Markdown files [docs/i18n/README.md:26-28]():
  - Retain valid bilingual structure and language switchers [docs/i18n/README.md:25-27]().
  - Satisfy the structural mirroring rules via `translationStructureSignature()` [scripts/translation-pairing.ts:20-172]().
  - Produce consistent blob hashes with the merged `.i18n.yaml` [docs/i18n/README.md:22-24]().
- On successful validation, it emits and stages a new `.i18n.yaml` record reflecting the merged hashes, resolving the conflict transparently [docs/i18n/README.md:22-24]().
- If the validation fails, the conflict remains for manual resolution [docs/i18n/README.md:22-24]().

Sources: [docs/i18n/README.md:20-28](), [scripts/translation-pairing.ts:20-172]()

### Manual Conflict Resolution Command

Users can invoke an integrated script to assist with manual merging and resolution [docs/i18n/README.md:22-24]():

```bash
pnpm run resolve-translation-pairing-conflicts
```

This script attempts fail-closed automatic resolutions and stages any fixable `.i18n.yaml` merges, leaving unresolvable conflicts for human handling [docs/i18n/README.md:22-24]().

Sources: [docs/i18n/README.md:22-24]()

### Git Merge Driver Flowchart

Diagram mapping merge conflicts to validation code entities:

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    ConflictFile["foo.i18n.yaml Conflict"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    GM["git merge"]
    MD["dsh-translation-pairing (merge driver)"]
    VS["verify-translation-pairing.ts"]
    SC["translationStructureSignature()"]
    PTM["parseTranslationMarkdown()"]
  end

  GM -->|"Conflict on .i18n.yaml"| MD
  MD -->|"Invoke validation"| VS
  VS --> SC
  SC --> PTM
  SC -- "Valid" --> NewRecord["Generate & stage new .i18n.yaml with updated hashes"]
  SC -- "Invalid" --> Conflict["Leave unresolved merge conflict"]
```

Sources: [docs/i18n/README.md:20-24](), [scripts/verify-translation-pairing.ts:1-100](), [scripts/translation-pairing.ts:20-172]()

---

## Translation Rules & Style Guide

### Terminology Source (`terminology.md`)

The repository maintains a canonical bilingual **terminology table** to ensure consistent translations and avoid drift [docs/i18n/terminology.md:1-10]().

Categories include [docs/i18n/terminology.md:11-154]():
- **Abbreviations:** Always preserved in English in both languages (e.g., ACP, LLM, CLI) [docs/i18n/terminology.md:11-30]().
- **English-only Terms:** Domain-specific technical terms are not translated in Chinese documents (e.g., `agent`, `Typert`, `Cordis`) [docs/i18n/terminology.md:31-74]().
- **Bilingual Terms:** Standard terms with prescribed Chinese translations to use consistently (e.g., adapter → 适配器, capability → 能力) [docs/i18n/terminology.md:75-154]().

The terminology table also provides rules for first occurrence annotations, prohibited translation forms, and guidance on spacing and compound terms [docs/i18n/terminology.md:5-9]().

Sources: [docs/i18n/terminology.md:1-156]()

### Prose and Structural Requirements

- **Code Blocks:** Fenced code blocks in English and Chinese must be **byte-for-byte identical**, including fence markers, info strings, code content, and comments [docs/i18n/README.md:22-26]().
- **Natural Language Text:** Sentence structure and phrasing may vary, but structural units (sections, headings, lists) must mirror precisely [docs/i18n/README.md:26-26]().
- **Link Targets:** Relative links to other bilingual documents must use locale-specific targets consistently (`.md` or `.zh.md`), preserving query/fragments exactly [docs/i18n/README.md:26-26]().
- **Language Switchers:** Must be present and correct as described above [docs/i18n/README.md:25-27]().

Authoring style guidance and calibration samples are provided in `docs/i18n/translation-rules.md` and `docs/i18n/style-samples.md` [docs/i18n/README.md:5-5]().

Sources: [docs/i18n/README.md:5-27](), [docs/i18n/terminology.md:1-156]()

---

## The `dsh-translate-docs` Agent Skill

For ordinary paired-document updates, dsh uses a lean manual procedure supported by the sidecar and verify gate [.agents/skills/dsh-translate-docs/SKILL.md:10-12](). For complex rewrites or new document pairs, an advanced agent skill `dsh-translate-docs` orchestrates an extended bilingual translation workflow [.agents/skills/dsh-translate-docs/SKILL.md:1-6]().

### Skill Purpose and Invocation

- It is **explicitly user-invocable only**, not triggered automatically during routine or inferred translation scenarios [.agents/skills/dsh-translate-docs/SKILL.md:4-12]().
- Provides a robust orchestration of [.agents/skills/dsh-translate-docs/SKILL.md:30-35]():
  - Generating minimal "translation briefs" via `gen-translation-brief` summarizing precise changes [.agents/skills/dsh-translate-docs/SKILL.md:30-30]().
  - Delegating prose translation tasks to subagents with contextual diffs and terminology guidance [.agents/skills/dsh-translate-docs/SKILL.md:32-32]().
  - Scoped verification and hash re-recording operations via `verify-translation-pairing --write` [.agents/skills/dsh-translate-docs/SKILL.md:34-34]().
- Designed to preserve reviewer-approved phrasing and minimize re-translation effort [.agents/skills/dsh-translate-docs/SKILL.md:16-20]().

Sources: [.agents/skills/dsh-translate-docs/SKILL.md:1-35]()

### Workflow Overview

1. **Generate Translation Briefing** [.agents/skills/dsh-translate-docs/SKILL.md:30-30]()

   Execute:
   ```bash
   pnpm run gen-translation-brief <file>
   ```
   This creates a structured briefing highlighting the minimal safely aligned granularity of changes (paragraphs, table rows, list items, headings), current side diffs, last confirmed versions, terminology rows touched, and binding rules [.agents/skills/dsh-translate-docs/SKILL.md:30-30]().

2. **Automatic Fence-Only Patch Application** [.agents/skills/dsh-translate-docs/SKILL.md:31-31]()

   If all changes are within byte-identical fenced code blocks, the briefing allows automatic application:
   ```bash
   pnpm run gen-translation-brief --apply <file>
   ```
   This patches the counterpart directly, ensuring structural validity without manual edits or subagent involvement [.agents/skills/dsh-translate-docs/SKILL.md:31-31]().

3. **Delegated Translation for Prose Changes** [.agents/skills/dsh-translate-docs/SKILL.md:32-32]()

   For prose diffs, the briefing is passed to a translator subagent, with all necessary context and term bindings inline [.agents/skills/dsh-translate-docs/SKILL.md:32-32]().

4. **Verification and Record Update** [.agents/skills/dsh-translate-docs/SKILL.md:34-34]()

   After applying translations, re-run:
   ```bash
   pnpm run verify-translation-pairing --write <file>
   ```
   to update the `.i18n.yaml` with the new confirmed blob hashes, ensuring pair consistency integrity [.agents/skills/dsh-translate-docs/SKILL.md:34-34]().

Sources: [.agents/skills/dsh-translate-docs/SKILL.md:30-35]()

---

## Summary of Key Commands & Tools

| Command | Purpose |
|---------|---------|
| `pnpm run verify-translation-pairing --list` | List sync status of all translation pairs [docs/i18n/README.md:40-40]() |
| `pnpm run verify-translation-pairing --write <file>` | Re-record current blob hashes to confirm pair consistency [docs/i18n/README.md:24-42]() |
| `pnpm run gen-translation-brief <file>` | Generate minimal, diff-aligned translation briefing [.agents/skills/dsh-translate-docs/SKILL.md:30-30]() |
| `pnpm run gen-translation-brief --apply <file>` | Automatically apply fence-only diffs from briefing [.agents/skills/dsh-translate-docs/SKILL.md:31-31]() |
| `pnpm run resolve-translation-pairing-conflicts` | Assist with manual merge resolution of `.i18n.yaml` files [docs/i18n/README.md:20-24]() |
| `pnpm run verify-translation-prompt` | Validate translation prompt template correctness [docs/i18n/README.md:69]() |

Sources: [docs/i18n/README.md:20-69](), [.agents/skills/dsh-translate-docs/SKILL.md:30-31]()

---

# Page: Type Equivalence & Doc Verification Gates

# Type Equivalence & Doc Verification Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/tsconfig.json](apps/cli/tsconfig.json)
- [apps/web/tests/scaffold.ts](apps/web/tests/scaffold.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/config-catalog.i18n.yaml](docs/config-catalog.i18n.yaml)
- [docs/config-catalog.md](docs/config-catalog.md)
- [docs/config-catalog.zh.md](docs/config-catalog.zh.md)
- [docs/cookbook/adding-a-package.i18n.yaml](docs/cookbook/adding-a-package.i18n.yaml)
- [docs/cookbook/adding-a-package.md](docs/cookbook/adding-a-package.md)
- [docs/cookbook/adding-a-package.zh.md](docs/cookbook/adding-a-package.zh.md)
- [docs/cookbook/adding-a-vendored-package.i18n.yaml](docs/cookbook/adding-a-vendored-package.i18n.yaml)
- [docs/cookbook/adding-a-vendored-package.zh.md](docs/cookbook/adding-a-vendored-package.zh.md)
- [docs/event-producer-consumer.i18n.yaml](docs/event-producer-consumer.i18n.yaml)
- [docs/event-producer-consumer.md](docs/event-producer-consumer.md)
- [docs/event-producer-consumer.zh.md](docs/event-producer-consumer.zh.md)
- [docs/glossary.i18n.yaml](docs/glossary.i18n.yaml)
- [docs/glossary.md](docs/glossary.md)
- [docs/glossary.zh.md](docs/glossary.zh.md)
- [docs/module-graph.i18n.yaml](docs/module-graph.i18n.yaml)
- [docs/module-graph.md](docs/module-graph.md)
- [docs/module-graph.zh.md](docs/module-graph.zh.md)
- [docs/testing.i18n.yaml](docs/testing.i18n.yaml)
- [docs/testing.md](docs/testing.md)
- [docs/testing.zh.md](docs/testing.zh.md)
- [docs/tool-catalog.i18n.yaml](docs/tool-catalog.i18n.yaml)
- [docs/tool-catalog.md](docs/tool-catalog.md)
- [docs/tool-catalog.zh.md](docs/tool-catalog.zh.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/core/tools/tests/gen-tool-catalog.spec.ts](packages/core/tools/tests/gen-tool-catalog.spec.ts)
- [packages/extensions/tool-cordis/src/api-catalog.ts](packages/extensions/tool-cordis/src/api-catalog.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/doc-budgets.manifest.json](scripts/doc-budgets.manifest.json)
- [scripts/gen-cordis-catalog.ts](scripts/gen-cordis-catalog.ts)
- [scripts/gen-tool-catalog.ts](scripts/gen-tool-catalog.ts)
- [scripts/project-doc-site.spec.ts](scripts/project-doc-site.spec.ts)
- [scripts/project-doc-site.ts](scripts/project-doc-site.ts)
- [scripts/type-equiv.manifest.json](scripts/type-equiv.manifest.json)
- [scripts/verify-package-readme-model-experience.ts](scripts/verify-package-readme-model-experience.ts)
- [snapshots/sdk/background-wait-steer/tool-schemas.expected.json](snapshots/sdk/background-wait-steer/tool-schemas.expected.json)
- [snapshots/sdk/desktop-context/tool-schemas.expected.json](snapshots/sdk/desktop-context/tool-schemas.expected.json)
- [snapshots/sdk/desktop-ptc-context/system-prompt.expected.md](snapshots/sdk/desktop-ptc-context/system-prompt.expected.md)
- [snapshots/sdk/subagent-dsh-sdk-diagnostic/tool-schemas.expected.json](snapshots/sdk/subagent-dsh-sdk-diagnostic/tool-schemas.expected.json)
- [snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.1.expected.json](snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.1.expected.json)
- [snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.expected.json](snapshots/sdk/subagent-dsh-sdk-dynamic-route/tool-schemas.expected.json)
- [snapshots/sdk/tool-error-details/system-prompt.expected.md](snapshots/sdk/tool-error-details/system-prompt.expected.md)
- [snapshots/session/advanced-toolchain/system-prompt.expected.md](snapshots/session/advanced-toolchain/system-prompt.expected.md)
- [snapshots/session/both-mode-turn/system-prompt.expected.md](snapshots/session/both-mode-turn/system-prompt.expected.md)
- [snapshots/session/mcp-resources-ptc/system-prompt.expected.md](snapshots/session/mcp-resources-ptc/system-prompt.expected.md)
- [snapshots/session/office-progressive-ptc/system-prompt.expected.md](snapshots/session/office-progressive-ptc/system-prompt.expected.md)
- [snapshots/session/persistent-pwsh-tool-turn/tool-schemas.expected.json](snapshots/session/persistent-pwsh-tool-turn/tool-schemas.expected.json)
- [snapshots/session/ptc-persistent/system-prompt.expected.md](snapshots/session/ptc-persistent/system-prompt.expected.md)
- [snapshots/session/ptc-policy-change/system-prompt.expected.md](snapshots/session/ptc-policy-change/system-prompt.expected.md)
- [snapshots/session/ptc-read-image/system-prompt.expected.md](snapshots/session/ptc-read-image/system-prompt.expected.md)
- [snapshots/session/ptc-turn/system-prompt.expected.md](snapshots/session/ptc-turn/system-prompt.expected.md)
- [snapshots/session/pwsh-tool-turn/tool-schemas.expected.json](snapshots/session/pwsh-tool-turn/tool-schemas.expected.json)
- [snapshots/web/fresh-round-trip/tool-schemas.expected.json](snapshots/web/fresh-round-trip/tool-schemas.expected.json)
- [snapshots/web/official-subagent-bundle/system-prompt.expected.md](snapshots/web/official-subagent-bundle/system-prompt.expected.md)
- [snapshots/web/optional-string-editor/system-prompt.expected.md](snapshots/web/optional-string-editor/system-prompt.expected.md)
- [snapshots/web/ptc-round/system-prompt.expected.md](snapshots/web/ptc-round/system-prompt.expected.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.host.json](tsconfig.host.json)
- [website/.vitepress/config.ts](website/.vitepress/config.ts)
- [website/.vitepress/theme/index.ts](website/.vitepress/theme/index.ts)
- [website/.vitepress/theme/page-markdown-actions.css](website/.vitepress/theme/page-markdown-actions.css)
- [website/.vitepress/theme/page-markdown-actions.ts](website/.vitepress/theme/page-markdown-actions.ts)
- [website/.vitepress/theme/table-filter.css](website/.vitepress/theme/table-filter.css)
- [website/.vitepress/theme/table-filter.ts](website/.vitepress/theme/table-filter.ts)
- [website/AGENTS.md](website/AGENTS.md)
- [website/docs.ts](website/docs.ts)
- [website/tests/expected/page-markdown-actions.en-US.html](website/tests/expected/page-markdown-actions.en-US.html)
- [website/tests/expected/page-markdown-actions.zh-CN.html](website/tests/expected/page-markdown-actions.zh-CN.html)
- [website/tests/expected/page-markdown-menu.en-US.html](website/tests/expected/page-markdown-menu.en-US.html)
- [website/tests/expected/page-markdown-menu.zh-CN.html](website/tests/expected/page-markdown-menu.zh-CN.html)
- [website/tests/expected/table-filter.en-US.html](website/tests/expected/table-filter.en-US.html)
- [website/tests/expected/table-filter.zh-CN.html](website/tests/expected/table-filter.zh-CN.html)
- [website/tests/page-markdown-actions.spec.ts](website/tests/page-markdown-actions.spec.ts)
- [website/tests/table-filter.spec.ts](website/tests/table-filter.spec.ts)

</details>



The documentation pipeline within DeepSeek Harness (`dsh`) enforces strict synchronization between Markdown documentation and the codebase to maintain accuracy, currency, and quality. Central to this synchronization are the **Type Equivalence** checks and comprehensive **documentation verification gates** that validate Markdown content, structure, and generated catalogs. This page details the implementation, data flow, and key processes involved in these verification gates, including the `verify-type-equiv` gate, documentation budget enforcement, generated catalogs (config, module graph, tool, persistence), doc-site fragment integrity, and the VitePress documentation site build.

---

## 1. Type Equivalence Gate (`verify-type-equiv`)

### 1.1 Purpose and Overview

The `verify-type-equiv` gate verifies that TypeScript code blocks embedded in Markdown documentation exactly correspond to live code symbols from the repository source. This gate prevents stale or divergent documentation caused by manual copying errors or outdated snippets.

The gate operates on fenced Markdown code blocks annotated with:

- ```` ```ts type-equiv ```` — full type declarations including JSDoc comments.
- ```` ```ts public-api ```` — publicly exposed type declarations with implementation details stripped.

Each snippet corresponds in a **1:1 mapping** to a TypeScript source declaration, enforced by a manifest file (`scripts/type-equiv.manifest.json`) that records:

- `doc`: Markdown source file path containing the snippet.
- `symbol`: the TypeScript symbol name declared.
- `source`: the source file location for the original declaration.

The gate’s failure triggers continuous integration (CI) failures, requiring documentation corrections.

### 1.2 Implementation Details

Implemented in `scripts/verify-type-equiv.ts` [scripts/type-equiv.manifest.json:1-10](), the gate performs the following steps:

- Parses all Markdown documents, extracting every fenced snippet tagged as `ts type-equiv` or `ts public-api`.
- For each snippet, consults the manifest to identify the source file and symbol.
- Parses the corresponding TypeScript source file to locate the declared symbol and extract its canonical declaration text.
- Compares the source declaration’s text to the snippet’s exact text byte-for-byte.
- Reports any mismatch with detailed diagnostics: snippet location, symbol name, and source file.

This precise comparison ensures that documentation snippets never drift from real source code.

In parallel, the complementary `scripts/doc-typecheck.ts` performs full TypeScript compilation and typechecking of all fenced `ts` code blocks in Markdown [scripts/doc-typecheck.ts:1-126](). This guarantees syntactic and semantic correctness of documentation snippets.

### 1.3 Data Flow and Diagram

The diagram below depicts how Markdown documentation snippets are mapped and verified against the live TypeScript source declarations:

Title: Type Equivalence Verification Data Flow

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space (Markdown Files)"]
    MD["docs/subsystems/*.md"]
    FENCE["\"```ts type-equiv / public-api\nTypeScript snippet\""]
  end

  subgraph CodeEntitySpace["Code Entity Space (TypeScript Source)"]
    SRC["packages/*/src/**/*.ts"]
    SYMBOL["\"Symbol declarations (interface, class)\""]
  end

  GATE["scripts/verify-type-equiv.ts"]
  TYPECHECK["scripts/doc-typecheck.ts"]

  MD -->|contains| FENCE
  FENCE -->|validated by| GATE
  FENCE -->|typechecked by| TYPECHECK
  SRC -->|defines| SYMBOL
  SYMBOL -->|comparison target| GATE
  GATE -->|pass/fail result| CI["CI / Dev feedback"]
```

Sources: `scripts/type-equiv.manifest.json`(), `scripts/doc-typecheck.ts`(), `docs/AGENTS.md`()

---

## 2. Documentation Budgets & Formatting Gates

### 2.1 Documentation Budgets (`doc-budgets.manifest.json`)

To maintain concise, focused documentation, `dsh` enforces strict character limits on important documents, encoded in the budgets manifest `scripts/doc-budgets.manifest.json` [scripts/doc-budgets.manifest.json:1-9](). Examples include:

| Document | Character Limit |
| :--------------------- | :-------------- |
| `AGENTS.md` | 2080 |
| `docs/AGENTS.md` | 1430 |
| `docs/architecture.md` | 2410 |
| `docs/testing.md` | 1350 |
| `packages/README.md` | 994 |

This manifest is checked during the `doc-sync` verification suite, preventing unchecked growth in key documentation files.

### 2.2 Formatting and Linting Gates

Several formatting checks run alongside budgets to maintain clean, review-friendly Markdown:

- **`verify-md-wrap`** — enforces "one physical line per paragraph" (`verify-md-wrap`) for succinct diffs and consistent formatting [docs/AGENTS.md:41-43]().
- **`verify-md-links`** — ensures all Markdown links are valid and resolvable within the repository.
- **`verify-mermaid`** — validates embedded Mermaid diagram syntax.

These gates collectively form a robust Markdown quality assurance system integrated into the CI pipeline.

Sources: `scripts/doc-budgets.manifest.json`(), `docs/AGENTS.md`()

---

## 3. The Model Experience Documentation Standard

Each package README must include a **Model Experience** section describing:

- The exact model-facing API contract.
- Token and key-value store (KV) cache consumption per interaction.
- Stability notes and behavioral constraints.

This contract binds model-aware tooling to the package’s runtime behavior as mandated by the documentation conventions in `docs/AGENTS.md` [docs/AGENTS.md:29]().

The verification script `verify-package-readme-model-experience.ts` parses README Markdown files to ensure:

- Presence of the `## Model Experience` heading.
- Properly structured subsections detailing resource consumption.
- Completeness and internal consistency.

Packages without model-facing APIs explicitly declare exemption, bypassing the check.

### 3.1 Model Experience Verification Flow

Title: Model Experience Verification Pipeline

```mermaid
flowchart LR
  subgraph READMEContent["README Content"]
    ME["\"## Model Experience section\""]
    TOKEN["\"#### Token effect subsection\""]
  end

  subgraph VerificationScript["Verification Script"]
    VERIFY["verify-package-readme-model-experience.ts"]
  end

  ME --> VERIFY
  TOKEN --> VERIFY
  VERIFY --> PASS["CI Pass / Failure status"]
```

Sources: `docs/AGENTS.md`(), `packages/AGENTS.md`()

---

## 4. Generated Catalogs

Several catalogs are automatically generated to centralize and synchronize critical metadata relevant for runtime and documentation.

### 4.1 Config Catalog (`docs/config-catalog.md`)

The config catalog enumerates every `config:` block declared in `cordis.yml` entries across loadable harness packages. It includes:

- The verbatim interface type declarations with JSDoc comments [docs/config-catalog.md:21-32]().
- All referenced dependent types [docs/config-catalog.md:17-18]().

This catalog acts as the **deployment reference** for configuration authors, showing constraints and expected shape. Additional validation scripts like `scripts/verify-cordis-config.ts` ensure configuration metadata consistency [scripts/verify-cordis-config.ts:1-89]().

Generation is automated by `scripts/gen-config-catalog.ts`, which:

- Extracts interface declarations from package source typings.
- Validates completeness against schema validations [docs/config-catalog.md:8]().
- Produces `docs/config-catalog.md` [docs/config-catalog.md:1]().
- Is enforced by the `verify-config-catalog` gate to guarantee freshness [docs/config-catalog.md:8]().

Title: Config Catalog Generation Pipeline

```mermaid
graph TD
  A["Plugin Source Code"] --> B{"scripts/gen-config-catalog.ts"}
  B --> C["docs/config-catalog.md"]
  C --> D{"verify-config-catalog gate"}
  D --> E["CI/CD Pipeline"]
```

Sources: `docs/config-catalog.md`(), `docs/config-catalog.zh.md`(), `docs/config-catalog.i18n.yaml`()

### 4.2 Module Graph Catalog (`docs/module-graph.md`)

This catalog visualizes the peer dependency graph among `@deepseek-ai/dsh-*` packages, identifying which packages share instances as dependencies.

- Dependencies from `pnpm-lock.yaml` peerDeps inform nodes and edges [pnpm-lock.yaml:1-174]().
- Packages are grouped by directory folder for readability [docs/module-graph.md:10-29]().

It is generated by `scripts/gen-module-graph.ts` directly from `package.json`, aiding developers in dependency management [docs/module-graph.md:1]().

Title: Module Graph Generation Flow

```mermaid
graph TD
  A["pnpm-lock.yaml Peer Dependencies"] --> B{"scripts/gen-module-graph.ts"}
  B --> C["docs/module-graph.md"]
  C --> D["Developer understanding"]
```

Sources: `docs/module-graph.md`(), `docs/module-graph.zh.md`(), `docs/module-graph.i18n.yaml`(), `pnpm-lock.yaml`()

### 4.3 Tool and Persistence Catalogs

Two additional catalogs are pivotal:

- **Tool Catalog (`docs/tool-catalog.md`)**: Lists all model-facing tools contributed by shipped packages [docs/tool-catalog.md:4-8](). Generated by `scripts/gen-tool-catalog.ts` [scripts/gen-tool-catalog.ts:1-7], it boots each tool plugin in a real context via `Context` [scripts/gen-tool-catalog.ts:11-12] to extract JSON Schemas and metadata, ensuring schema completeness and no missing tools.

- **Persistence Catalog (`docs/persistence-catalog.md`)**: Documents all durable session event types, their schema fingerprints [docs/persistence-schema.json:1-8], and source code locations [docs/persistence-catalog.md:4-10]. This underpins session replay and persistence upgrades. It is generated by `scripts/gen-persistence-catalog.ts`.

All these generated catalogs are rigorously checked during CI gating.

Sources: `scripts/verify-cordis-config.ts`(), `docs/AGENTS.md`(), `docs/tool-catalog.md`(), `docs/persistence-catalog.md`(), `scripts/gen-tool-catalog.ts`()

---

## 5. Doc-site Fragment Checks & VitePress Site Build

### 5.1 Doc-site Fragment Validation (`scripts/project-doc-site.ts`)

The `project-doc-site.ts` script processes Markdown fragments for the documentation site build, implementing:

- **Frontmatter Injection:** Adds precise `editSource` URLs linking back to exact GitHub source lines, enabling “Edit this page” prompts with file + position.
- **Reference Rewriting:** Normalizes internal Markdown links and source URLs to stable site-relative or GitHub URLs.
- **Image Reference Validation:** Ensures all referenced images exist under allowed repository subtrees, preventing broken images on the site.
- **Bilingual Pairing:** Cross-check with `.i18n.yaml` files against translated pairs (e.g., `docs/testing.i18n.yaml`), ensuring synchronized English/Chinese documentation [docs/testing.i18n.yaml:1-34]().

Unit tests verify these functionalities.

### 5.2 Manifest-driven Site Projection (`website/docs.ts`)

This manifest file explicitly maps source Markdown files to VitePress routes, supporting:

- Locale-aware site navigation with English and Chinese pairing.
- Grouping by logical page collections and sections.
- Functions like `pairedPages` and `mirroredPages` to determine locale visibility.

This approach centralizes control of doc site structure and internationalization.

### 5.3 VitePress Configuration (`website/.vitepress/config.ts`)

The VitePress site loads the manifest on startup to:

- Construct sidebars dynamically per locale with route disambiguation by collection.
- Enable Mermaid diagram rendering inside Markdown pages.
- Support live hot reload during doc fragment edits.

This integrates content manifest and build to provide a robust, maintainable documentation website.

Sources: `docs/testing.i18n.yaml`(), `scripts/doc-typecheck.ts`()

---

## Summary Diagram: Verification Ecosystem Bridging Docs and Code

Title: Verification Ecosystem Bridging Natural Language Space and Code Entity Space

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace["Natural Language Space (Markdown & Docs)"]
    DOCS["\"docs/\nAGENTS.md, README.md, subsystems/*.md\""]
    MD_FENCES["\"`ts type-equiv`, `ts public-api` fences\""]
    DOC_BUDGETS["\"doc-budgets.manifest.json\n + formatting gates\""]
    MODEL_EXPERIENCE["\"Model Experience sections in package READMEs\""]
    DOC_SITE_MANIFEST["\"website/docs.ts manifest\""]
    I18N_YAML["\"docs/*.i18n.yaml\""]
  end

  subgraph VerificationSystems["Verification Systems & Scripts"]
    V_TYPE_EQUIV["scripts/verify-type-equiv.ts"]
    DOC_TYPECHECK["scripts/doc-typecheck.ts"]
    V_MD_LINKS["verify-md-links"]
    V_MD_WRAP["verify-md-wrap"]
    V_MERMAID["verify-mermaid"]
    V_MODEL_EXP["verify-package-readme-model-experience.ts"]
    PROJECT_SITE["scripts/project-doc-site.ts"]
    PUBLISH_LINT["publint-all"]
    V_TRANSLATION_PAIRING["verify-translation-pairing"]
    GEN_CONFIG_CATALOG["scripts/gen-config-catalog.ts"]
    GEN_MODULE_GRAPH["scripts/gen-module-graph.ts"]
    GEN_TOOL_CATALOG["scripts/gen-tool-catalog.ts"]
  end

  subgraph CodeEntitySpace["Code Entity Space (Packages & Source)"]
    TS_SRC["\"TypeScript source\npackages/*/src/\""]
    PACKAGE_READMES["\"package/README.md files\""]
    TYPE_DECLS["\"Public API types & classes\""]
    PKG_CONFIG["\"package.json and exports\""]
    CORDIS_YML_CONFIG["\"cordis.yml config blocks\""]
    PACKAGE_JSON_DEPS["\"package.json dependencies\""]
    TOOL_DEFINITIONS["\"Tool definitions\""]
    PERSISTENCE_SCHEMAS["\"Persistence schemas\""]
  end

  DOCS --> MD_FENCES
  MD_FENCES --> V_TYPE_EQUIV
  MD_FENCES --> DOC_TYPECHECK

  DOC_BUDGETS --> V_MD_WRAP
  DOC_BUDGETS --> V_MD_LINKS
  DOC_BUDGETS --> V_MERMAID

  MODEL_EXPERIENCE --> V_MODEL_EXP

  DOC_SITE_MANIFEST --> PROJECT_SITE
  I18N_YAML --> V_TRANSLATION_PAIRING

  TS_SRC --> TYPE_DECLS
  PACKAGE_READMES --> MODEL_EXPERIENCE
  PKG_CONFIG --> PUBLISH_LINT
  CORDIS_YML_CONFIG --> GEN_CONFIG_CATALOG
  PACKAGE_JSON_DEPS --> GEN_MODULE_GRAPH
  TOOL_DEFINITIONS --> GEN_TOOL_CATALOG
  PERSISTENCE_SCHEMAS --> GEN_TOOL_CATALOG

  V_TYPE_EQUIV -->|Checks snippet equivalence| TYPE_DECLS
  DOC_TYPECHECK -->|Typechecks fences| TYPE_DECLS
  V_MODEL_EXP -->|Validates Model Experience| PACKAGE_READMES
  PROJECT_SITE -->|Builds documentation site| DOCS
  PUBLISH_LINT -->|Validates package exports| PKG_CONFIG
  V_TRANSLATION_PAIRING -->|Ensures bilingual consistency| DOCS
  GEN_CONFIG_CATALOG -->|Generates| DOCS
  GEN_MODULE_GRAPH -->|Generates| DOCS
  GEN_TOOL_CATALOG -->|Generates| DOCS
```

Sources: `scripts/type-equiv.manifest.json`(), `scripts/doc-typecheck.ts`(), `scripts/doc-budgets.manifest.json`(), `docs/AGENTS.md`(), `scripts/verify-cordis-config.ts`(), `docs/testing.i18n.yaml`()

---

## References and Sources

- `[scripts/type-equiv.manifest.json:1-10]()`
- `[scripts/doc-typecheck.ts:1-126]()`
- `[scripts/doc-budgets.manifest.json:1-9]()`
- `[docs/AGENTS.md:29-45]()`
- `[scripts/verify-cordis-config.ts:1-89]()`
- `[docs/testing.i18n.yaml:1-34]()`
- `[docs/config-catalog.md:1-4801]()`
- `[docs/config-catalog.zh.md:1-4803]()`
- `[docs/config-catalog.i18n.yaml:1-19]()`
- `[docs/module-graph.md:1-1776]()`
- `[docs/module-graph.zh.md:1-1778]()`
- `[docs/module-graph.i18n.yaml:1-10]()`
- `[pnpm-lock.yaml:1-174]()`

---

# Page: User Guides & Cookbooks

# User Guides & Cookbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dsh-client-ui-ux/SKILL.md](.agents/skills/dsh-client-ui-ux/SKILL.md)
- [.agents/skills/dsh-code-review/SKILL.md](.agents/skills/dsh-code-review/SKILL.md)
- [.agents/skills/dsh-error-handling/SKILL.md](.agents/skills/dsh-error-handling/SKILL.md)
- [.agents/skills/dsh-error-handling/references/error-codes.md](.agents/skills/dsh-error-handling/references/error-codes.md)
- [.agents/skills/dsh-pre-push-checks/SKILL.md](.agents/skills/dsh-pre-push-checks/SKILL.md)
- [apps/web/tests/deepseek-messages-settings.e2e.ts](apps/web/tests/deepseek-messages-settings.e2e.ts)
- [docs/cookbook/adding-a-tool.i18n.yaml](docs/cookbook/adding-a-tool.i18n.yaml)
- [docs/cookbook/adding-a-tool.md](docs/cookbook/adding-a-tool.md)
- [docs/cookbook/adding-a-tool.zh.md](docs/cookbook/adding-a-tool.zh.md)
- [docs/cookbook/extension-cookbook.i18n.yaml](docs/cookbook/extension-cookbook.i18n.yaml)
- [docs/cookbook/extension-cookbook.md](docs/cookbook/extension-cookbook.md)
- [docs/cookbook/extension-cookbook.zh.md](docs/cookbook/extension-cookbook.zh.md)
- [docs/cookbook/reviewing-ui-design.i18n.yaml](docs/cookbook/reviewing-ui-design.i18n.yaml)
- [docs/cookbook/reviewing-ui-design.md](docs/cookbook/reviewing-ui-design.md)
- [docs/cookbook/reviewing-ui-design.zh.md](docs/cookbook/reviewing-ui-design.zh.md)
- [docs/subsystems/tools.i18n.yaml](docs/subsystems/tools.i18n.yaml)
- [docs/subsystems/tools.md](docs/subsystems/tools.md)
- [docs/subsystems/tools.zh.md](docs/subsystems/tools.zh.md)
- [docs/ui-design-review-cases.i18n.yaml](docs/ui-design-review-cases.i18n.yaml)
- [docs/ui-design-review-cases.md](docs/ui-design-review-cases.md)
- [docs/ui-design-review-cases.zh.md](docs/ui-design-review-cases.zh.md)
- [docs/user/guide/providers.i18n.yaml](docs/user/guide/providers.i18n.yaml)
- [docs/user/guide/providers.md](docs/user/guide/providers.md)
- [docs/user/guide/providers.zh.md](docs/user/guide/providers.zh.md)
- [packages/core/tools/README.i18n.yaml](packages/core/tools/README.i18n.yaml)
- [packages/core/tools/README.md](packages/core/tools/README.md)
- [packages/core/tools/README.zh.md](packages/core/tools/README.zh.md)
- [packages/core/tools/src/contracts.ts](packages/core/tools/src/contracts.ts)
- [packages/core/tools/src/index.ts](packages/core/tools/src/index.ts)
- [packages/core/tools/src/json-schema.ts](packages/core/tools/src/json-schema.ts)
- [packages/core/tools/src/pipeline.ts](packages/core/tools/src/pipeline.ts)
- [packages/core/tools/src/schema.ts](packages/core/tools/src/schema.ts)
- [packages/core/tools/tests/json-schema.spec.ts](packages/core/tools/tests/json-schema.spec.ts)
- [packages/core/tools/tests/schema.spec.ts](packages/core/tools/tests/schema.spec.ts)
- [packages/core/tools/tests/tools.spec.ts](packages/core/tools/tests/tools.spec.ts)

</details>



This documentation section "User Guides & Cookbooks" (9.3) provides technical guidance specifically targeted at end-users and developers working with DeepSeek Harness (`dsh`). It focuses on user-facing documentation, such as how to configure providers in the Web UI, and on cookbook-style recipes for extending the codebase by adding new workspace packages, tools, session format versions, and vendored dependencies. It also covers the `.agents` skills and notes corpus used by in-repo agents.

These guides serve two main roles:
- **User Guides** describe setup and usage patterns, especially configuration of models and providers to use DeepSeek in various workflows [docs/user/guide/providers.md:1-49]().
- **Cookbooks** provide practical patterns, checklists, and code reference implementations to help developers author extensions, such as new workspace packages, vendored dependencies, tools, hook interceptors, and protocol drivers, consistent with the `dsh` architecture [docs/cookbook/adding-a-package.md:1-29](), [docs/cookbook/extension-cookbook.md:1-35]().

Sources: `docs/user/guide/providers.md` (lines 1-49), `docs/cookbook/adding-a-package.md` (lines 1-29), `docs/cookbook/extension-cookbook.md` (lines 1-35)

---

## 1. User Guides Overview

The user guides cover essential steps for working with `dsh` in real scenarios, focusing primarily on *provider configuration* in the Web UI. This includes adding built-in or custom LLM providers, managing API keys, selecting models, and adjusting advanced settings like image input support, reasoning effort, and compatibility tweaks [docs/user/guide/providers.md:7-187]().

### 1.1 Configuring Providers in the Web UI

The primary user-facing entry for model configuration is the **Settings → Models** page in the `dsh` Web UI [docs/user/guide/providers.md:8-9](). Key points:
- **API Keys** are write-only: upon save, keys are stored securely under `$DSH_HOME/.credentials.yaml` and only masked descriptors are exposed to the client page [docs/user/guide/providers.md:13-14]().
- **Built-in Providers** can be selected from a predefined catalog (`anthropic`, `openai`, `moonshotai`, `zai`, etc.) with endpoint, protocol, and models configured automatically [docs/user/guide/providers.md:16-18]().
- **Custom Providers** support company gateways or self-hosted endpoints [docs/user/guide/providers.md:21-24](). Key required fields:
  - Lowercase Provider ID (permanent, used in requests, saved sessions, and credential references) [docs/user/guide/providers.md:23-27]()
  - Base URL [docs/user/guide/providers.md:23]()
  - API Protocol: one of `openai-completions`, `openai-responses`, `anthropic-messages`, or `google-generative-ai` [docs/user/guide/providers.md:23]()
  - Credential (API key) [docs/user/guide/providers.md:23]()
  - Models: at least one model with its ID and attributes [docs/user/guide/providers.md:23]()

A custom provider can ask the endpoint for a list of available models via **Model catalog → Fetch available models**, which populates a searchable picker interface [docs/user/guide/providers.md:29-31](). If the discovery fails or is unsupported, users can manually enter model IDs and configure their attributes [docs/user/guide/providers.md:31-33](). Selecting a model on this page sets the **default model for new sessions**; existing sessions retain their selected model [docs/user/guide/providers.md:35-37]().

Sources: `docs/user/guide/providers.md` (lines 8-37)

### 1.2 Advanced Model Configuration Fields

Advanced users can directly edit `$DSH_HOME/profiles/<profile>/cordis.patch.yml` or open it from the UI when the browser runs locally, enabling on-the-fly changes without restarting `dsh` [docs/user/guide/providers.md:46-48](). The `dsh-app-boot` package is responsible for loading these profile patches and composing them into the running application's configuration [packages/boot/app-boot/README.md:12]().

Important advanced fields include:
- **Image input support:** To enable image input support for a model, add an `input` attribute listing supported modalities, e.g., `[text, image]` [docs/user/guide/providers.md:53-71]().
- **Reasoning Effort Levels:** Models can declare different reasoning effort levels via the `reasoningEfforts` map [docs/user/guide/providers.zh.md:113-130](). The special `off` level's behavior can be customized (including sending a special thinking format like `compat.thinkingFormat: deepseek`) to support compatibility quirks of various gateways [docs/user/guide/providers.zh.md:134-145]().

Sources: `docs/user/guide/providers.md` (lines 41-94), `docs/user/guide/providers.zh.md` (lines 111-187), `packages/boot/app-boot/README.md` (line 12)

---

## 2. Cookbooks: Expansion Patterns and Recipes

Cookbooks offer step-by-step guidance for engineers to extend `dsh` by adding workspace packages, vendored packages, tools, hook interceptors, and protocol drivers.

### 2.1 Adding a Workspace Package

When introducing a new `@deepseek-ai/dsh-<name>` package to the monorepo, developers follow a strict checklist enforced by workspace invariant checks [docs/cookbook/adding-a-package.md:1-27]():
1. **Create the Package Structure:** Create a directory under `packages/<group>/<pkg>/` containing `package.json`, `tsconfig.json`, `src/index.ts`, `locale/en.json`, `locale/zh.json`, and `README.md` [docs/cookbook/adding-a-package.md:7-23]().
2. **Package.json Invariants:** Ensure `private: true`, version matching the root `package.json`, `type: module`, `main: "lib/index.js"`, `types: "lib/types/index.d.ts"`, and `@deepseek-ai/cordis` in both peerDependencies and devDependencies [docs/cookbook/adding-a-package.md:27]().
3. **Register in Root Configs:** Add project references in `tsconfig.host.json` or `tsconfig.client.json` as appropriate [docs/cookbook/adding-a-package.md:31-37]().
4. **Determine Topology & Role:** Follow naming conventions (e.g., using suffixes like `Controller`, `Store`, `Registry`, `Runtime`, `Engine`, `Policy`) [docs/cookbook/adding-a-package.md:43-71]().

Sources: `docs/cookbook/adding-a-package.md` (lines 1-71), `scripts/check-workspace-constraints.ts` (lines 1-112)

### 2.2 Adding a Vendored Package

When the harness requires an upstream Cordis package (such as `@cordisjs/plugin-http`), it is added as a fixed-version source under `vendor/` rather than an ordinary npm dependency [docs/cookbook/adding-a-vendored-package.zh.md:5-15]():
1. **Copy the Source:** Place upstream files into `vendor/<dir>/` with a rescoped package name, keeping exports and types, and ensuring `private` is not set (since vendored packages are publishable release members) [docs/cookbook/adding-a-vendored-package.zh.md:9-32]().
2. **Register Root Configurations:** Add path mappings in `tsconfig.base.json` (`"<npm-name>": ["./vendor/<dir>/src"]`) and references in `tsconfig.host.json`, and update `vendor/README.md` [docs/cookbook/adding-a-vendored-package.zh.md:36-44]().
3. **Manifest Guards:** Ensure pre-commit hook constraints pass by updating `vendor/README.md` alongside source modifications [docs/cookbook/adding-a-vendored-package.zh.md:47-49]().

Sources: `docs/cookbook/adding-a-vendored-package.zh.md` (lines 5-59)

### 2.3 Extension Cookbook Patterns (Tools, Hooks, UI, Protocols)

The extension cookbook (`docs/cookbook/extension-cookbook.md`) establishes standard patterns for plugin authors:
- **Tool Plugins:** Register typed definitions into `ctx.tools` via `defineTool()`, declaring parameter schemas, execution bodies, and optional UI presentation metadata [packages/core/tools/src/index.ts:128-153](), [docs/cookbook/extension-cookbook.md:7-10]().
- **Hook Plugins:** Intercept execution pipelines such as `tools/pre-execute` to implement permission gates or policy checks [docs/cookbook/extension-cookbook.md:11-34]().
- **UI Plugins:** Combine durable `session/event` records with transient `agent/assistant-stream` frames to render customized conversation components and handle user input via `agent.followup()` [docs/cookbook/extension-cookbook.md:35-62]().
- **External Protocol Drivers:** Adapt wire peers (like ACP stdio transports) to `ctx.agents`, mapping inbound protocol requests to agent session execution and publishing deltas [docs/cookbook/extension-cookbook.md:64-92]().

Sources: `docs/cookbook/extension-cookbook.md` (lines 1-123), `packages/core/tools/src/index.ts` (lines 128-153)

---

## 3. Agent Corpus & Skills Architecture

### 3.1 The `.agents` Skills & Notes Ecosystem

In-repo agents and maintainers rely on a structured corpus located under `.agents/` and root documentation directories:
- **Skills (`.agents/skills/`):** Autonomous guidance packages (e.g., `dsh-code-review`, `dsh-client-ui-ux`, `dsh-pre-push-checks`) that define verification procedures, testing standards, and review checks for pull requests and code modifications [.agents/skills/dsh-code-review/SKILL.md:1-45](), [.agents/skills/dsh-client-ui-ux/SKILL.md:1-55]().
- **Agent Notes (`notes/`):** Detailed architectural design rationale records that explain non-obvious engineering decisions, protocol trade-offs, and session projection rules [.agents/skills/dsh-code-review/SKILL.md:28]().

Sources: `.agents/skills/dsh-code-review/SKILL.md` (lines 1-45), `.agents/skills/dsh-client-ui-ux/SKILL.md` (lines 1-55)

---

## 4. Diagrams: Natural Language Space to Code Entities

### Diagram 1: Provider Configuration and Resolution

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
    UISettings["SettingsModelsPage"]
    BuiltInProvider["AddBuiltInProvider"]
    CustomProvider["AddCustomProvider"]
    APIKeyInput["APIKeyInput"]
    ModelSelection["ModelPickerDefaultModel"]
    AdvancedConfig["AdvancedConfigYaml"]
  end

  subgraph CodeEntitySpace ["CodeEntitySpace"]
    ConfigFile["cordis.patch.yml"]
    Credentials[".credentials.yaml"]
    ProvidersConfig["LlmPiAiProvidersConfig"]
    LlmPiAiPackage["LlmPiAiPackage"]
    ModelsCatalog["InstalledModelCatalog"]
    WebUIComponent["UiSettingsModelsComponent"]
  end

  UISettings --> APIKeyInput
  APIKeyInput -->|Writes| Credentials
  UISettings --> BuiltInProvider
  UISettings --> CustomProvider
  BuiltInProvider --> ProvidersConfig
  CustomProvider --> ProvidersConfig
  ProvidersConfig --> ConfigFile
  ModelSelection --> ConfigFile
  AdvancedConfig --> ConfigFile
  ProvidersConfig --> LlmPiAiPackage
  LlmPiAiPackage --> ModelsCatalog
  WebUIComponent --> UISettings
```

**Explanation:**  
Users configure providers through the Web UI's Settings page, entering API keys and provider details. Keys are stored securely under `.credentials.yaml`. Provider definitions, including custom or built-in models, are persisted in `cordis.patch.yml` under the `llm-pi-ai:providers` key. The `llm-pi-ai` package loads this to resolve runtime behaviors and model catalogs.

Sources: `docs/user/guide/providers.md` (lines 8-94), `docs/user/guide/providers.zh.md` (lines 9-183)

---

### Diagram 2: Extension Plugin Lifecycle and Cordis Integration

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
    DefineExtension["AuthorCordisPlugin"]
    RegisterService["ExposeServiceOrTool"]
    MountInProfile["MountPluginInCordisYml"]
  end

  subgraph CodeEntitySpace ["CodeEntitySpace"]
    CordisContext["Context"]
    CordisService["Service"]
    ToolsService["ToolsService"]
    ToolsRegister["tools.register"]
    PluginApply["apply(ctx)"]
    AppBoot["DshAppBootService"]
  end

  DefineExtension --> PluginApply
  PluginApply --> CordisContext
  CordisContext --> CordisService
  CordisService --> ToolsService
  ToolsService --> ToolsRegister
  MountInProfile --> AppBoot
  AppBoot --> CordisContext
```

**Explanation:**  
Extension plugins implement a standard Cordis `apply(ctx)` function receiving a `Context` instance. Services and tools register into core registries such as `ToolsService` via `ctx.tools.register()`. Application boot components mount these plugins based on profile patch configurations.

Sources: `packages/core/tools/src/index.ts` (lines 99-153), `docs/cookbook/extension-cookbook.md` (lines 7-30)

---

## 5. Summary Tables

### 5.1 User Guide – Configuring Providers

| Operation | UI Location | Config Files/Keys | Related Package/Code |
|---|---|---|---|
| Add built-in provider | Settings → Models → Add provider | `$DSH_HOME/.credentials.yaml`, `$DSH_HOME/profiles/<profile>/cordis.patch.yml` | `packages/llm/llm-pi-ai` [docs/user/guide/providers.md:9-48]() |
| Add custom provider | Settings → Models → Add custom provider | Same as above plus protocol and model fields | `llm-pi-ai` config loader [docs/user/guide/providers.md:21-27]() |
| Fetch model catalog | Models page "Fetch available models" button | API call to provider endpoint | Provider adapter implementations [docs/user/guide/providers.md:29-33]() |
| Advanced configuration | `$DSH_HOME/profiles/<profile>/cordis.patch.yml` | `input` modalities, reasoning levels, compatibility flags | See config catalog & pi-ai adapter [docs/user/guide/providers.md:43-46]() |

Sources: `docs/user/guide/providers.md` (lines 8-94)

### 5.2 Cookbook – Extension Recipes

| Recipe Type | Purpose | Primary Extension Point / API | Example Reference |
|---|---|---|---|
| Tool Plugin | Expose typed functions to models | `ctx.tools.register(defineTool(...))` | `docs/cookbook/adding-a-tool.md` [docs/cookbook/extension-cookbook.md:7-10]() |
| Hook Plugin | Intercept tool calls or enforce policy | `ctx.on('tools/pre-execute', ...)` | `docs/cookbook/extension-cookbook.md` [docs/cookbook/extension-cookbook.md:11-34]() |
| UI Plugin | Render custom chat components or streams | `ctx.on('agent/assistant-stream', ...)` | `docs/cookbook/extension-cookbook.md` [docs/cookbook/extension-cookbook.md:35-62]() |
| Protocol Driver | Bridge external wire peers to agents | `ctx.agents`, session persistence | `packages/acp/acp` [docs/cookbook/extension-cookbook.md:64-92]() |

Sources: `docs/cookbook/extension-cookbook.md` (lines 1-123)

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/architecture.i18n.yaml](docs/architecture.i18n.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh.md](docs/architecture.zh.md)
- [docs/cookbook/adding-a-package.i18n.yaml](docs/cookbook/adding-a-package.i18n.yaml)
- [docs/cookbook/adding-a-package.md](docs/cookbook/adding-a-package.md)
- [docs/cookbook/adding-a-package.zh.md](docs/cookbook/adding-a-package.zh.md)
- [docs/cookbook/adding-a-vendored-package.i18n.yaml](docs/cookbook/adding-a-vendored-package.i18n.yaml)
- [docs/cookbook/adding-a-vendored-package.zh.md](docs/cookbook/adding-a-vendored-package.zh.md)
- [docs/glossary.i18n.yaml](docs/glossary.i18n.yaml)
- [docs/glossary.md](docs/glossary.md)
- [docs/glossary.zh.md](docs/glossary.zh.md)
- [docs/subsystems/core.i18n.yaml](docs/subsystems/core.i18n.yaml)
- [docs/subsystems/core.md](docs/subsystems/core.md)
- [docs/subsystems/core.zh.md](docs/subsystems/core.zh.md)
- [docs/testing.i18n.yaml](docs/testing.i18n.yaml)
- [docs/testing.md](docs/testing.md)
- [docs/testing.zh.md](docs/testing.zh.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/core/agent-loop/README.i18n.yaml](packages/core/agent-loop/README.i18n.yaml)
- [packages/core/agent-loop/README.md](packages/core/agent-loop/README.md)
- [packages/core/agent-loop/README.zh.md](packages/core/agent-loop/README.zh.md)
- [packages/core/agent-loop/src/agent.ts](packages/core/agent-loop/src/agent.ts)
- [packages/core/agent-loop/src/index.ts](packages/core/agent-loop/src/index.ts)
- [packages/core/agent-loop/tests/agent.spec.ts](packages/core/agent-loop/tests/agent.spec.ts)
- [packages/core/agent-loop/tests/cancel.spec.ts](packages/core/agent-loop/tests/cancel.spec.ts)
- [packages/core/agent-loop/tests/config-session-id.spec.ts](packages/core/agent-loop/tests/config-session-id.spec.ts)
- [packages/core/agent-loop/tests/contract-regressions.spec.ts](packages/core/agent-loop/tests/contract-regressions.spec.ts)
- [packages/core/agent-loop/tests/coverage-edges.spec.ts](packages/core/agent-loop/tests/coverage-edges.spec.ts)
- [packages/core/agent-loop/tests/interception.spec.ts](packages/core/agent-loop/tests/interception.spec.ts)
- [packages/core/agent-loop/tests/loop.spec.ts](packages/core/agent-loop/tests/loop.spec.ts)
- [packages/core/agent-loop/tests/resume.spec.ts](packages/core/agent-loop/tests/resume.spec.ts)
- [packages/core/agent-loop/tests/scope-lifecycle.spec.ts](packages/core/agent-loop/tests/scope-lifecycle.spec.ts)
- [packages/core/agent/README.i18n.yaml](packages/core/agent/README.i18n.yaml)
- [packages/core/agent/README.md](packages/core/agent/README.md)
- [packages/core/agent/README.zh.md](packages/core/agent/README.zh.md)
- [packages/core/agent/src/index.ts](packages/core/agent/src/index.ts)
- [packages/core/agent/src/types.ts](packages/core/agent/src/types.ts)
- [packages/core/agent/tests/agent.spec.ts](packages/core/agent/tests/agent.spec.ts)
- [scripts/doc-budgets.manifest.json](scripts/doc-budgets.manifest.json)

</details>



This glossary defines key codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the DeepSeek Harness (`dsh`) repository. It serves as a technical reference for onboarding engineers to understand how natural language and domain concepts are mapped and implemented as code entities within the system.

---

## Core Concepts & Framework

### Cordis
The foundational plugin framework used by `dsh`. Cordis organizes system functionality as injectable, reversible plugin units operating on a shared typed `Context` (`ctx`). All subsystems—such as the agent loop, tools, session persistence, LLM adapters, and UI—are implemented as Cordis plugins. This design allows an extensible, no-privileged-core architecture where new plugins can be added alongside existing ones without core modification. Plugins contribute services, event declarations, and reversible effects.
Sources: [docs/architecture.md:9-14]()

### Context (`ctx`)
The shared typed object that represents the current runtime environment within `dsh`. It is passed to and injected in all plugins. Each capability exposes its API surface on a unique key of `ctx`. For example:
- `ctx.llm` — LLM interaction (query, streaming)
- `ctx.tools` — Tool registry and execution service
- `ctx.sessions` — Session log and persistence layer
- `ctx.agentLoop` — Agent driver instance services
This central context unifies services and event dispatch in a composable fashion.
Sources: [docs/architecture.md:57-66]()

### Service
An abstract capability interface contributed by plugins to the `ctx`. Services define contracts and allow interchangeable implementations. They provide the API for domain functionality such as tool execution or session management.
For example, the tool runtime service (`ctx.tools`) coordinates tool registration, guarded invocation, and SDK generation.
Sources: [docs/architecture.md:57-66]()

### Profile
A profile is a named, runtime composition of ordered bundles and optional patch overlays that define a running instance of DeepSeek Harness. Profiles reside in the Harness home directory (`$DSH_HOME/profiles/`). They specify which bundles load and their layering order, optionally including user patches (`cordis.patch.yml`). Profiles form declarative boot configurations for different application modes (e.g., `web`, `headless`, `sdk`). Profiles allow dynamic updates via hot patch reloads.
Sources: [docs/architecture.md:15-27]()

### Bundle
A bundle is a packaged collection of Cordis YAML config rows and plugin code modules forming a feature or subsystem. Bundles are composable and patchable. Bundles correspond to discrete units of capability such as the base runtime (`dsh-base`), the web UI (`dsh-web-app`), or tooling. Bundles declare themselves in their `package.json` under the `dsh.bundle` field.
Sources: [docs/architecture.md:19-25]()

### Capability Seam
An architectural pattern in `dsh` where each domain capability is represented by a service interface with interchangeable implementations. Consumers depend on the seam interface, not concrete providers, enabling extensibility and pluggable backend substitution. Major seams include:
- Filesystem (`ctx.fs`)
- Tooling (`ctx.tools`)
- Subprocess (`ctx.subprocess`)
- Sandbox (`ctx.sandbox`)
Providers implement the seam interface and are injected during plugin composition.
Sources: [docs/architecture.md:67-75]()

Sources: [docs/architecture.md:9-75]()

---

## Agent & Execution Loop

### Turn
A fundamental unit of conversation or agent activity spanning an input claim through one or more output productions, finalizing when no work remains pending. Turns are tracked and bounded in the `ReactLoopAgent`. Each turn encompasses multiple steps that correspond to incremental LLM request cycles and tool calls.
Sources: [docs/architecture.zh.md:87-110]()

### Step
A step is a single logical iteration within a turn consisting primarily of one LLM call followed by any resulting tool executions. Steps are reflected in the `agent/pre-step` waterfall event and the append-only session event stream. Each step produces user-visible messages and effects.
Sources: [docs/architecture.zh.md:87-110]()

### Inbox
The thread-safe message queue of user inputs, steering messages, and injections for an Agent. The inbox supports splice operations that combine claiming (consuming), inserting, and clearing messages with indexed targeting for "next-step" or "next-turn" messages. Its implementation is `ReactLoopInbox` which manages the state for the agent loop.

Inbox types:
- `InboxState` — typed memory state with user-message arrays [packages/core/agent/src/types.ts:43-46]()
- `InboxWireState` — JSON-safe serializable form for streaming/projection [packages/core/agent/src/types.ts:54-57]()

Sources: [packages/core/agent-loop/src/agent.ts:112-155](), [packages/core/agent/src/types.ts:39-57]()

### Waterfall Event
A Cordis event pattern where multiple listeners run sequentially. Each listener calls a `next()` continuation to propagate the event or halt it, allowing layered interception, augmentation, or rejection. Examples include:
- `agent/pre-step` — decides acceptance or rejection of the next step input [docs/architecture.zh.md:93-112]()
- `tools/pre-execute` — approval or transformation of a tool call before execution [docs/architecture.zh.md:105-112]()

Sources: [docs/architecture.zh.md:112]()

### Code Mode
A special execution mode where the agent outputs code snippets instead of direct tool calls. The canonical tool `run_code` executes code dynamically, interfacing with an SDK-generated API exposing available tools to the code. This approach supports complex logic expression beyond direct tool calls.
Sources: [packages/core/agent-loop/README.md:75]()

#### Diagram: Natural Language Space to Agent Loop Code Entities

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL_Turn["Turn"]
        NL_Step["Step"]
        NL_Inbox["Inbox"]
    end

    subgraph "CodeEntitySpace"
        ReactLoopAgent["ReactLoopAgent\n(packages/core/agent-loop/src/agent.ts)"]
        SessionEvent["SessionEvent\n(packages/core/session/src/types.ts)"]
        AgentPreStep["agent/pre-step (Waterfall Event)\n(packages/core/agent/README.md)"]
        InboxSplice["ReactLoopInbox.splice()\n(packages/core/agent-loop/src/inbox.ts)"]
        InboxState["InboxState\n(packages/core/agent/src/types.ts)"]
    end

    NL_Turn --> ReactLoopAgent
    NL_Step --> AgentPreStep
    NL_Step --> SessionEvent
    NL_Inbox --> InboxSplice
    NL_Inbox --> InboxState
```
Sources: [docs/architecture.md:57-76](), [packages/core/agent-loop/src/agent.ts:112-155](), [packages/core/agent/src/types.ts:39-57]()

---

## Data & Persistence

### Session Log
A durable append-only event log persisting all session data including conversation turns, model messages, tool invocations, and state changes. This log forms the ground truth of a session’s memory and state. Events are represented as typed `SessionEvent` unions and streamed into session projections and UI.
Sources: [docs/architecture.md:57-66]()

### Surface
An in-memory projection built from the session log that optimizes session state queries and maintains derived views, such as conversation threads or prompt contexts. Surfaces enable incremental reuse avoiding repeated full history scans.
Sources: [packages/core/agent-loop/src/agent.ts:146-147]()

### deriveMessages()
A core utility reading session events to produce a filtered, annotated message list for LLM prompt assembly. Handles filtering, deduplication, and metadata for constructing model inputs.
Sources: [packages/core/agent-loop/README.md:75]()

### SCHEMA_VERSION
A monotonic schema version integer used by the SQLite persistence backend to ensure compatibility and migrate persisted session files.
Sources: [docs/architecture.md:57-66]()

Sources: [docs/architecture.md:57-66](), [packages/core/agent-loop/src/agent.ts:146-147]()

---

## Tooling & Interaction

### Tool Runtime (`ctx.tools`)
The service managing the registration, catalog, and guarded execution lifecycle of tools exposed to agents. Coordinates tool schemas, input validation, guarded execution, and orchestrates the execution waterfall phases: `pre-execute`, `execute`, and `post-execute`.
Sources: [docs/architecture.md:61-66]()

### Tool Execution Waterfall
Tool invocation is structured into three waterfall event phases:
- **Pre-execute:** Invocation approval, access control, or modification decides whether to permit or transform the call. [docs/architecture.zh.md:105-112]()
- **Execute:** The synchronous or asynchronous function implementing the tool’s effect. [docs/architecture.zh.md:105-112]()
- **Post-execute:** Side-effects after execution, such as logging or call result transformation. [docs/architecture.zh.md:105-112]()

Sources: [docs/architecture.zh.md:105-112]()

### Approval Seam
A capability seam used to solicit approval or permission for tool execution via interactive waterfall events (`approval/request`). Enables policy-driven or human-in-the-loop decision making before sensitive operations proceed.
Sources: [docs/architecture.md:23-24]()

#### Diagram: Natural Language Space to Tooling & SDK Code Entities

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL_ToolCall["Tool Call from Agent"]
        NL_PermissionRequest["Permission/Approval Request"]
        NL_ToolSDK["Tools SDK Provided to Agent"]
    end
    
    subgraph "CodeEntitySpace"
        ToolRuntime["ToolRuntime Service\n(ctx.tools, packages/core/tools/src/index.ts)"]
        ToolsPreExecute["tools/pre-execute (Waterfall Event)\n(docs/architecture.zh.md)"]
        ToolsSdkRenderer["renderToolsSdk\n(packages/core/tools/src/sdk.ts)"]
        RunCodeTool["RUN_CODE_NAME ('run_code') Tool Identifier\n(packages/core/tools/src/code-mode.ts)"]
    end

    NL_ToolCall --> ToolRuntime
    NL_PermissionRequest --> ToolsPreExecute
    NL_ToolSDK --> ToolsSdkRenderer
    NL_ToolSDK --> RunCodeTool
```
Sources: [docs/architecture.md:61-66](), [docs/architecture.zh.md:105-112]()

---

## Domain Jargon & Abbreviations

| Term | Meaning | Code Reference |
|---|---|---|
| **ACP** | Agent Client Protocol: an automation-centric RPC protocol for driving agents, including subagent orchestration. | [docs/architecture.md:23-24]() |
| **BFF** | Backend-For-Frontend: the API layer, often implemented using the Typert RPC framework, serving the Web UI client. | [docs/architecture.md:51-54]() |
| **DSH_HOME** | The default filesystem directory where DeepSeek Harness stores user data such as profiles and presets. Defaults to `~/.dsh`. | [docs/architecture.md:17-18]() |
| **Landlock** | Linux kernel security module utilized by the sandbox-local provider to enforce filesystem access restrictions securely. | [docs/architecture.md:23-24]() |
| **MCP** | Model Context Protocol: bridging external tooling systems as native tools within `dsh`. | [docs/architecture.md:23-24]() |
| **Typert** | Type-safe RPC code generation framework powering Host/Client remote declarations and proxies. Uses decorators `@Remote`, `@RemoteScope`. | [packages/core/agent/src/types.ts:28-36]() |
| **Zstandard** | A high-performance compression algorithm used internally for compacting session artifacts and persisted data. | Internal detail, no direct file |

Sources: [docs/architecture.md:17-54](), [packages/core/agent/src/types.ts:28-36]()

---

# Summary

This glossary provides a focused overview of key terminology and domain concepts in DeepSeek Harness with precision mappings to source code entities. It highlights core architectural paradigms such as the pervasive use of the Cordis plugin and context model, the agent execution loop with turn/step/inbox abstractions, session persistence as an append-only event log, and tool runtime with guarded execution via waterfall events and an SDK code generation mode. The included diagrams visualize how natural language and domain parlance map cleanly to classes, services, event types, and plugins—facilitating onboarding and effective system extension.

Sources:
- [docs/architecture.md:9-75]()
- [docs/architecture.zh.md:87-112]()
- [packages/core/agent-loop/src/agent.ts:112-155]()
- [packages/core/agent/src/types.ts:39-57]()