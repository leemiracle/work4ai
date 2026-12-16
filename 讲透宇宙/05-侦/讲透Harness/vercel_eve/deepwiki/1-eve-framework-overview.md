<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 1 Eve Framework Overview · fetched 2026-11-13 -->

# Eve Framework Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/assets/eve.svg](.github/assets/eve.svg)
- [.syncpackrc.json](.syncpackrc.json)
- [README.md](README.md)
- [apps/fixtures/weather-agent/README.md](apps/fixtures/weather-agent/README.md)
- [apps/fixtures/weather-agent/agent/agent.ts](apps/fixtures/weather-agent/agent/agent.ts)
- [docs/README.md](docs/README.md)
- [docs/getting-started.mdx](docs/getting-started.mdx)
- [docs/guides/auth-and-route-protection.md](docs/guides/auth-and-route-protection.md)
- [docs/guides/frontend/nuxt.mdx](docs/guides/frontend/nuxt.mdx)
- [docs/guides/frontend/sveltekit.mdx](docs/guides/frontend/sveltekit.mdx)
- [packages/eve-buzz-acp-adapter/CHANGELOG.md](packages/eve-buzz-acp-adapter/CHANGELOG.md)
- [packages/eve-buzz-acp-adapter/package.json](packages/eve-buzz-acp-adapter/package.json)
- [packages/eve-self-modification/CHANGELOG.md](packages/eve-self-modification/CHANGELOG.md)
- [packages/eve-self-modification/package.json](packages/eve-self-modification/package.json)
- [packages/eve/CHANGELOG.md](packages/eve/CHANGELOG.md)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/src/channel/auth/oidc.ts](packages/eve/src/channel/auth/oidc.ts)
- [packages/eve/src/public/channels/auth.test.ts](packages/eve/src/public/channels/auth.test.ts)
- [packages/eve/src/public/channels/auth.ts](packages/eve/src/public/channels/auth.ts)
- [packages/eve/src/runtime/connections/principal.test.ts](packages/eve/src/runtime/connections/principal.test.ts)
- [packages/eve/src/runtime/connections/principal.ts](packages/eve/src/runtime/connections/principal.ts)
- [packages/eve/src/setup/boxes/select-model.test.ts](packages/eve/src/setup/boxes/select-model.test.ts)
- [packages/eve/src/setup/boxes/select-model.ts](packages/eve/src/setup/boxes/select-model.ts)
- [packages/eve/src/shared/default-agent-model.ts](packages/eve/src/shared/default-agent-model.ts)
- [packages/eve/src/shared/vercel-project.ts](packages/eve/src/shared/vercel-project.ts)
- [packages/eve/test/runtime-agent-graph.test.ts](packages/eve/test/runtime-agent-graph.test.ts)
- [packages/eve/test/scenarios/compile-agent.scenario.test.ts](packages/eve/test/scenarios/compile-agent.scenario.test.ts)
- [packages/eve/test/setup/mock-ai-gateway.ts](packages/eve/test/setup/mock-ai-gateway.ts)
- [scripts/assert-changeset-publish-packages.mjs](scripts/assert-changeset-publish-packages.mjs)

</details>



Eve is a **filesystem-first framework** for building durable backend AI agents [packages/eve/package.json:5](). In Eve, the authoring interface is the filesystem itself: agent capabilities such as tools, skills, and channels are defined by placing files into conventional directory "slots" [README.md:17-22](). 

The framework handles the complexities of agent orchestration, durable execution (via stateful session/turn/step workflows), state management, and human-in-the-loop (HITL) interactions, enabling developers to focus entirely on application logic [README.md:100-108]().

