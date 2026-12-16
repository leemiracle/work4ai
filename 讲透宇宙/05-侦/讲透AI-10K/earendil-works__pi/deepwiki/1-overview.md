<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/agent/CHANGELOG.md](packages/agent/CHANGELOG.md)
- [packages/agent/package.json](packages/agent/package.json)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/models.generated.ts](packages/ai/src/models.generated.ts)
- [packages/coding-agent/CHANGELOG.md](packages/coding-agent/CHANGELOG.md)
- [packages/coding-agent/package.json](packages/coding-agent/package.json)
- [packages/tui/CHANGELOG.md](packages/tui/CHANGELOG.md)
- [packages/tui/package.json](packages/tui/package.json)
- [scripts/build-binaries.sh](scripts/build-binaries.sh)
- [scripts/check-pinned-deps.mjs](scripts/check-pinned-deps.mjs)
- [scripts/check-ts-relative-imports.mjs](scripts/check-ts-relative-imports.mjs)
- [scripts/create-source-archive.sh](scripts/create-source-archive.sh)
- [scripts/local-release.mjs](scripts/local-release.mjs)
- [scripts/publish-release-announcement.mjs](scripts/publish-release-announcement.mjs)
- [scripts/publish-release-announcement.test.mjs](scripts/publish-release-announcement.test.mjs)
- [scripts/publish.mjs](scripts/publish.mjs)
- [scripts/release-packages.mjs](scripts/release-packages.mjs)
- [scripts/release-packages.test.mjs](scripts/release-packages.test.mjs)
- [scripts/release.mjs](scripts/release.mjs)
- [scripts/sync-versions.js](scripts/sync-versions.js)
- [scripts/sync-versions.test.mjs](scripts/sync-versions.test.mjs)

</details>



## Purpose and Scope

The `pi` repository is an npm-workspaces monorepo containing reusable packages and applications. Its package set includes the coding-agent CLI, AI and agent libraries, and supporting components; the workspace also includes the `apps/p2` and `apps/p3` applications [package.json:1-12](), [packages/coding-agent/package.json:2-5](). This page introduces how those parts fit together; it does not replace the detailed architecture and package guides.

For installation, first-run setup, authentication, and running the CLI, see [Getting Started](#1.1). For workspace layout, package responsibilities, dependency relationships, and build details, see [Monorepo Structure and Build System](#1.2).

Sources: [package.json:1-12](), [packages/coding-agent/package.json:2-5]()

---

## Package Architecture and Applications

The workspace includes packages under `packages/*` and applications under `apps/*` [package.json:5-12](). At a high level, `pi-ai` provides the LLM API and model catalog, `pi-agent-core` provides the agent loop, `pi-tui` provides terminal UI primitives, and `pi-coding-agent` combines these libraries into the `pi` CLI and an embeddable package [packages/ai/package.json:2-4](), [packages/agent/package.json:2-6](), [packages/tui/package.json:2-5](), [packages/coding-agent/package.json:2-18](). The applications also depend on shared packages: the lockfile lists Chord, AI, durable, environment, MCP, schema, telemetry, and TUI packages among `apps/p2` dependencies, and Chord, schema, and telemetry among `apps/p3` dependencies [package-lock.json:32-59](), [package-lock.json:114-133]().

| Package or app | High-level role | Codebase pointers |
|:---|:---|:---|
| `@earendil-works/pi-ai` | Unified LLM API and model catalog. | `packages/ai/package.json`; generated `MODELS` registry in `packages/ai/src/models.generated.ts` [packages/ai/package.json:2-4](), [packages/ai/src/models.generated.ts:48-61]() |
| `@earendil-works/pi-agent-core` | General-purpose agent loop and state management, built on `pi-ai` and `pi-schema`. | `packages/agent/package.json` [packages/agent/package.json:2-6](), [packages/agent/package.json:25-28]() |
| `@earendil-works/pi-tui` | Terminal UI library with differential rendering. | `packages/tui/package.json` [packages/tui/package.json:2-5]() |
| `@earendil-works/pi-coding-agent` | Coding-agent CLI package, with a `pi` executable and public package entry point. | `packages/coding-agent/package.json` [packages/coding-agent/package.json:2-18]() |
| `@earendil-works/pi-durable`, `@earendil-works/pi-env`, `@earendil-works/pi-mcp`, `@earendil-works/pi-codemode`, `@earendil-works/pi-schema`, `@earendil-works/pi-telemetry` | Supporting libraries used across the workspace and applications. | Workspace dependency entries for `apps/p2` and `apps/p3` [package-lock.json:32-59](), [package-lock.json:114-133]() |
| `@earendil-works/chord` | Shared runtime dependency of the applications. | `apps/p2` and `apps/p3` dependency entries [package-lock.json:32-59](), [package-lock.json:114-123]() |
| `apps/p2` | Application depending on Chord and several pi libraries, including AI, durable, environment, MCP, schema, telemetry, and TUI. | Lockfile workspace dependency entry [package-lock.json:32-59]() |
| `apps/p3` | Application depending on Chord, schema, and telemetry; AI and durable are listed as development dependencies. | Lockfile workspace dependency entry [package-lock.json:114-133]() |

Sources: [package.json:5-12](), [package-lock.json:32-59](), [package-lock.json:114-133](), [packages/ai/package.json:2-4](), [packages/ai/src/models.generated.ts:48-61](), [packages/agent/package.json:2-6](), [packages/agent/package.json:25-28](), [packages/tui/package.json:2-5](), [packages/coding-agent/package.json:2-18]()

---

## System Concept Maps

These diagrams connect user-facing concepts to names and package entries that can be located in the repository. They show broad relationships, not a complete runtime call sequence.

**From user request to agent and provider packages**
```mermaid
graph TD
    User["User prompt"] --> CLI["pi executable"]
    CLI --> CodingAgent["@earendil-works/pi-coding-agent"]
    CodingAgent --> AgentCore["@earendil-works/pi-agent-core"]
    AgentCore --> PiAI["@earendil-works/pi-ai"]
    PiAI --> Models["MODELS in models.generated.ts"]
    PiAI --> Provider["Provider adapters"]
    AgentCore --> Schema["@earendil-works/pi-schema"]
    CodingAgent --> TUI["@earendil-works/pi-tui"]
```
Sources: [packages/coding-agent/package.json:9-18](), [packages/coding-agent/package.json:43-49](), [packages/agent/package.json:2-6](), [packages/agent/package.json:25-28](), [packages/ai/package.json:2-4](), [packages/ai/src/models.generated.ts:1-2](), [packages/ai/src/models.generated.ts:48-61](), [packages/tui/package.json:2-5]()

**From workspace packages to p2 and p3**
```mermaid
graph LR
    Chord["@earendil-works/chord"] --> P2["apps/p2"]
    PiAI["@earendil-works/pi-ai"] --> P2
    PiDurable["@earendil-works/pi-durable"] --> P2
    PiEnv["@earendil-works/pi-env"] --> P2
    PiMcp["@earendil-works/pi-mcp"] --> P2
    PiTui["@earendil-works/pi-tui"] --> P2
    Chord --> P3["apps/p3"]
    PiSchema["@earendil-works/pi-schema"] --> P3
    PiTelemetry["@earendil-works/pi-telemetry"] --> P3
    PiAI --> P3Dev["apps/p3 development dependency"]
    PiDurable --> P3Dev
```
Sources: [package-lock.json:32-59](), [package-lock.json:114-133]()

---

## Core Concepts and Child Sections

The repository separates reusable libraries from applications: packages supply capabilities that application workspaces compose, while `pi-coding-agent` is separately packaged with a CLI binary and a public module entry point [package.json:5-12](), [packages/coding-agent/package.json:9-18](). The workspace build script makes this relationship operational by building shared packages in sequence, including `pi-ai`, `pi-agent-core`, and `pi-coding-agent` [package.json:13-16]().

For the onboarding path, see [Getting Started](#1.1). For package boundaries, the workspace dependency graph, and build pipeline, see [Monorepo Structure and Build System](#1.2).

Sources: [package.json:5-16](), [packages/coding-agent/package.json:9-18]()

---