For detailed guidance on setting up your first project, see [Getting Started](#1.1). For filesystem rules and slot conventions, see [Project Layout & Filesystem Conventions](#1.2). For details on monorepo packages, exports, and binaries, see [Package Topology & Module Exports](#1.3).

---

## Core Philosophy & Key Concepts

Eve operates on several guiding principles:
- **Filesystem-First**: The physical structure of the `agent/` directory defines the agent's executable surface [README.md:20-22]().
- **Path-Derived Naming**: Identifiers are resolved automatically from file paths (e.g., `agent/tools/get_weather.ts` maps to the tool `get_weather`) [docs/getting-started.mdx:67-73]().
- **Durable by Default**: Conversations survive serverless redeploys and process crashes through managed session/turn/step semantics [packages/eve/CHANGELOG.md:7-12]().
- **Framework Portability**: Powered by Nitro, Eve agents can run locally, on Vercel, or within standard container environments [packages/eve/package.json:20-21]().

**Diagram: Authoring Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space (Authoring)"
        A["Agent Instructions"]
        B["Custom Tool"]
        C["Durable State"]
        D["Message Channel"]
        E["Extension Mounting"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["instructions.md"]
        B1["defineTool()"]
        C1["defineState()"]
        D1["defineChannel()"]
        E1["defineExtension()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```
Sources: [README.md:24-37](), [packages/eve/package.json:109-113](), [packages/eve/package.json:189-193]()

### Key Concepts Summary

| Concept | Description | Code / Path Pointer |
| :--- | :--- | :--- |
| **Agent** | A directory containing instructions and capabilities. | `agent/` [README.md:25-37]() |
| **Instructions** | The foundational system prompt. | `agent/instructions.md` [README.md:28]() |
| **Tools** | Typed functions the model can invoke. | `defineTool` [README.md:78-87]() |
| **Skills** | Procedures or prompt sequences loaded on demand. | `agent/skills/` [README.md:31-32]() |
| **Channels** | Interfaces for messaging and HTTP entry points. | `agent/channels/` [README.md:33-34]() |
| **Durable Sessions** | Persistent conversation states with crash recovery. | `packages/eve/CHANGELOG.md:7-12]()` |

Sources: [README.md:25-37](), [packages/eve/CHANGELOG.md:7-12]()

---

## Repository Organization

The `vercel/eve` repository is structured as a monorepo managed via `pnpm` workspaces and `Turborepo` [.syncpackrc.json:3-11](). 

**Diagram: Monorepo Package Topology**
```mermaid
graph LR
    subgraph "packages/"
        EVE["eve"]
        CAT["@eve/catalog"]
        MOD["@eve/self-modification"]
        ACP["@eve/buzz-acp-adapter"]
    end

    subgraph "apps/"
        DOCS["docs"]
        BENCH["benchmarks"]
    end

    CAT --> EVE
    MOD --> EVE
    ACP --> EVE
    EVE --> DOCS
    EVE --> BENCH
```
Sources: [packages/eve/package.json:2-35](), [packages/eve-self-modification/package.json:2-10](), [packages/eve-buzz-acp-adapter/package.json:2-10]()

- **`packages/eve`**: The core framework engine, CLI runner, and public authoring exports [packages/eve/package.json:2-35]().
- **`packages/eve-self-modification`**: Extension runtime allowing agents to safely inspect, modify, and install capabilities [packages/eve-self-modification/package.json:2-10]().
- **`packages/eve-buzz-acp-adapter`**: Buzz Agent Client Protocol compatibility adapter [packages/eve-buzz-acp-adapter/package.json:2-10]().
- **`apps/`**: Workspaces containing documentation (`docs`), evaluation suites, templates, and benchmarking apps [packages/eve/package.json:20-21]().

---

## Child Sections

For deep-diving into specific architectural tiers of Eve, consult the following child pages:

- **[Getting Started](#1.1)**: Scaffolding a project with `npx eve@latest init`, running `eve dev`, and reviewing the minimal quick-start template [docs/getting-started.mdx:21-57]().
- **[Project Layout & Filesystem Conventions](#1.2)**: Comprehensive specification of `agent/` slots (`tools/`, `skills/`, `channels/`, `hooks/`, etc.) and path-derived naming rules [docs/getting-started.mdx:61-116]().
- **[Package Topology & Module Exports](#1.3)**: Detailed breakdown of conditional module export maps, binaries, and monorepo workspace dependencies [packages/eve/package.json:33-200]().

Sources: [packages/eve/package.json:33-200](), [docs/getting-started.mdx:21-116]()

---

