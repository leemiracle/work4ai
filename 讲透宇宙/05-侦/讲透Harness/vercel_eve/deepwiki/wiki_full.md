# Page: Eve Framework Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/registry/channel/web/app/_components/agent-chat.tsx](apps/docs/registry/channel/web/app/_components/agent-chat.tsx)
- [apps/docs/registry/channel/web/app/_components/agent-message.tsx](apps/docs/registry/channel/web/app/_components/agent-message.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx](apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/question.tsx](apps/docs/registry/channel/web/components/ai-elements/question.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/tool.tsx](apps/docs/registry/channel/web/components/ai-elements/tool.tsx)
- [docs/README.md](docs/README.md)
- [docs/getting-started.mdx](docs/getting-started.mdx)
- [docs/guides/auth-and-route-protection.md](docs/guides/auth-and-route-protection.md)
- [docs/guides/frontend/nuxt.mdx](docs/guides/frontend/nuxt.mdx)
- [docs/guides/frontend/sveltekit.mdx](docs/guides/frontend/sveltekit.mdx)
- [docs/guides/frontend/use-eve-agent-svelte.mdx](docs/guides/frontend/use-eve-agent-svelte.mdx)
- [docs/guides/frontend/use-eve-agent-vue.mdx](docs/guides/frontend/use-eve-agent-vue.mdx)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/telemetry.md](docs/reference/telemetry.md)
- [packages/eve/src/channel/auth/oidc.ts](packages/eve/src/channel/auth/oidc.ts)
- [packages/eve/src/cli/commands/agent-prompt/scaffold.md](packages/eve/src/cli/commands/agent-prompt/scaffold.md)
- [packages/eve/src/cli/commands/init-agent-workspace.ts](packages/eve/src/cli/commands/init-agent-workspace.ts)
- [packages/eve/src/cli/commands/init-git.scenario.test.ts](packages/eve/src/cli/commands/init-git.scenario.test.ts)
- [packages/eve/src/cli/commands/init-git.ts](packages/eve/src/cli/commands/init-git.ts)
- [packages/eve/src/cli/commands/init-install.ts](packages/eve/src/cli/commands/init-install.ts)
- [packages/eve/src/cli/commands/init-recovery.ts](packages/eve/src/cli/commands/init-recovery.ts)
- [packages/eve/src/cli/commands/init-target.integration.test.ts](packages/eve/src/cli/commands/init-target.integration.test.ts)
- [packages/eve/src/cli/commands/init-target.ts](packages/eve/src/cli/commands/init-target.ts)
- [packages/eve/src/cli/commands/init-telemetry.ts](packages/eve/src/cli/commands/init-telemetry.ts)
- [packages/eve/src/cli/commands/init.integration.test.ts](packages/eve/src/cli/commands/init.integration.test.ts)
- [packages/eve/src/cli/commands/init.ts](packages/eve/src/cli/commands/init.ts)
- [packages/eve/src/cli/run.test.ts](packages/eve/src/cli/run.test.ts)
- [packages/eve/src/cli/run.ts](packages/eve/src/cli/run.ts)
- [packages/eve/src/cli/telemetry/index.test.ts](packages/eve/src/cli/telemetry/index.test.ts)
- [packages/eve/src/cli/telemetry/index.ts](packages/eve/src/cli/telemetry/index.ts)
- [packages/eve/src/client/eve-agent-store.test.ts](packages/eve/src/client/eve-agent-store.test.ts)
- [packages/eve/src/client/eve-agent-store.ts](packages/eve/src/client/eve-agent-store.ts)
- [packages/eve/src/public/channels/auth.test.ts](packages/eve/src/public/channels/auth.test.ts)
- [packages/eve/src/public/channels/auth.ts](packages/eve/src/public/channels/auth.ts)
- [packages/eve/src/react/use-eve-agent.ts](packages/eve/src/react/use-eve-agent.ts)
- [packages/eve/src/runtime/connections/principal.test.ts](packages/eve/src/runtime/connections/principal.test.ts)
- [packages/eve/src/runtime/connections/principal.ts](packages/eve/src/runtime/connections/principal.ts)
- [packages/eve/src/setup/scaffold/create/add-to-project.ts](packages/eve/src/setup/scaffold/create/add-to-project.ts)
- [packages/eve/src/setup/scaffold/create/project.ts](packages/eve/src/setup/scaffold/create/project.ts)
- [packages/eve/src/setup/scaffold/create/web-template.ts](packages/eve/src/setup/scaffold/create/web-template.ts)
- [packages/eve/src/setup/scaffold/index.integration.test.ts](packages/eve/src/setup/scaffold/index.integration.test.ts)
- [packages/eve/src/setup/scaffold/index.ts](packages/eve/src/setup/scaffold/index.ts)
- [packages/eve/src/setup/scaffold/update/channels.ts](packages/eve/src/setup/scaffold/update/channels.ts)
- [packages/eve/src/setup/scaffold/update/package-json.ts](packages/eve/src/setup/scaffold/update/package-json.ts)
- [packages/eve/src/setup/scaffold/workspace-root.ts](packages/eve/src/setup/scaffold/workspace-root.ts)
- [packages/eve/src/shared/vercel-project.ts](packages/eve/src/shared/vercel-project.ts)
- [packages/eve/src/svelte/use-eve-agent.test.ts](packages/eve/src/svelte/use-eve-agent.test.ts)
- [packages/eve/src/svelte/use-eve-agent.ts](packages/eve/src/svelte/use-eve-agent.ts)
- [packages/eve/src/vue/use-eve-agent.test.ts](packages/eve/src/vue/use-eve-agent.test.ts)
- [packages/eve/src/vue/use-eve-agent.ts](packages/eve/src/vue/use-eve-agent.ts)
- [packages/eve/test/scenarios/eve-init.scenario.test.ts](packages/eve/test/scenarios/eve-init.scenario.test.ts)

</details>



This page provides a technical overview of how to initialize, structure, and run a new Eve agent project. Eve is a filesystem-first framework where the directory structure directly defines the agent's capabilities, such as tools, skills, and communication channels [docs/getting-started.mdx:61-61]().

## Scaffolding a New Agent

To create a new Eve agent, use the `init` command via `npx`. This command handles project scaffolding, dependency installation, Git initialization, and model configuration [docs/getting-started.mdx:21-27]().

```bash
npx eve@latest init my-agent
```

### Initialization Logic and Data Flow
The `runInitCommand` function orchestrates the project generation flow [packages/eve/src/cli/commands/init.ts:182-192](). The sequence involves:

1. **Target Resolution & Validation**: `resolveInitTarget` inspects the target directory or path to verify if it is an empty directory or an existing project [packages/eve/src/cli/commands/init.ts:70-70]().
2. **Project Scaffolding**: `scaffoldBaseProject` writes out the baseline configuration, files, and directories under the project root [packages/eve/src/cli/commands/init.ts:97-97]().
3. **Dependency Installation**: `runPackageManagerInstall` installs core dependencies including `eve`, `ai`, and `zod` [packages/eve/src/cli/commands/init.ts:30-30](), [packages/eve/src/setup/scaffold/create/project.ts:21-24]().
4. **Git Initialization**: `tryInitializeGit` sets up a new local Git repository when scaffolding a fresh project [packages/eve/src/cli/commands/init.ts:61-61]().
5. **Interactive TUI Handoﬀ**: In interactive terminal sessions, it spawns the package manager running `eve dev --onboard` [packages/eve/src/cli/commands/init.ts:106-108](), [packages/eve/src/cli/commands/init.integration.test.ts:168-173]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI["User_Command: npx_eve_init_my-agent"]
    end

    subgraph "Code_Entity_Space"
        RC["runInitCommand()_packages/eve/src/cli/commands/init.ts"]
        SBP["scaffoldBaseProject()_packages/eve/src/setup/scaffold/index.ts"]
        RMI["runPackageManagerInstall()_packages/eve/src/setup/primitives/index.ts"]
        TIG["tryInitializeGit()_packages/eve/src/cli/commands/init-git.ts"]
    end

    CLI --> RC
    RC --> SBP
    RC --> RMI
    RC --> TIG
    SBP --> Files["agent_directory_slots"]
    RMI --> Pkg["node_modules_package.json"]
    TIG --> Git[".git"]
```
Sources: [packages/eve/src/cli/commands/init.ts:1-210](), [docs/getting-started.mdx:21-28](), [packages/eve/src/cli/commands/init.swan.test.ts:1-100]()

---

## Minimal Project Structure

Eve relies on a conventional filesystem layout where the `agent/` directory acts as the discovery root. Each subdirectory or file corresponds to an authored runtime concept [docs/getting-started.mdx:61-75]().

### Directory Layout
A typical project structure follows this format:

```text
my-agent/
├── README.md
├── package.json
├── tsconfig.json
├── agent/
│   ├── agent.ts
│   ├── instructions.md
│   ├── channels/
│   ├── connections/
│   ├── hooks/
│   ├── skills/
│   ├── lib/
│   ├── sandbox/
│   ├── tools/
│   ├── schedules/
│   └── subagents/
└── evals/
```

### Key File Roles

| File / Folder | Purpose | Associated Code Entity |
| :--- | :--- | :--- |
| `agent/agent.ts` | Configures the LLM model, reasoning effort, and global runtime parameters. | `defineAgent` [packages/eve/src/setup/scaffold/create/project.ts:126-131]() |
| `agent/instructions.md` | Defines the base system prompt. | `AGENT_INSTRUCTIONS_TEMPLATE` [docs/getting-started.mdx:110-110]() |
| `agent/tools/` | Contains executable TypeScript tool definitions. | `defineTool` [docs/getting-started.mdx:69-69]() |
| `agent/channels/` | Defines HTTP and messaging entry points. | `eveChannel` / `defineChannel` [packages/eve/src/setup/scaffold/create/web-template.ts:5-6]() |
| `agent/skills/` | On-demand procedures and capability markdown/TS files. | `defineSkill` [docs/getting-started.mdx:115-115]() |

Sources: [docs/getting-started.mdx:79-116](), [packages/eve/src/setup/scaffold/create/project.ts:97-122]()

---

## Running Development (`eve dev`)

To start working with your agent locally, run the development server via the CLI or package manager script [docs/getting-started.mdx:51-55]().

```bash
npm run dev
```

### Development Runtime Subsystems
Invoking `eve dev` initiates the following internal operations:
1. **Application Discovery & Build**: Discovers files under `agent/`, normalizing authored definitions into a compiled manifest [docs/reference/cli.md:14-17]().
2. **Development Server**: Starts a local Nitro-based development server (`createDevelopmentServer`) hosting runtime endpoints [packages/eve/src/cli/run.ts:121-123]().
3. **Terminal UI (TUI)**: Boots the interactive TUI (`runDevelopmentTui`), enabling message steering, live log output, trace inspection, and HITL prompt handling [packages/eve/src/cli/run.ts:88-88]().

Sources: [docs/reference/cli.md:10-18](), [packages/eve/src/cli/run.ts:113-124]()

---

## Quick-Start Implementation Example

Below is the quick-start example mapping natural language prompts to code entities in an Eve agent.

### 1. Agent Configuration
```typescript
// agent/agent.ts
import { defineAgent } from "eve";

export default defineAgent({
  model: "anthropic/claude-sonnet-5",
});
```
Sources: [packages/eve/src/setup/scaffold/create/project.ts:155-160](), [docs/getting-started.mdx:84-92]()

### 2. Tool Definition
```typescript
// agent/tools/get_weather.ts
import { defineTool } from "eve/tools";
import { z } from "zod";

export default defineTool({
  description: "Return mock weather data for a city.",
  inputSchema: z.object({ city: z.string().min(1) }),
  async execute({ city }) {
    return { city, condition: "Sunny", temperatureF: 72 };
  },
});
```
Sources: [docs/getting-started.mdx:69-75](), [packages/eve/src/setup/scaffold/create/project.ts:21-24]()

### Entity Mapping Diagram

This diagram bridges a natural language request to the specific code entities involved in processing and executing it.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL["User_Input: \"What is the weather in NYC?\""]
    end

    subgraph "Code_Entity_Space"
        AG["defineAgent()_agent/agent.ts"]
        TL["defineTool()_agent/tools/get_weather.ts"]
        ZS["z.object_city_z.string"]
    end

    NL --> AG
    AG -- "Harness_Dispatch" --> TL
    TL -- "Input_Validation" --> ZS
    ZS -- "Parsed_Arguments" --> TL
    TL -- "Execute_Result" --> AG
    AG -- "Model_Response" --> NL
```
Sources: [docs/getting-started.mdx:61-92](), [packages/eve/src/setup/scaffold/create/project.ts:126-131]()

---

# Page: Project Layout & Filesystem Conventions

# Project Layout & Filesystem Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/skills.mdx](docs/skills.mdx)
- [packages/eve/src/cli/agent-command.ts](packages/eve/src/cli/agent-command.ts)
- [packages/eve/src/cli/dev/environment.ts](packages/eve/src/cli/dev/environment.ts)
- [packages/eve/src/compiler/manifest.test.ts](packages/eve/src/compiler/manifest.test.ts)
- [packages/eve/src/compiler/manifest.ts](packages/eve/src/compiler/manifest.ts)
- [packages/eve/src/compiler/normalize-agent-config.ts](packages/eve/src/compiler/normalize-agent-config.ts)
- [packages/eve/src/compiler/normalize-manifest.test.ts](packages/eve/src/compiler/normalize-manifest.test.ts)
- [packages/eve/src/compiler/normalize-tool.ts](packages/eve/src/compiler/normalize-tool.ts)
- [packages/eve/src/discover/filesystem.test.ts](packages/eve/src/discover/filesystem.test.ts)
- [packages/eve/src/discover/filesystem.ts](packages/eve/src/discover/filesystem.ts)
- [packages/eve/src/discover/project.ts](packages/eve/src/discover/project.ts)
- [packages/eve/src/discover/skills.integration.test.ts](packages/eve/src/discover/skills.integration.test.ts)
- [packages/eve/src/discover/skills.ts](packages/eve/src/discover/skills.ts)
- [packages/eve/src/evals/loaders/yaml.ts](packages/eve/src/evals/loaders/yaml.ts)
- [packages/eve/src/execution/skills/instructions.test.ts](packages/eve/src/execution/skills/instructions.test.ts)
- [packages/eve/src/internal/agent-workspace.integration.test.ts](packages/eve/src/internal/agent-workspace.integration.test.ts)
- [packages/eve/src/internal/authored-definition/core.test.ts](packages/eve/src/internal/authored-definition/core.test.ts)
- [packages/eve/src/internal/authored-definition/core.ts](packages/eve/src/internal/authored-definition/core.ts)
- [packages/eve/src/internal/helpers/gray-matter.test.ts](packages/eve/src/internal/helpers/gray-matter.test.ts)
- [packages/eve/src/internal/helpers/gray-matter.ts](packages/eve/src/internal/helpers/gray-matter.ts)
- [packages/eve/src/internal/helpers/markdown.test.ts](packages/eve/src/internal/helpers/markdown.test.ts)
- [packages/eve/src/internal/helpers/markdown.ts](packages/eve/src/internal/helpers/markdown.ts)
- [packages/eve/src/internal/nitro/host/dev-environment-watcher.integration.test.ts](packages/eve/src/internal/nitro/host/dev-environment-watcher.integration.test.ts)
- [packages/eve/src/internal/project-context.ts](packages/eve/src/internal/project-context.ts)
- [packages/eve/src/public/definitions/exact.test.ts](packages/eve/src/public/definitions/exact.test.ts)
- [packages/eve/src/runtime/connections/openapi-spec.test.ts](packages/eve/src/runtime/connections/openapi-spec.test.ts)
- [packages/eve/src/runtime/connections/openapi-spec.ts](packages/eve/src/runtime/connections/openapi-spec.ts)
- [packages/eve/src/runtime/resolve-agent.ts](packages/eve/src/runtime/resolve-agent.ts)
- [packages/eve/src/shared/agent-definition.ts](packages/eve/src/shared/agent-definition.ts)
- [packages/eve/test/scenarios/app-runtime-dependencies.scenario.test.ts](packages/eve/test/scenarios/app-runtime-dependencies.scenario.test.ts)

</details>



Eve is a filesystem-first framework where the directory structure of an agent directly defines its capabilities and runtime behavior. By placing files in conventional slots within the `agent/` directory, the compiler automatically discovers, classifies, and normalizes definitions for tools, channels, instructions, and infrastructure bindings.

Sources: [packages/eve/src/discover/filesystem.ts:145-232](), [packages/eve/src/internal/project-context.ts:70-120]()

---

## The `agent/` Directory Structure & Slots

The core of every Eve project is the `agent/` directory. The discovery engine walks this directory to classify entries and construct an agent source manifest, which is subsequently compiled into runtime manifests [packages/eve/src/compiler/manifest.ts:32-44](), [packages/eve/src/discover/filesystem.ts:145-232]().

### Primary Slots and Directory Classification

The filesystem classifier (`classifyAgentRootEntry`) recognizes specific directory names and file patterns under the agent root:

| Slot Directory / File | Classified Entry Kind | Implementation / Definition Helper |
| :--- | :--- | :--- |
| `agent.ts` / `agent.js` | `agent-config-module` | `defineAgent` [packages/eve/src/internal/authored-definition/core.ts:45-48]() |
| `tools/` | `tools-directory` | `defineTool` |
| `skills/` | `skills-directory` | `defineSkill` |
| `channels/` | `channels-directory` | `defineChannel` |
| `connections/` | `connections-directory` | `defineMcpClientConnection` |
| `schedules/` | `schedules-directory` | `defineSchedule` |
| `subagents/` | `subagents-directory` | `defineAgent` / `defineRemoteAgent` |
| `hooks/` | `hooks-directory` | `defineHook` |
| `sandbox/` | `sandbox-directory` | `defineSandbox` |
| `memory/` | `memory-directory` | `defineMemory` |
| `instructions.md` | `instructions-markdown` | Markdown source content |
| `system.md` | `system-markdown` | Markdown system prompt |

Sources: [packages/eve/src/discover/filesystem.ts:145-232](), [packages/eve/src/compiler/normalize-agent-config.ts:33-41]()

---

## Path-Derived Naming Rule & Resolution

Names in Eve are primarily derived from relative file paths (`logicalPath`), minimizing redundant configuration and establishing the filesystem as the single source of truth.

### Natural Language Space to Code Entity Space

This diagram maps natural language authored files to concrete runtime entities and compiled manifest structures.

**Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[agent/]"
        F1["tools/weather.ts"]
        F2["channels/slack.ts"]
        F3["instructions.md"]
    end

    subgraph "CompilerSpace"
        C["compileAgentManifest()"]
        M["CompiledAgentManifest"]
    end

    subgraph "CodeEntitySpace"
        RT["CompiledToolDefinition"]
        RC["CompiledChannelDefinition"]
        RI["CompiledInstructionsDefinition"]
    end

    F1 --> C
    F2 --> C
    F3 --> C
    C --> M
    M -- "tools" --> RT
    M -- "channelRoutes" --> RC
    M -- "instructions" --> RI
```

Sources: [packages/eve/src/compiler/manifest.ts:68-92](), [packages/eve/src/discover/filesystem.ts:145-232](), [packages/eve/src/runtime/resolve-agent.ts:44-68]()

---

## Layout Options: Flat vs. Nested

Eve supports both flat and nested directory structures to scale project complexity without breaking naming conventions.

### 1. Flat Layout
Files reside directly inside their slot directory. The filename stem becomes the entity identifier (e.g., `agent/tools/search.ts` registers a tool named `search`).

### 2. Nested Layout
Complex capabilities can be organized into subdirectories. When a slot entry contains an `index.ts` or markdown equivalent, the directory name serves as the canonical identifier.

### Workspace Context Resolution
The project context resolver (`resolveEveProjectContext`) detects whether a project is standalone (`agent/` at root) or part of a multi-agent monorepo workspace (`agents/` directory with multiple member app roots) [packages/eve/src/internal/project-context.ts:18-34]().

**Workspace and Resolution Flow**
```mermaid
graph TD
    subgraph "FilesystemContext"
        Root["EnvironmentRoot"]
        W["agents/"]
        S["agent/"]
    end

    subgraph "ProjectContextResolver"
        F["findEveProjectContext()"]
        RC["resolveEveProjectContext()"]
    end

    subgraph "ResolvedOutput"
        WS["WorkspaceType: workspace"]
        SA["WorkspaceType: standalone"]
    end

    Root --> W
    Root --> S
    W --> F
    S --> F
    F --> RC
    RC -->|HasAgents| WS
    RC -->|HasAgent| SA
```

Sources: [packages/eve/src/internal/project-context.ts:70-120](), [packages/eve/src/internal/agent-workspace.integration.test.ts:21-64]()

---

## Development Runtime Snapshots

During development (`eve dev`), Eve stages runtime snapshots inside `.eve/dev-runtime/` to isolate changes and support live module reloading.

### Snapshot Lifecycle
1.  **Watcher Trigger:** `AuthoredSourceWatcher` flags file modifications.
2.  **Staging:** Snapshot routines copy authored sources into timestamped directories.
3.  **Pointer Update:** `current.json` updates its `runtimeAppRoot` pointer to direct active sessions to the newest snapshot without interrupting worker threads [packages/eve/src/compiler/manifest.ts:32-44]().

Sources: [packages/eve/src/compiler/manifest.ts:32-44](), [packages/eve/src/discover/filesystem.ts:145-232]()

---

# Page: Package Topology & Module Exports

# Package Topology & Module Exports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.syncpackrc.json](.syncpackrc.json)
- [apps/package-artifacts/README.md](apps/package-artifacts/README.md)
- [apps/package-artifacts/api/package.js](apps/package-artifacts/api/package.js)
- [apps/package-artifacts/api/package.test.mjs](apps/package-artifacts/api/package.test.mjs)
- [apps/package-artifacts/lib/deployment-target.mjs](apps/package-artifacts/lib/deployment-target.mjs)
- [apps/package-artifacts/lib/deployment-target.test.mjs](apps/package-artifacts/lib/deployment-target.test.mjs)
- [apps/package-artifacts/lib/package.mjs](apps/package-artifacts/lib/package.mjs)
- [apps/package-artifacts/lib/package.test.mjs](apps/package-artifacts/lib/package.test.mjs)
- [apps/package-artifacts/lib/publication-current.mjs](apps/package-artifacts/lib/publication-current.mjs)
- [apps/package-artifacts/lib/publication-current.test.mjs](apps/package-artifacts/lib/publication-current.test.mjs)
- [apps/package-artifacts/package.json](apps/package-artifacts/package.json)
- [apps/package-artifacts/scripts/build.mjs](apps/package-artifacts/scripts/build.mjs)
- [apps/package-artifacts/vercel.json](apps/package-artifacts/vercel.json)
- [packages/eve-buzz-acp-adapter/CHANGELOG.md](packages/eve-buzz-acp-adapter/CHANGELOG.md)
- [packages/eve-buzz-acp-adapter/package.json](packages/eve-buzz-acp-adapter/package.json)
- [packages/eve-self-modification/CHANGELOG.md](packages/eve-self-modification/CHANGELOG.md)
- [packages/eve-self-modification/package.json](packages/eve-self-modification/package.json)
- [packages/eve/CHANGELOG.md](packages/eve/CHANGELOG.md)
- [packages/eve/bin/eve.js](packages/eve/bin/eve.js)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/scripts/stamp-version-tokens.mjs](packages/eve/scripts/stamp-version-tokens.mjs)
- [packages/eve/scripts/vendor-compiled/@vercel/sandbox.mjs](packages/eve/scripts/vendor-compiled/@vercel/sandbox.mjs)
- [packages/eve/scripts/vendor-compiled/_shared.mjs](packages/eve/scripts/vendor-compiled/_shared.mjs)
- [packages/eve/scripts/vendor-compiled/index.mjs](packages/eve/scripts/vendor-compiled/index.mjs)
- [packages/eve/src/public/sandbox/vercel.ts](packages/eve/src/public/sandbox/vercel.ts)
- [packages/eve/src/shared/sandbox-network-policy.ts](packages/eve/src/shared/sandbox-network-policy.ts)
- [packages/eve/test/bin-bootstrap.test.ts](packages/eve/test/bin-bootstrap.test.ts)
- [packages/eve/test/scenarios/compiled-vendor-assets.scenario.test.ts](packages/eve/test/scenarios/compiled-vendor-assets.scenario.test.ts)
- [scripts/assert-changeset-publish-packages.mjs](scripts/assert-changeset-publish-packages.mjs)

</details>



## Purpose and Scope

This document specifies the monorepo package layout, module export contracts, conditional import maps, binary definitions, and application workspaces for the `vercel/eve` codebase. It details how the core framework package (`eve`) resolves development vs. production modules via package conditional exports, how specialized packages (`@eve/self-modification`, `@eve/buzz-acp-adapter`, `@eve/catalog`) integrate into the system, and how application workspaces (`apps/`) handle documentation, templates, benchmarks, and package artifact distribution.

---

## Monorepo Layout & Package Topology

The `vercel/eve` repository is structured as a pnpm workspace orchestrated by Turborepo. The workspace segregates core runtime code, extension packages, application workspaces, and end-to-end fixtures.

```mermaid
graph TD
    Root["Monorepo Root"] --> CorePkg["packages/eve"]
    Root --> SelfMod["packages/eve-self-modification"]
    Root --> AcpAdapter["packages/eve-buzz-acp-adapter"]
    Root --> AppsDocs["apps/docs"]
    Root --> AppsBenchmarks["apps/benchmarks"]
    Root --> AppsTemplates["apps/templates"]
    Root --> AppsArtifacts["apps/package-artifacts"]

    CorePkg --> BinEve["bin/eve.js"]
    CorePkg --> ExportsMap["package.json exports"]
    SelfMod --> SelfModExt["extension / agent / sandbox"]
    AcpAdapter --> AcpCli["dist/cli.js"]
    AppsArtifacts --> BlobPub["pkg.eve.dev / Vercel Blob"]

    subgraph CodeSpace ["Code Entity Space"]
      BinEve
      ExportsMap
      SelfModExt
      AcpCli
      BlobPub
    end

    Sources: [packages/eve/package.json:33-104](), [packages/eve-self-modification/package.json:30-55](), [packages/eve-buzz-acp-adapter/package.json:21-23]()
```

### Workspace Directory Structure

| Directory | Role / Target | Primary Package Name |
| :--- | :--- | :--- |
| `packages/eve` | Core framework runtime, compiler, CLI, and public helpers | `eve` |
| `packages/eve-self-modification` | Compatibility entrypoints and extension contract for self-modifying agents | `@eve/self-modification` |
| `packages/eve-buzz-acp-adapter` | Buzz Agent Client Protocol (ACP) adapter | `@eve/buzz-acp-adapter` |
| `apps/docs` | Next.js documentation site (GeistDocs / Fumadocs) | `eve-docs` |
| `apps/benchmarks` | Benchmark suite, experiments, and cost accounting | `apps-benchmarks` |
| `apps/templates` | Starter templates and compose/sync pipeline | `apps-templates` |
| `apps/package-artifacts` | Package build, tarball packing, and OIDC Vercel Blob publisher | `apps-package-artifacts` |

Sources: [packages/eve/package.json:1-35](), [packages/eve-self-modification/package.json:1-55](), [packages/eve-buzz-acp-adapter/package.json:1-30]()

---

## The `eve` Core Package (`packages/eve`)

The core package `eve` acts as the engine for filesystem-first agents. Its configuration in `packages/eve/package.json` defines a CLI binary entrypoint, a broad set of conditional exports for public APIs, and an internal imports map for framework compilation.

### Binaries

The CLI executable is mapped in `packages/eve/package.json`:

```json
"bin": {
  "eve": "./bin/eve.js"
}
```

This bootstrap script executes the compiled CLI entrypoint via Node.js ESM loader rules.

Sources: [packages/eve/package.json:33-35]()

### Conditional Exports & Imports Map

The `eve` package implements custom conditional exports supporting subpath imports (`./client`, `./react`, `./next`, `./tools`, `./memory`, etc.) and a custom `"eve-source"` condition. During local development or watch mode, the `"eve-source"` export condition resolves imports directly to TypeScript source files, whereas production builds resolve to compiled JavaScript outputs in `./dist/`.

```mermaid
graph TD
    Consumer["Consumer Import"] --> Resolve{"Resolution Condition"}
    
    Resolve -->|"eve-source"| SrcPath["./src/*.ts"]
    Resolve -->|"default / import"| DistPath["./dist/src/*.js"]

    subgraph "Conditional Imports Map"
      SrcPath
      DistPath
    end

    Sources: [packages/eve/package.json:48-57](), [packages/eve/package.json:58-104]()
```

Key subpath exports include:

| Subpath Export | Target Types | Target Import | Purpose |
| :--- | :--- | :--- | :--- |
| `.` | `./dist/src/index.d.ts` | `./dist/src/index.js` | Main framework exports (`defineTool`, `defineAgent`, etc.) |
| `./client` | `./dist/src/client/index.d.ts` | `./dist/src/client/index.js` | Client-side SDK and session management helpers |
| `./react` | `./dist/src/react/index.d.ts` | `./dist/src/react/index.js` | React hooks (`useEveAgent`) |
| `./next` | `./dist/src/public/next/index.d.ts` | `./dist/src/public/next/index.js` | Next.js configuration wrapper (`withEve`) |
| `./tools` | `./dist/src/public/tools/index.d.ts` | `./dist/src/public/tools/index.js` | Built-in tool definitions |
| `./memory` | `./dist/src/public/memory/index.d.ts` | `./dist/src/public/memory/index.js` | Memory provider definitions |

Sources: [packages/eve/package.json:58-139]()

### Vendored Modules

To ensure reliable offline builds and avoid cascading workspace version mismatches, `eve` vendors selected external runtime dependencies into a self-contained bundle registry. The aggregator file `packages/eve/scripts/vendor-compiled/index.mjs` exports the list of vendored modules (`MODULES`), including AI SDK providers, OpenTelemetry components, and workflow engines.

Sources: [packages/eve/scripts/vendor-compiled/index.mjs:60-111]()

---

## Specialized Extension & Integration Packages

### `@eve/self-modification`

The `@eve/self-modification` package (`packages/eve-self-modification`) provides compatibility entrypoints and extension scaffolding that allows agents to modify, install, and repair their own capabilities.

```json
"exports": {
  ".": {
    "types": "./dist/index.d.ts",
    "default": "./dist/index.mjs"
  },
  "./extension": {
    "types": "./dist/index.d.ts",
    "default": "./dist/index.mjs"
  },
  "./agent": {
    "eve-source": "./src/agent.ts",
    "types": "./scaffold/agent.d.ts",
    "import": "./scaffold/agent.js",
    "default": "./scaffold/agent.js"
  },
  "./sandbox": {
    "eve-source": "./src/sandbox.ts",
    "types": "./scaffold/sandbox.d.ts",
    "import": "./scaffold/sandbox.js",
    "default": "./scaffold/sandbox.js"
  }
}
```

Sources: [packages/eve-self-modification/package.json:30-55]()

### `@eve/buzz-acp-adapter`

The `@eve/buzz-acp-adapter` package (`packages/eve-buzz-acp-adapter`) bridges `eve` agents with the Buzz Agent Client Protocol (ACP). It exposes a CLI binary (`eve-buzz-acp-adapter`) compiled to `./dist/cli.js`.

Sources: [packages/eve-buzz-acp-adapter/package.json:21-23]()

---

## Application Workspaces (`apps/`)

The `apps/` directory hosts auxiliary applications that support documentation, benchmarks, starter templates, and release infrastructure.

| Application Workspace | Framework / Tooling | Function |
| :--- | :--- | :--- |
| `apps/docs` | Next.js, Fumadocs, Geist | Renders documentation site, API references, and integrations gallery. |
| `apps/benchmarks` | TypeScript, Node.js | Runs experiment scenarios and records cost/performance metrics. |
| `apps/templates` | TypeScript, CLI | Houses starter templates (`web-chat-next-template`, etc.). |
| `apps/package-artifacts` | Next.js API / Node scripts | Packs and publishes immutable `eve.tgz` tarballs to Vercel Blob. |

Sources: [.syncpackrc.json:3-11](), [apps/package-artifacts/README.md:1-12]()

---

## Package Artifact Publication (`apps/package-artifacts`)

The `apps/package-artifacts` workspace manages the publication of core `eve` tarballs for zero-install execution (`npm exec --package=https://pkg.eve.dev/main/eve.tgz -- eve init`).

```mermaid
graph TD
    BuildTrigger["Vercel Build Environment"] --> ResolveTgt["resolveDeploymentTarget()"]
    ResolveTgt --> PackPkg["packPackage()"]
    PackPkg --> HashTar["Create SHA-256 Hash"]
    HashTar --> PutBlob["Put Immutable Artifact to Vercel Blob"]
    PutBlob --> UpdatePtr["Update Mutable Pointer (refs/main.json)"]

    subgraph "Publication Pipeline"
      PackPkg
      HashTar
      PutBlob
      UpdatePtr
    end

    Sources: [apps/package-artifacts/scripts/build.mjs:24-57](), [apps/package-artifacts/lib/package.mjs:5-30]()
```

### Artifact Storage Layout on Vercel Blob

- **Immutable Tarballs**: `packages/<source-sha>/eve.tgz`
- **Immutable Manifests**: `packages/<source-sha>/manifest.json`
- **Mutable Pointers**: `packages/refs/main.json`, `packages/refs/pr/<number>.json`

Sources: [apps/package-artifacts/README.md:31-38]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/agent-runtime-diagram.tsx](apps/docs/components/geistdocs/agent-runtime-diagram.tsx)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [docs/concepts/execution-model-and-durability.mdx](docs/concepts/execution-model-and-durability.mdx)
- [docs/concepts/security-model.md](docs/concepts/security-model.md)
- [docs/schedules.mdx](docs/schedules.mdx)
- [docs/tools/human-in-the-loop.md](docs/tools/human-in-the-loop.md)
- [docs/tools/overview.mdx](docs/tools/overview.mdx)
- [packages/eve/src/channel/types.ts](packages/eve/src/channel/types.ts)
- [packages/eve/src/context/keys.ts](packages/eve/src/context/keys.ts)
- [packages/eve/src/execution/channel-context.ts](packages/eve/src/execution/channel-context.ts)
- [packages/eve/src/execution/eve-workflow-attributes.test.ts](packages/eve/src/execution/eve-workflow-attributes.test.ts)
- [packages/eve/src/execution/eve-workflow-attributes.ts](packages/eve/src/execution/eve-workflow-attributes.ts)
- [packages/eve/src/execution/model-call-batching.ts](packages/eve/src/execution/model-call-batching.ts)
- [packages/eve/src/execution/node-step.test.ts](packages/eve/src/execution/node-step.test.ts)
- [packages/eve/src/execution/node-step.ts](packages/eve/src/execution/node-step.ts)
- [packages/eve/src/execution/runtime-context.test.ts](packages/eve/src/execution/runtime-context.test.ts)
- [packages/eve/src/execution/runtime-context.ts](packages/eve/src/execution/runtime-context.ts)
- [packages/eve/src/execution/workflow-runtime.test.ts](packages/eve/src/execution/workflow-runtime.test.ts)
- [packages/eve/src/execution/workflow-runtime.ts](packages/eve/src/execution/workflow-runtime.ts)
- [packages/eve/src/harness/emission.test.ts](packages/eve/src/harness/emission.test.ts)
- [packages/eve/src/harness/emission.ts](packages/eve/src/harness/emission.ts)
- [packages/eve/src/harness/interruptible-stream.ts](packages/eve/src/harness/interruptible-stream.ts)
- [packages/eve/src/harness/ordered-stream-emitter.test.ts](packages/eve/src/harness/ordered-stream-emitter.test.ts)
- [packages/eve/src/harness/ordered-stream-emitter.ts](packages/eve/src/harness/ordered-stream-emitter.ts)
- [packages/eve/src/harness/step-hooks.test.ts](packages/eve/src/harness/step-hooks.test.ts)
- [packages/eve/src/harness/step-hooks.ts](packages/eve/src/harness/step-hooks.ts)
- [packages/eve/src/harness/stream-actions.ts](packages/eve/src/harness/stream-actions.ts)
- [packages/eve/src/harness/tool-call-input-errors.ts](packages/eve/src/harness/tool-call-input-errors.ts)
- [packages/eve/src/harness/tool-loop-compaction-accounting.test.ts](packages/eve/src/harness/tool-loop-compaction-accounting.test.ts)
- [packages/eve/src/harness/tool-loop.test.ts](packages/eve/src/harness/tool-loop.test.ts)
- [packages/eve/src/harness/tool-loop.ts](packages/eve/src/harness/tool-loop.ts)
- [packages/eve/src/harness/types.ts](packages/eve/src/harness/types.ts)

</details>



The Eve architecture is designed to transform a filesystem-based agent definition into a durable, stateful execution environment. It bridges the gap between high-level "Natural Language Space" (authored in Markdown and TypeScript) and a robust "Code Entity Space" powered by a durable workflow engine.

The system is composed of four primary layers that work in concert to manage the lifecycle of an agent's turn:
1.  **The Compiler & Discovery Layer**: Scans the `agent/` directory to build a static manifest of capabilities and bundles artifacts via Nitro and Rolldown.
2.  **The Runtime & Durable Workflow Engine**: Manages sessions, turns, and ensures execution persists across restarts or failures using a specialized workflow runtime [packages/eve/src/execution/workflow-runtime.ts:141-147]().
3.  **The Harness & Tool Loop**: Orchestrates the interaction between the LLM, tool execution [packages/eve/src/harness/tool-loop.ts:1-15](), and OpenTelemetry-instrumented lifecycles.
4.  **The Context & State System**: Provides a unified, type-safe way to access configuration and persistent memory via `AsyncLocalStorage` and context containers [packages/eve/src/context/keys.ts:1-20]().

### System Overview Diagram: Natural Language to Code Entity Space

The following diagram illustrates how authored files map across subsystems into runtime code entities during compilation and execution.

**Title: From Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["agent/tools/get_weather.ts"]
        NL_B["agent/instructions.md"]
        NL_C["agent/skills/review.md"]
    end

    subgraph "Compiler & Discovery"
        C_Scan["manifest.ts"]
        C_Norm["normalize-agent-config.ts"]
        C_Build["workflow-bundle/builder.ts"]
    end

    subgraph "Code Entity Space"
        CE_Tool["defineTool()"]
        CE_Runtime["createWorkflowRuntime()"]
        CE_Step["createExecutionNodeStep()"]
    end

    NL_A --> C_Scan
    NL_B --> C_Scan
    NL_C --> C_Scan
    C_Scan --> C_Norm
    C_Norm --> C_Build
    C_Build --> CE_Runtime
    CE_Runtime --> CE_Step
    CE_Step --> CE_Tool
```
**Sources:** [packages/eve/src/compiler/manifest.ts:1-40](), [packages/eve/src/compiler/normalize-agent-config.ts:1-25](), [packages/eve/src/execution/workflow-runtime.ts:141-147](), [packages/eve/src/execution/node-step.ts:88-90]()

---

## 2.1 Compiler & Discovery

The Compiler is responsible for "lifting" the files found in the `agent/` directory into a structured manifest. It treats the filesystem as the source of truth, where directory structures automatically map to system capabilities.

- **Discovery**: The system walks `agent/` to find tools, channels, skills, connections, and schedules, deriving names from their file paths [packages/eve/src/compiler/manifest.ts:10-40]().
- **Normalization**: Authored definitions are normalized into a format the runtime understands via `normalize-agent-config.ts` [packages/eve/src/compiler/normalize-agent-config.ts:1-25]().
- **Bundling**: Eve produces bundled artifacts leveraging Nitro and Rolldown to create integration outputs [packages/eve/src/internal/workflow-bundle/builder.ts:1-50]().

For details, see [Compiler & Discovery](#2.1).

**Sources:** [packages/eve/src/compiler/manifest.ts:1-60](), [packages/eve/src/compiler/normalize-agent-config.ts:1-25](), [packages/eve/src/internal/workflow-bundle/builder.ts:1-100]()

---

## 2.2 Execution Model & Durable Sessions

Eve treats every interaction as part of a **Durable Session**. It uses a workflow engine (`createWorkflowRuntime`) to ensure that if a process crashes or an agent is "parked" (waiting for a human approval or an OAuth callback), it can resume exactly where it left off [packages/eve/src/execution/workflow-runtime.ts:141-147]().

- **Hierarchy**: Interactions are managed through a session/turn/step hierarchy [packages/eve/src/channel/types.ts:65-94](). Follow-up messages run as ordinary turns while approvals stay open.
- **Workflow Runtime**: Core execution relies on workflow primitives in `workflow-runtime.ts`, maintaining session resumability across deployment upgrades [packages/eve/src/execution/workflow-runtime.ts:113-117]().
- **Message Delivery**: The runtime manages payload delivery and concurrency policies [packages/eve/src/execution/workflow-runtime.ts:12-24]().

For details, see [Execution Model & Durable Sessions](#2.2).

**Sources:** [packages/eve/src/execution/workflow-runtime.ts:1-147](), [packages/eve/src/channel/types.ts:65-94]()

---

## 2.3 Harness & Tool Loop

The **Harness** (`createToolLoopHarness`) is the core engine driving multi-step LLM interactions, executing tool calls defined via `defineTool`, and handling interrupts like `needsApproval` [packages/eve/src/harness/tool-loop.ts:65-90]().

**Title: Harness Execution & Tool Dispatch Flow**
```mermaid
sequenceDiagram
    participant H as "createToolLoopHarness"
    participant T as "ToolLoopAgent (AI SDK)"
    participant E as "executeTool"
    participant O as "SessionInstrumentation"

    H->>T: "generate() / stream()"
    T-->>H: "TypedToolCall"
    H->>O: "prepareExecution()"
    H->>E: "execute(input, ctx)"
    E-->>H: "ToolResult / Yield"
    H->>O: "flush()"
```

- **Tool Loop**: Orchestrates model generation and tool execution, managing state changes and error recovery [packages/eve/src/harness/tool-loop.ts:1-185]().
- **Prompt Management & Compaction**: Handles message normalization, token accounting, and compaction thresholds [packages/eve/src/harness/tool-loop.ts:78-83]().

For details, see [Harness & Tool Loop](#2.3).

**Sources:** [packages/eve/src/harness/tool-loop.ts:1-185](), [packages/eve/src/execution/node-step.ts:88-125]()

### 2.3.1 Compaction & Message History

When message histories grow large, the harness evaluates compaction triggers using token counters (`shouldCompact`, `compactMessages`) to preserve essential system state while pruning redundant conversational turns [packages/eve/src/harness/tool-loop.ts:78-83]().

For details, see [Compaction & Message History](#2.3.1).

**Sources:** [packages/eve/src/harness/tool-loop.ts:78-83]()

---

## 2.4 Context System & Durable State

The **Context System** provides dependency injection and container state management via `ContextContainer` backed by `AsyncLocalStorage` (`contextStorage`) [packages/eve/src/harness/tool-loop.ts:15-25]().

- **Seed Keys**: Serializable context values such as `AuthKey`, `SessionIdKey`, and `ContinuationTokenKey` flow across workflow step boundaries [packages/eve/src/context/keys.ts:75-90]().
- **Durable State**: State maps and per-session attributes are preserved across restarts and accessible to agent components [packages/eve/src/harness/types.ts:79-100]().

For details, see [Context System & Durable State](#2.4).

**Sources:** [packages/eve/src/context/keys.ts:1-147](), [packages/eve/src/harness/types.ts:79-100]()

---

## 2.5 Tracing, Instrumentation & Observability

Eve integrates OpenTelemetry to record granular spans across sessions, turns, attempts, and actions (`createWorkflowAttributes`, `SessionTraceSeedKey`) [packages/eve/src/execution/eve-workflow-attributes.ts:1-44]().

- **Span Contracts**: Standardized attribute emission ensures clean trace hierarchies across subagents and workers [packages/eve/src/execution/eve-workflow-attributes.ts:16-34]().
- **Local Storage & Viewers**: Captures traces locally with content redaction policies for CLI and TUI inspection [packages/eve/src/execution/eve-workflow-attributes.ts:105-122]().

For details, see [Tracing, Instrumentation & Observability](#2.5).

**Sources:** [packages/eve/src/execution/eve-workflow-attributes.ts:1-122]()

### 2.5.1 OTel Provider & Span Contracts

Manages sampling decisions, parent trace context propagation, and content visibility controls (`isWorkflowTraceContentVisible`) for structured telemetry [packages/eve/src/execution/eve-workflow-attributes.ts:105-122]().

For details, see [OTel Provider & Span Contracts](#2.5.1).

**Sources:** [packages/eve/src/execution/eve-workflow-attributes.ts:105-122]()

### 2.5.2 Local Traces & Trace Viewer

Provides local tracing runtimes, attribute redaction helpers, and reader integration supporting inspection commands [packages/eve/src/execution/workflow-runtime.ts:141-177]().

For details, see [Local Traces & Trace Viewer](#2.5.2).

**Sources:** [packages/eve/src/execution/workflow-runtime.ts:141-177]()

---

## 2.6 Dev Server & Runtime Artifacts

The local development workflow (`eve dev`) coordinates file watchers, source snapshots, rebuild coordination via Nitro, and hosts the development workflow server process.

For details, see [Dev Server & Runtime Artifacts](#2.6).

**Sources:** [packages/eve/src/execution/workflow-runtime.ts:1-60]()

---

# Page: Compiler & Discovery

# Compiler & Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/eve/src/cli/commands/build.ts](packages/eve/src/cli/commands/build.ts)
- [packages/eve/src/compiler/manifest.test.ts](packages/eve/src/compiler/manifest.test.ts)
- [packages/eve/src/compiler/manifest.ts](packages/eve/src/compiler/manifest.ts)
- [packages/eve/src/compiler/normalize-agent-config.ts](packages/eve/src/compiler/normalize-agent-config.ts)
- [packages/eve/src/compiler/normalize-manifest.test.ts](packages/eve/src/compiler/normalize-manifest.test.ts)
- [packages/eve/src/compiler/normalize-tool.ts](packages/eve/src/compiler/normalize-tool.ts)
- [packages/eve/src/discover/discover-subagent.ts](packages/eve/src/discover/discover-subagent.ts)
- [packages/eve/src/execution/sandbox/prewarm.test.ts](packages/eve/src/execution/sandbox/prewarm.test.ts)
- [packages/eve/src/execution/sandbox/prewarm.ts](packages/eve/src/execution/sandbox/prewarm.ts)
- [packages/eve/src/internal/application/compiled-artifacts.test.ts](packages/eve/src/internal/application/compiled-artifacts.test.ts)
- [packages/eve/src/internal/application/compiled-artifacts.ts](packages/eve/src/internal/application/compiled-artifacts.ts)
- [packages/eve/src/internal/authored-definition/core.test.ts](packages/eve/src/internal/authored-definition/core.test.ts)
- [packages/eve/src/internal/authored-definition/core.ts](packages/eve/src/internal/authored-definition/core.ts)
- [packages/eve/src/internal/authored-module-evaluation-error.ts](packages/eve/src/internal/authored-module-evaluation-error.ts)
- [packages/eve/src/internal/authored-module-loader.scenario.test.ts](packages/eve/src/internal/authored-module-loader.scenario.test.ts)
- [packages/eve/src/internal/authored-module-loader.ts](packages/eve/src/internal/authored-module-loader.ts)
- [packages/eve/src/internal/authored-module-map-loader.ts](packages/eve/src/internal/authored-module-map-loader.ts)
- [packages/eve/src/internal/nitro/host/build-application.scenario.test.ts](packages/eve/src/internal/nitro/host/build-application.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/build-application.ts](packages/eve/src/internal/nitro/host/build-application.ts)
- [packages/eve/src/internal/nitro/host/configure-nitro-routes.test.ts](packages/eve/src/internal/nitro/host/configure-nitro-routes.test.ts)
- [packages/eve/src/internal/nitro/host/configure-nitro-routes.ts](packages/eve/src/internal/nitro/host/configure-nitro-routes.ts)
- [packages/eve/src/internal/nitro/host/create-application-nitro.scenario.test.ts](packages/eve/src/internal/nitro/host/create-application-nitro.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/create-application-nitro.ts](packages/eve/src/internal/nitro/host/create-application-nitro.ts)
- [packages/eve/src/internal/nitro/host/dev-workspace-extensions.integration.test.ts](packages/eve/src/internal/nitro/host/dev-workspace-extensions.integration.test.ts)
- [packages/eve/src/internal/nitro/host/dev-workspace-extensions.ts](packages/eve/src/internal/nitro/host/dev-workspace-extensions.ts)
- [packages/eve/src/internal/nitro/host/prepare-application-host.scenario.test.ts](packages/eve/src/internal/nitro/host/prepare-application-host.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/prepare-application-host.ts](packages/eve/src/internal/nitro/host/prepare-application-host.ts)
- [packages/eve/src/internal/nitro/host/relocated-production.scenario.test.ts](packages/eve/src/internal/nitro/host/relocated-production.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/types.ts](packages/eve/src/internal/nitro/host/types.ts)
- [packages/eve/src/internal/nitro/host/vercel-build-output-config.test.ts](packages/eve/src/internal/nitro/host/vercel-build-output-config.test.ts)
- [packages/eve/src/internal/nitro/host/vercel-build-output-config.ts](packages/eve/src/internal/nitro/host/vercel-build-output-config.ts)
- [packages/eve/src/internal/workflow-bundle/builder-support.ts](packages/eve/src/internal/workflow-bundle/builder-support.ts)
- [packages/eve/src/internal/workflow-bundle/builder.scenario.test.ts](packages/eve/src/internal/workflow-bundle/builder.scenario.test.ts)
- [packages/eve/src/internal/workflow-bundle/builder.ts](packages/eve/src/internal/workflow-bundle/builder.ts)
- [packages/eve/src/internal/workflow-bundle/eve-service-route-output.ts](packages/eve/src/internal/workflow-bundle/eve-service-route-output.ts)
- [packages/eve/src/internal/workflow-bundle/vercel-workflow-output.ts](packages/eve/src/internal/workflow-bundle/vercel-workflow-output.ts)
- [packages/eve/src/public/definitions/exact.test.ts](packages/eve/src/public/definitions/exact.test.ts)
- [packages/eve/src/runtime/resolve-agent.ts](packages/eve/src/runtime/resolve-agent.ts)
- [packages/eve/src/shared/agent-definition.ts](packages/eve/src/shared/agent-definition.ts)
- [packages/eve/test/scenarios/cli.scenario.test.ts](packages/eve/test/scenarios/cli.scenario.test.ts)
- [packages/eve/test/setup/workflow-global-setup.ts](packages/eve/test/setup/workflow-global-setup.ts)
- [packages/eve/test/setup/workflow-setup.ts](packages/eve/test/setup/workflow-setup.ts)

</details>



The Eve compiler transforms a filesystem-based agent definition into a structured, executable manifest and a bundled production artifact. It implements a "filesystem-first" philosophy where the directory structure under `agent/` serves as the primary authoring interface.

## Discovery Mechanism

Eve performs a recursive walk of the `agent/` directory to discover core primitives. Each subdirectory represents a specific "slot" for agent capabilities. The discovery process normalizes these authored files—which can be TypeScript, JavaScript, or Markdown—into a unified internal representation.

### Filesystem Slots
The compiler looks for specific directories and files to build the agent's identity:

| Slot | Path | Purpose |
| :--- | :--- | :--- |
| **Identity** | `agent/agent.ts` | Global configuration (model, name, limits) |
| **Instructions** | `agent/instructions.md` | The persistent system prompt |
| **Tools** | `agent/tools/` | Executable functions defined via `defineTool` |
| **Skills** | `agent/skills/` | On-demand procedures or markdown-based knowledge |
| **Channels** | `agent/channels/` | External communication interfaces (Slack, HTTP) |
| **Schedules** | `agent/schedules/` | Recurring tasks defined via cron |
| **Connections** | `agent/connections/` | External API integrations (MCP, OpenAPI) |
| **Sandbox** | `agent/sandbox/` | Environment definitions for code execution |

### Path-Derived Naming
Names for tools, skills, and other entities are automatically derived from their relative path within their respective slot. The discovery walker produces a lexicographic-on-slug order that is preserved through the manifest and into the runtime registry.

Sources: [packages/eve/src/compiler/manifest.ts:34-210](), [packages/eve/src/internal/authored-module-loader.ts:99-120]()

## Compilation Pipeline

The compilation process consists of **Discovery**, **Normalization**, and **Bundling**.

### Discovery to Manifest Flow
The compiler walks the `agent/` directory, parsing metadata and schemas to build a `CompiledAgentManifest` [packages/eve/src/compiler/manifest.ts:34-48](). This manifest serves as the runtime source of truth, containing all static definitions.

Title: Natural Language to Code Entity Space Mapping
```mermaid
graph TD
    subgraph "Filesystem Space"
        A["agent/instructions.md"]
        B["agent/tools/get_weather.ts"]
        C["agent/skills/plan_trip.md"]
        D["agent/agent.ts"]
    end

    subgraph "Code Entity Space"
        E["CompiledInstructionsDefinition"]
        F["CompiledToolDefinition"]
        G["CompiledSkillDefinition"]
        H["CompiledAgentDefinition"]
    end

    subgraph "Artifacts Space"
        I["compiled-agent-manifest.json"]
        J["compiled-artifacts-module-map.mjs"]
    end

    A -->|"Parsed as Markdown"| E
    B -->|"Imported via defineTool"| F
    C -->|"Parsed as Skill"| G
    D -->|"Normalized via compileAgentConfig"| H

    E & F & G & H --> I
    I --> J
```
Sources: [packages/eve/src/compiler/manifest.ts:148-190](), [packages/eve/src/compiler/normalize-agent-config.ts:33-41]()

## Bundling & Artifact Production

Eve utilizes **Nitro** as its server engine and **Rolldown** for high-performance bundling. During development, Eve creates runtime artifacts that manage module maps and support hot reloading.

### Authored Module Loading
The `loadAuthoredModuleNamespace` function is the core utility for importing authored TypeScript files during compilation [packages/eve/src/internal/authored-module-loader.ts:99-120](). It uses an in-flight deduplication map `inFlightModuleLoads` to prevent race conditions when multiple parts of the compiler request the same module simultaneously [packages/eve/src/internal/authored-module-loader.ts:92-120]().

### Workflow Bundling
For durable execution, Eve builds specialized workflow bundles using `WorkflowBundleBuilder` [packages/eve/src/internal/nitro/host/configure-nitro-routes.ts:15-15](). These bundles are registered as Nitro handlers via `addWorkflowFileHandler` which adapts the workflow's `POST` export into the Nitro handler contract [packages/eve/src/internal/nitro/host/configure-nitro-routes.ts:75-121]().

Title: Compiler and Nitro Bundling Architecture
```mermaid
graph TD
    subgraph "Compiler"
        COMP["compileAgentManifest"]
        WALK["discoverAgent"]
        NORM["compileAgentConfig"]
    end

    subgraph "Nitro Server Integration"
        N_CONF["configureDevelopmentNitroRoutes"]
        W_BUILD["WorkflowBundleBuilder"]
        HANDLER["addWorkflowFileHandler"]
    end

    subgraph "Published Artifacts"
        MANIFEST["compiled-agent-manifest.json"]
        BOOTSTRAP["compiled-artifacts-bootstrap.mjs"]
        SERVER[".output/server/index.mjs"]
    end

    COMP --> WALK
    WALK --> NORM
    NORM --> MANIFEST
    MANIFEST --> N_CONF
    N_CONF --> HANDLER
    HANDLER --> W_BUILD
    W_BUILD --> SERVER
    MANIFEST --> BOOTSTRAP
```
Sources: [packages/eve/src/internal/nitro/host/configure-nitro-routes.ts:75-121](), [packages/eve/src/internal/nitro/host/build-application.ts:4-39](), [packages/eve/src/internal/application/compiled-artifacts.ts:75-145]()

## Implementation Details

### Definition Normalization
When the compiler encounters a file, it uses specific loaders and normalizers:
1.  **Module Loader**: Uses `loadAuthoredModuleNamespace` to execute the file and extract the module namespace object [packages/eve/src/internal/authored-module-loader.ts:99-120]().
2.  **Agent Config Normalizer**: Validates and normalizes `agent.ts` exports via `compileAgentConfig`, resolving model routing and limits [packages/eve/src/compiler/normalize-agent-config.ts:33-58]().
3.  **Compiled Artifacts Writer**: Emits bootstrap modules and module maps via `writeCompiledArtifactsFiles` [packages/eve/src/internal/application/compiled-artifacts.ts:75-145]().

### Build CLI Integration
Production builds are orchestrated by `registerBuildCommand` which invokes the Nitro build pipeline or workspace builder depending on project context [packages/eve/src/cli/commands/build.ts:26-102]().

Sources: [packages/eve/src/compiler/manifest.ts:34-189](), [packages/eve/src/compiler/normalize-agent-config.ts:33-58](), [packages/eve/src/internal/application/compiled-artifacts.ts:75-145](), [packages/eve/src/cli/commands/build.ts:26-102](), [packages/eve/src/internal/authored-module-loader.ts:99-120]()

---

# Page: Execution Model & Durable Sessions

# Execution Model & Durable Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-config.md](docs/agent-config.md)
- [docs/channels/custom.mdx](docs/channels/custom.mdx)
- [docs/channels/eve.mdx](docs/channels/eve.mdx)
- [docs/concepts/sessions-runs-and-streaming.md](docs/concepts/sessions-runs-and-streaming.md)
- [docs/guides/frontend/overview.mdx](docs/guides/frontend/overview.mdx)
- [e2e/fixtures/agent-session-limits/evals/limits/session-token-limit-continuation.eval.ts](e2e/fixtures/agent-session-limits/evals/limits/session-token-limit-continuation.eval.ts)
- [packages/eve/src/channel/types.ts](packages/eve/src/channel/types.ts)
- [packages/eve/src/compiler/compile-from-memory.ts](packages/eve/src/compiler/compile-from-memory.ts)
- [packages/eve/src/context/keys.ts](packages/eve/src/context/keys.ts)
- [packages/eve/src/execution/channel-context.ts](packages/eve/src/execution/channel-context.ts)
- [packages/eve/src/execution/eve-workflow-attributes.test.ts](packages/eve/src/execution/eve-workflow-attributes.test.ts)
- [packages/eve/src/execution/eve-workflow-attributes.ts](packages/eve/src/execution/eve-workflow-attributes.ts)
- [packages/eve/src/execution/runtime-context.test.ts](packages/eve/src/execution/runtime-context.test.ts)
- [packages/eve/src/execution/runtime-context.ts](packages/eve/src/execution/runtime-context.ts)
- [packages/eve/src/execution/session-limit-cancellation.integration.test.ts](packages/eve/src/execution/session-limit-cancellation.integration.test.ts)
- [packages/eve/src/execution/workflow-runtime.test.ts](packages/eve/src/execution/workflow-runtime.test.ts)
- [packages/eve/src/execution/workflow-runtime.ts](packages/eve/src/execution/workflow-runtime.ts)
- [packages/eve/src/harness/emission-state.ts](packages/eve/src/harness/emission-state.ts)
- [packages/eve/src/harness/hitl/approval-input-requests.ts](packages/eve/src/harness/hitl/approval-input-requests.ts)
- [packages/eve/src/harness/hitl/question-input-requests.ts](packages/eve/src/harness/hitl/question-input-requests.ts)
- [packages/eve/src/harness/hitl/session-limit-input-requests.ts](packages/eve/src/harness/hitl/session-limit-input-requests.ts)
- [packages/eve/src/harness/input-extraction.test.ts](packages/eve/src/harness/input-extraction.test.ts)
- [packages/eve/src/harness/input-extraction.ts](packages/eve/src/harness/input-extraction.ts)
- [packages/eve/src/harness/input-requests.test.ts](packages/eve/src/harness/input-requests.test.ts)
- [packages/eve/src/harness/input-requests.ts](packages/eve/src/harness/input-requests.ts)
- [packages/eve/src/harness/session-limit-continuation.test.ts](packages/eve/src/harness/session-limit-continuation.test.ts)
- [packages/eve/src/harness/session-limit-continuation.ts](packages/eve/src/harness/session-limit-continuation.ts)
- [packages/eve/src/harness/session-limit-enforcement.ts](packages/eve/src/harness/session-limit-enforcement.ts)
- [packages/eve/src/harness/stale-input-responses.test.ts](packages/eve/src/harness/stale-input-responses.test.ts)
- [packages/eve/src/harness/stale-input-responses.ts](packages/eve/src/harness/stale-input-responses.ts)
- [packages/eve/src/internal/nitro/dev-client-address.test.ts](packages/eve/src/internal/nitro/dev-client-address.test.ts)
- [packages/eve/src/internal/nitro/dev-client-address.ts](packages/eve/src/internal/nitro/dev-client-address.ts)
- [packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.test.ts](packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.test.ts)
- [packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts](packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts)
- [packages/eve/src/internal/nitro/host/dev-server-http.ts](packages/eve/src/internal/nitro/host/dev-server-http.ts)
- [packages/eve/src/internal/nitro/host/drained-nitro-dev-server.scenario.test.ts](packages/eve/src/internal/nitro/host/drained-nitro-dev-server.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/drained-nitro-dev-server.ts](packages/eve/src/internal/nitro/host/drained-nitro-dev-server.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.ts)
- [packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts](packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts)
- [packages/eve/src/internal/testing/app-harness.ts](packages/eve/src/internal/testing/app-harness.ts)
- [packages/eve/src/internal/workflow/development-world-client.ts](packages/eve/src/internal/workflow/development-world-client.ts)
- [packages/eve/src/internal/workflow/development-world-codec.test.ts](packages/eve/src/internal/workflow/development-world-codec.test.ts)
- [packages/eve/src/internal/workflow/development-world-codec.ts](packages/eve/src/internal/workflow/development-world-codec.ts)
- [packages/eve/src/internal/workflow/development-world-server.integration.test.ts](packages/eve/src/internal/workflow/development-world-server.integration.test.ts)
- [packages/eve/src/internal/workflow/development-world-server.ts](packages/eve/src/internal/workflow/development-world-server.ts)
- [packages/eve/src/internal/workflow/local-world-delivery-timeouts.test.ts](packages/eve/src/internal/workflow/local-world-delivery-timeouts.test.ts)
- [packages/eve/src/internal/workflow/local-world-delivery-timeouts.ts](packages/eve/src/internal/workflow/local-world-delivery-timeouts.ts)
- [packages/eve/src/public/channels/eve.test.ts](packages/eve/src/public/channels/eve.test.ts)
- [packages/eve/src/public/channels/eve.ts](packages/eve/src/public/channels/eve.ts)

</details>



Eve implements an execution model designed for long-running, crash-resilient AI agent workflows. It moves beyond simple request-response cycles by treating agent interactions as durable sessions composed of discrete turns and steps. By leveraging the Workflow SDK, Eve ensures that agent state, tool execution, human-in-the-loop (HITL) interactions, and cross-channel message deliveries survive process crashes, deployments, and extended periods of inactivity.

---

## The Session Hierarchy & Code Entities

Eve organizes execution into a hierarchical structure that allows for granular tracking, observability, and resumption across distributed workers.

| Level | Entity | Code Reference | Description |
| :--- | :--- | :--- | :--- |
| **Top** | `Session` | `workflowEntryReference` | A long-lived container for a conversation or task. Persists across interactions for up to 30 days by default (`limits.sessionTimeoutMs`). |
| **Middle** | `Turn` | `SessionTurn` | A single exchange initiated by a trigger (e.g., a message from an authored `Channel` or HTTP request). |
| **Bottom** | `Step` | `createWorkflowRuntime` | Atomic units of work: model generation, tool invocation, compaction, or subagent delegation. |

### Diagram: Natural Language Space to Code Entity Space

The following diagram bridges natural language concepts with their corresponding runtime functions and workflow references defined in the codebase.

```mermaid
graph TD
  UserMessage["User Message / Channel Input"] --> Runtime["createWorkflowRuntime() (workflow-runtime.ts)"]
  
  subgraph DurableWorkflowEngine ["Durable Workflow Engine"]
    Runtime --> WorkflowEntry["workflowEntryReference (workflow-runtime.ts:113)"]
    WorkflowEntry --> TimeoutRef["sessionTimeoutWorkflowReference (workflow-runtime.ts:118)"]
    WorkflowEntry --> TurnExecution["SessionTurn (channel/types.ts:70)"]
  end

  subgraph SessionMetadata ["Session Context & State"]
    TurnExecution --> SessionKey["SessionIdKey (context/keys.ts:77)"]
    TurnExecution --> AuthKey["AuthKey (context/keys.ts:75)"]
    TurnExecution --> Attributes["eve-workflow-attributes.ts"]
  end

  WorkflowEntry --> Stream["NDJSON Event Stream (sessions-runs-and-streaming.md)"]
```
**Sources:**
- [packages/eve/src/execution/workflow-runtime.ts:113-145]() (Workflow entry references and runtime factory)
- [packages/eve/src/context/keys.ts:75-80]() (Session context keys)
- [packages/eve/src/channel/types.ts:70-74]() (Session turn interface)

---

## Durable Sessions & Workflow SDK

Eve's durability is powered by a Workflow SDK integration that records side effects as durable steps. The runtime is initialized via `createWorkflowRuntime`, which resolves compiled agent bundles and manages background activity collectors [packages/eve/src/execution/workflow-runtime.ts:141-177]().

### Key Durability Mechanisms:
1. **Stable Workflow References:** Long-lived owner workflows use stable identifiers (omitting package version stamps) so they can rotate across deployments without breaking existing registry keys or continuation links [packages/eve/src/execution/workflow-runtime.ts:81-115]().
2. **Crash Recovery & Handoffs:** When a session is active, successors can be spawned on accepted deployments while preserving the original stream and workflow attributes [packages/eve/src/execution/workflow-runtime.test.ts:142-164]().
3. **Session Timeout Management:** Dedicated workflow references (`sessionTimeoutWorkflowReference`) enforce session lifespans and clean up resources upon expiration [packages/eve/src/execution/workflow-runtime.ts:118-121]().

**Sources:**
- [packages/eve/src/execution/workflow-runtime.ts:113-177]() (Workflow runtime implementation and stable references)
- [packages/eve/src/execution/workflow-runtime.test.ts:81-164]() (Tests for workflow entry references and session owner starts)

---

## Parked Work, HITL & Continuation Tokens

A "Parked" state occurs when an agent cannot proceed without external intervention or input. 

### Parking Scenarios
- **Human-in-the-loop (HITL) & Questions:** When a tool requests approval (`needsApproval`) or asks a question, the run pauses, emitting input requests to the client stream (`input.requested`) [docs/concepts/sessions-runs-and-streaming.md:65-66]().
- **OAuth & Authorization:** Connections requiring authentication emit authorization challenges (`authorization.required`) and park until an external callback or token exchange completes [docs/concepts/sessions-runs-and-streaming.md:76-77]().
- **Subagents:** Parent runs delegate execution to subagents, emitting `subagent.called` and parking until a child task receipt or completion notification is received [docs/concepts/sessions-runs-and-streaming.md:67-68]().

### Diagram: Durable Continuation & Hook Resolution

```mermaid
sequenceDiagram
    participant Client as Client / Channel
    participant Runtime as WorkflowRuntime (workflow-runtime.ts)
    participant Inbox as SessionInbox (resume.ts)
    participant Workflow as WorkflowEngine

    Client->>Runtime: POST /eve/v1/session (Input)
    Runtime->>Workflow: startWorkflowOnCurrentDeployment()
    Workflow->>Inbox: resolveSessionInbox()
    Inbox-->>Workflow: Parked / Awaiting Input
    Workflow-->>Client: 202 Accepted + Stream Open
    
    Note over Client,Workflow: Session Parks (HITL / OAuth / Subagent)
    
    Client->>Runtime: POST /eve/v1/session/:sessionId (InputResponses)
    Runtime->>Inbox: resumeSessionInbox()
    Inbox->>Workflow: resumeHook(token)
    Workflow->>Workflow: Resume Turn Execution
```
**Sources:**
- [docs/concepts/sessions-runs-and-streaming.md:65-83]() (Stream event types for parked states)
- [packages/eve/src/execution/workflow-runtime.ts:77-80]() (Session inbox resume logic)

---

## Message Delivery Semantics & NDJSON Streaming

Eve guarantees robust message delivery semantics and real-time event streaming over HTTP.

### Session Routes & Stream Protocol
Clients interact with sessions through stable `/eve/v1/session/*` routes defined in the default eve channel:
- `POST /eve/v1/session`: Creates a session and accepts initial messages or operation IDs [docs/channels/eve.mdx:27-63]().
- `POST /eve/v1/session/:sessionId`: Sends follow-up messages or submits `inputResponses` to resolve pending HITL requests [docs/channels/eve.mdx:28-79]().
- `POST /eve/v1/session/:sessionId/cancel`: Requests asynchronous cancellation of active turns, with options to cancel associated background tasks [docs/channels/eve.mdx:94-98]().
- `GET /eve/v1/session/:sessionId/stream`: Streams conversation events in Newline-Delimited JSON (NDJSON) format [docs/channels/eve.mdx:33-92]().

### Turn Policies
- **Steering (`turnPolicy: "steer"`):** The default policy for follow-up messages. Before assistant answer output or local tool execution begins, steering interrupts pending model generation and applies the correction in the same turn [docs/channels/eve.mdx:81-82]().
- **Queueing (`turnPolicy: "queue"`):** Forces follow-up messages to wait until the active turn finishes entirely [docs/channels/eve.mdx:83-84]().

**Sources:**
- [docs/channels/eve.mdx:21-109]() (Default Eve channel routes and turn policies)
- [docs/concepts/sessions-runs-and-streaming.md:34-86]() (Session initialization and NDJSON event catalog)

---

# Page: Harness & Tool Loop

# Harness & Tool Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/fixtures/agent-schedules/agent/tools/record-heartbeat.ts](e2e/fixtures/agent-schedules/agent/tools/record-heartbeat.ts)
- [e2e/fixtures/agent-tools-hitl/agent/channels/eve.ts](e2e/fixtures/agent-tools-hitl/agent/channels/eve.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/authorized-gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/authorized-gate.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/oauth-authorized-gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/oauth-authorized-gate.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/responder-gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/responder-gate.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-cancel.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-cancel.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-nonblocking.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-nonblocking.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/text-approve.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/text-approve.eval.ts)
- [e2e/fixtures/agent-tools/evals/static-tools/web-search-parallel.eval.ts](e2e/fixtures/agent-tools/evals/static-tools/web-search-parallel.eval.ts)
- [e2e/fixtures/agent-tools/evals/static-tools/web-search.eval.ts](e2e/fixtures/agent-tools/evals/static-tools/web-search.eval.ts)
- [packages/eve/src/execution/node-step.test.ts](packages/eve/src/execution/node-step.test.ts)
- [packages/eve/src/execution/node-step.ts](packages/eve/src/execution/node-step.ts)
- [packages/eve/src/harness/action-result-helpers.test.ts](packages/eve/src/harness/action-result-helpers.test.ts)
- [packages/eve/src/harness/action-result-helpers.ts](packages/eve/src/harness/action-result-helpers.ts)
- [packages/eve/src/harness/approval-delivery-coordinator.test.ts](packages/eve/src/harness/approval-delivery-coordinator.test.ts)
- [packages/eve/src/harness/approval-delivery-coordinator.ts](packages/eve/src/harness/approval-delivery-coordinator.ts)
- [packages/eve/src/harness/emission.test.ts](packages/eve/src/harness/emission.test.ts)
- [packages/eve/src/harness/emission.ts](packages/eve/src/harness/emission.ts)
- [packages/eve/src/harness/interruptible-stream.ts](packages/eve/src/harness/interruptible-stream.ts)
- [packages/eve/src/harness/model-call-error.test.ts](packages/eve/src/harness/model-call-error.test.ts)
- [packages/eve/src/harness/model-call-error.ts](packages/eve/src/harness/model-call-error.ts)
- [packages/eve/src/harness/ordered-stream-emitter.test.ts](packages/eve/src/harness/ordered-stream-emitter.test.ts)
- [packages/eve/src/harness/ordered-stream-emitter.ts](packages/eve/src/harness/ordered-stream-emitter.ts)
- [packages/eve/src/harness/provider-tool-history.test.ts](packages/eve/src/harness/provider-tool-history.test.ts)
- [packages/eve/src/harness/provider-tool-history.ts](packages/eve/src/harness/provider-tool-history.ts)
- [packages/eve/src/harness/provider-tools.test.ts](packages/eve/src/harness/provider-tools.test.ts)
- [packages/eve/src/harness/provider-tools.ts](packages/eve/src/harness/provider-tools.ts)
- [packages/eve/src/harness/semantic-errors/rule.ts](packages/eve/src/harness/semantic-errors/rule.ts)
- [packages/eve/src/harness/semantic-errors/rules/gateway.ts](packages/eve/src/harness/semantic-errors/rules/gateway.ts)
- [packages/eve/src/harness/semantic-errors/rules/system.ts](packages/eve/src/harness/semantic-errors/rules/system.ts)
- [packages/eve/src/harness/semantic-errors/semantic-errors.test.ts](packages/eve/src/harness/semantic-errors/semantic-errors.test.ts)
- [packages/eve/src/harness/semantic-errors/signals.ts](packages/eve/src/harness/semantic-errors/signals.ts)
- [packages/eve/src/harness/step-hooks.test.ts](packages/eve/src/harness/step-hooks.test.ts)
- [packages/eve/src/harness/step-hooks.ts](packages/eve/src/harness/step-hooks.ts)
- [packages/eve/src/harness/stream-actions.ts](packages/eve/src/harness/stream-actions.ts)
- [packages/eve/src/harness/tool-call-input-errors.ts](packages/eve/src/harness/tool-call-input-errors.ts)
- [packages/eve/src/harness/tool-loop-compaction-accounting.test.ts](packages/eve/src/harness/tool-loop-compaction-accounting.test.ts)
- [packages/eve/src/harness/tool-loop.test.ts](packages/eve/src/harness/tool-loop.test.ts)
- [packages/eve/src/harness/tool-loop.ts](packages/eve/src/harness/tool-loop.ts)
- [packages/eve/src/harness/tool-output-serialization.ts](packages/eve/src/harness/tool-output-serialization.ts)
- [packages/eve/src/harness/tools.test.ts](packages/eve/src/harness/tools.test.ts)
- [packages/eve/src/harness/tools.ts](packages/eve/src/harness/tools.ts)
- [packages/eve/src/harness/types.ts](packages/eve/src/harness/types.ts)
- [packages/eve/src/public/tools/web-search.ts](packages/eve/src/public/tools/web-search.ts)

</details>



The **Harness** is the core execution engine of Eve. It drives the inner execution loop, managing the iterative interaction between the Language Model (LLM) and the agent's tools. It is responsible for assembling prompt context, dispatching tool invocations, handling human-in-the-loop (HITL) approvals, managing prompt caching and compaction, semantic error mapping, and streaming structured events.

## Turn Execution & The Inner Loop

A "turn" in Eve begins when a message is received. The harness orchestrates this via a loop backed by `createToolLoopHarness` [packages/eve/src/harness/tool-loop.ts:90-90]() using the AI SDK `ToolLoopAgent` [packages/eve/src/harness/tool-loop.ts:13-18](). It repeatedly calls the model until a final response is reached, a terminal tool is called, or the turn parks for input.

### The Execution Cycle

1.  **Preamble & Emission**: The harness initializes emission state, tracking `sequence` and `stepIndex` [packages/eve/src/harness/emission.ts:74-84](). It emits `session.started` and `turn.started` events at the beginning of a new turn [packages/eve/src/harness/emission.ts:90-96]().
2.  **Input Resolution**: Before calling the model, it checks for pending human-in-the-loop responses or deferred messages from previous steps via `resolvePendingInput` [packages/eve/src/harness/input-requests.ts:133-141]().
3.  **Compaction & Caching**: It evaluates if the message history exceeds thresholds, triggering compaction via `compactMessages` [packages/eve/src/harness/tool-loop.ts:78-82](). It also applies provider-specific cache markers via `applyConversationCacheControl` [packages/eve/src/harness/step-hooks.ts:177-183]().
4.  **Model Call**: The harness invokes the LLM. It handles streaming content via `emitStreamContent`, which processes text deltas and detects empty delivery sentinels used for conditional message suppression [packages/eve/src/harness/emission.ts:60-61]().
5.  **Step Finish & Tool Dispatch**: Upon step completion, the `onStepEnd` hook captures tool calls [packages/eve/src/harness/step-hooks.ts:118-118](). Tools are executed, and their results are formatted for the model [packages/eve/src/harness/tools.ts:91-164]().

### Natural Language to Code Entity Space

The following diagram maps how natural language interactions flow into specific code entities within the harness execution architecture.

**Turn Execution Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message / Follow-up"]
        LLMResp["LLM Text Delta / Reasoning"]
    end

    subgraph "Code Entity Space (packages/eve/src/harness)"
        ToolLoop["createToolLoopHarness()"]
        Emission["emission.ts (emitTurnPreamble)"]
        Compaction["compaction.ts (compactMessages)"]
        StepHooks["step-hooks.ts (buildStepHooks)"]
        InputReq["input-requests.ts (resolvePendingInput)"]
    end

    subgraph "Tool Execution"
        Tools["tools.ts (buildToolSet)"]
        Execute["execute-tool.ts (HarnessToolDefinition)"]
    end

    UserMsg --> ToolLoop
    ToolLoop --> Emission
    ToolLoop --> InputReq
    InputReq --> Compaction
    Compaction --> LLMResp
    LLMResp --> StepHooks
    StepHooks --> Tools
    Tools --> Execute
    Execute -->|Observation| ToolLoop
```
Sources: [packages/eve/src/harness/tool-loop.ts:90-90](), [packages/eve/src/harness/emission.ts:78-96](), [packages/eve/src/harness/step-hooks.ts:159-166](), [packages/eve/src/harness/input-requests.ts:133-141](), [packages/eve/src/harness/tools.ts:52-58]()

## Tool Invocation & Approvals

Eve treats tool calls as durable operations. Tools defined via `defineTool` can include an approval policy [packages/eve/src/harness/tools.ts:166-168]().

### Human-in-the-Loop (HITL) Logic
When the model requests a tool gated by an approval policy, the harness:
1.  **Extracts Requests**: Identifies tool calls requiring approval using `extractToolApprovalInputRequests` [packages/eve/src/harness/input-extraction.ts:108-108]().
2.  **Parks Execution**: Emits an `input.requested` event [packages/eve/src/protocol/message.ts:62-62]() and saves the batch to session state [packages/eve/src/harness/input-requests.ts:140-140]().
3.  **Durable Wait**: The turn enters a waiting state. The `HarnessSession` is persisted with the pending batch [packages/eve/src/harness/types.ts:79-100]().
4.  **Resume**: When the user provides an input response, the harness resolves the batch via `resolvePendingInput` and continues the loop [packages/eve/src/harness/input-requests.ts:139-139]().

### Natural Language Space to Tool Execution Mapping

**Tool Invocation & Approval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ToolCallReq["Model Tool Call Request"]
        UserApproval["User Approval / Input Response"]
    end

    subgraph "Code Entity Space (packages/eve/src/harness)"
        ToolSet["tools.ts (buildToolSet)"]
        ApprovalCoord["approval-delivery-coordinator.ts (coordinateApprovalDelivery)"]
        InputReqs["input-requests.ts (resolvePendingInput)"]
        ToolLoop["tool-loop.ts (createToolLoopHarness)"]
    end

    subgraph "Execution Output"
        ActionResult["action-result-helpers.ts (createRuntimeToolResultFromStepResult)"]
    end

    ToolCallReq --> ToolSet
    ToolSet --> ApprovalCoord
    ApprovalCoord -->|Needs Approval| UserApproval
    UserApproval --> InputReqs
    InputReqs --> ToolLoop
    ToolLoop --> ActionResult
```
Sources: [packages/eve/src/harness/tools.ts:52-58](), [packages/eve/src/harness/approval-delivery-coordinator.ts:1-135](), [packages/eve/src/harness/input-requests.ts:133-141](), [packages/eve/src/harness/tool-loop.ts:90-90]()

## Prompt Compaction & Message History

As conversations grow, the harness monitors token usage and triggers message compaction to stay within model limits. 

For full details on token accounting, compaction thresholds, message normalization, session limit enforcement, and regression fixtures, see [Compaction & Message History](#2.3.1).

Sources: [packages/eve/src/harness/compaction.ts:1-113](), [packages/eve/src/harness/tool-loop.ts:78-82]()

## Implementation Flow

The `ToolLoopAgent` from the AI SDK is the primary driver, but Eve wraps it with custom hooks to handle its specific protocol requirements and durable state management.

**Harness Internal Loop Sequence**
```mermaid
sequenceDiagram
    participant C as Channel/Adapter
    participant H as tool-loop.ts
    participant SH as step-hooks.ts
    participant IR as input-requests.ts
    participant M as Language Model

    C->>H: createToolLoopHarness()
    H->>IR: resolvePendingInput()
    IR-->>H: messages + resolvedStepInput
    loop Step Iteration
        H->>SH: prepareStep()
        SH->>H: messages + cacheMetadata
        H->>M: streamText()
        M-->>C: event: message.appended
        M-->>SH: onStepEnd(StepResult)
        SH->>H: HarnessStepResult
        H->>H: Process Tool Calls
        alt Needs Approval
            H-->>C: event: input.requested
            Note over H: Session Parked
        else Authorized
            H->>H: Execute Tools
        end
    end
    H-->>C: event: turn.completed
```
Sources: [packages/eve/src/harness/tool-loop.ts:90-90](), [packages/eve/src/harness/step-hooks.ts:159-166](), [packages/eve/src/harness/input-requests.ts:133-141]()

## Key Functions & Modules

| Module | Role | Key Functions |
| :--- | :--- | :--- |
| `tool-loop.ts` | The main entry point for the execution loop. | `createToolLoopHarness()` [packages/eve/src/harness/tool-loop.ts:90-90]() |
| `emission.ts` | Manages the lifecycle of protocol events and state. | `emitTurnPreamble()`, `emitStreamContent()`, `emitStepStarted()` [packages/eve/src/harness/emission.ts:78-137]() |
| `step-hooks.ts` | AI SDK lifecycle hooks for emission, caching, and result capture. | `buildStepHooks()`, `prepareStep()` [packages/eve/src/harness/step-hooks.ts:159-177]() |
| `input-requests.ts` | Manages HITL batches, deferred inputs, and response resolution. | `resolvePendingInput()`, `hasStepInput()` [packages/eve/src/harness/input-requests.ts:133-141]() |
| `compaction.ts` | Logic for history estimation and escalation-based compaction. | `shouldCompact()`, `compactMessages()`, `resolveCompactionModel()` [packages/eve/src/harness/compaction.ts:1-113]() |

Sources: [packages/eve/src/harness/tool-loop.ts:1-200](), [packages/eve/src/harness/emission.ts:1-235](), [packages/eve/src/harness/step-hooks.ts:1-208](), [packages/eve/src/harness/input-requests.ts:1-182](), [packages/eve/src/harness/compaction.ts:1-113]()

---

# Page: Compaction & Message History

# Compaction & Message History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/fixtures/agent-compaction-measured/agent/agent.ts](e2e/fixtures/agent-compaction-measured/agent/agent.ts)
- [e2e/fixtures/agent-compaction-measured/agent/instructions.md](e2e/fixtures/agent-compaction-measured/agent/instructions.md)
- [e2e/fixtures/agent-compaction-measured/evals/evals.config.ts](e2e/fixtures/agent-compaction-measured/evals/evals.config.ts)
- [e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts](e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts)
- [e2e/fixtures/agent-compaction-measured/package.json](e2e/fixtures/agent-compaction-measured/package.json)
- [e2e/fixtures/agent-compaction-measured/tsconfig.json](e2e/fixtures/agent-compaction-measured/tsconfig.json)
- [e2e/fixtures/agent-compaction-regressions/agent/agent.ts](e2e/fixtures/agent-compaction-regressions/agent/agent.ts)
- [e2e/fixtures/agent-session-limits/evals/limits/session-token-limit-continuation.eval.ts](e2e/fixtures/agent-session-limits/evals/limits/session-token-limit-continuation.eval.ts)
- [packages/eve/extension-contracts/compatibility/dynamicTool/v33.ts](packages/eve/extension-contracts/compatibility/dynamicTool/v33.ts)
- [packages/eve/extension-contracts/compatibility/tool/v35.ts](packages/eve/extension-contracts/compatibility/tool/v35.ts)
- [packages/eve/extension-contracts/reports/dynamicTool/v34.json](packages/eve/extension-contracts/reports/dynamicTool/v34.json)
- [packages/eve/extension-contracts/reports/tool/v36.json](packages/eve/extension-contracts/reports/tool/v36.json)
- [packages/eve/src/compiler/compile-from-memory.ts](packages/eve/src/compiler/compile-from-memory.ts)
- [packages/eve/src/execution/durable-session-store.test.ts](packages/eve/src/execution/durable-session-store.test.ts)
- [packages/eve/src/execution/session-limit-cancellation.integration.test.ts](packages/eve/src/execution/session-limit-cancellation.integration.test.ts)
- [packages/eve/src/harness/compaction.test.ts](packages/eve/src/harness/compaction.test.ts)
- [packages/eve/src/harness/compaction.ts](packages/eve/src/harness/compaction.ts)
- [packages/eve/src/harness/hitl/approval-input-requests.ts](packages/eve/src/harness/hitl/approval-input-requests.ts)
- [packages/eve/src/harness/hitl/question-input-requests.ts](packages/eve/src/harness/hitl/question-input-requests.ts)
- [packages/eve/src/harness/hitl/session-limit-input-requests.ts](packages/eve/src/harness/hitl/session-limit-input-requests.ts)
- [packages/eve/src/harness/input-extraction.test.ts](packages/eve/src/harness/input-extraction.test.ts)
- [packages/eve/src/harness/input-extraction.ts](packages/eve/src/harness/input-extraction.ts)
- [packages/eve/src/harness/input-requests.test.ts](packages/eve/src/harness/input-requests.test.ts)
- [packages/eve/src/harness/input-requests.ts](packages/eve/src/harness/input-requests.ts)
- [packages/eve/src/harness/messages.test.ts](packages/eve/src/harness/messages.test.ts)
- [packages/eve/src/harness/messages.ts](packages/eve/src/harness/messages.ts)
- [packages/eve/src/harness/session-limit-continuation.test.ts](packages/eve/src/harness/session-limit-continuation.test.ts)
- [packages/eve/src/harness/session-limit-continuation.ts](packages/eve/src/harness/session-limit-continuation.ts)
- [packages/eve/src/harness/session-limit-enforcement.ts](packages/eve/src/harness/session-limit-enforcement.ts)
- [packages/eve/src/harness/stale-input-responses.test.ts](packages/eve/src/harness/stale-input-responses.test.ts)
- [packages/eve/src/harness/stale-input-responses.ts](packages/eve/src/harness/stale-input-responses.ts)
- [packages/eve/src/internal/testing/app-harness.ts](packages/eve/src/internal/testing/app-harness.ts)

</details>



## Purpose and Scope

This page details the implementation of token accounting, conversation compaction, message history normalization, session limit enforcement, continuation contracts, and regression test fixtures within the Eve framework harness. These subsystems ensure long-running agent sessions remain within model context windows while preserving execution provenance, secure HITL boundaries, and structural conversation invariants.

Sources: [`packages/eve/src/harness/compaction.ts:1-524`](), [`packages/eve/src/harness/messages.ts:1-440`](), [`packages/eve/src/harness/input-requests.ts:1-232`]()

---

## Token Accounting & Compaction Thresholds

Eve manages conversation context growth by combining exact token usage telemetry reported by the underlying model with rapid character-based estimations for newly appended, uncommitted messages. 

### Key Functions & Data Structures
- `getInputTokenCount(messages, config)`: Computes active token consumption by taking `config.lastKnownInputTokens` and adding an estimate of any messages appended since `config.lastKnownPromptMessageCount` using `estimateTokens(messages.slice(priorCount))` [packages/eve/src/harness/compaction.ts:37-55]().
- `shouldCompact(messages, config)`: Evaluates whether the estimated token count plus the fixed `COMPACTION_PROMPT_OVERHEAD_TOKENS` exceeds `config.threshold` [packages/eve/src/harness/compaction.ts:61-69]().
- `resolveCompactionModel(input)`: Selects either the active model reference or a configured dedicated `compactionModelReference` to perform older-context summarization [packages/eve/src/harness/compaction.ts:77-96]().
- `COMPACTION_HEURISTICS`: An ordered array of model-free transformation heuristics (such as `toolResultCapHeuristic`) that prune bulky tool outputs before falling back to LLM-driven summarization [packages/eve/src/harness/compaction.ts:125-160]().

### Diagram: Compaction Decision & Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A["Check Token Limit"] --> B["Estimate Active Tokens"]
      B --> C["Should Compact Conversation?"]
      C -->|Yes| D["Apply Model-Free Heuristics"]
      D -->|Insufficient| E["Summarize Older Context via LLM"]
      C -->|No| F["Proceed with Active Turn"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      A1["shouldCompact()"] --> B1["getInputTokenCount()"]
      B1 --> C1["estimateTokens()"]
      C1 --> D1["COMPACTION_HEURISTICS (toolResultCapHeuristic)"]
      D1 -->|Insufficient| E1["resolveCompactionModel() & generateText()"]
      C1 -->|No| F1["executeTurn()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
```
Sources: [`packages/eve/src/harness/compaction.ts:37-96](), [`packages/eve/src/harness/compaction.ts:125-160]()`, [`packages/eve/src/harness/compaction.test.ts:28-204`]()

---

## Message Normalization & Semantic History

Model message history in Eve enforces strict typing and provenance through classified user roles and content sanitization.

### Message Classification & Validation
- `UserMessageKind` & `FrameworkMessageKind`: Every user-role message must carry a classified kind (`"user"`, `"context.instruction"`, `"context.state"`, `"context.compaction"`, `"memory.load"`, `"execution.background_task"`, `"execution.continuation"`, `"execution.retry"`) [packages/eve/src/harness/messages.ts:14-24]().
- `validateHarnessModelMessages(messages)`: Scans conversation history to guarantee every user-role message possesses a valid framework or user classification, throwing a `TypeError` if unclassified messages are detected [packages/eve/src/harness/messages.ts:88-103]().
- `normalizeUserContent(content)`: Strips empty text parts from user content blocks, returning `undefined` if no model-visible content remains to prevent empty prompt segments [packages/eve/src/harness/messages.ts:199-202]().

### Stale Input Resolution
When interactive tool approvals or questions become stale (e.g. cleared by a subsequent turn or cancellation), they are intercepted by `convertStaleResponsesToUserMessage` and `dropStaleSessionLimitContinuationResponses` to prevent security bypasses or fail-open behaviors [packages/eve/src/harness/stale-input-responses.ts:32-76]().

### Diagram: Message Normalization & Stale Input Handling

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      IN["Incoming Message / StepInput"] --> VAL["Validate User Role Provenance"]
      VAL --> NORM["Normalize Empty Content"]
      NORM --> STALE["Check for Stale HITL / Continuation Responses"]
      STALE -->|Stale Approval| CONV["Convert to Non-Authorizing User Text"]
      STALE -->|Valid Response| PROC["Process Structured Input Batch"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      IN_C["StepInput"] --> VAL_C["validateHarnessModelMessages()"]
      VAL_C --> NORM_C["normalizeUserContent()"]
      NORM_C --> STALE_C["convertStaleResponsesToUserMessage() & dropStaleSessionLimitContinuationResponses()"]
      STALE_C -->|Stale| CONV_C["formatModelMessage() & appendOptionalUserContent()"]
      STALE_C -->|Valid| PROC_C["resolvePendingInput()"]
    end

    IN --> IN_C
    VAL --> VAL_C
    NORM --> NORM_C
    STALE --> STALE_C
    CONV --> CONV_C
    PROC --> PROC_C
```
Sources: [`packages/eve/src/harness/messages.ts:88-103](), [`packages/eve/src/harness/messages.ts:199-202](), [`packages/eve/src/harness/stale-input-responses.ts:32-130]()`, [`packages/eve/src/harness/input-requests.ts:62-131`]()

---

## Session Limit Enforcement & Continuation

Session limits guard resource consumption by monitoring input tokens, output tokens, cumulative cost, and wall-clock timeout thresholds.

### Enforcement Flow
- When limits are reached, `resolvePendingInput` routes control to session-limit input handlers [packages/eve/src/harness/input-requests.ts:118-120]().
- `dropStaleSessionLimitContinuationResponses` ensures that stale session-limit continuation answers (such as expired grants or outdated stop commands) are dropped rather than interpreted as conversational prose or unauthorized quota extensions [packages/eve/src/harness/stale-input-responses.ts:32-56]().
- Continuation tokens and durable session checkpoints maintain strict recovery boundaries across worker restarts and asynchronous task execution [packages/eve/src/execution/durable-session-store.test.ts:13-51]().

Sources: [`packages/eve/src/harness/input-requests.ts:118-120](), [`packages/eve/src/harness/stale-input-responses.ts:32-56](), [`packages/eve/src/execution/durable-session-store.test.ts:13-51`]()

---

## Regression Fixtures & Guarding Compaction Behavior

Compaction behavior, token accounting heuristics, and task survival invariants are guarded by end-to-end regression suites located under `e2e/fixtures/`.

### Key Regression Fixtures
- `agent-compaction-regressions`: Exercises specific edge cases including content output file stubs (`content-output-file-stub`), redundant tool calls, stale todo work, and task text survival after checkpoint insertion (`task-survival`) [e2e/fixtures/agent-compaction-regressions/agent/agent.ts:23-28]().
- `renderHistoryShape(request)`: Renders conversation request history into a stable role-and-kind sequence (`system`, `tool:result`, `assistant:checkpoint`, `user:checkpoint-marker`) to allow evaluation assertions against exact conversation topologies before and after compaction [e2e/fixtures/agent-compaction-regressions/agent/agent.ts:41-59]().
- `agent-compaction-measured`: Validates token accounting heuristics against real model-reported token counts [e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts:1-21]().

Sources: [`e2e/fixtures/agent-compaction-regressions/agent/agent.ts:17-163](), [`e2e/fixtures/agent-compaction-measured/evals/measured-tokens.eval.ts:1-50`]()

---

# Page: Context System & Durable State

# Context System & Durable State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/state.md](docs/concepts/state.md)
- [docs/guides/dynamic-capabilities.md](docs/guides/dynamic-capabilities.md)
- [docs/patterns/dynamic-scheduling.md](docs/patterns/dynamic-scheduling.md)
- [docs/patterns/meta.json](docs/patterns/meta.json)
- [docs/patterns/multi-tenant-approvals.md](docs/patterns/multi-tenant-approvals.md)
- [docs/patterns/multi-tenant-auth.md](docs/patterns/multi-tenant-auth.md)
- [docs/patterns/multi-tenant-memory.md](docs/patterns/multi-tenant-memory.md)
- [e2e/fixtures/agent-tools/agent/agent.ts](e2e/fixtures/agent-tools/agent/agent.ts)
- [e2e/fixtures/agent-tools/agent/tools/dynamic-callback-identity.ts](e2e/fixtures/agent-tools/agent/tools/dynamic-callback-identity.ts)
- [e2e/fixtures/agent-tools/evals/dynamic-tools/callback-identity.eval.ts](e2e/fixtures/agent-tools/evals/dynamic-tools/callback-identity.eval.ts)
- [packages/eve/src/channel/types.ts](packages/eve/src/channel/types.ts)
- [packages/eve/src/context/build-dynamic-tools.ts](packages/eve/src/context/build-dynamic-tools.ts)
- [packages/eve/src/context/dynamic-tool-lifecycle.test.ts](packages/eve/src/context/dynamic-tool-lifecycle.test.ts)
- [packages/eve/src/context/dynamic-tool-lifecycle.ts](packages/eve/src/context/dynamic-tool-lifecycle.ts)
- [packages/eve/src/context/dynamic-tool-metadata.ts](packages/eve/src/context/dynamic-tool-metadata.ts)
- [packages/eve/src/context/keys.ts](packages/eve/src/context/keys.ts)
- [packages/eve/src/context/memory-tools.test.ts](packages/eve/src/context/memory-tools.test.ts)
- [packages/eve/src/execution/channel-context.ts](packages/eve/src/execution/channel-context.ts)
- [packages/eve/src/execution/eve-workflow-attributes.test.ts](packages/eve/src/execution/eve-workflow-attributes.test.ts)
- [packages/eve/src/execution/eve-workflow-attributes.ts](packages/eve/src/execution/eve-workflow-attributes.ts)
- [packages/eve/src/execution/runtime-context.test.ts](packages/eve/src/execution/runtime-context.test.ts)
- [packages/eve/src/execution/runtime-context.ts](packages/eve/src/execution/runtime-context.ts)
- [packages/eve/src/execution/workflow-runtime.test.ts](packages/eve/src/execution/workflow-runtime.test.ts)
- [packages/eve/src/execution/workflow-runtime.ts](packages/eve/src/execution/workflow-runtime.ts)
- [packages/eve/src/harness/tool-loop-generate-approval-resume.integration.test.ts](packages/eve/src/harness/tool-loop-generate-approval-resume.integration.test.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-capability-transform-plugin.ts](packages/eve/src/internal/workflow-bundle/dynamic-capability-transform-plugin.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-tool-ast-references.ts](packages/eve/src/internal/workflow-bundle/dynamic-tool-ast-references.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.test.ts](packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.test.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts](packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts)
- [packages/eve/src/tools/durable-callbacks.ts](packages/eve/src/tools/durable-callbacks.ts)

</details>



The Eve context system provides a robust mechanism for managing execution state, dynamic capabilities, and durable session memory. It leverages Node.js `AsyncLocalStorage` (ALS) to provide a type-safe context container that persists across asynchronous boundaries, coupled with a durable state mechanism for memory that survives across agent restarts and long-running workflows.

## Context System & ALS Container

Eve uses a centralized context system to manage the lifecycle of an execution turn. At its core, the system utilizes `AsyncLocalStorage` inside `ContextContainer` [packages/eve/src/context/container.ts:25-25]() to ensure that tools, hooks, and internal logic can access the current execution context without explicit prop-drilling.

### ContextKey Registry
The system is built around `ContextKey` objects [packages/eve/src/context/key.ts:4-4](). These keys serve as unique identifiers for data stored within the context container. This approach ensures type safety and prevents collisions between different subsystems.

Keys are categorized into three primary types:
1.  **Seed Keys:** Serializable values carried across workflow step boundaries, such as `SessionIdKey` [packages/eve/src/context/keys.ts:77-77](), `AuthKey` [packages/eve/src/context/keys.ts:75-75](), and `ContinuationTokenKey` [packages/eve/src/context/keys.ts:80-80]().
2.  **Derived Keys:** Reconstructed by providers each step and never serialized, such as `SessionKey` [packages/eve/src/context/keys.ts:64-69]() and sandbox access keys [packages/eve/src/context/keys.ts:32-32]().
3.  **Dynamic Keys:** Track metadata for runtime-resolved capabilities, such as `SessionDynamicToolMetadataKey` and `TurnDynamicToolMetadataKey` [packages/eve/src/context/keys.ts:18-22]().

"Context Infrastructure Mapping"
```mermaid
graph TD
    ALS["AsyncLocalStorage"] -->|wraps| ContextContainer["ContextContainer"]
    ContextContainer -->|stores| ContextKey["ContextKey"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        KeysFile["packages/eve/src/context/keys.ts"] -->|defines| ContextKey
        ContainerFile["packages/eve/src/context/container.ts"] -->|implements| ContextContainer
        ToolContext["ToolContext"] -->|projects| ContextContainer
    end
```
Sources: [packages/eve/src/context/keys.ts:75-147](), [packages/eve/src/context/container.ts:25-25](), [packages/eve/src/public/definitions/tool.ts:7-7]()

## Dynamic Lifecycle & Tool Durability

Eve supports a dynamic lifecycle where the capabilities of the agent—its instructions, tools, and skills—can be resolved at runtime based on session events.

### Dynamic Resolution Events
Resolvers are triggered by specific lifecycle events [docs/guides/dynamic-capabilities.md:10-20]():
*   `session.started`: Runs once per session. Tools persist for the session lifetime.
*   `turn.started`: Runs once per turn. Tools are replaced each turn.
*   `step.started`: Runs before each model call. These are virtual and never serialized.

### Dynamic Tool Durability & Replay
Dynamic tools authored via `defineDynamic` [docs/guides/dynamic-capabilities.md:6-8]() must survive workflow step boundaries (e.g., after a crash or manual approval pause).
1.  **Transform:** The compiler plugin `transformDynamicToolExecute` scans authored sources for tool definitions and extracts callbacks [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts:61-75]().
2.  **Capture & Stamping:** During execution, closure variables are serialized and stamped onto the tool metadata [packages/eve/src/context/dynamic-tool-lifecycle.ts:136-178]().
3.  **Replay:** On subsequent workflow steps, `replayDynamicTools` looks up the function by name via `lookupDurableDynamicCallback` and reconstructs the `HarnessToolDefinition` [packages/eve/src/context/build-dynamic-tools.ts:92-107]().

"Dynamic Tool Replay Mechanism"
```mermaid
sequenceDiagram
    participant Resolver as "ResolvedDynamicToolResolver"
    participant Transform as "transformDynamicToolExecute"
    participant CallbackStore as "registerDurableDynamicCallback"
    participant Harness as "replayDynamicTools"

    Resolver->>Transform: "Parse dynamic tool AST"
    Transform->>CallbackStore: "Register durable callback"
    Note over CallbackStore: "Workflow Step Boundary"
    Harness->>CallbackStore: "lookupDurableDynamicCallback"
    CallbackStore-->>Harness: "Return execution closure"
    Harness->>Harness: "Reconstruct HarnessToolDefinition"
```
Sources: [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts:61-75](), [packages/eve/src/context/build-dynamic-tools.ts:92-107](), [packages/eve/src/context/dynamic-tool-lifecycle.ts:136-178]()

## Durable State & Session Memory

Eve provides durable per-session memory that survives across agent restarts and long-running workflows. While the framework handles the persistence of the message stream and tool results, authors can manage custom state.

### State Persistence via `defineState`
The state API allows for durable memory. This state is carried within the session and is accessible to tools and hooks via container bindings.

| Scope | Key | Persistence |
| :--- | :--- | :--- |
| **Session** | `SessionDynamicToolMetadataKey` | Lifetime of the session [packages/eve/src/context/keys.ts:18-22]() |
| **Turn** | `TurnDynamicToolMetadataKey` | Reset every turn [packages/eve/src/context/keys.ts:18-22]() |
| **Runtime** | `SessionDynamicToolRuntimeRevisionKey` | Tracks if tools need refresh after deploy |

Sources: [packages/eve/src/context/keys.ts:18-22](), [packages/eve/src/execution/workflow-runtime.ts:141-177]()

---

# Page: Tracing, Instrumentation & Observability

# Tracing, Instrumentation & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/eve/src/cli/commands/trace-detail.test.ts](packages/eve/src/cli/commands/trace-detail.test.ts)
- [packages/eve/src/cli/commands/trace-detail.ts](packages/eve/src/cli/commands/trace-detail.ts)
- [packages/eve/src/instrumentation/ai-sdk-hook-bridge.test.ts](packages/eve/src/instrumentation/ai-sdk-hook-bridge.test.ts)
- [packages/eve/src/instrumentation/ai-sdk-hook-bridge.ts](packages/eve/src/instrumentation/ai-sdk-hook-bridge.ts)
- [packages/eve/src/instrumentation/content.test.ts](packages/eve/src/instrumentation/content.test.ts)
- [packages/eve/src/instrumentation/content.ts](packages/eve/src/instrumentation/content.ts)
- [packages/eve/src/instrumentation/lifecycle.ts](packages/eve/src/instrumentation/lifecycle.ts)
- [packages/eve/src/instrumentation/memory.ts](packages/eve/src/instrumentation/memory.ts)
- [packages/eve/src/instrumentation/native-events.ts](packages/eve/src/instrumentation/native-events.ts)
- [packages/eve/src/instrumentation/runtime.test.ts](packages/eve/src/instrumentation/runtime.test.ts)
- [packages/eve/src/instrumentation/runtime.ts](packages/eve/src/instrumentation/runtime.ts)
- [packages/eve/src/instrumentation/session-context.ts](packages/eve/src/instrumentation/session-context.ts)
- [packages/eve/src/public/instrumentation/index.ts](packages/eve/src/public/instrumentation/index.ts)
- [packages/eve/src/tracing/agent-action-instrumentation.ts](packages/eve/src/tracing/agent-action-instrumentation.ts)
- [packages/eve/src/tracing/agent-approval-instrumentation.ts](packages/eve/src/tracing/agent-approval-instrumentation.ts)
- [packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts](packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts)
- [packages/eve/src/tracing/agent-otel-provider.test.ts](packages/eve/src/tracing/agent-otel-provider.test.ts)
- [packages/eve/src/tracing/agent-otel-provider.ts](packages/eve/src/tracing/agent-otel-provider.ts)
- [packages/eve/src/tracing/agent-otel-runtime-context.ts](packages/eve/src/tracing/agent-otel-runtime-context.ts)
- [packages/eve/src/tracing/agent-otel-session-context.ts](packages/eve/src/tracing/agent-otel-session-context.ts)
- [packages/eve/src/tracing/agent-otel-usage.ts](packages/eve/src/tracing/agent-otel-usage.ts)
- [packages/eve/src/tracing/agent-span-contract.ts](packages/eve/src/tracing/agent-span-contract.ts)
- [packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts](packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts)
- [packages/eve/src/tracing/agent-tool-instrumentation.ts](packages/eve/src/tracing/agent-tool-instrumentation.ts)
- [packages/eve/src/tracing/agent-trace-context-codec.ts](packages/eve/src/tracing/agent-trace-context-codec.ts)
- [packages/eve/src/tracing/agent-trace-context-store.test.ts](packages/eve/src/tracing/agent-trace-context-store.test.ts)
- [packages/eve/src/tracing/agent-trace-context-store.ts](packages/eve/src/tracing/agent-trace-context-store.ts)
- [packages/eve/src/tracing/agent-trace-state.ts](packages/eve/src/tracing/agent-trace-state.ts)
- [packages/eve/src/tracing/content-attributes.test.ts](packages/eve/src/tracing/content-attributes.test.ts)
- [packages/eve/src/tracing/content-attributes.ts](packages/eve/src/tracing/content-attributes.ts)
- [packages/eve/src/tracing/content-span-processor.test.ts](packages/eve/src/tracing/content-span-processor.test.ts)
- [packages/eve/src/tracing/content-span-processor.ts](packages/eve/src/tracing/content-span-processor.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.test.ts](packages/eve/src/tracing/install-instrumentation-runtime.test.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.ts](packages/eve/src/tracing/install-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts](packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.ts](packages/eve/src/tracing/local-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-traces.test.ts](packages/eve/src/tracing/local-traces.test.ts)
- [packages/eve/src/tracing/local-traces.ts](packages/eve/src/tracing/local-traces.ts)
- [packages/eve/src/tracing/otel-declaration.test.ts](packages/eve/src/tracing/otel-declaration.test.ts)
- [packages/eve/src/tracing/sampled-trace.test.ts](packages/eve/src/tracing/sampled-trace.test.ts)
- [research/channel-audience-content-policy.md](research/channel-audience-content-policy.md)

</details>



This page provides an overview of Eve's OpenTelemetry (OTel)-backed instrumentation subsystem. The framework captures structured telemetry across agent executions, managing agent span contracts, durable trace state stores, content redaction policies, local trace persistence, and terminal-based trace viewers.

Because this is a parent page, it covers architectural concepts at a high level. For detailed implementation mechanics, refer to the child sections:
- [OTel Provider & Span Contracts](#2.5.1)
- [Local Traces & Trace Viewer](#2.5.2)

---

## Observability Architecture Overview

Eve's observability layer binds runtime lifecycle events to OpenTelemetry spans. The process-wide instrumentation runtime is initialized via `installInstrumentationRuntime()` [packages/eve/src/tracing/install-instrumentation-runtime.ts:36](), which configures OTel pipelines, registers trace context stores, and attaches the core agent instrumentation provider generated by `createAgentOtelInstrumentation()` [packages/eve/src/tracing/agent-otel-provider.ts:111]().

```mermaid
title "Eve Instrumentation Pipeline Architecture"
graph TD
    subgraph "Execution Surface"
        H["Harness / AI SDK"] -->|Emits Lifecycle Events| D["Instrumentation Dispatcher"]
    end

    subgraph "Tracing Core"
        D -->|Session & Turn Events| O[createAgentOtelInstrumentation]
        O -->|State Tracking| S["AgentTraceStateStore"]
        O -->|Span Spooling| T["TracerProvider"]
    end

    subgraph "Exporters & Storage"
        T -->|OTLP Spans| P["SpanProcessors"]
        P -->|Redaction & Filtering| F["contentFilteringProcessor"]
        F -->|Local Spooling| L["LocalTraceSpanProcessor"]
    end
```
Sources: `packages/eve/src/tracing/install-instrumentation-runtime.ts:36-114`, `packages/eve/src/tracing/agent-otel-provider.ts:111-157`

---

## Subsystem Components & Data Flow

The instrumentation framework bridges execution semantics (such as sessions, turns, attempts, and actions) with distributed tracing standards. 

### State Management and Idempotency
Trace state is tracked via the `AgentTraceStateStore` interface [packages/eve/src/tracing/agent-trace-state.ts:90](), which maintains durable references for active sessions, turns, and actions. Implementations such as `InMemoryAgentTraceStateStore` [packages/eve/src/tracing/agent-trace-state.ts:136]() and `ContextAgentTraceStateStore` ensure that concurrent operations and retries maintain consistent trace boundaries. 

Operations are tied together using deterministic idempotency keys defined in `packages/eve/src/instrumentation/lifecycle.ts`:
- `sessionIdempotencyKey` [packages/eve/src/instrumentation/lifecycle.ts:116]()
- `turnIdempotencyKey` [packages/eve/src/instrumentation/lifecycle.ts:120]()
- `attemptIdempotencyKey` [packages/eve/src/instrumentation/lifecycle.ts:124]()
- `actionIdempotencyKey` [packages/eve/src/tracing/agent-otel-provider.test.ts:63]()

```mermaid
title "Natural Language to Code Entity Space: Trace Lifecycle"
graph LR
    subgraph "Conceptual Execution"
        NL_S["Agent Session"] --> NL_T["Conversation Turn"]
        NL_T --> NL_A["Tool / Subagent Action"]
    end

    subgraph "Code Entity Space"
        CE_S["AgentSessionTraceState"] --> CE_T["AgentTurnTraceState"]
        CE_T --> CE_A["AgentActionTraceState"]
        CE_K["sessionIdempotencyKey / turnIdempotencyKey"] -.-> CE_S
    end
```
Sources: `packages/eve/src/tracing/agent-trace-state.ts:16-133`, `packages/eve/src/instrumentation/lifecycle.ts:116-150`

---

## Child Pages

- **OTel Provider & Span Contracts** (#2.5.1): Detailed coverage of `createAgentOtelInstrumentation`, session/turn/attempt/action scope mapping, trace capture policies, channel audience classification, and trace context propagation across worker boundaries and remote agents.
- **Local Traces & Trace Viewer** (#2.5.2): Details on the local instrumentation runtime (`installLocalInstrumentationRuntime`), content attribute redaction (`contentFilteringProcessor`), the local trace reader (`parseLocalTraceSegment`), the `eve traces` CLI command, and the full-screen TUI trace viewer.

Sources: `packages/eve/src/tracing/agent-otel-provider.ts:1-115`, `packages/eve/src/tracing/install-instrumentation-runtime.ts:1-85`

---

# Page: OTel Provider & Span Contracts

# OTel Provider & Span Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/meta.json](docs/guides/meta.json)
- [docs/guides/remote-agents.md](docs/guides/remote-agents.md)
- [packages/eve/scripts/vendor-compiled/declarations/@opentelemetry/api.d.ts](packages/eve/scripts/vendor-compiled/declarations/@opentelemetry/api.d.ts)
- [packages/eve/scripts/vendor-compiled/declarations/@vercel/otel.d.ts](packages/eve/scripts/vendor-compiled/declarations/@vercel/otel.d.ts)
- [packages/eve/src/cli/commands/trace-detail.test.ts](packages/eve/src/cli/commands/trace-detail.test.ts)
- [packages/eve/src/cli/commands/trace-detail.ts](packages/eve/src/cli/commands/trace-detail.ts)
- [packages/eve/src/execution/workflow-trace-context.ts](packages/eve/src/execution/workflow-trace-context.ts)
- [packages/eve/src/instrumentation/ai-sdk-hook-bridge.test.ts](packages/eve/src/instrumentation/ai-sdk-hook-bridge.test.ts)
- [packages/eve/src/instrumentation/ai-sdk-hook-bridge.ts](packages/eve/src/instrumentation/ai-sdk-hook-bridge.ts)
- [packages/eve/src/instrumentation/lifecycle.ts](packages/eve/src/instrumentation/lifecycle.ts)
- [packages/eve/src/instrumentation/native-events.ts](packages/eve/src/instrumentation/native-events.ts)
- [packages/eve/src/instrumentation/runtime.test.ts](packages/eve/src/instrumentation/runtime.test.ts)
- [packages/eve/src/instrumentation/runtime.ts](packages/eve/src/instrumentation/runtime.ts)
- [packages/eve/src/instrumentation/session-context.ts](packages/eve/src/instrumentation/session-context.ts)
- [packages/eve/src/protocol/traceparent.test.ts](packages/eve/src/protocol/traceparent.test.ts)
- [packages/eve/src/protocol/traceparent.ts](packages/eve/src/protocol/traceparent.ts)
- [packages/eve/src/public/channels/eve-forwarded-principal.integration.test.ts](packages/eve/src/public/channels/eve-forwarded-principal.integration.test.ts)
- [packages/eve/src/public/channels/eve-session-routes.test.ts](packages/eve/src/public/channels/eve-session-routes.test.ts)
- [packages/eve/src/subagents/remote-dispatch.test.ts](packages/eve/src/subagents/remote-dispatch.test.ts)
- [packages/eve/src/subagents/remote-dispatch.ts](packages/eve/src/subagents/remote-dispatch.ts)
- [packages/eve/src/tracing/agent-action-instrumentation.ts](packages/eve/src/tracing/agent-action-instrumentation.ts)
- [packages/eve/src/tracing/agent-approval-instrumentation.ts](packages/eve/src/tracing/agent-approval-instrumentation.ts)
- [packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts](packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts)
- [packages/eve/src/tracing/agent-otel-provider.test.ts](packages/eve/src/tracing/agent-otel-provider.test.ts)
- [packages/eve/src/tracing/agent-otel-provider.ts](packages/eve/src/tracing/agent-otel-provider.ts)
- [packages/eve/src/tracing/agent-otel-runtime-context.ts](packages/eve/src/tracing/agent-otel-runtime-context.ts)
- [packages/eve/src/tracing/agent-otel-session-context.ts](packages/eve/src/tracing/agent-otel-session-context.ts)
- [packages/eve/src/tracing/agent-otel-usage.ts](packages/eve/src/tracing/agent-otel-usage.ts)
- [packages/eve/src/tracing/agent-span-contract.ts](packages/eve/src/tracing/agent-span-contract.ts)
- [packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts](packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts)
- [packages/eve/src/tracing/agent-tool-instrumentation.ts](packages/eve/src/tracing/agent-tool-instrumentation.ts)
- [packages/eve/src/tracing/agent-trace-context-codec.ts](packages/eve/src/tracing/agent-trace-context-codec.ts)
- [packages/eve/src/tracing/agent-trace-context-store.test.ts](packages/eve/src/tracing/agent-trace-context-store.test.ts)
- [packages/eve/src/tracing/agent-trace-context-store.ts](packages/eve/src/tracing/agent-trace-context-store.ts)
- [packages/eve/src/tracing/agent-trace-state.ts](packages/eve/src/tracing/agent-trace-state.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.ts](packages/eve/src/tracing/install-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts](packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts)
- [packages/eve/src/tracing/otel-declaration.ts](packages/eve/src/tracing/otel-declaration.ts)
- [packages/eve/src/tracing/otel-registration.scenario.test.ts](packages/eve/src/tracing/otel-registration.scenario.test.ts)
- [packages/eve/src/tracing/otel-registration.test.ts](packages/eve/src/tracing/otel-registration.test.ts)
- [packages/eve/src/tracing/otel-registration.ts](packages/eve/src/tracing/otel-registration.ts)
- [packages/eve/src/tracing/sampled-trace.ts](packages/eve/src/tracing/sampled-trace.ts)

</details>



## Purpose and Scope

This document specifies the OpenTelemetry (OTel) instrumentation architecture within the Eve framework. It covers the core initialization function `createAgentOtelInstrumentation`, the hierarchical span lifecycle scopes (session, turn, attempt, and action), deterministic idempotency keys, trace capture policies driven by channel audiences, and trace context propagation across serverless worker boundaries and remote agent calls.

Sources: `[packages/eve/src/tracing/agent-otel-provider.ts:84-108]`, `[packages/eve/src/instrumentation/lifecycle.ts:18-150]`

---

## Instrumentation Factory (`createAgentOtelInstrumentation`)

The primary entrypoint for Eve's OpenTelemetry integration is `createAgentOtelInstrumentation`, which accepts an `AgentOtelInstrumentationInput` configuration and returns an `AgentOtelInstrumentation` definition containing lifecycle hooks and trace context runners.

```ts
export function createAgentOtelInstrumentation(
  input: AgentOtelInstrumentationInput,
): AgentOtelInstrumentation { ... }
```

The function coordinates several specialized instrumentation sub-modules:
- **Actions**: `createAgentActionInstrumentation` manages durable `agent.action` spans around runtime dispatches (`[packages/eve/src/tracing/agent-action-instrumentation.ts:58-69]()`).
- **Approvals**: `createAgentApprovalInstrumentation` wraps Human-in-the-Loop (HITL) authorization gates (`[packages/eve/src/tracing/agent-otel-provider.ts:134-139]()`).
- **Tools**: `createAgentToolInstrumentation` instruments individual tool executions (`[packages/eve/src/tracing/agent-otel-provider.ts:140-153]()`).
- **Memory**: `createAgentMemoryInstrumentation` tracks memory scope reads and writes (`[packages/eve/src/tracing/agent-otel-provider.ts:154-154]()`).
- **Session & Turn Context**: `createAgentOtelSessionContext` handles session/turn initialization, trace seeding, and sampling decisions (`[packages/eve/src/tracing/agent-otel-session-context.ts:51-137]()`).

### Diagram: Initialization & Subsystem Delegation

```mermaid
graph TD
  A["Client Request"] --> B["createAgentOtelInstrumentation()"]
  B --> C["createAgentOtelSessionContext()"]
  B --> D["createAgentActionInstrumentation()"]
  B --> E["createAgentToolInstrumentation()"]
  B --> F["createAgentApprovalInstrumentation()"]
  B --> G["createAgentMemoryInstrumentation()"]
  C --> H["AgentSessionTraceState / AgentTurnTraceState"]
  D --> I["AgentActionTraceState"]
  E --> J["Tool Spans"]
  F --> K["Approval Spans"]
  G --> L["Memory Spans"]

  subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
  end
```
Sources: `[packages/eve/src/tracing/agent-otel-provider.ts:111-157]`, `[packages/eve/src/tracing/agent-otel-session-context.ts:51-137]`, `[packages/eve/src/tracing/agent-action-instrumentation.ts:58-69]`

---

## Structural Scopes & Idempotency Keys

Eve structures traces into a strict hierarchy of execution scopes. Each scope is associated with an explicit idempotency key constructor, allowing durable state stores to prevent duplicate recording across retries or worker restarts.

### Hierarchy Scopes

1. **Session Scope (`session`)**: Represents an entire conversation session. Created via `sessionIdempotencyKey(sessionId)` (`[packages/eve/src/instrumentation/lifecycle.ts:116-118]()`).
2. **Turn Scope (`turn`)**: Represents a single user input or autonomous scheduler tick. Created via `turnIdempotencyKey(sessionId, turnId)` (`[packages/eve/src/instrumentation/lifecycle.ts:120-122]()`).
3. **Attempt Scope (`step.attempt`)**: Represents a model generation attempt within a specific step. Defined by `InstrumentationAttemptScope` and keyed via `attemptIdempotencyKey(scope)` (`[packages/eve/src/instrumentation/lifecycle.ts:18-27]`, `[124-126]()`).
4. **Model Call Scope (`model`)**: A lower-level execution of an LLM call inside a step, keyed via `modelCallIdempotencyKey(scope, stepNumber)` (`[packages/eve/src/instrumentation/lifecycle.ts:129-134]()`).
5. **Action/Tool Scope (`action`)**: Represents tool executions, subagent calls, or remote agent dispatches, keyed via `actionIdempotencyKey` or `toolCallIdempotencyKey` (`[packages/eve/src/instrumentation/lifecycle.ts:136-142]()`).

Sources: `[packages/eve/src/instrumentation/lifecycle.ts:18-150]`, `[packages/eve/src/tracing/agent-trace-state.ts:16-70]`

---

## Trace Capture Policies & Channel Audience

Tracing behavior is guarded by `TraceCapturePolicy` declarations and `ChannelAudience` levels (`public`, `private`, `unknown`) (`[packages/eve/src/tracing/otel-declaration.ts:84]`, `[packages/eve/src/shared/channel-audience.ts]()`). The policy determines whether inputs, outputs, or entire traces are recorded.

```mermaid
graph TD
  A["Incoming Event & Context"] --> B["normalizeChannelAudience()"]
  B --> C["resolveTracePolicyDecision()"]
  C --> D{"Decision Action?"}
  D -->|Drop| E["Suppress Span / Emit Empty"]
  D -->|Record| F["Apply Content Options (recordInputs / recordOutputs)"]
  F --> G["Export Filtered Span Processor"]

  subgraph "Code Entity Space"
    B["normalizeChannelAudience()"]
    C["resolveTracePolicyDecision()"]
    G["contentFilteringProcessor()"]
  end
```
Sources: `[packages/eve/src/tracing/agent-otel-provider.ts:45-53]`, `[packages/eve/src/tracing/otel-declaration.ts:84]`, `[packages/eve/src/tracing/content-span-processor.ts]`

---

## Trace Context Propagation Across Workers & Remote Agents

When an Eve worker dispatches work to a remote agent (`defineRemoteAgent`) or encounters a serverless worker handoff, trace context must be serialized and propagated (`[docs/guides/remote-agents.md:6-18]()`).

### Propagation Mechanism

- **Trace Seeds**: `InstrumentationTraceSeed` encapsulates `traceId`, `spanId`, `traceFlags`, and capture decisions (`[packages/eve/src/instrumentation/lifecycle.ts:64]`).
- **Forwarded Trace Policies**: Handled via `ParentTraceContextKey` and baggage headers, allowing child workers or remote agents to inherit the strict telemetry ceilings of their caller without expanding access (`[packages/eve/src/tracing/agent-otel-session-context.ts:80-134]`, `[packages/eve/src/subagents/remote-dispatch.ts]()`).
- **State Store Persistence**: Durable state stores (`AgentTraceStateStore`) persist session, turn, and invocation state (`[packages/eve/src/tracing/agent-trace-state.ts:90-133]()`), enabling suspended or migrated serverless functions to resume span hierarchies seamlessly.

Sources: `[packages/eve/src/tracing/agent-otel-session-context.ts:80-134]`, `[packages/eve/src/subagents/remote-dispatch.ts]`, `[packages/eve/src/tracing/agent-trace-state.ts:90-133]`

---

# Page: Local Traces & Trace Viewer

# Local Traces & Trace Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/eve/src/cli/commands/trace.integration.test.ts](packages/eve/src/cli/commands/trace.integration.test.ts)
- [packages/eve/src/cli/commands/trace.ts](packages/eve/src/cli/commands/trace.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-content.test.ts](packages/eve/src/cli/dev/tui/traces/trace-content.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-content.ts](packages/eve/src/cli/dev/tui/traces/trace-content.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-conversation.test.ts](packages/eve/src/cli/dev/tui/traces/trace-conversation.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts](packages/eve/src/cli/dev/tui/traces/trace-conversation.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-store.ts](packages/eve/src/cli/dev/tui/traces/trace-store.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-view.test.ts](packages/eve/src/cli/dev/tui/traces/trace-view.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-view.ts](packages/eve/src/cli/dev/tui/traces/trace-view.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.test.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-session.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.test.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-state.test.ts)
- [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts](packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts)
- [packages/eve/src/instrumentation/content.test.ts](packages/eve/src/instrumentation/content.test.ts)
- [packages/eve/src/instrumentation/content.ts](packages/eve/src/instrumentation/content.ts)
- [packages/eve/src/instrumentation/memory.ts](packages/eve/src/instrumentation/memory.ts)
- [packages/eve/src/public/instrumentation/index.ts](packages/eve/src/public/instrumentation/index.ts)
- [packages/eve/src/tracing/content-attributes.test.ts](packages/eve/src/tracing/content-attributes.test.ts)
- [packages/eve/src/tracing/content-attributes.ts](packages/eve/src/tracing/content-attributes.ts)
- [packages/eve/src/tracing/content-span-processor.test.ts](packages/eve/src/tracing/content-span-processor.test.ts)
- [packages/eve/src/tracing/content-span-processor.ts](packages/eve/src/tracing/content-span-processor.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.test.ts](packages/eve/src/tracing/install-instrumentation-runtime.test.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.ts](packages/eve/src/tracing/local-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-trace-reader.ts](packages/eve/src/tracing/local-trace-reader.ts)
- [packages/eve/src/tracing/local-traces.test.ts](packages/eve/src/tracing/local-traces.test.ts)
- [packages/eve/src/tracing/local-traces.ts](packages/eve/src/tracing/local-traces.ts)
- [packages/eve/src/tracing/otel-declaration.test.ts](packages/eve/src/tracing/otel-declaration.test.ts)
- [packages/eve/src/tracing/sampled-trace.test.ts](packages/eve/src/tracing/sampled-trace.test.ts)
- [packages/eve/test/tui-client/tui-traces.ts](packages/eve/test/tui-client/tui-traces.ts)
- [research/channel-audience-content-policy.md](research/channel-audience-content-policy.md)
- [research/provider-neutral-local-observability.md](research/provider-neutral-local-observability.md)

</details>



## Purpose & Scope

This page covers the local instrumentation runtime, content attribute redaction policies, the local trace reader, the `eve traces` CLI command set, and the architecture of the full-screen Terminal UI (TUI) trace viewer. Eve’s local tracing subsystem captures OTel-compatible telemetry spans during development, persists them to disk under `.eve/traces/v1`, and provides both command-line inspection and interactive conversation-tree navigation.

Sources: `packages/eve/src/tracing/local-instrumentation-runtime.ts:1-40` [packages/eve/src/tracing/local-instrumentation-runtime.ts](), `packages/eve/src/cli/commands/trace.ts:1-20` [packages/eve/src/cli/commands/trace.ts]()

---

## Local Instrumentation Runtime & Storage

During `eve dev` execution, the local instrumentation runtime initializes a span processor (`createLocalTracesProcessor`) that intercepts OTel spans and flushes them to local segment files under `.eve/traces/v1` [packages/eve/src/tracing/local-instrumentation-runtime.ts:18-39](), [packages/eve/src/cli/commands/trace.ts:19](). 

The runtime configures a zero-config local policy (`localTracePolicy`) which admits all development sessions [packages/eve/src/tracing/local-instrumentation-runtime.ts:14-16](). When sessions complete or fail, conversation traces are released or retained according to store retention rules [packages/eve/src/tracing/install-instrumentation-runtime.test.ts:131-161]().

```mermaid
graph TD
  subgraph "Runtime & OTel Pipeline"
    A["Agent Execution"] -->|Spans| B["otel() Trace Policy"]
    B -->|Managed Pipeline| C["createLocalTracesProcessor"]
  end
  subgraph "Filesystem Storage"
    C -->|Segment Files| D[".eve/traces/v1/"]
  end
  
  classDef default stroke:#000,fill:#fff;
```
*Figure 1: Data flow from agent execution spans to local filesystem storage.*

Sources: `packages/eve/src/tracing/local-instrumentation-runtime.ts:1-40` [packages/eve/src/tracing/local-instrumentation-runtime.ts](), `packages/eve/src/tracing/install-instrumentation-runtime.test.ts:130-161` [packages/eve/src/tracing/install-instrumentation-runtime.test.ts]()

---

## Content Attribute Redaction & Policies

Content policies manage whether inputs and outputs are recorded into local traces. By default, local traces retain conversation prompt text, tool arguments, reasoning, and tool results [packages/eve/src/tracing/local-traces.test.ts:79-85](). 

Authors can control redaction via environment variables such as `EVE_TRACES_CONTENT=off`, which maps to full local redaction (`recordInputs: false`, `recordOutputs: false`) [packages/eve/src/tracing/local-traces.test.ts:103-110](), or programmatically via span export policies (`redactSpanInputs()`, `redactSpanOutputs()`) [research/channel-audience-content-policy.md:122-138]().

```mermaid
graph TD
  subgraph "Content Policy Space"
  E["resolveLocalTracesContent"] -->|EVE_TRACES_CONTENT=off| F["Redact Inputs & Outputs"]
  E -->|Default / on| G["Retain Full Content"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 2: Content attribute redaction decision tree.*

Sources: `packages/eve/src/tracing/local-traces.test.ts:79-111` [packages/eve/src/tracing/local-traces.test.ts](), `research/channel-audience-content-policy.md:120-138` [research/channel-audience-content-policy.md]()

---

## Local Trace Reader & CLI Commands (`eve traces`)

The local trace reader (`listLocalTraces`, `resolveLocalTraces`) scans `.eve/traces/v1`, parses OTLP JSON segment files, groups spans by `traceId` and `conversationId`, and orders them chronologically [packages/eve/src/cli/commands/trace.ts:35-75](), [packages/eve/src/cli/commands/trace.integration.test.ts:21-52]().

The `eve traces` CLI exposes commands to list and show traces:
- `eve traces ls`: Outputs a tabular list of captured traces (Trace ID, Conversation, Agent, Started, Duration, Spans) [packages/eve/src/cli/commands/trace.ts:77-127]().
- `eve traces show [reference]`: Renders a structured span tree, token counts, model names, and cost estimations for a given trace ID, session ID, or unambiguous prefix [packages/eve/src/cli/commands/trace.ts:35-65], [129-164]().

```mermaid
graph TD
  subgraph "CLI Command Space"
  H["runTraceListCommand"] -->|Calls| I["listLocalTraces"]
  J["runTraceShowCommand"] -->|Calls| K["resolveLocalTraces"]
  K -->|Filters Spans| L["renderSpanTree"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 3: CLI trace command execution path.*

Sources: `packages/eve/src/cli/commands/trace.ts:35-164` [packages/eve/src/cli/commands/trace.ts](), `packages/eve/src/cli/commands/trace.integration.test.ts:21-78` [packages/eve/src/cli/commands/trace.integration.test.ts]()

---

## Full-Screen TUI Trace Viewer Architecture

The interactive terminal UI (TUI) trace viewer provides a conversation-oriented visualization of local traces [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:1-7](). Instead of a latency waterfall, traces are re-told as an alternating flow of user messages, assistant replies, reasoning blocks, and tool calls [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:60-87]().

### Core Modules & State Machine

- **`TraceViewerSession`**: Manages store polling, key events, mouse drag selection, and frame painting [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts:1-146]().
- **`reduceTraceViewerKey`**: Pure reducer handling navigation (`j`/`k`, `up`/`down`, `home`/`end`), drawer toggling (`enter`), and panel focus shifting (`tab`) [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts:96-176]().
- **`renderTraceViewer`**: Pure frame renderer composing the header, conversation timeline, optional detail drawer, and footer [packages/eve/src/cli/dev/tui/traces/trace-view.ts:69-123]().
- **`buildConversationItems`**: Maps raw OTel spans (`agent.turn`, `agent.channel.delivery`, `ai.streamText.doStream`, `agent.action`) into structured `ConversationItem` records [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:60-173]().

```mermaid
graph TD
  subgraph "TUI View & State Architecture"
  M["TraceViewerSession"] -->|Dispatches Keys| N["reduceTraceViewerKey"]
  N -->|Updates State| O["renderTraceViewer"]
  O -->|Builds Flow| P["buildConversationItems"]
  P -->|Reads Spans| Q["LocalTraceReader"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 4: TUI Trace Viewer state and rendering flow.*

Sources: `packages/eve/src/cli/dev/tui/traces/trace-conversation.ts:60-173` [packages/eve/src/cli/dev/tui/traces/trace-conversation.ts](), `packages/eve/src/cli/dev/tui/traces/trace-view.ts:69-123` [packages/eve/src/cli/dev/tui/traces/trace-view.ts](), `packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts:96-176` [packages/eve/src/cli/dev/tui/traces/trace-viewer-state.ts](), `packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts:60-146` [packages/eve/src/cli/dev/tui/traces/trace-viewer-session.ts]()

---

# Page: Dev Server & Runtime Artifacts

# Dev Server & Runtime Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frameworks/nuxt/package.json](apps/frameworks/nuxt/package.json)
- [packages/eve/src/cli/dev/local-server-process.test.ts](packages/eve/src/cli/dev/local-server-process.test.ts)
- [packages/eve/src/cli/dev/local-server-process.ts](packages/eve/src/cli/dev/local-server-process.ts)
- [packages/eve/src/internal/materialized-authored-modules.ts](packages/eve/src/internal/materialized-authored-modules.ts)
- [packages/eve/src/internal/nitro/dev-client-address.test.ts](packages/eve/src/internal/nitro/dev-client-address.test.ts)
- [packages/eve/src/internal/nitro/dev-client-address.ts](packages/eve/src/internal/nitro/dev-client-address.ts)
- [packages/eve/src/internal/nitro/dev-generation-artifacts.scenario.test.ts](packages/eve/src/internal/nitro/dev-generation-artifacts.scenario.test.ts)
- [packages/eve/src/internal/nitro/dev-runtime-artifacts.integration.test.ts](packages/eve/src/internal/nitro/dev-runtime-artifacts.integration.test.ts)
- [packages/eve/src/internal/nitro/dev-runtime-artifacts.ts](packages/eve/src/internal/nitro/dev-runtime-artifacts.ts)
- [packages/eve/src/internal/nitro/dev-runtime-source-snapshot-copy.ts](packages/eve/src/internal/nitro/dev-runtime-source-snapshot-copy.ts)
- [packages/eve/src/internal/nitro/dev-runtime-source-snapshot.ts](packages/eve/src/internal/nitro/dev-runtime-source-snapshot.ts)
- [packages/eve/src/internal/nitro/development-generation.ts](packages/eve/src/internal/nitro/development-generation.ts)
- [packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.test.ts](packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.test.ts)
- [packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts](packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts)
- [packages/eve/src/internal/nitro/host/dev-authored-source-watcher.scenario.test.ts](packages/eve/src/internal/nitro/host/dev-authored-source-watcher.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/dev-authored-source-watcher.ts](packages/eve/src/internal/nitro/host/dev-authored-source-watcher.ts)
- [packages/eve/src/internal/nitro/host/dev-server-http.ts](packages/eve/src/internal/nitro/host/dev-server-http.ts)
- [packages/eve/src/internal/nitro/host/drained-nitro-dev-server.scenario.test.ts](packages/eve/src/internal/nitro/host/drained-nitro-dev-server.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/drained-nitro-dev-server.ts](packages/eve/src/internal/nitro/host/drained-nitro-dev-server.ts)
- [packages/eve/src/internal/nitro/host/start-development-server.test.ts](packages/eve/src/internal/nitro/host/start-development-server.test.ts)
- [packages/eve/src/internal/nitro/host/start-development-server.ts](packages/eve/src/internal/nitro/host/start-development-server.ts)
- [packages/eve/src/internal/testing/scenario-app.ts](packages/eve/src/internal/testing/scenario-app.ts)
- [packages/eve/src/internal/workflow/development-world-client.ts](packages/eve/src/internal/workflow/development-world-client.ts)
- [packages/eve/src/internal/workflow/development-world-codec.test.ts](packages/eve/src/internal/workflow/development-world-codec.test.ts)
- [packages/eve/src/internal/workflow/development-world-codec.ts](packages/eve/src/internal/workflow/development-world-codec.ts)
- [packages/eve/src/internal/workflow/development-world-server.integration.test.ts](packages/eve/src/internal/workflow/development-world-server.integration.test.ts)
- [packages/eve/src/internal/workflow/development-world-server.ts](packages/eve/src/internal/workflow/development-world-server.ts)
- [packages/eve/src/internal/workflow/local-world-delivery-timeouts.test.ts](packages/eve/src/internal/workflow/local-world-delivery-timeouts.test.ts)
- [packages/eve/src/internal/workflow/local-world-delivery-timeouts.ts](packages/eve/src/internal/workflow/local-world-delivery-timeouts.ts)
- [packages/eve/src/setup/scaffold/extension-peer-compatibility.scenario.test.ts](packages/eve/src/setup/scaffold/extension-peer-compatibility.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-apps.scenario.test.ts](packages/eve/test/scenarios/dev-server-apps.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-chaos.scenario.test.ts](packages/eve/test/scenarios/dev-server-chaos.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-connections.scenario.test.ts](packages/eve/test/scenarios/dev-server-connections.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-descriptors.ts](packages/eve/test/scenarios/dev-server-descriptors.ts)
- [packages/eve/test/scenarios/dev-server-rebuild.scenario.test.ts](packages/eve/test/scenarios/dev-server-rebuild.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-workflow-generations.scenario.test.ts](packages/eve/test/scenarios/dev-server-workflow-generations.scenario.test.ts)
- [packages/eve/test/scenarios/framework-next-build.scenario.test.ts](packages/eve/test/scenarios/framework-next-build.scenario.test.ts)
- [packages/eve/test/scenarios/framework-nuxt-build.scenario.test.ts](packages/eve/test/scenarios/framework-nuxt-build.scenario.test.ts)

</details>



## Purpose and Scope
This document details how `eve dev` initializes, builds, and hot-rebuilds runtime artifacts for local development. It covers the staging of isolated dev runtime source snapshots, change detection via authored source watchers, transaction coordination for structural vs. non-structural rebuilds, the parent-child workflow world server protocol, and the local server process running on Nitro.

Sources: [`packages/eve/src/internal/nitro/host/start-development-server.ts:1-73`]()

---

## 1. Dev Runtime Source Snapshots & Generation Management

To prevent file-locking conflicts and ensure transactional integrity during hot-reloads, `eve dev` never builds directly against the working tree. Instead, it computes an immutable snapshot plan and copies authored sources into an isolated `.eve/dev-runtime/snapshots/` generation directory.

### Snapshot Planning and Copying
* `createDevelopmentSourceSnapshotPlan` (`[packages/eve/src/internal/nitro/dev-runtime-source-snapshot.ts:75-158]()`) analyzes the application root, package manifests, and TypeScript dependency graphs (`tsconfig.*.json`) to determine which files require copying or dependency mounting.
* `copyDevelopmentSourceSnapshot` (`[packages/eve/src/internal/nitro/dev-runtime-source-snapshot-copy.ts:13-36]`) clones the discovered source files using clone-file system flags (`fsConstants.COPYFILE_FICLONE`) and materializes dependency symjunctions.
* `stageDevelopmentRuntimeArtifactsSnapshot` (`[packages/eve/src/internal/nitro/dev-runtime-artifacts.ts:84-147]`) coordinates copying the compiled artifacts directory into the isolated snapshot app root and rewriting the compiled agent manifest paths.

```mermaid
graph TD
    subgraph "Natural Language & Architecture Space"
      A["Working Tree Source Files"] -->| "createDevelopmentSourceSnapshotPlan" | B["Snapshot Plan"]
      B -->| "copyDevelopmentSourceSnapshot" | C["Isolated Dev Runtime Snapshot"]
      C -->| "stageDevelopmentRuntimeArtifactsSnapshot" | D["Compiled Manifest & Module Map"]
    end

    subgraph "Code Entity Space"
      AA["packages/eve/src/internal/nitro/dev-runtime-source-snapshot.ts:createDevelopmentSourceSnapshotPlan"] --> BB["packages/eve/src/internal/nitro/dev-runtime-source-snapshot-copy.ts:copyDevelopmentSourceSnapshot"]
      BB --> CC["packages/eve/src/internal/nitro/dev-runtime-artifacts.ts:stageDevelopmentRuntimeArtifactsSnapshot"]
    end

    A --- AA
    B --- BB
    C --- CC
```
Sources: [`packages/eve/src/internal/nitro/dev-runtime-source-snapshot.ts:75-158]`, [`packages/eve/src/internal/nitro/dev-runtime-source-snapshot-copy.ts:13-36]`, [`packages/eve/src/internal/nitro/dev-runtime-artifacts.ts:84-147`]()

---

## 2. Authored Source Watchers & Rebuild Coordination

The local dev server monitors filesystem mutations using a chokidar-backed watcher configured to ignore build and dependency directories (`.eve`, `node_modules`, `.next`, etc.).

### Watcher Lifecycle & Rebuilds
* `startAuthoredSourceWatcher` (`[packages/eve/src/internal/nitro/host/dev-authored-source-watcher.ts:58-195]()`) starts the file watcher, handles event debouncing (`DEBOUNCE_MS = 120`), and exposes the `AuthoredSourceWatcherHandle` interface (`close`, `flush`, `rebuild`, `suspend`, `resume`).
* `createDevelopmentAuthoredRebuildCoordinator` (`[packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts]()`) manages the transaction boundary when a file change occurs, distinguishing between **structural reloads** (which require replacing the Nitro worker process) and **artifact updates** (which hot-refresh runtime modules).

```mermaid
graph TD
    subgraph "Natural Language & Architecture Space"
      FS["Filesystem Mutation"] -->| "Chokidar Event" | W["startAuthoredSourceWatcher"]
      W -->| "Debounce Timer" | C["createDevelopmentAuthoredRebuildCoordinator"]
      C -->| "Structural vs Non-structural" | R["Nitro Worker Replacement or Module Refresh"]
    end

    subgraph "Code Entity Space"
      FS --- W1["packages/eve/src/internal/nitro/host/dev-authored-source-watcher.ts:startAuthoredSourceWatcher"]
      C --- C1["packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts"]
    end
```
Sources: [`packages/eve/src/internal/nitro/host/dev-authored-source-watcher.ts:58-195]`, [`packages/eve/src/internal/nitro/host/dev-authored-rebuild-coordinator.ts`]()

---

## 3. Development World Workflow Server & Client Shims

Because dev workers are disposable and restarted on structural reloads, active workflow runs cannot maintain state inside the ephemeral worker process. Eve implements a host-managed workflow world server pattern.

### Architecture
* `createParentDevelopmentWorkflowWorld` (`[packages/eve/src/internal/workflow/development-world-server.ts]()`) runs in the CLI parent process, maintaining durable workflow queues, state, and step registry across generations.
* `createDevelopmentWorkflowWorld` (`[packages/eve/src/internal/workflow/development-world-client.ts:88-132]()`) provides an interface-faithful `World` shim inside the dev worker process that forwards all method calls back to the parent CLI process via HTTP protocol routes (`DEVELOPMENT_WORKFLOW_WORLD_ROUTE`).
* **Generation Pinning**: Inbound queue deliveries are pinned to the generation identifier active when the run started, ensuring that step retries and continuations after a hot reload always execute against the correct compiled module snapshot.

```mermaid
graph TD
    subgraph "Natural Language & Architecture Space"
      W["Dev Worker Runtime"] -->| "HTTP /eve/workflow/world" | P["Parent CLI Process"]
      P -->| "createParentDevelopmentWorkflowWorld" | DB["Local World State & Queues"]
      W -->| "createDevelopmentWorkflowWorld" | WShim["Forwarding World Shim"]
    end

    subgraph "Code Entity Space"
      WShim --- ClientCode["packages/eve/src/internal/workflow/development-world-client.ts:createDevelopmentWorkflowWorld"]
      P --- ServerCode["packages/eve/src/internal/workflow/development-world-server.ts:createParentDevelopmentWorkflowWorld"]
    end
```
Sources: [`packages/eve/src/internal/workflow/development-world-client.ts:88-132]`, [`packages/eve/src/internal/workflow/development-world-server.ts`]()

---

## 4. Local Server Process & Nitro Dev Host Hosting

The command `eve dev` boots an application host and spins up a local web server utilizing Nitro.

### Server Startup Sequence
1. `loadDevelopmentEnvironmentFiles` (`[packages/eve/src/internal/nitro/host/start-development-server.ts:43]()`) loads local `.env` configuration.
2. `prepareDevelopmentApplicationHost` compiles the agent manifest and sets up sandbox run identifiers.
3. `createDevelopmentApplicationNitro` constructs the Nitro configuration object pointing to the build directory.
4. `DrainedNitroDevServer` (`[packages/eve/src/internal/nitro/host/drained-nitro-dev-server.ts]()`) handles binding to ports (defaulting to port `3000` with fallback search on collision via `MAX_DEVELOPMENT_SERVER_PORT_ATTEMPTS`).
5. `DevelopmentServerState` records the active server URL so that TUI cli commands can communicate with the running instance.

```mermaid
graph TD
    subgraph "Natural Language & Architecture Space"
      CLI["eve dev command"] -->| "prepareDevelopmentApplicationHost" | Host["Prepared Host"]
      Host -->| "createDevelopmentApplicationNitro" | Nitro["Nitro Instance"]
      Nitro -->| "DrainedNitroDevServer" | Server["Local Loopback Server"]
      Server -->| "DevelopmentServerState" | State["Recorded URL State"]
    end

    subgraph "Code Entity Space"
      CLI --- StartCode["packages/eve/src/internal/nitro/host/start-development-server.ts"]
      Nitro --- NitroCode["packages/eve/src/internal/nitro/host/create-application-nitro.ts"]
      Server --- ServerCode["packages/eve/src/internal/nitro/host/drained-nitro-dev-server.ts"]
    end
```
Sources: [`packages/eve/src/internal/nitro/host/start-development-server.ts:1-73`]()

---

# Page: Authoring API (Public Surface)

# Authoring API (Public Surface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/agent-runtime-diagram.tsx](apps/docs/components/geistdocs/agent-runtime-diagram.tsx)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [docs/concepts/execution-model-and-durability.mdx](docs/concepts/execution-model-and-durability.mdx)
- [docs/concepts/security-model.md](docs/concepts/security-model.md)
- [docs/reference/typescript-api.md](docs/reference/typescript-api.md)
- [docs/schedules.mdx](docs/schedules.mdx)
- [docs/tools/human-in-the-loop.md](docs/tools/human-in-the-loop.md)
- [docs/tools/overview.mdx](docs/tools/overview.mdx)
- [packages/eve/src/execution/model-call-batching.ts](packages/eve/src/execution/model-call-batching.ts)
- [packages/eve/src/internal/authored-definition/schema-backed.test.ts](packages/eve/src/internal/authored-definition/schema-backed.test.ts)
- [packages/eve/src/internal/authored-definition/schema-backed.ts](packages/eve/src/internal/authored-definition/schema-backed.ts)
- [packages/eve/src/public/models/openai/chatgpt/codex-app-server.test.ts](packages/eve/src/public/models/openai/chatgpt/codex-app-server.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/codex-app-server.ts](packages/eve/src/public/models/openai/chatgpt/codex-app-server.ts)
- [packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts](packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/credential-store.ts](packages/eve/src/public/models/openai/chatgpt/credential-store.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.integration.test.ts](packages/eve/src/public/models/openai/chatgpt/model.integration.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.test.ts](packages/eve/src/public/models/openai/chatgpt/model.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.ts](packages/eve/src/public/models/openai/chatgpt/model.ts)
- [packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts](packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/token-broker.ts](packages/eve/src/public/models/openai/chatgpt/token-broker.ts)
- [packages/eve/src/public/models/openai/chatgpt/transport.test.ts](packages/eve/src/public/models/openai/chatgpt/transport.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/transport.ts](packages/eve/src/public/models/openai/chatgpt/transport.ts)
- [packages/eve/src/public/models/openai/index.ts](packages/eve/src/public/models/openai/index.ts)
- [packages/eve/src/public/tools/index.ts](packages/eve/src/public/tools/index.ts)
- [packages/eve/src/runtime/resolve-tool.ts](packages/eve/src/runtime/resolve-tool.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.scenario.test.ts](packages/eve/src/setup/flows/chatgpt-auth.scenario.test.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.test.ts](packages/eve/src/setup/flows/chatgpt-auth.test.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.ts](packages/eve/src/setup/flows/chatgpt-auth.ts)

</details>



The Eve Authoring API is a collection of high-level `define*` helpers exported from the `eve` package and its subpaths. These helpers provide a type-safe, declarative way to define agent capabilities within the `agent/` directory. Eve follows a filesystem-first philosophy where the identity of a code entity—its name or ID—is derived from its location and filename slug rather than an explicit field within the code [docs/reference/typescript-api.md:8-16]().

Sources: [docs/reference/typescript-api.md:1-16]()

## Overview of Definition Helpers

The framework uses these helpers to normalize authored code into a compiled manifest that the runtime can execute. Each helper is designed to wrap specific protocols (e.g., MCP, OpenAPI) or behaviors (e.g., tools, channels) while providing a consistent `SessionContext` to execution handlers [docs/reference/typescript-api.md:6-30]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language concepts used in agent design map to specific Eve code entities and their corresponding `define*` functions.

**Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "AgentPersona"
        "Capabilities"
        "Communication"
        "Automation"
        "ExternalSystems"
        "Observability"
    end

    subgraph "CodeEntitySpace"
        "AgentPersona" --> D_AGENT["defineAgent()"]
        "AgentPersona" --> D_INST["defineInstructions()"]
        
        "Capabilities" --> D_TOOL["defineTool()"]
        "Capabilities" --> D_SKILL["defineSkill()"]
        "Capabilities" --> D_DYN["defineDynamic()"]
        
        "Communication" --> D_CHAN["defineChannel()"]
        
        "Automation" --> D_SCHED["defineSchedule()"]
        
        "ExternalSystems" --> D_MCP["defineMcpClientConnection()"]
        "ExternalSystems" --> D_OAPI["defineOpenAPIConnection()"]

        "Observability" --> D_HOOK["defineHook()"]
        "Observability" --> D_INST_CAP["defineInstrumentation()"]
    end
```
Sources: [docs/reference/typescript-api.md:33-55]()

## Core Authoring Capabilities

### Tools
Tools are typed functions that the model can invoke. Defined using `defineTool` from `eve/tools`, they require an input schema (typically Zod) and an execution handler [docs/reference/typescript-api.md:18-29](). Tools support advanced features like human-in-the-loop approvals (`needsApproval`), background execution, workflow tools (`defineWorkflowTool`), and dynamic tool sets (`defineDynamic`) [docs/reference/typescript-api.md:36-39]().
For details, see [Tools](#3.1).

Sources: [docs/reference/typescript-api.md:36-38]()

### Channels
Channels define how the agent communicates with the outside world. The `defineChannel` API allows authors to create HTTP routes, handle WebSocket upgrades, and interface with platform adapters like Slack, GitHub, Linear, and Discord [docs/reference/typescript-api.md:42-43]().
For details, see [Channels](#3.2).

Sources: [docs/reference/typescript-api.md:42-43]()

### Skills, Instructions & Hooks
Skills defined via `defineSkill` provide specialized procedures and knowledge, while instructions defined via `defineInstructions` manage system prompt composition [docs/reference/typescript-api.md:44-45](). Hooks defined via `defineHook` allow authors to observe and react to runtime lifecycle and stream events [docs/reference/typescript-api.md:47]().
For details, see [Skills, Instructions & Hooks](#3.3).

Sources: [docs/reference/typescript-api.md:44-47]()

### Connections, Subagents & Schedules
Eve allows agents to connect to external services via MCP and OpenAPI connection helpers (`defineMcpClientConnection`, `defineOpenAPIConnection`) [docs/reference/typescript-api.md:40-41](). Agents can delegate work to local or remote subagents (`defineRemoteAgent`) and perform background tasks using cron-based schedules via `defineSchedule` [docs/reference/typescript-api.md:48]().
For details, see [Connections, Subagents & Schedules](#3.4).

Sources: [docs/reference/typescript-api.md:40-48]()

### Sandbox
The sandbox provides a secure, isolated environment for tool execution. Defined via `defineSandbox` from `eve/sandbox`, it configures workspace seeding, network policy, and execution backends [docs/reference/typescript-api.md:50]().
For details, see [Sandbox](#3.5).

Sources: [docs/reference/typescript-api.md:50]()

### Memory Providers
First-class memory is configured via `defineMemory` and `defineMemoryProvider` from `eve/memory`, establishing memory scopes, backing stores like file or Vercel Blob, and memory integration registries [docs/reference/typescript-api.md:46]().
For details, see [Memory Providers](#3.6).

Sources: [docs/reference/typescript-api.md:46]()

### Models & Provider Integration
Models are configured via `defineAgent` or resolved through model defaults, supporting Anthropic, OpenAI, and ChatGPT/Codex subscription models with token brokers and credential stores [docs/reference/typescript-api.md:35]().
For details, see [Models & Provider Integration](#3.7).

Sources: [docs/reference/typescript-api.md:35]()

### Extensions & Self-Modification
Extensions package reusable capabilities with compatibility contracts, while the `@eve/self-modification` extension allows agents to edit, install, and repair their own capabilities.
For details, see [Extensions & Self-Modification](#3.8).

Sources: [docs/reference/typescript-api.md:33-55]()

## API Surface Relationship

The relationship between the Authoring API and the Runtime is bridged by the filesystem and the compiled manifest. The runtime resolves these authored definitions into executable structures used by the AI SDK and instrumentation providers.

**API Surface to Runtime Bridge**
```mermaid
graph LR
    subgraph "AuthoringSurface"
        T["tools/*.ts"] -- "defineTool()" --> MANIFEST["CompiledManifest"]
        C["channels/*.ts"] -- "defineChannel()" --> MANIFEST
        H["hooks/*.ts"] -- "defineHook()" --> MANIFEST
    end

    subgraph "EveRuntimeAndHarness"
        MANIFEST --> RESOLVE["RuntimeResolver"]
        RESOLVE --> BRIDGE["AISDKBridge"]
        BRIDGE --> OTEL["OTELInstrumentation"]
    end
```
Sources: [docs/reference/typescript-api.md:33-55]()

| Helper | Purpose | Primary File Location |
| :--- | :--- | :--- |
| `defineAgent` | Configures model, limits, and runtime settings | `agent/agent.ts` [docs/reference/typescript-api.md:35]() |
| `defineTool` | Defines an executable function with schema | `agent/tools/<name>.ts` [docs/reference/typescript-api.md:36]() |
| `defineChannel` | Manages external communication interfaces | `agent/channels/<name>.ts` [docs/reference/typescript-api.md:42]() |
| `defineSkill` | Provides procedures or specialized knowledge | `agent/skills/<name>.ts` [docs/reference/typescript-api.md:44]() |
| `defineSchedule` | Sets up recurring cron-based tasks | `agent/schedules/<name>.ts` [docs/reference/typescript-api.md:48]() |
| `defineHook` | Reacts to lifecycle and stream events | `agent/hooks/<slug>.ts` [docs/reference/typescript-api.md:47]() |
| `defineSandbox` | Configures the isolated execution environment | `agent/sandbox.ts` [docs/reference/typescript-api.md:50]() |
| `defineInstrumentation` | Custom OpenTelemetry spans and metadata | `agent/instrumentation.ts` [docs/reference/typescript-api.md:51]() |

Sources: [docs/reference/typescript-api.md:33-55]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/agent-runtime-diagram.tsx](apps/docs/components/geistdocs/agent-runtime-diagram.tsx)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [docs/concepts/execution-model-and-durability.mdx](docs/concepts/execution-model-and-durability.mdx)
- [docs/concepts/security-model.md](docs/concepts/security-model.md)
- [docs/schedules.mdx](docs/schedules.mdx)
- [docs/tools/human-in-the-loop.md](docs/tools/human-in-the-loop.md)
- [docs/tools/overview.mdx](docs/tools/overview.mdx)
- [docs/tools/workflows.mdx](docs/tools/workflows.mdx)
- [e2e/fixtures/agent-workflow-tools/agent/lib/workflow-agent-probe.ts](e2e/fixtures/agent-workflow-tools/agent/lib/workflow-agent-probe.ts)
- [e2e/fixtures/agent-workflow-tools/agent/tools/background_agent.ts](e2e/fixtures/agent-workflow-tools/agent/tools/background_agent.ts)
- [e2e/fixtures/agent-workflow-tools/agent/tools/blocking_agent.ts](e2e/fixtures/agent-workflow-tools/agent/tools/blocking_agent.ts)
- [e2e/fixtures/agent-workflow-tools/agent/tools/fanout_agents.ts](e2e/fixtures/agent-workflow-tools/agent/tools/fanout_agents.ts)
- [packages/eve/src/execution/activity-cohort.test.ts](packages/eve/src/execution/activity-cohort.test.ts)
- [packages/eve/src/execution/activity-cohort.ts](packages/eve/src/execution/activity-cohort.ts)
- [packages/eve/src/execution/authorization-callback-match.ts](packages/eve/src/execution/authorization-callback-match.ts)
- [packages/eve/src/execution/model-call-batching.ts](packages/eve/src/execution/model-call-batching.ts)
- [packages/eve/src/execution/session-activity-projection.test.ts](packages/eve/src/execution/session-activity-projection.test.ts)
- [packages/eve/src/execution/session-activity-projection.ts](packages/eve/src/execution/session-activity-projection.ts)
- [packages/eve/src/execution/tools/subagent/invoke-agent.test.ts](packages/eve/src/execution/tools/subagent/invoke-agent.test.ts)
- [packages/eve/src/execution/tools/subagent/invoke-agent.ts](packages/eve/src/execution/tools/subagent/invoke-agent.ts)
- [packages/eve/src/execution/tools/workflow/body.test.ts](packages/eve/src/execution/tools/workflow/body.test.ts)
- [packages/eve/src/execution/tools/workflow/body.ts](packages/eve/src/execution/tools/workflow/body.ts)
- [packages/eve/src/harness/authorization.test.ts](packages/eve/src/harness/authorization.test.ts)
- [packages/eve/src/harness/authorization.ts](packages/eve/src/harness/authorization.ts)
- [packages/eve/src/internal/authored-definition/schema-backed.test.ts](packages/eve/src/internal/authored-definition/schema-backed.test.ts)
- [packages/eve/src/internal/authored-definition/schema-backed.ts](packages/eve/src/internal/authored-definition/schema-backed.ts)
- [packages/eve/src/public/channels/slack/activity-progress.test.ts](packages/eve/src/public/channels/slack/activity-progress.test.ts)
- [packages/eve/src/public/tools/index.ts](packages/eve/src/public/tools/index.ts)
- [packages/eve/src/runtime/resolve-tool.ts](packages/eve/src/runtime/resolve-tool.ts)
- [packages/eve/src/tools/workflow-definition.test.ts](packages/eve/src/tools/workflow-definition.test.ts)
- [packages/eve/src/tools/workflow-definition.ts](packages/eve/src/tools/workflow-definition.ts)

</details>



Tools are typed actions that an Eve agent can call, such as querying an API, executing a database lookup, or writing a file. Authored tools run in the app runtime with full access to `process.env`, keeping them separate from the isolated sandbox environment.

Sources: [docs/tools/overview.mdx:7-8]()

---

## 1. The `defineTool` API

The `defineTool` function is the core primitive for authoring tools. It accepts a configuration object containing a model-facing description, an input schema (Zod, Standard Schema, or JSON Schema), an optional output schema, and an execution handler.

```ts
import { defineTool } from "eve/tools";
import { z } from "zod";

export default defineTool({
  description: "Get the current weather for a city.",
  inputSchema: z.object({ city: z.string().min(1) }),
  async execute({ city }, ctx) {
    return { city, condition: "Sunny", temperatureF: 72 };
  },
});
```

### Labeling Tool Activity
Tools can define presentation labels via `label.start(input)`, `label.delta(input, partial)`, and `label.complete(input, output)`. These callbacks project validated inputs and outputs into bounded user-facing activity messages without altering raw model payloads or execution logic.

### Streaming Preliminary Results
An async generator `execute` function can stream preliminary snapshots via `yield` before returning its final result. Eve publishes these intermediate values as `action.partial` stream events for clients and hooks, while only the final value enters model history.

### Background Execution
Setting `execution: "background"` on a tool changes its return contract to a task receipt (`{ status: "working", taskId }`), allowing the parent agent conversation to continue while the background executor completes its work.

Sources: [docs/tools/overview.mdx:13-122](), [packages/eve/src/internal/authored-definition/schema-backed.ts:36-45]()

---

## 2. Tool Execution Context & Data Flow

The `execute` function receives an input payload and a `ToolContext` container supplying session metadata, abort signals, sandbox access, and authentication resolution methods.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM["LanguageModel"]
        TC["ToolCallEvent"]
    end

    subgraph "CodeEntitySpace"
        H["buildToolSet"]
        N["normalizeToolDefinition"]
        EX["ToolExecuteFn"]
        TCX["ToolContext"]
    end

    LLM -->|"invokes tool"| TC
    TC --> H
    H --> N
    N --> EX
    EX -->|"passes input and context"| TCX
    TCX -->|"returns result"| H
    H -->|"ToolResultEvent"| LLM
```

Sources: [packages/eve/src/internal/authored-definition/schema-backed.ts:36-45](), [packages/eve/src/public/tools/index.ts:16-17]()

---

## 3. Tool Authentication & Authorization

Tools requiring external services can invoke `ctx.getToken(provider)` or trigger explicit authorization challenges via `requestAuthorization`. When an authorization challenge is thrown, the harness emits an `authorization.required` event and parks the session until the user completes the external sign-in flow.

```ts
import { requestAuthorization } from "#harness/authorization.js";
```

Sources: [packages/eve/src/harness/authorization.ts:107-111](), [packages/eve/src/public/tools/index.ts:14-15]()

---

## 4. Human-in-the-Loop (HITL) & Approvals

Sensitive or irreversible tools can be gated behind human approval using the `approval` property and helpers exported from `eve/tools/approval`.

| Helper | Behavior |
| :--- | :--- |
| `never()` | Executes without pausing (default when omitted). |
| `once()` | Requires approval only the first time the tool runs in a session. |
| `always()` | Requires approval before every single call. |

Custom approval policies can inspect session context and tool inputs to decide dynamically between `"user-approval"`, `"approved"`, `"denied"`, or `"not-applicable"`. Response policies can further authenticate responders to verify if a particular principal is authorized to approve the request.

Sources: [docs/tools/human-in-the-loop.md:16-101](), [packages/eve/src/internal/authored-definition/schema-backed.ts:142-142]()

---

## 5. Workflow Tools

Static tools defined with `defineWorkflowTool` and starting with the `"use workflow"` directive run as durable Workflow instances. They support durable steps (`"use step"`), long-running waits, subagent delegation via `ctx.agent`, and human prompt interactions via `ctx.ask` without blocking compute resources.

Sources: [docs/tools/workflows.mdx:7-86](), [packages/eve/src/tools/workflow-definition.ts:1-44]()

---

## 6. Dynamic Tools

The `defineDynamic` API allows agents to resolve and mount specialized toolsets dynamically at runtime based on session events such as `session.started`. Dynamic tools are stored durably within session state to support replay across workflow steps.

Sources: [packages/eve/src/public/tools/index.ts:21-30]()

---

## 7. Built-in Tools

Eve provides standard built-in tools for filesystem, execution, and web operations, including `bash`, `read_file`, `write_file`, `glob`, `grep`, `web_fetch`, and provider-managed `web_search`.

Sources: [docs/tools/overview.mdx:57-57](), [packages/eve/src/internal/authored-definition/schema-backed.ts:80-86]()

---

# Page: Channels

# Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/registry/channel/web/app/apple-icon.tsx](apps/docs/registry/channel/web/app/apple-icon.tsx)
- [apps/docs/registry/channel/web/app/icon.svg](apps/docs/registry/channel/web/app/icon.svg)
- [docs/agent-config.md](docs/agent-config.md)
- [docs/channels/chat-sdk.mdx](docs/channels/chat-sdk.mdx)
- [docs/channels/custom.mdx](docs/channels/custom.mdx)
- [docs/channels/eve.mdx](docs/channels/eve.mdx)
- [docs/channels/overview.mdx](docs/channels/overview.mdx)
- [docs/concepts/sessions-runs-and-streaming.md](docs/concepts/sessions-runs-and-streaming.md)
- [docs/guides/frontend/overview.mdx](docs/guides/frontend/overview.mdx)
- [e2e/fixtures/agent-cancellation/agent/agent.ts](e2e/fixtures/agent-cancellation/agent/agent.ts)
- [packages/eve/src/channel/instrumentation.test.ts](packages/eve/src/channel/instrumentation.test.ts)
- [packages/eve/src/channel/instrumentation.ts](packages/eve/src/channel/instrumentation.ts)
- [packages/eve/src/harness/emission-state.ts](packages/eve/src/harness/emission-state.ts)
- [packages/eve/src/internal/agent-name.ts](packages/eve/src/internal/agent-name.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.ts)
- [packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts](packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts)
- [packages/eve/src/internal/nitro/routes/index.test.ts](packages/eve/src/internal/nitro/routes/index.test.ts)
- [packages/eve/src/internal/nitro/routes/index.ts](packages/eve/src/internal/nitro/routes/index.ts)
- [packages/eve/src/internal/vercel/assemble-eve-services.ts](packages/eve/src/internal/vercel/assemble-eve-services.ts)
- [packages/eve/src/internal/vercel/build-multi-agent-landing-page.ts](packages/eve/src/internal/vercel/build-multi-agent-landing-page.ts)
- [packages/eve/src/internal/vercel/vercel-service-name.test.ts](packages/eve/src/internal/vercel/vercel-service-name.test.ts)
- [packages/eve/src/internal/vercel/vercel-service-name.ts](packages/eve/src/internal/vercel/vercel-service-name.ts)
- [packages/eve/src/public/channels/chat-sdk/authorization.ts](packages/eve/src/public/channels/chat-sdk/authorization.ts)
- [packages/eve/src/public/channels/chat-sdk/chatSdkChannel.test.ts](packages/eve/src/public/channels/chat-sdk/chatSdkChannel.test.ts)
- [packages/eve/src/public/channels/chat-sdk/chatSdkChannel.ts](packages/eve/src/public/channels/chat-sdk/chatSdkChannel.ts)
- [packages/eve/src/public/channels/chat-sdk/index.ts](packages/eve/src/public/channels/chat-sdk/index.ts)
- [packages/eve/src/public/channels/chat-sdk/messageToUserContent.ts](packages/eve/src/public/channels/chat-sdk/messageToUserContent.ts)
- [packages/eve/src/public/channels/chat-sdk/notImplemented.ts](packages/eve/src/public/channels/chat-sdk/notImplemented.ts)
- [packages/eve/src/public/channels/eve.test.ts](packages/eve/src/public/channels/eve.test.ts)
- [packages/eve/src/public/channels/eve.ts](packages/eve/src/public/channels/eve.ts)
- [packages/eve/src/public/channels/index.ts](packages/eve/src/public/channels/index.ts)
- [packages/eve/src/public/definitions/channel.ts](packages/eve/src/public/definitions/channel.ts)
- [packages/eve/src/shared/channel-definition.ts](packages/eve/src/shared/channel-definition.ts)

</details>



This page provides an overview of the `defineChannel` API and the channel runtime in Eve. Channels act as edge adapters between external platforms or clients and the agent runtime, normalizing inbound events, managing conversation addresses, and delivering responses. 

For detailed technical guides, see the child pages:
- [Slack Channel](#3.2.1) — The `slackChannel` factory, Block Kit HITL cards, and webhooks.
- [Other Platform Channels](#3.2.2) — GitHub, Linear, Discord, Telegram, Twilio, Teams, and Chat SDK channels.
- [The Default HTTP API (eveChannel) & Client SDK](#3.2.3) — The `/eve/v1/*` routes, session controls, and TypeScript client bindings.

---

## 1. The `defineChannel` API & Runtime

The `defineChannel` function is the core primitive for authoring custom communication interfaces [packages/eve/src/public/definitions/channel.ts:60-67](). Custom channels declare HTTP routes, WebSocket upgrades, and event handlers that map platform payloads into agent turns via `send()` or `receive()` [docs/channels/custom.mdx:6-10]().

When requests arrive at the Nitro runtime, `dispatchChannelRequest` routes them to the appropriate channel handler based on method and path matching [packages/eve/src/internal/nitro/routes/channel-dispatch.ts:53-75]().

**Channel Dispatch and Runtime Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Ext["External Platform Webhook"]
        Client["Browser / SDK Client"]
    end

    subgraph "Code Entity Space"
        Router["dispatchChannelRequest()"]
        DC["defineChannel()"]
        Route["RouteHandlerArgs"]
        Run["Session.send()"]
    end

    Ext -->|POST /webhook| Router
    Client -->|POST /eve/v1/session| Router
    Router -->|Matches Key| DC
    DC -->|Executes| Route
    Route -->|Calls| Run
```
Sources: [packages/eve/src/public/definitions/channel.ts:60-67](), [packages/eve/src/internal/nitro/routes/channel-dispatch.ts:53-75](), [docs/channels/custom.mdx:6-10]()

---

## 2. Slack Channel

The `slackChannel` factory provides first-class integration with Slack, supporting mentions, direct messages, and interactive Block Kit workflows [docs/channels/slack.mdx:7-10](). It manages multi-workspace credentials and implements human-in-the-loop (HITL) tool approvals using interactive card components.

For comprehensive documentation on Slack event defaults, Block Kit components, limits, and progress handling, see [Slack Channel](#3.2.1).

Sources: [docs/channels/slack.mdx:7-10](), [packages/eve/src/public/channels/chat-sdk/chatSdkChannel.ts:35-48]()

---

## 3. Other Platform Channels

Eve provides built-in platform channels and protocol adapters for GitHub, Linear, Discord, Telegram, Twilio, Microsoft Teams, Photon iMessage, Linq, Chat SDK, and Model Context Protocol (MCP) servers [docs/channels/overview.mdx:85-94](). These channels handle webhook verification, inbound payload parsing, and audience classification.

For details on configuration, signature verification, and platform-specific HITL surfaces, see [Other Platform Channels](#3.2.2).

Sources: [docs/channels/overview.mdx:85-94](), [docs/channels/chat-sdk.mdx:2-8]()

---

## 4. The Default HTTP API (`eveChannel`) & Client SDK

The default `eveChannel` exposes the core `/eve/v1/*` HTTP route surface used by the terminal UI, `curl`, and frontend integrations [docs/channels/eve.mdx:6-8](). It handles session creation, follow-ups, cancellation, context clearing, compaction, resetting, and NDJSON streaming [docs/channels/eve.mdx:25-34]().

Frontend applications use the TypeScript client SDK and framework bindings like `useEveAgent()` to manage session state and streaming events [docs/guides/frontend/overview.mdx:6-15](). For route specifications, client methods, and message reducers, see [The Default HTTP API (eveChannel) & Client SDK](#3.2.3).

Sources: [docs/channels/eve.mdx:6-34](), [docs/guides/frontend/overview.mdx:6-15]()

---

# Page: Slack Channel

# Slack Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/channels/slack.mdx](docs/channels/slack.mdx)
- [packages/eve/src/harness/attachment-staging.integration.test.ts](packages/eve/src/harness/attachment-staging.integration.test.ts)
- [packages/eve/src/harness/attachment-staging.ts](packages/eve/src/harness/attachment-staging.ts)
- [packages/eve/src/internal/attachments/errors.ts](packages/eve/src/internal/attachments/errors.ts)
- [packages/eve/src/public/channels/slack/activity.test.ts](packages/eve/src/public/channels/slack/activity.test.ts)
- [packages/eve/src/public/channels/slack/activity.ts](packages/eve/src/public/channels/slack/activity.ts)
- [packages/eve/src/public/channels/slack/api.test.ts](packages/eve/src/public/channels/slack/api.test.ts)
- [packages/eve/src/public/channels/slack/api.ts](packages/eve/src/public/channels/slack/api.ts)
- [packages/eve/src/public/channels/slack/attachments.test.ts](packages/eve/src/public/channels/slack/attachments.test.ts)
- [packages/eve/src/public/channels/slack/attachments.ts](packages/eve/src/public/channels/slack/attachments.ts)
- [packages/eve/src/public/channels/slack/defaults.test.ts](packages/eve/src/public/channels/slack/defaults.test.ts)
- [packages/eve/src/public/channels/slack/defaults.ts](packages/eve/src/public/channels/slack/defaults.ts)
- [packages/eve/src/public/channels/slack/hitl.test.ts](packages/eve/src/public/channels/slack/hitl.test.ts)
- [packages/eve/src/public/channels/slack/hitl.ts](packages/eve/src/public/channels/slack/hitl.ts)
- [packages/eve/src/public/channels/slack/inbound-content.test.ts](packages/eve/src/public/channels/slack/inbound-content.test.ts)
- [packages/eve/src/public/channels/slack/inbound-content.ts](packages/eve/src/public/channels/slack/inbound-content.ts)
- [packages/eve/src/public/channels/slack/inbound.test.ts](packages/eve/src/public/channels/slack/inbound.test.ts)
- [packages/eve/src/public/channels/slack/inbound.ts](packages/eve/src/public/channels/slack/inbound.ts)
- [packages/eve/src/public/channels/slack/index.ts](packages/eve/src/public/channels/slack/index.ts)
- [packages/eve/src/public/channels/slack/interactions.ts](packages/eve/src/public/channels/slack/interactions.ts)
- [packages/eve/src/public/channels/slack/limits.test.ts](packages/eve/src/public/channels/slack/limits.test.ts)
- [packages/eve/src/public/channels/slack/limits.ts](packages/eve/src/public/channels/slack/limits.ts)
- [packages/eve/src/public/channels/slack/model-context.test.ts](packages/eve/src/public/channels/slack/model-context.test.ts)
- [packages/eve/src/public/channels/slack/model-context.ts](packages/eve/src/public/channels/slack/model-context.ts)
- [packages/eve/src/public/channels/slack/private-approval-delivery.ts](packages/eve/src/public/channels/slack/private-approval-delivery.ts)
- [packages/eve/src/public/channels/slack/slackChannel.test.ts](packages/eve/src/public/channels/slack/slackChannel.test.ts)
- [packages/eve/src/public/channels/slack/slackChannel.ts](packages/eve/src/public/channels/slack/slackChannel.ts)
- [packages/eve/src/public/channels/teams/attachments.test.ts](packages/eve/src/public/channels/teams/attachments.test.ts)
- [packages/eve/src/public/channels/teams/attachments.ts](packages/eve/src/public/channels/teams/attachments.ts)

</details>



## Purpose and Scope

This document provides a technical specification for the Slack channel integration in the Eve framework, implemented under `packages/eve/src/public/channels/slack/` [packages/eve/src/public/channels/slack/slackChannel.ts:1-1581](). It covers the `slackChannel` factory [packages/eve/src/public/channels/slack/slackChannel.ts:29-31](), credential resolution strategies (Vercel Connect vs. portable environment variables) [docs/channels/slack.mdx:7-52](), inbound event processing defaults [packages/eve/src/public/channels/slack/defaults.ts:168-188](), Block Kit Human-in-the-Loop (HITL) card rendering and click decoding [packages/eve/src/public/channels/slack/hitl.ts:119-177](), freeform modal routing [packages/eve/src/public/channels/slack/hitl.ts:36-60](), interactivity webhook handling [packages/eve/src/public/channels/slack/interactions.ts:1-699](), file attachments and multi-step upload policies [packages/eve/src/public/channels/slack/api.ts:143-176](), string-length guards [packages/eve/src/public/channels/slack/limits.ts:13-64](), and activity progress status rendering [packages/eve/src/public/channels/slack/activity.ts:1-120]().

---

## 1. The `slackChannel` Factory & Configuration

The `slackChannel` factory builds a compiled channel descriptor that handles HTTP route definitions under `/eve/v1/slack` [docs/channels/slack.mdx:21](), manages token resolution, and binds session operations.

### Credential Resolution
The channel accepts credentials either via Vercel Connect (`connectSlackCredentials`) or through direct bot tokens and signing secrets [docs/channels/slack.mdx:20-52](). Function-form bot tokens receive a `teamId` context parameter to support multi-workspace app installations [packages/eve/src/public/channels/slack/api.ts:41-49]():

```ts
export type SlackBotToken = string | ((context: SlackBotTokenContext) => string | Promise<string>);
```

* `resolveSlackBotToken` materializes the token at call time, falling back to `process.env.SLACK_BOT_TOKEN` [packages/eve/src/public/channels/slack/api.ts:66-74]().
* `verifySlackRequest` validates inbound webhook signatures using `SLACK_SIGNING_SECRET` or the Vercel Connect webhook verifier [docs/channels/slack.mdx:7-34]().

### Context Hierarchies
Handlers receive structured context objects defining the active session boundaries:
* `SlackContext`: Pre-dispatch context providing `thread` (scoped to `SlackThread`) and `slack` (raw identity and API escape hatch) [packages/eve/src/public/channels/slack/slackChannel.ts:110-113]().
* `SlackChannelContext`: Extends `SlackContext` with persisted `state` (`SlackChannelState`) [packages/eve/src/public/channels/slack/slackChannel.ts:119-122]().
* `SlackEventContext`: Extends `SlackChannelContext` with continuation routing capabilities (`ChannelContinuationOps`) [packages/eve/src/public/channels/slack/slackChannel.ts:128-130]().

Sources:
- `docs/channels/slack.mdx:1-111`
- `packages/eve/src/public/channels/slack/slackChannel.ts:25-130`
- `packages/eve/src/public/channels/slack/api.ts:41-74`

---

## 2. Event Defaults & Inbound Processing

When inbound webhooks hit `/eve/v1/slack`, the channel parses message payloads and dispatches them to configured or default event handlers [packages/eve/src/public/channels/slack/slackChannel.ts:40-57]().

### Default Event Handlers
If not explicitly overridden by the author, `defaultOnAppMention` and `defaultOnDirectMessage` execute pre-dispatch side effects:
1. Extract session authentication using `defaultSlackAuth` [packages/eve/src/public/channels/slack/defaults.ts:146-174]().
2. Post an initial typing indicator via `ctx.thread.startTyping("Thinking...")` before workflow execution [packages/eve/src/public/channels/slack/defaults.ts:168-188]().

```ts
export async function defaultOnAppMention(
  ctx: SlackContext,
  message: SlackMessage,
): Promise<SlackMentionResult> {
  await ctx.thread.startTyping("Thinking...");
  return { auth: defaultSlackAuth(message, ctx) };
}
```

### Authentication Mapping
`defaultSlackAuth` projects the Slack actor (`userId`, `userName`, `fullName`, `teamId`, `isBot`) into the session's `SessionAuthContext` via `buildSlackAuthContext` [packages/eve/src/public/channels/slack/defaults.ts:146-162]().

Sources:
- `packages/eve/src/public/channels/slack/defaults.ts:146-188`
- `packages/eve/src/public/channels/slack/slackChannel.ts:40-57`

---

## 3. Block Kit HITL Cards & Freeform Modals

Human-in-the-Loop (HITL) prompts are rendered into Slack Block Kit cards containing interactive button groups, select menus, or freeform text entry triggers [packages/eve/src/public/channels/slack/hitl.ts:1-182]().

```mermaid
graph TD
    InboundClick["Slack Interactivity Webhook"] -->|parseBlockActionsPayload| ParseAction["parseBlockActionsPayload()"]
    ParseAction -->|isHitlAction| CheckHitl{"isHitlAction()"}
    CheckHitl -->|Yes| DecodeId["decodeHitlActionId()"]
    CheckHitl -->|No| UserInteraction["Dispatch to onInteraction()"]
    DecodeId -->|Has requestId| DeriveResp["deriveHitlResponse()"]
    DeriveResp -->|Button or Select| ValidatedInput["ValidatedInputResponse"]
    ValidatedInput -->|Queue Injection| SessionInbox["Session Input Inbox"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `packages/eve/src/public/channels/slack/interactions.ts:81-135()`, `packages/eve/src/public/channels/slack/hitl.ts:119-177()`*

### Action ID Encoding & Decoding
* Framework widgets prefix every action identifier with `HITL_ACTION_PREFIX` (`eve_input:`) [packages/eve/src/public/channels/slack/hitl.ts:33-33]().
* `decodeHitlActionId` extracts the target `requestId`, optional routing tokens (`SlackHitlRoute`), and button-specific stability suffixes (`TOOL_INPUT_PREFIX`, `BUTTON_ACTION_ID_RE`) [packages/eve/src/public/channels/slack/hitl.ts:154-177]().
* `deriveHitlResponse` maps `selected_option.value` or button `action.value` into a `ValidatedInputResponse` [packages/eve/src/public/channels/slack/hitl.ts:119-132]().

### Freeform Modals
* The `"Type your answer"` action triggers a modal open request via `views.open` [packages/eve/src/public/channels/slack/interactions.ts:1-699]().
* Modals carry `HITL_FREEFORM_MODAL_CALLBACK_ID` (`eve_input_freeform_submit`) and collect text inputs inside `HITL_FREEFORM_MODAL_BLOCK_ID` [packages/eve/src/public/channels/slack/hitl.ts:46-59]().

Sources:
- `packages/eve/src/public/channels/slack/hitl.ts:1-182`
- `packages/eve/src/public/channels/slack/interactions.ts:69-70`

---

## 4. Interactivity Webhook Routing & Handlers

Inbound interactivity payloads (`block_actions`, `view_submission`, slash commands, and shortcuts) are routed through `handleInteractionPost` [packages/eve/src/public/channels/slack/interactions.ts:1-699]().

```mermaid
graph TD
    WebhookPost["HTTP POST /eve/v1/slack"] --> Verify["verifySlackRequest()"]
    Verify --> PayloadType{"Payload Type?"}
    PayloadType -->|block_actions| BlockActions["handleBlockActions()"]
    PayloadType -->|view_submission| ViewSub["handleViewSubmission()"]
    PayloadType -->|slash_command| SlashCmd["dispatchSlashCommand()"]
    
    BlockActions --> IsHitl{"isHitlAction()?"}
    IsHitl -->|Yes| ResolveInput["Resolve Input Request"]
    IsHitl -->|No| AuthHook["Invoke onInteraction Hook"]
    
    ViewSub --> ModalRoute{"callback_id === eve_input_freeform_submit?"}
    ModalRoute -->|Yes| ResolveFreeform["Resolve Freeform Input"]
    ModalRoute -->|No| AuthViewHook["Invoke onViewSubmission Hook"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `packages/eve/src/public/channels/slack/slackChannel.ts:69-81()`, `packages/eve/src/public/channels/slack/interactions.ts:1-700()`*

* `parseBlockActionsPayload` normalizes shared and native block action payloads, extracting team IDs, user handles, message blocks, and action definitions [packages/eve/src/public/channels/slack/interactions.ts:81-168]().
* Answered HITL cards are updated in-place via `updateAnsweredHitlCard` and `updateAnsweredFreeformCard` to remove interactive elements after submission [packages/eve/src/public/channels/slack/interactions.ts:34-36]().

Sources:
- `packages/eve/src/public/channels/slack/interactions.ts:1-700`
- `packages/eve/src/public/channels/slack/slackChannel.ts:69-81`

---

## 5. Attachments & Upload Policy

The Slack channel handles inbound file attachments and executes multi-step external file uploads for outbound messages [packages/eve/src/public/channels/slack/api.ts:143-176]().

### Outbound Upload Flow (`uploadFiles`)
When `SlackHandle.uploadFiles` executes with binary attachments, it performs a strict three-step protocol:
1. **Request External URL**: Calls `files.getUploadURLExternal` to allocate a dedicated upload endpoint and file ID [packages/eve/src/public/channels/slack/api.test.ts:50-59]().
2. **Byte Transfer**: POSTs binary payload bytes directly to `upload_url` with `application/octet-stream` encoding [packages/eve/src/public/channels/slack/api.test.ts:60-62]().
3. **Completion**: Calls `files.completeUploadExternal` to attach the uploaded file to the target channel and thread [packages/eve/src/public/channels/slack/api.test.ts:63-71]().

### Upload Policy Merging
Upload limits and policies are resolved using `mergeUploadPolicy`, balancing channel constraints against agent-level configuration [packages/eve/src/public/channels/slack/slackChannel.ts:76-79]().

Sources:
- `packages/eve/src/public/channels/slack/api.ts:143-176`
- `packages/eve/src/public/channels/slack/slackChannel.ts:76-79`
- `packages/eve/src/public/channels/slack/api.test.ts:44-186`

---

## 6. API Limits & String Length Guards

Slack enforces strict size limits across its API surfaces. The channel includes dedicated length guards in `packages/eve/src/public/channels/slack/limits.ts` to truncate overlong strings before crossing the wire [packages/eve/src/public/channels/slack/limits.ts:1-142]().

| Constant Name | Maximum Length | Target API / Slack Surface |
| :--- | :--- | :--- |
| `SLACK_TYPING_STATUS_MAX_LENGTH` | 50 chars | `assistant.threads.setStatus` [packages/eve/src/public/channels/slack/limits.ts:18-18]() |
| `SLACK_BLOCK_KIT_PLAIN_TEXT_MAX_LENGTH` | 75 chars | `plain_text` options in selects/buttons [packages/eve/src/public/channels/slack/limits.ts:24-24]() |
| `SLACK_CARD_BODY_TEXT_MAX_LENGTH` | 200 chars | Card body text elements [packages/eve/src/public/channels/slack/limits.ts:35-35]() |
| `SLACK_MODAL_TITLE_MAX_LENGTH` | 24 chars | `views.open` modal titles [packages/eve/src/public/channels/slack/limits.ts:63-63]() |
| `SLACK_SECTION_TEXT_MAX_LENGTH` | 3,000 chars | Block Kit `section` block text [packages/eve/src/public/channels/slack/limits.ts:30-30]() |
| `SLACK_MARKDOWN_TEXT_MAX_LENGTH` | 12,000 chars | Native `markdown_text` in messages [packages/eve/src/public/channels/slack/limits.ts:52-52]() |
| `SLACK_MESSAGE_TEXT_MAX_LENGTH` | 40,000 chars | Top-level `chat.postMessage` text [packages/eve/src/public/channels/slack/limits.ts:45-45]() |
| `SLACK_MAX_BLOCKS_PER_MESSAGE` | 50 blocks | Maximum blocks per message payload [packages/eve/src/public/channels/slack/limits.ts:58-58]() |

Sources:
- `packages/eve/src/public/channels/slack/limits.ts:1-143`

---

## 7. Activity Progress & Typing Indicators

Activity progress and reasoning states are rendered into Slack assistant threads using specialized renderers [packages/eve/src/public/channels/slack/activity.ts:1-120]().

* `experimental_slackActivityStatus` formats step progress and reasoning tokens into concise status updates [packages/eve/src/public/channels/slack/activity.ts:1-120]().
* Status updates are throttled and sanitized through `truncateTypingStatus` to ensure they remain within the 50-character limit expected by `assistant.threads.setStatus` [packages/eve/src/public/channels/slack/limits.ts:18-74]().

Sources:
- `packages/eve/src/public/channels/slack/activity.ts:1-120`
- `packages/eve/src/public/channels/slack/limits.ts:18-74`

---

# Page: Other Platform Channels

# Other Platform Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/channels/github.mdx](docs/channels/github.mdx)
- [docs/channels/linq.mdx](docs/channels/linq.mdx)
- [docs/channels/mcp.mdx](docs/channels/mcp.mdx)
- [docs/channels/meta.json](docs/channels/meta.json)
- [docs/channels/photon.mdx](docs/channels/photon.mdx)
- [docs/channels/teams.mdx](docs/channels/teams.mdx)
- [docs/channels/telegram.mdx](docs/channels/telegram.mdx)
- [e2e/fixtures/agent-tools-hitl-openai/.vercelignore](e2e/fixtures/agent-tools-hitl-openai/.vercelignore)
- [e2e/fixtures/agent-tools-hitl-openai/agent/instructions.md](e2e/fixtures/agent-tools-hitl-openai/agent/instructions.md)
- [e2e/fixtures/agent-tools-hitl-openai/agent/tools/guarded-echo.ts](e2e/fixtures/agent-tools-hitl-openai/agent/tools/guarded-echo.ts)
- [e2e/fixtures/agent-tools-hitl-openai/evals/hitl/approve-resume.eval.ts](e2e/fixtures/agent-tools-hitl-openai/evals/hitl/approve-resume.eval.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/gate.ts)
- [packages/eve/scripts/vendor-compiled/@modelcontextprotocol/server.mjs](packages/eve/scripts/vendor-compiled/@modelcontextprotocol/server.mjs)
- [packages/eve/scripts/vendor-compiled/@photon-ai/chat-adapter-imessage.mjs](packages/eve/scripts/vendor-compiled/@photon-ai/chat-adapter-imessage.mjs)
- [packages/eve/src/channel/routes.ts](packages/eve/src/channel/routes.ts)
- [packages/eve/src/execution/turn-cancellation.integration.test.ts](packages/eve/src/execution/turn-cancellation.integration.test.ts)
- [packages/eve/src/internal/invocation/mcp-agent-channel.scenario.test.ts](packages/eve/src/internal/invocation/mcp-agent-channel.scenario.test.ts)
- [packages/eve/src/internal/invocation/workflow-execution.test.ts](packages/eve/src/internal/invocation/workflow-execution.test.ts)
- [packages/eve/src/internal/invocation/workflow-execution.ts](packages/eve/src/internal/invocation/workflow-execution.ts)
- [packages/eve/src/internal/mcp/streamable-http-server.test.ts](packages/eve/src/internal/mcp/streamable-http-server.test.ts)
- [packages/eve/src/internal/mcp/streamable-http-server.ts](packages/eve/src/internal/mcp/streamable-http-server.ts)
- [packages/eve/src/internal/nitro/routes/channel-route-context.ts](packages/eve/src/internal/nitro/routes/channel-route-context.ts)
- [packages/eve/src/internal/testing/scenario-apps/github-route-portability.ts](packages/eve/src/internal/testing/scenario-apps/github-route-portability.ts)
- [packages/eve/src/protocol/routes.ts](packages/eve/src/protocol/routes.ts)
- [packages/eve/src/public/channels/chat-sdk/audience.ts](packages/eve/src/public/channels/chat-sdk/audience.ts)
- [packages/eve/src/public/channels/discord/discordChannel.test.ts](packages/eve/src/public/channels/discord/discordChannel.test.ts)
- [packages/eve/src/public/channels/discord/discordChannel.ts](packages/eve/src/public/channels/discord/discordChannel.ts)
- [packages/eve/src/public/channels/github/api.ts](packages/eve/src/public/channels/github/api.ts)
- [packages/eve/src/public/channels/github/auth.ts](packages/eve/src/public/channels/github/auth.ts)
- [packages/eve/src/public/channels/github/defaults.ts](packages/eve/src/public/channels/github/defaults.ts)
- [packages/eve/src/public/channels/github/dispatch.ts](packages/eve/src/public/channels/github/dispatch.ts)
- [packages/eve/src/public/channels/github/githubChannel.test.ts](packages/eve/src/public/channels/github/githubChannel.test.ts)
- [packages/eve/src/public/channels/github/githubChannel.ts](packages/eve/src/public/channels/github/githubChannel.ts)
- [packages/eve/src/public/channels/github/inbound-types.ts](packages/eve/src/public/channels/github/inbound-types.ts)
- [packages/eve/src/public/channels/github/inbound.test.ts](packages/eve/src/public/channels/github/inbound.test.ts)
- [packages/eve/src/public/channels/github/inbound.ts](packages/eve/src/public/channels/github/inbound.ts)
- [packages/eve/src/public/channels/github/index.ts](packages/eve/src/public/channels/github/index.ts)
- [packages/eve/src/public/channels/github/pr-context.test.ts](packages/eve/src/public/channels/github/pr-context.test.ts)
- [packages/eve/src/public/channels/github/pr-context.ts](packages/eve/src/public/channels/github/pr-context.ts)
- [packages/eve/src/public/channels/github/state.ts](packages/eve/src/public/channels/github/state.ts)
- [packages/eve/src/public/channels/linear/api.ts](packages/eve/src/public/channels/linear/api.ts)
- [packages/eve/src/public/channels/linear/defaults.test.ts](packages/eve/src/public/channels/linear/defaults.test.ts)
- [packages/eve/src/public/channels/linear/defaults.ts](packages/eve/src/public/channels/linear/defaults.ts)
- [packages/eve/src/public/channels/linear/hitl.test.ts](packages/eve/src/public/channels/linear/hitl.test.ts)
- [packages/eve/src/public/channels/linear/hitl.ts](packages/eve/src/public/channels/linear/hitl.ts)
- [packages/eve/src/public/channels/linear/inbound.ts](packages/eve/src/public/channels/linear/inbound.ts)
- [packages/eve/src/public/channels/linear/index.ts](packages/eve/src/public/channels/linear/index.ts)
- [packages/eve/src/public/channels/linear/linearChannel.test.ts](packages/eve/src/public/channels/linear/linearChannel.test.ts)
- [packages/eve/src/public/channels/linear/linearChannel.ts](packages/eve/src/public/channels/linear/linearChannel.ts)
- [packages/eve/src/public/channels/linear/verify.test.ts](packages/eve/src/public/channels/linear/verify.test.ts)
- [packages/eve/src/public/channels/linear/verify.ts](packages/eve/src/public/channels/linear/verify.ts)
- [packages/eve/src/public/channels/linq/index.ts](packages/eve/src/public/channels/linq/index.ts)
- [packages/eve/src/public/channels/linq/linqChannel.test.ts](packages/eve/src/public/channels/linq/linqChannel.test.ts)
- [packages/eve/src/public/channels/linq/linqChannel.ts](packages/eve/src/public/channels/linq/linqChannel.ts)
- [packages/eve/src/public/channels/mcp.test.ts](packages/eve/src/public/channels/mcp.test.ts)
- [packages/eve/src/public/channels/mcp.ts](packages/eve/src/public/channels/mcp.ts)
- [packages/eve/src/public/channels/photon/inboundContent.test.ts](packages/eve/src/public/channels/photon/inboundContent.test.ts)
- [packages/eve/src/public/channels/photon/inboundContent.ts](packages/eve/src/public/channels/photon/inboundContent.ts)
- [packages/eve/src/public/channels/photon/index.ts](packages/eve/src/public/channels/photon/index.ts)
- [packages/eve/src/public/channels/photon/photonIMessageChannel.test.ts](packages/eve/src/public/channels/photon/photonIMessageChannel.test.ts)
- [packages/eve/src/public/channels/photon/photonIMessageChannel.ts](packages/eve/src/public/channels/photon/photonIMessageChannel.ts)
- [packages/eve/src/public/channels/teams/api.test.ts](packages/eve/src/public/channels/teams/api.test.ts)
- [packages/eve/src/public/channels/teams/api.ts](packages/eve/src/public/channels/teams/api.ts)
- [packages/eve/src/public/channels/teams/defaults.test.ts](packages/eve/src/public/channels/teams/defaults.test.ts)
- [packages/eve/src/public/channels/teams/defaults.ts](packages/eve/src/public/channels/teams/defaults.ts)
- [packages/eve/src/public/channels/teams/hitl.test.ts](packages/eve/src/public/channels/teams/hitl.test.ts)
- [packages/eve/src/public/channels/teams/hitl.ts](packages/eve/src/public/channels/teams/hitl.ts)
- [packages/eve/src/public/channels/teams/index.ts](packages/eve/src/public/channels/teams/index.ts)
- [packages/eve/src/public/channels/teams/teamsChannel.test.ts](packages/eve/src/public/channels/teams/teamsChannel.test.ts)
- [packages/eve/src/public/channels/teams/teamsChannel.ts](packages/eve/src/public/channels/teams/teamsChannel.ts)
- [packages/eve/src/public/channels/telegram/api.test.ts](packages/eve/src/public/channels/telegram/api.test.ts)
- [packages/eve/src/public/channels/telegram/api.ts](packages/eve/src/public/channels/telegram/api.ts)
- [packages/eve/src/public/channels/telegram/audience.ts](packages/eve/src/public/channels/telegram/audience.ts)
- [packages/eve/src/public/channels/telegram/authorization-callback.ts](packages/eve/src/public/channels/telegram/authorization-callback.ts)
- [packages/eve/src/public/channels/telegram/authorization.ts](packages/eve/src/public/channels/telegram/authorization.ts)
- [packages/eve/src/public/channels/telegram/defaults.ts](packages/eve/src/public/channels/telegram/defaults.ts)
- [packages/eve/src/public/channels/telegram/inbound.ts](packages/eve/src/public/channels/telegram/inbound.ts)
- [packages/eve/src/public/channels/telegram/index.ts](packages/eve/src/public/channels/telegram/index.ts)
- [packages/eve/src/public/channels/telegram/state.ts](packages/eve/src/public/channels/telegram/state.ts)
- [packages/eve/src/public/channels/telegram/telegramChannel.test.ts](packages/eve/src/public/channels/telegram/telegramChannel.test.ts)
- [packages/eve/src/public/channels/telegram/telegramChannel.ts](packages/eve/src/public/channels/telegram/telegramChannel.ts)
- [packages/eve/src/public/channels/twilio/twilioChannel.test.ts](packages/eve/src/public/channels/twilio/twilioChannel.test.ts)
- [packages/eve/src/public/channels/twilio/twilioChannel.ts](packages/eve/src/public/channels/twilio/twilioChannel.ts)
- [packages/eve/src/shared/guards.test.ts](packages/eve/src/shared/guards.test.ts)
- [packages/eve/src/shared/guards.ts](packages/eve/src/shared/guards.ts)
- [packages/eve/test/eve-run-stream-channel.test.ts](packages/eve/test/eve-run-stream-channel.test.ts)
- [packages/eve/test/scenarios/cross-channel-receive.scenario.test.ts](packages/eve/test/scenarios/cross-channel-receive.scenario.test.ts)

</details>



## Purpose and Scope

This wiki page covers the technical implementation, data flow, webhook verification, inbound parsing, Human-in-the-Loop (HITL) surfaces, and audience classification for Eve's platform channels beyond Slack: GitHub, Linear, Discord, Telegram, Twilio, Teams, Photon iMessage, Linq, Chat SDK, and the Model Context Protocol (MCP) channel. 

Each platform channel maps native protocol webhooks or API events into Eve's unified session/turn execution model (`[packages/eve/src/public/channels/github/githubChannel.ts:1-170]()`, `[packages/eve/src/public/channels/linear/linearChannel.ts:1-125]()`, `[packages/eve/src/public/channels/mcp.ts:44-86]`).

---

## 1. GitHub Channel (`githubChannel`)

The GitHub channel enables agents to operate directly within pull requests, issues, and commit comments. 

### Webhook Verification & Inbound Parsing
The channel registers a `POST` route (`[packages/eve/src/public/channels/github/constants.js]()`) that intercepts GitHub App delivery webhooks. Inbound payloads are verified using HMAC-SHA256 signatures (`verifyGitHubRequest`, `[packages/eve/src/public/channels/github/verify.js]()`) or via Vercel Connect OIDC assertions.

Inbound events are normalized via `parseGitHubWebhookEvent` (`[packages/eve/src/public/channels/github/inbound.js]()`), routing comments, issues, pull requests, and CI runs (`[packages/eve/src/public/channels/github/dispatch.ts:54-185]()`).

### HITL & Audience Classification
When user confirmation is requested (`input.requested`), the channel renders prompt comments directly into the PR or issue thread. Audience classification maps repository visibility or PR context to execution scopes.

```mermaid
graph TD
  GH["GitHubWebhook"] --> VR["verifyGitHubRequest"]
  VR --> PARSE["parseGitHubWebhookEvent"]
  PARSE --> DISPATCH["dispatchIssueComment / dispatchPullRequest"]
  DISPATCH --> RUN["WorkflowAgentInvocationExecution"]
  
  classDef default stroke:#000,fill:none;
```
*Diagram 1: GitHub Webhook Flow to Code Entities*

**Sources:**
- `[packages/eve/src/public/channels/github/githubChannel.ts:1-170]()`
- `[packages/eve/src/public/channels/github/dispatch.ts:54-185]()`
- `[packages/eve/src/public/channels/github/githubChannel.test.ts:102-141]()`

---

## 2. Linear Channel (`linearChannel`)

The Linear channel binds agent sessions directly to Linear issues and agent activity logs.

### Implementation & Data Flow
Authored via `linearChannel({ credentials, onAgentSession })` (`[packages/eve/src/public/channels/linear/linearChannel.ts:140-165]()`), the channel validates webhook delivery signatures (`verifyLinearRequest`, `[packages/eve/src/public/channels/linear/verify.js]()`) and checks timestamp skews to prevent replay attacks (`[packages/eve/src/public/channels/linear/linearChannel.test.ts:194-198]()`).

The `LinearChannelState` maintains session IDs, issue identifiers, and organization metadata (`[packages/eve/src/public/channels/linear/linearChannel.ts:46-62]`). Ephemeral progress messages handle tool calls using activity feeds (`[packages/eve/src/public/channels/linear/api.js]()`).

**Sources:**
- `[packages/eve/src/public/channels/linear/linearChannel.ts:1-165]()`
- `[packages/eve/src/public/channels/linear/linearChannel.test.ts:74-114]()`

---

## 3. Telegram and Discord Channels

### Telegram Channel (`telegramChannel`)
Telegram webhooks are verified via `verifyTelegramRequest` (`[packages/eve/src/public/channels/telegram/verify.js]()`) matching the `X-Telegram-Bot-Api-Secret-Token` header (`[packages/eve/src/public/channels/telegram/telegramChannel.test.ts:63-72]()`). 

Inbound updates are parsed with `parseTelegramUpdate` (`[packages/eve/src/public/channels/telegram/inbound.js]()`). Telegram group chats and private conversations map to distinct audience strings (`private`, `unknown`) (`[packages/eve/src/public/channels/telegram/telegramChannel.test.ts:148-166]`). Inline buttons manage HITL responses (`resolveTelegramInputResponses`, `[packages/eve/src/public/channels/telegram/hitl.js]()`).

### Discord Channel (`discordChannel`)
Discord integrations use Ed25519 signature verification (`[packages/eve/src/public/channels/discord/discordChannel.ts]()`) for gateway and interaction endpoints, mapping slash commands and message components into Eve turns.

**Sources:**
- `[packages/eve/src/public/channels/telegram/telegramChannel.ts:83-135]()`
- `[packages/eve/src/public/channels/telegram/telegramChannel.test.ts:63-166]()`
- `[packages/eve/src/public/channels/discord/discordChannel.ts]()`

---

## 4. Microsoft Teams Channel (`teamsChannel`)

The Teams channel integrates with the Bot Framework connector protocol.

### Webhook Verification & Adaptive Cards
Bot Framework requests are authenticated via `verifyTeamsRequest` (`[packages/eve/src/public/channels/teams/verify.js]()`) or custom verification functions. Conversations are mapped across personal scopes, group chats, and channel threads (`[packages/eve/src/public/channels/teams/teamsChannel.test.ts:125-144]`).

HITL surfaces render Adaptive Cards for tool approvals (`readTeamsToolApprovalPrompt`, `[packages/eve/src/public/channels/teams/hitl.js]()`), posting back user selections to resume parked sessions.

**Sources:**
- `[packages/eve/src/public/channels/teams/teamsChannel.ts:71-116]()`
- `[packages/eve/src/public/channels/teams/teamsChannel.test.ts:116-144]()`

---

## 5. Model Context Protocol (MCP) Channel (`mcpChannel`)

The MCP channel exposes an Eve agent as a stateless Streamable HTTP Model Context Protocol server, letting clients (such as Claude Code) delegate durable work.

### Channel Configuration & Tools
`mcpChannel()` registers `GET`, `POST`, and `DELETE` routes (`[packages/eve/src/public/channels/mcp.ts:68-81]`). It publishes four tools for remote agent management:
1. `agent_start`
2. `agent_get`
3. `agent_update`
4. `agent_cancel`

```mermaid
graph TD
  Client["MCPClient"] -->|HTTP GET/POST| MCP["mcpChannel"]
  MCP --> AUTH["authenticateMcpRequest"]
  AUTH --> EXEC["WorkflowAgentInvocationExecution"]
  EXEC --> Engine["Durable Workflow Engine"]

  classDef default stroke:#000,fill:none;
```
*Diagram 2: MCP Channel Request Lifecycle to Code Entities*

### OAuth Protected Resources & Bearer Authentication
Authentication is strictly enforced (`[packages/eve/src/public/channels/mcp.ts:63-65]()`). By wrapping verifiers with `oauthResource()`, the channel provides RFC 9728 protected-resource metadata discovery (`[packages/eve/src/public/channels/mcp.ts:88-140]()`) and issues `WWW-Authenticate` Bearer challenges with required scopes.

**Sources:**
- `[packages/eve/src/public/channels/mcp.ts:44-86]()`
- `[docs/channels/mcp.mdx:1-105]()`

---

## Platform Channels Summary Matrix

| Channel | Default Route | Verification Strategy | Primary HITL Surface |
| :--- | :--- | :--- | :--- |
| **GitHub** | `/eve/v1/github` | HMAC-SHA256 / Connect OIDC | Pull Request / Issue Comments |
| **Linear** | `/eve/v1/linear` | HMAC-SHA256 signature & timestamp skew | Agent Session Activities |
| **Telegram** | `/eve/v1/telegram` | Secret Token Header | Inline Keyboards / Callbacks |
| **Teams** | `/eve/v1/teams` | Bot Framework JWT / Custom | Adaptive Cards |
| **MCP** | `/eve/v1/mcp` | Bearer Token / OIDC / OAuth Resource | Protocol Tool Calls |

**Sources:**
- `[packages/eve/src/public/channels/github/githubChannel.ts:1-55]()`
- `[packages/eve/src/public/channels/linear/linearChannel.ts:16-36]()`
- `[packages/eve/src/public/channels/telegram/telegramChannel.ts:70-74]()`
- `[packages/eve/src/public/channels/teams/teamsChannel.ts:60-64]()`
- `[packages/eve/src/public/channels/mcp.ts:44-86]()`

---

# Page: The Default HTTP API (eveChannel) & Client SDK

# The Default HTTP API (eveChannel) & Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-config.md](docs/agent-config.md)
- [docs/channels/custom.mdx](docs/channels/custom.mdx)
- [docs/channels/eve.mdx](docs/channels/eve.mdx)
- [docs/concepts/sessions-runs-and-streaming.md](docs/concepts/sessions-runs-and-streaming.md)
- [docs/guides/client/continuations.mdx](docs/guides/client/continuations.mdx)
- [docs/guides/client/output-schema.mdx](docs/guides/client/output-schema.mdx)
- [docs/guides/client/overview.mdx](docs/guides/client/overview.mdx)
- [docs/guides/client/streaming.mdx](docs/guides/client/streaming.mdx)
- [docs/guides/frontend/overview.mdx](docs/guides/frontend/overview.mdx)
- [packages/eve/src/cli/dev/tui/remote-connection-probe.ts](packages/eve/src/cli/dev/tui/remote-connection-probe.ts)
- [packages/eve/src/cli/dev/tui/remote-connection.test.ts](packages/eve/src/cli/dev/tui/remote-connection.test.ts)
- [packages/eve/src/cli/dev/tui/target.ts](packages/eve/src/cli/dev/tui/target.ts)
- [packages/eve/src/client/agent-info-schema.ts](packages/eve/src/client/agent-info-schema.ts)
- [packages/eve/src/client/client-error.test.ts](packages/eve/src/client/client-error.test.ts)
- [packages/eve/src/client/client-error.ts](packages/eve/src/client/client-error.ts)
- [packages/eve/src/client/client.test.ts](packages/eve/src/client/client.test.ts)
- [packages/eve/src/client/client.ts](packages/eve/src/client/client.ts)
- [packages/eve/src/client/index.ts](packages/eve/src/client/index.ts)
- [packages/eve/src/client/message-action-parts.ts](packages/eve/src/client/message-action-parts.ts)
- [packages/eve/src/client/message-reducer-types.ts](packages/eve/src/client/message-reducer-types.ts)
- [packages/eve/src/client/message-reducer.test.ts](packages/eve/src/client/message-reducer.test.ts)
- [packages/eve/src/client/message-reducer.ts](packages/eve/src/client/message-reducer.ts)
- [packages/eve/src/client/ndjson.ts](packages/eve/src/client/ndjson.ts)
- [packages/eve/src/client/open-stream.test.ts](packages/eve/src/client/open-stream.test.ts)
- [packages/eve/src/client/open-stream.ts](packages/eve/src/client/open-stream.ts)
- [packages/eve/src/client/session.test.ts](packages/eve/src/client/session.test.ts)
- [packages/eve/src/client/session.ts](packages/eve/src/client/session.ts)
- [packages/eve/src/client/types.ts](packages/eve/src/client/types.ts)
- [packages/eve/src/compiler/normalize-memory.ts](packages/eve/src/compiler/normalize-memory.ts)
- [packages/eve/src/context/memory-tools.ts](packages/eve/src/context/memory-tools.ts)
- [packages/eve/src/eve-channel/index.ts](packages/eve/src/eve-channel/index.ts)
- [packages/eve/src/eve-channel/request.stream.test.ts](packages/eve/src/eve-channel/request.stream.test.ts)
- [packages/eve/src/eve-channel/request.ts](packages/eve/src/eve-channel/request.ts)
- [packages/eve/src/harness/emission-state.ts](packages/eve/src/harness/emission-state.ts)
- [packages/eve/src/internal/authored-definition/memory.ts](packages/eve/src/internal/authored-definition/memory.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.ts)
- [packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts](packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts)
- [packages/eve/src/protocol/message.test.ts](packages/eve/src/protocol/message.test.ts)
- [packages/eve/src/protocol/message.ts](packages/eve/src/protocol/message.ts)
- [packages/eve/src/public/channels/eve.test.ts](packages/eve/src/public/channels/eve.test.ts)
- [packages/eve/src/public/channels/eve.ts](packages/eve/src/public/channels/eve.ts)
- [packages/eve/src/public/memory/index.test.ts](packages/eve/src/public/memory/index.test.ts)
- [packages/eve/src/public/memory/index.ts](packages/eve/src/public/memory/index.ts)
- [packages/eve/src/react/use-eve-agent.test.ts](packages/eve/src/react/use-eve-agent.test.ts)
- [packages/eve/src/runtime/resolve-memory.ts](packages/eve/src/runtime/resolve-memory.ts)
- [packages/eve/src/services/dev-client/client-options.test.ts](packages/eve/src/services/dev-client/client-options.test.ts)
- [packages/eve/src/services/dev-client/client-options.ts](packages/eve/src/services/dev-client/client-options.ts)
- [packages/eve/src/services/dev-client/vercel-auth-error.test.ts](packages/eve/src/services/dev-client/vercel-auth-error.test.ts)
- [packages/eve/src/services/dev-client/vercel-auth-error.ts](packages/eve/src/services/dev-client/vercel-auth-error.ts)
- [packages/eve/src/setup/verified-remote-client.test.ts](packages/eve/src/setup/verified-remote-client.test.ts)
- [packages/eve/src/setup/verified-remote-client.ts](packages/eve/src/setup/verified-remote-client.ts)
- [research/first-class-memory.md](research/first-class-memory.md)
- [research/leased-session-stream-responses.md](research/leased-session-stream-responses.md)

</details>



The purpose of this page is to document the framework's default HTTP API surface (`eveChannel`), the underlying `/eve/v1/*` routes, durable session management operations, the NDJSON streaming protocol, the TypeScript client SDK (`ClientSession`, `open-stream`), and frontend bindings via `useEveAgent`.

Sources: [docs/channels/eve.mdx:1-10](), [docs/concepts/sessions-runs-and-streaming.md:1-7]()

---

## 1. The `/eve/v1/*` Route Surface

Every running Eve application exposes a standard HTTP API route surface. When `agent/channels/eve.ts` is omitted, the framework automatically supplies the default `eveChannel()` implementation [docs/channels/eve.mdx:6-10]().

The route surface comprises health checks, agent inspection, session initialization, follow-ups, and session control actions:

| Route Path | Method | Purpose |
| :--- | :--- | :--- |
| `/eve/v1/health` | `GET` | Verifies whether the application service is reachable and ready [docs/channels/eve.mdx:25-37]() |
| `/eve/v1/info` | `GET` | Inspects agent manifest and configuration metadata [docs/channels/eve.mdx:26-37]() |
| `/eve/v1/session` | `POST` | Creates a durable session and submits the initial turn [docs/channels/eve.mdx:27-41]() |
| `/eve/v1/session/:sessionId` | `POST` | Submits a follow-up message or resolves pending HITL inputs [docs/channels/eve.mdx:28-79]() |
| `/eve/v1/session/:sessionId/cancel` | `POST` | Requests cooperative cancellation of the active turn and/or background tasks [docs/channels/eve.mdx:29-96]() |
| `/eve/v1/session/:sessionId/clear` | `POST` | Removes model-message history while keeping durable metadata [docs/channels/eve.mdx:30-102]() |
| `/eve/v1/session/:sessionId/compact` | `POST` | Triggers context-window compaction and summarization [docs/channels/eve.mdx:31-106]() |
| `/eve/v1/session/:sessionId/reset` | `POST` | Terminally retires the session ID [docs/channels/eve.mdx:32-108]() |
| `/eve/v1/session/:sessionId/stream` | `GET` | Streams event updates as newline-delimited JSON (NDJSON) [docs/channels/eve.mdx:33-92]() |

Sources: [docs/channels/eve.mdx:21-34](), [packages/eve/src/protocol/message.ts:24-30]()

---

## 2. Session Lifecycle & Durable Operations

Sessions are identified by a durable `sessionId` returned by Workflow upon creation. The API enforces strict ID-addressed operations [docs/concepts/sessions-runs-and-streaming.md:10-18]().

### Diagram: Session Lifecycle Request Routing
```mermaid
graph TD
    Client["ClientSDK"] -->| "POST /eve/v1/session" | CreateRoute["eveChannel Create Route"]
    CreateRoute -->| "Workflow.createRun" | WorkflowEngine["Durable Workflow Engine"]
    WorkflowEngine -->| "Returns wrun_ID" | Client
    Client -->| "POST /eve/v1/session/:sessionId" | FollowUpRoute["eveChannel Continue Route"]
    FollowUpRoute -->| "ClientSession.send()" | Harness["Agent Harness"]
    Client -->| "GET /eve/v1/session/:sessionId/stream" | StreamRoute["NDJSON Streamer"]
```
Sources: [docs/concepts/sessions-runs-and-streaming.md:34-52](), [packages/eve/src/client/session.ts:56-141]()

Session states and controls such as `cancel`, `clear`, `compact`, and `reset` map directly to internal session handle methods [packages/eve/src/client/session.ts:143-176](). Follow-up payloads support either text messages or `inputResponses` to resolve pending human-in-the-loop (HITL) requests [docs/channels/eve.mdx:72-79](), [packages/eve/src/protocol/message.ts:158-170]().

Sources: [docs/channels/eve.mdx:39-88](), [packages/eve/src/client/session.ts:95-176]()

---

## 3. NDJSON Streaming & Resumption

The event stream endpoint (`GET /eve/v1/session/:sessionId/stream`) emits newline-delimited JSON (NDJSON) [docs/concepts/sessions-runs-and-streaming.md:53-86](). 

### Stream Headers and Versioning
The stream specifies `application/x-ndjson; charset=utf-8` [packages/eve/src/protocol/message.ts:28]() and includes version and tail index markers:
- `x-eve-stream-version`: Validates stream protocol version compatibility (e.g., `"25"`) [packages/eve/src/protocol/message.ts:27-30](), [docs/guides/client/streaming.mdx:98-99]().
- `x-eve-stream-tail-index`: Reports the absolute durable tail index [packages/eve/src/protocol/message.ts:26](), [packages/client/session.test.ts:95]().

### Diagram: Stream Reconnection Flow
```mermaid
graph TD
    Start["followStreamIterable()"] --> Open["openStreamBody()"]
    Open --> Read["readNdjsonStream()"]
    Read -->| "Stream Disconnect / Idle Timeout" | CheckRetry{"retryableErrorStatuses?"}
    CheckRetry -->| "Yes" | Backoff["Exponential Backoff Delay"]
    Backoff --> Open
    CheckRetry -->| "No" | Throw["Throw ClientError"]
```
Sources: [packages/eve/src/client/open-stream.ts:119-190](), [docs/guides/client/streaming.mdx:2-4]()

Sources: [docs/concepts/sessions-runs-and-streaming.md:53-86](), [packages/eve/src/client/open-stream.ts:119-190]()

---

## 4. TypeScript Client SDK

The TypeScript client provides structured APIs for interacting with sessions without managing raw HTTP requests manually.

### Core Client Classes
- `Client`: Initializes connection options, host configuration, and header resolution policies.
- `ClientSession`: Fixed ID-addressable session handle wrapping `send()`, `respond()`, `cancel()`, `clear()`, `compact()`, `reset()`, and `stream()` [packages/eve/src/client/session.ts:45-186]().
- `MessageResponse`: Represents an in-flight or completed turn response, exposing `.result()` aggregation and async iteration over live events [docs/guides/client/streaming.mdx:6-20]().
- `ClientError`: Structured error carrying HTTP status codes, error codes (e.g., `session_not_active`), and response bodies [docs/channels/eve.mdx:85-88](), [packages/eve/src/client/client-error.ts:1-30]().

Sources: [packages/eve/src/client/session.ts:45-186](), [docs/guides/client/streaming.mdx:6-52]()

---

## 5. Message Reducer & State Projection

The client SDK includes a message reducer that translates low-level delta events (`message.appended`, `reasoning.appended`, `action.input.appended`) into coherent, render-ready `EveMessage[]` structures [docs/guides/frontend/overview.mdx:71-88](), [packages/eve/src/client/message-reducer.ts:1-50]().

Incremental text deltas are accumulated automatically, while completed events (`message.completed`, `actions.requested`, `action.result`) finalize structural blocks [docs/guides/client/streaming.mdx:82-84]().

Sources: [docs/guides/client/streaming.mdx:82-97](), [packages/eve/src/client/message-reducer.ts:1-50]()

---

## 6. Frontend Bindings (`useEveAgent`)

Framework bindings like `useEveAgent()` (available in `eve/react`, Vue, and Svelte packages) expose state management, streaming, and composer status to UI components [docs/guides/frontend/overview.mdx:6-16]().

### Returned UI State
| Field | Type / Description |
| :--- | :--- |
| `data` | Projected UI state containing `messages` [docs/guides/frontend/overview.mdx:73-75]() |
| `status` | `"ready"`, `"resuming"`, `"submitted"`, `"streaming"`, or `"error"` [docs/guides/frontend/overview.mdx:76]() |
| `error` | Last thrown `Error`, if any [docs/guides/frontend/overview.mdx:77]() |
| `events` | Raw stream event log for the active session [docs/guides/frontend/overview.mdx:78]() |
| `session` | Serializable fixed session cursor (`sessionId`, `streamIndex`) [docs/guides/frontend/overview.mdx:79]() |
| `send` | Function to send text or multi-part message payloads [docs/guides/frontend/overview.mdx:80]() |
| `respond` | Function to answer pending HITL requests [docs/guides/frontend/overview.mdx:81]() |

Sources: [docs/guides/frontend/overview.mdx:71-85]()

---

# Page: Skills, Instructions & Hooks

# Skills, Instructions & Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/dynamic-capabilities.md](docs/guides/dynamic-capabilities.md)
- [docs/skills.mdx](docs/skills.mdx)
- [e2e/fixtures/agent-tools/agent/agent.ts](e2e/fixtures/agent-tools/agent/agent.ts)
- [e2e/fixtures/agent-tools/agent/tools/dynamic-callback-identity.ts](e2e/fixtures/agent-tools/agent/tools/dynamic-callback-identity.ts)
- [e2e/fixtures/agent-tools/evals/dynamic-tools/callback-identity.eval.ts](e2e/fixtures/agent-tools/evals/dynamic-tools/callback-identity.eval.ts)
- [packages/eve/src/cli/dev/tui/tool-presentation.test.ts](packages/eve/src/cli/dev/tui/tool-presentation.test.ts)
- [packages/eve/src/cli/dev/tui/tool-presentation.ts](packages/eve/src/cli/dev/tui/tool-presentation.ts)
- [packages/eve/src/context/build-dynamic-tools.ts](packages/eve/src/context/build-dynamic-tools.ts)
- [packages/eve/src/context/dynamic-tool-lifecycle.test.ts](packages/eve/src/context/dynamic-tool-lifecycle.test.ts)
- [packages/eve/src/context/dynamic-tool-lifecycle.ts](packages/eve/src/context/dynamic-tool-lifecycle.ts)
- [packages/eve/src/context/dynamic-tool-metadata.ts](packages/eve/src/context/dynamic-tool-metadata.ts)
- [packages/eve/src/context/memory-tools.test.ts](packages/eve/src/context/memory-tools.test.ts)
- [packages/eve/src/discover/filesystem.test.ts](packages/eve/src/discover/filesystem.test.ts)
- [packages/eve/src/discover/filesystem.ts](packages/eve/src/discover/filesystem.ts)
- [packages/eve/src/discover/skills.integration.test.ts](packages/eve/src/discover/skills.integration.test.ts)
- [packages/eve/src/discover/skills.ts](packages/eve/src/discover/skills.ts)
- [packages/eve/src/evals/loaders/yaml.ts](packages/eve/src/evals/loaders/yaml.ts)
- [packages/eve/src/execution/skills/instructions.test.ts](packages/eve/src/execution/skills/instructions.test.ts)
- [packages/eve/src/execution/tasks/parent/dispatch.test.ts](packages/eve/src/execution/tasks/parent/dispatch.test.ts)
- [packages/eve/src/execution/tasks/parent/dispatch.ts](packages/eve/src/execution/tasks/parent/dispatch.ts)
- [packages/eve/src/harness/advertised-tools.test.ts](packages/eve/src/harness/advertised-tools.test.ts)
- [packages/eve/src/harness/advertised-tools.ts](packages/eve/src/harness/advertised-tools.ts)
- [packages/eve/src/harness/tool-loop-generate-approval-resume.integration.test.ts](packages/eve/src/harness/tool-loop-generate-approval-resume.integration.test.ts)
- [packages/eve/src/internal/helpers/gray-matter.test.ts](packages/eve/src/internal/helpers/gray-matter.test.ts)
- [packages/eve/src/internal/helpers/gray-matter.ts](packages/eve/src/internal/helpers/gray-matter.ts)
- [packages/eve/src/internal/helpers/markdown.test.ts](packages/eve/src/internal/helpers/markdown.test.ts)
- [packages/eve/src/internal/helpers/markdown.ts](packages/eve/src/internal/helpers/markdown.ts)
- [packages/eve/src/internal/testing/task-cancel-notification-workflow.ts](packages/eve/src/internal/testing/task-cancel-notification-workflow.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-capability-transform-plugin.ts](packages/eve/src/internal/workflow-bundle/dynamic-capability-transform-plugin.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-tool-ast-references.ts](packages/eve/src/internal/workflow-bundle/dynamic-tool-ast-references.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.test.ts](packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.test.ts)
- [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts](packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts)
- [packages/eve/src/runtime/connections/openapi-spec.test.ts](packages/eve/src/runtime/connections/openapi-spec.test.ts)
- [packages/eve/src/runtime/connections/openapi-spec.ts](packages/eve/src/runtime/connections/openapi-spec.ts)
- [packages/eve/src/runtime/prompt/compose.test.ts](packages/eve/src/runtime/prompt/compose.test.ts)
- [packages/eve/src/runtime/prompt/compose.ts](packages/eve/src/runtime/prompt/compose.ts)
- [packages/eve/src/tasks/json.test.ts](packages/eve/src/tasks/json.test.ts)
- [packages/eve/src/tasks/json.ts](packages/eve/src/tasks/json.ts)
- [packages/eve/src/tasks/task-id.ts](packages/eve/src/tasks/task-id.ts)
- [packages/eve/src/tasks/transitions.test.ts](packages/eve/src/tasks/transitions.test.ts)
- [packages/eve/src/tasks/transitions.ts](packages/eve/src/tasks/transitions.ts)
- [packages/eve/src/tasks/types.ts](packages/eve/src/tasks/types.ts)
- [packages/eve/src/tools/durable-callbacks.ts](packages/eve/src/tools/durable-callbacks.ts)
- [packages/eve/src/tools/framework/agent-contract.ts](packages/eve/src/tools/framework/agent-contract.ts)
- [packages/eve/test/runtime-subagent-registry.test.ts](packages/eve/test/runtime-subagent-registry.test.ts)
- [packages/eve/test/scenarios/app-runtime-dependencies.scenario.test.ts](packages/eve/test/scenarios/app-runtime-dependencies.scenario.test.ts)
- [research/subagents-as-tasks-implementation.md](research/subagents-as-tasks-implementation.md)
- [research/tools-as-tasks.md](research/tools-as-tasks.md)

</details>



This page documents the technical details of defining skills, instructions, and hooks in Eve agents. It covers Markdown and TypeScript skill authoring (`defineSkill`), the distinction between static and dynamic instructions, prompt composition, and the lifecycle/stream-event hooks for observing and reacting to agent runtime events.

---

## Instructions

Instructions form the "always-on" system prompts that define an agent's persona, goals, constraints, and general context. They are foundational for the prompt that the LLM consumes each turn.

### Static Instructions
- Typically authored as `agent/instructions.md` file(s).
- Eve compiles these Markdown instructions into a `CompiledInstructionsDefinition`.
- These serve as baseline system prompts injected into every model call for the session.
- Compilation normalizes instructions and maintains their structure for efficient reuse [packages/eve/src/internal/helpers/markdown.ts:76-81](), [packages/eve/src/execution/session.ts:163-170]().

### Dynamic Instructions
- Use the `defineDynamic` API to author instructions that resolve at runtime based on session events (`session.started`, `turn.started`, or `step.started`).
- Dynamic instruction resolvers can inspect the session state, environment, or caller context to produce tailored content.
- If a dynamic resolver returns `null`, Eve falls back to the next available source of instructions.
- This dynamic resolving happens concurrently among all registered dynamic instruction resolvers [docs/guides/dynamic-capabilities.md:1-60]().

### Prompt Composition
- The prompt assembler `createSessionSystemPrompt` merges instruction blocks and available skills into a single system prompt string at runtime.
- Instructions and appended skills are joined by double newlines (`\n\n`), forming the effective system context for the model [packages/eve/src/execution/session.ts:163-170]().

### Instruction Resolution Flow Diagram
```mermaid
graph TD
    subgraph "Filesystem Space"
        INST_MD["agent/instructions.md"]
        INST_TS["agent/instructions.ts"]
    end

    subgraph "Code Entity Space"
        LOWER_INST["lowerInstructionsMarkdown()"]
        DEF_DYN["defineDynamic()"]
    end

    subgraph "Runtime (Execution)"
        PROMPT_BUILDER["createSessionSystemPrompt()"]
        SYSTEM_MSG["HarnessSession.agent.system"]
    end

    INST_MD --> LOWER_INST
    INST_TS --> DEF_DYN
    LOWER_INST --> PROMPT_BUILDER
    DEF_DYN --> PROMPT_BUILDER
    PROMPT_BUILDER --> SYSTEM_MSG
```

**Sources:**  
[packages/eve/src/execution/session.ts:163-170](), [packages/eve/src/internal/helpers/markdown.ts:76-81](), [docs/guides/dynamic-capabilities.md:1-60]()

---

## Skills

Skills enhance an agent with domain-specific knowledge or capabilities, accessible via the `load_skill` tool.

### Skill Authoring Models
- **Markdown Skills:**  
  - Authored as `.md` files under `agent/skills/`.  
  - Flat markdown skills derive their description from the first non-empty line [packages/eve/src/internal/helpers/markdown.ts:140-174]().  
- **TypeScript Skills (via `defineSkill`):**  
  - Allows programmatic skill definition with embedded metadata and multiple files.  
  - Specifies a `files` map that the Eve sandbox materializes during runtime [packages/eve/src/public/definitions/skill.ts:9](), [docs/skills.mdx:45-58]().

### Skill Resolution and Sandbox Paths
- Static skills reside on disk under `$HOME/.agents/skills/`.
- The Eve runtime sandbox exposes skills under `/workspace/skills/` as a fallback.
- The utility `resolveSandboxSkillRoot` probes the sandbox filesystem to resolve skill root paths correctly, ensuring tools have access to skill sibling files [packages/eve/src/shared/skill-paths.ts:5-41]().

### Dynamic Skills
- Supported by `defineDynamic`, dynamic skills are resolved at runtime based on session state, tenant, or caller principal.  
- Instead of direct filesystem skills, dynamic resolvers produce "skill packages" loaded into the sandbox dynamically [docs/skills.mdx:88-91](), [docs/guides/dynamic-capabilities.md:6-70]().

### Static vs Dynamic Skills Comparison

| Feature              | Static Skill              | Dynamic Skill                      |
|----------------------|--------------------------|----------------------------------|
| **Source**           | Filesystem (`agent/skills/`)    | Runtime resolver with `defineDynamic` |
| **Storage**          | Compiled Artifacts        | Sandbox filesystem                |
| **Naming**           | Derived from file slug    | Bare map key or slug             |
| **Access**           | Via `load_skill` tool     | Via `load_skill` tool            |

### Skills Resolution Diagram (Natural to Code Entity Bridge)

```mermaid
graph LR
    subgraph "Filesystem (Natural Language)"
        SKILL_MD["agent/skills/markdown.md"]
        SKILL_TS["agent/skills/complex.ts"]
    end

    subgraph "Framework (Code Entity)"
        LSK_MD["lowerSkillMarkdown()"]
        DEF_SKILL["defineSkill()"]
        DYN_SKILL["defineDynamic()"]
    end

    subgraph "Agent Runtime Context"
        LOAD_SKILL_TOOL["load_skill (tool)"]
        TURN_AVAIL_SKILLS["turnAgent.availableSkills"]
    end

    SKILL_MD --> LSK_MD
    SKILL_TS --> DEF_SKILL
    DYN_SKILL --> DEF_SKILL
    DEF_SKILL --> TURN_AVAIL_SKILLS
    LSK_MD --> TURN_AVAIL_SKILLS
    TURN_AVAIL_SKILLS --> LOAD_SKILL_TOOL
```

**Sources:**  
[docs/skills.mdx:6-58](), [packages/eve/src/shared/skill-paths.ts:5-41](), [packages/eve/src/internal/helpers/markdown.ts:140-174](), [docs/guides/dynamic-capabilities.md:6-70]()

---

## Hooks

Hooks are user-defined reactive listeners for agent lifecycle and stream events. They enable side-effects like logging, metrics, or external integrations without interfering with core agent behavior.

### Lifecycle & Stream Events

Hooks subscribe to harness runtime events emitted during the session turn lifecycle [packages/eve/src/harness/emission.ts:74-124]():

| Event Name         | Description                             | Source Location                      |
|--------------------|---------------------------------------|------------------------------------|
| `turn.started`     | Emitted at start of a new turn         | [packages/eve/src/harness/emission.ts:86]()  |
| `step.started`     | Emitted for each model call (step)     | [packages/eve/src/harness/emission.ts:115-123]()  |
| `message.appended` | Emitted when partial content is appended | [packages/eve/src/harness/emission.ts:161-165]()  |
| `message.completed`| Emitted when content streaming is complete | [packages/eve/src/harness/emission.ts:166-168]()  |

### Hook Definition & Execution

- Hooks are declared via `defineHook`.
- They register handlers that run on these harness events using an async pipeline (`HarnessEmitFn`).
- When the harness triggers events (e.g. `emit(createStepStartedEvent)`), the hook handlers receive contextual information (`ctx`) and can access skills or other context state [packages/eve/src/harness/emission.ts:57](), [packages/eve/src/harness/step-hooks.ts:71-91]().

### Hook Execution Lifecycle Diagram

```mermaid
sequenceDiagram
    participant H as Harness (Event Loop)
    participant E as emitFn (HarnessEmitFn)
    participant HK as defineHook (User Code)
    participant CTX as Context Container (ALS)

    H->>E: emit(event)
    E->>HK: triggerHook(event)
    HK->>CTX: hook accesses context (e.g., getSkill)
    Note over HK: Run side-effect or monitoring logic
    HK-->>E: Hook finished
    E-->>H: Continue harness event loop
```

**Sources:**  
[packages/eve/src/harness/emission.ts:74-124](), [packages/eve/src/harness/step-hooks.ts:71-91]()

---

## Dynamic Skills and Tools: Durable Callbacks & Runtime Resolution

Eve supports runtime dynamic capabilities for skills, tools, and instructions resolved during session events with durable lifecycle semantics.

### Durable Dynamic Callbacks

- Authored skills/tools defined with callbacks (`execute`, `approval`, `label`, etc.) are statically analyzed and stamped with durable metadata and replay-safe closures.
- These callbacks are hoisted into module functions with serialized lexical captures, bounded to session and lifecycle scopes.
- This is implemented via code transformation in `dynamic-tool-transform.ts` during build time, producing replayable callback descriptors [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts:1-210]().

### Callback Lifecycle and Registry

- Eve maintains a global registry keyed by session and callback phase (`execute`, `labelStart`, `approvalRequest`, etc.).
- Registered durable callbacks can be looked up and invoked at runtime (`callDurableDynamicCallback`).
- Missing or unregistered callbacks result in errors or fallback policies during replay.
- Callback closures are strictly serialized to JSON-safe types; disallowed types (functions, classes, symbols, dates, maps, cyclic references) are rejected [packages/eve/src/tools/durable-callbacks.ts](), [packages/eve/src/context/dynamic-tool-lifecycle.ts:1-184]().

### Dynamic Tool Replay & Approval Reconstruction

- Dynamic tools replay their registered behavior by reconstructing callbacks from durable descriptors.
- Approval flows (`approvalRequest`, `approvalResponse`) are rebuilt with fallback error behaviors.
- Tools may be replayed per scope: session, turn, or step.
- Tool naming respects a convention: for a single tool file, use the file slug as the tool name; for multiple tool map entries, use bare keys [packages/eve/src/context/build-dynamic-tools.ts:90-194](), [packages/eve/src/context/dynamic-tool-lifecycle.ts:50-69]().

### Dynamic Tool Naming Diagram (Bridging Natural and Code Space)

```mermaid
graph LR
    subgraph "Natural Language (Filesystem)"
        TOOL_FILE["tools/image.ts (single tool)"]
        TOOL_MAP_FILE["tools/search.ts (map of tools)"]
    end

    subgraph "Code Entities"
        QUALIFY_NAMES["qualifyDynamicToolNames()"]
        CALLBACKS["stampDurableDynamicToolCallbacks()"]
        REPLAY["replayDynamicTools() / replayDynamicSessionTools()"]
    end

    subgraph "Runtime"
        TOOL_EXEC["HarnessToolDefinition"]
        APPROVAL_FLOW["approvalRequest / approvalResponse reconstruction"]
    end

    TOOL_FILE --> QUALIFY_NAMES
    TOOL_MAP_FILE --> QUALIFY_NAMES
    QUALIFY_NAMES --> CALLBACKS
    CALLBACKS --> REPLAY
    REPLAY --> TOOL_EXEC
    TOOL_EXEC --> APPROVAL_FLOW
```

**Sources:**  
[packages/eve/src/context/dynamic-tool-lifecycle.ts:1-184](), [packages/eve/src/context/build-dynamic-tools.ts:90-194](), [packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts:1-210](), [packages/eve/src/tools/durable-callbacks.ts]()

---

## Summary

- **Static vs Dynamic Instructions:** Static instructions come from Markdown files compiled into system prompts; dynamic instructions use `defineDynamic` to adapt prompts per session event.
- **Skills:** Can be authored as static Markdown or complex TypeScript skills with sandboxed files, or produced dynamically from runtime resolvers.
- **Hooks:** Observers react to agent lifecycle and stream events, defined via `defineHook` and integrated into the harness event emitter.
- **Durable Callbacks:** Dynamic tools and skills use durable callback stamping and replay to maintain identity and state across session turns and replays, ensuring safe and consistent execution.

This layered architecture allows Eve to adapt agents flexibly at runtime while maintaining determinism and durability of capabilities across session lifecycles.

---

# References

| Topic               | File & Lines                                    |
|---------------------|------------------------------------------------|
| Static Instructions  | packages/eve/src/internal/helpers/markdown.ts:76-81, packages/eve/src/execution/session.ts:163-170  |
| Dynamic Instructions | docs/guides/dynamic-capabilities.md:1-60       |
| Markdown Skills      | packages/eve/src/internal/helpers/markdown.ts:140-174 |
| TypeScript Skills    | packages/eve/src/public/definitions/skill.ts:9, docs/skills.mdx:45-58 |
| Skill Paths          | packages/eve/src/shared/skill-paths.ts:5-41     |
| Hooks Lifecycle      | packages/eve/src/harness/emission.ts:74-124, packages/eve/src/harness/step-hooks.ts:71-91 |
| Durable Callbacks    | packages/eve/src/tools/durable-callbacks.ts (full), packages/eve/src/internal/workflow-bundle/dynamic-tool-transform.ts:1-210 |
| Dynamic Tools        | packages/eve/src/context/dynamic-tool-lifecycle.ts:1-184, packages/eve/src/context/build-dynamic-tools.ts:90-194 |

---

End of "Skills, Instructions & Hooks" (Section 3.3)

---

# Page: Connections, Subagents & Schedules

# Connections, Subagents & Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/connections/mcp.mdx](docs/connections/mcp.mdx)
- [docs/connections/openapi.mdx](docs/connections/openapi.mdx)
- [docs/guides/meta.json](docs/guides/meta.json)
- [docs/guides/remote-agents.md](docs/guides/remote-agents.md)
- [docs/subagents/index.mdx](docs/subagents/index.mdx)
- [e2e/fixtures/agent-background-tools/evals/scheduled-export.quiet-launch.eval.ts](e2e/fixtures/agent-background-tools/evals/scheduled-export.quiet-launch.eval.ts)
- [e2e/fixtures/agent-subagents/agent/agent.ts](e2e/fixtures/agent-subagents/agent/agent.ts)
- [e2e/fixtures/agent-subagents/agent/channels/scheduled-remote-sink.ts](e2e/fixtures/agent-subagents/agent/channels/scheduled-remote-sink.ts)
- [e2e/fixtures/agent-subagents/agent/schedules/scheduled-remote.ts](e2e/fixtures/agent-subagents/agent/schedules/scheduled-remote.ts)
- [e2e/fixtures/agent-subagents/constants.ts](e2e/fixtures/agent-subagents/constants.ts)
- [e2e/fixtures/agent-subagents/evals/scheduled-remote-completion.eval.ts](e2e/fixtures/agent-subagents/evals/scheduled-remote-completion.eval.ts)
- [packages/eve/scripts/vendor-compiled/declarations/@opentelemetry/api.d.ts](packages/eve/scripts/vendor-compiled/declarations/@opentelemetry/api.d.ts)
- [packages/eve/scripts/vendor-compiled/declarations/@vercel/otel.d.ts](packages/eve/scripts/vendor-compiled/declarations/@vercel/otel.d.ts)
- [packages/eve/src/execution/scheduled-launch-delivery.test.ts](packages/eve/src/execution/scheduled-launch-delivery.test.ts)
- [packages/eve/src/execution/scheduled-launch-delivery.ts](packages/eve/src/execution/scheduled-launch-delivery.ts)
- [packages/eve/src/execution/tasks/child/steps.test.ts](packages/eve/src/execution/tasks/child/steps.test.ts)
- [packages/eve/src/execution/tasks/child/steps.ts](packages/eve/src/execution/tasks/child/steps.ts)
- [packages/eve/src/execution/tasks/parent/tool-execution.integration.test.ts](packages/eve/src/execution/tasks/parent/tool-execution.integration.test.ts)
- [packages/eve/src/execution/tasks/parent/tool-execution.ts](packages/eve/src/execution/tasks/parent/tool-execution.ts)
- [packages/eve/src/execution/tools/subagent/invoke-step.test.ts](packages/eve/src/execution/tools/subagent/invoke-step.test.ts)
- [packages/eve/src/execution/tools/subagent/invoke-step.ts](packages/eve/src/execution/tools/subagent/invoke-step.ts)
- [packages/eve/src/execution/tools/subagent/start.ts](packages/eve/src/execution/tools/subagent/start.ts)
- [packages/eve/src/execution/tools/subagent/task-activity.integration.test.ts](packages/eve/src/execution/tools/subagent/task-activity.integration.test.ts)
- [packages/eve/src/execution/workflow-trace-context.ts](packages/eve/src/execution/workflow-trace-context.ts)
- [packages/eve/src/harness/background-tools.ts](packages/eve/src/harness/background-tools.ts)
- [packages/eve/src/internal/authored-definition/connection.test.ts](packages/eve/src/internal/authored-definition/connection.test.ts)
- [packages/eve/src/internal/authored-definition/connection.ts](packages/eve/src/internal/authored-definition/connection.ts)
- [packages/eve/src/protocol/traceparent.test.ts](packages/eve/src/protocol/traceparent.test.ts)
- [packages/eve/src/protocol/traceparent.ts](packages/eve/src/protocol/traceparent.ts)
- [packages/eve/src/public/channels/eve-forwarded-principal.integration.test.ts](packages/eve/src/public/channels/eve-forwarded-principal.integration.test.ts)
- [packages/eve/src/public/channels/eve-session-routes.test.ts](packages/eve/src/public/channels/eve-session-routes.test.ts)
- [packages/eve/src/public/definitions/connections/mcp.ts](packages/eve/src/public/definitions/connections/mcp.ts)
- [packages/eve/src/public/definitions/connections/tool-call.ts](packages/eve/src/public/definitions/connections/tool-call.ts)
- [packages/eve/src/public/definitions/workspace-agent.test.ts](packages/eve/src/public/definitions/workspace-agent.test.ts)
- [packages/eve/src/public/definitions/workspace-agent.ts](packages/eve/src/public/definitions/workspace-agent.ts)
- [packages/eve/src/runtime/connections/mcp-client.test.ts](packages/eve/src/runtime/connections/mcp-client.test.ts)
- [packages/eve/src/runtime/connections/mcp-client.ts](packages/eve/src/runtime/connections/mcp-client.ts)
- [packages/eve/src/runtime/connections/openapi-client.test.ts](packages/eve/src/runtime/connections/openapi-client.test.ts)
- [packages/eve/src/runtime/connections/openapi-client.ts](packages/eve/src/runtime/connections/openapi-client.ts)
- [packages/eve/src/runtime/connections/provided-arguments.ts](packages/eve/src/runtime/connections/provided-arguments.ts)
- [packages/eve/src/runtime/resolve-connection.ts](packages/eve/src/runtime/resolve-connection.ts)
- [packages/eve/src/runtime/types.ts](packages/eve/src/runtime/types.ts)
- [packages/eve/src/shared/connection-types.ts](packages/eve/src/shared/connection-types.ts)
- [packages/eve/src/subagents/handle-dispatch.ts](packages/eve/src/subagents/handle-dispatch.ts)
- [packages/eve/src/subagents/remote-dispatch.test.ts](packages/eve/src/subagents/remote-dispatch.test.ts)
- [packages/eve/src/subagents/remote-dispatch.ts](packages/eve/src/subagents/remote-dispatch.ts)
- [packages/eve/src/subagents/start-remote.ts](packages/eve/src/subagents/start-remote.ts)
- [packages/eve/src/tasks/session-index.test.ts](packages/eve/src/tasks/session-index.test.ts)
- [packages/eve/src/tasks/session-index.ts](packages/eve/src/tasks/session-index.ts)
- [packages/eve/src/tracing/otel-declaration.ts](packages/eve/src/tracing/otel-declaration.ts)
- [packages/eve/src/tracing/otel-registration.scenario.test.ts](packages/eve/src/tracing/otel-registration.scenario.test.ts)
- [packages/eve/src/tracing/otel-registration.test.ts](packages/eve/src/tracing/otel-registration.test.ts)
- [packages/eve/src/tracing/otel-registration.ts](packages/eve/src/tracing/otel-registration.ts)
- [packages/eve/src/tracing/sampled-trace.ts](packages/eve/src/tracing/sampled-trace.ts)

</details>



This page provides a comprehensive overview of how Eve agents interact with external services via **Connections**, delegate tasks to child or remote agents via **Subagents**, and execute automated or scheduled workflows through **Schedules**. These features enable multi-agent architectures, complex integrations, and time-based execution patterns within Eve.

---

## Connections

Connections enable Eve agents to interface with external services through standardized protocols such as **Model Context Protocol (MCP)** and **OpenAPI**. Unlike authored tools, connections represent a suite of capabilities dynamically surfaced from remote servers or API contracts and mediate authentication and authorization for calls.

### MCP Connections

MCP (Model Context Protocol) connections point Eve agents at remote MCP servers that publish tool schemas and descriptions dynamically. Eve registers these tools under a namespace based on the connection name, for example, `linear__get_issue`.

- **Definition**: Use the helper `defineMcpClientConnection()` to create MCP connections in files under `agent/connections/`. The filename becomes the connection identifier.  
- **Auth**: Supports authentication via **Vercel Connect** (OAuth), static tokens via `auth.getToken`, or custom HTTP headers.  
- **Tool Filtering**: Control the surface of exposed tools via `tools.allow` or `tools.block`.  
- **Protocol Discovery**: Auto-discovery of protocol version is enabled by default but can be disabled for legacy servers.

Example MCP connection definition:

```ts title="agent/connections/linear.ts"
import { connect } from "@vercel/connect/eve";
import { defineMcpClientConnection } from "eve/connections";

export default defineMcpClientConnection({
  url: "https://mcp.linear.app/mcp",
  description: "Linear workspace: issues, projects, cycles, and comments.",
  auth: connect("mcp.linear.app/linear"),
});
```

### OpenAPI Connections

OpenAPI connections allow Eve to generate tools from an OpenAPI 3.x or Swagger 2.0 specification, producing one tool per API operation.

- **Definition**: Use `defineOpenAPIConnection()` in `agent/connections/`. Tools are named `<connection>__<operationId>`.  
- **Spec**: The OpenAPI spec can be an inline object or a runtime-fetchable URL.  
- **Base URL**: Can be overridden via `baseUrl` if servers are misconfigured or relative.  
- **Auth**: Supports OAuth via `connect()` or static tokens via `getToken`.  
- **Operation Filtering**: Use `operations.allow` or `operations.block` to narrow the tool surface.

Example OpenAPI connection:

```ts title="agent/connections/petstore.ts"
import { defineOpenAPIConnection } from "eve/connections";

export default defineOpenAPIConnection({
  spec: "https://petstore3.swagger.io/api/v3/openapi.json",
  description: "Pet store inventory and orders.",
  auth: {
    credentialOwner: "app",
    getToken: async () => ({ token: process.env.PETSTORE_TOKEN! }),
  },
});
```

### Connection Discovery and Data Flow

The model encounters connection tools only indirectly via the `connection_search` built-in tool. The URL and auth tokens remain hidden from the model. Here's a simplified data flow illustrating the connection setup and tool exposure:

```mermaid
graph TD
    subgraph "Filesystem_Space"
        A["agent/connections/linear.ts"]
    end

    subgraph "Code_Entity_Space"
        B["defineOpenAPIConnection()"]
        C["defineMcpClientConnection()"]
        D["connect()"]
    end

    subgraph "Runtime_Space"
        E["connection_search (builtin tool)"]
        F["linear__get_issue (tool)"]
        G["Vercel_Connect_OAuth"]
        H["getToken()"]
    end

    A -->|Calls at load time| B
    A -->|Calls at load time| C
    B & C -->|Provide metadata for| E
    D -->|Configures OAuth| G
    E -->|Resolves| F
    F -->|Triggers auth token fetch| H
```

Sources: [docs/connections/mcp.mdx:6-99](), [docs/connections/openapi.mdx:1-127]()

---

## Subagents

Subagents enable an agent to delegate work to independent child agents that may run locally or remotely. This supports task parallelism, specialization, and scaling.

### Built-in `agent` tool (Root-only Local Subagent)

- The root agent automatically receives the built-in `agent` tool to spawn isolated copies of itself as background tasks.
- These child agents share the root's tools, auth, instructions, and sandbox but have fresh history and state.
- Calls return immediately with `{ status: "working", taskId, agentId }` and send completion or failure notifications later.
- Recursive calls to `agent` are prevented to avoid runaway spawning.
- The built-in `agent` tool can be disabled or overridden by an authored root tool.

Example disablement:

```ts title="agent/tools/agent.ts"
import { disableTool } from "eve/tools";

export default disableTool();
```

### Declared Local Subagents

- Declared subagents live under `agent/subagents/<id>/` and use `defineAgent()` to define distinct prompt, roles, tools, and sandbox.
- Subagents run as durable background tasks and communicate via explicit messages.
- Human-in-the-loop (HITL) prompts can cause the parent to park and propagate inputs.
- Subagents are discoverable by the parent and contribute their own local modules.
  
Example declared subagent:

```ts title="agent/subagents/researcher/agent.ts"
import { defineAgent } from "eve";

export default defineAgent({
  description: "Investigate ambiguous questions before the parent agent responds.",
  model: "anthropic/claude-opus-4.8",
});
```

#### Workspace-Scoped Remote Subagents

- In Vercel monorepos with multiple Eve workspaces, `defineWorkspaceAgent` exposes another workspace as a remote subagent.
- Transports are inferred for Vercel deployment; otherwise, explicit URLs and auth can be configured.
- Example with explicit transport and Bearer auth:

```ts title="agents/foreman/agent/subagents/research.ts"
import { defineWorkspaceAgent } from "eve";
import { bearer } from "eve/agents/auth";

export default defineWorkspaceAgent({
  name: "research",
  transport: {
    url: () => process.env.RESEARCH_AGENT_URL!,
    auth: bearer(() => process.env.RESEARCH_AGENT_TOKEN!),
  },
});
```

- Peers must be manually configured for each remote subagent.

### Remote Agents

- Remote subagents are separately owned Eve agents running behind their own deployments.
- Use `defineRemoteAgent()` to configure them, specifying `url`, `description`, and optional `auth` or `headers`.
- Calls to remote agents use the same subagent tool call mechanism; the parent sends the payload via HTTP POST.
- Dynamic remote agents can be conditionally exposed using `defineDynamic`, with runtime resolver functions.
- Outbound auth commonly uses `vercelOidc()` for seamless token forwarding between Vercel projects.
  
Example remote agent:

```ts title="agent/subagents/weather.ts"
import { defineRemoteAgent } from "eve";
import { vercelOidc } from "eve/agents/auth";

export default defineRemoteAgent({
  url: "https://weather-agent.example.com",
  description: "Answers weather, temperature, forecast, wind, rain, and snow questions.",
  auth: vercelOidc(),
});
```

- When `forwardPrincipal` is enabled, the parent's session principal is propagated to the remote subagent to preserve user context.

### Subagent Work Lifecycle and Task System

- Subagents run as background tasks with lifecycle events reported via durable session state.
- The `dispatchRuntimeActionsStep` manages subagent activity: starting tasks, queuing input requests, parking sessions, and emitting completion events.
- The parent session maintains an `AgentHandleStore`, tracking active subagents and their task phases (e.g., `initial`, `running`, `parked`, `claimed`).
- Calls to subagents generate task runs with unique IDs and endpoints for callback.
- Subagent invocations return immediately with task IDs; parent sessions poll or listen for task completion.
- The `BackgroundToolExecutionScope` provider transactionalizes background task calls within the runtime step [packages/eve/src/execution/tasks/parent/tool-execution.ts:75-160]().

### Subagent Call and Dispatch Data Flow

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        DEFINE_LOCAL["defineAgent()"]
        DEFINE_REMOTE["defineRemoteAgent()"]
        DISPATCH["dispatchAgentInvocation()"]
        INVOKE_STEP["invokeStep()"]
        DISPATCH_STEP["dispatchRuntimeActionsStep()"]
    end

    subgraph "Runtime_Execution"
        PARENT_SESSION["Parent Session"]
        CHILD_SESSION["Subagent Session (Local or Remote)"]
        REMOTE_FETCH["fetch(remote.url)"]
    end

    PARENT_SESSION -->|Invoke subagent tool| DISPATCH
    DISPATCH -->|Dispatches call| CHILD_SESSION
    DEFINE_REMOTE -->|Via HTTP POST| REMOTE_FETCH
    REMOTE_FETCH -->|Starts| CHILD_SESSION
    CHILD_SESSION ---|Responds events|> PARENT_SESSION

    INVOKE_STEP --> DISPATCH_STEP
    DISPATCH_STEP --> PARENT_SESSION
```

Sources: [docs/subagents/index.mdx:1-112](), [docs/guides/remote-agents.md:1-117](), [packages/eve/src/execution/tasks/parent/tool-execution.ts:75-160](), [packages/eve/src/execution/tools/subagent/invoke-step.ts:1-81]()

---

## Schedules

Schedules enable agents to execute autonomous or periodic tasks based on cron expressions or authored handlers.

### Schedule Definitions

- Schedules live under `agent/schedules/`. They use the `defineSchedule` helper.
- Two main execution forms:
  1. **Markdown-driven schedules**: simple fire-and-forget prompts triggered on cron. They cannot park or request HITL input.  
  2. **Handler schedules**: authored async functions (`run` method) receiving a `ScheduleHandlerArgs` context to send messages or query state.

### Schedule Handler

`ScheduleHandlerArgs` provides:

- `.to(channel)` to send messages.
- `.session` for a durable session scoped to the schedule.
- `.auth` with the app principal (`eve:app`) by default.
- `.abortSignal` for cancellation.
- `.logger` scoped to the schedule.

Example handler schedule:

```ts
import { defineSchedule } from "eve";

export default defineSchedule({
  name: "daily-report",
  description: "Sends a daily summary report every day at 6am UTC.",
  cron: "0 6 * * *",
  run: async ({ to }) => {
    await to("slack").send("Here's the daily summary!");
  },
});
```

### Schedule Execution and Development

- At runtime, schedules run as Nitro scheduled tasks or Vercel Cron Jobs invoking an internal route.
- Schedules use a dedicated durable session for state between executions.
- By default, schedules run with the `appAuth` principal (`eve:app`) for authorization.
- In development mode (`eve dev`), schedules can be invoked manually via `POST /eve/v1/dev/schedules/:scheduleId`.

### Schedule Trigger Flow

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        DEF_SCHEDULE["defineSchedule()"]
        SCHEDULE_HANDLER["ScheduleHandlerArgs"]
        RUNTIME_RUNTIME["createWorkflowRuntime()"]
    end

    subgraph "Runtime_Engine"
        DURABLE_SESSION["Durable Session"]
        AUTH["appAuth (principal eve:app)"]
    end

    DEF_SCHEDULE -->|Discovered & Loaded| RUNTIME_RUNTIME
    RUNTIME_RUNTIME -->|Starts| DURABLE_SESSION
    DURABLE_SESSION -->|Uses| AUTH
    SCHEDULE_HANDLER -->|Provides auth, channel, state, abort| AUTH
```

Sources: [docs/schedules.mdx:10-96](), [packages/eve/src/execution/workflow-runtime.ts:70-72]()

---

## Implementation Details

### Principal and Authentication Modes

- Connections support static `auth` providers or dynamic resolvers (`ConnectionAuthResolver`) receiving `SessionContext` for user-sensitive tokens.
- Outbound auth for remote subagents typically uses OIDC flows from Vercel (`vercelOidc()`) and can forward caller identities where trusted.
- Environment scoped static tokens and header functions are supported, and callbacks can resolve tokens per call, enabling multi-tenant scenarios.

### Human-in-the-loop (HITL)

- Tools, including connection tools or subagents, can require human approval defined via `approval` policies like `always()`, `once()`, or custom predicates.
- When approval is required, the session parks at `session.waiting`, input requests are emitted, and the relevant UI is driven by events such as `input.requested`.
- Background tasks and subagent operations are structured to support asynchronous waiting for HITL with proper lifecycle hooks.

### State Management & Isolation

- Each agent session uses durable per-session memory stores exposed via `defineState`.
- Parent and subagent sessions maintain separate durable states; no sharing occurs across session boundaries.
- Subagents start fresh state scopes without inheriting parent's conversation or persistent memory.

---

This page consolidates the key technical details about the code implementing Connections, Subagents, and Schedules in Eve. For further exploration, consult the referenced source files and documentation.

---

# References for Code and Documentation

- MCP Connections: `agent/connections/*.ts`, `defineMcpClientConnection()` [docs/connections/mcp.mdx]  
- OpenAPI Connections: `agent/connections/*.ts`, `defineOpenAPIConnection()` [docs/connections/openapi.mdx]  
- Subagents: `agent/subagents/*`, `defineAgent()`, `defineRemoteAgent()`, `defineWorkspaceAgent()` [docs/subagents/index.mdx], [docs/guides/remote-agents.md]  
- Background Task Execution: `packages/eve/src/execution/tasks/parent/tool-execution.ts`  
- Subagent invocation and dispatch: `packages/eve/src/execution/tools/subagent/invoke-step.ts`, `packages/eve/src/execution/dispatch-runtime-actions-step.ts`  
- Schedule Definitions: `agent/schedules/*`, `defineSchedule()` [docs/schedules.mdx]  
- Workflow runtime bindings: `packages/eve/src/execution/workflow-runtime.ts`

Sources:  
[docs/connections/mcp.mdx:1-99](), [docs/connections/openapi.mdx:1-127](), [docs/subagents/index.mdx:1-112](), [docs/guides/remote-agents.md:1-117](), [packages/eve/src/execution/tasks/parent/tool-execution.ts:1-160](), [packages/eve/src/execution/tools/subagent/invoke-step.ts:1-81](), [docs/schedules.mdx:1-96](), [packages/eve/src/execution/workflow-runtime.ts:60-80]()

---

# Page: Sandbox

# Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sandbox.mdx](docs/sandbox.mdx)
- [e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts](e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/bash-curl-fanout.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/bash-curl-fanout.eval.ts)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/shared.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/shared.ts)
- [e2e/fixtures/agent-tools/agent/channels/action-narration.ts](e2e/fixtures/agent-tools/agent/channels/action-narration.ts)
- [e2e/fixtures/agent-tools/evals/channel-events/pre-tool-narration.eval.ts](e2e/fixtures/agent-tools/evals/channel-events/pre-tool-narration.eval.ts)
- [packages/eve/src/execution/sandbox/bindings/docker.integration.test.ts](packages/eve/src/execution/sandbox/bindings/docker.integration.test.ts)
- [packages/eve/src/execution/sandbox/bindings/docker.ts](packages/eve/src/execution/sandbox/bindings/docker.ts)
- [packages/eve/src/execution/sandbox/bindings/eve-image.test.ts](packages/eve/src/execution/sandbox/bindings/eve-image.test.ts)
- [packages/eve/src/execution/sandbox/bindings/eve-image.ts](packages/eve/src/execution/sandbox/bindings/eve-image.ts)
- [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts](packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts)
- [packages/eve/src/execution/sandbox/bindings/just-bash.scenario.test.ts](packages/eve/src/execution/sandbox/bindings/just-bash.scenario.test.ts)
- [packages/eve/src/execution/sandbox/bindings/just-bash.ts](packages/eve/src/execution/sandbox/bindings/just-bash.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-create.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-create.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-lifecycle.test.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-lifecycle.test.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-lifecycle.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-lifecycle.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.test.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.test.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-templates.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-templates.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox.ts](packages/eve/src/execution/sandbox/bindings/microsandbox.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-base-runtime.ts](packages/eve/src/execution/sandbox/bindings/vercel-base-runtime.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-create-sdk.ts](packages/eve/src/execution/sandbox/bindings/vercel-create-sdk.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-credentials.ts](packages/eve/src/execution/sandbox/bindings/vercel-credentials.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-lifecycle.ts](packages/eve/src/execution/sandbox/bindings/vercel-lifecycle.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-lookup.ts](packages/eve/src/execution/sandbox/bindings/vercel-lookup.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-read-stream.ts](packages/eve/src/execution/sandbox/bindings/vercel-read-stream.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel-sdk-types.ts](packages/eve/src/execution/sandbox/bindings/vercel-sdk-types.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel.test.ts](packages/eve/src/execution/sandbox/bindings/vercel.test.ts)
- [packages/eve/src/execution/sandbox/bindings/vercel.ts](packages/eve/src/execution/sandbox/bindings/vercel.ts)
- [packages/eve/src/execution/sandbox/development-cleanup.test.ts](packages/eve/src/execution/sandbox/development-cleanup.test.ts)
- [packages/eve/src/execution/sandbox/development-cleanup.ts](packages/eve/src/execution/sandbox/development-cleanup.ts)
- [packages/eve/src/execution/sandbox/development-run.ts](packages/eve/src/execution/sandbox/development-run.ts)
- [packages/eve/src/execution/sandbox/ensure.test.ts](packages/eve/src/execution/sandbox/ensure.test.ts)
- [packages/eve/src/execution/sandbox/ensure.ts](packages/eve/src/execution/sandbox/ensure.ts)
- [packages/eve/src/execution/sandbox/multiplexed-command.test.ts](packages/eve/src/execution/sandbox/multiplexed-command.test.ts)
- [packages/eve/src/execution/sandbox/multiplexed-command.ts](packages/eve/src/execution/sandbox/multiplexed-command.ts)
- [packages/eve/src/execution/sandbox/prewarm.scenario.test.ts](packages/eve/src/execution/sandbox/prewarm.scenario.test.ts)
- [packages/eve/src/internal/application/optional-package-install.test.ts](packages/eve/src/internal/application/optional-package-install.test.ts)
- [packages/eve/src/internal/application/optional-package-install.ts](packages/eve/src/internal/application/optional-package-install.ts)
- [packages/eve/src/public/sandbox/docker-sandbox.ts](packages/eve/src/public/sandbox/docker-sandbox.ts)
- [packages/eve/src/public/sandbox/just-bash-sandbox.ts](packages/eve/src/public/sandbox/just-bash-sandbox.ts)
- [packages/eve/src/public/sandbox/just-bash.ts](packages/eve/src/public/sandbox/just-bash.ts)
- [packages/eve/src/public/sandbox/microsandbox-sandbox.ts](packages/eve/src/public/sandbox/microsandbox-sandbox.ts)
- [packages/eve/src/public/sandbox/vercel-sandbox.ts](packages/eve/src/public/sandbox/vercel-sandbox.ts)
- [packages/eve/src/runtime/sandbox/keys.test.ts](packages/eve/src/runtime/sandbox/keys.test.ts)
- [packages/eve/src/runtime/sandbox/keys.ts](packages/eve/src/runtime/sandbox/keys.ts)
- [packages/eve/src/runtime/sandbox/template-plan.ts](packages/eve/src/runtime/sandbox/template-plan.ts)

</details>



The Sandbox in Eve provides a secure, isolated bash environment rooted at `/workspace` where agents can run shell commands, execute scripts, and manage files without affecting the application runtime. Every Eve agent has exactly one sandbox, which tools interact with via a stable handle.

### Overview

The sandbox is the agent's primary computational playground. By default, a sandbox exists without any configuration, but it can be customized using the `defineSandbox` helper. The environment is persistent across a logical session, allowing stateful operations like building a repository or running a long-lived server process.

**Sources:** [docs/sandbox.mdx:6-10]()

### Implementation Architecture

The sandbox architecture separates the high-level tool API from the underlying execution environment via a backend abstraction.

#### Sandbox Lifecycle and Data Flow

The following diagram illustrates how the `Sandbox` is initialized, how keys are derived to ensure session persistence, and how tools interact with the backend.

**Diagram: Sandbox Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Run the python script'"]
    end

    subgraph "Code Entity Space"
        Agent["Agent Runtime"]
        Tool["Tool (defineTool)"]
        Ctx["ContextContainer (ctx.getSandbox)"]
        Handle["InternalSandboxSession"]
        Backend["SandboxBackend (Vercel/Docker/Local)"]
        Workspace["agent/sandbox/workspace/"]

        UserPrompt --> Agent
        Agent --> Tool
        Tool --> Ctx
        Ctx -- "createRuntimeSandboxKeys" --> Handle
        Handle --> Backend
        Workspace -- "writeSandboxSeedFiles" --> Backend
        Backend -- "Command Result" --> Handle
        Handle -- "stdout/stderr" --> Tool
    end
```
**Sources:** [packages/eve/src/runtime/sandbox/keys.test.ts:1-1](), [packages/eve/src/runtime/sandbox/keys.ts:41-50](), [docs/sandbox.mdx:25-39]()

### Defining and Overriding the Sandbox

Authors use `defineSandbox` to pick a backend, provide bootstrap logic, or set network policies.

#### Directory Layouts
*   **Shorthand**: `agent/sandbox.ts` (Definition only).
*   **Folder Layout**: `agent/sandbox/sandbox.ts` + `agent/sandbox/workspace/` (Definition + seeded files).

**Sources:** [docs/sandbox.mdx:100-105]()

#### Seeding `/workspace`
Files placed in `agent/sandbox/workspace/` are automatically mirrored into the sandbox filesystem. The framework calculates a `contentHash` of these files to derive the `templateKey`, ensuring the sandbox is updated if the seed files change.
The top-level entries are automatically listed to the model in the prompt. Files under `agent/skills/` are materialized separately under `$HOME/.agents/skills/`, so `agent/sandbox/workspace/skills/...` is treated as an ordinary workspace subtree [docs/sandbox.mdx:97-99]().

**Sources:** [docs/sandbox.mdx:87-99](), [packages/eve/src/runtime/sandbox/template-plan.ts:26-56]()

#### Network Policy
The `networkPolicy` can be set to `allow-all` or `deny-all`. On supported backends (like Vercel or Microsandbox), this can be updated mid-turn via `sandbox.setNetworkPolicy` [docs/sandbox.mdx:60-60]().

**Sources:** [docs/sandbox.mdx:60-60](), [packages/eve/src/execution/sandbox/bindings/vercel.ts:133-133](), [packages/eve/src/execution/sandbox/bindings/microsandbox-network.js:7-11]()

### Sandbox Surface for Tools

Any authored runtime function can retrieve a sandbox handle via `ctx.getSandbox()` [docs/sandbox.mdx:31-31](). Relative paths are automatically anchored to `/workspace` [docs/sandbox.mdx:48-48]().

| Method | Description |
| :--- | :--- |
| `run({ command })` | Blocks until exit, returns `stdout`, `stderr`, and `exitCode`. |
| `spawn(options)` | Launches a background process returning a `SandboxProcess` handle. |
| `readTextFile(path)` | Reads UTF-8 content, supports 1-based line ranges. |
| `writeTextFile(path, content)` | Writes string content to the specified path. |
| `readBinaryFile` / `writeBinaryFile` | Read/write raw bytes (images, archives, anything non-text). |
| `readFile` / `writeFile` | Stream a file in/out as bytes. |
| `removePath({ path, force, recursive })` | Delete one file or directory; `force` ignores missing paths, `recursive` removes non-empty dirs. |
| `resolvePath(path)` | Anchors a relative path to its absolute `/workspace/...` form. |
| `setNetworkPolicy(policy)` | Change egress policy mid-turn (backend-dependent). |

**Diagram: Tool to Sandbox Interaction**
```mermaid
sequenceDiagram
    participant T as Tool (execute)
    participant C as ContextContainer
    participant S as InternalSandboxSession
    participant B as SandboxBackend (Vercel/Docker)

    T->>C: await ctx.getSandbox()
    C-->>T: Sandbox Handle
    T->>S: sandbox.run({ command: "ls" })
    S->>B: runCommand("ls")
    B-->>S: { stdout: "file.txt", exitCode: 0 }
    S-->>T: Result Object
```
**Sources:** [docs/sandbox.mdx:45-56](), [packages/eve/src/execution/sandbox/multiplexed-command.ts:1-1](), [packages/eve/src/execution/sandbox/session.js:32-32]()

### Sandbox Backend Abstraction

Eve abstracts the underlying container technology through the `SandboxBackend` interface.

#### Supported Backends
1.  **Vercel (`vercel()`)**: Production-grade isolation using Vercel Sandbox. It manages lifecycle via `createVercelSandbox` [packages/eve/src/execution/sandbox/bindings/vercel.ts:84-86]() and supports OIDC-based credential brokering [packages/eve/src/execution/sandbox/bindings/vercel-credentials.ts:1-1]().
    The `createVercelSandbox` function [packages/eve/src/execution/sandbox/bindings/vercel.ts:84-86]() creates the Vercel-backed sandbox backend. It takes `CreateVercelSandboxInput` [packages/eve/src/execution/sandbox/bindings/vercel.ts:67-75]() which can include `createOptions` [packages/eve/src/public/sandbox/vercel-sandbox.ts:74-81]() that are forwarded to Vercel's sandbox create API. The `image` can be overridden, but by default, it uses `VERCEL_EVE_SANDBOX_IMAGE` [packages/eve/src/execution/sandbox/bindings/eve-image.ts:12-12]().
    The `prewarm` phase [packages/eve/src/execution/sandbox/bindings/vercel.ts:177-179]() creates a template sandbox, and the `create` phase [packages/eve/src/execution/sandbox/bindings/vercel.ts:101-176]() creates a session sandbox, potentially from a prewarmed template.

    **Sources:** [packages/eve/src/execution/sandbox/bindings/vercel.ts:66-68](), [packages/eve/src/execution/sandbox/bindings/vercel-credentials.ts:11-13](), [packages/eve/src/execution/sandbox/bindings/vercel.ts:84-86](), [packages/eve/src/public/sandbox/vercel-sandbox.ts:74-81](), [packages/eve/src/execution/sandbox/bindings/eve-image.ts:12-12](), [packages/eve/src/execution/sandbox/bindings/vercel.ts:177-179](), [packages/eve/src/execution/sandbox/bindings/vercel.ts:101-176]()

2.  **Docker (`docker()`)**: Runs locally using the Docker daemon. `createDockerSandboxBackend` [packages/eve/src/execution/sandbox/bindings/docker.ts:76-78]() implements a two-phase lifecycle: `prewarm` (creating a template image via `docker commit`) and `create` (starting a session container) [packages/eve/src/execution/sandbox/bindings/docker.ts:66-75]().

    **Sources:** [packages/eve/src/execution/sandbox/bindings/docker.ts:76-78](), [packages/eve/src/execution/sandbox/bindings/docker.ts:66-75]()

3.  **Microsandbox (`microsandbox()`)**: Lightweight local VM isolation. Uses `MicrosandboxVm` [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:62-97]() to manage process execution and state snapshots. The `MicrosandboxVm` class [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:62-97]() handles operations like `captureState` [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:103-139](), `shutdown` [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:149-153](), and `setNetworkPolicy` [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:192-200]().

    **Sources:** [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:62-97](), [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:103-139](), [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:149-153](), [packages/eve/src/execution/sandbox/bindings/microsandbox-runtime.ts:192-200]()

4.  **Just Bash (`justbash()`)**: A local-only backend that runs commands directly on the host using the `just-bash` library. This backend is opt-in and requires explicit installation of the `just-bash` package [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:50-73](). The `createBashSandbox` function [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:75-82]() creates a sandbox using `just-bash`'s `ReadWriteFs` and `Sandbox` classes [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:87-88](). It supports custom filesystems via the `filesystem` option [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:99-110]().

    **Sources:** [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:75-81](), [packages/eve/src/public/sandbox/just-bash.ts:1-5](), [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:50-73](), [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:87-88](), [packages/eve/src/execution/sandbox/bindings/just-bash-runtime.ts:99-110]()

#### The Base Image
The default environment for Eve sandboxes is defined in a `Dockerfile` based on `ubuntu:26.04`. It includes standard tools like `git`, `jq`, `python3`, `ripgrep`, and `pnpm`. The environment runs as the `vercel-sandbox` user with a workspace at `/workspace`. The specific image used is `VERCEL_EVE_SANDBOX_IMAGE` [packages/eve/src/execution/sandbox/bindings/eve-image.ts:13-13]() for Vercel and `DEFAULT_EVE_SANDBOX_IMAGE` [packages/eve/src/execution/sandbox/bindings/eve-image.ts:22-22]() for other Docker-based backends. The image tag is resolved by `resolveEveSandboxImageTag` [packages/eve/src/execution/sandbox/bindings/eve-image.ts:15-20](), which can be overridden by `EVE_SANDBOX_IMAGE_TAG`.

**Sources:** [packages/eve/src/execution/sandbox/bindings/eve-image.ts:13-13](), [packages/eve/src/execution/sandbox/bindings/eve-image.ts:22-22](), [packages/eve/src/execution/sandbox/bindings/eve-image.ts:15-20]()

#### Key Derivation and Persistence
The framework uses `createRuntimeSandboxKeys` to derive stable `templateKey` and `sessionKey`.
*   **Template Key**: Derived from the Eve version, `sourceHash` of bootstrap logic, and `contentHash` of the workspace [packages/eve/src/runtime/sandbox/template-plan.ts:26-56]().
*   **Session Key**: Pinned to the `sessionId`. This ensures that even after an agent redeploy, the session reattaches to the same physical sandbox to preserve `/workspace` state [packages/eve/src/execution/sandbox/ensure.ts:1-1]().

**Diagram: Backend Lifecycle (Vercel Example)**
```mermaid
sequenceDiagram
    participant B as VercelBackend
    participant SDK as @vercel/sandbox
    participant API as Vercel Sandbox API

    Note over B, API: Prewarm Phase
    B->>SDK: Sandbox.create(templateKey)
    SDK->>API: POST /v1/sandboxes (image: vercel/eve)
    API-->>SDK: sandbox_id
    B->>B: writeSeedFiles()
    B->>SDK: sandbox.snapshot()
    SDK->>API: POST /v1/sandboxes/{id}/snapshots
    API-->>B: snapshot_id

    Note over B, API: Session Creation Phase
    B->>SDK: Sandbox.create(sessionKey, source: snapshot_id)
    SDK->>API: POST /v1/sandboxes
    API-->>B: running_sandbox_id
```
**Sources:** [packages/eve/src/execution/sandbox/bindings/vercel.ts:79-137](), [packages/eve/src/execution/sandbox/bindings/vercel-create-sdk.ts:24-48](), [packages/eve/src/execution/sandbox/bindings/vercel.test.ts:137-182]()

**Sources:** [docs/sandbox.mdx:113-121](), [packages/eve/src/runtime/sandbox/keys.ts:41-50](), [packages/eve/src/execution/sandbox/bindings/vercel-credentials.ts:11-35]()

---

# Page: Memory Providers

# Memory Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory/custom-provider.md](docs/memory/custom-provider.md)
- [docs/memory/file.md](docs/memory/file.md)
- [docs/memory/meta.json](docs/memory/meta.json)
- [packages/eve/src/client/agent-info-schema.ts](packages/eve/src/client/agent-info-schema.ts)
- [packages/eve/src/compiler/normalize-memory.ts](packages/eve/src/compiler/normalize-memory.ts)
- [packages/eve/src/context/memory-tools.ts](packages/eve/src/context/memory-tools.ts)
- [packages/eve/src/internal/authored-definition/memory.ts](packages/eve/src/internal/authored-definition/memory.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts)
- [packages/eve/src/public/memory/file/backends/default.test.ts](packages/eve/src/public/memory/file/backends/default.test.ts)
- [packages/eve/src/public/memory/file/backends/default.ts](packages/eve/src/public/memory/file/backends/default.ts)
- [packages/eve/src/public/memory/file/backends/vercel-blob.test.ts](packages/eve/src/public/memory/file/backends/vercel-blob.test.ts)
- [packages/eve/src/public/memory/file/backends/vercel-blob.ts](packages/eve/src/public/memory/file/backends/vercel-blob.ts)
- [packages/eve/src/public/memory/index.test.ts](packages/eve/src/public/memory/index.test.ts)
- [packages/eve/src/public/memory/index.ts](packages/eve/src/public/memory/index.ts)
- [packages/eve/src/runtime/resolve-memory.ts](packages/eve/src/runtime/resolve-memory.ts)
- [packages/eve/src/setup/integrations/file-memory/vercel-client.test.ts](packages/eve/src/setup/integrations/file-memory/vercel-client.test.ts)
- [packages/eve/src/setup/integrations/file-memory/vercel.test.ts](packages/eve/src/setup/integrations/file-memory/vercel.test.ts)
- [packages/eve/src/setup/integrations/file-memory/vercel.ts](packages/eve/src/setup/integrations/file-memory/vercel.ts)
- [research/first-class-memory.md](research/first-class-memory.md)

</details>



This page covers the first-class *memory* system in Eve, focused on the `defineMemory` API, memory-scoped contexts, memory provider interfaces, and specific built-in backends such as the file memory backend with the Vercel Blob integration. It also discusses custom providers and the in-process integration registry behind memory tooling.

Memory slots are durable, scoped context stores that outlive individual sessions. Eve manages *when* to recall and capture memory, while memory providers control *how* memory is stored, retrieved, and updated. Providers also expose *tools* usable by the model to manipulate memory content. This page explains the full implementation, data flow, and key runtime and authoring constructs.

---

## Overview and Purpose

Memory in Eve is a path-authored capability representing stable, durable context associated with a *scope*. Scopes are trusted identities or session groupings, such as by user principal. Each memory definition binds a provider to an application namespace, a scope resolution strategy, and a visibility policy controlling when its content is recalled.

Memory Providers implement the contract for how Eve:

- Recalls messages or context content at fixed lifecycle points, e.g. `turn.started` and `compaction.completed`.
- Captures or observes turn completions and compaction requests.
- Provides *provider tools* that the model can invoke to save, remove, or update memory entries.

Memory composition is source-driven: memory files within `agent/memory/` export a `defineMemory(...)` definition which the compiler selects and compiles. The system auto-derives one tool module per memory slot implementing the provider tool wrappers. This unifies memory tools into the overall dynamic tool registry — no separate runtime registry exists for memory tools.

### Life Cycle and Boundaries

Memory lifecycle hooks invoke provider handlers at these natural boundaries:

```
turn.started          ---> recall["turn.started"] ---> tools
compaction.requested  ---> capture["compaction.requested"]
compaction.completed  ---> recall["compaction.completed"]
turn.completed        ---> capture["turn.completed"]
```

Eve enforces strict context and invocation order, maintains projection records for user messages by ID to replace stale copies deterministically, and resolves namespaces and scopes for all memory operations.

---

## Memory Definition and API

The core memory public API is exposed under `eve/memory`.

### Key Types and Interfaces

- `MemoryDefinition`: The shape required by authors defining a memory slot. It includes:
  - `provider`: The memory provider implementing all logic.
  - `scope`: A resolver for the scope key, often by user principal.
  - Optional `description`, `namespace`, and `visibility` properties.

- `MemoryProvider`: The provider contract has these surfaces:
  - `recall`: Handlers keyed by lifecycle events (e.g. `"turn.started"`) returning durable recalled messages.
  - `capture`: Optional handlers observing turn or compaction completions for analytics or passive aggregation.
  - `tools`: Async function resolving the provider's toolset dynamically, bound to the current memory scope.

- `MemoryScope`: Contains the resolved key, the namespace string, and the scope value.

- `MemoryRecallMessage`: A recalled message with content and optional stable ID for deterministic replacement.

- `MemoryToolsContext`: Context available to memory tools, including the memory scope and turn info.

### Defining and Registering Memory

Use `defineMemory()` to author a memory slot. It marks the memory definition with an internal brand to distinguish authored memory from arbitrary objects.

Example minimal user memory slot in `agent/memory/user.ts`:

```ts
import { defineMemory } from "eve/memory";
import { byPrincipal } from "eve/memory/scope";
import { fileMemory } from "eve/memory/file";

export default defineMemory({
  description: "Remember stable facts and preferences about the caller.",
  provider: fileMemory(),
  scope: byPrincipal,
});
```

The above slot uses the built-in file memory provider and principal-based scoping.

---

## Memory Provider Backends

Eve ships with a modular, backend-agnostic memory provider interface. Several backends implement this interface to persist durable memory documents, each keyed by memory slot scope.

### File Memory Backend

The default memory provider is the *file memory backend* from `eve/memory/file`. It manages one small Markdown document per resolved scope that models durable facts. The document is recalled and present to the language model before each turn and after compactions. Providers expose *save* and *remove* tools for the model to mutate memory content explicitly.

The file memory backend implements:

- Recall on `"turn.started"` returns the recalled document as a single message with a stable ID.
- No automatic capture; the model triggers save/remove via tools.
- Optimistic concurrency control with versioning and detection of write conflicts.
- Enforces limits on document size and entry length (e.g., 4,000 characters recalled, 65,536 bytes stored).

Storage lives in a backend outside the agent sandbox.

### Vercel Blob Backend

The *Vercel Blob* backend, located in `eve/memory/file/backends/vercel-blob.ts`, is a private, object-store-based implementation using Vercel Blob Storage:

- Supports credentials with either a read/write token or OIDC tokens plus store IDs.
- Documents are stored deterministically under prefixes like `eve/memory/file/<scope>/MEMORY.md`.
- Supports conditional writes by matching ETags for concurrency.
- Throws `MemoryDocumentConflictError` on precondition failures or duplicate creates.
- Configuration uses environment variables such as `EVE_MEMORY_BLOB_STORE_ID` and `EVE_MEMORY_BLOB_READ_WRITE_TOKEN`.
- Blob SDK manages token refresh and request-scoped OIDC tokens.

The Vercel blob backend exposes two core async methods:

- `read(input: { key: string, signal?: AbortSignal }): Promise<MemoryDocument | null>`  
  Reads the document content and returns it with the current version.

- `write(input: { key: string, content: string, expectedVersion: string | null, signal?: AbortSignal }): Promise<MemoryDocument>`  
  Writes content conditionally, matching the expected version for concurrency control.

#### Example Use

The backend is typically selected lazily by `fileMemory()` and can be manually instantiated:

```ts
import { vercelBlob } from "eve/memory/file/vercel";

const backend = vercelBlob({
  prefix: "custom/memory",
  token: process.env.BLOB_READ_WRITE_TOKEN,
  storeId: process.env.BLOB_STORE_ID,
  oidcToken: process.env.VERCEL_OIDC_TOKEN, // leave undefined for default OIDC refresh
});
```

If no explicit backend is provided, `fileMemory()` uses the current environment (e.g., `EVE_DEV`, `VERCEL` environment variables) to select between an in-memory backend during local dev and the Vercel Blob in deployed contexts.

### In-memory Backend

For testing or ephemeral contexts, an in-memory backend is available that stores documents in process memory. It loses all content when the process exits.

### Selection Logic

The default file memory backend (`defaultFileMemoryBackend()`) uses environment probes to select:

1. Vercel Blob backend if running on Vercel with configured credentials.
2. In-memory backend if running locally with `EVE_DEV=1`.
3. Throws error prompting explicit backend selection otherwise.

This deferred lazy selection ensures runtime correctness.

---

## Memory Tools and Compilation Integration

Memory slots automatically induce tool modules (e.g., `tools/<slot>.ts`) compiled programmatically from a registered template:

- The compiler selects the memory definition and instantiates its provider tool wrapper under the tools namespace.
- The tool keys are qualified by the slot name (e.g., `user__save_memory`).
- Tool modules integrate seamlessly with dynamic tool resolution and authorization.

This design avoids a separate tool registration system exclusively for memory.

---

## Vercel Setup and Integration

Provisioning and connecting a Vercel Blob store for file memory is automated via CLI commands such as:

```bash
eve add memory/file
eve integration setup file-memory
```

Behind the scenes, Eve interacts with the Vercel CLI API to:

- List and create private Blob stores scoped to the project.
- Connect stores to production, preview, and development environments.
- Set environment variables using `EVE_MEMORY_BLOB_*` prefixes.
- Use OIDC tokens for secure authentication.

The setup verifies that existing stores are reused or repaired if incomplete, avoiding data loss.

---

## Data Flow and Interaction Diagram

```mermaid
graph LR
  NL["Natural Language Space"]
  Agent["Agent Code & Runtime"]
  MemoryDefs["defineMemory() Slots"]
  Compiler["Compiler & Source Graph"]
  Provider["MemoryProvider Interface"]
  FileMemory["fileMemory() Backend"]
  VercelBlob["Vercel Blob Backend"]
  ToolsModule["Tools/<slot>.ts (Programmatic Tool Module)"]
  Runtime["Eve Runtime & Harness"]

  NL --> Agent
  Agent --> MemoryDefs
  MemoryDefs --> Compiler
  Compiler --> ToolsModule
  MemoryDefs --> Provider
  Provider --> FileMemory
  FileMemory --> VercelBlob
  ToolsModule --> Provider
  Runtime --> Provider
```

*This diagram illustrates the path from natural language or authored memory definitions to compiled memory tooling and provider backends, including file system and Vercel Blob storage.*

---

## Detailed Call Sequence for Memory Recall and Save

```mermaid
sequenceDiagram
  participant EveRuntime as "Eve Runtime"
  participant MemoryProvider as "MemoryProvider"
  participant Backend as "Storage Backend"
  participant Turn as "Model Turn"

  Note over EveRuntime: Start turn
  EveRuntime->>MemoryProvider: recall['turn.started'](context)
  MemoryProvider->>Backend: read document (scope key)
  Backend-->>MemoryProvider: document content + version
  MemoryProvider-->>EveRuntime: recall messages

  Note over Turn: Model runs with recalled context

  Note over Turn: Model invokes memory tools
  Turn->>MemoryProvider: saveMemory(content, expectedVersion)
  MemoryProvider->>Backend: conditional write
  Backend-->>MemoryProvider: success or conflict error
  MemoryProvider-->>Turn: success or conflict exception

  Note over EveRuntime: Turn completes
  EveRuntime->>MemoryProvider: capture['turn.completed'](context)
```

---

## Summary Table of Key Concepts

| Concept                        | Description                                                                             | API Location                                         |
|-------------------------------|-----------------------------------------------------------------------------------------|-----------------------------------------------------|
| `defineMemory`                 | Author a memory slot definition with provider, scope, namespace, and visibility.       | `eve/memory/index.ts`                               |
| Memory Provider                | Implements recall, capture, and tools lifecycle hooks for memory.                      | `eve/memory/index.ts`                               |
| File Memory Backend            | A Markdown document per scope, manageable by save/remove tools. Opt. concurrency.      | `eve/memory/file/backend.ts`                        |
| Vercel Blob Backend            | A private object-store backend using Vercel Blob with token or OIDC authentication.    | `eve/memory/file/backends/vercel-blob.ts`          |
| Memory Scope                  | Key representing the trusted identity or group for received memory.                    | `eve/memory/index.ts`                               |
| Provider Tool Module           | Programmatically compiled dynamic tool wrappers per memory slot.                      | Internal canonical template, see compilation flow  |
| Environment Backend Selection  | Lazy backend choice based on environment variables and dev mode.                       | `eve/memory/file/backends/default.ts`               |

---

## Source References

- Memory core API and types: `packages/eve/src/public/memory/index.ts:1-203`  
- FileMemory backend, lazy selection, environment detection:  
  `packages/eve/src/public/memory/file/backends/default.ts:1-71`  
  `packages/eve/src/public/memory/file/backends/default.test.ts:1-170`  
- Vercel Blob backend implementation and tests:  
  `packages/eve/src/public/memory/file/backends/vercel-blob.ts:1-89`  
  `packages/eve/src/public/memory/file/backends/vercel-blob.test.ts:1-126`  
- Compiler integration and memory tools in compiled agent info:  
  `packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts:32-141`  
  `packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts:5-113`  
- Vercel CLI client for file memory provisioning:  
  `packages/eve/src/setup/integrations/file-memory/vercel.ts:1-203`  
  `packages/eve/src/setup/integrations/file-memory/vercel-client.test.ts:1-146`  
- First-class memory foundational design doc:  
  `research/first-class-memory.md:1-154`  
- Documentation for file memory (overview, behavior, provider backends):  
  `docs/memory/file.md:1-157`  

---

# End of 3.6 Memory Providers page

---

# Page: Models & Provider Integration

# Models & Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/eve.svg](.github/assets/eve.svg)
- [README.md](README.md)
- [apps/fixtures/weather-agent/README.md](apps/fixtures/weather-agent/README.md)
- [apps/fixtures/weather-agent/agent/agent.ts](apps/fixtures/weather-agent/agent/agent.ts)
- [docs/reference/typescript-api.md](docs/reference/typescript-api.md)
- [packages/eve/src/cli/dev/tui/tui-prompter.test.ts](packages/eve/src/cli/dev/tui/tui-prompter.test.ts)
- [packages/eve/src/cli/dev/tui/tui-prompter.ts](packages/eve/src/cli/dev/tui/tui-prompter.ts)
- [packages/eve/src/public/models/openai/chatgpt/codex-app-server.test.ts](packages/eve/src/public/models/openai/chatgpt/codex-app-server.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/codex-app-server.ts](packages/eve/src/public/models/openai/chatgpt/codex-app-server.ts)
- [packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts](packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/credential-store.ts](packages/eve/src/public/models/openai/chatgpt/credential-store.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.integration.test.ts](packages/eve/src/public/models/openai/chatgpt/model.integration.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.test.ts](packages/eve/src/public/models/openai/chatgpt/model.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/model.ts](packages/eve/src/public/models/openai/chatgpt/model.ts)
- [packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts](packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/token-broker.ts](packages/eve/src/public/models/openai/chatgpt/token-broker.ts)
- [packages/eve/src/public/models/openai/chatgpt/transport.test.ts](packages/eve/src/public/models/openai/chatgpt/transport.test.ts)
- [packages/eve/src/public/models/openai/chatgpt/transport.ts](packages/eve/src/public/models/openai/chatgpt/transport.ts)
- [packages/eve/src/public/models/openai/index.ts](packages/eve/src/public/models/openai/index.ts)
- [packages/eve/src/setup/ai-gateway-api-key.test.ts](packages/eve/src/setup/ai-gateway-api-key.test.ts)
- [packages/eve/src/setup/ai-gateway-api-key.ts](packages/eve/src/setup/ai-gateway-api-key.ts)
- [packages/eve/src/setup/boxes/apply-ai-gateway-credential.ts](packages/eve/src/setup/boxes/apply-ai-gateway-credential.ts)
- [packages/eve/src/setup/boxes/detect-ai-gateway.ts](packages/eve/src/setup/boxes/detect-ai-gateway.ts)
- [packages/eve/src/setup/boxes/link-project.test.ts](packages/eve/src/setup/boxes/link-project.test.ts)
- [packages/eve/src/setup/boxes/link-project.ts](packages/eve/src/setup/boxes/link-project.ts)
- [packages/eve/src/setup/boxes/resolve-provisioning.ts](packages/eve/src/setup/boxes/resolve-provisioning.ts)
- [packages/eve/src/setup/boxes/select-model.test.ts](packages/eve/src/setup/boxes/select-model.test.ts)
- [packages/eve/src/setup/boxes/select-model.ts](packages/eve/src/setup/boxes/select-model.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.scenario.test.ts](packages/eve/src/setup/flows/chatgpt-auth.scenario.test.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.test.ts](packages/eve/src/setup/flows/chatgpt-auth.test.ts)
- [packages/eve/src/setup/flows/chatgpt-auth.ts](packages/eve/src/setup/flows/chatgpt-auth.ts)
- [packages/eve/src/setup/flows/deploy.ts](packages/eve/src/setup/flows/deploy.ts)
- [packages/eve/src/setup/flows/install-vercel-cli.test.ts](packages/eve/src/setup/flows/install-vercel-cli.test.ts)
- [packages/eve/src/setup/flows/install-vercel-cli.ts](packages/eve/src/setup/flows/install-vercel-cli.ts)
- [packages/eve/src/setup/flows/link.ts](packages/eve/src/setup/flows/link.ts)
- [packages/eve/src/setup/flows/login.ts](packages/eve/src/setup/flows/login.ts)
- [packages/eve/src/setup/vercel-project-api.test.ts](packages/eve/src/setup/vercel-project-api.test.ts)
- [packages/eve/src/setup/vercel-project-api.ts](packages/eve/src/setup/vercel-project-api.ts)
- [packages/eve/src/setup/vercel-project.test.ts](packages/eve/src/setup/vercel-project.test.ts)
- [packages/eve/src/setup/vercel-project.ts](packages/eve/src/setup/vercel-project.ts)
- [packages/eve/src/shared/default-agent-model.ts](packages/eve/src/shared/default-agent-model.ts)
- [packages/eve/test/runtime-agent-graph.test.ts](packages/eve/test/runtime-agent-graph.test.ts)
- [packages/eve/test/scenarios/compile-agent.scenario.test.ts](packages/eve/test/scenarios/compile-agent.scenario.test.ts)
- [packages/eve/test/setup/mock-ai-gateway.ts](packages/eve/test/setup/mock-ai-gateway.ts)

</details>



This page covers the implementation details of model resolution and defaults within the Eve framework, focusing on the Anthropic and OpenAI exports, including the sophisticated ChatGPT/Codex integration. It explains how models are exposed, configured, and managed, details the ChatGPT token broker handling credential storage and transport, and describes AI Gateway integration and Bring Your Own Key (BYOK) support for secure credential handling.

---

## 1. Model Resolution and Defaults

Eve uses a declarative approach to specify AI models available to agents. The agent's model is configured typically in `agent/agent.ts` through the `defineAgent` helper, which accepts a `model` string identifying the AI model, for example:

```ts
import { defineAgent } from "eve";

export default defineAgent({
  model: "openai/gpt-5.6-luna-fast",
});
```
This sets the primary model for the agent's interactions. If this file or the `model` field is omitted, a framework default model (`openai/gpt-5.6-luna-fast`) is applied automatically by the compiler during agent manifest creation [packages/eve/test/scenarios/compile-agent.scenario.test.ts:127-156]().

The model string typically follows the format `<provider>/<model-name>`, such as `openai/gpt-5.6-luna-fast` or `anthropic/claude-opus-4.8`, thereby linking the model resolution to a specific provider implementation.

---

## 2. The Anthropic and OpenAI Model Exports

Eve exposes the Anthropic and OpenAI LLM models through dedicated packages under `/packages/eve/src/public/models/openai` and similar Anthropic directories (Anthropic export specifics are inferred from the general model loading pattern, not detailed explicitly here). The OpenAI export contains several model types including ChatGPT and Codex, with particular attention given to ChatGPT because of the complex credential and token management required.

The OpenAI export surface allows creating model instances programmatically, using factories like `createCodexSubscriptionModel` for Codex models or analogous for ChatGPT. These models are configured with options such as token brokers, fetch clients, and specialized endpoints.

For example, the `createCodexSubscriptionModel` factory takes a model identifier and options including a token broker and fetch implementation, validating and normalizing the supplied model ID:

```ts
const model = createCodexSubscriptionModel(
  { model: "gpt-5.4" },
  {
    broker: fakeBroker(),
    fetch: async () => Response.json({ ok: true }),
  },
);
```
This model exposes provider-specific capabilities like disabling response storage or converting prompts as per backend requirements [packages/eve/src/public/models/openai/chatgpt/model.test.ts:8-177]().

Key points:
- Anthropic and OpenAI exports are integrated through consistent interfaces.
- Models are normalized to canonical IDs.
- OpenAI's Codex model requires a token broker and transforms input/outputs for its response APIs.

---

## 3. ChatGPT / Codex Model Integration

### 3.1 Model Factory and Token Broker

The ChatGPT and Codex implementations are tied closely to token brokerage to support secure, efficient, and user-friendly credential management.

- **CodexTokenBroker**: Central to this integration is the `CodexTokenBroker` interface and the `createCodexTokenBroker` factory, responsible for obtaining tokens from either a Codex application server or fallback Eve credential storage. It manages token caching, forced refresh on rejection, and state introspection.

- The broker maintains state describing whether credentials are ready, signed out, reauthentication required, or unavailable due to errors. It also tracks the current credential owner as either `"codex"` or `"eve"` depending on which token source is in use.

- It exposes:
  - `getToken({ reason })`: to retrieve the current access token.
  - `refreshState()`: to asynchronously update internal authentication state.
  - `state()`: synchronously returns current state.
  - `credentialOwner()`: returns current token source owner.

- The token broker prioritizes Codex credentials, falling back to Eve's store if the Codex binary is missing, and it caches fresh tokens for reuse [packages/eve/src/public/models/openai/chatgpt/token-broker.ts:1-147](), [packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts:41-173]().

---

### 3.2 Credential Store for ChatGPT

- The **ChatGPT credential store** persists refresh tokens securely, leveraging OS-secret storage via the `just-secrets` package. It maintains a "warm" in-memory access token alongside persisted refresh tokens for efficiency.

- Implements read, resolveToken, and update methods for credentials adhering to `ChatGptCredentialStore` interface.

- Handles legacy plaintext files by removing them upon upgrades and enforces locking semantics during update operations to avoid concurrent corruption.

- Provides robust error handling for invalid stored sessions, token expiry, and rotation.

- Requests new tokens on-demand via OAuth refresh flows using stored refresh tokens.

- This store serves as one source of truth for the token broker fallback mechanism [packages/eve/src/public/models/openai/chatgpt/credential-store.ts:1-189](), [packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts:54-170]().

---

### 3.3 Authentication and Login Flows

The authentication flow for ChatGPT credentials is orchestrated by the `ensureChatGptAuth` function, which:

- Checks the broker's current state; if not ready, determines the credential owner.

- If Codex owns credentials, attempts `codex login` as a subprocess, streaming output through the provided logger, with built-in abort on signals or timeout.

- If Codex binary is missing or login fails, falls back on Eve credentials, invoking browser or device code OAuth login flows as appropriate to environment (headless or interactive).

- Updates the credential store upon successful sign-in, verifying readiness by re-querying the broker state.

- Handles error cases including locked OS stores, malformed sessions, and login cancellation.

- Utilizes local HTTP server to capture OAuth callbacks during browser login and supports manual device code login for headless scenarios.

This flow is implemented with robust concurrency control, timeout handling, and logging, ensuring smooth user experience during agent provisioning or credential refresh [packages/eve/src/setup/flows/chatgpt-auth.ts:1-181](), [packages/eve/src/setup/flows/chatgpt-auth.test.ts:1-182]().

---

## 4. Provider Transports and API Gateway Configuration

Eve supports multiple AI providers through a layered transport system, where each provider export connects the model interface with transport methods that relay requests and responses.

- The ChatGPT/Codex model sends requests through various HTTP fetch wrappers supporting token injection and special endpoint routing (e.g., the Codex backend API).

- AI Gateway integration supports centralized provisioning and API key management, allowing:

  - Outbound traffic routing to supported providers under an AI gateway.

  - BYOK (Bring Your Own Key) configuration enabling secure, user-managed API keys to be used instead of shared or embedded credentials.

- User credentials and token brokering cooperate with transport layers, ensuring authorization headers or tokens are transparently attached.

- The credential store and token broker are pluggable to surface various auth mechanisms for new or extended providers.

While the explicit lower-level transport code and AI Gateway setup details are outside the shown excerpts, the provided token broker, credential store, and login flows form the core building blocks for these integrations, ensuring secure, reusable credential usage [packages/eve/src/public/models/openai/chatgpt/transport.ts]() (not fully shown).

---

## 5. Data Flow and Component Interaction

Below is a high-level data flow and entity mapping diagram bridging the natural language concepts (e.g., "ChatGPT model") to the code entities handling them:

### Diagram: System Overview - Model & Provider Integration

```mermaid
flowchart TB
  NL_ChatGPT["Natural Language: ChatGPT Model"]
  NL_Codex["Natural Language: Codex Model"]
  NL_CredentialStore["Natural Language: Credential Store"]
  NL_TokenBroker["Natural Language: Token Broker"]
  NL_AuthFlow["Natural Language: Auth Login Flow (OAuth, Device, Codex Login)"]
  NL_ProviderTransport["Natural Language: Provider HTTP Transport"]

  Code_ModelFactory["Code: createCodexSubscriptionModel()\ncreateCodexTokenBroker()"]
  Code_TokenBroker["Code: CodexTokenBroker (token-broker.ts)"]
  Code_CredentialStore["Code: createChatGptCredentialStore() (credential-store.ts)"]
  Code_AuthFlow["Code: ensureChatGptAuth() (chatgpt-auth.ts)"]
  Code_Transport["Code: chatgpt/transport.ts (fetch wrappers)"]

  NL_ChatGPT --> Code_ModelFactory
  NL_Codex --> Code_ModelFactory
  NL_TokenBroker --> Code_TokenBroker
  NL_CredentialStore --> Code_CredentialStore
  NL_AuthFlow --> Code_AuthFlow
  NL_ProviderTransport --> Code_Transport

  Code_ModelFactory --> Code_TokenBroker
  Code_TokenBroker --> Code_CredentialStore
  Code_AuthFlow --> Code_TokenBroker
  Code_AuthFlow --> Code_CredentialStore
  Code_ModelFactory --> Code_Transport
```

**Explanation:**

- The natural language concepts of "ChatGPT / Codex Model" are realized in code by the `createCodexSubscriptionModel` and `createCodexTokenBroker` functions.

- The `CodexTokenBroker` manages token state and fetches tokens from user credential storage (`createChatGptCredentialStore`) or Codex app server (not shown in detail).

- The `ensureChatGptAuth` flow orchestrates authentication steps and updates broker and store accordingly.

- The provider HTTP transport layer handles sending requests with valid tokens to the AI provider endpoints.

Sources:  
`packages/eve/src/public/models/openai/chatgpt/token-broker.ts`[1-147](),  
`packages/eve/src/public/models/openai/chatgpt/credential-store.ts`[1-189](),  
`packages/eve/src/setup/flows/chatgpt-auth.ts`[1-181](),  
`packages/eve/src/public/models/openai/chatgpt/model.test.ts`[8-177](),  
`packages/eve/src/public/models/openai/chatgpt/transport.ts`()

---

## 6. Model Defaults Within Agent Compilation

If the `agent.ts` file does not define a model, the compiler for Eve falls back to a default model ID (`openai/gpt-5.6-luna-fast`). This is ensured during agent compilation where the manifest creation stage inserts default configurations under the framework ownership, guaranteeing agents always have a valid model attached for execution.

This fallback behavior is implemented in the compiler test scenario demonstrating:

- Absence of `agent.ts` yields default model config.

- A present but incomplete `agent.mjs` without a `model` field triggers a compile error.

This incentivizes explicit model declaration and smooth developer experience by sensible defaults [packages/eve/test/scenarios/compile-agent.scenario.test.ts:127-156]().

---

## 7. AI Gateway and BYOK (Bring Your Own Key)

Though the detailed code for AI Gateway and BYOK configuration is not shown explicitly in the excerpts, Eve provides mechanisms to:

- Detect AI Gateway usage and associated API key provisioning dynamically during setup flows.

- Allow users to supply their own keys (BYOK), configuring transports and credential providers accordingly so that agent queries are authenticated as per user keys while maintaining integration with the brokerage and caching system.

- This ensures scalability, security, and user control over tokens.

These capabilities are critical for enterprise deployments and Vercel platform provisioning.

---

## Summary Table of Key Classes & Functions

| Entity                      | Location / Symbol                   | Role/Description                                 |
|-----------------------------|-----------------------------------|-------------------------------------------------|
| `defineAgent`                | public API (`eve` package)         | Agent model configuration entrypoint            |
| `createCodexSubscriptionModel` | `public/models/openai/chatgpt/model.ts` | Codex specific model factory                      |
| `createCodexTokenBroker`     | `public/models/openai/chatgpt/token-broker.ts` | Token broker managing Codex/Eve credentials      |
| `createChatGptCredentialStore` | `public/models/openai/chatgpt/credential-store.ts` | Secure persistence of refresh tokens             |
| `ensureChatGptAuth`          | `setup/flows/chatgpt-auth.ts`      | Orchestrates ChatGPT credential login flows       |
| Model Defaults               | Compiler (`test/suite`)              | Implements default agent model assignment         |

---

# Additional Notes

- Model resolution is tightly integrated with the Eve filesystem-first philosophy where `agent/agent.ts` plays the role of the manifest root for model specification.

- The ChatGPT/Codex integration has advanced credential handling to juggle both local OS stores and external Codex app servers, allowing dynamic adaptation to environment capabilities.

- The token broker pattern used is a reusable robust abstraction for asynchronous token resolution, refresh, and error state management.

- Extensive testing in various scenarios (unit and integration) validate the resilient behavior of token caching, credential falling back, and auth state transitions.

---

# References and Sources

- Agent model defaulting and compilation logic:  
  `packages/eve/test/scenarios/compile-agent.scenario.test.ts:127-156`  
  `README.md:12-29`  

- ChatGPT token broker internals and integration tests:  
  `packages/eve/src/public/models/openai/chatgpt/token-broker.ts:1-147`  
  `packages/eve/src/public/models/openai/chatgpt/token-broker.test.ts:41-173`

- ChatGPT credential store and scenarios:  
  `packages/eve/src/public/models/openai/chatgpt/credential-store.ts:1-189`  
  `packages/eve/src/public/models/openai/chatgpt/credential-store.scenario.test.ts:54-170`

- Authentication flow for ChatGPT:  
  `packages/eve/src/setup/flows/chatgpt-auth.ts:1-181`  
  `packages/eve/src/setup/flows/chatgpt-auth.test.ts:1-182`

- Codex model behavior and prompt shaping:  
  `packages/eve/src/public/models/openai/chatgpt/model.test.ts:8-177`

- Model Factory Exports in `eve` package:  
  `docs/reference/typescript-api.md:12-55`

- Transport details and AI Gateway/ BYOK (partial):  
  `packages/eve/src/public/models/openai/chatgpt/transport.ts`()

---

This detailed treatment explains the core components of Eve's model and provider integration, equipping developers to understand the intricate connections between high-level model selection, secure credential management, token brokerage, and the implementation of provider-specific model behaviors within Eve's durable AI agent framework.

---

# Page: Extensions & Self-Modification

# Extensions & Self-Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions.md](docs/extensions.md)
- [e2e/fixtures/agent-self-modification/README.md](e2e/fixtures/agent-self-modification/README.md)
- [e2e/fixtures/agent-self-modification/evals/self-modification/harness.ts](e2e/fixtures/agent-self-modification/evals/self-modification/harness.ts)
- [e2e/fixtures/agent-self-modification/evals/self-modification/offer-repair.eval.ts](e2e/fixtures/agent-self-modification/evals/self-modification/offer-repair.eval.ts)
- [e2e/fixtures/agent-subagents/agent/subagents/self-modification/agent.ts](e2e/fixtures/agent-subagents/agent/subagents/self-modification/agent.ts)
- [e2e/fixtures/agent-subagents/agent/subagents/self-modification/instructions.md](e2e/fixtures/agent-subagents/agent/subagents/self-modification/instructions.md)
- [e2e/fixtures/agent-subagents/evals/self-modification/add-capability.eval.ts](e2e/fixtures/agent-subagents/evals/self-modification/add-capability.eval.ts)
- [e2e/fixtures/agent-subagents/evals/self-modification/add-reusable-action.eval.ts](e2e/fixtures/agent-subagents/evals/self-modification/add-reusable-action.eval.ts)
- [e2e/fixtures/agent-subagents/evals/self-modification/connect-capability.eval.ts](e2e/fixtures/agent-subagents/evals/self-modification/connect-capability.eval.ts)
- [e2e/fixtures/agent-subagents/evals/self-modification/enable-capability.eval.ts](e2e/fixtures/agent-subagents/evals/self-modification/enable-capability.eval.ts)
- [e2e/fixtures/agent-subagents/evals/self-modification/install-capability.eval.ts](e2e/fixtures/agent-subagents/evals/self-modification/install-capability.eval.ts)
- [packages/eve-self-modification/.gitignore](packages/eve-self-modification/.gitignore)
- [packages/eve-self-modification/README.md](packages/eve-self-modification/README.md)
- [packages/eve-self-modification/extension/extension.ts](packages/eve-self-modification/extension/extension.ts)
- [packages/eve-self-modification/src/agent.ts](packages/eve-self-modification/src/agent.ts)
- [packages/eve-self-modification/src/sandbox.ts](packages/eve-self-modification/src/sandbox.ts)
- [packages/eve-self-modification/tsconfig.json](packages/eve-self-modification/tsconfig.json)
- [packages/eve-self-modification/tsconfig.scaffold.json](packages/eve-self-modification/tsconfig.scaffold.json)
- [packages/eve-self-modification/turbo.json](packages/eve-self-modification/turbo.json)
- [packages/eve/src/compiler/extension-compatibility.ts](packages/eve/src/compiler/extension-compatibility.ts)
- [packages/eve/src/compiler/normalize-manifest.ts](packages/eve/src/compiler/normalize-manifest.ts)
- [packages/eve/src/discover/agent.integration.test.ts](packages/eve/src/discover/agent.integration.test.ts)
- [packages/eve/src/discover/discover-agent.ts](packages/eve/src/discover/discover-agent.ts)
- [packages/eve/src/discover/extensions.test.ts](packages/eve/src/discover/extensions.test.ts)
- [packages/eve/src/discover/extensions.ts](packages/eve/src/discover/extensions.ts)
- [packages/eve/src/internal/nitro/host/extension-capability-requirements.ts](packages/eve/src/internal/nitro/host/extension-capability-requirements.ts)
- [packages/eve/src/self-modification/agent.test.ts](packages/eve/src/self-modification/agent.test.ts)
- [packages/eve/src/self-modification/agent.ts](packages/eve/src/self-modification/agent.ts)
- [packages/eve/src/self-modification/config.test.ts](packages/eve/src/self-modification/config.test.ts)
- [packages/eve/src/self-modification/config.ts](packages/eve/src/self-modification/config.ts)
- [packages/eve/src/self-modification/edit-file.test.ts](packages/eve/src/self-modification/edit-file.test.ts)
- [packages/eve/src/self-modification/extension/extension.ts](packages/eve/src/self-modification/extension/extension.ts)
- [packages/eve/src/self-modification/extension/instructions.ts](packages/eve/src/self-modification/extension/instructions.ts)
- [packages/eve/src/self-modification/extension/tools/edit_file.ts](packages/eve/src/self-modification/extension/tools/edit_file.ts)
- [packages/eve/src/self-modification/filesystem.ts](packages/eve/src/self-modification/filesystem.ts)
- [packages/eve/src/self-modification/package-consumption.scenario.test.ts](packages/eve/src/self-modification/package-consumption.scenario.test.ts)
- [packages/eve/src/self-modification/sandbox.integration.test.ts](packages/eve/src/self-modification/sandbox.integration.test.ts)
- [packages/eve/src/self-modification/sandbox.test.ts](packages/eve/src/self-modification/sandbox.test.ts)
- [packages/eve/src/self-modification/setup.test.ts](packages/eve/src/self-modification/setup.test.ts)
- [packages/eve/src/self-modification/setup.ts](packages/eve/src/self-modification/setup.ts)
- [packages/eve/src/setup/integrations/self-modification/setup.test.ts](packages/eve/src/setup/integrations/self-modification/setup.test.ts)
- [packages/eve/src/setup/integrations/self-modification/setup.ts](packages/eve/src/setup/integrations/self-modification/setup.ts)
- [packages/eve/src/setup/scaffold/create/extension.ts](packages/eve/src/setup/scaffold/create/extension.ts)
- [packages/eve/src/shared/extension-package-contract.ts](packages/eve/src/shared/extension-package-contract.ts)
- [packages/eve/test/scenarios/mounted-extension-installed.scenario.test.ts](packages/eve/test/scenarios/mounted-extension-installed.scenario.test.ts)
- [scripts/extension-contracts/configuration.mjs](scripts/extension-contracts/configuration.mjs)

</details>



This page covers the implementation and design details of the **Eve extension package contract and compatibility reports**, the **discovery and mounting of extensions**, and the **`@eve/self-modification` extension** that empowers an Eve agent to inspect, edit, install, and repair its own capabilities. This leaf page thoroughly examines the data flow, key classes/functions, extension lifecycle, compatibility versioning, and the special self-modifying subagent that runs inside the Eve ecosystem.

---

## 1. Extension Package Contract and Compatibility

### Overview

Extensions in Eve package reusable agent capabilities such as tools, channels, connections, skills, schedules, subagents, instructions, and hooks. Each extension is a standalone npm or monorepo package authored with the same filesystem conventions as an agent but scoped to contribute capabilities that agents consume through mounting.

To maintain forward and backward compatibility, extensions declare and record their capability contract versions and compatibility information. This metadata supports version validation during compilation and runtime.

---

### Extension Compatibility Manifest

- The compatibility manifest identifies the extension with a stable kind `"eve-extension"` and a current format version `2`.
- It enumerates capability contracts (extension, tool, dynamicTool, channel, schedule, subagent, connection, hook, memory, instrumentation, sandbox, and instructions), each with:
  - The current version number.
  - Lists of supported older contract versions.
  - A mapping of dropped versions with migration notes.

---

### Files, Constants, and Data

- `EXTENSION_COMPATIBILITY_MANIFEST_FILENAME = "_manifest.json"`: The file written at the root of an extension's dist tree containing compatibility metadata.
- Contracts are defined as objects, e.g., the `tool` contract is currently at version 44 and supports numerous previous versions with detailed notes on dropped or migrated features.

---

### Key Code

The compatibility contracts and manifest format are defined in [packages/eve/src/compiler/extension-compatibility.ts:1-117]().

---

### Extension Contract Validation and Usage

- During build, compatibility is verified against these contracts.
- Consumers (agents) check compatibility to safely consume different extension versions.
- This supports evolving APIs without breaking backward compatibility abruptly.

---

### Mermaid Diagram: Extension Package Compatibility Contract

```mermaid
classDiagram
  class ExtensionCapabilityContract {
    +current: number
    +supported: number[]
    +dropped: Record<number,string>
  }

  class ExtensionCompatibilityManifest {
    +kind = "eve-extension"
    +formatVersion = 2
    +contracts: Map<string, ExtensionCapabilityContract>
  }

  ExtensionCompatibilityManifest o-- ExtensionCapabilityContract : "contains"

  note right of ExtensionCompatibilityManifest
    Compatibility manifest file "_manifest.json" stores
    contracts for extension capabilities like tools, channels, hooks.
  end note
```

Sources: `packages/eve/src/compiler/extension-compatibility.ts:1-117`


---

## 2. Mounted Extensions Discovery

### Extension Authoring

Extensions mirror agent structure but provide reusable capability sets. Authors create extension packages with `npx eve@latest extension init <name>` to scaffold a package with:

- `extension/extension.ts`: Exports `defineExtension` handle, optionally with configuration schema.
- Capability slots identical to agent slots: `tools/`, `channels/`, `connections/`, `skills/`, `schedules/`, `subagents/`, `instructions/`, `hooks/`, etc.
- Subagents inside extensions behave like isolated agents mounted under an internal namespace.
- Shared code resides under `extension/lib/`.

Example structure:

```
@acme/crm/
  package.json
  extension/
    extension.ts       <-- exports defineExtension with optional config
    tools/search.ts
    channels/webhook.ts
    connections/api.ts
    skills/triage/SKILL.md
    schedules/sync.ts
    subagents/reviewer/agent.ts
    instructions.md
    hooks/audit.ts
    lib/http.ts
```

---

### Extension Mounting

- Agents consume extensions by declaring them as dependencies and mounting them.
- Mounting applies a namespace prefix to extension capabilities to avoid name collisions (e.g., `crm__search`).
- The mount factory manages loading the extension's compiled dist tree and applies configuration.

---

### Configuration and Contributions

- Extensions may export a Zod-based config schema for consumers to provide validated configuration.
- Tools, channels, and other contributions receive configuration via imported extension handles.
- State defined via `defineState` is scoped per extension avoiding cross-collision.

---

### Building Extensions

- The command `eve extension build` compiles the extension into an agent-shaped dist tree under `dist/extension`, copies skill assets, emits declarations, and records the versioned compatibility manifest.
- Consumers only install the built package, not TypeScript sources.

---

### Key Code and Examples

- Extension authoring and conventions: [docs/extensions.md:6-159]()
- Build and compatibility metadata: [packages/eve/src/internal/nitro/host/build-extension.js](not fully shown)
- Mounting is part of the compilation and runtime resolution of extension subgraphs: see [compileAgentManifest()](packages/eve/src/compiler/normalize-manifest.ts:125-153) for source composition including extensions.

---

### Mermaid Diagram: Extension Contribution and Mounting Flow

```mermaid
graph TD
  A[Extension Package] -->|Defines| B[extension/extension.ts]
  A -->|Provides| C[tools/, channels/, skills/, subagents/]
  B --> D[defineExtension(config?)]
  C -->|Consume Config| D
  D -->|Build| E[dist/extension/_manifest.json]
  F[Agent] -->|Mounts| A
  F -->|Namespace Prefix| G[crm__* capabilities]
  F -->|Uses| H[Mounted Extension Contributions]
  
  note right of G
    Prefixes added by mount factory
  end note

  note left of E
    Compatibility manifest for contract checks
  end note
```

Sources: `docs/extensions.md:6-159`, `packages/eve/src/compiler/normalize-manifest.ts:125-153`

---

## 3. The `@eve/self-modification` Extension

### Purpose

`@eve/self-modification` provides a core subagent that enables the agent to:

- Edit its source code and authored tools.
- Add or install new capabilities by interacting with the Eve registry.
- Repair broken or failing tools and capabilities.
- Support both local (development) and deployed (production) modes with different operational policies.

This extension is loaded and activated as a dynamic subagent inside the main agent.

---

### Self-Modification Agent Definition

- Defined via `defineSelfModificationAgent()` factory which returns a `defineDynamic` dynamic subagent.
- Configures the subagent's model (default `"anthropic/claude-sonnet-5"`) and reasoning effort.
- Resolves differently based on environment mode (`local` or `deployed`).

---

#### Mode Handling

- **Local mode:** 
  - Allows unrestricted editing directly in `/source`.
  - Supports synchronous edits: reading and writing files.
  - Useful during development with local file system access.
- **Deployed mode:**
  - Read-only `/source` backed by a GitHub repository with pull-request workflows.
  - Requires GitHub connector credentials and authorization checks.
  - Source changes must be published via draft pull requests.
  - Restrictions on authorization and editing via the configured policies.

---

### Delegation and Reasoning

The subagent's description guides model reasoning through instructions such as:

- Delegate source modifications only by referencing exact tool or skill identifiers.
- Persistent changes inferred from conversation context invoke source edits.
- Treat named installation and capability extension requests by searching Eve's registry and installing if available.
- Offer task repair and debugging only after explicit user confirmation.
- Resolve ambiguous follow-ups contextually and ask clarifying questions as needed.
- Changes take effect only after explicit reload or redeployment.

These rules are combined into a multi-section description string concatenated in `renderDescription()`.

---

### Dynamic Event Resolution

The subagent listens to:

- `"session.started"`
- `"turn.started"`

Upon these events, it triggers the dynamic resolution to supply the self-modification agent definition or return `null` if conditions aren't met (e.g., missing credentials on deployed).

---

### Configuration and Credential Checks

- Reads self-modification config resolved via `resolveSelfModificationConfig()`.
- Checks GitHub PAT credential availability in deployed mode.
- Calls an optional `authorize` function to validate channel and principal access.

---

### Key Code

- Implementation of the subagent: [packages/eve/src/self-modification/agent.ts:1-116]()
- Configuration resolver and mode: [packages/eve/src/self-modification/config.ts](not shown here)
- Credentials and helpers: [packages/eve/src/self-modification/credentials.ts](not shown here)
- Tests demonstrate reasoning forwarding and repair delegation behavior [packages/eve/src/self-modification/agent.test.ts:1-53]().

---

### Self-Modification Extension Instructions

- A rich set of authored instructions for the self-modification subagent define operational rules on how to handle source code reading, writing, registry searches, tooling conventions, environment differences (local vs deployed), and reporting requirements.
- These instructions are authored in a readable markdown-like style under `extension/instructions.ts`.
- Key points:
  - Source is mounted read-write at `/source`.
  - Edits use a specialized `selfmod__edit_file` tool to ensure safe patch semantics.
  - New reusable features must be authored as Eve tools under `/source/tools`.
  - Registry integration commands are run separately from source file edits.
  - Documentation is accessible at `/eve-docs` and should be consulted cautiously.
  - Deploy mode uses a disposable workspace and draft PR flow.

Source: [packages/eve/src/self-modification/extension/instructions.ts:1-136]()

---

### Self-Modification Setup and Deployment

- Setup during agent initialization scaffolds configuration for either **local** or **deployed** modes.
- For deployed:
  - Requires GitHub repo owner, name, directory, branch.
  - Creates or attaches a Vercel GitHub connector.
  - Writes guarded configuration files with authorization rules based on OIDC credentials.
- Local mode enables safe local development without complex infrastructure.
- Setup interfaces use interactive CLI prompts with validations.
- Setup code is mainly in [packages/eve/src/self-modification/setup.ts:1-177]() and [packages/eve/src/setup/integrations/self-modification/setup.ts:1-182]().

---

### Mermaid Diagram: Self-Modification Subagent Mode Resolution

```mermaid
flowchart TD
  Start["Event: session.started or turn.started"] --> GetConfig[resolveSelfModificationConfig(config)]
  GetConfig --> DecideMode[resolveSelfModificationMode(config)]
  
  subgraph LocalMode ["Local Mode"]
    DecideMode -->|mode == "local"| DefineLocal[defineAgent with local permissions]
  end
  
  subgraph DeployedMode ["Deployed Mode"]
    DecideMode -->|mode == "deployed"| CheckCreds[hasGitHubCredential()]
    CheckCreds -->|false| ReturnNull1[return null]
    CheckCreds -->|true| AuthorizeChannel[config.deployed.authorize(channel, principal)]
    AuthorizeChannel -->|reject| ReturnNull2[return null]
    AuthorizeChannel -->|accept| DefineDeployed[defineAgent with deployed permissions]
  end
  
  DefineLocal --> ReturnAgent[return defined agent]
  DefineDeployed --> ReturnAgent
  ReturnNull1 --> End["No self-modification agent active"]
  ReturnNull2 --> End
  ReturnAgent --> End
```

Sources: `packages/eve/src/self-modification/agent.ts:1-117`

---

## 4. Data Flow Summary

### High-Level Flow

1. **Extension authoring** involves creating a package with defined contribution types and optional configuration data.
2. **Extension building** compiles sources into a consumable dist with a compatibility manifest ensuring safe usage.
3. At **agent compile time**, extensions are discovered and composed into the agent manifest with isolated namespaces.
4. The **self-modification dynamic subagent** activates on session or turn start events, consulting mode & authorization.
5. The subagent awaits commands to edit source, add capabilities, or repair itself, using specialized tools and registry queries.
6. Changes in local development affect source immediately; deployed mode uses a GitHub PR workflow with review.
7. Setup enables a smooth transition from local-only editing to scalable deployed self-modification with security policies.

---

### Mermaid Diagram: Natural Language to Code Entity Bridge — Extensions

```mermaid
graph LR
  NL_ExtensionAuthoring["Natural Language: Provide reusable agent capabilities in packages"]
  Code_extensionDefine["Code: defineExtension() in extension/extension.ts"]
  Code_ToolDefine["Code: defineTool() under extension/tools/"]
  Code_SubagentDefine["Code: defineAgent() or defineDynamic() under extension/subagents/*"]
  Code_ExtensionBuild["Code: eve extension build"]
  Manifest_Compatibility["File: _manifest.json (compatibility metadata)"]
  AgentRuntime["Runtime: Agent mounts extension under namespace"]
  
  NL_ExtensionAuthoring --> Code_extensionDefine --> Code_ToolDefine
  Code_ToolDefine --> Code_SubagentDefine
  Code_extensionDefine --> Code_ExtensionBuild --> Manifest_Compatibility
  Manifest_Compatibility --> AgentRuntime
  AgentRuntime -->|Uses| Code_SubagentDefine
```

Sources: `docs/extensions.md:6-159`, `packages/eve/src/compiler/extension-compatibility.ts:1-117`

---

### Mermaid Diagram: Natural Language to Code Entity Bridge — Self-Modification

```mermaid
graph LR
  NL_ChangeRequest["Natural Language: User requests agent to change itself or add capabilities"]
  SubagentResolve["defineSelfModificationAgent() [packages/eve/src/self-modification/agent.ts]"]
  ModeResolution["resolveSelfModificationMode() & resolveSelfModificationConfig()"]
  CredentialCheck["hasGitHubCredential() (for deployed)"]
  Configuration["SelfModificationConfig via config.ts"]
  DynamicEvents["Dynamic events: session.started, turn.started"]
  Instructions["Instructions for editing & registry: instructions.ts"]
  SetupFlow["Setup scripts & CLI (--setup integration)"]
  
  NL_ChangeRequest -->|Triggers| DynamicEvents
  DynamicEvents --> SubagentResolve
  SubagentResolve --> ModeResolution
  ModeResolution --> CredentialCheck
  SubagentResolve --> Configuration
  SubagentResolve --> Instructions
  SetupFlow --> Configuration
```

Sources: `packages/eve/src/self-modification/agent.ts:1-117`, `packages/eve/src/self-modification/extension/instructions.ts:1-137`, `packages/eve/src/self-modification/setup.ts:1-177`

---

## Summary

This page has explained:

- The **extension package contract and compatibility reports**, crucial to managing API evolution across reusable Eve capability packages.
- The **discovery, authoring conventions, configuration, and mounting** of mounted extensions that contribute tools, channels, and subagents.
- The **`@eve/self-modification` extension**, a powerful special subagent that enables an Eve agent to introspect, edit, and self-grow its abilities safely in both development and production environments.
- The **setup flow** involving configuration generation, Vercel GitHub connectors, and secured authorization policies.
- Key functions, classes, and workflows with explicit code citations and detailed mermaid diagrams bridging how natural language concepts map directly to core code entities.

This establishes a firm technical foundation to build, extend, debug, and operate Eve agents with extensible, self-modifying capabilities.

---

# References and Sources

- `packages/eve/src/compiler/extension-compatibility.ts:1-117`
- `docs/extensions.md:6-159`
- `packages/eve/src/self-modification/agent.ts:1-117`
- `packages/eve/src/self-modification/agent.test.ts:1-53`
- `packages/eve/src/self-modification/extension/instructions.ts:1-137`
- `packages/eve/src/self-modification/setup.ts:1-177`
- `packages/eve/src/setup/integrations/self-modification/setup.ts:1-182`
- `packages/eve/src/compiler/normalize-manifest.ts:125-153`
- `packages/eve/src/internal/nitro/host/build-extension.js` (partially referenced)
- `packages/eve/src/discover/extensions.ts` (implied)

---

# Page: Framework Integrations & Deployment

# Framework Integrations & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frameworks/README.md](apps/frameworks/README.md)
- [apps/frameworks/next-multi-agent/README.md](apps/frameworks/next-multi-agent/README.md)
- [apps/frameworks/next-multi-agent/next.config.ts](apps/frameworks/next-multi-agent/next.config.ts)
- [apps/frameworks/next/README.md](apps/frameworks/next/README.md)
- [docs/guides/deployment/vercel.mdx](docs/guides/deployment/vercel.mdx)
- [docs/guides/frontend/nextjs.mdx](docs/guides/frontend/nextjs.mdx)
- [packages/eve/src/internal/vercel-agent-summary.ts](packages/eve/src/internal/vercel-agent-summary.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts](packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.ts](packages/eve/src/internal/vercel/build-agent-workspace.ts)
- [packages/eve/src/internal/vercel/eve-service-contribution.ts](packages/eve/src/internal/vercel/eve-service-contribution.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.test.ts](packages/eve/src/internal/vercel/vercel-services-config.test.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.ts](packages/eve/src/internal/vercel/vercel-services-config.ts)
- [packages/eve/src/public/next/index.integration.test.ts](packages/eve/src/public/next/index.integration.test.ts)
- [packages/eve/src/public/next/index.test.ts](packages/eve/src/public/next/index.test.ts)
- [packages/eve/src/public/next/index.ts](packages/eve/src/public/next/index.ts)
- [packages/eve/src/public/next/server.integration.test.ts](packages/eve/src/public/next/server.integration.test.ts)
- [packages/eve/src/public/next/server.ts](packages/eve/src/public/next/server.ts)
- [packages/eve/src/public/next/vercel-output-config.ts](packages/eve/src/public/next/vercel-output-config.ts)
- [packages/eve/src/public/vercel/index.integration.test.ts](packages/eve/src/public/vercel/index.integration.test.ts)
- [packages/eve/src/public/vercel/index.ts](packages/eve/src/public/vercel/index.ts)
- [packages/eve/src/shared/vercel-services.integration.test.ts](packages/eve/src/shared/vercel-services.integration.test.ts)
- [packages/eve/src/shared/vercel-services.test.ts](packages/eve/src/shared/vercel-services.test.ts)
- [packages/eve/src/shared/vercel-services.ts](packages/eve/src/shared/vercel-services.ts)

</details>



Eve is designed to be framework-agnostic at its core but provides deep, first-class integrations for modern web frameworks and deployment platforms [docs/guides/frontend/nextjs.mdx:6-7](). These integrations allow developers to embed AI agent capabilities directly into frontend applications, share state between the UI and the agent, and deploy both as a unified unit on platforms like Vercel [docs/guides/deployment/vercel.mdx:6-7]().

The integration and deployment layer focuses on three core areas:
1.  **Frontend Framework Bindings**: Wiring the Eve compiler and runtime into frameworks like Next.js, Nuxt, and SvelteKit via `withEve()` [packages/eve/src/public/next/index.ts:44-64]() and Vite plugins.
2.  **Client-Side Reactivity**: Providing hooks and stores like `useEveAgent()` to interact with durable agent sessions from the UI [docs/guides/frontend/nextjs.mdx:6-7]().
3.  **Deployment Primitives**: Handling the specialized requirements of hosting multi-agent workspaces and custom service graphs via Vercel's Build Output API and `eve deploy` [docs/guides/deployment/vercel.mdx:6-7]().

### Unified Integration Architecture

The following diagram illustrates how framework integrations bridge filesystem-based agent definitions to code entities and runtime structures.

**Figure 1: Framework to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Authoring)"
        A["agent/instructions.md"]
        B["agent/skills/*.md"]
    end

    subgraph "Framework Integration Space"
        C["useEveAgent()"]
        D["Local Dev Proxy"]
        E["withEve()"]
    end

    subgraph "Code Entity Space (Internal)"
        F["AgentRuntime"]
        G["Harness"]
        H["Compiled Manifest"]
        I["Nitro / Rolldown Bundle"]
    end

    A -->|Discovered by| E
    B -->|Compiled to| H
    E -->|Configures| D
    C -->|Communicates via| D
    D -->|Proxies to| F
    F -->|Executes| G
    G -->|Reads| H
    E -->|Triggers| I
```
Sources: [docs/guides/frontend/nextjs.mdx:6-23](), [packages/eve/src/public/next/index.ts:44-64]()

---

## Next.js Integration

Next.js serves as a primary target for Eve integrations. The `eve/next` module provides the `withEve()` higher-order function to wrap `next.config.ts`, managing local dev proxy rewrites and automatically generating Vercel Build Output configurations for single or multi-agent projects [docs/guides/frontend/nextjs.mdx:6-23](). Client-side components consume these mounted routes seamlessly using `useEveAgent()`, eliminating CORS configuration overhead [docs/guides/frontend/nextjs.mdx:6-7]().

For details, see [Next.js Integration](#4.1).

Sources: [docs/guides/frontend/nextjs.mdx:6-23](), [packages/eve/src/public/next/index.ts:44-64]()

---

## Nuxt & SvelteKit Integrations

For Vue and Svelte ecosystems, Eve provides dedicated modules (`eve/nuxt` and the `eve/sveltekit` Vite plugin) that wire the Eve development server directly into the framework's Vite build pipeline [apps/frameworks/sveltekit/package.json:5-17](). These plugins ensure concurrent execution during local development and leverage framework presets for unified builds [packages/eve/src/setup/scaffold/update/channels.ts:186-193]().

For details, see [Nuxt & SvelteKit Integrations](#4.2).

Sources: [apps/frameworks/sveltekit/package.json:5-17](), [packages/eve/src/setup/scaffold/update/channels.ts:186-193]()

---

## Vercel Build & Deployment

When deploying to Vercel, Eve compiles agent workspaces into isolated Vercel services using the Build Output API [docs/guides/deployment/vercel.mdx:6-7](). The `eve deploy` command links projects, provisions environment variables, and configures multi-agent routing [docs/guides/deployment/vercel.mdx:10-22](). Advanced configurations allow composing agents alongside other services (such as Next.js frontends) via programmatically defined configuration graphs [docs/guides/deployment/vercel.mdx:74-95]().

For details, see [Vercel Build & Deployment](#4.3).

Sources: [docs/guides/deployment/vercel.mdx:6-22](), [docs/guides/deployment/vercel.mdx:74-95]()

---

## Integration Communication Flow

The integration layer coordinates HTTP and streaming communication between client UI hooks and the Eve runtime backend.

**Figure 2: Runtime Integration Flow**
```mermaid
sequenceDiagram
    participant UI as "AgentChat"
    participant Hook as "useEveAgent()"
    participant Next as "Next.js Proxy"
    participant Runtime as "AgentRuntime"

    UI->>Hook: "agent.send(text)"
    Hook->>Next: "POST /eve/v1/session"
    Note over Next, Runtime: Rewrites to localhost:4274 in Dev
    Next->>Runtime: "Forwarded Request"
    Runtime-->>Next: "MessageStreamEvent"
    Next-->>Hook: "Proxied Stream"
    Hook-->>UI: "Reactive Messages"
```
Sources: [packages/eve/src/setup/scaffold/create/web-template.ts:84-90](), [docs/guides/frontend/nextjs.mdx:104-113]()

### Key Integration Components

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Config Wrapper** | Injects rewrites and manages dev lifecycle | `withEve()` [packages/eve/src/public/next/index.ts:44-44]() |
| **Vercel Config** | Configures Vercel Build Output API | `EnsureVercelOutputConfigAgentInput` [packages/eve/src/public/next/vercel-output-config.ts:33-40]() |
| **React Hook** | Manages session state and streaming | `useEveAgent()` [docs/guides/frontend/nextjs.mdx:6-7]() |
| **Service Builder** | Assembles multi-agent workspace output | `buildAgentWorkspace` [packages/internal/vercel/build-agent-workspace.ts:37-37]() |
| **Service Compiler** | Compiles individual Vercel services | `compileEveVercelService` [packages/internal/vercel/eve-service-contribution.ts:133-133]() |

Sources: [packages/eve/src/public/next/index.ts:44-64](), [packages/eve/src/public/next/vercel-output-config.ts:33-40](), [packages/eve/src/internal/vercel/build-agent-workspace.ts:37-37](), [packages/eve/src/internal/vercel/eve-service-contribution.ts:133-133]()

---

# Page: Next.js Integration

# Next.js Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/registry/channel/web/app/_components/agent-chat.tsx](apps/docs/registry/channel/web/app/_components/agent-chat.tsx)
- [apps/docs/registry/channel/web/app/_components/agent-message.tsx](apps/docs/registry/channel/web/app/_components/agent-message.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx](apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/question.tsx](apps/docs/registry/channel/web/components/ai-elements/question.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/tool.tsx](apps/docs/registry/channel/web/components/ai-elements/tool.tsx)
- [apps/frameworks/README.md](apps/frameworks/README.md)
- [apps/frameworks/next-multi-agent/README.md](apps/frameworks/next-multi-agent/README.md)
- [apps/frameworks/next-multi-agent/next.config.ts](apps/frameworks/next-multi-agent/next.config.ts)
- [apps/frameworks/next/README.md](apps/frameworks/next/README.md)
- [docs/guides/frontend/nextjs.mdx](docs/guides/frontend/nextjs.mdx)
- [docs/guides/frontend/use-eve-agent-svelte.mdx](docs/guides/frontend/use-eve-agent-svelte.mdx)
- [docs/guides/frontend/use-eve-agent-vue.mdx](docs/guides/frontend/use-eve-agent-vue.mdx)
- [packages/eve/src/client/eve-agent-store.test.ts](packages/eve/src/client/eve-agent-store.test.ts)
- [packages/eve/src/client/eve-agent-store.ts](packages/eve/src/client/eve-agent-store.ts)
- [packages/eve/src/public/next/index.integration.test.ts](packages/eve/src/public/next/index.integration.test.ts)
- [packages/eve/src/public/next/index.test.ts](packages/eve/src/public/next/index.test.ts)
- [packages/eve/src/public/next/index.ts](packages/eve/src/public/next/index.ts)
- [packages/eve/src/public/next/server.integration.test.ts](packages/eve/src/public/next/server.integration.test.ts)
- [packages/eve/src/public/next/server.ts](packages/eve/src/public/next/server.ts)
- [packages/eve/src/public/next/vercel-output-config.ts](packages/eve/src/public/next/vercel-output-config.ts)
- [packages/eve/src/react/use-eve-agent.ts](packages/eve/src/react/use-eve-agent.ts)
- [packages/eve/src/setup/scaffold/create/add-to-project.ts](packages/eve/src/setup/scaffold/create/add-to-project.ts)
- [packages/eve/src/setup/scaffold/create/project.ts](packages/eve/src/setup/scaffold/create/project.ts)
- [packages/eve/src/setup/scaffold/create/web-template.ts](packages/eve/src/setup/scaffold/create/web-template.ts)
- [packages/eve/src/setup/scaffold/index.integration.test.ts](packages/eve/src/setup/scaffold/index.integration.test.ts)
- [packages/eve/src/setup/scaffold/index.ts](packages/eve/src/setup/scaffold/index.ts)
- [packages/eve/src/setup/scaffold/update/channels.ts](packages/eve/src/setup/scaffold/update/channels.ts)
- [packages/eve/src/setup/scaffold/update/package-json.ts](packages/eve/src/setup/scaffold/update/package-json.ts)
- [packages/eve/src/setup/scaffold/workspace-root.ts](packages/eve/src/setup/scaffold/workspace-root.ts)
- [packages/eve/src/svelte/use-eve-agent.test.ts](packages/eve/src/svelte/use-eve-agent.test.ts)
- [packages/eve/src/svelte/use-eve-agent.ts](packages/eve/src/svelte/use-eve-agent.ts)
- [packages/eve/src/vue/use-eve-agent.test.ts](packages/eve/src/vue/use-eve-agent.test.ts)
- [packages/eve/src/vue/use-eve-agent.ts](packages/eve/src/vue/use-eve-agent.ts)

</details>



Eve provides first-class support for Next.js, enabling developers to run AI agents and a Next.js frontend as a single project. This integration bundles Eve agents seamlessly into Next.js projects for both development and production workflows, minimizing CORS complexities, providing unified routing, and integrating tightly with Vercel's Build Output system.

This page covers in full technical detail:
- The `withEve()` Next.js configuration wrapper.
- The `eve/next` module with its interfaces and helper functions.
- The `useEveAgent()` React hook.
- Local development proxy rewriting.
- Vercel Build Output configuration via `experimentalServices`.
- The web-chat Next.js template scaffold.

---

## Configuration with `withEve()`

The core of the Next.js integration is the `withEve()` function, exported from `eve/next`. It is a higher-order config wrapper used in your `next.config.ts` to seamlessly integrate Eve agents into the Next.js build and runtime.

### Purpose and Responsibilities

- **Mount Eve Agent(s) as Routes:** Maps the Eve API routes into Next.js under the `/eve/v1/*` prefix for a single agent, or `/eve/agents/<name>/eve/v1/*` for multiple named agents.
- **Dev-Time Proxying:** During local development (`next dev`), proxies Eve agent requests to an Eve dev server running separately (default port 4274), ensuring same-origin communication and zero CORS issues.
- **Production Rewrites:** In non-Vercel production, automatically rewrites `/eve/v1/*` requests to the configured Eve API origin.
- **Vercel Build Output Integration:** When deployed on Vercel, `withEve()` emits `.vercel/output/config.json` to register Eve as an `experimentalServices` service, isolating build artifacts and runtime infrastructure.
- **Build Command Customization:** Allows overriding the Eve build command used by Vercel through config.
- **Multi-Agent Support:** Supports multiple Eve agents in one Next.js project, each mounted and proxied under a unique subpath.

### Basic Usage Example

```ts
// next.config.ts
import type { NextConfig } from "next";
import { withEve } from "eve/next";

const nextConfig: NextConfig = {};
export default withEve(nextConfig);
```

This setup assumes a single unnamed Eve agent located in `agent/` underneath the Next.js project root, mounted at `/eve/v1/*`.

### Multi-Agent Mounting

For multiple agents, `withEve` accepts an `agents` map:

```ts
export default withEve(nextConfig, {
  agents: {
    support: "./agents/support",
    billing: {
      root: "./agents/billing",
      buildCommand: "pnpm build:billing-agent",
      servicePrefix: "/_eve_internal/billing",
    },
  },
});
```

- Each named agent mounts under `/eve/agents/<name>/eve/v1/*`.
- Each can have custom `buildCommand` or `servicePrefix`.

`eveRoot` (single-agent) and `agents` (multi-agent) options cannot be combined.

### Dev Server Timeout

By default, the wrapper waits up to 3 minutes (`180000` ms) for the Eve dev server to become available on startup. This is configurable via:

```ts
export default withEve(nextConfig, {
  devServerTimeoutMs: 300_000, // 5 minutes
});
```

### Route Prefix Normalization

`servicePrefix` defaults to `/_eve_internal/eve` as a private namespace for legacy or non-Vercel proxying, normalized to ensure it starts with `/` and does not point to root `/`.

---

### Internal Resolution and Data Flow

At runtime and build time, `withEve()` resolves:

- Project root and Eve root directories.
- Single or named agent roots and their build commands.
- Mount paths and service prefixes.
- Whether running locally, on Vercel, or in other environments.
- Configures rewrites or build output and service registration accordingly.

### Route and Service Prefix Derivation

- Single agent:
  - Public route prefix: `/eve/v1`
  - Service prefix (private route): `/_eve_internal/eve`
- Named agents:
  - Public route prefix: `/eve/agents/<name>/eve/v1`
  - Service prefix: `/_eve_internal/eve/<name>`

### Development Rewrites

When `NODE_ENV` is `"development"`, a rewrite rule proxies Eve API requests to the Eve dev server (usually `http://localhost:4274`), dynamically waiting for it to become available up to the configured timeout.

### Production Rewrites and Vercel Output

- For non-Vercel production (`VERCEL` env unset), requests to `/eve/v1/*` are rewritten to the configured `EVE_NEXT_PRODUCTION_ORIGIN` + `servicePrefix` + `/eve/v1/*`.
- On Vercel, instead of Next.js rewrites, `withEve()` sets up `.vercel/output/config.json` with `services` including build commands and routing. This supports the new persistent service model with `experimentalServices`.

---

### Diagram: `withEve()` Integration Flow

```mermaid
graph LR
  A["Next.js app root"] -->|invoke| W[withEve()]
  W -->|resolve| PR[Public Route Prefix]
  W -->|resolve| SP[Service Prefix]
  W -->|resolve| AR[Agent Roots & Build Commands]
  W -->|setup| RW[Rewrite Rules]
  W -->|setup| VO[.vercel/output/config.json]
  W -->|inject| ENV[Env Vars & Build Commands]

  subgraph "Production"
    direction TB
    PR -.-> RW
    SP -.-> VO
  end

  subgraph "Development"
    direction TB
    RW --> Proxy(Proxy /eve/v1/* to Eve dev server)
  end
```

**Sources:**  
[docs/guides/frontend/nextjs.mdx:14-77](),  
[packages/eve/src/public/next/index.ts:1-190](),  
[packages/eve/src/public/next/index.integration.test.ts:38-180](),  
[packages/eve/src/public/next/vercel-output-config.ts:1-195]()

---

## The `eve/next` Module

This module exports `withEve()`, types for the Next.js config input and output, plus internal helpers related to server routing and build commands.

### Primary Exports

- `withEve(config, options?)`: Wraps a Next.js config.
- Type aliases such as `EveNextConfig`, `EveNextRewriteSections` — extracted from Next.js.
- Constants like `EVE_NEXT_SERVICE_PREFIX` for service namespace defaults.

### Key Functions and Types

- `resolveApplicationRoot(eveRoot)`: Determines the Eve root path relative to the current working directory.
- `resolveDevServerTimeout`: Validates and normalizes the dev server timeout option.
- `normalizeRoutePrefix`: Ensures the service prefix starts with a slash and doesn’t point to root.
- `createNamedAgentRoutePrefix(name)`: Creates public route path for a named agent.
- `createNamedAgentServicePrefix(basePrefix, name)`: Creates private service prefix for named agent.
- Interfaces for configuration options such as `WithEveOptions`, `WithEveAgentOptions`.

The module also handles assembling agent-specific build commands and Vercel configuration integration via calls to `ensureEveVercelOutputConfig`.

---

### Vercel Build Output Configuration

To support deployment as persistent services, Eve integrates with Vercel's Build Output API:

- Generates `.vercel/output/config.json` with:
  - A top-level `"services"` object that includes Eve agent(s).
  - Routes that forward `/eve/v1/*` to the Eve services.
  - Build commands with environment variables defining:
    - `EVE_PUBLIC_ROUTE_PREFIX` for framework URLs (OAuth callbacks, subagents).
    - `EVE_INTERNAL_BUILD_OUTPUT_DIRECTORY` for isolated build artifacts.
    - `EVE_INTERNAL_HOST_BUILD_OUTPUT_DIRECTORY` pointing to the Next.js output folder.

- Detects existing `vercel.json` to avoid conflicts.

---

### Diagram: Vercel Build Output Configuration

```mermaid
graph LR
  Vercel["Vercel Build Environment"]
  EveService["Eve Service (.eve/vercel-services/eve)"]

  Vercel -->|reads| ConfigFile[".vercel/output/config.json"]
  ConfigFile -->|routes| Routes["Proxy /eve/v1/* → Eve Service"]
  ConfigFile -->|defines| Services["experimentalServices: Eve"]
  Services -->|buildCommand| BuildCmd["node_modules/eve/bin/eve.js build"]
  BuildCmd -->|env| EnvVars[Env Vars: EVE_PUBLIC_ROUTE_PREFIX, ...]
```

**Sources:**  
[packages/eve/src/public/next/vercel-output-config.ts:20-190](),  
[packages/eve/src/public/next/index.integration.test.ts:61-180]()

---

## Client-Side Interaction: `useEveAgent()` React Hook

For client integration, `useEveAgent()` exported from `eve/react` is the primary interface.

### Features

- Attaches to a specific named or default Eve agent.
- Supports initial session attachment and resumption (`resume: true`).
- Sends new turns and handles input responses.
- Exposes agent state that includes messages and status.
- Supports event callbacks for fine-grained control.
- Allows canceling ongoing turns.

### State Projection Diagram

The React UI maps the Eve streaming protocol events to a React component state:

```mermaid
graph TD
  subgraph "Message Stream Protocol"
    TurnStarted["turn.started"]
    MsgReceived["message.received"]
    ActionsRequested["actions.requested"]
    ResultCompleted["result.completed"]
  end

  subgraph "React useEveAgent Hook"
    Hook["useEveAgent()"]
    Data["agent.data.messages[]"]
    Status["agent.status"]
    UI["AgentMessage, PromptInputSubmit"]
  end

  TurnStarted --> Status
  MsgReceived --> Data
  ActionsRequested --> Data
  ResultCompleted --> Status

  Data --> UI
  Status --> UI
```

### Typical Usage Example

```tsx
import { useEveAgent } from "eve/react";

function Chat() {
  const agent = useEveAgent({}); // default agent

  const onSubmit = async (text: string) => {
    await agent.send(text);
  };

  if (agent.status === "streaming") {
    return <LoadingSpinner />;
  }

  return (
    <ChatUI
      messages={agent.data.messages}
      onSubmit={onSubmit}
    />
  );
}
```

**Sources:**  
[packages/eve/src/setup/scaffold/create/web-template.ts:20-138](),  
[apps/docs/registry/channel/web/app/_components/agent-chat.tsx:1-197](),  
[docs/guides/frontend/nextjs.mdx:81-93]()

---

## Local Development & Proxy Rewriting

During local development, two concurrent servers run:

- **Next.js Dev Server** on the default port (e.g., 3000).
- **Eve Dev Server** on port 4274 (configurable).

`withEve()` configures Next.js to rewrite (proxy) requests matching `/eve/v1/*` to the local Eve dev server, so client fetches go to the same origin avoiding CORS issues.

### Local Dev Proxy Flow

```mermaid
sequenceDiagram
    participant B as Browser (useEveAgent)
    participant N as Next.js Dev Server (localhost:3000)
    participant E as Eve Dev Server (localhost:4274)
    participant W as Eve Workflow Runtime

    B->>N: POST /eve/v1/session
    Note over N: Rewrite to :4274
    N->>E: Proxy request
    E->>W: Process turn
    W-->>E: Stream response events
    E-->>N: NDJSON stream
    N-->>B: NDJSON stream
```

- `withEve` dynamically waits for Eve dev server readiness before starting Next.js dev.
- This setup is extensible to multiple agents and named routes.

**Sources:**  
[docs/guides/frontend/nextjs.mdx:118-120](),  
[packages/eve/src/public/next/index.integration.test.ts:50-61]()

---

## Web-Chat Next.js Template

Eve ships with a prebuilt web chat UI in React to quickly deploy a chat interface that connects to Eve agents.

- The chat consists of React components including `AgentChat` and `AgentMessage` for displaying conversation and multimodal AI outputs.
- It uses the `useEveAgent()` hook for communication.
- The default channel is configured in `agent/channels/eve.ts` to authenticate via `vercelOidc()` in production and `localDev()` in development.
- The template handles durable sessions, streaming message appends, input attachments, message send/response, and cancellation.

### Core Chat Flow

```mermaid
graph TD
  UI[User Interface (AgentChat)]
  Hook[useEveAgent Hook]
  EveAPI[Eve API /eve/v1]
  AgentRuntime[Eve Agent Runtime]

  UI -->|send message| Hook
  Hook -->|fetch post| EveAPI
  EveAPI -->|streams events| Hook
  Hook -->|update| UI
  AgentRuntime -->|executes turn| EveAPI
```

This template is scaffolded by Eve CLI commands and the `WEB_APP_TEMPLATE_FILES`.

**Sources:**  
[packages/eve/src/setup/scaffold/create/web-template.ts:1-150](),  
[apps/docs/registry/channel/web/app/_components/agent-chat.tsx:1-197]()

---

# Summary

Eve's Next.js integration via `withEve()` provides a seamless developer experience by unifying frontend and AI agent backend development:

- Transparent proxying during development.
- Smart routing and build orchestration.
- Effective Vercel deployment support with `experimentalServices`.
- Ease of multi-agent projects.
- First-class React hooks for UI integration.
- Rich web-chat UI scaffold out of the box.

This integration is key to leveraging Next.js and Eve agents together efficiently and effectively.

---

# Appendix: Configuration Options for `withEve`

| Option              | Type                            | Default                     | Description                                                                                                                                                  |
|---------------------|--------------------------------|-----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `eveRoot`           | `string`                       | Next.js app root            | Path to a single unnamed Eve agent root; mutually exclusive with `agents`.                                                                                   |
| `agents`            | `Record<string, string|object>`| Auto-discovered workspace   | Map of named Eve agents with root paths and optional build commands, service prefixes.                                                                      |
| `eveBuildCommand`   | `string`                       | Generated                   | Build command run by Vercel for Eve services; overridden per agent if needed.                                                                                |
| `servicePrefix`     | `string`                       | `/_eve_internal/eve`        | Private route prefix for Eve service routes.                                                                                                               |
| `devServerTimeoutMs`| `number`                       | `180000` (3 minutes)        | Time to wait for Eve dev server readiness during local development before failing.                                                                           |

---

# References and Sources

- [docs/guides/frontend/nextjs.mdx:1-120]()  
- [packages/eve/src/public/next/index.ts:1-190]()  
- [packages/eve/src/public/next/index.integration.test.ts:30-180]()  
- [packages/eve/src/public/next/vercel-output-config.ts:1-195]()  
- [packages/eve/src/setup/scaffold/create/web-template.ts:1-150]()  
- [apps/docs/registry/channel/web/app/_components/agent-chat.tsx:1-197]()

---

# Page: Nuxt & SvelteKit Integrations

# Nuxt & SvelteKit Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/registry/channel/web/app/_components/agent-chat.tsx](apps/docs/registry/channel/web/app/_components/agent-chat.tsx)
- [apps/docs/registry/channel/web/app/_components/agent-message.tsx](apps/docs/registry/channel/web/app/_components/agent-message.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx](apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/question.tsx](apps/docs/registry/channel/web/components/ai-elements/question.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/tool.tsx](apps/docs/registry/channel/web/components/ai-elements/tool.tsx)
- [apps/frameworks/nuxt/package.json](apps/frameworks/nuxt/package.json)
- [docs/README.md](docs/README.md)
- [docs/getting-started.mdx](docs/getting-started.mdx)
- [docs/guides/auth-and-route-protection.md](docs/guides/auth-and-route-protection.md)
- [docs/guides/frontend/nuxt.mdx](docs/guides/frontend/nuxt.mdx)
- [docs/guides/frontend/sveltekit.mdx](docs/guides/frontend/sveltekit.mdx)
- [docs/guides/frontend/use-eve-agent-svelte.mdx](docs/guides/frontend/use-eve-agent-svelte.mdx)
- [docs/guides/frontend/use-eve-agent-vue.mdx](docs/guides/frontend/use-eve-agent-vue.mdx)
- [packages/eve/src/channel/auth/oidc.ts](packages/eve/src/channel/auth/oidc.ts)
- [packages/eve/src/client/eve-agent-store.test.ts](packages/eve/src/client/eve-agent-store.test.ts)
- [packages/eve/src/client/eve-agent-store.ts](packages/eve/src/client/eve-agent-store.ts)
- [packages/eve/src/internal/testing/scenario-app.ts](packages/eve/src/internal/testing/scenario-app.ts)
- [packages/eve/src/public/channels/auth.test.ts](packages/eve/src/public/channels/auth.test.ts)
- [packages/eve/src/public/channels/auth.ts](packages/eve/src/public/channels/auth.ts)
- [packages/eve/src/react/use-eve-agent.ts](packages/eve/src/react/use-eve-agent.ts)
- [packages/eve/src/runtime/connections/principal.test.ts](packages/eve/src/runtime/connections/principal.test.ts)
- [packages/eve/src/runtime/connections/principal.ts](packages/eve/src/runtime/connections/principal.ts)
- [packages/eve/src/setup/scaffold/create/add-to-project.ts](packages/eve/src/setup/scaffold/create/add-to-project.ts)
- [packages/eve/src/setup/scaffold/create/project.ts](packages/eve/src/setup/scaffold/create/project.ts)
- [packages/eve/src/setup/scaffold/create/web-template.ts](packages/eve/src/setup/scaffold/create/web-template.ts)
- [packages/eve/src/setup/scaffold/extension-peer-compatibility.scenario.test.ts](packages/eve/src/setup/scaffold/extension-peer-compatibility.scenario.test.ts)
- [packages/eve/src/setup/scaffold/index.integration.test.ts](packages/eve/src/setup/scaffold/index.integration.test.ts)
- [packages/eve/src/setup/scaffold/index.ts](packages/eve/src/setup/scaffold/index.ts)
- [packages/eve/src/setup/scaffold/update/channels.ts](packages/eve/src/setup/scaffold/update/channels.ts)
- [packages/eve/src/setup/scaffold/update/package-json.ts](packages/eve/src/setup/scaffold/update/package-json.ts)
- [packages/eve/src/setup/scaffold/workspace-root.ts](packages/eve/src/setup/scaffold/workspace-root.ts)
- [packages/eve/src/shared/vercel-project.ts](packages/eve/src/shared/vercel-project.ts)
- [packages/eve/src/svelte/use-eve-agent.test.ts](packages/eve/src/svelte/use-eve-agent.test.ts)
- [packages/eve/src/svelte/use-eve-agent.ts](packages/eve/src/svelte/use-eve-agent.ts)
- [packages/eve/src/vue/use-eve-agent.test.ts](packages/eve/src/vue/use-eve-agent.test.ts)
- [packages/eve/src/vue/use-eve-agent.ts](packages/eve/src/vue/use-eve-agent.ts)
- [packages/eve/test/scenarios/dev-server-apps.scenario.test.ts](packages/eve/test/scenarios/dev-server-apps.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-chaos.scenario.test.ts](packages/eve/test/scenarios/dev-server-chaos.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-connections.scenario.test.ts](packages/eve/test/scenarios/dev-server-connections.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-descriptors.ts](packages/eve/test/scenarios/dev-server-descriptors.ts)
- [packages/eve/test/scenarios/dev-server-rebuild.scenario.test.ts](packages/eve/test/scenarios/dev-server-rebuild.scenario.test.ts)
- [packages/eve/test/scenarios/dev-server-workflow-generations.scenario.test.ts](packages/eve/test/scenarios/dev-server-workflow-generations.scenario.test.ts)
- [packages/eve/test/scenarios/framework-next-build.scenario.test.ts](packages/eve/test/scenarios/framework-next-build.scenario.test.ts)
- [packages/eve/test/scenarios/framework-nuxt-build.scenario.test.ts](packages/eve/test/scenarios/framework-nuxt-build.scenario.test.ts)

</details>



Eve provides specialized integrations for Nuxt and SvelteKit to seamlessly connect the Eve agent runtime with modern frontend frameworks. These integrations handle development-time proxying, production routing configuration, and expose framework-native reactive primitives (`useEveAgent()`) for managing agent sessions and streaming conversations.

---

## Integration Architecture

Both Nuxt and SvelteKit integrations follow a shared architectural pattern designed to unify the origin of agent API calls with that of the frontend app. This design eliminates CORS hassles and automatically shares authentication state such as cookies or tokens.

### Key Integration Mechanisms

- **Development Server Proxying**  
  Requests under `/eve/v1/*` are proxied by the framework dev server to the Eve dev server during local development. This proxying transparently forwards agent requests, enabling hot reloads and local debugging.

- **Production Route Rewrites**  
  In production (notably on Vercel), the integrations configure the Build Output API to route transport traffic to the Eve service deployed alongside the frontend app.

- **Unified Build Lifecycle**  
  Agent builds, typically run with `eve build`, produce artifacts that are deployed together with the host frontend framework as a Vercel Service. This allows the agent runtime to run as a sibling service to the frontend, sharing deployment and scaling lifecycles.

### Framework Integration Data Flow

```mermaid
graph TD
    subgraph "Frontend Framework (Nuxt/SvelteKit)"
        BrowserClient["Browser Client"] -- "POST /eve/v1/session" --> FrameworkDevServer["Framework Dev Server"]
        useEveAgent["useEveAgent() composable/store"] -- "Reactive UI State" --> BrowserClient
    end

    subgraph "Eve Integration Layer"
        FrameworkDevServer -- "Proxy /eve/v1/* requests" --> EveDevServer["Eve Dev Server"]
        VercelBuildOutput["Vercel Build Output"] -- "Routes /eve/v1/* to Eve service" --> EveProductionBundle["Eve Production Bundle/Service"]
    end

    subgraph "Eve Core"
        EveDevServer -- "Watches agent/ files" --> AgentFilesystem["Agent Filesystem"]
        NitroBundler["Nitro / Rollup Bundler"] -- "Bundles" --> WorkflowsMjs["Compiled Workflows (mjs)"]
        AgentFilesystem -- "Compiled into" --> Manifest["Agent Manifest"]
    end

    EveDevServer -- "Streams NDJSON event stream" --> FrameworkDevServer
```

**Sources:**  
- [docs/guides/frontend/nuxt.mdx:74-87]()  
- [docs/guides/frontend/sveltekit.mdx:83-97]()  
- [packages/eve/test/scenarios/framework-next-build.scenario.test.ts:153-161]()

---

## Nuxt Integration (`eve/nuxt`)

The `eve/nuxt` package provides a Nuxt module that tightly integrates the Eve runtime with Nuxt's server middleware and composables.

### Module Configuration

- Registered as a Nuxt module inside `nuxt.config.ts`.  
- By default, scans for an `agent/` directory in the project root but supports overriding agent root location with `eveRoot`.  
- Accepts an `eveBuildCommand` to customize how Eve agent builds are run during development or production deploy [docs/guides/frontend/nuxt.mdx:16-33]().

### Dev Server Proxying

The module registers Nitro middleware that proxies `/eve/v1/*` requests to the Eve dev server in development mode. This maintains a seamless request flow so the Nuxt dev server acts as a unified endpoint for both frontend and Eve traffic.

### `useEveAgent()` Composable

- Exposed as a Vue composable automatically imported in Nuxt projects.  
- Provides reactive state with agent session data, status (`idle`, `streaming`, etc.), and a `send()` method to send messages or files to the agent.  
- Manages NDJSON stream underlying the transport, including automatic reconnections and session resumption.  
- Supports reactive UI updates in Nuxt pages and components seamlessly [docs/guides/frontend/nuxt.mdx:37-61]().

---

## SvelteKit Integration (`eve/sveltekit`)

Delivered as a Vite plugin for native SvelteKit support given SvelteKit's underlying use of Vite.

### Vite Plugin Registration

- The `eveSvelteKit()` plugin is imported and added to the `plugins` array in `vite.config.ts`, typically before the official `sveltekit()` plugin [apps/frameworks/sveltekit/vite.config.ts:1-9]().

### Development Proxying via Vite Server Hook

- The plugin hooks into the Vite dev server's middlewares to proxy requests for `/eve/v1/*` to the Eve dev server.  
- This allows SvelteKit's HMR and fast refresh capabilities while seamlessly proxying agent calls during development.

### `useEveAgent` Store/Composable

- Uses Svelte's reactive stores and `$` syntax for composing reactive state.  
- Provides an API similar to Vue's composable but leveraging Svelte's stores for status and messages.  
- Supports streaming turns and error status with reactive updates to Svelte components.  
- Derives reactive values using `$derived` for computed states, enabling Svelte-friendly integration [docs/guides/frontend/sveltekit.mdx:43-81]().

### Code Entity Diagram: SvelteKit Integration Bridge

```mermaid
graph LR
    subgraph "Code Entity Space"
        eveSvelteKit["eveSvelteKit (vite plugin)"] --> ViteDevServer["ViteDevServer middleware"]
        useEveAgent["useEveAgent() (Svelte store)"] --> AgentStore["Reactive Agent Store"]
        "agent/channels/eve.ts" --> eveChannel["eveChannel() auth policy"]
    end

    subgraph "Natural Language Space"
        Integration["SvelteKit frontend integration"] --> ViteDevServer
        ReactiveHook["Reactive store composable"] --> AgentStore
        AuthLayer["Agent route auth & policy"] --> eveChannel
    end

    ViteDevServer -.-> Integration
    AgentStore -.-> ReactiveHook
    eveChannel -.-> AuthLayer
```

---

## Auth & Route Protection Defaults

Both integrations use a **fail-closed** authorization strategy in production out of the box via their default agent HTTP channel:

- The default `agent/channels/eve.ts` exports the `eveChannel()` factory configured with `auth` middleware in this order:  
  1. `vercelOidc()` — verifies Vercel-issued OIDC tokens.  
  2. `localDev()` — synthetic principal for local development only.  
  3. `placeholderAuth()` — placeholder that disables browser requests in production.  

This array of `AuthFn`s form the ordered auth walk which rejects by default and only permits authorized callers. Developers can replace or extend these with custom authenticators if required [docs/guides/auth-and-route-protection.md:6-110]().

---

## Production Deployment & Vercel Services

When deploying to Vercel, Eve’s build process integrates with the frontend framework to produce a combined `.vercel/output` directory with routing and service configuration:

### Build Output API Assembly

- Tina the `vercel build` process, the framework (Nuxt or SvelteKit) bundles its SSR function alongside the Eve runtime as distinct **services**.  
- Eve runs as a `service` named `"eve"` under `.vercel/output/services/eve/`.  
- The output `config.json` contains routes that prioritize `/eve/v1/*` paths and send them directly to the Eve service.  
- Scheduled agent crons defined in `agent/schedules/` are extracted and inserted into the output `config.json` under `crons` for Vercel to manage [packages/eve/test/scenarios/framework-next-build.scenario.test.ts:142-198]().

### Route Configuration Example

| Route Pattern  | Destination             | Description                      |
|----------------|-------------------------|--------------------------------|
| `/eve/v1/*`    | `service: "eve"`         | Eve agent request proxying      |
| `/...`         | Framework SSR functions  | Nuxt or SvelteKit frontend routes |

This routing ensures that Eve agent API calls are serviced by the dedicated backend runtime while frontend routes are handled by the main framework.

---

# Summary

Eve’s Nuxt and SvelteKit integrations provide a transparent, zero-config setup for local development and production deployment, uniting the agent runtime with framework dev and build lifecycles. The native composables (`useEveAgent()`) expose powerful reactive primitives to build conversational UIs with full streaming capabilities. Meanwhile, dev server proxying and Vercel services routing guarantee seamless runtime operation with strong authentication defaults.

---

### Sources:
- [docs/guides/frontend/nuxt.mdx:6-87]()  
- [docs/guides/frontend/sveltekit.mdx:40-81]()  
- [packages/eve/test/scenarios/framework-next-build.scenario.test.ts:130-198]()  
- [apps/frameworks/sveltekit/vite.config.ts:1-9]()

---

# Page: Vercel Build & Deployment

# 4.3 Vercel Build & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/deployment/vercel.mdx](docs/guides/deployment/vercel.mdx)
- [packages/eve/src/cli/commands/channels.ts](packages/eve/src/cli/commands/channels.ts)
- [packages/eve/src/cli/commands/deploy.integration.test.ts](packages/eve/src/cli/commands/deploy.integration.test.ts)
- [packages/eve/src/cli/commands/deploy.ts](packages/eve/src/cli/commands/deploy.ts)
- [packages/eve/src/cli/commands/link.integration.test.ts](packages/eve/src/cli/commands/link.integration.test.ts)
- [packages/eve/src/cli/commands/link.ts](packages/eve/src/cli/commands/link.ts)
- [packages/eve/src/cli/commands/preconditions.ts](packages/eve/src/cli/commands/preconditions.ts)
- [packages/eve/src/cli/dev/tui/tui-prompter.test.ts](packages/eve/src/cli/dev/tui/tui-prompter.test.ts)
- [packages/eve/src/cli/dev/tui/tui-prompter.ts](packages/eve/src/cli/dev/tui/tui-prompter.ts)
- [packages/eve/src/internal/testing/package-process.ts](packages/eve/src/internal/testing/package-process.ts)
- [packages/eve/src/internal/vercel-agent-summary.ts](packages/eve/src/internal/vercel-agent-summary.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts](packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.ts](packages/eve/src/internal/vercel/build-agent-workspace.ts)
- [packages/eve/src/internal/vercel/eve-service-contribution.ts](packages/eve/src/internal/vercel/eve-service-contribution.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.test.ts](packages/eve/src/internal/vercel/vercel-services-config.test.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.ts](packages/eve/src/internal/vercel/vercel-services-config.ts)
- [packages/eve/src/public/vercel/index.integration.test.ts](packages/eve/src/public/vercel/index.integration.test.ts)
- [packages/eve/src/public/vercel/index.ts](packages/eve/src/public/vercel/index.ts)
- [packages/eve/src/setup/ai-gateway-api-key.test.ts](packages/eve/src/setup/ai-gateway-api-key.test.ts)
- [packages/eve/src/setup/ai-gateway-api-key.ts](packages/eve/src/setup/ai-gateway-api-key.ts)
- [packages/eve/src/setup/boxes/apply-ai-gateway-credential.ts](packages/eve/src/setup/boxes/apply-ai-gateway-credential.ts)
- [packages/eve/src/setup/boxes/deploy-project.test.ts](packages/eve/src/setup/boxes/deploy-project.test.ts)
- [packages/eve/src/setup/boxes/deploy-project.ts](packages/eve/src/setup/boxes/deploy-project.ts)
- [packages/eve/src/setup/boxes/detect-ai-gateway.ts](packages/eve/src/setup/boxes/detect-ai-gateway.ts)
- [packages/eve/src/setup/boxes/link-project.test.ts](packages/eve/src/setup/boxes/link-project.test.ts)
- [packages/eve/src/setup/boxes/link-project.ts](packages/eve/src/setup/boxes/link-project.ts)
- [packages/eve/src/setup/boxes/resolve-provisioning.ts](packages/eve/src/setup/boxes/resolve-provisioning.ts)
- [packages/eve/src/setup/flows/deploy.test.ts](packages/eve/src/setup/flows/deploy.test.ts)
- [packages/eve/src/setup/flows/deploy.ts](packages/eve/src/setup/flows/deploy.ts)
- [packages/eve/src/setup/flows/install-vercel-cli.test.ts](packages/eve/src/setup/flows/install-vercel-cli.test.ts)
- [packages/eve/src/setup/flows/install-vercel-cli.ts](packages/eve/src/setup/flows/install-vercel-cli.ts)
- [packages/eve/src/setup/flows/link.ts](packages/eve/src/setup/flows/link.ts)
- [packages/eve/src/setup/flows/login.ts](packages/eve/src/setup/flows/login.ts)
- [packages/eve/src/setup/vercel-project-api.test.ts](packages/eve/src/setup/vercel-project-api.test.ts)
- [packages/eve/src/setup/vercel-project-api.ts](packages/eve/src/setup/vercel-project-api.ts)
- [packages/eve/src/setup/vercel-project-framework.ts](packages/eve/src/setup/vercel-project-framework.ts)
- [packages/eve/src/setup/vercel-project.test.ts](packages/eve/src/setup/vercel-project.test.ts)
- [packages/eve/src/setup/vercel-project.ts](packages/eve/src/setup/vercel-project.ts)
- [packages/eve/src/shared/vercel-services.integration.test.ts](packages/eve/src/shared/vercel-services.integration.test.ts)
- [packages/eve/src/shared/vercel-services.test.ts](packages/eve/src/shared/vercel-services.test.ts)
- [packages/eve/src/shared/vercel-services.ts](packages/eve/src/shared/vercel-services.ts)

</details>



This section provides a comprehensive technical overview of how the Eve framework integrates with the Vercel platform for building, configuring, and deploying Eve agents. It covers the construction of agent workspaces for Vercel, multi-agent landing pages, the programmatic composition of Vercel services through `vercel.json` or `vercel.ts`, project linking and provisioning via the CLI, and the use of the `eve deploy` command as the primary deployment interface.

---

## Purpose and Scope

The Eve framework is designed to support complex conversational AI agents organized as workspaces of independently deployable members. Vercel acts as a first-class deployment target, providing build orchestration, runtime hosting, credential and sandbox provisioning, routing, and observability integrations. This page explains how Eve prepares and structures an agent workspace specifically for Vercel deployment, including:

- How multi-agent workspaces are detected and built into isolated Vercel services.
- The generation of canonical transport routes and multi-agent landing pages.
- The JSON and TypeScript (`vercel.json` and `vercel.ts`) service configuration and composition methodology.
- Project linking and provisioning commands that integrate Vercel projects with local agent directories.
- The `eve deploy` CLI flow that builds and deploys the agents on Vercel with environment synchronization.

All code references cite the relevant source files and line ranges.

---

## 1. Agent Workspace Build Process for Vercel

Eve workspaces can contain multiple agents (members), each representing an agent's root directory inside a workspace structure such as:  

```
my-project/
├── package.json
└── agents/
    ├── support/
    │   └── agent/
    └── research/
        └── agent/
```

Each member becomes a standalone Vercel service, with a mounted public route prefix corresponding to its directory name (e.g., `/support`, `/research`). The build process generates isolated build directories and service configurations per agent.

### Entry Point: `buildAgentWorkspace`

```typescript
export async function buildAgentWorkspace(workspace: AgentWorkspace): Promise<string>
```

This function composes the full Vercel Build Output for the workspace located at `workspace.root`. It reads any existing `vercel.json` and forbids usage of authored services definitions there (requires `vercel.ts` with `withEve` instead). Then it compiles build commands and service definitions for each agent workspace member, generates routes, mult-agent summaries, and landing pages, and writes them into `.vercel/output` and `.eve/` directories.

Key steps:
- Validation of no legacy authored `vercel.json` services to avoid conflicts.
- Creating a `multi-agent-summary.json` in `.eve` summarizing agent metadata (agent name, route prefix, file path).
- Use `assembleEveVercelServices` to generate Vercel services and routes from agent data.
- Remove and (re)create `.vercel/output` directories as fresh build output.
- Write `config.json` with Vercel output version, routes, and services.
- Write a static multi-agent landing page HTML at `.vercel/output/static/index.html`.

This centralized build output allows Vercel to treat each agent as an independently buildable service with its own ingress routes and runtime environments.

#### Relevant Source

- `packages/eve/src/internal/vercel/build-agent-workspace.ts:37-93`  
- Integration test validating output: `packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts:37-135`

---

## 2. Service Naming, Routing, and Agent Contributions

Eve generates stable Vercel service names and HTTP routes to mount each agent under its public prefix using a set of conventions and helper functions.

### Service Name Generation

- Uses the agent's public name (e.g. `support`) to create a service name like `eve-support`.
- If the name contains digits or other disallowed characters, Eve appends a stable hash suffix to maintain validity in Vercel service naming.
- Supports a default `eve` service name if no member name is provided.

```typescript
export function createEveServiceName(name?: string): string
```

### Route Pattern Composition

- The Eve transport namespace path prefix `/eve/v1/*` is mounted under each agent's public prefix.
- Public route prefix `/support` becomes ingress path pattern `^/support/eve/v1/(.*)$`.
- Home routes (like `/support/`) are routed to the agent's root channel path `/`.

Helper functions:

- `createEveServiceRouteSrc(publicRoutePrefix: string): string` generates the ingress regex for service transport routes.
- `createEveRequestPathRoute(routeSrc: string)` creates a route object that sets the request path to the transport namespace.
- `createEveHomeRouteSrc` and `createEveHomePathRoute` generate routes that map the agent root public prefix to the home channel.

These methods collectively ensure that each agent gets:
- Programmatic ingress via `/prefix/eve/v1/*`
- Optionally a home route at `/prefix/`

### Isolated Service Build Roots

Each agent’s build execution occurs inside an isolated `rootDirectory` under `.eve/vercel-services/{serviceName}`:

- Eve sets environment variables for internal paths like `EVE_INTERNAL_BUILD_OUTPUT_DIRECTORY` to `.vercel/output`
- `EVE_PUBLIC_ROUTE_PREFIX` reflects the agent’s public mount prefix.
- The build command runs `node [eve-binary-path] build` in the isolated directory context.

```typescript
function createIsolatedBuild(input: {
  agent: EveVercelAgentTarget;
  hostOutputDirectory: string;
  projectRoot: string;
  serviceName: string;
}): { buildCommand: string; root: string; rootDirectory: string }
```

#### Relevant Source

- `packages/eve/src/internal/vercel/eve-service-contribution.ts:30-170`

---

## 3. Multi-Agent Landing Page and Summary

Eve writes a machine-readable summary and an HTML landing page to aid multi-agent workspace deployments.

### Multi-Agent Summary JSON

- Includes an array of each member's `name`, `routePrefix` (`/${name}`), and relative path to their `.eve/agent-summary.json` file.
- Contains metadata: `kind`, `schemaVersion`, and `generatorVersion`.

### Landing Page

- A static HTML page built under `.vercel/output/static/index.html`.
- Lists agents and their status for human access.

Construction:

- `buildMultiAgentLandingPage(workspace)` returns the HTML string.
- `createMultiAgentSummary(workspace)` builds the summary object.

#### Relevant Source

- Summary creation: `packages/eve/src/internal/vercel/build-agent-workspace.ts:20-34`
- Landing page build call: `packages/eve/src/internal/vercel/build-agent-workspace.ts:79`
- Multi-agent integration test: `packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts:37-135`

---

## 4. Vercel Configuration: Static JSON vs. Programmatic TS (`vercel.json` and `vercel.ts`)

### Static `vercel.json`

- The legacy approach uses `vercel.json` with a `services` field for service composition.
- If any `services`, `experimentalServices`, or `experimentalServicesV2` are defined, Eve refuses workspace build composition to avoid config conflicts.
- Requires manual service and route definitions or use of programmatic composition.

### Programmatic `vercel.ts` + `withEve`

- Eve provides `withEve(config, options?)` for composing an Eve workspace into a Vercel programmatic config.
- Automatically detects agent members and adds services and routing for each.
- Throws if authored services or routes conflict with generated ones.
- Allows mixing Eve agents with authored frontend or API services (e.g. Next.js).

Example usage:

```typescript
import { withEve } from "eve/vercel";

export default await withEve({
  services: {
    web: { framework: "nextjs", root: "apps/web" },
  },
  routes: [
    { src: "^(.*)$", destination: { type: "service", service: "web" } },
  ],
});
```

The generated configuration includes transport routes for each agent like:

```json
{
  "destination": { "service": "eve-support", "type": "service" },
  "src": "^/support/eve/v1/(.*)$"
}
```

And the service config for `eve-support`:

```json
{
  "buildCommand": "cd '../../../agents/support' && export ... && node ... build",
  "framework": "eve",
  "outputDirectory": ".vercel/output",
  "root": ".eve/vercel-services/eve-support",
  "routes": [...],
  "routePrefix": "/support"
}
```

#### Relevant Source

- Programmatic config API and `withEve` implementation: `packages/eve/src/public/vercel/index.ts:10-164`
- Tests covering `withEve`: `packages/eve/src/public/vercel/index.integration.test.ts:1-166`
- Static `vercel.json` parsing and validation: `packages/eve/src/internal/vercel/vercel-services-config.ts:1-204`
- Static config integration tests: `packages/eve/src/internal/vercel/vercel-services-config.test.ts:1-43`

---

## 5. Project Linking and Provisioning

The Eve CLI integrates with the Vercel CLI for associating local projects with Vercel projects via the `eve link` command.

### Linking Workflow

- `eve link` runs interactively or non-interactively, invoking `vercel link` under the hood to create or select a Vercel project.
- The linked project info is stored in a `.vercel` directory to enable environment and project context resolution.
- The CLI pulls environment variables from the linked project post-link.
- Supports `--team` option for scoped team project linking.
- Throws interactive or programmatic errors if the user is not logged in or if the CLI is missing.

### Key Functions

- `ensureLinkedVercelProject()` checks if already linked; otherwise runs `vercel link` and verifies success.
- `resolveProjectByNameOrId()` queries the Vercel API to get project metadata.
- `assertNewProjectNameAvailable()` ensures name uniqueness on project creation.
- `requireVercelLogin()` throws a user-actionable login requirement error if unauthenticated.

The auth status is checked using a bounded `vercel whoami` command, scoped to any linked team project.

#### Relevant Source

- `packages/eve/src/setup/vercel-project.ts:1-178 (partial)`  
- Link command implementation: `packages/eve/src/cli/commands/link.ts` (not fully shown)
- Various test mocks and validations: `packages/eve/src/setup/vercel-project.test.ts:1-179`

---

## 6. Deployment: `eve deploy`

The `eve deploy` CLI command is the primary interface to build and deploy Eve agents to Vercel with an integrated workflow:

- Runs dependency installation (`pnpm install`) and runs `vercel deploy --prod` programmatically.
- Pulls environment variables post deployment for local sync.
- Supports non-interactive use with flags to specify projects and confirm deployment.
- Supports Git-connected projects with automatic branch deploys.

The deployment uses the `.vercel/output` ecosystem prepared by `eve build` or the Vercel build process, ensuring isolated and reliable builds per agent.

The command internally ensures the project is linked (`eve link`), credentials and authentication are valid, and that the Vercel build output matches the Eve workspace composition.

#### Relevant Source

- Deployment guide with CLI flow and environment is detailed in docs: `docs/guides/deployment/vercel.mdx:1-143`  
- CLI command `deploy`: `packages/eve/src/cli/commands/deploy.ts` (not shown)  
- `eve deploy` tests: `packages/eve/src/cli/commands/deploy.integration.test.ts` (not shown)

---

## Data Flow & Call Relationships

```mermaid
graph TD
  subgraph User CLI Flow
    CLI["eve deploy / eve link CLI commands"]
  end
  subgraph Local Workspace
    WORKSPACE["Eve Workspace"]
    BUILDER["buildAgentWorkspace()"]
    LINKER["ensureLinkedVercelProject()"]
    VERCEL_TS["vercel.ts using withEve()"]
  end
  subgraph Vercel Platform
    VERCEL_CLI["Vercel CLI"]
    VERCEL_API["Vercel Project & API"]
    VERCEL_BUILDS["Vercel Build & Runtime"]
  end

  CLI --> LINKER
  CLI --> BUILDER
  BUILDER --> VERCEL_TS
  LINKER --> VERCEL_CLI
  VERCEL_CLI --> VERCEL_API
  VERCEL_API --> VERCEL_BUILDS
  BUILDER -->|generate isolated services & routes| VERCEL_BUILDS
```

---

## Component Map: Natural Language Concepts to Code Entities

```mermaid
graph LR
  A["Agent Workspace"] --> B[AgentMember[] workspace.members]
  B --> C["buildAgentWorkspace(workspace)"]
  C --> D["assembleEveVercelServices({agents})"]
  C --> E["createMultiAgentSummary(workspace)"]
  C --> F["buildMultiAgentLandingPage(workspace)"]
  C --> G[".vercel/output/config.json (Vercel Build Output)"]

  H["Service Naming"] --> I["createEveServiceName(name)"]
  H --> J["createEveServiceRouteSrc(prefix)"]
  H --> K["createIsolatedBuild(input)"]
  K --> L["EVE_INTERNAL_BUILD_OUTPUT_DIRECTORY"]
  K --> M["EVE_PUBLIC_ROUTE_PREFIX"]

  N["Vercel Config Composition"] --> O["withEve(config, options)"]
  O --> P["resolveEveProjectContext(root)"]
  O --> Q["assembleEveVercelServices({agents, routes, services})"]
  O --> R["validates conflicts vs. authored services/routes"]

  S["Project Linking"] --> T["ensureLinkedVercelProject()"]
  T --> U["runs 'vercel link' CLI under hood"]
  T --> V["readProjectLink()"]

  W["Deploy"] --> X["`eve deploy` runs `vercel deploy --prod`"]
  X --> Y["Build output from `buildAgentWorkspace` is used"]

  subgraph "File References"
    C -->|buildAgentWorkspace| "packages/eve/src/internal/vercel/build-agent-workspace.ts"
    D -->|assembleEveVercelServices| "packages/eve/src/internal/vercel/assemble-eve-services.ts"
    E -->|createMultiAgentSummary| "packages/eve/src/internal/vercel/build-agent-workspace.ts:20-34"
    F -->|buildMultiAgentLandingPage| "packages/eve/src/internal/vercel/build-multi-agent-landing-page.ts"
    I -->|service name utils| "packages/eve/src/internal/vercel/eve-service-contribution.ts"
    K -->|build environment utils| "packages/eve/src/internal/vercel/eve-service-contribution.ts"
    O -->|public vercel config API| "packages/eve/src/public/vercel/index.ts"
    T -->|project linking| "packages/eve/src/setup/vercel-project.ts"
    X -->|cli deploy flow| "docs/guides/deployment/vercel.mdx"
  end
```

---

## Summary Table: Key Functions and Their Roles

| Function/Module                          | Location                                              | Purpose                                                       |
|----------------------------------------|-------------------------------------------------------|---------------------------------------------------------------|
| `buildAgentWorkspace(workspace)`       | `internal/vercel/build-agent-workspace.ts`            | Main workspace build orchestrator for Vercel output          |
| `assembleEveVercelServices`             | `internal/vercel/assemble-eve-services.ts`             | Compose Vercel service and route models from agent info       |
| `createMultiAgentSummary(workspace)`    | `internal/vercel/build-agent-workspace.ts`             | Summarizes all workspace agents for transport and UI          |
| `withEve(config, options)`               | `public/vercel/index.ts`                               | Programmatic composition of Eve agent services into Vercel config |
| `createEveServiceName(name)`             | `internal/vercel/eve-service-contribution.ts`          | Derives stable Vercel service names from agent names          |
| `createIsolatedBuild(input)`              | `internal/vercel/eve-service-contribution.ts`          | Builds isolated service build root and command string         |
| `ensureLinkedVercelProject()`             | `setup/vercel-project.ts`                              | Link local directory with Vercel project via CLI               |
| `eve deploy` CLI command                  | CLI folder + docs guides                               | Builds and deploys linked project with Vercel                 |

---

## Conclusion

Eve's Vercel build and deployment system provides a robust and scalable method for organizing multi-agent conversational AI projects under a single workspace while giving each agent an isolated build and runtime environment on Vercel. It enforces best practices for routing, naming, and environment isolation, and integrates tightly with Vercel CLI for project linking, credential provisioning, and deployment observability.

Developers author and compose their project agents under `agents/` directories. Then, using `eve build`, `eve link`, and `eve deploy` or programmatic composition helpers like `withEve()`, they deploy complex Eve workloads to production on Vercel with transparent multi-agent routing and lifecycle handling.

---

## Sources

- `packages/eve/src/internal/vercel/build-agent-workspace.ts:1-93`  
- `packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts:37-135`  
- `packages/eve/src/internal/vercel/eve-service-contribution.ts:1-170`  
- `packages/eve/src/public/vercel/index.ts:1-164`  
- `packages/eve/src/public/vercel/index.integration.test.ts:1-166`  
- `packages/eve/src/internal/vercel/vercel-services-config.ts:1-204`  
- `packages/eve/src/internal/vercel/vercel-services-config.test.ts:1-43`  
- `packages/eve/src/setup/vercel-project.ts:1-178`  
- `docs/guides/deployment/vercel.mdx:1-143`

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/telemetry.md](docs/reference/telemetry.md)
- [packages/eve/src/cli/acp/command.ts](packages/eve/src/cli/acp/command.ts)
- [packages/eve/src/cli/agent-command.test.ts](packages/eve/src/cli/agent-command.test.ts)
- [packages/eve/src/cli/application-command.test.ts](packages/eve/src/cli/application-command.test.ts)
- [packages/eve/src/cli/application-command.ts](packages/eve/src/cli/application-command.ts)
- [packages/eve/src/cli/application-root.test.ts](packages/eve/src/cli/application-root.test.ts)
- [packages/eve/src/cli/application-root.ts](packages/eve/src/cli/application-root.ts)
- [packages/eve/src/cli/commands/agent-prompt/scaffold.md](packages/eve/src/cli/commands/agent-prompt/scaffold.md)
- [packages/eve/src/cli/commands/init-agent-workspace.ts](packages/eve/src/cli/commands/init-agent-workspace.ts)
- [packages/eve/src/cli/commands/init-git.scenario.test.ts](packages/eve/src/cli/commands/init-git.scenario.test.ts)
- [packages/eve/src/cli/commands/init-git.ts](packages/eve/src/cli/commands/init-git.ts)
- [packages/eve/src/cli/commands/init-install.ts](packages/eve/src/cli/commands/init-install.ts)
- [packages/eve/src/cli/commands/init-recovery.ts](packages/eve/src/cli/commands/init-recovery.ts)
- [packages/eve/src/cli/commands/init-target.integration.test.ts](packages/eve/src/cli/commands/init-target.integration.test.ts)
- [packages/eve/src/cli/commands/init-target.ts](packages/eve/src/cli/commands/init-target.ts)
- [packages/eve/src/cli/commands/init-telemetry.ts](packages/eve/src/cli/commands/init-telemetry.ts)
- [packages/eve/src/cli/commands/init.integration.test.ts](packages/eve/src/cli/commands/init.integration.test.ts)
- [packages/eve/src/cli/commands/init.ts](packages/eve/src/cli/commands/init.ts)
- [packages/eve/src/cli/invoke/command.ts](packages/eve/src/cli/invoke/command.ts)
- [packages/eve/src/cli/run.test.ts](packages/eve/src/cli/run.test.ts)
- [packages/eve/src/cli/run.ts](packages/eve/src/cli/run.ts)
- [packages/eve/src/cli/telemetry/index.test.ts](packages/eve/src/cli/telemetry/index.test.ts)
- [packages/eve/src/cli/telemetry/index.ts](packages/eve/src/cli/telemetry/index.ts)
- [packages/eve/src/evals/cli/eval.ts](packages/eve/src/evals/cli/eval.ts)
- [packages/eve/src/evals/runner/discover.integration.test.ts](packages/eve/src/evals/runner/discover.integration.test.ts)
- [packages/eve/src/evals/runner/discover.ts](packages/eve/src/evals/runner/discover.ts)
- [packages/eve/test/scenarios/eval-command-environment.scenario.test.ts](packages/eve/test/scenarios/eval-command-environment.scenario.test.ts)
- [packages/eve/test/scenarios/eve-init.scenario.test.ts](packages/eve/test/scenarios/eve-init.scenario.test.ts)

</details>



The `eve` Command Line Interface (CLI) is the primary tool for managing the lifecycle of an Eve agent. It provides commands to scaffold new projects, run a local development server with an interactive Terminal UI (TUI), build production artifacts, deploy agents, and inspect runtime telemetry and diagnostics. The CLI operates in a "filesystem-first" manner, automatically discovering capabilities like tools, skills, and channels based on the layout of your `agent/` directory.

The CLI is designed to enable a smooth, integrated development workflow that transitions naturally from scaffolding to local iterative development through the TUI, followed by building and deployment. Additionally, it provides commands for managing extensions, integrations, tracing, and telemetry.

---

## Core CLI Workflow Overview

The CLI commands orchestrate different subsystems and phases of Eve development. The following diagram maps primary CLI commands to key internal code entities, illustrating the overall flow:

**CLI Command to Code Entity Space**
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        RUN_CLI["runCli()"]
        INIT_CMD["runInitCommand()"]
        DEV_CMD["runDevelopmentTui()"]
        REG_CMD["runAddCommand()"]
        BUILD_CMD["runBuildCommand()"]
        DEPLOY_CMD["runDeployCommand()"]
        INFO_CMD["printApplicationInfo()"]
        SET_CMD["runSetCommand()"]
        EVAL_CMD["runEvalCommand()"]
    end

    subgraph "Internal Subsystems"
        SCAFFOLD["scaffoldBaseProject()"]
        AGENT_WORKSPACE["addAgentToProject()"]
        DEV_SERVER["createDevelopmentServer()"]
        REGISTRY_SDK["addRegistryItems()"]
    end

    RUN_CLI --> INIT_CMD
    RUN_CLI --> DEV_CMD
    RUN_CLI --> REG_CMD
    RUN_CLI --> BUILD_CMD
    RUN_CLI --> DEPLOY_CMD
    RUN_CLI --> INFO_CMD
    RUN_CLI --> SET_CMD
    RUN_CLI --> EVAL_CMD

    INIT_CMD --> SCAFFOLD
    INIT_CMD --> AGENT_WORKSPACE
    DEV_CMD --> DEV_SERVER
    REG_CMD --> REGISTRY_SDK
```
**Diagram Legend:**

- `runCli()` is the main CLI entry.
- `runInitCommand()` handles project scaffolding and initialization.
- `runDevelopmentTui()` starts the interactive terminal during `eve dev`.
- `runAddCommand()` interacts with the integrated registry to install packages.
- `runBuildCommand()`, `runDeployCommand()`, `printApplicationInfo()`, and `runSetCommand()` support build, deploy, info, and configuration commands.
- Internal functions like `scaffoldBaseProject()`, `addAgentToProject()`, and `createDevelopmentServer()` implement underlying logic.

Sources:  
[docs/reference/cli.md:8-30](), [packages/eve/src/cli/run.ts:1-181](), [packages/eve/src/cli/commands/init.ts:1-192](), [packages/eve/src/cli/commands/registry.ts:1-120]()

---

## CLI Commands

Eve ships a comprehensive set of commands to cover all agent development needs, from project creation to deployment.

| Command           | Purpose                                                                                                         |
|-------------------|-----------------------------------------------------------------------------------------------------------------|
| `eve`             | Run `eve init` when outside a project, or `eve dev` within a project.                                          |
| `eve init`         | Scaffold a new agent project or add an agent to an existing workspace or project. Supports model and reasoning options, and web channel flags. |
| `eve dev`          | Start the local dev server with the interactive Terminal UI. Also supports connecting to remote URLs.          |
| `eve info`         | Print the resolved agent application info: discovered capabilities, routes, artifacts, and diagnostics.        |
| `eve add`          | Install registry or third-party integrations like channels, connections, and extensions.                       |
| `eve registry`     | Manage the integration registry: list, search, and view available packages and catalogs.                        |
| `eve build`        | Compile the `.eve/` compile artifacts and build the host output directory for production deployment.           |
| `eve start`        | Serve the built production artifact from `.output/`.                                                          |
| `eve deploy`       | Deploy the built agent to Vercel production, linking the project and credentials as needed.                     |
| `eve set`          | Update the agent’s runtime configuration, including model and reasoning effort.                                |
| `eve logs`         | View diagnostic logs from development sessions.                                                               |
| `eve traces`       | Inspect locally captured agent traces with list and viewing commands.                                          |
| `eve acp`          | Run the agent as an ACP V1 agent over stdio for stable interaction.                                            |
| `eve invoke`       | Invoke tools or triggers directly from the CLI.                                                               |
| `eve eval`         | Run evaluation suites against local or remote agent targets. Supports tag filtering, concurrency, and reporting. |

All commands support various environment variables, flags, and arguments detailed extensively on the **[CLI Commands](#5.1)** page.

Sources:  
[docs/reference/cli.md:8-35](), [packages/eve/src/cli/run.ts:136-181](), [packages/eve/src/cli/commands/init.ts:130-172]()

---

## Terminal UI (TUI)

The `eve dev` command launches an interactive Terminal UI (TUI) that serves as the main runtime interface during development.

- The TUI provides a live prompt with line editing, typeahead completion, and navigation.
- Displays live logs in configurable display modes (raw, block, markdown).
- Supports messages queues and steering for asynchronous tooling.
- Shows live rebuild progress and hot reload information through the `DevBootProgressReporter`.
- Includes a prompter interface supporting human-in-the-loop (HITL) for tool interaction approvals.
- Manages lifecycle of subagents, message histories, and setup panels dynamically.

This tight integration of the TUI with the local dev server and runtime provides fast feedback cycles during agent development.

**TUI Context and Execution**
```mermaid
graph LR
    subgraph "User Input Domain"
        USER_COMMANDS["User CLI inputs"]
        PROMPTER["TUI Prompter / Line Editor"]
    end

    subgraph "Runtime Components"
        DEV_SERVER["DevelopmentServer"]
        BOOT_PROGRESS["DevBootProgressReporter"]
        TUI_MODULE["runDevelopmentTui()"]
        MESSAGE_QUEUE["Message Queue & Steering"]
    end

    USER_COMMANDS --> PROMPTER
    PROMPTER --> TUI_MODULE
    TUI_MODULE --> DEV_SERVER
    BOOT_PROGRESS --> TUI_MODULE
    DEV_SERVER --> MESSAGE_QUEUE
    MESSAGE_QUEUE --> TUI_MODULE
```

For detailed information on TUI features, command handling, and HITL flows, see **[Terminal UI (TUI)](#5.2)**.

Sources:  
[packages/eve/src/cli/run.ts:59-67](), [packages/eve/src/cli/run.ts:102-123](), [packages/eve/src/cli/dev/tui/tui.ts]()

---

## Registry & Integration Installer

Eve integrates third-party capabilities and official extensions via its registry system:

- Utilizes a shadcn-style registry format to list, describe, and deliver packages like connections, channels, and extensions.
- The `eve add <item>` command installs registry items into the agent’s directory structure (`agent/channels/`, `agent/connections/`, etc.), handling dependencies and file writes atomically.
- Supports searching and viewing registry catalogs with `eve registry list/search/view`.
- Integrations can trigger interactive setup flows with environment variable configuration and external service linking (`eve integration connect`).
- Registry management enforces install transactions and a pnpm build policy to ensure consistency and reproducible builds.
- Special preparation steps exist for projects using the web-chat channel and other complex integrations.

The registry subsystem streamlines extending Eve agents with rich external capabilities.

Sources:  
[packages/eve/src/cli/commands/registry.ts:1-120](), [docs/install-integrations.mdx:7-25]()

---

## CLI Telemetry

Eve includes an opt-out telemetry subsystem that collects anonymous CLI usage data to improve the developer experience.

- Captures information such as CLI version, OS, CPU architecture, and terminal status.
- Records executed commands, their outcomes, associated setup or onboarding steps timing, and bounded error categories without exposing sensitive details.
- For `eve dev`, tracks whether connected locally/remotely and UI mode (TUI or headless).
- Generates randomized persistent identifiers for CLI session, installation, and project, preserving privacy by hashing project details.
- Offers user commands to enable, disable, or check telemetry status.
- Setting `EVE_TELEMETRY_DISABLED=1` disables telemetry for single command invocations.
- Data is flushed via a detached process ensuring minimal impact on CLI responsiveness.
- Respects CI and container environments by using ephemeral telemetry IDs.

Telemetry details and control commands are documented on the **[CLI Telemetry](#5.4)** page.

Sources:  
[docs/reference/telemetry.md](), [packages/eve/src/cli/telemetry/index.ts:1-180]()

---

## Environment & Development Infrastructure

- The CLI auto-detects the project environment, including package managers (`pnpm`, `npm`, `yarn`, `bun`) to run scripts and installs correctly.
- Supports building development and production artifacts based on discovered configuration.
- Manages linking to Vercel projects to facilitate deployment, pulling AI Gateway credentials needed for authorized model access.
- During `eve init`, the CLI scaffolds the project structure and installs dependencies, optionally initializing Git.
- Model and reasoning options can be passed to configure the initial agent environment.
- The CLI invokes project discovery to resolve if it is operating as a standalone or multi-agent workspace.

This environment awareness and integration reduce friction in developing, deploying, and configuring Eve agents.

Sources:  
[packages/eve/src/cli/commands/init.ts:170-191](), [packages/eve/src/cli/commands/init-agent-workspace.ts:40-110](), [docs/reference/cli.md:36-61]()

---

For in-depth technical detail on all commands, arguments, environment variables, exit codes, and interactive terminal handling, see the following child pages:

- **[CLI Commands](#5.1)** — Detailed CLI command reference, options, and behavior.  
- **[Terminal UI (TUI)](#5.2)** — The interactive UI experience built into `eve dev`.  
- **[Registry & Integration Installer](#5.3)** — Managing and installing third-party and official Eve integrations.  
- **[CLI Telemetry](#5.4)** — The telemetry subsystem, event taxonomy, and privacy controls.  

These child pages provide comprehensive coverage of the CLI subsystem and its extensions.

Sources:  
All sources listed above collectively inform this parent page overview.

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/telemetry.md](docs/reference/telemetry.md)
- [packages/eve/scripts/copy-runtime-assets.mjs](packages/eve/scripts/copy-runtime-assets.mjs)
- [packages/eve/src/cli/commands/agent-instructions.test.ts](packages/eve/src/cli/commands/agent-instructions.test.ts)
- [packages/eve/src/cli/commands/agent-instructions.ts](packages/eve/src/cli/commands/agent-instructions.ts)
- [packages/eve/src/cli/commands/agent-prompt/build-and-verify.md](packages/eve/src/cli/commands/agent-prompt/build-and-verify.md)
- [packages/eve/src/cli/commands/agent-prompt/intro-handoff.md](packages/eve/src/cli/commands/agent-prompt/intro-handoff.md)
- [packages/eve/src/cli/commands/agent-prompt/intro-setup.md](packages/eve/src/cli/commands/agent-prompt/intro-setup.md)
- [packages/eve/src/cli/commands/agent-prompt/scaffold.md](packages/eve/src/cli/commands/agent-prompt/scaffold.md)
- [packages/eve/src/cli/commands/build.ts](packages/eve/src/cli/commands/build.ts)
- [packages/eve/src/cli/commands/channels.ts](packages/eve/src/cli/commands/channels.ts)
- [packages/eve/src/cli/commands/deploy.integration.test.ts](packages/eve/src/cli/commands/deploy.integration.test.ts)
- [packages/eve/src/cli/commands/deploy.ts](packages/eve/src/cli/commands/deploy.ts)
- [packages/eve/src/cli/commands/init-agent-workspace.ts](packages/eve/src/cli/commands/init-agent-workspace.ts)
- [packages/eve/src/cli/commands/init-git.scenario.test.ts](packages/eve/src/cli/commands/init-git.scenario.test.ts)
- [packages/eve/src/cli/commands/init-git.ts](packages/eve/src/cli/commands/init-git.ts)
- [packages/eve/src/cli/commands/init-install.ts](packages/eve/src/cli/commands/init-install.ts)
- [packages/eve/src/cli/commands/init-recovery.ts](packages/eve/src/cli/commands/init-recovery.ts)
- [packages/eve/src/cli/commands/init-target.integration.test.ts](packages/eve/src/cli/commands/init-target.integration.test.ts)
- [packages/eve/src/cli/commands/init-target.ts](packages/eve/src/cli/commands/init-target.ts)
- [packages/eve/src/cli/commands/init-telemetry.ts](packages/eve/src/cli/commands/init-telemetry.ts)
- [packages/eve/src/cli/commands/init.integration.test.ts](packages/eve/src/cli/commands/init.integration.test.ts)
- [packages/eve/src/cli/commands/init.ts](packages/eve/src/cli/commands/init.ts)
- [packages/eve/src/cli/commands/link.integration.test.ts](packages/eve/src/cli/commands/link.integration.test.ts)
- [packages/eve/src/cli/commands/link.ts](packages/eve/src/cli/commands/link.ts)
- [packages/eve/src/cli/commands/preconditions.ts](packages/eve/src/cli/commands/preconditions.ts)
- [packages/eve/src/cli/commands/register-project-commands.ts](packages/eve/src/cli/commands/register-project-commands.ts)
- [packages/eve/src/cli/run.test.ts](packages/eve/src/cli/run.test.ts)
- [packages/eve/src/cli/run.ts](packages/eve/src/cli/run.ts)
- [packages/eve/src/cli/telemetry/index.test.ts](packages/eve/src/cli/telemetry/index.test.ts)
- [packages/eve/src/cli/telemetry/index.ts](packages/eve/src/cli/telemetry/index.ts)
- [packages/eve/src/internal/nitro/host/build-application.scenario.test.ts](packages/eve/src/internal/nitro/host/build-application.scenario.test.ts)
- [packages/eve/src/internal/nitro/host/build-application.ts](packages/eve/src/internal/nitro/host/build-application.ts)
- [packages/eve/src/internal/nitro/host/types.ts](packages/eve/src/internal/nitro/host/types.ts)
- [packages/eve/src/internal/testing/package-process.ts](packages/eve/src/internal/testing/package-process.ts)
- [packages/eve/src/internal/workflow-bundle/eve-service-route-output.ts](packages/eve/src/internal/workflow-bundle/eve-service-route-output.ts)
- [packages/eve/src/internal/workflow-bundle/vercel-workflow-output.ts](packages/eve/src/internal/workflow-bundle/vercel-workflow-output.ts)
- [packages/eve/src/setup/boxes/deploy-project.test.ts](packages/eve/src/setup/boxes/deploy-project.test.ts)
- [packages/eve/src/setup/boxes/deploy-project.ts](packages/eve/src/setup/boxes/deploy-project.ts)
- [packages/eve/src/setup/flows/deploy.test.ts](packages/eve/src/setup/flows/deploy.test.ts)
- [packages/eve/src/setup/vercel-project-framework.ts](packages/eve/src/setup/vercel-project-framework.ts)
- [packages/eve/test/scenarios/cli.scenario.test.ts](packages/eve/test/scenarios/cli.scenario.test.ts)
- [packages/eve/test/scenarios/eve-init.scenario.test.ts](packages/eve/test/scenarios/eve-init.scenario.test.ts)

</details>



The Eve CLI is the primary interface for managing the lifecycle of an agent, from initial scaffolding and local development to production deployment and evaluation. It is distributed via the `eve` package and typically invoked using `npx eve` or scripts defined in a project's `package.json`.

Commands operate in a filesystem-aware manner, usually from the application root or any directory beneath it. Running `eve` with no arguments performs initialization if no Eve project exists, or starts development if inside an existing Eve application [docs/reference/cli.md:6-6]().

## Overview of Command Architecture

The CLI is implemented using the `commander` package in `packages/eve/src/cli/run.ts`. This file registers all top-level and nested commands, dispatching to corresponding handler functions and delegating to specialized modules [packages/eve/src/cli/run.ts:1-140]().

Commands route through the following layers:

- `createCliProgram` defines all commands and options with help text and argument parsing.
- Context resolution locates the Eve application root and project layout.
- Command handlers load runtime modules dynamically, allowing efficient startup and modular design.
- Commands may integrate with internal modules for scaffolding, compiling, deploying, etc.

A representative CLI flow diagram:

```mermaid
flowchart LR
  CLI["eve command"] --> PARSE["Commmand Parsing (commander)"]
  PARSE --> CONTEXT["Resolve Application Context (resolveCliApplicationProject)"]
  CONTEXT --> HANDLER["Command Handlers"]
  HANDLER --> MODULES["Internal Eve Modules (init, dev, build, etc.)"]
  MODULES --> ACTION["Perform action and produce output"]
```

**Sources**: [packages/eve/src/cli/run.ts:1-140](), [docs/reference/cli.md:6-6]()


## Command Reference

### 1. `eve init`

Initialize a new Eve agent project or add an agent to an existing project.

#### Usage
```bash
eve init [target] [--model <provider/model-id>] [--reasoning <effort>] [--channel-web-nextjs]
```

- `target`: directory to create or augment. Defaults to current directory (`.`).
- `--model`: specify AI model provider and ID.
- `--reasoning`: reasoning effort level (e.g., none, low, medium, high).
- `--channel-web-nextjs`: scaffolds a Next.js channel (only when creating new).

#### Behavior
- **Target resolution:** The CLI resolves if the target is:
  - A fresh directory (possibly empty or contains only environment metadata files)
  - An existing Eve project or workspace,
  - Or an existing non-agent project (to which agent files can be added)

- **Fresh project scaffold:**
  - Creates new directory if needed.
  - Validates project name.
  - Creates base scaffold (`agent/`, config files).
  - Initializes Git repository if available.
  - Runs package manager install.
  - Scaffolds web channels if `--channel-web-nextjs` is set.

- **Adding agent to existing project:**
  - Adds the `agent/` directory and dependencies.
  - Validates model and reasoning options.
  - Prevents overwriting non-agent files.
  - Refuses unsupported flags like `--channel-web-nextjs`.

- **Handoff and UI:**
  - Opens the terminal UI (TUI) interactive environment if running in an interactive terminal.
  - In non-interactive mode, returns after scaffolding.
  - If a coding agent is detected (via env vars), uses a headless REPL mode.
  - Provides user instructions and setup summaries in the terminal.

#### Key Functions/Classes

- `resolveInitTarget` classifies the target directory and conflicts before scaffolding [packages/eve/src/cli/commands/init-target.ts:50-192]().
- `runInitCommand` orchestrates the process: resolves target, scaffolds, installs dependencies, initializes Git, and handles TUI handoff [packages/eve/src/cli/commands/init.ts:120-210]().
- `addAgentToProject` manipulates existing projects to add agent scaffolding [packages/eve/src/setup/scaffold/create/add-to-project.js]().
- `scaffoldBaseProject` bootstraps a fresh Eve project [packages/eve/src/setup/scaffold/index.js:20-140]().

#### Environment Variable:
- `EVE_INIT_PACKAGE_SPEC` overrides the Eve package version used for scaffolding.

#### Exit Codes:
- `0` on success
- Non-zero on errors such as target conflicts or scaffolding failure.

```mermaid
flowchart TD
  subgraph CLI["eve init"]
    ResolveTarget["resolveInitTarget()"]
    Scaffold["scaffoldBaseProject() or addAgentToProject()"]
    InstallDeps["runPackageManagerInstall()"]
    GitInit["tryInitializeGit()"]
    PostInit["TUI or handoff"]
  end

  CLI --> ResolveTarget --> Scaffold --> InstallDeps --> GitInit --> PostInit
```

**Sources**: [packages/eve/src/cli/commands/init.ts:40-210](), [packages/eve/src/cli/commands/init-target.ts:50-192](), [docs/reference/cli.md:42-60](), [packages/eve/src/cli/commands/init.integration.test.ts:130-175]()



### 2. `eve dev`

Starts the local development server and opens the interactive Terminal UI (TUI).

#### Usage
```bash
eve dev [<url>] [--input <text>] [--no-ui]
```

- Optional `<url>` connects the TUI client to a remote deployment.
- `--input <text>` prefill a prompt (useful for quick commands).
- `--no-ui` starts the server headless without the TUI.

#### Behavior
- Detects if the provided URL is remote or runs the local Nitro-based server.
- Watches authored source files (`agent/`) for changes, triggering live rebuilds.
- Streams boot and rebuild progress to the TUI.
- Uses Nitro's server creation logic for local development [packages/eve/src/cli/run.ts:121-135]().
- Supports connecting TUI to remote agents for integrated control.

#### Key Functions/Classes
- `createDevelopmentServer` creates the local Nitro HTTP server runtime [packages/eve/src/cli/dev/local-server-process.ts].
- Dev boot progress streamed by `createDevBootProgressReporter`.
- The TUI implementation handles prompt input, history, and interaction [packages/eve/src/cli/dev/tui/tui.ts].

```mermaid
flowchart TD
  subgraph CLI["eve dev command"]
    ParseArgs["Parse options and URL"]
    DetermineMode["Determine local vs remote target"]
    StartServer["Start local Nitro server (if no URL)"]
    StartTUI["Start Terminal UI"]
    FileWatcher["Watch agent/ source for changes"]
    BuildTrigger["Trigger recompilation on change"]
  end

  CLI --> ParseArgs --> DetermineMode
  DetermineMode -->|Local| StartServer --> FileWatcher --> BuildTrigger
  DetermineMode -->|Remote| StartTUI
  StartServer --> StartTUI
  BuildTrigger --> StartTUI
```

**Sources**: [packages/eve/src/cli/run.ts:100-135](), [docs/reference/cli.md:16-18]()

---

### 3. `eve set`

Modifies the root agent's model and reasoning configuration programmatically.

#### Usage
```bash
eve set [--model <model>] [--reasoning <effort>]
```

- `--model` updates the AI model ID used by the root agent.
- `--reasoning` updates the reasoning effort level (from `none` up to `xhigh`).

#### Behavior
- Updates the `defineAgent` call in `agent/agent.ts` to reflect new model or reasoning settings.
- Validates input and rejects unsupported values early.
- Designed to be scriptable and integrated into workflows.

#### Key Functions
- `runSetCommand` handles the command logic, performing file edits and validations [packages/eve/src/cli/commands/set.ts].

**Sources**: [docs/reference/cli.md:31-31](), [packages/eve/src/cli/run.test.ts:100-120]()


---

### 4. `eve build` and `eve start`

Compile and serve the production build output.

#### `eve build`
- Compiles the agent and application sources into `.eve/` and `.output/` directories.
- Supports options like `--profile` for build profiling and `--skip-sandbox-prewarm`.
- For workspace projects, builds individual agents.
- Initiates Nitro-based production builds.

#### `eve start`
- Serves the production build output via an HTTP server.
- Uses Nitro's production server startup to launch.

#### Key Functions
- `registerBuildCommand` registers and implements `build` command logic [packages/eve/src/cli/commands/build.ts].
- Nitro host creation and build occur in `buildApplication` and `startProductionServer` [packages/eve/src/internal/nitro/host/build-application.ts].

```mermaid
flowchart LR
  EveBuild["eve build"] --> Compile["Compile agent source to artifacts"]
  Compile --> Bundle["Bundle for Nitro"]
  Bundle --> Output["Write to .output/"]
  EveStart["eve start"] --> Load["Load .output/ Nitro"]
  Load --> Serve["Serve HTTP requests"]
```

**Sources**: [packages/eve/src/cli/commands/build.ts:20-100](), [docs/reference/cli.md:14-15]()


---

### 5. `eve info`

Prints detailed resolved agent application information including compilation and discovery diagnostics.

#### Usage
```bash
eve info [--json]
```

- Shows discovered tools, skills, subagents, channels, schedules.
- Provides artifact paths and diagnostic reports.
- Supports JSON output for automation.

#### Key Functions
- Calls `printApplicationInfo` with application root and options [packages/eve/src/cli/run.ts:70-76]().

**Sources**: [docs/reference/cli.md:14-15](), [packages/eve/src/cli/run.ts:72-123]()

---

### 6. `eve link`

Links the local directory with a Vercel project for deployment and pulls AI Gateway API credentials.

#### Usage
```bash
eve link
```

- Runs an interactive flow to authenticate, select or create a Vercel project.
- Persists linking information locally.
- Ensures the environment is ready for deployment and AI Gateway access.

#### Key Functions
- Implements `ensureLinkedVercelProject` which interacts with the Vercel CLI [packages/eve/src/setup/vercel-project.ts:70-88]().
- Checks Vercel authentication status.

**Sources**: [docs/reference/cli.md:23-23](), [packages/eve/src/setup/vercel-project.ts:69-88]()


---

### 7. `eve deploy`

Builds and deploys the agent application to Vercel production.

#### Usage
```bash
eve deploy
```

- Invokes a full production build (`eve build`).
- Pushes artifacts to Vercel using linked project information.
- Supports workspace roots with multiple agents.

**Sources**: [docs/reference/cli.md:24-24](), [packages/eve/src/cli/commands/deploy.ts]()


---

### 8. `eve channels add` and `eve channels list`

Manage user-authored channels:

- `channels list`: Lists all channels authored in the current project.
- `channels add`: Adds a new channel scaffold from templates or registries.

They operate within the context of the current Eve agent project.

**Sources**: [packages/eve/src/cli/run.ts:166-180](), [docs/reference/cli.md:28-28]()

---

### 9. `eve logs`

Manage and display diagnostic logs from the development server.

- `logs`: Shows the most recent Eve dev diagnostic log.
- `logs ls`: Lists available diagnostic logs.
- Used for debugging runtime and development issues.

**Sources**: [docs/reference/cli.md:20-21](), [packages/eve/src/cli/run.ts:150-160]()

---

### 10. `eve traces`

List and view locally captured OpenTelemetry traces for agent instrumentation.

- `traces ls`: Lists trace files by recency.
- `traces <trace id>`: Displays the span tree for a trace.

**Sources**: [docs/reference/cli.md:22-23]()

---

### 11. `eve acp`

Runs an Agent Communication Protocol server over stdio or HTTP for interacting with agents in a stable manner.

**Sources**: [docs/reference/cli.md:19-19]()

---

### 12. `eve invoke`

Invoke tools or workflows programmatically from the CLI for testing or integration.

**Sources**: [docs/reference/cli.md:14-14]()

---

### 13. `eve eval`

Runs evaluation suites defined in `evals/` directories to test agent capabilities.

- Supports local or remote target evaluation.
- Includes options for strict mode and reporting.

**Sources**: [packages/eve/src/cli/run.ts:75-94](), [docs/reference/cli.md:25-25]()


---

## Common Environment Variables for CLI Commands

| Variable                       | Purpose                                                                                               |
|-------------------------------|-----------------------------------------------------------------------------------------------------|
| `EVE_INIT_PACKAGE_SPEC`        | Overrides Eve package version used during `eve init`.                                               |
| `EVE_DEV_OFFICIAL_REGISTRY_URL`| Overrides official registry URL for development/testing purposes.                                   |
| `PORT`                        | Sets the server port for `eve start` and `eve dev` (default 3000).                                 |
| `EVE_TELEMETRY_DISABLED`       | Disables CLI telemetry collection for the invocation.                                               |

**Sources**: [packages/eve/src/cli/commands/init.ts:90-105](), [docs/reference/cli.md:6-6]()


---

## CLI Command to Code Entity Mapping

This diagram bridges the primary CLI commands to their core implementation functions and modules:

```mermaid
graph TD
    CLI_INIT["eve init"]
    CLI_DEV["eve dev"]
    CLI_SET["eve set"]
    CLI_BUILD["eve build"]
    CLI_START["eve start"]
    CLI_INFO["eve info"]
    CLI_LINK["eve link"]
    CLI_DEPLOY["eve deploy"]
    CLI_CHANNELS_LIST["eve channels list"]
    CLI_LOGS["eve logs"]
    CLI_TRACES["eve traces"]
    CLI_ACP["eve acp"]
    CLI_INVOKE["eve invoke"]
    CLI_EVAL["eve eval"]

    initModule["#cli/commands/init.js\nrunInitCommand()"]
    devModule["#cli/dev/local-server-process.js\ncreateDevelopmentServer()"]
    setModule["#cli/commands/set.js\nrunSetCommand()"]
    buildModule["#cli/commands/build.js\nregisterBuildCommand()"]
    startModule["#internal/nitro/host.js\nstartProductionServer()"]
    infoModule["#cli/commands/info.js\nprintApplicationInfo()"]
    linkModule["#setup/vercel-project.js\nensureLinkedVercelProject()"]
    deployModule["#cli/commands/deploy.js\nrunDeployCommand()"]
    channelsModule["#cli/commands/channels.js\nrunChannelsListCommand()"]
    logsModule["#cli/commands/logs.js\nrunLogsCommand()"]
    tracesModule["#cli/commands/traces.js\nrunTracesCommand()"]
    acpModule["#cli/acp/command.js\nrunAcpServer()"]
    invokeModule["#cli/invoke/command.js\nrunInvoke()"]
    evalModule["#evals/cli/eval.js\nrunEvalCommand()"]

    CLI_INIT --> initModule
    CLI_DEV --> devModule
    CLI_SET --> setModule
    CLI_BUILD --> buildModule
    CLI_START --> startModule
    CLI_INFO --> infoModule
    CLI_LINK --> linkModule
    CLI_DEPLOY --> deployModule
    CLI_CHANNELS_LIST --> channelsModule
    CLI_LOGS --> logsModule
    CLI_TRACES --> tracesModule
    CLI_ACP --> acpModule
    CLI_INVOKE --> invokeModule
    CLI_EVAL --> evalModule
```

**Sources**: [packages/eve/src/cli/run.ts:1-180](), [packages/eve/src/cli/commands/init.ts:40-210](), [packages/eve/src/cli/commands/build.ts:20-100](), [packages/eve/src/cli/commands/init.integration.test.ts:120-175](), [docs/reference/cli.md:6-61]()



---

## Init Target Resolution and Recovery

When running `eve init [target]`, the CLI must resolve the meaning of `target` to act appropriately:

- If the directory does not exist: considered a fresh project creation.
- If the directory exists and is empty or contains only environment files (like `.gitignore`, `.editorconfig`), it is also considered fresh.
- If the directory contains an existing Eve project or nested agents, the command refuses to overwrite but can add agents to existing projects.
- If the directory contains unrelated non-empty files, the CLI refuses with a clear error listing entries.
- Path traversal outside the parent directory is prevented for safety.

The resolution logic is implemented in the `resolveInitTarget` function [packages/eve/src/cli/commands/init-target.ts:40-192]().

In case of errors during scaffolding or package installation, recovery procedures:

- Remove partially created files/directories if the policy is to "remove".
- Rename scaffold directories for inspection if a failure happens during a fresh scaffold ("clear" policy).
- Emit telemetry events indicating the cause of setup failure.

Recovery mechanisms ensure the filesystem is left in a consistent state, avoiding corrupt partial projects [packages/eve/src/cli/commands/init-recovery.ts](), [packages/eve/src/cli/commands/init-telemetry.ts]().

```mermaid
flowchart TD
  InputTarget["User-supplied target"]
  PathCheck["Check if path exists and type"]
  EmptyOrEnvOnly["Empty or environment-only entries?"]
  ExistingEve["Existing Eve project detected?"]
  NonEmptyNonEve["Non-empty directory with non-agent files?"]
  Outcome["Outcome"]
  Recovery["Recovery and cleanup on failure"]

  InputTarget --> PathCheck
  PathCheck -->|Missing| OutcomeFreshCreate["Fresh project creation"]
  PathCheck -->|Directory| EmptyOrEnvOnly
  EmptyOrEnvOnly -->|Yes| OutcomeFreshCreate
  EmptyOrEnvOnly -->|No| ExistingEve
  ExistingEve -->|Yes| OutcomeErrorExisting["Error: project already exists"]
  ExistingEve -->|No| NonEmptyNonEve
  NonEmptyNonEve -->|Yes| OutcomeErrorConflict["Error: non-empty directory conflict"]
  NonEmptyNonEve -->|No| OutcomeAddToExisting["Add agent to existing project"]

  OutcomeFreshCreate --> Recovery
  OutcomeAddToExisting --> Outcome["Proceed with Add Mode"]
  OutcomeErrorExisting --> Outcome
  OutcomeErrorConflict --> Outcome
```

**Sources**: [packages/eve/src/cli/commands/init-target.ts:40-192](), [packages/eve/src/cli/commands/init-recovery.ts](), [packages/eve/src/cli/commands/init-telemetry.ts]()



---

## CLI Exit Codes

The Eve CLI emits standard exit codes to indicate process results:

| Exit Code | Meaning                                                                   |
| --------- | ------------------------------------------------------------------------- |
| `0`       | Success.                                                                 |
| `1`       | General command failure (e.g., build error, eval failure).               |
| `2`       | Input required in non-interactive mode (e.g., during `eve add` command). |

Commands may emit other codes for specific error conditions or early exits, but these cover the vast majority of invocation results [packages/eve/src/cli/commands/registry.ts:192-201]().

---

## CLI Telemetry

By default, Eve collects anonymized telemetry on command usage to improve the CLI experience.

- Telemetry collects CLI command names (from an allowlist), platform data, version, session identifiers.
- Does not collect user content like arguments, error details, environment vars, or file paths.
- Telemetry can be disabled per machine by `eve telemetry disable` or for a single command by `EVE_TELEMETRY_DISABLED=1`.
- On interactive terminals, users are notified once.
- Telemetry data includes setup step results and failures, success outcomes, and trace context.

Telemetry helps improve onboarding flows like `eve init` and development commands.

**Sources**: [packages/eve/src/cli/telemetry/index.ts:20-200](), [docs/reference/telemetry.md]()

---

# Summary

The Eve CLI provides a rich set of commands managing:

- Agent scaffolding and initialization (`eve init`),
- Local development with live recompilation and TUI (`eve dev`),
- Configuration adjustment (`eve set`),
- Production compilation and serving (`eve build`, `eve start`),
- Vercel platform integration (`eve link`, `eve deploy`),
- Registry and extension management (`eve add`, `eve registry`, `eve extension`),
- Channel and log management (`eve channels`, `eve logs`, `eve traces`),
- Tool invocation and evaluation (`eve invoke`, `eve eval`),
- And agent protocol communications (`eve acp`).

Command implementations tie closely to the filesystem layout and agent compilation/runtime enabling powerful workflows.

---

# References

- CLI commands entry and registration: [packages/eve/src/cli/run.ts:1-140]()
- Initialization workflow: [packages/eve/src/cli/commands/init.ts:40-210]()
- Init target resolution: [packages/eve/src/cli/commands/init-target.ts:40-192]()
- Build command: [packages/eve/src/cli/commands/build.ts:20-100]()
- Telemetry module: [packages/eve/src/cli/telemetry/index.ts:20-200]()
- CLI reference documentation: [docs/reference/cli.md:1-61]()

---

# Page: Terminal UI (TUI)

# Terminal UI (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/dev-tui.md](docs/guides/dev-tui.md)
- [packages/eve/src/cli/dev/run-interactive-ui.ts](packages/eve/src/cli/dev/run-interactive-ui.ts)
- [packages/eve/src/cli/dev/tui/blocks.test.ts](packages/eve/src/cli/dev/tui/blocks.test.ts)
- [packages/eve/src/cli/dev/tui/blocks.ts](packages/eve/src/cli/dev/tui/blocks.ts)
- [packages/eve/src/cli/dev/tui/command-typeahead.test.ts](packages/eve/src/cli/dev/tui/command-typeahead.test.ts)
- [packages/eve/src/cli/dev/tui/command-typeahead.ts](packages/eve/src/cli/dev/tui/command-typeahead.ts)
- [packages/eve/src/cli/dev/tui/line-editor.test.ts](packages/eve/src/cli/dev/tui/line-editor.test.ts)
- [packages/eve/src/cli/dev/tui/line-editor.ts](packages/eve/src/cli/dev/tui/line-editor.ts)
- [packages/eve/src/cli/dev/tui/markdown.test.ts](packages/eve/src/cli/dev/tui/markdown.test.ts)
- [packages/eve/src/cli/dev/tui/markdown.ts](packages/eve/src/cli/dev/tui/markdown.ts)
- [packages/eve/src/cli/dev/tui/message-queue.test.ts](packages/eve/src/cli/dev/tui/message-queue.test.ts)
- [packages/eve/src/cli/dev/tui/message-queue.ts](packages/eve/src/cli/dev/tui/message-queue.ts)
- [packages/eve/src/cli/dev/tui/prompt-command-handler.test.ts](packages/eve/src/cli/dev/tui/prompt-command-handler.test.ts)
- [packages/eve/src/cli/dev/tui/prompt-command-handler.ts](packages/eve/src/cli/dev/tui/prompt-command-handler.ts)
- [packages/eve/src/cli/dev/tui/prompt-commands.test.ts](packages/eve/src/cli/dev/tui/prompt-commands.test.ts)
- [packages/eve/src/cli/dev/tui/prompt-commands.ts](packages/eve/src/cli/dev/tui/prompt-commands.ts)
- [packages/eve/src/cli/dev/tui/runner.test.ts](packages/eve/src/cli/dev/tui/runner.test.ts)
- [packages/eve/src/cli/dev/tui/runner.ts](packages/eve/src/cli/dev/tui/runner.ts)
- [packages/eve/src/cli/dev/tui/setup-commands.test.ts](packages/eve/src/cli/dev/tui/setup-commands.test.ts)
- [packages/eve/src/cli/dev/tui/setup-commands.ts](packages/eve/src/cli/dev/tui/setup-commands.ts)
- [packages/eve/src/cli/dev/tui/setup-flow.ts](packages/eve/src/cli/dev/tui/setup-flow.ts)
- [packages/eve/src/cli/dev/tui/setup-issues.integration.test.ts](packages/eve/src/cli/dev/tui/setup-issues.integration.test.ts)
- [packages/eve/src/cli/dev/tui/setup-issues.test.ts](packages/eve/src/cli/dev/tui/setup-issues.test.ts)
- [packages/eve/src/cli/dev/tui/setup-issues.ts](packages/eve/src/cli/dev/tui/setup-issues.ts)
- [packages/eve/src/cli/dev/tui/setup-panel.test.ts](packages/eve/src/cli/dev/tui/setup-panel.test.ts)
- [packages/eve/src/cli/dev/tui/setup-panel.ts](packages/eve/src/cli/dev/tui/setup-panel.ts)
- [packages/eve/src/cli/dev/tui/setup-selection-input.test.ts](packages/eve/src/cli/dev/tui/setup-selection-input.test.ts)
- [packages/eve/src/cli/dev/tui/setup-selection-input.ts](packages/eve/src/cli/dev/tui/setup-selection-input.ts)
- [packages/eve/src/cli/dev/tui/stream-format.test.ts](packages/eve/src/cli/dev/tui/stream-format.test.ts)
- [packages/eve/src/cli/dev/tui/stream-format.ts](packages/eve/src/cli/dev/tui/stream-format.ts)
- [packages/eve/src/cli/dev/tui/subagent-pump.test.ts](packages/eve/src/cli/dev/tui/subagent-pump.test.ts)
- [packages/eve/src/cli/dev/tui/subagent-pump.ts](packages/eve/src/cli/dev/tui/subagent-pump.ts)
- [packages/eve/src/cli/dev/tui/terminal-renderer.test.ts](packages/eve/src/cli/dev/tui/terminal-renderer.test.ts)
- [packages/eve/src/cli/dev/tui/terminal-renderer.ts](packages/eve/src/cli/dev/tui/terminal-renderer.ts)
- [packages/eve/src/cli/dev/tui/test/mock-terminal.ts](packages/eve/src/cli/dev/tui/test/mock-terminal.ts)
- [packages/eve/src/cli/dev/tui/tui.ts](packages/eve/src/cli/dev/tui/tui.ts)
- [packages/eve/src/cli/ui/live-row.ts](packages/eve/src/cli/ui/live-row.ts)
- [packages/eve/src/cli/ui/terminal-text.test.ts](packages/eve/src/cli/ui/terminal-text.test.ts)
- [packages/eve/src/cli/ui/terminal-text.ts](packages/eve/src/cli/ui/terminal-text.ts)
- [packages/eve/src/internal/nitro/routes/info.test.ts](packages/eve/src/internal/nitro/routes/info.test.ts)
- [packages/eve/src/internal/nitro/routes/info.ts](packages/eve/src/internal/nitro/routes/info.ts)
- [packages/eve/src/self-modification/classify-registry-item.test.ts](packages/eve/src/self-modification/classify-registry-item.test.ts)
- [packages/eve/src/self-modification/extension/classify-registry-item.ts](packages/eve/src/self-modification/extension/classify-registry-item.ts)
- [packages/eve/src/self-modification/extension/tools/search_registry.ts](packages/eve/src/self-modification/extension/tools/search_registry.ts)
- [packages/eve/src/self-modification/registry-add.test.ts](packages/eve/src/self-modification/registry-add.test.ts)
- [packages/eve/src/self-modification/search-registry.test.ts](packages/eve/src/self-modification/search-registry.test.ts)
- [packages/eve/src/setup/flows/model.test.ts](packages/eve/src/setup/flows/model.test.ts)
- [packages/eve/src/setup/flows/model.ts](packages/eve/src/setup/flows/model.ts)
- [packages/eve/src/setup/flows/registry.test.ts](packages/eve/src/setup/flows/registry.test.ts)
- [packages/eve/src/setup/flows/registry.ts](packages/eve/src/setup/flows/registry.ts)
- [packages/eve/test/scenarios/agent-info-route.scenario.test.ts](packages/eve/test/scenarios/agent-info-route.scenario.test.ts)
- [packages/eve/test/tui-client/lib/server.ts](packages/eve/test/tui-client/lib/server.ts)
- [packages/eve/test/tui-client/tui-packed-install-model.ts](packages/eve/test/tui-client/tui-packed-install-model.ts)

</details>



The Terminal UI (TUI) is the primary interactive interface for developers building with Eve. Launched via the `eve dev` command, it provides a real-time dashboard for agent development, including live rebuild status, log streaming, and an interactive prompter for testing and Human-in-the-Loop (HITL) interactions [docs/guides/dev-tui.md:6-10]().

## Architecture & Data Flow

The TUI is implemented as a sophisticated terminal rendering system centered around the `TerminalRenderer` class [packages/eve/src/cli/dev/tui/terminal-renderer.ts:1-215](). This class manages rendering the terminal screen, handling prompt input, showing message streams, and coordinating complex UI panels such as setup flows, HITL approvals, and log display modes. The renderer uses helper modules that implement the line editor, prompt command execution, typeahead, markdown/block rendering, and more.

The TUI interaction is coordinated by the `EveTUIRunner` [packages/eve/src/cli/dev/tui/runner.ts:1-180](), which acts as the session controller. It connects to an `Eve Client` instance communicating with the local or remote Eve Dev Server, streams events representing turn states, tool calls, assistant responses, and inputs, and sends user commands and approvals back.

### Key Runtime Subsystems and Data Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    User["User Terminal Input"] 
    Prompt["Prompt System"]
    Commands["Slash Commands (/model, /add, /deploy, /exit, etc)"]
    HITL["Human-in-the-Loop Approvals & Questions"]
    Output["Agent Responses & Logs"]
  end

  subgraph "Code Entity Space"
    TerminalRenderer["TerminalRenderer"]
    LineEditor["LineEditor (multi-line prompt editor)"]
    CommandTypeahead["CommandTypeahead"]
    MessageQueue["MessageQueue (queued inputs)"]
    SetupPanel["SetupPanel (interactive bounded UI)"]
    RendererRunner["EveTUIRunner (session controller)"]
    Client["Eve Client (network interface)"]
    PromptCommandHandler["PromptCommandHandler (slash commands)"]
    SubagentPump["SubagentPump (managing subagent streaming)"]
  end

  User -->|Types input| LineEditor
  LineEditor --> TerminalRenderer
  TerminalRenderer --> RendererRunner
  RendererRunner --> Client
  Client --> RendererRunner
  RendererRunner --> TerminalRenderer
  TerminalRenderer --> Output

  TerminalRenderer --> CommandTypeahead
  TerminalRenderer --> SetupPanel
  TerminalRenderer --> MessageQueue

  Commands -->|Triggered by input| PromptCommandHandler
  PromptCommandHandler --> RendererRunner

  RendererRunner -->|Manages| SubagentPump
  SubagentPump --> Client

  HITL --> SetupPanel
  SetupPanel --> TerminalRenderer
```

This data flow highlights the mapping from user input in natural language or commands to concrete code entities managing UI state and network interaction.

Sources: [packages/eve/src/cli/dev/tui/terminal-renderer.ts:1-215](), [packages/eve/src/cli/dev/tui/runner.ts:1-180](), [docs/guides/dev-tui.md:6-82]().

## Key Features

### 1. Prompt and Line Editor

The prompt input uses the `LineEditor` component, which supports:

- Multi-line editing within the terminal.
- Command history navigation.
- Cursor movement and visible line calculations accommodating wide Unicode characters.
- Stripping of ANSI/paste control characters for clean input.

The line editor integrates command typeahead to suggest prompt commands (e.g., `/model`, `/exit`) as the user types [packages/eve/src/cli/dev/tui/line-editor.ts:105-117](), [packages/eve/src/cli/dev/tui/command-typeahead.ts:1-80]().

### 2. Command Typeahead

As a user types a slash command, the TUI provides inline completions and a selectable list of available commands defined in `PROMPT_COMMANDS`. Up/down arrow keys navigate suggestions and Enter accepts them, speeding up command entry [packages/eve/src/cli/dev/tui/command-typeahead.ts:1-110]().

### 3. Message Queue and Steering

To avoid losing input when the agent is still processing a turn, the TUI supports a message queue. Users can type new prompts even during an active assistant turn; these messages queue up to a limit (usually 5) [packages/eve/src/cli/dev/tui/message-queue.ts:10-150]().

If the user presses `Esc` or `Ctrl+C` while multiple messages are queued, the oldest queued message will immediately "steer" the agent's attention. This dispatches a cooperative cancel for the current turn via the `cancel` route and starts the new turn with the queued input, allowing responsive interaction during long operations.

### 4. Subagent Pump

The TUI includes a subagent pumping mechanism encapsulated in the `SubagentPump` module, which manages subagent process streaming, logs, and responses. This allows the main TUI session to seamlessly show subagent outputs as part of the conversation or tooling flow [packages/eve/src/cli/dev/tui/subagent-pump.ts:1-60]().

### 5. Setup Panels and Interactive Configuration

The TUI supports bordered configuration panels called `SetupPanel`. These provide interactive flow UIs for:

- Selecting and configuring AI models (`/model` command).
- Adding integrations and registry items (`/add` command).
- Deploying agents (`/deploy` command).
- Responding to HITL approval requests (tool call confirmations).

Panels support multi-select questions, text input, model field editing, and provider pickers. The renderer drives these interactive components through structured `readSelect`, `readText`, `readModelEditor`, and `readProviderPicker` APIs [packages/eve/src/cli/dev/tui/setup-panel.ts:1-200](), [packages/eve/src/cli/dev/tui/setup-commands.ts:1-165]().

### 6. Block and Markdown Rendering

The TUI supports rich content rendering in the terminal by rendering "blocks" such as markdown, code, tool outputs, and diagnostics. The `renderBlockLines` function transforms these logical blocks into terminal lines with appropriate ANSI decorations and colors [packages/eve/src/cli/dev/tui/blocks.ts:90-120]().

### 7. Log Display Modes

Users can toggle log filtering modes dynamically between:

- Showing all logs.
- Showing only stderr streams.
- Showing only sandbox outputs.
- Hiding all logs.

This cycling is implemented via the `nextLogDisplayMode` function and affects how the TUI filters log rendering in the scrollback [packages/eve/src/cli/dev/tui/log-display-mode.ts:1-27](), [docs/guides/dev-tui.md:74-74]().

### 8. HITL Prompter

For Human-in-the-Loop scenarios such as tool call approvals, the TUI presents a focused question panel, ensuring the user explicitly approves or cancels each potentially sensitive tool invocation. This leverages the setup panel interaction system with special input options and an approval queue [packages/eve/src/cli/dev/tui/runner.ts:150-160](), [packages/eve/src/cli/dev/tui/terminal-renderer.ts:520-570]().

---

## Lifecycle Overview

```mermaid
sequenceDiagram
    participant User
    participant TerminalRenderer
    participant EveTUIRunner
    participant Client

    User->>TerminalRenderer: Type input (prompt or command)
    TerminalRenderer->>TerminalRenderer: Process editor keys, show typeahead
    TerminalRenderer->>EveTUIRunner: Submit input on Enter
    EveTUIRunner->>Client: Send message to server
    Client -->> EveTUIRunner: Stream AgentTUIStreamEvent (assistant-delta, tool-call, reasoning, etc.)
    EveTUIRunner->>TerminalRenderer: Update turn state, render responses
    TerminalRenderer->>User: Render output and prompt
    User->>TerminalRenderer: Request HITL approval (if required)
    TerminalRenderer->>User: Render SetupPanel with options
    User->>TerminalRenderer: Approve or reject tool call
    TerminalRenderer->>EveTUIRunner: Send approval response
    EveTUIRunner->>Client: Forward approval to server
```

---

## Component Breakdown

| Component           | Description                                                    | File & Lines                                 |
|---------------------|----------------------------------------------------------------|----------------------------------------------|
| `TerminalRenderer`  | Core terminal rendering engine, manages layout, line editor, input, output, and panels. | [terminal-renderer.ts:1-215]()               |
| `EveTUIRunner`      | Controller coordinating client session events and user interactions. | [runner.ts:1-180]()                          |
| `LineEditor`        | Handles multi-line prompt editing with history and cursor.    | [line-editor.ts:85-125]()                     |
| `CommandTypeahead`  | Provides real-time completion for `/` commands.                | [command-typeahead.ts:1-110]()                |
| `MessageQueue`      | Manages queued inputs waiting for the agent to be ready.       | [message-queue.ts:1-150]()                    |
| `SetupPanel`        | Renders bordered interactive terminal panels for configuration and HITL prompts. | [setup-panel.ts:1-200]()                      |
| `PromptCommands`    | Slash commands interface with handlers for `/model`, `/add`, `/deploy`, etc. | [prompt-commands.ts:1-200]()                  |
| `SubagentPump`      | Manages subagent session streaming and status updates.        | [subagent-pump.ts:1-60]()                      |
| `MarkdownRenderer`  | Converts markdown and blocks to appropriate terminal text lines using ANSI escapes. | [blocks.ts:80-140]()                          |

---

## Setup Flows and Commands

The TUI offers distinct setup commands (`/model`, `/add`, `/deploy`) implemented using the setup flow system [packages/eve/src/cli/dev/tui/setup-commands.ts:1-165](). These trigger interactive flows driven by `TuiSetupCommandRenderer` interfaces that coordinate panel rendering, input, and telemetry. During setup:

- The terminal input is temporarily suspended or muted to prevent interference.
- Interrupt keys (`Ctrl+C`, `Esc`) abort the current flow asynchronously.
- Installation progress and statuses are shown in the setup panel footer.
- The CLI handles integration installation by calling the registry flows and invoking any necessary external tool commands.

---

## Vercel & Remote Development Integration

The TUI supports remote server connections alongside local development. For remote targets, it prepares opaque credentials and negotiation flows [packages/eve/src/cli/dev/tui/tui.ts:62-156]().

Special handling detects Vercel Deployment Protection challenges via errors returned from the Eve dev server, and presents inline messages to authenticate through the Vercel SSO flow. This ensures smooth onboarding and credential refreshing without crashing the TUI [packages/eve/src/cli/dev/tui/runner.ts:110-130]().

---

## Summary

The Eve Terminal UI (TUI) is a comprehensive interactive shell designed to streamline agent development and debugging. Its major subsystems include:

- A stateful terminal renderer with input editing, typeahead, and scrollback.
- A message queue to buffer user prompts during agent processing.
- Support for interactive, bordered setup panels for onboarding and HITL approvals.
- Live tooling to show rebuild status, agent info, and logs with toggled display modes.
- A session orchestrator (`EveTUIRunner`) interfacing with Eve's client API and subagents.

Together these make the TUI an efficient and extensible development environment accessible from a terminal console.

---

Sources:  
- docs/guides/dev-tui.md:1-82  
- packages/eve/src/cli/dev/tui/terminal-renderer.ts:1-215  
- packages/eve/src/cli/dev/tui/runner.ts:1-180  
- packages/eve/src/cli/dev/tui/message-queue.ts:1-150  
- packages/eve/src/cli/dev/tui/line-editor.ts:85-125  
- packages/eve/src/cli/dev/tui/command-typeahead.ts:1-110  
- packages/eve/src/cli/dev/tui/setup-panel.ts:1-200  
- packages/eve/src/cli/dev/tui/setup-commands.ts:1-165  
- packages/eve/src/cli/dev/tui/blocks.ts:80-140  
- packages/eve/src/cli/dev/tui/tui.ts:62-156

---

# Page: Registry & Integration Installer

# Registry & Integration Installer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/lib/geistdocs/config.tsx](apps/docs/lib/geistdocs/config.tsx)
- [apps/docs/lib/integrations/connection-setup.test.ts](apps/docs/lib/integrations/connection-setup.test.ts)
- [apps/docs/lib/integrations/connection-setup.ts](apps/docs/lib/integrations/connection-setup.ts)
- [apps/docs/lib/integrations/data.ts](apps/docs/lib/integrations/data.ts)
- [apps/docs/lib/integrations/discovery.test.ts](apps/docs/lib/integrations/discovery.test.ts)
- [apps/docs/lib/integrations/discovery.ts](apps/docs/lib/integrations/discovery.ts)
- [apps/docs/lib/integrations/logos.tsx](apps/docs/lib/integrations/logos.tsx)
- [apps/docs/lib/integrations/source.ts](apps/docs/lib/integrations/source.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/registry.json](apps/docs/registry.json)
- [apps/docs/scripts/validate-channel-registry.ts](apps/docs/scripts/validate-channel-registry.ts)
- [apps/docs/scripts/validate-connection-registry.ts](apps/docs/scripts/validate-connection-registry.ts)
- [docs/channels/discord.mdx](docs/channels/discord.mdx)
- [docs/channels/linear.mdx](docs/channels/linear.mdx)
- [docs/install-integrations.mdx](docs/install-integrations.mdx)
- [packages/eve-catalog/src/index.test.ts](packages/eve-catalog/src/index.test.ts)
- [packages/eve-catalog/src/index.ts](packages/eve-catalog/src/index.ts)
- [packages/eve/src/cli/commands/integration-connect.test.ts](packages/eve/src/cli/commands/integration-connect.test.ts)
- [packages/eve/src/cli/commands/integration-connect.ts](packages/eve/src/cli/commands/integration-connect.ts)
- [packages/eve/src/cli/commands/register-integration-commands.test.ts](packages/eve/src/cli/commands/register-integration-commands.test.ts)
- [packages/eve/src/cli/commands/register-integration-commands.ts](packages/eve/src/cli/commands/register-integration-commands.ts)
- [packages/eve/src/cli/commands/register-registry-commands.ts](packages/eve/src/cli/commands/register-registry-commands.ts)
- [packages/eve/src/cli/commands/registry-metadata.ts](packages/eve/src/cli/commands/registry-metadata.ts)
- [packages/eve/src/cli/commands/registry-project.integration.test.ts](packages/eve/src/cli/commands/registry-project.integration.test.ts)
- [packages/eve/src/cli/commands/registry-project.ts](packages/eve/src/cli/commands/registry-project.ts)
- [packages/eve/src/cli/commands/registry.test.ts](packages/eve/src/cli/commands/registry.test.ts)
- [packages/eve/src/cli/commands/registry.ts](packages/eve/src/cli/commands/registry.ts)
- [packages/eve/src/setup/ask-editable.ts](packages/eve/src/setup/ask-editable.ts)
- [packages/eve/src/setup/ask-signals.ts](packages/eve/src/setup/ask-signals.ts)
- [packages/eve/src/setup/ask.test.ts](packages/eve/src/setup/ask.test.ts)
- [packages/eve/src/setup/ask.ts](packages/eve/src/setup/ask.ts)
- [packages/eve/src/setup/connection-connector.integration.test.ts](packages/eve/src/setup/connection-connector.integration.test.ts)
- [packages/eve/src/setup/connection-connector.ts](packages/eve/src/setup/connection-connector.ts)
- [packages/eve/src/setup/integrations/discord/api.test.ts](packages/eve/src/setup/integrations/discord/api.test.ts)
- [packages/eve/src/setup/integrations/discord/api.ts](packages/eve/src/setup/integrations/discord/api.ts)
- [packages/eve/src/setup/integrations/discord/connect.test.ts](packages/eve/src/setup/integrations/discord/connect.test.ts)
- [packages/eve/src/setup/integrations/discord/connect.ts](packages/eve/src/setup/integrations/discord/connect.ts)
- [packages/eve/src/setup/integrations/discord/setup.test.ts](packages/eve/src/setup/integrations/discord/setup.test.ts)
- [packages/eve/src/setup/integrations/discord/setup.ts](packages/eve/src/setup/integrations/discord/setup.ts)
- [packages/eve/src/setup/integrations/github/setup.test.ts](packages/eve/src/setup/integrations/github/setup.test.ts)
- [packages/eve/src/setup/integrations/github/setup.ts](packages/eve/src/setup/integrations/github/setup.ts)
- [packages/eve/src/setup/integrations/linear/setup.test.ts](packages/eve/src/setup/integrations/linear/setup.test.ts)
- [packages/eve/src/setup/integrations/linear/setup.ts](packages/eve/src/setup/integrations/linear/setup.ts)
- [packages/eve/src/setup/integrations/photon/management.test.ts](packages/eve/src/setup/integrations/photon/management.test.ts)
- [packages/eve/src/setup/integrations/photon/management.ts](packages/eve/src/setup/integrations/photon/management.ts)
- [packages/eve/src/setup/integrations/photon/setup-flow.test.ts](packages/eve/src/setup/integrations/photon/setup-flow.test.ts)
- [packages/eve/src/setup/integrations/photon/setup-flow.ts](packages/eve/src/setup/integrations/photon/setup-flow.ts)
- [packages/eve/src/setup/integrations/registry.test.ts](packages/eve/src/setup/integrations/registry.test.ts)
- [packages/eve/src/setup/integrations/registry.ts](packages/eve/src/setup/integrations/registry.ts)
- [packages/eve/src/setup/integrations/shared/prerequisite.ts](packages/eve/src/setup/integrations/shared/prerequisite.ts)
- [packages/eve/src/setup/integrations/slack/setup.test.ts](packages/eve/src/setup/integrations/slack/setup.test.ts)
- [packages/eve/src/setup/prompter.ts](packages/eve/src/setup/prompter.ts)
- [packages/eve/src/setup/question-options.ts](packages/eve/src/setup/question-options.ts)
- [packages/eve/src/setup/setup-question-wire.test.ts](packages/eve/src/setup/setup-question-wire.test.ts)
- [packages/eve/src/setup/setup-question-wire.ts](packages/eve/src/setup/setup-question-wire.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This section documents the technical implementation and usage of the Eve CLI registry and integration installer subsystem. It covers the shadcn-style registry commands (`eve add`, `registry list/search/view`), the official Eve catalog and third-party `@skills` catalogs, the install transaction orchestration with pnpm build policy handling, preparation steps for the web-chat project, and the setup flows orchestrated by `eve integration connect`.

---

## 1. Overview

Eve’s registry and integration installer subsystem enables users to discover, add, and configure integrations—such as channels, connections, extensions, instrumentation providers, and memories—through an interactive or automated CLI experience. Integrations are distributed and described using the shadcn registry JSON format, which standardizes the source of packages and declared files to install into an Eve project. The official registry is hosted at `https://eve.dev/r`, with the ability to register additional third-party registries via project configuration.

This subsystem supports:

- Registry commands:
  - `eve add` to install integrations into a project.
  - `eve registry list/search/view` to discover available integrations from registries.
- Catalogs and registries:
  - Official Eve registry catalog.
  - The `@skills` catalog serving community-contributed skills.
  - Configurable third-party registries via URL templates.
- Installation transactions:
  - Managing package dependency installation.
  - Writing integration files to agent project slots.
  - Enforcing version compatibility.
- Pnpm build policy:
  - Detecting optional packages with build scripts.
  - Offering users control over optional build scripts before installation.
- Special handling for the web-chat integration requiring unique project preparations.
- Integration setup flows:
  - Interactive guided setup after installation.
  - Support for running multiple consecutive setup commands.
  - Non-interactive headless mode with continuation support.
  - Integration of `eve integration connect` flows for connections with Vercel Connect authentication.

These capabilities are distributed across multiple source files in the codebase predominantly under `packages/eve/src/cli/commands/registry.ts` and related modules. The registry system itself builds on the `#compiled/shadcn-registry` package, a shadcn-compatible registry SDK.

---

## 2. Registry Catalog and Item Management

The registry catalog is implemented as a flat JSON manifest describing integrations by name, type, description, and metadata. Eve supports multiple registries:

- The **official Eve registry** at the default URL `https://eve.dev/r` is the primary source. This URL can be overridden in development via the `EVE_DEV_OFFICIAL_REGISTRY_URL` environment variable, with restrictions on protocol and URL format to ensure security.
- Additional registries are configured via the project's `package.json#registries` field, mapping namespace prefixes (e.g. `@skills`) to URL templates.
- The built-in `@skills` registry URL is `https://www.skills.sh/r/{name}?agent=eve`.

### Core Catalog Operations

Three main SDK functions from `#compiled/shadcn-registry` are used throughout the implementation:

- `getRegistryItems`: Fetch catalog items by registry and filters.
- `addRegistryItems`: Install registry items into a project, handling dependency installation and file writes.
- `searchRegistries`: Perform text search queries across configured registries.

The internal helper `itemAddress(itemName: string): string` normalizes item names into fully qualified registry URLs using the official registry base or literal URL/native namespace prefixes.

### Integration Entries

Integrations have canonical identity declarations in `@eve/catalog` (e.g. channels, extensions, connections). They are surfaced by registry items with metadata overlays for setup, dependencies, and potentially declared setup commands.

---

## 3. `eve add` Command and Installation Flow

The `eve add` command installs an integration into the current Eve project workspace.

### Add Command Options

- `--skip-install` skips package installation but writes files.
- `--overwrite` allows overwriting existing files.
- `--skip-setup` defers running setup flows.
- `--yes` auto-accepts recommended prompts.
- `--non-interactive` runs without interactive prompts, suitable for scripts.

### Installation Transaction Steps

1. **Resolve Registry Config:** The project’s registry configuration, including custom registries, is read from `package.json`.
2. **Resolve Registry Item:** The command resolves the target item, normalizing URLs and consulting custom registries.
3. **Compatibility Check:** The registry item's declared minimal Eve version is checked against the installed Eve version. Incompatible versions abort the process.
4. **Prepare Pnpm Build Policy:** The item may declare optional packages with build scripts. Eve prompts the user to accept, ignore, or abort these optional build scripts, modifying pnpm workspace config accordingly.
5. **Execute Install Transaction:** The registry SDK `addRegistryItems` is called, writing files and installing dependencies.
6. **Run Declared Setup Flows:** If the installed item declares setup commands (in the registry metadata), these are run interactively by default, or can be deferred or resumed.

If the integration is the **Web Chat** channel (`channel/web`), special project topology checks run to ensure it is installed at the root workspace level, as it scaffolds a Next.js app that cannot coexist with nested `agents/` only workspaces.

---

## 4. Registry Commands: Listing, Searching, Viewing

Eve supports registry catalog exploration via:

- `eve registry list`: Lists all items across configured registries and the official catalog.
- `eve registry search <query>`: Searches items by keywords and description across registries, supporting a default limit of 10 results.
- `eve registry view <item>`: Shows detailed information for a specific item, including installation instructions, dependencies, environment variables, and setup markdown.

These commands utilize catalog loading, search, and presentation formatting functions. They also expose JSON output for integration automation.

---

## 5. Pnpm Build Policy for Optional Build Scripts

Several registry items declare optional dependencies that contain packages requiring native build scripts, e.g. `node-liblzma` and `@mongodb-js/zstd` for compression acceleration in the self-modification extension.

Eve’s installer detects such build script policies in the registry metadata and prompts:

- Skip optional build scripts entirely by adding packages to `ignoredOptionalDependencies` in the pnpm workspace configuration.
- Allow build scripts, which modifies `allowBuilds` in the pnpm workspace, permitting those optional packages to run their build lifecycle scripts during install.
- Abort installation otherwise.

This ensures user control over native build risks and version coherence. The `prepareDeclaredPnpmBuildPolicy` flow implements this prompt and config update sequence before actual installation proceeds.

---

## 6. Web-Chat Project Preparation

When adding the official Eve web chat integration (`channel/web`), Eve validates that the installation occurs at the **workspace root** level and not under nested `agents/`. This is because the web chat scaffolds a full Next.js application, not just agent code.

The preparation includes:

- Verifying project topology (workspace root, presence of `agent/`).
- Adjusting dependencies and workspace linkage for Next.js integration.
- Setting up runtime configuration for `withEve()` and related web-chat runtime files.

This preparation is orchestrated by `prepareWebRegistryProject` during the install flow.

---

## 7. Integration Setup Flows and `eve integration connect`

Registry items may declare associated **setup commands or flows**. After installation, Eve runs these flows to guide users through connection setup, API key provisioning, authentication configuration, and environment variable creation.

### Setup Flow Characteristics

- Runs multiple setup steps in defined order.
- Supports interactive CLI prompts via Eve’s custom prompter system.
- Supports non-interactive mode with continuation tokens and next commands emitted as NDJSON events.
- Allows resuming setup after abort or interruption.
- Guides users on Vercel Connect connector creation and linking (for connections).
- Offers configuration markdown presentation with explicit instructions.

### `eve integration connect` Command

Designed for flow-driven integrations needing to establish Vercel Connect authentication and token exchange for MCP connections.

- Implements guided user commands for creating connectors and attaching credentials.
- Enforces prerequisite checks for environment and project conditions.
- Integrates deeply with the registry setup protocol for consistent user experience.

---

## 8. Data Flow Mermaid Diagram

```mermaid
flowchart TD
  RegistryCatalog["Registry Catalog\n(official & third-party)"]

  subgraph RegistrySDK
    GetItems["getRegistryItems()"]
    AddItems["addRegistryItems()"]
    SearchItems["searchRegistries()"]
  end

  ProjectConfig["Project package.json#registries"]
  RegistryConfig["Read Registry Config\n`readEveRegistryConfig()`"]

  evt1["eve registry list/search/view"]
  evt2["eve add <item>"]
  evt3["prepareDeclaredPnpmBuildPolicy()"]
  evt4["prepareWebRegistryProject()"]
  evt5["runDeclaredSetups()"]
  Cursor["Terminal / CLI"]

  evt1-- "Read config" --> RegistryConfig
  RegistryConfig --> GetItems
  evt1 --> GetItems
  RegistryCatalog --> GetItems
  GetItems -->|Catalog items| Cursor

  evt2-- "Resolve config" --> RegistryConfig
  evt2 -->|Resolve item address| AddItems
  RegistryConfig --> AddItems

  AddItems -- "Install deps & write files" --> ProjectConfig

  AddItems --> evt3
  evt3 --> evt2
  evt2 -. runs during install .-> evt4
  evt4 --> evt2
  evt2 --> evt5
  evt5 -. May invoke connective flows .-> Cursor
```

**Diagram Description:** The Eve CLI commands (`eve add`, `registry list/search/view`) interact with the Registry SDK functions (`getRegistryItems`, `addRegistryItems`, `searchRegistries`). Registry configuration is loaded from the project’s `package.json` and merged with built-in registries. Installation involves running build policy preparation and potentially web-chat project preparation before finally running post-install setup flows.

Sources:  
- `packages/eve/src/cli/commands/registry.ts:1-200`  
- `packages/eve/src/cli/commands/registry.test.ts:1-200`  
- `apps/docs/install-integrations.mdx:1-135`  
- `packages/eve/src/cli/commands/registry-project.ts:1-100` (implied from used functions)  

---

## 9. Key Functions and Classes

### `resolveOfficialRegistryUrl(configured?: string): string`

- Validates and normalizes the official registry URL environment override.
- Ensures it is HTTP(S) and contains no credentials or query/fragments.
- Defaults to `https://eve.dev/r`.
- Critical for development overrides.

Lines: `packages/eve/src/cli/commands/registry.ts:119-142`

### `runAddCommand(logger, appRoot, itemName, options)`

- Main executor for the `eve add` CLI command.
- Resolves integration source addresses.
- Reads project registry config.
- Checks Eve version compatibility.
- Prepares pnpm optional build policies with user prompts.
- Calls registry SDK to install integration.
- Runs any declared setup flows post-installation.
- Handles special cases like Web Chat project prep.

Lines: `packages/eve/src/cli/commands/registry.ts:140-250` (referenced)

### `prepareDeclaredPnpmBuildPolicy(params)`

- Reads build scripts metadata declared in registry items.
- Interactively prompts user to allow or ignore optional packages with build scripts.
- Updates pnpm workspace configuration files accordingly.
- Ensures safe package building policy runtime.

Lines: `packages/eve/src/cli/commands/registry-pnpm-build-policy-flow.js` (tested in registry.test.ts)

### `prepareWebRegistryProject(appRoot)`

- Validates project topology for `channel/web` registry item.
- Sets up workspace dependencies and build configs for the embedded Next.js web chat application.

Lines: `packages/eve/src/cli/commands/registry-project.ts` (implied by usage)

### `runDeclaredSetups()`

- Detects and runs one or more post-install setup commands declared in registry metadata.
- Manages interactive or automated prompt sessions.
- Persists setup state and enables resumable flow.

Lines: `packages/eve/src/cli/commands/registry-declared-setups.js`

---

## 10. Registry Item Data and Metadata Formats

Registry items follow the [shadcn registry schema](https://ui.shadcn.com/schema/registry.json) and declare:

- Name and type (e.g., `extension/browserbase`, `channel/web`).
- Descriptions, titles.
- Declared files to be copied into agent project slots (e.g., `agent/extensions`, `agent/connections`).
- Package dependencies required.
- Metadata including:
  - Minimum Eve version requirement.
  - Pnpm build scripts and optional package declarations.
  - Setup commands (e.g., `eve integration setup <flow>`).
  - Environment variables to be configured.

Example snippet from `apps/docs/registry.json`:

```json
{
  "name": "eve/self-modification",
  "type": "registry:item",
  "title": "Self-modification",
  "description": "Add a source editing subagent...",
  "dependencies": ["just-bash", "@vercel/connect"],
  "meta": {
    "eve": {
      "requires": ">=0.54.4",
      "install": {
        "pnpm": {
          "buildScripts": [
            {
              "packages": ["node-liblzma", "@mongodb-js/zstd"],
              "optional": true,
              "recommendedAction": "ignore-optional",
              "reason": "Optional compression accelerators..."
            }
          ]
        }
      },
      "setup": [
        {
          "package": "eve",
          "bin": "eve",
          "args": ["integration", "setup", "self-modification-production"]
        }
      ]
    }
  },
  "files": [
    { "path": "registry/eve/self-modification/config.ts", "target": "agent/subagents/self-modification/config.ts" },
    ...
  ]
}
```

Sources:  
- `apps/docs/registry.json:1-204`  
- `packages/eve/src/cli/commands/registry.ts:140-200`  

---

## 11. Integration Identity and Presentation Layer

The canonical source of integration identities lives in the `@eve/catalog` package. Each integration entry has:

- `slug` — unique identifier.
- `name` and `kind` (channel, connection, extension, instrumentation, memory).
- `tagline`, description, and transport protocols (for connections).
- Surfaces supported (scaffoldable, registry, gallery).

Presentation-specific overlays (used by documentation and CLI output) enrich integrations with:

- Logo keys
- Hand-authored Markdown installation, quickstart, and configuration guides.
- Authentication modes
- Related resource links

This identity and presentation data drive the lookup and rendering for the registry presentation commands.

Sources:  
- `packages/eve-catalog/src/index.ts:1-188`  
- `apps/docs/lib/integrations/data.ts:1-175`

---

## 12. Registry Integration & Setup Flow Example

The typical flow for installing and setting up an integration (`eve add <item>`) could be visualized as:

```mermaid
flowchart TD
  User["User runs CLI: eve add <item>"]

  User -->|Resolve registry config| RegistryConfig["Read package.json#registries"]
  RegistryConfig --> GetItem["Fetch item metadata (getRegistryItems)"]
  GetItem --> CheckCompatibility["Check Eve version compatibility"]
  CheckCompatibility --> PnpmPolicy["Prepare pnpm build policy"]
  PnpmPolicy --> Install["Install packages, write registry files (addRegistryItems)"]
  Install --> WebPrep[/If channel/web: prepare workspace/]
  WebPrep --> SetupFlows["Run declared post-install setup flows"]

  SetupFlows --> User

  note right of SetupFlows
    Includes "eve integration connect"
    guided OAuth and Connect flows
  end
```

Sources:  
- `packages/eve/src/cli/commands/registry.ts:100-200`  
- `packages/eve/src/cli/commands/registry-install-transaction.ts` (implied)  
- `packages/eve/src/cli/commands/registry-declared-setups.ts` (implied)  

---

## 13. `eve integration connect` Setup Infrastructure

The `integration connect` command supports user-driven authentication connector creation and secure token management for connections using Vercel Connect. It encapsulates:

- Flow orchestration with ambient prompts and step sequencing.
- API communication with Vercel Connect service.
- Continuations enabling setup re-entry and scripted automation.
- Strong integration with the registry metadata that declares these flows for connections.

This flow is embedded deep in the Eve CLI setup architecture, coordinating with the registry installer to launch after adding connections requiring Connect.

Sources:  
- `packages/eve/src/cli/commands/integration-connect.ts` (implied)  
- `packages/eve/src/setup/integrations/registry.ts` (implied)

---

# Summary

The Registry & Integration Installer subsystem is a core enabler of Eve’s modularity and extensibility, implementing a robust and user-friendly bridge from natural language intent—discovering and adding integrations—to concrete codebase augmentation and connectivity flows. Through declarative catalog metadata, runtime compatibility checks, user-driven package build policies, and orchestrated setup flows, it maintains security, flexibility, and consistency. This also tightly integrates with framework support such as the web-chat Next.js project, and authentication facilitations like `eve integration connect`.

For detailed implementation, investigate the following key source files:  

- `packages/eve/src/cli/commands/registry.ts`  
- `packages/eve/src/cli/commands/registry-install-transaction.ts`  
- `packages/eve/src/cli/commands/registry-declared-setups.ts`  
- `packages/eve/src/cli/commands/integration-connect.ts`  
- `apps/docs/registry.json`  
- `packages/eve-catalog/src/index.ts`

---

# Appendix: Detailed Mapping Between Natural Language Concepts and Code Entities

```mermaid
graph TD
  %% Natural Language Space
  A1["Official Eve Catalog (e.g. channel/web)"]
  A2["Third-party Registries (@skills, @acme)"]
  A3["Eve Project package.json#registries"]
  A4["User CLI Commands: 'eve add', 'eve registry search', 'eve integration connect'"]
  A5["Pnpm Build Policy Prompt"]

  %% Code Entities Space
  B1["@eve/catalog.INTEGRATIONS: IntegrationEntry[]"]
  B2["registry.json and individual item JSON files"]
  B3["readEveRegistryConfig(appRoot)"]
  B4["packages/eve/src/cli/commands/registry.ts"]
  B5["prepareDeclaredPnpmBuildPolicy()"]
  B6["addRegistryItems() in #compiled/shadcn-registry"]
  B7["runDeclaredSetups()"]
  B8["prepareWebRegistryProject()"]
  B9["integration connect command implementation"]

  %% Relationships
  A1 -->|Identity source| B1
  A2 -->|Item sources| B2
  A3 -->|Config read| B3
  A4 -->|Command implementations| B4
  B4 -->|Calls| B5
  B4 -->|Calls| B6
  B4 -->|After install| B7
  B4 -->|For web-chat| B8
  A5 -->|Controlled by| B5
  A4 -->|Subcommand| B9
  B9 -->|Uses catalog metadata from| B1
```

This diagram clarifies how natural user concepts and the Eve project configurations correlate with specific code modules and runtime logic managing registry interactions and setup flows.

---

Sources:  
- `packages/eve/src/cli/commands/registry.ts`  
- `packages/eve-catalog/src/index.ts`  
- `apps/docs/registry.json`  
- `packages/eve/src/cli/commands/registry.test.ts`  
- `apps/docs/install-integrations.mdx`

---

# Page: CLI Telemetry

# CLI Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/telemetry.md](docs/reference/telemetry.md)
- [packages/eve/src/cli/commands/agent-prompt/scaffold.md](packages/eve/src/cli/commands/agent-prompt/scaffold.md)
- [packages/eve/src/cli/commands/init-agent-workspace.ts](packages/eve/src/cli/commands/init-agent-workspace.ts)
- [packages/eve/src/cli/commands/init-git.scenario.test.ts](packages/eve/src/cli/commands/init-git.scenario.test.ts)
- [packages/eve/src/cli/commands/init-git.ts](packages/eve/src/cli/commands/init-git.ts)
- [packages/eve/src/cli/commands/init-install.ts](packages/eve/src/cli/commands/init-install.ts)
- [packages/eve/src/cli/commands/init-recovery.ts](packages/eve/src/cli/commands/init-recovery.ts)
- [packages/eve/src/cli/commands/init-target.integration.test.ts](packages/eve/src/cli/commands/init-target.integration.test.ts)
- [packages/eve/src/cli/commands/init-target.ts](packages/eve/src/cli/commands/init-target.ts)
- [packages/eve/src/cli/commands/init-telemetry.ts](packages/eve/src/cli/commands/init-telemetry.ts)
- [packages/eve/src/cli/commands/init.integration.test.ts](packages/eve/src/cli/commands/init.integration.test.ts)
- [packages/eve/src/cli/commands/init.ts](packages/eve/src/cli/commands/init.ts)
- [packages/eve/src/cli/run.test.ts](packages/eve/src/cli/run.test.ts)
- [packages/eve/src/cli/run.ts](packages/eve/src/cli/run.ts)
- [packages/eve/src/cli/telemetry/index.test.ts](packages/eve/src/cli/telemetry/index.test.ts)
- [packages/eve/src/cli/telemetry/index.ts](packages/eve/src/cli/telemetry/index.ts)
- [packages/eve/test/scenarios/eve-init.scenario.test.ts](packages/eve/test/scenarios/eve-init.scenario.test.ts)

</details>



This section provides a comprehensive technical overview of the CLI telemetry subsystem in Eve's command-line interface (`eve`). This opt-out telemetry feature collects anonymous usage data to improve the CLI and user experience. Topics covered include the event taxonomy, identity resolution strategy, setup failure codes, the detached process used to flush telemetry events, and the environment variable switch `EVE_TELEMETRY_DISABLED` that disables telemetry collection.

---

## Purpose and Scope

Eve’s CLI telemetry is designed to collect minimal, privacy-conscious analytics about CLI usage patterns, errors, feature adoption, and setup progress. It operates by gathering event signals in memory during CLI command execution, then flushing these events asynchronously to Vercel for aggregation. The telemetry system adheres strictly to privacy limits by excluding sensitive data like command arguments or source paths.

This page explains the implementation, data flow, and key code components of this subsystem and documents the telemetry events and configuration options. Understanding CLI telemetry is important for maintaining, debugging, or extending Eve's CLI analytics capabilities.

---

## Telemetry Event Taxonomy

The telemetry system captures discrete **events** defined with a structured schema and categorized into several types aligned with CLI usage stages:

### Event Structure

Each telemetry event is represented as an `EveCliTelemetryEvent` object:

```ts
type EveCliTelemetryEvent = {
  readonly id: string;          // UUID for event uniqueness
  readonly event_time: number;  // Unix timestamp in milliseconds
  readonly key: string;         // event type key (e.g. "command", "setup_step")
  readonly value: string;       // event payload value
};
```

Events are collected throughout CLI command execution and represent various metrics and states.

### Core Event Categories

1. **Command Events**  
   Fired to identify which CLI command was run. The command is canonicalized to avoid leaking user arguments or paths.  
   - Keys: `"command"`  
   - Values: (allowlisted command strings like `"init"`, `"deploy"`, `"dev"`, `"set"`, `"info"`, or `"unknown"` for unrecognized commands)

2. **Setup Step Events**  
   Track progress through different setup/onboarding stages such as target resolution, scaffolding, dependency installation, Git initialization, and handoff to development.  
   - Keys: `"setup_flow"`, `"setup_step"`, `"registry_selected_count"`  
   - Values: fixed strings enumerated in `EveCliSetupStep` (e.g. `"resolve_target"`, `"scaffold"`, `"install_dependencies"`, `"handoff"`) and others

3. **Setup Terminal Events**  
   Captures the finalization of a setup step with a terminal result: completed, cancelled, or error. If error, a bounded failure code is recorded.  
   - Keys: same step keys, plus `"setup_terminal_result"`, `"setup_failure_code"`  
   - Values: `"completed" | "cancelled" | "error"` and failure codes like `"target_resolution"`, `"scaffolding"`, `"dependency_installation"`, etc.

4. **Development Context Events**  
   For the `eve dev` command, telemetry records whether the target was local or remote and whether the UI was TUI (terminal UI) or headless.  
   - Keys: `"target"`, `"ui"`  
   - Values: `"local" | "remote"` and `"tui" | "headless"`

5. **Identity and Environment Metadata**  
   Immutable data sent once per session describing the environment and installation: Eve version, OS platform, CPU architecture, and whether stdin is a TTY.  
   - Keys: `"version"`, `"platform"`, `"arch"`, `"stdin_is_tty"`  
   - Values: respective string values such as `"darwin"`, `"x64"`, `"true"` or `"false"`

### Setup Failure Codes

The subsystem translates setup step failure states into **bounded failure codes** that categorize errors without exposing raw messages or stack traces. This supports privacy while enabling basic failure analytics.

| Setup Step              | Failure Code             |
|-------------------------|-------------------------|
| `resolve_target`        | `target_resolution`      |
| `scaffold`              | `scaffolding`            |
| `install_dependencies`  | `dependency_installation`|
| `registry_install`      | `dependency_installation`|
| `initialize_git`        | `git_initialization`     |
| `handoff`               | `handoff`                |
| other onboarding steps* | `onboarding`             |

\* Includes connection readiness, first response, model provider/settings, registry channels/integrations/review.

---

## Identity Resolution and Privacy

To preserve privacy, Eve does not send raw project paths or user-specific information. Instead, it generates and manages opaque identifiers for installations and projects:

- **Installation ID**: A UUID representing the particular Eve CLI installation, persisted across sessions if allowed.  
- **Project ID**: A hashed identifier derived from the Git remote URL, `REPOSITORY_URL`, or fallback to the current working directory salted uniquely. It allows grouping telemetry by logical projects without revealing explicit locations.

The system reads telemetry preferences and identity from user config directories, falling back to ephemeral in-memory identities in CI or Docker environments to avoid unwanted persistence. The main functions for identity management are:

- `readOrCreateEveTelemetryIdentity()` – loads or creates persistent installation and project IDs.  
- `createEveTelemetryIdentity()` – generates ephemeral IDs when persistence is disabled or unsupported.  
- `resolveEveTelemetryProjectId()` – computes the project ID from the environment.

---

## Telemetry Collection and Flushing Process

The telemetry subsystem buffers events during CLI command execution and then asynchronously **flushes** them via a detached child process to avoid impacting CLI responsiveness.

### Data Flow for Flushing

```mermaid
flowchart TD
  CLI_COMMAND["Eve CLI\n(Command Execution)"]
  EVENT_BUFFER["In-Memory Event\nBuffer (EveCliTelemetryEvent[])"]
  FLUSH_PROCESS["Detached Flush Process\n(spawned child process)\nSends events to Vercel"]
  DISK_PREFERENCE["Reads/Writes\nTelemetry Preferences"]
  IDENTITY_MANAGER["Identity Manager\n(read/create IDs)"]
  ENVIRONMENT["Env Variables\n(e.g. EVE_TELEMETRY_DISABLED)"]

  CLI_COMMAND -->|collects| EVENT_BUFFER
  CLI_COMMAND -->|reads| ENVIRONMENT
  CLI_COMMAND -->|reads/writes| DISK_PREFERENCE
  CLI_COMMAND -->|loads| IDENTITY_MANAGER
  CLI_COMMAND -->|spawns| FLUSH_PROCESS
  FLUSH_PROCESS -->|uploads| VERCEL["Vercel Telemetry Backend"]
```

- When a CLI command runs, telemetry events are added to an in-memory buffer.
- Before process exit, the `flush()` method is called.
- If telemetry is enabled (not disabled by env or preferences), the subsystem spawns a detached child process that consumes the event batch and sends it over the network.
- The preference read/write ensures the user notification about telemetry on first run is only shown once.
- The flush happens asynchronously so it does not block the CLI command’s exit.

---

## Key Code Entities

### `createEveCliTelemetry(version: string): EveCliTelemetry`

- Defined in `packages/eve/src/cli/telemetry/index.ts`  
- This factory creates a telemetry collector object with methods to track CLI usage:

| Method               | Purpose                                                  |
|----------------------|----------------------------------------------------------|
| `trackCommand(command: string)` | Records canonical command path run (e.g. "init")          |
| `trackDevContext(context: {target, ui})` | Records `eve dev` target/locality and UI mode          |
| `trackSetupStep(input: EveCliSetupStepEvent)` | Records setup/onboarding progress steps               |
| `trackSetupTerminal(input: EveCliSetupTerminalEvent)` | Records setup completion status and failure codes    |
| `trackOutcome(outcome: "success" | "usage_error" | "error")` | Records overall outcome                        |
| `notify(logger)`      | Shows first-run telemetry notice if applicable            |
| `flush()`             | Asynchronously flushes accumulated events via detached process |

- Spawns flush only if telemetry is enabled and not disabled explicitly by env or preferences.
- Maintains internal event arrays and timestamps for setup steps.

### `canonicalCommand(argv: string[]): string`

- Maps raw CLI argv to a canonical command string restricted to a privacy allowlist.
- Avoids sensitive user inputs by reporting only whitelisted commands or `"unknown"`.
- Supports top-level and nested commands like `"registry:search"`.
- Examples:
  - `["init"]` => `"init"`
  - `["channels", "list"]` => `"channels:list"`
  - `["--help"]` => `"help"`

### Setup Failure Codes

- Enum-like mapping to convert setup steps to bounded failure codes.
- Used to report non-sensitive error categories instead of full error messages.

---

## Opt-Out and User Control

### Environment Variable Switch: `EVE_TELEMETRY_DISABLED`

- Permanently disables telemetry collection if set to `1` or truthy.
- Checked early during telemetry instantiation to skip all collection and flushing.
- Useful for one-time disables without changing saved preferences.

### Persistent Preference Storage

- Eve stores a telemetry preference (`enabled` / `disabled`) in user config directories.
- Users can disable or enable telemetry permanently via the CLI commands:
  - `eve telemetry disable`
  - `eve telemetry enable`
- Status can be checked with `eve telemetry status`.
- When first run on an interactive terminal, Eve informs the user about telemetry and how to opt out, then records the notification to avoid repetition.

---

## Interaction with CLI Commands and Workflows

Telemetry is integrated throughout the CLI command lifecycle, from initialization commands (`init`), development mode (`dev`), to project management (`set`, `deploy`, `link`), and registry commands.

- The CLI program registers telemetry commands and a precise allowlist to ensure no unwanted data is captured.
- Commands report their progress and eventual outcome through telemetry methods, enabling aggregating usage stats, diagnosing setup failures, and analyzing command success/failure rates.
- The eviction of raw user input and paths is enforced by the canonical command mapping and bounded failure codes.

---

## Mermaid Diagrams

### Diagram 1: Mapping CLI Commands to Telemetry Command Keys

This diagram bridges from **natural language command names** used by users to **code representations** tracked by telemetry.

```mermaid
flowchart TD
  subgraph CLI_CommandSpace["CLI User Commands"]
    A1["init"]
    A2["dev"]
    A3["deploy"]
    A4["set"]
    A5["channels:list"]
    A6["registry:search"]
    A7["logs"]
    A8["traces:ls"]
    A9["telemetry:disable"]
    A10["unknown"]
  end

  subgraph Telemetry_CommandKeys["Telemetry Canonical Keys"]
    B1["init"]
    B2["dev"]
    B3["deploy"]
    B4["set"]
    B5["channels:list"]
    B6["registry:search"]
    B7["logs:show"]
    B8["traces:ls"]
    B9["telemetry:disable"]
    B10["unknown"]
  end

  A1 --> B1
  A2 --> B2
  A3 --> B3
  A4 --> B4
  A5 --> B5
  A6 --> B6
  A7 --> B7
  A8 --> B8
  A9 --> B9
  A10 --> B10
```

This reflects the private whitelist enforced in `canonicalCommand()` that ensures only these keys are emitted in telemetry [packages/eve/src/cli/telemetry/index.ts:116-175]().

---

### Diagram 2: Telemetry Identity Lifecycle and Event Flow in the CLI

```mermaid
flowchart TD
  User["User runs `eve` CLI command"]
  TELO_CREATE["createEveCliTelemetry(version)"]
  PREF_READ["readEveTelemetryPreference()"]
  IDENTITY_LOAD["readOrCreateEveTelemetryIdentity()"]
  EVENT_COLLECT["Telemetry Event Collection"]
  FLUSH_CALL["flush() method called"]
  DISABLED_CHECK["Check `EVE_TELEMETRY_DISABLED` env or preference"]
  SPAWN_FLUSH["Spawn detached child flush process"]
  HTTP_SEND["Send event batch to Vercel telemetry endpoint"]
  NOTICE_DISPLAY["Display first-run notice (if interactive)"]

  User --> TELO_CREATE
  TELO_CREATE --> PREF_READ
  PREF_READ --> IDENTITY_LOAD
  IDENTITY_LOAD --> EVENT_COLLECT
  EVENT_COLLECT --> FLUSH_CALL
  FLUSH_CALL --> DISABLED_CHECK
  DISABLED_CHECK -- disabled --> STOP["Skip flushing"]
  DISABLED_CHECK -- enabled --> SPAWN_FLUSH
  SPAWN_FLUSH --> HTTP_SEND
  PREF_READ --> NOTICE_DISPLAY
```

This diagrams the sequence from telemetry object creation to event flush, highlighting the early detection of opt-out criteria and user notification [packages/eve/src/cli/telemetry/index.ts:70-204]().

---

## Summary

- Eve CLI telemetry collects anonymized command usage, setup progress, and environment metadata.
- It uses a privacy-first approach with bounded codes and canonical commands.
- Telemetry IDs distinguish installations and projects without identifying details.
- Flushing is done asynchronously via a detached child process for non-blocking, resilient sending.
- Users can disable telemetry permanently or per-command with the `EVE_TELEMETRY_DISABLED` env variable or CLI commands.
- First-run interactive users are notified with instructions on disabling telemetry.
- The system integrates deeply with commands like `init`, `dev`, and registry handling.

---

## Sources

- `packages/eve/src/cli/telemetry/index.ts:1-204`  
- `docs/reference/telemetry.md:1-57`  
- `packages/eve/src/cli/run.ts:54-60, 136-180` (registration and telemetry integration)  
- `packages/eve/src/cli/commands/init.ts:9-12` (init command failure codes and telemetry types)  
- `packages/eve/src/cli/telemetry/index.test.ts:1-167` (behaviors around disabling and events)  
- `docs/reference/cli.md:38-41` (high-level telemetry info in CLI help)

---

# Page: Evals & Benchmarks

# Evals & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/benchmarks/README.md](apps/benchmarks/README.md)
- [apps/benchmarks/evals/author-000-imessage/CASE.ts](apps/benchmarks/evals/author-000-imessage/CASE.ts)
- [apps/benchmarks/evals/author-000-imessage/EVAL.ts](apps/benchmarks/evals/author-000-imessage/EVAL.ts)
- [apps/benchmarks/evals/author-001-weather-tool/EVAL.ts](apps/benchmarks/evals/author-001-weather-tool/EVAL.ts)
- [apps/benchmarks/evals/author-002-new-project/CASE.ts](apps/benchmarks/evals/author-002-new-project/CASE.ts)
- [apps/benchmarks/evals/author-002-new-project/EVAL.ts](apps/benchmarks/evals/author-002-new-project/EVAL.ts)
- [apps/benchmarks/lib/authoring-case.ts](apps/benchmarks/lib/authoring-case.ts)
- [apps/benchmarks/lib/benchmark-config.test.mjs](apps/benchmarks/lib/benchmark-config.test.mjs)
- [apps/benchmarks/lib/benchmark-config.ts](apps/benchmarks/lib/benchmark-config.ts)
- [apps/benchmarks/lib/experiment.ts](apps/benchmarks/lib/experiment.ts)
- [apps/benchmarks/lib/grader.ts](apps/benchmarks/lib/grader.ts)
- [apps/benchmarks/lib/load-authoring-case.test.mjs](apps/benchmarks/lib/load-authoring-case.test.mjs)
- [apps/benchmarks/package.json](apps/benchmarks/package.json)
- [apps/benchmarks/publish.mjs](apps/benchmarks/publish.mjs)
- [apps/benchmarks/run.mjs](apps/benchmarks/run.mjs)
- [apps/benchmarks/scripts/cost.mjs](apps/benchmarks/scripts/cost.mjs)
- [apps/benchmarks/scripts/export-results.mjs](apps/benchmarks/scripts/export-results.mjs)
- [apps/benchmarks/scripts/export-results.test.mjs](apps/benchmarks/scripts/export-results.test.mjs)
- [apps/docs/lib/evals/benchmark-results.json](apps/docs/lib/evals/benchmark-results.json)
- [apps/docs/lib/evals/results.ts](apps/docs/lib/evals/results.ts)
- [docs/evals/assertions.mdx](docs/evals/assertions.mdx)
- [docs/evals/cases.mdx](docs/evals/cases.mdx)
- [docs/evals/judge.mdx](docs/evals/judge.mdx)
- [docs/evals/overview.mdx](docs/evals/overview.mdx)
- [e2e/fixtures/agent-basic-runtime/evals/runtime/multi-turn-session.eval.ts](e2e/fixtures/agent-basic-runtime/evals/runtime/multi-turn-session.eval.ts)
- [e2e/fixtures/agent-skills/evals/skills/dynamic-skill-map.eval.ts](e2e/fixtures/agent-skills/evals/skills/dynamic-skill-map.eval.ts)
- [e2e/fixtures/agent-skills/evals/skills/dynamic-skill.eval.ts](e2e/fixtures/agent-skills/evals/skills/dynamic-skill.eval.ts)
- [e2e/fixtures/agent-tools/evals/dynamic-tools/multi-turn.eval.ts](e2e/fixtures/agent-tools/evals/dynamic-tools/multi-turn.eval.ts)
- [packages/eve/src/evals/assertions/run.test.ts](packages/eve/src/evals/assertions/run.test.ts)
- [packages/eve/src/evals/assertions/run.ts](packages/eve/src/evals/assertions/run.ts)
- [packages/eve/src/evals/context.ts](packages/eve/src/evals/context.ts)
- [packages/eve/src/evals/index.ts](packages/eve/src/evals/index.ts)
- [packages/eve/src/evals/match.ts](packages/eve/src/evals/match.ts)
- [packages/eve/src/evals/runner/execute-task.test.ts](packages/eve/src/evals/runner/execute-task.test.ts)
- [packages/eve/src/evals/session-content.ts](packages/eve/src/evals/session-content.ts)
- [packages/eve/src/evals/session.ts](packages/eve/src/evals/session.ts)
- [packages/eve/src/evals/types.ts](packages/eve/src/evals/types.ts)

</details>



This page provides a high-level overview of Eve's built-in **Evals Framework** and the **Authoring Benchmark Suite**, focusing on the design and relationship between evaluation definition, execution, and empirical benchmarking. It links to specialized child pages for in-depth details on authoring evals, running them, fixture catalogs, and benchmark authoring.

---

## Evaluation Framework (Evals)

Eve's **Evals Framework** is an internal system to test, validate, and monitor agent behavior by running usage scenarios as scripted tests. It uses the production-style agent runtime surface and durable session APIs to verify prompts, tool interactions, and conversation flows.

### Key Principles

- **Filesystem-First Authoring**: Eval definitions live under an `evals/` directory with `.eval.ts` suffixes, mapping file paths to eval IDs [packages/eve/src/evals/runner/discover.ts:7-22]().
- **Test Context (`t`)**: Each eval is authored as an async function with a `t` context (`EveEvalContext`) for driving sessions, sending messages, collecting assertions, and managing input requests [packages/eve/src/evals/context.ts:42-91]().
- **Deterministic & LLM-Assisted Judgments**: Assertions include hard gate checks (e.g., tool calls made) and soft judgments performed by judge models (separate LLMs analyzing subjective criteria) [packages/eve/src/evals/context.ts:35-40]().
- **Session-Driven Execution**: The eval drives one or more interactable sessions, capturing message streams and session lifecycle events to base the pass/fail criteria and generate rich diagnostic artifacts [packages/eve/src/evals/types.ts:92-141]().

### Evaluation Execution Architecture

```mermaid
%% Title: Evals Execution Architecture Bridging Natural Language and Code Entities
graph TD
    NL_Space["Natural Language Space"]
    Code_Space["Code Entity Space"]

    NL_Space -->|authored in| Eval_Def["defineEval() in *.eval.ts"]
    Eval_Def -->|imports| Eval_Runner["runEvals()"]
    Eval_Runner -->|invoked by| CLI["`eve eval` CLI"]
    Eval_Runner -->|starts| Dev_Server["createDevelopmentServer (local)"]
    Eval_Runner -->|or targets| Remote_Agent["Agent Runtime (URL)"]

    Eval_Runner -->|creates| Eval_Context["EveEvalContext (`t`)"]
    Eval_Context -->|drives| Session_Mgr["EvalSessionManager"]
    Session_Mgr -->|communicates via HTTP/WS| Agent_Process["Agent Runtime Process"]

    Agent_Process -->|emits| Event_Stream["MessageStreamEvent stream"]
    Event_Stream -->|validated by| Assertion_Collector["AssertionCollector"]
    Assertion_Collector -->|summarizes| Eval_Summary["EveEvalRunSummary"]

    style NL_Space fill:none,stroke-width:0
    style Code_Space fill:none,stroke-width:0
```

This structure ensures evals represent high-fidelity, reproducible interaction scenarios that run consistently both locally and on deployed agents in CI/CD.

For more details on authoring evals, assertion APIs, and dataset fan-out, see [Authoring Evals](#6.1). For executing evals via CLI and reports, see [Running & Reporting Evals](#6.2).

---

## Running & Reporting Evals

The eval framework is driven primarily via the CLI command `eve eval`. It handles:

- **Discovery & Filtering**: Evaluates all or targeted eval files, handling dataset expansions [packages/eve/src/evals/cli/eval.ts:48-53]().
- **Local vs. Remote Targeting**: Boots a local Nitro dev runtime or directs traffic to a remote Vercel or other URL [packages/eve/src/evals/cli/eval.ts:132-153]().
- **Concurrency & Timeout Controls**: Supports high concurrency with configurable timeouts per eval [packages/eve/src/evals/runner/execute-task.test.ts:44-152]().
- **Reporting & Strict Mode**: Enables different report formats, threshold-based exit codes (`--strict`), and integration with monitoring systems including a Datadog reporter fixture [packages/eve/src/evals/cli/eval.ts:184-187]().

### Reporting Conceptual Flow

```mermaid
%% Title: Eval CLI Execution & Reporting
flowchart LR
    CLI["`eve eval` CLI command"]
    CLI --> Discovery["Eval Discovery & Filtering"]
    Discovery --> Execution["Parallel Eval Execution"]
    Execution --> Reporting["Aggregate Results & Progress Reporting"]
    Reporting --> Output["Console / JUnit / JSON Outputs"]
    Reporting --> Monitoring["External Reporters (Datadog, etc)"]

    style CLI fill:none,stroke-width:0
```

The system also supports recording detailed session transcripts, tool calls, subagent delegations, and HITL (Human-in-the-Loop) input requests to provide visibility and actionable diagnostics for each run.

See [Running & Reporting Evals](#6.2) for a comprehensive guide to execution modes, CLI flags, and reporting options.

---

## E2E Fixtures Catalog

Eve's Evals framework is tightly integrated with end-to-end test fixtures under `e2e/fixtures/`. These fixtures:

- Cover agent capabilities such as tools, HITL flows, sandbox environments, subagent behavior, schedules, session limits, and extensions.
- Are automatically discovered by the eval runner.
- Enable complex scenario coverage and conformance checking in CI pipelines.

For a complete guide to fixture types, discovery, and provisioning, see [E2E Fixtures Catalog](#6.3).

---

## Authoring Benchmarks

Beyond evals, Eve maintains a dedicated benchmark suite under `apps/benchmarks`. Its purpose is to measure the performance, cost, and qualitative behavior of agents running real authoring cases over numerous models and treatments.

### Highlights

- **Benchmark Models**: A curated list of supported and candidate models, filtered by compatibility and platform harness ("OpenCode", "Claude Code", "Codex") [apps/benchmarks/lib/benchmark-config.ts:7-100]().
- **Representative Authoring Cases**: Real-world agent scenarios (weather tools, OpenAPI connections, conditional approvals, etc.) that capture common usage patterns.
- **Experiment Configs**: Programmatic configurations specifying revision, model, runs, evals, and runtime environment such as sandbox target or local [apps/benchmarks/lib/experiment.ts:10-46]().
- **Cost Accounting**: Estimated token consumption and API cost calculations based on published pricing, supporting normalized comparison between models [apps/benchmarks/scripts/cost.mjs:1-102]().
- **Result Export & Publication**: Automated scripts generate JSON summaries for integration into the docs site and external dashboards [apps/benchmarks/scripts/export-results.mjs:1-152]().

### Benchmark Experiment Flow

```mermaid
%% Title: Benchmark Experiment Setup & Execution
graph TD
    Config["Benchmark Config (model, runs, evals)"]
    Config --> Setup["Native Authoring Setup"]
    Setup --> Run["Run Eval Sessions"]
    Run --> Collect["Collect Metrics (duration, tokens, tool calls)"]
    Collect --> Export["Export Results"]
    Export --> Docs["Docs & Dashboards"]

    subgraph "Authoring Benchmark Models"
      Kimi_K3["moonshotai/kimi-k3 (OpenCode)"]
      Claude_Fable["anthropic/claude-fable-5.1 (Claude Code)"]
      GPT_Sol["openai/gpt-5.6-sol (Codex)"]
      ...MoreModels
    end

    Setup --> Kimi_K3
    Setup --> Claude_Fable
    Setup --> GPT_Sol
```

Benchmarks provide a quantitative baseline for progression and regression detection of key agent capabilities running various LLMs, guiding development investments and QA.

See [Authoring Benchmarks](#6.4) for advanced details on writing benchmark cases, experiments, and publishing results.

---

# Summary

| Topic                    | Purpose                                                     | Child Page                             |
|--------------------------|-------------------------------------------------------------|--------------------------------------|
| **Authoring Evals**      | Define evals with `defineEval`, test contexts, assertions   | [Authoring Evals](#6.1)               |
| **Running & Reporting**  | Execute evals via CLI, run locally or remote, report results| [Running & Reporting Evals](#6.2)     |
| **E2E Fixtures Catalog** | Explore the built-in fixtures driving e2e test coverage     | [E2E Fixtures Catalog](#6.3)          |
| **Authoring Benchmarks** | Manage large-scale benchmark experiments and cost metrics  | [Authoring Benchmarks](#6.4)          |

---

This architecture and tooling ensure that Eve agents are continuously validated in production-like environments, with automated metrics and benchmark results shaping development decisions.

---

# Additional Diagrams

### Map: Eval System—Natural Language to Core Code Entities

```mermaid
graph TB
    NL["Natural Language Testing Scenarios"]
    EvalDef["defineEval()"]
    TestFunc["async test(t) function"]
    Assertions["AssertionCollector"]
    Judge["Judge Model"]

    EvalDef --> TestFunc --> Assertions
    TestFunc --> Judge

    Code["Core Code Entities"]
    Discover["eval runner: discoverEvalFiles()"]
    Runner["runEvals()"]
    Context["EveEvalContext (t)"]
    SessionMgr["EvalSessionManager"]
    AgentRT["Agent Runtime HTTP/WS"]
    Events["MessageStreamEvent Stream"]

    Runner --> Context --> SessionMgr --> AgentRT
    AgentRT --> Events --> Assertions

    NL -->|authored evals| EvalDef
    EvalDef -->|imported by| Runner
```

### Benchmark Models & Harnesses Bridging Natural Language Terms to Code

```mermaid
graph LR
    NL_BM["Benchmark Models (Natural Names)"]
    Code_BM["Benchmark Configs & IDs"]

    NL_BM -->|"Kimi K3"|"kimi-k3"
    NL_BM -->|"Claude Fable 5.1"|"claude-fable-5-1"
    NL_BM -->|"GPT-5.6 Sol"|"gpt-5-6-sol"

    Code_BM["apps/benchmarks/lib/benchmark-config.ts"]
    NL_BM --> Code_BM
```

---

# Sources

- [packages/eve/src/evals/runner/discover.ts:7-22]()
- [packages/eve/src/evals/context.ts:21-103]()
- [packages/eve/src/evals/cli/eval.ts:48-53]()
- [packages/eve/src/evals/cli/eval.ts:132-160]()
- [packages/eve/src/evals/assertions/run.ts:92-117]()
- [packages/eve/src/evals/types.ts:90-141]()
- [packages/eve/src/evals/runner/execute-task.test.ts:44-152]()
- [apps/benchmarks/lib/benchmark-config.ts:1-100]()
- [apps/benchmarks/lib/experiment.ts:10-46]()
- [apps/benchmarks/scripts/cost.mjs:1-102]()
- [apps/benchmarks/scripts/export-results.mjs:1-152]()

---

# Page: Authoring Evals

# Authoring Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evals/assertions.mdx](docs/evals/assertions.mdx)
- [docs/evals/cases.mdx](docs/evals/cases.mdx)
- [docs/evals/judge.mdx](docs/evals/judge.mdx)
- [docs/evals/overview.mdx](docs/evals/overview.mdx)
- [docs/evals/running.mdx](docs/evals/running.mdx)
- [e2e/fixtures/agent-basic-runtime/evals/runtime/multi-turn-session.eval.ts](e2e/fixtures/agent-basic-runtime/evals/runtime/multi-turn-session.eval.ts)
- [e2e/fixtures/agent-skills/evals/skills/dynamic-skill-map.eval.ts](e2e/fixtures/agent-skills/evals/skills/dynamic-skill-map.eval.ts)
- [e2e/fixtures/agent-skills/evals/skills/dynamic-skill.eval.ts](e2e/fixtures/agent-skills/evals/skills/dynamic-skill.eval.ts)
- [e2e/fixtures/agent-tools/evals/dynamic-tools/multi-turn.eval.ts](e2e/fixtures/agent-tools/evals/dynamic-tools/multi-turn.eval.ts)
- [e2e/fixtures/agent-workflow-stress/evals/concurrent-workflow-turns.eval.ts](e2e/fixtures/agent-workflow-stress/evals/concurrent-workflow-turns.eval.ts)
- [e2e/fixtures/agent-workflow-stress/evals/sequential-workflow-turns.eval.ts](e2e/fixtures/agent-workflow-stress/evals/sequential-workflow-turns.eval.ts)
- [packages/eve/src/evals/assertions/run.test.ts](packages/eve/src/evals/assertions/run.test.ts)
- [packages/eve/src/evals/assertions/run.ts](packages/eve/src/evals/assertions/run.ts)
- [packages/eve/src/evals/context.ts](packages/eve/src/evals/context.ts)
- [packages/eve/src/evals/index.ts](packages/eve/src/evals/index.ts)
- [packages/eve/src/evals/match.ts](packages/eve/src/evals/match.ts)
- [packages/eve/src/evals/runner/execute-task.test.ts](packages/eve/src/evals/runner/execute-task.test.ts)
- [packages/eve/src/evals/runner/execute-task.ts](packages/eve/src/evals/runner/execute-task.ts)
- [packages/eve/src/evals/runner/run-evals.test.ts](packages/eve/src/evals/runner/run-evals.test.ts)
- [packages/eve/src/evals/runner/run-evals.ts](packages/eve/src/evals/runner/run-evals.ts)
- [packages/eve/src/evals/session-content.ts](packages/eve/src/evals/session-content.ts)
- [packages/eve/src/evals/session.ts](packages/eve/src/evals/session.ts)
- [packages/eve/src/evals/types.ts](packages/eve/src/evals/types.ts)

</details>



The Eve framework provides a built-in evaluation system designed to rigorously test agent behavior through programmatic assertions and LLM-based judging. This page details how to author evaluations (evals) using the core `defineEval` API, following required file conventions, utilizing the test context and assertions, handling judge models, managing eval configuration, leveraging dataset fan-out, and working with YAML loaders.

---

## Overview and File Convention

Evals are located in the `evals/` directory within the project and must use the `.eval.ts` file extension for automatic discovery by the Eve CLI. This design supports filesystem-driven test discovery and structured namespace handling.

### ID Derivation

Eve evaluates IDs are derived from the relative file path within the `evals/` directory:

| Eval File Path                      | Eval ID        |
|-----------------------------------|----------------|
| `evals/weather.eval.ts`            | `weather`      |
| `evals/sub/forecast.eval.ts`      | `sub/forecast` |

If an eval file exports an array of evals, Eve suffixes each exported entry with zero-padded numeric IDs automatically (e.g., `weather/0000`, `weather/0001`).

This convention enables clean organization and scaling of evaluation scenarios.

Sources: [packages/eve/src/evals/index.ts:5-5](), [e2e/fixtures/agent-tools/evals/static-tools/fanout-authored.eval.ts:6-39]()

---

## The `defineEval` API

The primary entry point for creating an evaluation is through the `defineEval` helper. It encapsulates the test logic as an asynchronous function, exposing a rich context parameter `t` that allows interacting with the agent, asserting outcomes, and interacting with workflows.

```ts
import { defineEval } from "eve/evals";

export default defineEval({
  description: "Example eval that asserts a tool call",
  async test(t) {
    const turn = await t.send("What's the weather in Brooklyn?");
    t.calledTool("get_weather", { input: { city: "Brooklyn" } });
    t.succeeded();
  },
});
```

### Architecture and Data Flow

The following diagram illustrates how authored evals fit within the Eve system, bridging natural language interactions with code entities:

```mermaid
graph TD
    subgraph "Code Entity Space [packages/eve/src/evals/]"
        DEF_EVAL["defineEval()"]
        TEST_FN["test(t: EveEvalContext)"]
        T_SEND["t.send(message) → turn"]
        T_ASSERT["t.calledTool(), t.succeeded(), ..."]
        DERIVED_FACTS["EveEvalDerivedFacts from event stream"]
        MATCH_LOGIC["Matchers / filters (toolCallMatches, eventMatches)"]
        JUDGE_MODEL["t.judge.* (LLM Judging)"]
    end

    subgraph "Natural Language Space"
        PROMPT["User prompt / test input"]
        AGENT_MSG["Agent assistant message"]
        TOOL_OUTPUT["Tool or subagent invocation results"]
        HUMAN_INPUT["HITL input requests/responses"]
        SEMANTIC_JUDGE["LLM-based scoring for correctness"]
    end

    DEF_EVAL --> TEST_FN
    TEST_FN -- "sends message" --> T_SEND
    T_SEND -- "produces" --> PROMPT
    PROMPT -- "agent generates" --> AGENT_MSG
    AGENT_MSG -- "triggers" --> TOOL_OUTPUT
    TOOL_OUTPUT -- "populates" --> DERIVED_FACTS
    TEST_FN -- "assertions use" --> T_ASSERT
    T_ASSERT -- "uses" --> MATCH_LOGIC
    MATCH_LOGIC -- "filters" --> DERIVED_FACTS
    T_ASSERT -- "may call" --> JUDGE_MODEL
    JUDGE_MODEL -- "scores" --> SEMANTIC_JUDGE
```

Sources: [packages/eve/src/evals/index.ts:5-5](), [packages/eve/src/evals/types.ts:75-131]()  

---

## The `test(t)` Function and Eval Context

The test function receives an `EveEvalContext` parameter `t` that provides a comprehensive API to drive the interaction and perform assertions.

### Core Capabilities on `t`

- `t.send(message: string, options?): Promise<EveEvalTurn>`  
  Sends a message to the agent, returning a promise resolving to a turn object representing the assistant's response.

- `t.newSession(): EveEvalSession`  
  Creates a new isolated session for multi-session or concurrency scenarios.

- `t.succeeded()`, `t.parked()`, `t.calledTool()`, `t.calledSubagent()`, etc.  
  Scoped assertions operating over the run’s event stream.

- `t.check(value, assertion)`  
  Value-level assertion applying an explicit assertion on any computed value or message.

- `t.require(value, assertion)`  
  Like `check` but throws on a failed assertion, useful for gating subsequent logic.

- `t.judge`  
  An object exposing judge methods that use an AI model to semantically score outputs.

- `t.log(message: string)`  
  Emits a timestamped message in the test logs.

- `t.sleep(ms?: number): Promise<void>`  
  Pauses execution, useful for throttling or waiting for conditions.

- `t.cancel()`  
  Cancels the current session if applicable.

### Turn Objects

Each `t.send()` call returns an `EveEvalTurn` object, which extends the same assertion methods scoped to that single turn.

```ts
const turn = await t.send("Hello agent");
turn.calledTool("echo", { input: { text: "Hello agent" } });
turn.messageIncludes("Hello");
```

Sources: [packages/eve/src/evals/context.ts:21-103](), [packages/eve/src/evals/session.ts:75-190]()

---

## Assertions and Matchers

### Scoped Assertions

Eve provides a wide set of scoped assertions that evaluate the entire run or fine-grained subsets.

| Assertion Method         | Description                                                  |
|-------------------------|--------------------------------------------------------------|
| `t.succeeded()`          | Asserts run completed without failure or waiting state.     |
| `t.parked()`             | Asserts run ended parked awaiting human HITL input.         |
| `t.calledTool(name, opts)` | Asserts a tool call occurred, optionally filtered by input, output, count, status. |
| `t.notCalledTool(name)`  | Asserts no calls to the named tool.                          |
| `t.calledSubagent(name, opts)` | Asserts a subagent was called, with filtering options.   |
| `t.messageIncludes(token)` | Checks if assistant message contains substring or regex.   |
| `turn.eventsSatisfy(label, fn)` | Custom predicate to validate event stream for a turn.   |

### The Matcher Mini-language

Many assertions accept matcher options which can be:

- Partial deep objects (matching subsets).
- Regular expressions matching string fields.
- Predicate functions returning booleans.

Example:

```ts
t.calledTool("bash", { input: { command: /^pwd/ }, count: 1 });
t.calledTool("echo", { count: (count) => count >= 2 });
t.calledTool("echo", { output: (value) => String(value).includes(marker) });
t.calledSubagent("weather", { remoteUrl: (url) => url === process.env.WEATHER_AGENT_URL });
```

Sources: [packages/eve/src/evals/assertions/run.ts:37-199](), [packages/eve/src/evals/match.ts:6-69](), [docs/evals/assertions.mdx:8-108]()

---

## Judge Models for Semantic Grading

Deterministic assertions may be insufficient for nuanced grading; Eve supports "judge models," which use large language models (LLMs) to semantically evaluate correctness.

The `t.judge` namespace exposes helpers that prompt the judge model with context and retrieve a 0–1 score for correctness or other qualitative metrics.

### Judge Interaction Flow

```mermaid
sequenceDiagram
    participant EvalTest as test(t)
    participant JudgeContext as t.judge.autoevals
    participant LLM as LanguageModel
    participant Collector as AssertionCollector

    EvalTest->>JudgeContext: submitText(expected, options)
    JudgeContext->>LLM: send prompt + context
    LLM-->>JudgeContext: rating (0.0 to 1.0)
    JudgeContext->>Collector: record assertion result
```

The judge model configuration is supplied in the project-level `defineEvalConfig`.

Sources: [packages/eve/src/evals/types.ts:30-34](), [docs/evals/judge.mdx]()

---

## `defineEvalConfig` — Eval Configuration

Every evaluation suite should include a `evals.config.ts` file exporting a `defineEvalConfig` declaration. This config centralizes settings affecting all evals:

- Default judge model and options.
- Timeout values.
- Concurrency settings.
- Reporters to apply broadly.

This config is merged with per-eval configs and respected by the runner.

Sources: [packages/eve/src/evals/index.ts:6-6]()

---

## Dataset Fan-out

Eval files may export an array of eval definitions instead of a single one. This supports "dataset fan-out," running the same test logic with different parameter rows.

Example pattern:

```ts
const LABELS = ["foo", "bar", "baz"];

export default LABELS.map((label) =>
  defineEval({
    description: `Test scenario for ${label}`,
    async test(t) {
      await t.send(`Process label ${label}`);
      t.calledTool("processor", { input: { label } });
    },
  }),
);
```

This pattern is useful to run exhaustive dataset cases within a single `*.eval.ts` file, where Eve will generate IDs like `originalEval/0000`, `originalEval/0001`, etc.

Sources: [e2e/fixtures/agent-tools/evals/static-tools/fanout-authored.eval.ts:6-39]()

---

## YAML Loaders and Data in Evals

While not shown directly in our code excerpts, Eve supports loading YAML-encoded datasets or configurations for use within evals. This integrates well into fan-out scenarios where datasets are stored in `.yaml` or `.yml` files, parsed automatically, and transformed into arrays of eval definitions.

This enables clean separation of data and test logic.

---

## Representative Eval Examples

### Sequential Workflow Turns Eval

Stress test running 100 sequential turns inside one durable session, asserting message correctness and session ID consistency.

```ts
import { defineEval } from "eve/evals";
import { equals } from "eve/evals/expect";

export default defineEval({
  description: "Workflow stress: one durable session completes 100 sequential turns.",
  tags: ["stress", "workflow", "sequential"],

  async test(t) {
    let sessionId;
    for (let turnNumber = 1; turnNumber <= 100; turnNumber++) {
      const marker = `sequential-turn-${String(turnNumber).padStart(3, "0")}`;
      const result = await t.send(marker);
      sessionId ??= result.sessionId;
      const turn = result.expectOk();

      await t.require(turn.sessionId, equals(sessionId));
      await t.require(turn.message, equals(`stress-ack:${turnNumber}:${marker}`));
    }
    t.succeeded();
  },
});
```

### Concurrent Workflow Turns Eval

Run 50 durable sessions concurrently, each completing 2 turns, for a total of 100 turns. Checks that each session maintains consistent message output.

```ts
import { defineEval } from "eve/evals";
import { equals } from "eve/evals/expect";

export default defineEval({
  description: "Workflow stress: 50 durable sessions complete 100 total turns.",
  tags: ["stress", "workflow", "concurrent"],

  async test(t) {
    const sessions = Array.from({ length: 50 }, () => t.newSession());

    const firstTurns = await Promise.all(
      sessions.map((session, index) => session.send(`stress-session-${String(index + 1).padStart(2, "0")}-turn-1`)),
    );

    const secondTurns = await Promise.all(
      sessions.map((session, index) => session.send(`stress-session-${String(index + 1).padStart(2, "0")}-turn-2`)),
    );

    for (let i = 0; i < 50; i++) {
      const first = firstTurns[i].expectOk();
      const second = secondTurns[i].expectOk();

      await t.require(first.message, equals(`stress-ack:1:stress-session-${String(i + 1).padStart(2, "0")}-turn-1`));
      await t.require(second.message, equals(`stress-ack:2:stress-session-${String(i + 1).padStart(2, "0")}-turn-2`));
      await t.require(second.sessionId, equals(first.sessionId));
    }
    t.succeeded();
  },
});
```

Sources: [e2e/fixtures/agent-workflow-stress/evals/sequential-workflow-turns.eval.ts:1-53](), [e2e/fixtures/agent-workflow-stress/evals/concurrent-workflow-turns.eval.ts:1-95]()

---

## Eval Workflow Execution and Reporting

When running evals, the runner:

- Applies the merged config and defaults.
- Executes evals with concurrency limits (`maxConcurrency` defaults to 8).
- Drives session creation, message sending, and assertion collection.
- Writes artifacts and invokes reporters for structured output.

The `runEvals()` function handles these steps including reporter notifications at `onEvalStart`, `onSessionStart`, and `onEvalComplete`.

```mermaid
sequenceDiagram
    participant Runner as runEvals()
    participant Eval as defineEval
    participant Target as EvalTargetHandle
    participant Client as Eve Client
    participant Reporter as EvalReporter

    Runner->>Eval: Start eval test
    Eval->>Client: sends messages via t.send()
    Client-->>Eval: returns assistant turns
    Eval->>Eval: Applies assertions/scorings
    Eval->>Runner: returns task results
    Runner->>Reporter: notify onEvalStart/onSessionStart/onEvalComplete
    Runner->>FileSystem: write artifacts to .eve/evals/
```

Sources: [packages/eve/src/evals/runner/run-evals.ts:1-185](), [packages/eve/src/evals/runner/run-evals.test.ts:100-230]()

---

# Summary

Authoring Evals in Eve involves creating `.eval.ts` files exporting evaluation definitions with `defineEval`. Each eval runs a `test(t)` function that drives the agent interaction and asserts correctness using scoped and value assertions. Complex semantic grading can be delegated to judge models configured globally via `defineEvalConfig`. Evals can be fanned out over datasets for comprehensive coverage. The runner orchestrates execution with concurrency and reporting support, writing detailed artifacts for analysis.

The evaluation system enables rigorous, repeatable, and observable validation of Eve agents, critical for ensuring quality in agent behavior over time.

---

Sources:  
- [packages/eve/src/evals/index.ts:1-30]()  
- [packages/eve/src/evals/context.ts:21-103]()  
- [packages/eve/src/evals/assertions/run.ts:37-199]()  
- [packages/eve/src/evals/match.ts:6-50]()  
- [packages/eve/src/evals/session.ts:75-190]()  
- [e2e/fixtures/agent-workflow-stress/evals/sequential-workflow-turns.eval.ts:1-53]()  
- [e2e/fixtures/agent-workflow-stress/evals/concurrent-workflow-turns.eval.ts:1-95]()  
- [packages/eve/src/evals/runner/run-evals.ts:1-185]()  
- [docs/evals/assertions.mdx:1-108]()

---

# Page: Running & Reporting Evals

# Running & Reporting Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/discover-e2e-fixtures.mjs](.github/scripts/discover-e2e-fixtures.mjs)
- [.github/scripts/discover-e2e-fixtures.test.mjs](.github/scripts/discover-e2e-fixtures.test.mjs)
- [.github/workflows/bundle-analysis.yml](.github/workflows/bundle-analysis.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-local.yml](.github/workflows/e2e-local.yml)
- [.github/workflows/e2e-postgres.yml](.github/workflows/e2e-postgres.yml)
- [.github/workflows/e2e-vercel.yml](.github/workflows/e2e-vercel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/evals/running.mdx](docs/evals/running.mdx)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/agent-prompt-cache/agent/agent.ts](e2e/fixtures/agent-prompt-cache/agent/agent.ts)
- [e2e/fixtures/agent-prompt-cache/agent/instructions.md](e2e/fixtures/agent-prompt-cache/agent/instructions.md)
- [e2e/fixtures/agent-prompt-cache/evals/evals.config.ts](e2e/fixtures/agent-prompt-cache/evals/evals.config.ts)
- [e2e/fixtures/agent-prompt-cache/package.json](e2e/fixtures/agent-prompt-cache/package.json)
- [e2e/fixtures/agent-prompt-cache/tsconfig.json](e2e/fixtures/agent-prompt-cache/tsconfig.json)
- [e2e/fixtures/agent-self-modification/.gitignore](e2e/fixtures/agent-self-modification/.gitignore)
- [e2e/fixtures/agent-self-modification/.vercelignore](e2e/fixtures/agent-self-modification/.vercelignore)
- [e2e/fixtures/agent-self-modification/agent/agent.ts](e2e/fixtures/agent-self-modification/agent/agent.ts)
- [e2e/fixtures/agent-self-modification/agent/channels/eve.ts](e2e/fixtures/agent-self-modification/agent/channels/eve.ts)
- [e2e/fixtures/agent-self-modification/agent/instructions.md](e2e/fixtures/agent-self-modification/agent/instructions.md)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts)
- [e2e/fixtures/agent-workflow-stress/evals/concurrent-workflow-turns.eval.ts](e2e/fixtures/agent-workflow-stress/evals/concurrent-workflow-turns.eval.ts)
- [e2e/fixtures/agent-workflow-stress/evals/sequential-workflow-turns.eval.ts](e2e/fixtures/agent-workflow-stress/evals/sequential-workflow-turns.eval.ts)
- [package.json](package.json)
- [packages/eve/src/cli/acp/command.ts](packages/eve/src/cli/acp/command.ts)
- [packages/eve/src/cli/agent-command.test.ts](packages/eve/src/cli/agent-command.test.ts)
- [packages/eve/src/cli/application-command.test.ts](packages/eve/src/cli/application-command.test.ts)
- [packages/eve/src/cli/application-command.ts](packages/eve/src/cli/application-command.ts)
- [packages/eve/src/cli/application-root.test.ts](packages/eve/src/cli/application-root.test.ts)
- [packages/eve/src/cli/application-root.ts](packages/eve/src/cli/application-root.ts)
- [packages/eve/src/cli/invoke/command.ts](packages/eve/src/cli/invoke/command.ts)
- [packages/eve/src/evals/cli/eval.ts](packages/eve/src/evals/cli/eval.ts)
- [packages/eve/src/evals/runner/discover.integration.test.ts](packages/eve/src/evals/runner/discover.integration.test.ts)
- [packages/eve/src/evals/runner/discover.ts](packages/eve/src/evals/runner/discover.ts)
- [packages/eve/src/evals/runner/execute-task.ts](packages/eve/src/evals/runner/execute-task.ts)
- [packages/eve/src/evals/runner/run-evals.test.ts](packages/eve/src/evals/runner/run-evals.test.ts)
- [packages/eve/src/evals/runner/run-evals.ts](packages/eve/src/evals/runner/run-evals.ts)
- [packages/eve/src/harness/prompt-cache-accounting.test.ts](packages/eve/src/harness/prompt-cache-accounting.test.ts)
- [packages/eve/test/scenarios/eval-command-environment.scenario.test.ts](packages/eve/test/scenarios/eval-command-environment.scenario.test.ts)

</details>



The Eve evaluation framework provides a robust mechanism for validating agent behavior against expected outcomes. It supports local execution during development and remote execution against deployed Vercel environments. The system integrates LLM-based scoring (judges), structured reporting, and automated CI integration via an extensive e2e fixture structure.

---

## The `eve eval` CLI

The `eve eval` command is the primary interface for executing evaluation suites defined as `*.eval.ts` files within an `evals/` directory of a project. Its core is implemented in the function `runEvalCommand` which orchestrates discovery of evals, configuration loading, target resolution, execution, and reporting [[packages/eve/src/evals/cli/eval.ts:47-188]]().

### Discovery & Environment Setup

Key steps performed by the CLI before running evaluations:

1. **Load Env Files**  
   The CLI loads environment variable files such as `.env` and `.env.local` via the helper `loadDevelopmentEnvironmentFiles(appRoot)` to enrich `process.env` [[packages/eve/src/evals/cli/eval.ts:54-59]]().

2. **Discover Evals**  
   It scans the project root for eval definitions using `discoverAndImportEvals(appRoot, requestedEvalIds)`, importing all `*.eval.ts` files under `evals/` [[packages/eve/src/evals/cli/eval.ts:60-62]]().  
   - If no evals are found, it checks for misplaced eval files inside `agent/` with `findMisplacedEvalDirs()` and issues helpful errors [[packages/eve/src/evals/cli/eval.ts:63-79]]().

3. **Filter by Tags**  
   Evals can be filtered to run only those with included tags or exclude certain tags, using the `filterEvalsByTags` utility [[packages/eve/src/evals/cli/eval.ts:80-90]]().

4. **Load Eval Config**  
   The CLI requires an `evals.config.ts` file that provides global config, such as judge models or timeouts, discovered using `discoverEvalConfig(appRoot)` [[packages/eve/src/evals/cli/eval.ts:120-127]]().

### Execution Targets: Local vs. Remote

The evals can run against different targets, selectable via CLI options:

| Target Mode             | Description                        | Resolution Mechanism                                         |
|------------------------|----------------------------------|--------------------------------------------------------------|
| **Local (default)**     | Runs against a locally started agent, typically for development iteration and quick feedback. | Boots a `DevelopmentServer` on localhost, returning its URL [[packages/eve/src/evals/cli/eval.ts:147-159]](). |
| **Remote (`--url`)**    | Runs against a deployed remote agent instance, like a Vercel preview URL, facilitating end-to-end tests on deployed code. | Creates a remote `EvalClient` with the URL, resolving the target handle [[packages/eve/src/evals/cli/eval.ts:134-145]](). |

Before running evals, the CLI sets internal environment flags for evaluation context and run-ids (`EVE_EVALUATION_ENV_FLAG` and `EVE_EVALUATION_RUN_ID_ENV`) to coordinate setup across providers and tooling [[packages/eve/src/evals/cli/eval.ts:148-150]]().

### CLI Flags & Behaviors

| Flag             | Behavior                                                                                                         |
|------------------|------------------------------------------------------------------------------------------------------------------|
| `--strict`       | Causes the CLI to exit with code 1 if any eval fails or gate thresholds are missed, enforcing zero-failure policy.       |
| `--tag` / `--exclude-tag` | Include or exclude evals matching given tags, enabling selective test execution.                            |
| `--json`         | Outputs the full summary as JSON, disabling console reporters for machine-readable integration.                   |
| `--junit <path>` | Produces JUnit XML reports saved to the specified path, compatible with CI pipeline reporting.                   |
| `--list`         | Lists matching evals without running them, useful for discovery or dry runs.                                     |
| `--verbose`      | Enables detailed log forwarding from evals to the CLI console.                                                  |

---

## Reporting & Output

Eve’s evaluation framework supports multiple reporting formats through the extensible `EvalReporter` interface.

- **Console Reporter** (default) streams live status updates, test progress, and results to the user’s terminal [[packages/eve/src/evals/runner/reporters/console.ts]]().
- **JUnit Reporter** creates XML test reports consumable by CI systems, enabled with `--junit` [[packages/eve/src/evals/runner/reporters/junit.ts]]().
- **JSON Output** dumps the entire evaluation summary to stdout for structured processing with `--json`.

Reporters are composed dynamically in the CLI command handler arrcording to selected flags [[packages/eve/src/evals/cli/eval.ts:162-166]]().

---

## Evaluation Execution Flow

The actual evaluation processing is managed by the `runEvals` function which takes care of orchestration, concurrency, and timeout constraints [[packages/eve/src/evals/cli/eval.ts:166-180]]().

**Execution flow overview:**

```mermaid
sequenceDiagram
    participant CLI as "eve eval CLI command"
    participant Runner as "runEvals()"
    participant DevServer as "DevelopmentServer (local target)"
    participant RemoteClient as "EvalClient (remote target)"
    participant AgentRuntime as "Agent Runtime (eval target)"
    participant Facts as "deriveRunFacts()"

    CLI->>Runner: start evals with filters & options
    loop for each eval
        Runner->>AgentRuntime: evaluate test steps (via EvalClient)
        AgentRuntime-->>Runner: streams message events
        Runner->>Facts: derive evaluation facts (toolCalls, hits, etc)
        Facts-->>Runner: pass derived facts
        Runner->>Runner: assert test expectations
    end
    Runner-->>CLI: return EvalSummary with all results
```

---

## Local vs. Vercel E2E Fixture Structure in CI

Eve uses a structured fixture directory pattern for its end-to-end (e2e) tests, where each fixture is a minimal agent project that contains specific evals:

- You can run fixture evals locally with real matrix models or in CI on Vercel preview deployments using mock models [[e2e/README.md:9-13]](), [[e2e/README.md:84-108]]().

- The **Local (model suite)** CI workflow runs every fixture against the local durable runtime using real provider models. Fixtures with `"e2e": { "modelMatrix": "full" }` in their `package.json` run on all listed matrix models; others run on the default.

- The **Vercel (world suite)** CI workflow deploys each fixture as a preview deployment and runs evals with deterministic mock models (`EVE_E2E_MODEL=mock`), verifying infrastructure reliability and streaming behavior without model flake [[e2e/README.md:14-19]]().

**High-Level CI Workflow Diagram:**

```mermaid
graph LR
    subgraph "Local Model Suite (e2e-local.yml)"
        FixtureDirsLoc["e2e/fixtures/* with evals/"]
        BuildLocal["Build eve & fixture agent"]
        RunEvalsLoc["Run 'eve eval --strict'"]
    end

    subgraph "Vercel World Suite (e2e-vercel.yml)"
        FixtureDirsVer["e2e/fixtures/* with evals/"]
        BuildVercel["Build eve & fixture agent"]
        VercelDeploy["vc deploy --prebuilt"]
        RunEvalsVer["Run 'eve eval --strict --url <vercel_deploy_url>'"]
    end

    FixtureDirsLoc --> BuildLocal --> RunEvalsLoc
    FixtureDirsVer --> BuildVercel --> VercelDeploy --> RunEvalsVer
```

The fixture discovery logic for these workflows is handled by `.github/scripts/discover-e2e-fixtures.mjs`, which collects fixtures from `e2e/fixtures` and `apps/fixtures`, filters them by model/world matrices declared in `e2e/matrix.json`, and emits job matrices for GitHub Actions to run [[.github/scripts/discover-e2e-fixtures.mjs:1-134]]().

---

## Eval `--strict` Mode

Running `eve eval --strict` enforces that:

- Any failing test or unmet threshold produces a non-zero exit code (1).
- Soft errors such as threshold misses (e.g., low scores) are also treated as failures.
- The command hence becomes suitable for CI gating, requiring all evals to pass for the build to succeed.

This is implemented by checking the `summary.failures` count and evaluation metrics after `runEvals` completes, and setting `process.exitCode` accordingly in `runEvalCommand` [[packages/eve/src/evals/cli/eval.ts:183-189]]().

---

## Reporters & The Datadog Fixture

Besides Console and JUnit reporters, the evaluation system supports custom reporters, including one built as a fixture that uploads eval metrics and events to Datadog. This fixture allows for powerful telemetry aggregation and tracking performance or regression metrics from CI runs. While the details of the Datadog reporter fixture itself are external, the reporting architecture allows plugging in such reporters transparently during an eval run [[packages/eve/src/evals/runner/reporters/types.ts]]().

---

## E2E Fixture: Redeploy Eval Example

The `agent-tools-sandbox` fixture includes an advanced eval, `redeploy.eval.ts`, that tests sandbox persistence across incremental deployments on Vercel [[e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts:9-139]]():

- Writes a file into the sandbox workspace during a session.
- Performs a deployment update that changes agent instructions but does not rotate the sandbox.
- Confirms the parked session can still see the file after this update.
- Then a second update adds a skill, rotating sandbox keys.
- Verifies the file is no longer present under the new sandbox version.
- Starts a fresh session that loads the new skill and verifies it functions.

The test itself performs the build and deploy steps inside the eval function, coordinating with the `Vercel Alias Repoint` step via CLI tooling (`pnpm exec vc deploy`) [[e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts:140-163]]().

**Redeploy Eval Workflow Diagram:**

```mermaid
graph TD
    T0["t0: Write file to sandbox"]
    T1["t1: Deploy update with instructions change"]
    T2["t2: Verify file persistence"]
    T3["t3: Deploy update adding skill (rotates sandbox)"]
    T4["t4: New session loads new skill"]
    EVE_B["`pnpm exec eve build`"]
    VC_D["`vc deploy --prebuilt`"]
    ALIAS["Vercel Alias Repoint"]

    T1 --> EVE_B
    EVE_B --> VC_D
    VC_D --> ALIAS
    T3 --> EVE_B
```

---

## Summary

| Aspect                          | Description                                                                                      | Key Code & Config                                   |
|--------------------------------|------------------------------------------------------------------------------------------------|---------------------------------------------------|
| **CLI EntryPoint**              | `runEvalCommand()` manages discovery, filter, execution, reporting                            | `packages/eve/src/evals/cli/eval.ts:[40-188]`     |
| **Eval Discovery**              | Finds `*.eval.ts` files in `evals/` directory, applies tag filters                            | `discoverAndImportEvals`                           |
| **Local vs Remote Target**      | Local uses `DevelopmentServer`, remote uses client targeting a URL                            | `createDevelopmentServer()`, `createEvalClient()` |
| **Reporting**                   | Console, JUnit (XML), JSON output available                                                  | `Console()`, `JUnit()`, JSON flag                  |
| **Strict Mode**                 | Enforces zero-failure exit code on any failure threshold miss                               | `--strict` flag logic                               |
| **E2E Fixtures in CI**          | Discovered via script, run against real matrix locally or mock models remotely on Vercel    | `.github/scripts/discover-e2e-fixtures.mjs`        |
| **Advanced Eval Example**       | Sandbox redeploy testing persistent and rotated workspace semantics                          | `agent-tools-sandbox/evals/sandbox/redeploy.eval.ts` |

---

## References & Sources

- `runEvalCommand` and CLI eval entry: `packages/eve/src/evals/cli/eval.ts:26-188`  
- Eval discovery and filtering: `packages/eve/src/evals/runner/discover.ts:20-61`  
- Reporter implementations: `packages/eve/src/evals/runner/reporters/`  
- Fixture discovery script: `.github/scripts/discover-e2e-fixtures.mjs`  
- E2E fixture README and build flows: `e2e/README.md:1-159`  
- Redeploy eval logic: `e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts:1-163`  
- CI workflows for local and Vercel e2e runs: `.github/workflows/e2e-local.yml`, `.github/workflows/e2e-vercel.yml`

---

# Eval CLI to Code Entity Mapping

```mermaid
graph LR
    subgraph "Eve CLI (Natural Language Space)"
        CLI["`eve eval` command"]
        FLAGS["CLI Flags: --strict, --json, --junit, --list"]
        TARGET["Eval Target: local vs --url remote"]
        FILTERS["Tag filters (--tag, --exclude-tag)"]
        REPORTS["Reporting (console, JUnit, JSON)"]
    end

    subgraph "Code Entity Space (packages/eve/src/evals/cli)"
        RunCmd[runEvalCommand()]
        Discover[discoverAndImportEvals()]
        Filter[filterEvalsByTags()]
        DevSrv[createDevelopmentServer()]
        RemoteCli[createEvalClient()]
        ReportConsole[Console reporter]
        ReportJUnit[JUnit reporter]
    end

    CLI --> RunCmd
    FLAGS --> RunCmd
    FILTERS --> Filter --> RunCmd
    TARGET -->|local| DevSrv --> RunCmd
    TARGET -->|remote| RemoteCli --> RunCmd
    REPORTS --> ReportConsole --> RunCmd
    REPORTS --> ReportJUnit --> RunCmd
```

---

# E2E Fixture Discovery and CI Workflow Mapping

```mermaid
graph TD
    subgraph "E2E Fixture Discovery"
        DiscoverScript[".github/scripts/discover-e2e-fixtures.mjs"]
        MatrixJson["e2e/matrix.json (models, worlds)"]
        FixtureDirs["Fixture directories with evals/"]
        FixtureMetadata["package.json (e2e config: modelMatrix, worlds)"]
    end

    subgraph "GitHub Actions CI"
        LocalWorkflow["e2e-local.yml (local model suite)"]
        VercelWorkflow["e2e-vercel.yml (Vercel world suite)"]
        BuildAndTestLocal["Build fixture & run evals locally"]
        BuildAndDeployVercel["Build, deploy fixture, run evals remotely"]
    end

    FixtureDirs --> FixtureMetadata
    MatrixJson --> DiscoverScript
    FixtureMetadata --> DiscoverScript
    DiscoverScript --> LocalWorkflow
    DiscoverScript --> VercelWorkflow
    LocalWorkflow --> BuildAndTestLocal
    VercelWorkflow --> BuildAndDeployVercel
```

---

This page documents the critical technical details of running and reporting Eve `eval`s, the `eve eval` CLI, its execution modes, reporting mechanisms, and how these integrate into the Eve CI infrastructure for robust validation of agent behavior on local and deployed environments.

---

# Page: E2E Fixtures Catalog

# 6.3 E2E Fixtures Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/discover-e2e-fixtures.mjs](.github/scripts/discover-e2e-fixtures.mjs)
- [.github/scripts/discover-e2e-fixtures.test.mjs](.github/scripts/discover-e2e-fixtures.test.mjs)
- [.github/workflows/bundle-analysis.yml](.github/workflows/bundle-analysis.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-local.yml](.github/workflows/e2e-local.yml)
- [.github/workflows/e2e-postgres.yml](.github/workflows/e2e-postgres.yml)
- [.github/workflows/e2e-vercel.yml](.github/workflows/e2e-vercel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/agent-prompt-cache/agent/agent.ts](e2e/fixtures/agent-prompt-cache/agent/agent.ts)
- [e2e/fixtures/agent-prompt-cache/agent/instructions.md](e2e/fixtures/agent-prompt-cache/agent/instructions.md)
- [e2e/fixtures/agent-prompt-cache/evals/evals.config.ts](e2e/fixtures/agent-prompt-cache/evals/evals.config.ts)
- [e2e/fixtures/agent-prompt-cache/package.json](e2e/fixtures/agent-prompt-cache/package.json)
- [e2e/fixtures/agent-prompt-cache/tsconfig.json](e2e/fixtures/agent-prompt-cache/tsconfig.json)
- [e2e/fixtures/agent-self-modification/.gitignore](e2e/fixtures/agent-self-modification/.gitignore)
- [e2e/fixtures/agent-self-modification/.vercelignore](e2e/fixtures/agent-self-modification/.vercelignore)
- [e2e/fixtures/agent-self-modification/agent/agent.ts](e2e/fixtures/agent-self-modification/agent/agent.ts)
- [e2e/fixtures/agent-self-modification/agent/channels/eve.ts](e2e/fixtures/agent-self-modification/agent/channels/eve.ts)
- [e2e/fixtures/agent-self-modification/agent/instructions.md](e2e/fixtures/agent-self-modification/agent/instructions.md)
- [e2e/fixtures/agent-tools-hitl/agent/channels/eve.ts](e2e/fixtures/agent-tools-hitl/agent/channels/eve.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/authorized-gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/authorized-gate.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/oauth-authorized-gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/oauth-authorized-gate.ts)
- [e2e/fixtures/agent-tools-hitl/agent/tools/responder-gate.ts](e2e/fixtures/agent-tools-hitl/agent/tools/responder-gate.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-cancel.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-cancel.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-nonblocking.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth-nonblocking.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response-oauth.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/authorized-response.eval.ts)
- [e2e/fixtures/agent-tools-hitl/evals/hitl/text-approve.eval.ts](e2e/fixtures/agent-tools-hitl/evals/hitl/text-approve.eval.ts)
- [e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts](e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/bash-curl-fanout.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/bash-curl-fanout.eval.ts)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/shared.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/shared.ts)
- [e2e/fixtures/agent-tools/agent/channels/action-narration.ts](e2e/fixtures/agent-tools/agent/channels/action-narration.ts)
- [e2e/fixtures/agent-tools/evals/channel-events/pre-tool-narration.eval.ts](e2e/fixtures/agent-tools/evals/channel-events/pre-tool-narration.eval.ts)
- [e2e/fixtures/fixture-tasks/agent/agent.ts](e2e/fixtures/fixture-tasks/agent/agent.ts)
- [e2e/fixtures/fixture-tasks/evals/README.md](e2e/fixtures/fixture-tasks/evals/README.md)
- [e2e/fixtures/fixture-tasks/evals/task.input.answer.accepted-complete.remote.eval.ts](e2e/fixtures/fixture-tasks/evals/task.input.answer.accepted-complete.remote.eval.ts)
- [package.json](package.json)
- [packages/eve/src/execution/multi-agent-callback-routing.scenario.test.ts](packages/eve/src/execution/multi-agent-callback-routing.scenario.test.ts)
- [packages/eve/src/execution/sandbox/bindings/eve-image.test.ts](packages/eve/src/execution/sandbox/bindings/eve-image.test.ts)
- [packages/eve/src/execution/sandbox/bindings/eve-image.ts](packages/eve/src/execution/sandbox/bindings/eve-image.ts)
- [packages/eve/src/execution/session-callback-request.test.ts](packages/eve/src/execution/session-callback-request.test.ts)
- [packages/eve/src/execution/session-callback-request.ts](packages/eve/src/execution/session-callback-request.ts)
- [packages/eve/src/execution/submit-activity.test.ts](packages/eve/src/execution/submit-activity.test.ts)
- [packages/eve/src/execution/submit-activity.ts](packages/eve/src/execution/submit-activity.ts)
- [packages/eve/src/harness/approval-delivery-coordinator.test.ts](packages/eve/src/harness/approval-delivery-coordinator.test.ts)
- [packages/eve/src/harness/approval-delivery-coordinator.ts](packages/eve/src/harness/approval-delivery-coordinator.ts)
- [packages/eve/src/harness/prompt-cache-accounting.test.ts](packages/eve/src/harness/prompt-cache-accounting.test.ts)
- [packages/eve/src/public/sandbox/docker-sandbox.ts](packages/eve/src/public/sandbox/docker-sandbox.ts)
- [packages/eve/src/public/sandbox/microsandbox-sandbox.ts](packages/eve/src/public/sandbox/microsandbox-sandbox.ts)

</details>



This page provides an in-depth technical guide to the `e2e/fixtures/` directory tree within the Eve codebase. It details each fixture agent's purpose, the agent capabilities under test (tools, HITL, sandbox, subagents, schedules, compaction, session limits, workflow stress, extensions), and explains the discovery and provisioning mechanisms used by the CI workflows for these fixtures.

---

## Purpose and Scope

Eve's end-to-end (E2E) test coverage is orchestrated around fixture packages located primarily in `e2e/fixtures/`. Each fixture is a standalone agent authored to exercise specific agent capabilities or subsystems. These fixtures are exercised through automated `eve eval` commands that run deterministic evaluation suites verifying the behavior end-to-end with real or mock models.

This page explains:

- What each fixture agent exercises in terms of domain features and technical surfaces.
- The mechanism for discovering fixtures and how the CI matrix runs them.
- Fixture provisioning details, including model matrix variations and world/environment targeting.
- Key implementation details, entry points, and the data flow relevant to fixture execution.

---

## Fixture Agents and What They Exercise

Individual fixture agents under `e2e/fixtures/` correspond to agent capabilities or complex scenarios. Some key fixtures include:

### 1. Agent-Tools

- Tests tool invocation and dispatching including built-in tools like bash, grep, web fetch, and API integration tools.
- Exercises tool approval (HITL) flows, tool interrupts, and tool replay scenarios.
- Example: `e2e/fixtures/agent-tools/` with evals testing narration, pre-tool calls, and tool success/failure cases.

### 2. Agent-Tools-HITL

- Focuses on the human-in-the-loop approval mechanisms for tools.
- Exercises oauth authorization flows, HITL cards, approval candidate lifecycle, and rejection scenarios.
- Contains tools that gate executable operations pending HITL approval.
- Example: `e2e/fixtures/agent-tools-hitl/agent/tools/authorized-gate.ts`

### 3. Agent-Tools-Sandbox

- Exercises the sandbox lifecycle and workspace management for durable sessions.
- Tests provisioning, bootstrap steps (e.g. CLI installation), template snapshots, and sandbox workspaces consistency across deployments.
- Includes network policy, workspace seeding, and backend switching between Docker and Vercel environments.
- The corresponding evals script deployment update and workspace persistence behaviors.
- Example: `e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts`

### 4. Agent-Prompt-Cache

- Covers prompt caching behavior in the harness, message normalization, and compaction correct accounting.
- Validates that repeated requests under similar prompts hit the cache and enforce session limits.
- Example: `e2e/fixtures/agent-prompt-cache/`

### 5. Agent-Self-Modification

- Demonstrates source generation and code repair capabilities via 'eve eval'.
- Exercises the ability of an agent to modify, repair, and deploy updated source code for itself and child agents.
- Tests regeneration of tool definitions, workflow injection, and skill corrections.
- Example: `e2e/fixtures/agent-self-modification/`

### 6. Fixture-Tasks

- Focuses on subagents and tasks including authorization, fanout, cancellation, remote subagent interaction, and authorization snapshotting.
- Implements complex task fan-out, batching strategies, and authorization-required HITL flows for tasks.
- Contains scripted mock model responders for test determinism.
- Example: `e2e/fixtures/fixture-tasks/agent/agent.ts`

### 7. Workflow Stress Fixture (Agent-Workflow-Stress)

- Used for testing high-volume session execution and durable workflow system stress under concurrency.
- Utilizes deterministic mock models for speed and consistency.

### Extension Fixtures

- Fixtures like `toolkit-extension` and `js-only-extension` exercise the extensions and self-modification subsystem.
- These ship no committed dist and require build steps in CI to produce distributable artifacts.

---

## Fixture Discovery and Provisioning

Fixture discovery is automated in the CI pipelines and in local runs using a dedicated discovery script.

### Discovery Mechanism

- The discovery script `.github/scripts/discover-e2e-fixtures.mjs` scans configured fixture roots (`e2e/fixtures` and `apps/fixtures`) for directories containing an `evals/` folder. Only such directories are considered fixtures.
- It reads each fixture's `package.json` to extract e2e-specific configurations, including which model matrix to run (`"default"` or `"full"`), optional models, additional models, and selected workflow worlds.
- The discovery process validates fixture configuration correctness and rejects unknown world names or invalid model matrix declarations.
- The result is two coverage matrices for CI:
  - `model_matrix`: Runs every fixture against one or multiple real models defined in `e2e/matrix.json`.
  - `world_matrix_<world>`: Runs fixtures for the designated workflow world (e.g. vercel, postgres), using deterministic mock models for infrastructure validation.

```mermaid
flowchart TD
  subgraph Disk
    A[FixtureRoots: e2e/fixtures, apps/fixtures]
    B[Disk Scan for evals/]
  end
  subgraph Discovery Script (.github/scripts/discover-e2e-fixtures.mjs)
    C[Load e2e/matrix.json]
    D[Parse package.json e2e config]
    E[Validate models, worlds, options]
    F[Output model_matrix & world_matrices]
  end
  A --> B --> D
  C --> E
  D --> E --> F
```

---

### Model & World Matrices

- The model definitions and worlds live in `e2e/matrix.json`.
- Fixtures with `"e2e": { "modelMatrix": "full" }` in `package.json` run each model in the registry.
- Fixtures set optional and additional models to fine-tune the coverage scope.
- Workflow worlds define independent infrastructure contexts (local workflow, vercel, postgres) utilizing mock models to isolate build, deploy, and streaming infrastructure tests with reproducibility.

```mermaid
classDiagram
  class Matrix {
    +models : Model[]
    +worlds : World[]
  }
  class FixtureConfig {
    -modelMatrix : "default" | "full"
    -additionalModels : Model[]
    -optionalModels : string[]
    -selectedWorlds : string[]
  }
  Matrix o-- Model
  Matrix o-- World
  FixtureConfig -- Matrix
```

---

### Relation to CI Workflows

- E2E tests run in two main GitHub Actions workflows:
  - `e2e-local.yml`: Runs the model suite on local durable workflow worlds, exercising fixtures with real AI provider models in parallel matrix jobs.
  - `e2e-vercel.yml`: Runs the world suite on Vercel deployments, exercising mock-model reproducible environments with repeatable infrastructure validation.

- The workflows rely on the discovered fixture matrix via outputs of the discovery job which feeds the matrix strategy for subsequent execution jobs.

---

## Fixture Execution and Eval Integration

### Fixture Harness Configuration

- Each fixture package imports from the private package `@eve-e2e/config` which provides harness config functions such as:

  - `e2eAgentConfig({mock?: boolean})` to configure the root agent with model resolution and overrides.
  - `e2eSubagentConfig({mock?: boolean})` to configure durable subagents consistently.
  - `e2eModel()` returns a configured AI model handle for tools or workflow operations.
  - `e2eJudgeModel()` for judge models used in eval configurations.

- When running under `EVE_E2E_MODEL=mock`, these APIs return deterministic mock models for fast and stable test execution.

### Eval Structure and Location

- Fixtures place their evaluation scripts under the `evals/` directory, near the agent source.
- Evaluations are authored via the public `defineEval` API from `eve/evals` providing a test harness with context-access, as seen in fixtures like:

  - `agent-tools-sandbox/evals/sandbox/redeploy.eval.ts` — tests sandbox workspace persistence across deployment updates by writing files, triggering redeploys, and asserting sandbox version rotations.

---

## Selected Fixture Examples and Their Key Implementations

### Agent-Tools-Sandbox

- Defines sandbox lifecycle with:

  - `bootstrap`: runs once per sandbox template, writing marker files and installing a custom Python CLI to prove bootstrap execution.
  - `onSession`: runs per-live-session to write session-scoped markers.
  - Configured in code with the `defineSandbox` API and uses the default or Vercel backends.

- Contains scripts that simulate concurrent fanout requests and barrier synchronization via an internal Python HTTP barrier server.

- Sample snippet:

```ts
export default defineSandbox({
  backend,
  revalidationKey: () => "agent-tools-sandbox-bootstrap-v3",
  async bootstrap({ use }) {
    const sandbox = await use();
    await sandbox.writeTextFile({
      path: SANDBOX_MARKER_PATH,
      content: SANDBOX_MARKER_TOKEN,
    });
    // Install custom CLI etc.
  },
  async onSession(session) {
    await session.writeTextFile({
      path: SANDBOX_SESSION_MARKER_PATH,
      content: SANDBOX_SESSION_MARKER_TOKEN,
    });
  },
});
```

### Fixture-Tasks Agent

- A complex scripted mock model responder (`respond` function) routes evaluation turns based on embedded scenario keywords to test task lifecycles, cancellations, HITL approvals, authorization snapshots, remote subagents, and concurrency races.

- It uses regex and internal helper functions to simulate real task state and events to verify durable workflows' handling of subagents and session state.

---

## Data Flow of Fixture Evals in CI

1. CI Discovery job runs `.github/scripts/discover-e2e-fixtures.mjs`.
2. Discovery outputs matrices describing fixtures, their directories, models, and worlds.
3. CI matrix jobs run per fixture per model/world, each checkout and build code, including any required extension builds.
4. For each fixture, the eval suite runs via `pnpm exec eve eval --strict` in the fixture directory.
5. Fixture evals instantiate the agent, configure the model (real or mock), and run scripted scenario tests.
6. Results output JUnit XML and trace artifacts consumed by the CI reporting and trace viewers.

```mermaid
sequenceDiagram
  participant CI as GitHub Actions CI
  participant Discover as discover-e2e-fixtures.mjs
  participant Fixture as e2e fixture Agent
  participant Eval as eve eval runner
  participant Model as AI Model (mock or real)
  participant Agent as Agent instance

  CI->>Discover: Run discovery script
  Discover->>CI: Output fixture matrix
  CI->>Fixture: Trigger fixture eval job
  Fixture->>Eval: Run eve eval with configuration
  Eval->>Agent: Instantiate agent with configuration
  Agent->>Model: Query AI model for responses
  Model-->>Agent: Return model responses
  Agent-->>Eval: Return evaluated outputs
  Eval-->>CI: Output results, traces, reports
```

---

## Summary Table of Fixture Features

| Fixture Name          | Exercises                                     | Notable Features                        |
|----------------------|----------------------------------------------|---------------------------------------|
| agent-tools          | Tool calls, approvals, HITL                    | Tool discarding, replay, hitl gating  |
| agent-tools-hitl     | Authorization hits, oauth flows                | OAuth cancel/non-blocking HITL         |
| agent-tools-sandbox  | Sandbox lifecycle, workspace provisioning      | Bootstrap, per-session files, CLI install, fanout tests |
| agent-prompt-cache   | Prompt caching, compaction behavior             | Cache hits, message history normalization |
| agent-self-modification | Source code generation and repair              | Self-editing via eval, regeneration   |
| fixture-tasks        | Subagent/task lifecycle, cancellation, fanout  | Authorization snapshotting, remote HITL, concurrency races |
| agent-workflow-stress| Durable workflow stress and concurrency        | High volume concurrent durable sessions |
| toolkit-extension    | Mounted agent extension evaluation              | Extension contract compliance          |
| js-only-extension    | JavaScript-only extension fixture                | Extension authoring APIs               |

---

## Key Classes, Functions, and Files

| Concept                     | Implementation Reference                                   |
|-----------------------------|------------------------------------------------------------|
| Fixture discovery script    | `.github/scripts/discover-e2e-fixtures.mjs:1-134`          |
| Agent tools sandbox sandbox | `e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts:1-161` |
| Task fixture mock responder | `e2e/fixtures/fixture-tasks/agent/agent.ts:1-196`        |
| Redeploy sandbox eval       | `e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts:1-140` |
| E2E fixture CI workflow matrix usage | `.github/workflows/e2e-local.yml:3-170`, `.github/workflows/e2e-vercel.yml:3-162` |
| E2E fixture config helpers  | `e2e/README.md:21-137`                                     |

---

## Diagrams Bridging Conceptual and Code Entity Space

### Diagram 1: From E2E Concept to Discovery Script and Fixture Directory

```mermaid
flowchart TD
  NL["Natural Language: E2E Fixtures"]
  NL --> FS["Filesystem: e2e/fixtures/*"]
  FS --> PJSON["package.json (with e2e config)"]
  NL --> DS["Discovery Script: discover-e2e-fixtures.mjs"]
  DS --> FDX["Fixture Matrix Output (model_matrix, world_matrix)"]
  FDX --> CI["GitHub Actions e2e-local.yml / e2e-vercel.yml"]
  CI --> RUN["Run: pnpm exec eve eval --strict"]
```

---

### Diagram 2: Fixture Eval Execution Flow

```mermaid
sequenceDiagram
  participant EvalCmd as `eve eval`
  participant AgentCode as Fixture Agent Source
  participant Harness as Eval Harness / @eve-e2e/config
  participant Model as AI Model Resolver
  participant Backend as Sandbox / Infrastructure
  participant Runner as CI Runner

  Runner->>EvalCmd: spawn in fixture dir
  EvalCmd->>AgentCode: Load agent definition (defineAgent)
  AgentCode->>Harness: Get model config (e2eAgentConfig)
  EvalCmd->>Model: Resolve real or mock model
  EvalCmd->>Backend: Setup sandbox, runtime environment
  EvalCmd->>AgentCode: Execute eval steps / scripts
  EvalCmd-->>Runner: Report test result, trace files
```

---

## Closing Notes

The `e2e/fixtures/` directory represents the canonical source of durable, deterministic integration test agents that validate Eve's broad agent capabilities against live or mock models and real-world backend infrastructure. Understanding this catalog and the supporting discovery and provisioning mechanisms is critical for adding or debugging E2E coverage.

---

## Sources

- `.github/scripts/discover-e2e-fixtures.mjs:1-134`  
- `e2e/README.md:1-159`  
- `.github/workflows/e2e-local.yml:1-170`  
- `.github/workflows/e2e-vercel.yml:1-162`  
- `e2e/fixtures/agent-tools-sandbox/agent/sandbox/sandbox.ts:1-161`  
- `e2e/fixtures/fixture-tasks/agent/agent.ts:1-196`  
- `e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts:1-140`

---

# Page: Authoring Benchmarks

# Authoring Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/benchmarks/README.md](apps/benchmarks/README.md)
- [apps/benchmarks/evals/author-000-imessage/CASE.ts](apps/benchmarks/evals/author-000-imessage/CASE.ts)
- [apps/benchmarks/evals/author-000-imessage/EVAL.ts](apps/benchmarks/evals/author-000-imessage/EVAL.ts)
- [apps/benchmarks/evals/author-001-weather-tool/EVAL.ts](apps/benchmarks/evals/author-001-weather-tool/EVAL.ts)
- [apps/benchmarks/evals/author-002-new-project/CASE.ts](apps/benchmarks/evals/author-002-new-project/CASE.ts)
- [apps/benchmarks/evals/author-002-new-project/EVAL.ts](apps/benchmarks/evals/author-002-new-project/EVAL.ts)
- [apps/benchmarks/lib/authoring-case.ts](apps/benchmarks/lib/authoring-case.ts)
- [apps/benchmarks/lib/benchmark-config.test.mjs](apps/benchmarks/lib/benchmark-config.test.mjs)
- [apps/benchmarks/lib/benchmark-config.ts](apps/benchmarks/lib/benchmark-config.ts)
- [apps/benchmarks/lib/experiment.ts](apps/benchmarks/lib/experiment.ts)
- [apps/benchmarks/lib/grader.ts](apps/benchmarks/lib/grader.ts)
- [apps/benchmarks/lib/load-authoring-case.test.mjs](apps/benchmarks/lib/load-authoring-case.test.mjs)
- [apps/benchmarks/package.json](apps/benchmarks/package.json)
- [apps/benchmarks/publish.mjs](apps/benchmarks/publish.mjs)
- [apps/benchmarks/run.mjs](apps/benchmarks/run.mjs)
- [apps/benchmarks/scripts/cost.mjs](apps/benchmarks/scripts/cost.mjs)
- [apps/benchmarks/scripts/export-results.mjs](apps/benchmarks/scripts/export-results.mjs)
- [apps/benchmarks/scripts/export-results.test.mjs](apps/benchmarks/scripts/export-results.test.mjs)
- [apps/docs/app/[lang]/benchmarks/opengraph-image.tsx](apps/docs/app/[lang]/benchmarks/opengraph-image.tsx)
- [apps/docs/app/[lang]/benchmarks/page.tsx](apps/docs/app/[lang]/benchmarks/page.tsx)
- [apps/docs/app/[lang]/benchmarks/results-table.tsx](apps/docs/app/[lang]/benchmarks/results-table.tsx)
- [apps/docs/app/[lang]/benchmarks/twitter-image.tsx](apps/docs/app/[lang]/benchmarks/twitter-image.tsx)
- [apps/docs/app/[lang]/resources/page.tsx](apps/docs/app/[lang]/resources/page.tsx)
- [apps/docs/app/sitemap.ts](apps/docs/app/sitemap.ts)
- [apps/docs/geistdocs.tsx](apps/docs/geistdocs.tsx)
- [apps/docs/lib/evals/benchmark-results.json](apps/docs/lib/evals/benchmark-results.json)
- [apps/docs/lib/evals/results.ts](apps/docs/lib/evals/results.ts)
- [apps/docs/lib/geistdocs/canonical.test.ts](apps/docs/lib/geistdocs/canonical.test.ts)
- [apps/docs/lib/geistdocs/canonical.ts](apps/docs/lib/geistdocs/canonical.ts)
- [apps/docs/lib/geistdocs/redirects.test.ts](apps/docs/lib/geistdocs/redirects.test.ts)
- [apps/docs/lib/geistdocs/redirects.ts](apps/docs/lib/geistdocs/redirects.ts)
- [apps/docs/lib/geistdocs/sitemap.test.ts](apps/docs/lib/geistdocs/sitemap.test.ts)
- [apps/docs/lib/geistdocs/sitemap.ts](apps/docs/lib/geistdocs/sitemap.ts)
- [apps/docs/scripts/validate-memory-registry.ts](apps/docs/scripts/validate-memory-registry.ts)
- [docs/concepts/default-harness.md](docs/concepts/default-harness.md)
- [docs/meta.json](docs/meta.json)
- [scripts/check-docs.mjs](scripts/check-docs.mjs)

</details>



The `apps/benchmarks` suite encompasses the infrastructure and tooling around benchmarking Eve agents on predefined authoring evaluation cases. This page details the benchmark configuration, experiment orchestration, authoring test cases, cost accounting, result export and publishing workflows, and how benchmark results integrate into the documentation site.

---

## 1. Purpose and Scope

This page focuses on the *authoring benchmarks* subsystem in the Eve codebase, covering:

- Definition of benchmark models and treatments via config
- Structuring and authoring evaluation cases for authoring scenarios
- Running experiments combining models, treatments, and cases
- Cost, token usage, and invocation accounting for benchmarking
- Exporting benchmark results to JSON for publishing
- The flow of benchmark data surfacing in the documentation UI at `/benchmarks`

This is a LEAF page with no child pages, providing detailed technical understanding for devs and maintainers of the benchmarking infrastructure.

---

## 2. Benchmark Configuration

### 2.1 Model and Treatment Definitions

Benchmark models and treatments define the experimental matrix. Models correspond to AI LLM variants and associated harnesses used in benchmarking.

Core config data resides in the file:

- `apps/benchmarks/lib/benchmark-config.ts`

Key exports:

```ts
export const authoringTreatments = ["baseline", "guided"] as const;

export type AuthoringTreatment = (typeof authoringTreatments)[number];

export type AuthoringBenchmarkModel = {
  readonly id: string; // e.g. "kimi-k3"
  readonly model: string; // LLM identifier, e.g. "moonshotai/kimi-k3"
  readonly displayName: string; // Friendly name e.g. "Kimi K3"
  readonly harness: "OpenCode" | "Claude Code" | "Codex"; // Harness type
  readonly support: "supported" | "candidate" | "superseded"; // Publication status
};
```

The config file maintains a full array of `benchmarkModels` with detailed metadata and support status (lines 7-100). Only supported models are published publicly, filtered as `publishedBenchmarkModels`.

A helper `publishedExperimentId` builds unique experiment identifiers combining the model id, harness id (mapped by `harnessId`), and treatment, formatted like:

```
<modelId>-<harnessId>--<treatment>
```

Example:

```ts
publishedExperimentId({ id: "kimi-k3", harness: "OpenCode", ... }, "baseline")
// yields "kimi-k3-opencode--baseline"
```

This enables systematic experiment naming conventions for benchmarking.

### 2.2 Published Benchmark Cases

The suite defines a canonical list of authoring benchmark case IDs representing distinct authoring challenges, e.g., `"author-001-weather-tool"`, `"author-006-custom-channel"`, etc.

These are enumerated in `publishedBenchmark.caseIds` (lines 107-115).

The published benchmark runs 3 iterations per cell (`publishedBenchmark.runs = 3`).

---

## 3. Authoring Benchmarks: Cases and Experiments

### 3.1 Authoring Cases

Authoring cases are individual benchmark scenarios representative of key authoring workflows to test agent performance.

They live under:

```
apps/benchmarks/evals/
```

Each case exports a TypeScript file (`EVAL.ts`) defining the test logic for that scenario. Example cases include:

- Weather tool integration
- New project scaffolding
- OpenAPI connection setup
- Packaged skill usage
- Conditional approval flow
- Custom channel authoring
- Digest schedule authoring

The cases describe input prompts, evaluate outputs, and provide test assertions using Eve's `defineEval` framework. They are executed across models and treatment variants.

### 3.2 Experiments

An *experiment* in benchmarks pairs a model variant, harness type, and treatment (baseline or guided).

The full experiment matrix combines each published model with each authoring treatment. Each experiment runs all defined benchmark cases multiple times.

Experiment metadata includes:

- Model ID and display name
- Harness type
- Treatment label
- Unique Experiment ID

---

## 4. Cost Accounting and Metrics

The benchmarks system comprehensively tracks and aggregates cost and usage metrics per run including:

- Tokens consumed (input, output, reasoning)
- Tool invocation counts
- Estimated billing costs based on model pricing

These calculations use utilities in:

- `apps/benchmarks/scripts/cost.mjs`

And functions referenced by:

- `apps/benchmarks/scripts/export-results.mjs`

Each run produces a transcript JSONL log with raw assistant messages, tool usage records, and token usage stats. Summaries aggregate means across multiple runs to produce stable benchmark metrics.

---

## 5. Result Export and Publishing

### 5.1 Export Script

The script `apps/benchmarks/scripts/export-results.mjs` is the core utility to collate raw benchmark run data into a structured JSON results file for publication.

**Workflow:**

- Scan the benchmark experiment runs under the `results` directory.
- Determine "stale", "missing", and "current" benchmarks by comparing existing runs against the expected experiment-case matrix.
- Calculate mean values for cost, tokens, and usage counts per experiment-case cell.
- Retain superseded or archived experiments separately.
- Export a comprehensive JSON blob into the docs app path:

```
apps/docs/lib/evals/benchmark-results.json
```

This file is consumed by the docs site to power the `/benchmarks` results page UI.

The export script takes CLI args:

- `--revision <git-sha>` (required): Git commit SHA of Eve version benchmarked
- `--models <comma-separated model ids>` (optional): restrict output to specific models
- `--output <path>` (optional): override output file location

Usage snippet:

```bash
node scripts/export-results.mjs --revision 0123456789abcdef0123456789abcdef01234567
```

### 5.2 Result Data Structure

The exported JSON includes:

- Suite metadata: Eve revision, case fingerprint, run counts
- Experiments array: each experiment with id, groupId, model, treatment, etc.
- Results array: each result cell with caseId, experimentId, pass/fail status, average duration, cost, token consumption, tool usage summary
- Optional previously measured superseded experiment results to retain historical data

Sample extracted keys from the exports:

```json
{
  "schemaVersion": 1,
  "generatedAt": "2026-09-02T14:38:34.637Z",
  "suite": {
    "eveRevision": "...",
    "caseFingerprint": "...",
    "caseCount": 7,
    "runsPerCell": 3
  },
  "experiments": [
    {
      "id": "kimi-k3-opencode--baseline",
      "groupId": "kimi-k3-opencode",
      "model": "moonshotai/kimi-k3",
      "modelDisplayName": "Kimi K3",
      "harness": "OpenCode",
      "treatment": "baseline"
    },
    ...
  ],
  "results": [
    {
      "experimentId": "kimi-k3-opencode--baseline",
      "caseId": "author-001-weather-tool",
      "status": "current",
      "passedRuns": 3,
      "validRuns": 3,
      "meanDurationMs": 124258,
      "meanEstimatedListCostUsd": 0.1475,
      "meanTokenConsumption": 31831,
      "meanToolInvocationCount": 25
    },
    ...
  ]
}
```

---

## 6. Data Flow Mermaid Diagram: Benchmark Config to Published Results

```mermaid
flowchart TD
  A["Benchmark Config (lib/benchmark-config.ts)"] --> B["Define Models & Treatments"]
  B --> C["Form Experiments Matrix"]

  D["Authoring Cases (evals/*/EVAL.ts)"] --> E["Define Eval Test Logic"]

  C & E --> F["Run Benchmarks (experiments x cases)"]
  F --> G["Collect Raw Results & Transcripts"]

  G --> H["Cost & Usage Accounting (scripts/cost.mjs)"]
  H --> I["Export Results (scripts/export-results.mjs)"]

  I --> J["Exported JSON (apps/docs/lib/evals/benchmark-results.json)"]
  J --> K["Docs Site /benchmarks UI (apps/docs/app/[lang]/benchmarks/)"]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style J fill:#9f9,stroke:#333,stroke-width:1px
```

**Explanation:**

- `benchmark-config.ts` defines all models and experiment configurations.
- Authoring cases define evaluation logic for authoring scenarios.
- Experiments run all cases across model-treatment combos.
- Raw results get processed for cost/tokens usage.
- `export-results.mjs` generates the published JSON.
- Docs UI ingests this JSON to visualize benchmark matrix and results.

Sources:  
`apps/benchmarks/lib/benchmark-config.ts:1-162`  
`apps/benchmarks/scripts/export-results.mjs:1-191`  

---

## 7. Benchmark Result Integration on Docs Site

The exported `benchmark-results.json` is published into the docs app at:

```
apps/docs/lib/evals/benchmark-results.json
```

This JSON powers the React-based results table component at the route:

```
/benchmarks
apps/docs/app/[lang]/benchmarks/page.tsx
```

The sitemap setup includes a canonical route for benchmarks:

```ts
// apps/docs/app/sitemap.ts
{
  pathname: canonicalRoutes.benchmarks, // /benchmarks
}
```

The published JSON includes model display names, experiment IDs, benchmarks cases IDs, and pass/fail plus performance metrics that the UI renders into sortable/filterable tables.

### 7.1 Redirect Legacy Routes

A compatibility redirect is also defined in docs redirects to redirect the old `/evals` route to `/benchmarks`:

```ts
// apps/docs/lib/geistdocs/redirects.ts
export const compatibilityRedirects = [
  { source: "/evals", destination: "/benchmarks", permanent: true },
  ...
]
```

This ensures backward compatibility for links.

Sources:  
`apps/docs/lib/evals/benchmark-results.json`  
`apps/docs/app/sitemap.ts:40-50`  
`apps/docs/lib/geistdocs/redirects.ts:105-160`  

---

## 8. Authoring Benchmarks: Summary of Key Files

| File Path                             | Purpose                                           |
|-------------------------------------|--------------------------------------------------|
| `apps/benchmarks/lib/benchmark-config.ts` | Defines benchmark models, treatments, experiment IDs. |
| `apps/benchmarks/evals/*/EVAL.ts`  | Source for authoring benchmark test cases.       |
| `apps/benchmarks/scripts/cost.mjs` | Utilities to extract cost, token usage, invocation counts. |
| `apps/benchmarks/scripts/export-results.mjs` | Scripts to consolidate and export results JSON. |
| `apps/docs/lib/evals/benchmark-results.json` | Published benchmark results JSON file.            |
| `apps/docs/app/[lang]/benchmarks/page.tsx` | React page rendering benchmark UI from results JSON. |
| `apps/docs/lib/geistdocs/redirects.ts`  | Redirect old routes like `/evals` to `/benchmarks`. |

---

## 9. Bridging Natural Language to Code Entity Space

### 9.1 Benchmark Models to Code Entities

```mermaid
graph LR
  A["Natural Language: Benchmark Model"] -- maps to --> B["Code: AuthoringBenchmarkModel (lib/benchmark-config.ts)"]
  B --> C["id, model, displayName, harness"]
  C --> D["Used in experiment IDs (publishedExperimentId)"]
```

### 9.2 Authoring Cases to Eval Files and Experiments

```mermaid
graph TD
  NatLang("Natural Language: Authoring Benchmark Case") --> Eval("Code: apps/benchmarks/evals/<case>/EVAL.ts")
  Eval --> "Test logic with defineEval API"

  ModelTreatment("Natural Language: Model + Treatment") --> ExpId("Code: Experiment ID (e.g. kimi-k3-opencode--baseline)")
  ExpId --> Run("Run benchmark with experiments x cases")

  Run --> Export("Export to JSON: exported by scripts/export-results.mjs")
```

Sources:  
`apps/benchmarks/lib/benchmark-config.ts`  
`apps/benchmarks/evals/author-002-new-project/EVAL.ts` (implied)  
`apps/benchmarks/scripts/export-results.mjs`  

---

## 10. Summary

The `apps/benchmarks` workspace is a critical infrastructure component that enables rigorous, standardized performance evaluation of Eve models and their authoring capabilities. It organizes model variants and treatments in a formal experiment matrix, runs them against curated authoring cases, records cost and usage metrics, exports a canonical results artifact, and surfaces these results in the Eve documentation site to demonstrate agent capability, progress, and regressions in a transparent manner.

By integrating with the docs site's routing and sitemap configuration, and leveraging controlled redirects, this suite ensures discoverability and user access to up-to-date benchmark insights.


---

## References and Sources

- `apps/benchmarks/lib/benchmark-config.ts:1-162`  
- `apps/benchmarks/scripts/export-results.mjs:1-191`  
- `apps/docs/lib/evals/benchmark-results.json:1-211`  
- `apps/docs/app/sitemap.ts:36-56`  
- `apps/docs/lib/geistdocs/redirects.ts:105-160`  
- `apps/benchmarks/evals/author-002-new-project/EVAL.ts` (implied file for test cases)

---

# Page: Documentation Site (apps/docs)

# Documentation Site (apps/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/.gitignore](apps/docs/.gitignore)
- [apps/docs/AGENTS.md](apps/docs/AGENTS.md)
- [apps/docs/app/(nights)/layout.tsx](apps/docs/app/(nights)/layout.tsx)
- [apps/docs/app/(nights)/nights/nights-galaxy.tsx](apps/docs/app/(nights)/nights/nights-galaxy.tsx)
- [apps/docs/app/(nights)/nights/rasterize-svg-to-texture.ts](apps/docs/app/(nights)/nights/rasterize-svg-to-texture.ts)
- [apps/docs/app/(nights)/nights/rgb-logo.ts](apps/docs/app/(nights)/nights/rgb-logo.ts)
- [apps/docs/app/[lang]/(home)/page.tsx](apps/docs/app/[lang]/(home)/page.tsx)
- [apps/docs/app/[lang]/benchmarks/opengraph-image.tsx](apps/docs/app/[lang]/benchmarks/opengraph-image.tsx)
- [apps/docs/app/[lang]/benchmarks/page.tsx](apps/docs/app/[lang]/benchmarks/page.tsx)
- [apps/docs/app/[lang]/benchmarks/results-table.tsx](apps/docs/app/[lang]/benchmarks/results-table.tsx)
- [apps/docs/app/[lang]/benchmarks/twitter-image.tsx](apps/docs/app/[lang]/benchmarks/twitter-image.tsx)
- [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx](apps/docs/app/[lang]/docs/[[...slug]]/page.tsx)
- [apps/docs/app/[lang]/layout.tsx](apps/docs/app/[lang]/layout.tsx)
- [apps/docs/app/[lang]/resources/page.tsx](apps/docs/app/[lang]/resources/page.tsx)
- [apps/docs/app/[lang]/templates/[slug]/opengraph-image.tsx](apps/docs/app/[lang]/templates/[slug]/opengraph-image.tsx)
- [apps/docs/app/[lang]/templates/[slug]/twitter-image.tsx](apps/docs/app/[lang]/templates/[slug]/twitter-image.tsx)
- [apps/docs/app/robots.ts](apps/docs/app/robots.ts)
- [apps/docs/app/sitemap.ts](apps/docs/app/sitemap.ts)
- [apps/docs/app/styles/geistdocs.css](apps/docs/app/styles/geistdocs.css)
- [apps/docs/components/geistdocs/docs-layout.tsx](apps/docs/components/geistdocs/docs-layout.tsx)
- [apps/docs/components/geistdocs/edit-on-github.tsx](apps/docs/components/geistdocs/edit-on-github.tsx)
- [apps/docs/geistdocs.tsx](apps/docs/geistdocs.tsx)
- [apps/docs/lib/geistdocs/canonical.test.ts](apps/docs/lib/geistdocs/canonical.test.ts)
- [apps/docs/lib/geistdocs/canonical.ts](apps/docs/lib/geistdocs/canonical.ts)
- [apps/docs/lib/geistdocs/og.ts](apps/docs/lib/geistdocs/og.ts)
- [apps/docs/lib/geistdocs/page-title.test.ts](apps/docs/lib/geistdocs/page-title.test.ts)
- [apps/docs/lib/geistdocs/page-title.ts](apps/docs/lib/geistdocs/page-title.ts)
- [apps/docs/lib/geistdocs/redirects.test.ts](apps/docs/lib/geistdocs/redirects.test.ts)
- [apps/docs/lib/geistdocs/redirects.ts](apps/docs/lib/geistdocs/redirects.ts)
- [apps/docs/lib/geistdocs/sitemap.test.ts](apps/docs/lib/geistdocs/sitemap.test.ts)
- [apps/docs/lib/geistdocs/sitemap.ts](apps/docs/lib/geistdocs/sitemap.ts)
- [apps/docs/lib/templates/og-image.tsx](apps/docs/lib/templates/og-image.tsx)
- [apps/docs/public/eve-nights-og.png](apps/docs/public/eve-nights-og.png)
- [apps/docs/scripts/validate-memory-registry.ts](apps/docs/scripts/validate-memory-registry.ts)
- [apps/docs/vitest.config.ts](apps/docs/vitest.config.ts)
- [docs/concepts/default-harness.md](docs/concepts/default-harness.md)
- [docs/meta.json](docs/meta.json)
- [docs/responsible-use.md](docs/responsible-use.md)
- [scripts/check-docs.mjs](scripts/check-docs.mjs)

</details>



The `apps/docs` directory hosts the official documentation website for the Eve framework. It is a Next.js 15 (App Router) application built with a focus on performance, internationalization, and AI optimization. The site features a modular, component-driven architecture powered by the `GeistDocs` component system and the Markdown engine `Fumadocs`, serving rich technical content including guides, API references, integrations, templates, and AI-powered interaction.

---

## System Architecture Overview

The docs site uses Next.js with a customized enhanced framework named `GeistDocs`, which provides a consistent design language, layout components, and tooling optimized for documentation needs. Internationalization (i18n) is implemented through a `[lang]` dynamic route segment, enabling localized content under different language prefixes [apps/docs/app/[lang]/layout.tsx:1-53]().

Central configuration and content source setup is handled with the `geistdocsSource` abstraction, which integrates `Fumadocs` for MDX rendering and handles site routing, frontmatter schemas, and page metadata [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:13-65]().

### Natural Language to Code Mapping

This diagram highlights how key user-facing documentation features relate to code files and configuration entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Documentation Home & Concepts"]
        B["Technical Guides & API Reference"]
        C["Integrations Gallery"]
        D["Templates Gallery"]
        E["AI-Powered Search & Chat"]
        F["Sitemap, Robots & Redirects"]
    end

    subgraph "Code Entity Space"
        A1["apps/docs/app/[lang]/(home)/page.tsx"]
        B1["apps/docs/app/[lang]/docs/[[...slug]]/page.tsx"]
        C1["apps/docs/lib/integrations/data.ts"]
        D1["apps/docs/lib/templates/manifest.ts"]
        E1["apps/docs/geistdocs.tsx"]
        F1["apps/docs/app/sitemap.ts"]
        F2["apps/docs/lib/geistdocs/redirects.ts"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
    F --- F2
```

Sources:  
[apps/docs/app/[lang]/(home)/page.tsx:1-8](),  
[apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66](),  
[apps/docs/lib/integrations/data.ts](),  
[apps/docs/lib/templates/manifest.ts](),  
[apps/docs/geistdocs.tsx:1-84](),  
[apps/docs/app/sitemap.ts:1-56](),  
[apps/docs/lib/geistdocs/redirects.ts:1-154]()

---

## Key Components & Configuration

The site is configured primarily via the `apps/docs/geistdocs.tsx` file, which defines the framework identity, navigation links, LLM instructions, AI assistant prompt, and critical integration points like the AI-powered helper agent endpoint [apps/docs/geistdocs.tsx:8-84]().

GeistDocs provides the UI components, such as navigation bars, footers, and mobile-specific controls, while styles are managed with global CSS found in `apps/docs/app/styles/geistdocs.css` to ensure consistent theming and responsive design across devices.

| Feature                | Implementation Details                                   |
|------------------------|----------------------------------------------------------|
| **Framework**          | Next.js 15 App Router with React Server Components      |
| **Content Engine**     | `Fumadocs` via `geistdocsSource` abstraction            |
| **Styling / UI**       | `@vercel/geistdocs` shared components and CSS           |
| **Routing**            | `[lang]` dynamic param for i18n, supporting localized docs |
| **AI-Powered Search** | Enabled by `eveAgent` at `https://help-ash.vercel.sh` with prompt instructions |
| **Redirects / SEO**    | Managed by `apps/docs/lib/geistdocs/redirects.ts` and sitemap generation |

---

## Site Structure & Routing

The docs site uses Next.js dynamic routing that organizes content under language-specific prefixes (`/[lang]`), allowing multiple locales. The `[lang]` segment wraps all pages and layout components [apps/docs/app/[lang]/layout.tsx:33-53](). 

Content pages are generated from Markdown (`.md`, `.mdx`) files using `createDocsPage` from `@vercel/geistdocs/pages/docs`, which handles content hydration, metadata (titles, OpenGraph, Twitter cards), and MDX component injection [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66]().

Redirect logic is extensively configured to maintain backward compatibility, preserve markdown extension negotiation, and route legacy or alias paths to canonical destinations [apps/docs/lib/geistdocs/redirects.ts:3-154](). Sitemap generation aggregates all pages and integrations for search engine indexing [apps/docs/app/sitemap.ts:1-56]().

For full details on routing, localized page routing, changelog and agent routes, and other integrations with Fumadocs or GeistDocs source configs, see the child page **[Docs Site Structure & Routing](#7.1)**.

---

## Integrations Gallery

The integrations gallery consumes data from the canonical `@eve/catalog` package, ensuring integration definitions are authoritative and build-time validated. These are presented with rich UI overlays and connection setup workflows powered by code generation helpers for configuring integration connections [apps/docs/next.config.ts:20-30](), [apps/docs/lib/integrations/data.ts]().

The gallery includes discovery and details pages with tabs for documentation, setup steps, and interaction testing. Validation scripts are included in the repo to keep registry JSON schemas in sync.

For an in-depth look at integration authoring, gallery mechanics, and connection overlay UI, see **[Integrations Gallery & Catalog](#7.2)**.

---

## Templates Gallery & Registry Assets

Complementing integrations, the templates gallery showcases starter project templates located under `apps/templates`. A manifest and pipeline compose and synchronize these templates for feature completeness and up-to-date detail pages [apps/docs/lib/templates/manifest.ts](), [apps/docs/app/[lang]/templates/[slug]/page.tsx]().

Templates detail pages include automated OpenGraph social card generation and integration with the AI-powered registry channel components hosted under `apps/docs/registry`.

See **[Templates Gallery & Registry Assets](#7.3)** for a detailed discussion on template pipeline processes, manifest handling, and registry channel component usage.

---

## AI-Powered Search & Chat

The documentation site is uniquely optimized for AI consumption and interaction. The `apps/docs/geistdocs.tsx` defines an in-site AI assistant prompt and instructions, guiding LLMs on how to use task-oriented documentation indexes (e.g., `/llms.txt`) and how to query individual MDX content for focused context [apps/docs/geistdocs.tsx:63-78]().

This AI assistant is accessible through the `eveAgent` endpoint and integrated into the search UI, providing semantic search capabilities enhanced with domain knowledge specific to Eve agents and their constructs.

The AI interaction capability is a core part of the site's mission to assist developers efficiently in building lasting AI agents.

---

## Summary Diagram of Request Flow

```mermaid
sequenceDiagram
    participant User as "User or AI LLM"
    participant Proxy as "Site Proxy (proxy.ts)"
    participant Router as "Next.js Router ([lang])"
    participant Source as "geistdocsSource / Fumadocs"
    participant Renderer as "MDX Content Renderer"

    User->>Proxy: Request /docs/getting-started
    Proxy->>Router: Rewrite to /[lang]/docs/getting-started
    Router->>Source: Query page data by slug
    Source->>Renderer: Load Markdown + Frontmatter
    Renderer-->>Source: Rendered HTML + Metadata
    Source-->>Router: Page result and metadata
    Router-->>User: Serve static HTML with GeistDocs components
```

Sources: [apps/docs/proxy.ts](), [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66](), [apps/docs/lib/geistdocs/config.tsx]()

---

## Child Pages for Further Detail

- **[Docs Site Structure & Routing](#7.1)**  
  Covers the full internationalized routing scheme, canonical slugs, changelog and agent routes, OpenGraph image generation, sitemap and robots.txt, and integration with the Fumadocs and GeistDocs content source.

- **[Integrations Gallery & Catalog](#7.2)**  
  Details the @eve/catalog integration data, registry validation tooling, gallery UI, connection setup flows, and interactive tabs for integrations.

- **[Templates Gallery & Registry Assets](#7.3)**  
  Explains the starter template repository, manifest and sync pipeline, template detail pages with social cards, and registry-enabled web chat channel components.

---

This page serves as a high-level introduction to the architecture and components of the Eve documentation site. For deep technical details, please refer to the linked child pages above.

---

Sources:  
[apps/docs/geistdocs.tsx:1-84](),  
[apps/docs/app/[lang]/layout.tsx:1-53](),  
[apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66](),  
[apps/docs/lib/geistdocs/redirects.ts:1-154](),  
[apps/docs/app/sitemap.ts:1-56]()

---

# Page: Docs Site Structure & Routing

# Docs Site Structure & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/.gitignore](apps/docs/.gitignore)
- [apps/docs/app/(nights)/eves/page.tsx](apps/docs/app/(nights)/eves/page.tsx)
- [apps/docs/app/[lang]/(home)/page.tsx](apps/docs/app/[lang]/(home)/page.tsx)
- [apps/docs/app/[lang]/agents.md/route.ts](apps/docs/app/[lang]/agents.md/route.ts)
- [apps/docs/app/[lang]/benchmarks/opengraph-image.tsx](apps/docs/app/[lang]/benchmarks/opengraph-image.tsx)
- [apps/docs/app/[lang]/benchmarks/page.tsx](apps/docs/app/[lang]/benchmarks/page.tsx)
- [apps/docs/app/[lang]/benchmarks/results-table.tsx](apps/docs/app/[lang]/benchmarks/results-table.tsx)
- [apps/docs/app/[lang]/benchmarks/twitter-image.tsx](apps/docs/app/[lang]/benchmarks/twitter-image.tsx)
- [apps/docs/app/[lang]/changelog-pages.mdx/[page]/route.ts](apps/docs/app/[lang]/changelog-pages.mdx/[page]/route.ts)
- [apps/docs/app/[lang]/changelog.md/route.ts](apps/docs/app/[lang]/changelog.md/route.ts)
- [apps/docs/app/[lang]/changelog/data/[page]/route.ts](apps/docs/app/[lang]/changelog/data/[page]/route.ts)
- [apps/docs/app/[lang]/changelog/page.tsx](apps/docs/app/[lang]/changelog/page.tsx)
- [apps/docs/app/[lang]/changelog/page/[page]/page.tsx](apps/docs/app/[lang]/changelog/page/[page]/page.tsx)
- [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx](apps/docs/app/[lang]/docs/[[...slug]]/page.tsx)
- [apps/docs/app/[lang]/layout.tsx](apps/docs/app/[lang]/layout.tsx)
- [apps/docs/app/[lang]/llms-full.txt/route.ts](apps/docs/app/[lang]/llms-full.txt/route.ts)
- [apps/docs/app/[lang]/llms.mdx/[[...slug]]/route.ts](apps/docs/app/[lang]/llms.mdx/[[...slug]]/route.ts)
- [apps/docs/app/[lang]/llms.txt/route.ts](apps/docs/app/[lang]/llms.txt/route.ts)
- [apps/docs/app/[lang]/resources/page.tsx](apps/docs/app/[lang]/resources/page.tsx)
- [apps/docs/app/[lang]/sitemap.md/route.ts](apps/docs/app/[lang]/sitemap.md/route.ts)
- [apps/docs/app/[lang]/templates/[slug]/opengraph-image.tsx](apps/docs/app/[lang]/templates/[slug]/opengraph-image.tsx)
- [apps/docs/app/[lang]/templates/[slug]/twitter-image.tsx](apps/docs/app/[lang]/templates/[slug]/twitter-image.tsx)
- [apps/docs/app/robots.ts](apps/docs/app/robots.ts)
- [apps/docs/app/sitemap.ts](apps/docs/app/sitemap.ts)
- [apps/docs/components/geistdocs/docs-layout.tsx](apps/docs/components/geistdocs/docs-layout.tsx)
- [apps/docs/components/geistdocs/edit-on-github.tsx](apps/docs/components/geistdocs/edit-on-github.tsx)
- [apps/docs/geistdocs.tsx](apps/docs/geistdocs.tsx)
- [apps/docs/lib/analytics/events.test.ts](apps/docs/lib/analytics/events.test.ts)
- [apps/docs/lib/geistdocs/agents-transform.test.ts](apps/docs/lib/geistdocs/agents-transform.test.ts)
- [apps/docs/lib/geistdocs/agents-transform.ts](apps/docs/lib/geistdocs/agents-transform.ts)
- [apps/docs/lib/geistdocs/canonical.test.ts](apps/docs/lib/geistdocs/canonical.test.ts)
- [apps/docs/lib/geistdocs/canonical.ts](apps/docs/lib/geistdocs/canonical.ts)
- [apps/docs/lib/geistdocs/changelog-source.ts](apps/docs/lib/geistdocs/changelog-source.ts)
- [apps/docs/lib/geistdocs/changelog.test.ts](apps/docs/lib/geistdocs/changelog.test.ts)
- [apps/docs/lib/geistdocs/changelog.ts](apps/docs/lib/geistdocs/changelog.ts)
- [apps/docs/lib/geistdocs/llms-index.test.ts](apps/docs/lib/geistdocs/llms-index.test.ts)
- [apps/docs/lib/geistdocs/llms-index.ts](apps/docs/lib/geistdocs/llms-index.ts)
- [apps/docs/lib/geistdocs/markdown-canonical.test.ts](apps/docs/lib/geistdocs/markdown-canonical.test.ts)
- [apps/docs/lib/geistdocs/markdown-canonical.ts](apps/docs/lib/geistdocs/markdown-canonical.ts)
- [apps/docs/lib/geistdocs/markdown-routes.ts](apps/docs/lib/geistdocs/markdown-routes.ts)
- [apps/docs/lib/geistdocs/og.ts](apps/docs/lib/geistdocs/og.ts)
- [apps/docs/lib/geistdocs/page-title.test.ts](apps/docs/lib/geistdocs/page-title.test.ts)
- [apps/docs/lib/geistdocs/page-title.ts](apps/docs/lib/geistdocs/page-title.ts)
- [apps/docs/lib/geistdocs/redirects.test.ts](apps/docs/lib/geistdocs/redirects.test.ts)
- [apps/docs/lib/geistdocs/redirects.ts](apps/docs/lib/geistdocs/redirects.ts)
- [apps/docs/lib/geistdocs/sitemap.test.ts](apps/docs/lib/geistdocs/sitemap.test.ts)
- [apps/docs/lib/geistdocs/sitemap.ts](apps/docs/lib/geistdocs/sitemap.ts)
- [apps/docs/lib/templates/og-image.tsx](apps/docs/lib/templates/og-image.tsx)
- [apps/docs/next.config.ts](apps/docs/next.config.ts)
- [apps/docs/proxy.ts](apps/docs/proxy.ts)
- [apps/docs/scripts/validate-memory-registry.ts](apps/docs/scripts/validate-memory-registry.ts)
- [apps/docs/vitest.config.ts](apps/docs/vitest.config.ts)
- [docs/concepts/default-harness.md](docs/concepts/default-harness.md)
- [docs/meta.json](docs/meta.json)
- [docs/responsible-use.md](docs/responsible-use.md)
- [scripts/check-docs.mjs](scripts/check-docs.mjs)

</details>



The Eve documentation site is implemented as a Next.js application within the `apps/docs` directory. It integrates **Fumadocs**, a Markdown/MDX processing framework, with **GeistDocs**, a Vercel-internal component system for documentation layout and routing, emphasizing internationalization (i18n) and specialized routes to optimize AI-based querying and indexing.

This page details the technical structure and routing strategies used, including locale support, docs slug pages, changelog handling, OG image generation, sitemap and redirects management, as well as special routes like `/llms.txt`, `/agents.md`, and `/changelog`.

---

## I18n Routing & Layout Implementation

Eve's docs site uses a filesystem-based routing pattern based on the dynamic `[lang]` route segment to enable internationalization. All content pages, including docs, changelogs, llms text routes, and agents info routes, reside under this parameter [apps/docs/app/[lang]/layout.tsx:25-56]().

### Language Enforcement & Layout Providers

- The root layout component at `apps/docs/app/[lang]/layout.tsx`:
  - Validates the `[lang]` parameter against supported languages via `isSupportedLanguage`.
  - Initializes the `GeistdocsProvider` context with the current language and config base path.
  - Renders shared UI components like Navbar and Footer.
  - Throws a 404 for unsupported languages, ensuring routes only render for valid locales [apps/docs/app/[lang]/layout.tsx:30-56]().

### Content Page Routing

- The main documentation content pages are handled by the catch-all route: `/[lang]/docs/[[...slug]]`.
- This route uses GeistDocs' `createDocsPage` helper to generate the page component.
- It passes the `geistdocsSource` (which serves MDX content metadata and tree structure) for page resolution.
- Metadata such as page title, OpenGraph image, and alternates for hreflang SEO tags are computed dynamically [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:1-69]().

| Route Pattern        | Purpose                                | Core Implementation                                          |
|----------------------|--------------------------------------|--------------------------------------------------------------|
| `/[lang]`            | Home page                            | `apps/docs/app/[lang]/(home)/page.tsx`                       |
| `/[lang]/docs/[[...slug]]` | Docs content pages                 | `apps/docs/app/[lang]/docs/[[...slug]]/page.tsx`              |
| `/[lang]/changelog/[[...slug]]` | Changelog and changelog md routes | `apps/docs/app/[lang]/changelog.md/route.ts` and page.tsx    |
| `/[lang]/llms.txt`    | LLM index (text)                     | `apps/docs/app/[lang]/llms.txt/route.ts`                     |
| `/[lang]/llms-full.txt` | Full LLM corpus index               | `apps/docs/app/[lang]/llms-full.txt/route.ts`                |
| `/[lang]/agents.md`   | Agents listing                      | `apps/docs/app/[lang]/agents.md/route.ts`                    |
| `/robots.txt`         | Robots file                         | `apps/docs/app/robots.ts` (root-level route)                 |

**Sources:** [apps/docs/app/[lang]/layout.tsx:1-56](), [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:1-69](), [apps/docs/app/[lang]/changelog.md/route.ts](), [apps/docs/app/[lang]/llms.txt/route.ts](), [apps/docs/app/robots.ts]()

---

## Docs Slug Pages & Markdown Content Source

Eve docs content is authored primarily as Markdown or MDX files under the `docs/` directory, structured according to the sidebar order in `docs/meta.json`. The site:

- Uses the `geistdocsSource` as the content provider, which manages loading, parsing, and navigation for Markdown and MDX across the `/docs` and integrations content domains [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:12,59]().

- Provides customized MDX components via `getMDXComponents` for rendering links, code blocks, and embedded UI elements [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:22-25]().

- Inserts page actions like "Edit on GitHub" linking directly to the source markdown file for in-place authoring improvements [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:19-20]().

- Sets page metadata dynamically including SEO tags, localized alternate links, and canonical URLs with support for OpenGraph images (currently a static OG image is used) [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:26-58]().

---

## Changelog Routing

- The changelog routes serve both directory pages and MD routes, supporting paged access.
- The route `/[lang]/changelog.md` serves changelog content via MDX. There is also a paged listing under `/[lang]/changelog/page/[page]`.
- The changelog routes leverage specialized GeistDocs structures and the `changelogSource` to connect markdown content with routing and navigation.
- All changelog requests track analytics events and generate appropriate headers for SEO [apps/docs/app/[lang]/changelog.md/route.ts]().

---

## Redirects & Compatibility Management

Redirects are centrally configured in the `apps/docs/lib/geistdocs/redirects.ts` module:

- Redirects cover legacy paths and reorganizations from previous docs structures (e.g. `/docs/introduction` → `/docs/getting-started`).
- Paths are canonicalized based on Markdown extensions and language prefix.
- Redirects include default language aliases, root markdown aliases, and compatibility redirects to ensure older URLs remain valid.
- Redirects are registered in the Next.js config in `apps/docs/next.config.ts` via the `redirects()` async function, merging compatibilityRedirects, docsRedirects, rootMarkdownRedirects, and defaultLanguageRedirects [apps/docs/lib/geistdocs/redirects.ts](), [apps/docs/next.config.ts:58-75]().

---

## OG Image Generation

- The site currently uses a **static Open Graph image** across all docs pages for social sharing.
- This static image is provided by the `staticOgImage` constant in `apps/docs/lib/geistdocs/og.ts`.
- Dynamic per-page OG image generation is a planned feature but disabled for now [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:43-50]().

---

## Sitemap & Robots.txt Integration

- The XML sitemap is dynamically generated in `apps/docs/app/sitemap.ts`.
- It aggregates routes from:
  - The GeistDocs markdown source pages (`geistdocsSource`).
  - Integrations list (`integrations` data).
  - Template manifest entries.
- Redirected and excluded URLs are filtered out to prevent SEO conflicts.
- The sitemap ensures canonical URLs for all pages based on the public path and origin [apps/docs/app/sitemap.ts:25-55]().


- The `robots.txt` file is a simple root-level API route (`apps/docs/app/robots.ts`) delivering routing hints to crawlers, configured with appropriate caching [apps/docs/app/robots.ts].


---

## Special Routes: `llms.txt`, `llms.mdx`, and `agents.md`

To support AI-powered search and indexing, Eve provides specialized flat text or markdown indexes:

- `/llms.txt` and `/llms-full.txt` serve concise and full textual indices for LLM consumption, generated dynamically from the GeistDocs and integration sources [apps/docs/app/[lang]/llms.txt/route.ts](), [apps/docs/app/[lang]/llms-full.txt/route.ts]().
- `/agents.md` provides agent descriptions and listings in Markdown format for consumption by LLMs and humans alike [`apps/docs/app/[lang]/agents.md/route.ts`]().

These routes are incorporated into the proxy configuration to handle locale rewrites and tracking properly.

---

## Proxy Middleware Configuration for Markdown Routes

The proxy middleware in `apps/docs/proxy.ts` sets up a passthrough proxy for markdown-related routes, which:

- Handles locale-based rewrites transparently for markdown files and other special paths (`llms.txt`, `rss.xml`).
- Removes canonical headers from markdown requests to avoid SEO duplication issues.
- Tracks analytics events related to markdown requests for usage telemetry.
- Specifies Next.js matchers for all non-API/static/nextjs internal paths that are markdown-related [apps/docs/proxy.ts:1-28]().

---

## Fumadocs & GeistDocs Configuration Integration

- The primary site configuration lives in `apps/docs/geistdocs.tsx`. This file exports:
  - The Eve logo component (`LogoEve`).
  - Navigation data (`nav`) for primary menu routing.
  - Agent instructions for LLM guidance (used by `/llms.txt` and related routes).
  - GitHub repo details for "Edit on GitHub" links.
  - Site-wide metadata and prompts for AI helpers.
- GeistDocs integration roots from this single config for consistent navigation, branding, and IA [apps/docs/geistdocs.tsx:1-84]().

---

## Data Flow Diagram: Configuration to Routing to Rendering

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Product Description & Agent Instructions from `geistdocs.tsx`"]
        NL2["LLM Instructions, Task Indexes `/llms.txt`, `/agents.md`"]
    end

    subgraph "Configuration Space"
        C1["`geistdocs.tsx` exports config and nav"]
        C2["`geistdocsSource` content lookup"]
        C3["Redirect and sitemap rules in `redirects.ts` & `sitemap.ts`"]
    end

    subgraph "Routing & Handlers"
        R1["NextJS dynamic routes `[lang]/docs/[[...slug]]` using `createDocsPage`"]
        R2["Special routes: `/llms.txt`, `/agents.md`, `/changelog`"]
        R3["Proxy middleware `proxy.ts` for markdown and locale rewrites"]
        R4["Redirects via `next.config.ts`"]
    end

    subgraph "Rendering & Metadata"
        M1["Page rendering with MDX components"]
        M2["Dynamic metadata generation, OpenGraph images"]
        M3["Sitemap XML generation"]
    end

    NL1 --> C1
    NL2 --> C1
    C1 --> C2
    C1 --> C3
    C2 --> R1
    C3 --> R4
    R1 --> M1
    R1 --> M2
    R2 --> M1
    R2 --> M2
    R3 --> R1
    R3 --> R2
    C3 --> M3
```

---

## Route-to-Code Mapping: Key Files & Responsibilities

```mermaid
graph LR
    F1["apps/docs/app/[lang]/layout.tsx"] -- "Locale enforcement & Nav" --> R1["Routing Root for All [lang]/*"]
    
    R1 -- "Docs Slug Routing" --> F2["apps/docs/app/[lang]/docs/[[...slug]]/page.tsx (Uses createDocsPage)"]
    R1 -- "Changelog Routes" --> F3["apps/docs/app/[lang]/changelog.md/route.ts"]
    R1 -- "LLMS Text Routes" --> F4["apps/docs/app/[lang]/llms.txt/route.ts"]
    R1 -- "Agents Description Route" --> F5["apps/docs/app/[lang]/agents.md/route.ts"]
    R1 -- "Sitemap XML" --> F6["apps/docs/app/sitemap.ts"]
    
    F7["apps/docs/proxy.ts"] -- "Proxy & Locale Rewrites" --> R1
    
    F8["apps/docs/lib/geistdocs/redirects.ts"] -- "Redirect Definitions" --> F9["apps/docs/next.config.ts"]
    
    F10["apps/docs/geistdocs.tsx"] -- "Site Config & Nav" --> F2
    F10 -- "Site Config & LLM Instructions" --> F4
    F10 -- "Site Config & Metadata" --> F2

    F2 -- "Uses Content Provider" --> F11["apps/docs/lib/geistdocs/source.ts (geistdocsSource)"]

```

**Sources:** [apps/docs/app/[lang]/layout.tsx:1-56](), [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:1-69](), [apps/docs/app/[lang]/llms.txt/route.ts:1-45](), [apps/docs/app/[lang]/agents.md/route.ts:1-20](), [apps/docs/app/sitemap.ts:1-56](), [apps/docs/proxy.ts:1-28](), [apps/docs/lib/geistdocs/redirects.ts:1-154](), [apps/docs/next.config.ts:18-78](), [apps/docs/geistdocs.tsx:1-84]()

---

# Summary

Eve’s documentation site demonstrates a rich integration of filesystem-based internationalized routing, markdown-driven docs and changelogs, specialized LLM-friendly text routes, sitemap and redirect management, and a centralized config that bridges natural language instructions to code entities for rendering and navigation. The combination of Fumadocs and GeistDocs libraries provides a powerful system for building a comprehensive, SEO-optimized, and AI-consumable docs website.

This architecture promotes:

- Precise locale control via `[lang]` segments with validation and 404 fallback.
- Full Markdown/MDX feature-rich content with dynamic metadata and embedded UI components.
- Forward-compatible redirects to preserve existing bookmarked URLs.
- Exposure of structured LLM indexes to improve large language model guidance and search.
- Clear separation of proxy logic to handle route rewriting and header tuning for SEO.
- A single, authoritative config (`geistdocs.tsx`) serving all branding, navigation, and LLM instruction needs.

---

# References to Key Files and Lines

- I18n layout and supported language enforcement: `apps/docs/app/[lang]/layout.tsx` [lines 1-56]()
- Docs pages slug handling: `apps/docs/app/[lang]/docs/[[...slug]]/page.tsx` [lines 1-69]()
- Geistdocs site config with nav and LLM instructions: `apps/docs/geistdocs.tsx` [lines 1-85]()
- Proxy middleware for markdown and locale routing: `apps/docs/proxy.ts` [lines 1-29]()
- Redirect definitions and export: `apps/docs/lib/geistdocs/redirects.ts` [lines 1-155]()
- Next.js config with redirects and transpilation: `apps/docs/next.config.ts` [lines 18-78]()
- Sitemap XML generation: `apps/docs/app/sitemap.ts` [lines 1-57]()
- LLM routes `/llms.txt` and `/llms-full.txt`: `apps/docs/app/[lang]/llms.txt/route.ts` and `/llms-full.txt/route.ts` [lines 1-45]()

---

This completes the full technical documentation for section 7.1 "Docs Site Structure & Routing" of the Eve project documentation.

---

# Page: Integrations Gallery & Catalog

# Integrations Gallery & Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [apps/docs/app/[lang]/(home)/components/cta.tsx](apps/docs/app/[lang]/(home)/components/cta.tsx)
- [apps/docs/app/[lang]/(home)/components/home-content.tsx](apps/docs/app/[lang]/(home)/components/home-content.tsx)
- [apps/docs/app/[lang]/(home)/components/install-switcher.tsx](apps/docs/app/[lang]/(home)/components/install-switcher.tsx)
- [apps/docs/app/[lang]/integrations/[slug]/integration-docs-link.tsx](apps/docs/app/[lang]/integrations/[slug]/integration-docs-link.tsx)
- [apps/docs/app/[lang]/integrations/[slug]/page.tsx](apps/docs/app/[lang]/integrations/[slug]/page.tsx)
- [apps/docs/app/[lang]/integrations/[slug]/related-resources.tsx](apps/docs/app/[lang]/integrations/[slug]/related-resources.tsx)
- [apps/docs/app/[lang]/integrations/components/gallery.tsx](apps/docs/app/[lang]/integrations/components/gallery.tsx)
- [apps/docs/app/[lang]/integrations/components/integration-card.tsx](apps/docs/app/[lang]/integrations/components/integration-card.tsx)
- [apps/docs/app/[lang]/integrations/components/markdown.tsx](apps/docs/app/[lang]/integrations/components/markdown.tsx)
- [apps/docs/app/[lang]/integrations/components/setup-tabs.tsx](apps/docs/app/[lang]/integrations/components/setup-tabs.tsx)
- [apps/docs/app/[lang]/integrations/page.tsx](apps/docs/app/[lang]/integrations/page.tsx)
- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/lib/analytics/events.ts](apps/docs/lib/analytics/events.ts)
- [apps/docs/lib/geistdocs/config.tsx](apps/docs/lib/geistdocs/config.tsx)
- [apps/docs/lib/integrations/connection-setup.test.ts](apps/docs/lib/integrations/connection-setup.test.ts)
- [apps/docs/lib/integrations/connection-setup.ts](apps/docs/lib/integrations/connection-setup.ts)
- [apps/docs/lib/integrations/data.ts](apps/docs/lib/integrations/data.ts)
- [apps/docs/lib/integrations/discovery.test.ts](apps/docs/lib/integrations/discovery.test.ts)
- [apps/docs/lib/integrations/discovery.ts](apps/docs/lib/integrations/discovery.ts)
- [apps/docs/lib/integrations/logos.tsx](apps/docs/lib/integrations/logos.tsx)
- [apps/docs/lib/integrations/source.ts](apps/docs/lib/integrations/source.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/registry.json](apps/docs/registry.json)
- [apps/docs/scripts/validate-connection-registry.ts](apps/docs/scripts/validate-connection-registry.ts)
- [packages/eve-catalog/src/index.test.ts](packages/eve-catalog/src/index.test.ts)
- [packages/eve-catalog/src/index.ts](packages/eve-catalog/src/index.ts)
- [packages/eve/scripts/vendor-compiled.mjs](packages/eve/scripts/vendor-compiled.mjs)
- [packages/eve/scripts/vendor-compiled/@ai-sdk/code-mode.mjs](packages/eve/scripts/vendor-compiled/@ai-sdk/code-mode.mjs)
- [packages/eve/scripts/vendor-compiled/@eve/catalog.mjs](packages/eve/scripts/vendor-compiled/@eve/catalog.mjs)
- [packages/eve/src/setup/scaffold/channels-catalog.test.ts](packages/eve/src/setup/scaffold/channels-catalog.test.ts)
- [packages/eve/src/setup/scaffold/channels-catalog.ts](packages/eve/src/setup/scaffold/channels-catalog.ts)
- [packages/eve/src/setup/scaffold/connections/catalog.test.ts](packages/eve/src/setup/scaffold/connections/catalog.test.ts)
- [packages/eve/src/setup/scaffold/connections/catalog.ts](packages/eve/src/setup/scaffold/connections/catalog.ts)
- [packages/eve/src/setup/scaffold/update/connections.integration.test.ts](packages/eve/src/setup/scaffold/update/connections.integration.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/guard-invariants.mjs](scripts/guard-invariants.mjs)

</details>



The **Integrations Gallery & Catalog** page documents the architecture, implementation, and data flow behind the Eve documentation site's integrations gallery. This gallery presents a unified, searchable surface for discovering and configuring all officially supported third-party integrations, including Channels, Connections, Extensions, Instrumentation providers, and Memory providers.

This page covers the core integration catalog in `@eve/catalog`, the presentation overlays and setup code generation in `apps/docs/lib/integrations/`, the validation scripts that ensure consistency with the CLI registry, and how the gallery and detail pages in the docs site assemble and display integration data with dynamic tabs and Markdown.

---

## Purpose and Scope

- **Catalog** (`@eve/catalog`): The canonical, single source of integration identity and runtime wiring metadata.
- **Documentation Presentation** (`apps/docs/lib/integrations/data.ts` and related): The docs-facing overlays providing logos, keywords, setup MarkDown content, and connection setup specs.
- **Connection Setup Code Generation** (`apps/docs/lib/integrations/connection-setup.ts`): Generates dynamic protocol/auth setup snippets for Connections.
- **Validation Scripts** (`apps/docs/scripts/validate-*.ts`): Enforce conventions and alignment between the integration catalog, docs, and CLI registry.
- **Gallery and Detail Pages** (`apps/docs/app/[lang]/integrations/*`): React components rendering the integration gallery and detail pages with tabs for setup variants.

This page is a leaf node in the docs tree and targets technical audiences who want to understand and maintain the integrations gallery system.

---

## 1. Integration Catalog (`@eve/catalog`)

The `@eve/catalog` package is the definitive registry of every integration supported by Eve. It contains only identity metadata shared universally across all surfaces and consumers.

### Key Types and Data

- **IntegrationKind**: Enumerates integration types — `channel`, `connection`, `extension`, `instrumentation`, `memory`.
- **ConnectionProtocol**: Supported transport protocols — `"mcp"` or `"openapi"`.
- **ConnectionIdentity**: Declares transports (MCP URL + headers, OpenAPI spec + baseURL) and a model-facing description string.
- **IntegrationEntry**: Canonical integration record including slug (unique ID), name, kind, tagline, and supported surfaces (`scaffoldable`, `registry`, `gallery`).

```typescript
interface IntegrationEntry {
  slug: string;
  name: string;
  kind: IntegrationKind;
  tagline: string;
  surfaces: IntegrationSurfaces;
  connection?: ConnectionIdentity;
}
```

### Catalog Contents

The catalog exports a constant `INTEGRATIONS` array, ordered for display. It contains all the major services, e.g., Slack (channel), Linear (channel), Neon (connection with MCP), Kernel (extension), and more.

Many connections include their MCP or OpenAPI transport URLs and descriptions. Channels, extensions, instrumentation, and memory providers do not expose connection identities in the catalog.

### Key Functions

- `connectionProtocols(connection: ConnectionIdentity): ConnectionProtocol[]` derives which protocols a connection supports based on its declared transports.

- `getIntegrationEntry(slug: string): IntegrationEntry | undefined` looks up an integration entry by its slug.

### Diagram: Catalog Logical Structure and Identity

```mermaid
graph TD
    IC_INTEGRATION["IntegrationEntry (slug, name, ...)"]
    IC_KIND["kind: channel | connection | extension | instrumentation | memory"]
    IC_SURFACES["surfaces: scaffoldable, registry, gallery"]
    IC_CONNECTION["connection?: ConnectionIdentity"]
    IC_CONNECTION -->|has| IC_PROTOCOLS["MCP or OpenAPI transports"]

    IC_INTEGRATION --> IC_KIND
    IC_INTEGRATION --> IC_SURFACES
    IC_INTEGRATION --> IC_CONNECTION
```

Sources: [packages/eve-catalog/src/index.ts:21-93](), [packages/eve-catalog/src/index.test.ts:4-181]().

---

## 2. Documentation Presentation Overlay (`apps/docs/lib/integrations/data.ts`)

The docs site `apps/docs` overlays the shared catalog identity with additional content relevant only to presentation and documentation:

- Logos (icon keys)
- Keywords for search indexing
- Hand-authored Markdown content for installation, quick start guides, and configuration instructions
- Auth modes supported, connector creation notes, and API key specs for connections
- Related resource links (guides and external references)

### Integration Interface (Docs Overlay)

```typescript
interface Integration {
  slug: string;
  name: string;
  type: IntegrationType; // mirrors IntegrationKind
  protocols?: ConnectionProtocol[];
  tagline: string;
  logo: LogoKey;
  badge?: string; // e.g. "Chat SDK" pill
  docsHref: string;
  keywords?: string[];
  install?: string;
  quickStart?: string;
  configure?: string;
  connection?: ConnectionSpec;
  relatedResources?: RelatedResource[];
}
```

### Connection-Specific Setup Spec

The `ConnectionSpec` type extends an auth mode spec and details which authorizations (OAuth via Vercel Connect, API keys) and connector setup instructions are supported for the connection.

The overlay does _not_ redefine identity or protocol URLs but extends with docs-only fields like `authModes`, `apiKey` specs, and customized setup notes.

### MarkDown and Presentational Data

Channels and extensions author their setup MarkDown manually, while connections typically generate "Install" and "Quick Start" sections programmatically using connection-specific templates.

### Diagram: Overlay Data Flow

```mermaid
graph TD
    PC_CATALOG["@eve/catalog: INTEGRATIONS"]
    PC_PRESENTATION["apps/docs/lib/integrations/data.ts: docs overlay"]
    PC_LOGOS["apps/docs/lib/integrations/logos.ts: logos map"]
    PC_RENDER["apps/docs/lib/integrations/discovery.ts: markdown & search text"]
    PC_CONNECTION["apps/docs/lib/integrations/connection-setup.ts: setup code gen"]

    PC_CATALOG --> PC_PRESENTATION
    PC_LOGOS --> PC_PRESENTATION
    PC_PRESENTATION --> PC_RENDER
    PC_PRESENTATION --> PC_CONNECTION
```

Sources: [apps/docs/lib/integrations/data.ts:1-175](), [apps/docs/lib/integrations/discovery.ts:20-45](), [apps/docs/lib/integrations/logos.tsx:1-82]().

---

## 3. Connection Setup Code Generation (`apps/docs/lib/integrations/connection-setup.ts`)

Connections support multiple protocol/authentication variants, mainly combining MCP or OpenAPI protocol with user, app, or API key authentication.

The `buildConnectionSetup(integration: Integration)` function generates code snippets dynamically by iterating over the integration's supported protocols and auth modes, producing unique install commands, quick start examples including connection and auth wiring, and configuration instructions for each variant.

### Variant Keys

Variants use keys like `"mcp:user"`, `"mcp:apiKey"`, or `"openapi:app"` to represent combinations of protocol and authentication mode.

### SetupTabs Component

On the integration detail page, the `SetupTabs` React component renders these variants as user-selectable tabs so viewers can toggle between different protocol/auth examples in code form.

### Example Snippet Generation Logic

- Use template strings to produce:
  - `eve add connection/<slug>` install commands.
  - MCP or OpenAPI client instantiation code.
  - Vercel Connect usage calls where applicable.
  - Environment variable placeholders for API keys.
  - Connector creation CLI commands with optional `--name` flags.

### Diagram: Connection Setup Generation Flow

```mermaid
graph LR
    G_INTEGRATION["Integration (with protocols and authModes)"]
    B_SETUP["buildConnectionSetup()"]
    V_VARIANTS["Setup Variants: mcp:user, mcp:apiKey, openapi:user, ..."]
    R_RENDER["Render variants as tabs (SetupTabs)"]
    UI_DETAIL["Integration Detail Page (page.tsx)"]

    G_INTEGRATION --> B_SETUP
    B_SETUP --> V_VARIANTS
    V_VARIANTS --> R_RENDER
    R_RENDER --> UI_DETAIL
```

Sources: [apps/docs/lib/integrations/connection-setup.ts:1-100](), [apps/docs/app/[lang]/integrations/components/setup-tabs.tsx:1-30](), [apps/docs/app/[lang]/integrations/[slug]/page.tsx:40-90](), [apps/docs/lib/integrations/connection-setup.test.ts:3-137]().

---

## 4. Gallery and Integration Detail Pages (`apps/docs/app/[lang]/integrations`)

The UI layer for the integrations gallery and per-integration detail pages resides under `apps/docs/app/[lang]/integrations`.

### Gallery Page (`/integrations`)

- Displays all cataloged integrations in a searchable, filterable grid using the `Gallery` and `IntegrationCard` components.
- Filters by integration type (channel, connection, etc.) and text query matching names, keywords, and taglines.
- Uses the combined presentation data (including logos) for display.

### Integration Detail Page (`/integrations/[slug]`)

- Shows the integration's full docs overlay:
  - Summary, badges, keywords, and tagline.
  - Logo rendered via `logos.tsx`.
  - Installation, Quick Start, and Configure sections either from hand-authored Markdown or generated connection setup snippets.
  - Dynamically rendered SetupTabs show protocol/auth variants where applicable.
  - Related resources rendered as linked references.

### Markdown Rendering

- Setup content is rendered via a `Markdown` component that supports syntax highlighting and custom elements for links and embedded data.

### Diagram: Docs UI Composition

```mermaid
graph TD
    PR_DATA["Presentation Data (data.ts)"]
    LOGOS["Logo Components (logos.tsx)"]
    DISCOVERY["Markdown & Search Logic (discovery.ts)"]
    CON_SETUP["Connection Setup (connection-setup.ts)"]

    GALLERY_PAGE["Gallery Page (gallery.tsx)"]
    CARD_COMP["IntegrationCard (integration-card.tsx)"]
    DETAIL_PAGE["Integration Detail Page (page.tsx)"]
    SETUP_TABS["SetupTabs Component (setup-tabs.tsx)"]
    MARKDOWN["Markdown Component (markdown.tsx)"]

    PR_DATA --> GALLERY_PAGE
    PR_DATA --> DETAIL_PAGE
    LOGOS --> DETAIL_PAGE
    DETAIL_PAGE --> SETUP_TABS
    SETUP_TABS --> CON_SETUP
    DETAIL_PAGE --> MARKDOWN
    PR_DATA --> MARKDOWN
```

Sources: [apps/docs/app/[lang]/integrations/page.tsx:1-40](), [apps/docs/app/[lang]/integrations/[slug]/page.tsx:30-180](), [apps/docs/app/[lang]/integrations/components/gallery.tsx:1-70](), [apps/docs/app/[lang]/integrations/components/setup-tabs.tsx:1-50](), [apps/docs/app/[lang]/integrations/components/markdown.tsx:1-50]().

---

## 5. Registry Validation Scripts (`apps/docs/scripts/validate-*.ts`)

To maintain consistency between the docs gallery, the CLI (`eve add`), and the internal registry registry (`apps/docs/registry.json`), Eve employs validation scripts run during CI and build.

### Key Scripts

- `validate-connection-registry.ts`: Ensures that Connections declare dependencies like `@vercel/connect` and use the proper CLI args for setup. Also checks connection identity alignment.
- `validate-channel-registry.ts`: Verifies that every gallery channel exists in the CLI registry with matching file and config.
- `validate-instrumentation-registry.ts`: Checks instrumentation providers' presence and metadata.
- `validate-memory-registry.ts`: Validates memory integration registry entries.

These scripts are invoked automatically as part of the docs build pipeline (`pnpm run registry:check`) to prevent fragmentation.

Sources: [apps/docs/scripts/validate-connection-registry.ts:1-80](), [apps/docs/scripts/validate-channel-registry.ts:90-110]().

---

## Summary Mermaid Diagrams: Natural Language to Code Entity Mapping

### Diagram 1: Natural Language System Names to Code Entities (Catalog + Docs Overlay)

```mermaid
graph TD
    NL_CATALOG["Natural Language: Integration Catalog"]
    NL_DOCS["Natural Language: Documentation Presentation"]
    NL_SETUP["Natural Language: Connection Setup Variants"]
    NL_UI["Natural Language: Docs Gallery UI & Detail Pages"]

    CE_CATALOG["@eve/catalog"]
    CE_DATA["apps/docs/lib/integrations/data.ts"]
    CE_SETUP["apps/docs/lib/integrations/connection-setup.ts"]
    CE_GALLERY["apps/docs/app/[lang]/integrations/components/gallery.tsx"]
    CE_DETAIL["apps/docs/app/[lang]/integrations/[slug]/page.tsx"]
    CE_MARKDOWN["apps/docs/app/[lang]/integrations/components/markdown.tsx"]

    NL_CATALOG --> CE_CATALOG
    NL_DOCS --> CE_DATA
    NL_SETUP --> CE_SETUP
    NL_UI --> CE_GALLERY
    NL_UI --> CE_DETAIL
    NL_UI --> CE_MARKDOWN
```

### Diagram 2: Data Flow from Catalog Through Presentation to UI Components

```mermaid
graph LR
    CATALOG["@eve/catalog: INTEGRATIONS"]
    DATA["Overlay: data.ts"]
    LOGOS["Logo Components: logos.tsx"]
    SETUP["Connection Setup: connection-setup.ts"]
    GALLERY["Gallery Grid: gallery.tsx"]
    DETAIL_PAGE["Detail Page: [slug]/page.tsx"]
    SETUP_TABS["SetupTabs: setup-tabs.tsx"]
    MD_RENDERER["Markdown Renderer: markdown.tsx"]

    CATALOG --> DATA
    LOGOS --> DATA
    DATA --> GALLERY
    DATA --> DETAIL_PAGE
    DETAIL_PAGE --> SETUP_TABS
    SETUP_TABS --> SETUP
    DETAIL_PAGE --> MD_RENDERER
    DATA --> MD_RENDERER
```

---

# References & Sources

- `packages/eve-catalog/src/index.ts:1-93` — Canonical integration definitions and types.
- `packages/eve-catalog/src/index.test.ts:1-181` — Tests validating integration catalog correctness.
- `apps/docs/lib/integrations/data.ts:1-175` — Presentation overlay data for the docs site.
- `apps/docs/lib/integrations/connection-setup.ts:1-137` — Connection setup code snippet generation.
- `apps/docs/lib/integrations/discovery.ts:20-57` — Markdown assembly and integration filtering.
- `apps/docs/lib/integrations/logos.tsx:1-82` — Logo React SVG components.
- `apps/docs/app/[lang]/integrations/page.tsx:1-40` — Gallery and detail page components and data usage.
- `apps/docs/app/[lang]/integrations/[slug]/page.tsx:30-180` — Integration detail page rendering.
- `apps/docs/app/[lang]/integrations/components/gallery.tsx:1-70` — IntegrationCard and gallery grid filtering.
- `apps/docs/app/[lang]/integrations/components/setup-tabs.tsx:1-50` — Setup tabs UI for protocol/auth variants.
- `apps/docs/app/[lang]/integrations/components/markdown.tsx:1-50` — Markdown renderer for docs content.
- `apps/docs/scripts/validate-connection-registry.ts` — Validation of connection setup and CLI registry alignment.
- `apps/docs/scripts/validate-channel-registry.ts` — Validation of channel registry entries.

---

This page provides a thorough technical overview of the integrated layers and functions that enable the Eve docs site to present a rich, consistent, and interactive Integrations Gallery & Catalog experience.

---

# Page: Templates Gallery & Registry Assets

# Templates Gallery & Registry Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [apps/docs/app/[lang]/templates/[slug]/file-viewer.tsx](apps/docs/app/[lang]/templates/[slug]/file-viewer.tsx)
- [apps/docs/app/[lang]/templates/[slug]/page.tsx](apps/docs/app/[lang]/templates/[slug]/page.tsx)
- [apps/docs/app/[lang]/templates/[slug]/template-actions.tsx](apps/docs/app/[lang]/templates/[slug]/template-actions.tsx)
- [apps/docs/app/[lang]/templates/[slug]/template-readme.tsx](apps/docs/app/[lang]/templates/[slug]/template-readme.tsx)
- [apps/docs/app/[lang]/templates/integration-icons.tsx](apps/docs/app/[lang]/templates/integration-icons.tsx)
- [apps/docs/app/[lang]/templates/page.tsx](apps/docs/app/[lang]/templates/page.tsx)
- [apps/docs/app/[lang]/templates/template-gallery.tsx](apps/docs/app/[lang]/templates/template-gallery.tsx)
- [apps/docs/lib/geistdocs/metadata-title.test.ts](apps/docs/lib/geistdocs/metadata-title.test.ts)
- [apps/docs/lib/templates/compose.test.ts](apps/docs/lib/templates/compose.test.ts)
- [apps/docs/lib/templates/compose.ts](apps/docs/lib/templates/compose.ts)
- [apps/docs/lib/templates/data.ts](apps/docs/lib/templates/data.ts)
- [apps/docs/lib/templates/manifest.ts](apps/docs/lib/templates/manifest.ts)
- [apps/docs/lib/templates/readme-links.test.ts](apps/docs/lib/templates/readme-links.test.ts)
- [apps/docs/lib/templates/readme-links.ts](apps/docs/lib/templates/readme-links.ts)
- [apps/docs/lib/templates/sync-core.test.ts](apps/docs/lib/templates/sync-core.test.ts)
- [apps/docs/lib/templates/sync-core.ts](apps/docs/lib/templates/sync-core.ts)
- [apps/docs/registry/channel/web/app/_components/agent-chat.tsx](apps/docs/registry/channel/web/app/_components/agent-chat.tsx)
- [apps/docs/registry/channel/web/app/_components/agent-message.tsx](apps/docs/registry/channel/web/app/_components/agent-message.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx](apps/docs/registry/channel/web/components/ai-elements/prompt-input.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/question.tsx](apps/docs/registry/channel/web/components/ai-elements/question.tsx)
- [apps/docs/registry/channel/web/components/ai-elements/tool.tsx](apps/docs/registry/channel/web/components/ai-elements/tool.tsx)
- [apps/docs/scripts/sync-templates.ts](apps/docs/scripts/sync-templates.ts)
- [docs/guides/frontend/use-eve-agent-svelte.mdx](docs/guides/frontend/use-eve-agent-svelte.mdx)
- [docs/guides/frontend/use-eve-agent-vue.mdx](docs/guides/frontend/use-eve-agent-vue.mdx)
- [packages/eve/src/client/eve-agent-store.test.ts](packages/eve/src/client/eve-agent-store.test.ts)
- [packages/eve/src/client/eve-agent-store.ts](packages/eve/src/client/eve-agent-store.ts)
- [packages/eve/src/react/use-eve-agent.ts](packages/eve/src/react/use-eve-agent.ts)
- [packages/eve/src/setup/scaffold/create/add-to-project.ts](packages/eve/src/setup/scaffold/create/add-to-project.ts)
- [packages/eve/src/setup/scaffold/create/project.ts](packages/eve/src/setup/scaffold/create/project.ts)
- [packages/eve/src/setup/scaffold/create/web-template.ts](packages/eve/src/setup/scaffold/create/web-template.ts)
- [packages/eve/src/setup/scaffold/index.integration.test.ts](packages/eve/src/setup/scaffold/index.integration.test.ts)
- [packages/eve/src/setup/scaffold/index.ts](packages/eve/src/setup/scaffold/index.ts)
- [packages/eve/src/setup/scaffold/update/channels.ts](packages/eve/src/setup/scaffold/update/channels.ts)
- [packages/eve/src/setup/scaffold/update/package-json.ts](packages/eve/src/setup/scaffold/update/package-json.ts)
- [packages/eve/src/setup/scaffold/workspace-root.ts](packages/eve/src/setup/scaffold/workspace-root.ts)
- [packages/eve/src/svelte/use-eve-agent.test.ts](packages/eve/src/svelte/use-eve-agent.test.ts)
- [packages/eve/src/svelte/use-eve-agent.ts](packages/eve/src/svelte/use-eve-agent.ts)
- [packages/eve/src/vue/use-eve-agent.test.ts](packages/eve/src/vue/use-eve-agent.test.ts)
- [packages/eve/src/vue/use-eve-agent.ts](packages/eve/src/vue/use-eve-agent.ts)

</details>



This page details the starter templates provided in the `apps/templates` workspace, the data pipeline and structures supporting the documentation site’s templates gallery, template detail rendering including OG image generation, and the implementation of the web-chat channel components located in `apps/docs/registry`. It focuses on the technical implementation, data flow, and core functions/classes involved.

---

## 1. Starter Templates in `apps/templates`

The directory `apps/templates` contains canonical starter templates for Eve agents. Each template is a fully functional Eve project scaffold that can be copied and customized. These templates are used both for initial user onboarding and as curated examples in the docs site.

### Template Examples

- **eve-chat-template:** A Next.js chat application with user long-term memory, Better Auth, Drizzle ORM, Neon DB, and Redis.
- **eve-llm-council-template:** Sends parallel queries to multiple LLMs with aggregated results.
- **eve-slack-agent-template:** Slack agent with webhook handling and Vercel Connect integration.
- **eve-design-template:** Slack design collaborator agent with versioned, reviewed corpus.

Each template provides:

- An agent definition under `agent/agent.ts`.
- Channel definitions (e.g., `agent/channels/eve.ts` for web chat or `agent/channels/slack.ts`).
- Instruction markdown files and sample skills/tools.
- Necessary runtime dependencies in `package.json`.
- The templates are listed in a manifest for easy reference and syncing (see Section 2).

Technical scaffolding is generated programmatically (see `packages/eve/src/setup/scaffold/create/project.ts`) to produce the templated files with placeholders replaced by a context reflecting the model ID, versions, package dependencies, etc.

The `agentTemplateFiles` function composes the core agent files for a template and replaces tokens like:

- `__EVE_INIT_MODEL__`
- `__EVE_INIT_REASONING__`
- Dependency versions for Eve, AI SDK, Connect, Zod, TypeScript

This enables consistent versioning and setup for the generated projects [packages/eve/src/setup/scaffold/create/project.ts:55-164]().

---

## 2. Templates Manifest & Data Pipeline

### TemplateManifest Overview

The templates listed on the docs website are curated via a manifest (`templateManifest`) defined in `apps/docs/lib/templates/manifest.ts`. This manifest is an array of entries that describe each template’s metadata:

- **slug:** Unique identifier.
- **title:** Display name.
- **description:** Short human-readable description.
- **category:** One of `"Chat" | "Collaboration" | "Example" | "Marketing"`.
- **model:** Default AI model to use.
- **integrations:** List of supported integrations like Slack, Web chat, GitHub, Vercel, etc.
- **source:** Indicates if the template comes from "GitHub" or "Vercel Templates".
- **github:** GitHub repository info to link and allow deep browsing.
- **files:** Files included in the template for display in the docs’ file viewer.
- **setupPrompt:** Text prompt used by the CLI or chat to guide installation in user workspaces.

This manifest drives the docs site templates gallery and detail pages [apps/docs/lib/templates/manifest.ts:1-164]().

### Compose & Cache Pipeline

Template entries are composed into detailed objects on demand by `getTemplateEntries` and `getTemplateEntry` functions, which:

- Load a JSON file with generated template data (file contents, readmes, highlighted code).
- Combine this generated data with the static manifest to produce full `TemplateEntry` objects.
- Cache results indefinitely during the build/render cycles to optimize performance.

This composition pipeline is implemented in `apps/docs/lib/templates/data.ts` and uses caching hints via `cacheLife("max")` to prevent unnecessary file system reads [apps/docs/lib/templates/data.ts:1-39]().

---

## 3. Template Detail Page Implementation

The Next.js page rendering a single template detail is located at `apps/docs/app/[lang]/templates/[slug]/page.tsx`. Its responsibilities include:

- Fetching the `TemplateEntry` for the requested slug.
- Generating SEO metadata (Open Graph, Twitter cards) with description and canonical URLs.
- Rendering the detailed page UI including:
  - Title, description
  - GitHub repo links and owner info sidebar
  - Integration icons (rendered via a registry matching integration names to SVG components)
  - Setup prompt and demo links if present
  - File viewer for included template source files
  - Template README or documentation snippet

Highlights:

- Code files are syntax highlighted using `fumadocs-core/highlight` and a custom Shiki theme (`geistShikiTheme`).
- The integration icons are sourced from a declarative map in `apps/docs/app/[lang]/templates/integration-icons.tsx` matching integration names (e.g., Slack, GitHub) to React SVG components.
- Structured data for SEO is injected as JSON-LD in a `<script>` tag.
- Navigation includes a back link to the templates gallery.

This setup provides a rich, browsable interface to explore template agent code and usage instructions [apps/docs/app/[lang]/templates/[slug]/page.tsx:1-166](), [apps/docs/app/[lang]/templates/integration-icons.tsx:1-35]().

---

## 4. Templates Gallery & Registry Web-Chat Channel

The `apps/docs/registry/channel/web` directory contains reusable React components that implement the Eve web-chat UI channel used both in templates and docs site interactive demos.

### AgentChat Component

The core React component for web-chat is `AgentChat` located at `apps/docs/registry/channel/web/app/_components/agent-chat.tsx`.

Key features:

- Uses `useEveAgent` React hook from `eve/react` to instantiate and manage the Eve agent client store tied to a session.
- Supports sessionless operation (new sessions created on demand) or resuming an existing session by sessionId.
- Manages message composing, streaming, cancellation, and error UI state.
- Renders:

  - Conversation scroll area with message bubbles.
  - Input textarea with submit, cancel buttons.
  - Streaming "thinking" indicators using assistant shell placeholders.
  - Error messages if the underlying Eve agent reports issues.

- React state tracks user input, cancellation errors, and triggers agent responses.
- Integrates with AI elements from `@/components/ai-elements/` including `Conversation`, `Message`, `PromptInput`, and UI buttons.

This component is the front-end integration point for the Eve web chat channel allowing real-time messaging, streaming responses, and session management [apps/docs/registry/channel/web/app/_components/agent-chat.tsx:1-197]().

### Supporting Components

The web-chat channel uses modular AI elements to compose the UI:

- `AgentMessage` - renders a single message with possible streaming parts.
- `PromptInput`, `PromptInputTextarea` - handle user input.
- `Conversation` and related components manage scrolling, fading, and content layout.

This component-level modularity allows reuse in different templates or docs demos.

---

## 5. Channel Scaffolding & Web Template

The Eve setup system supports scaffolding a web channel for agents, generating the necessary source files and configuration to enable running the agent in a Next.js web app context.

### Web Channel Template Files

Predefined template files for this web channel are declared in `packages/eve/src/setup/scaffold/create/web-template.ts` under the `WEB_APP_TEMPLATE_FILES` constant.

Example file `agent/channels/eve.ts` exports the Eve web channel configured with several authentication strategies:

- `vercelOidc()` for Vercel deployments.
- `localDev()` to allow open local dev access.
- `placeholderAuth()` as the default fallback stub for auth.

This starter channel setup provides a baseline for web-based chat usage of Eve agents in Next.js frontends [packages/eve/src/setup/scaffold/create/web-template.ts:1-7]().

### Scaffolding & Package JSON Patching

The scaffolding utilities in `packages/eve/src/setup/scaffold/index.integration.test.ts` and related files demonstrate how the web channel and Slack channels are generated, including conditions for skipping existing files or integrating environment example changes.

Scaffolding also patches `package.json` dependencies to include the necessary runtime packages such as `@vercel/connect` and Eve itself. It handles rollback on failure during environment file modifications for safety.

Functions like `ensureChannel` create or skip channel files based on the project layout and options [packages/eve/src/setup/scaffold/index.integration.test.ts:6-180]().

---

## 6. Data Flow and Interactions Diagram

```mermaid
flowchart TD
  subgraph "Templates Manifest Pipeline"
    TM[Template Manifest (apps/docs/lib/templates/manifest.ts)]
    TG[Generated Template Data JSON]
    CE[composeTemplateEntries()]
    TE[TemplateEntry objects (apps/docs/lib/templates/data.ts)]
    TM --> CE
    TG --> CE
    CE --> TE
  end

  subgraph "Docs Site Templates Pages"
    TE --> TP["Template Detail Page (apps/docs/app/[lang]/templates/[slug]/page.tsx)"]
    TP --> UI["React UI Components (file-viewer, integration-icons)"]
    TP --> SEO["Metadata & OG Image Generation"]
  end

  subgraph "Starter Templates"
    ST[templates in apps/templates/]
    ST --> SCT[Scaffold & Add to Project (packages/eve/src/setup/scaffold)]
  end

  subgraph "Web Chat Channel"
    WC[AgentChat Component (apps/docs/registry/channel/web/app/_components/agent-chat.tsx)]
    WC --> |Uses| EVE_REACT[useEveAgent hook]
    WC --> UI
  end

  SCT --> TM
  TM --> TP
  TP --> WC
```

---

## 7. Summary

This section of the Eve codebase and documentation integrates full-stack lifecycle assets around templates:

- **Starter templates** provide curated, fully-fledged Eve agents.
- **Template manifest and pipeline** maintain metadata, source file contents, and highlighted views for use in docs.
- **Docs template detail page** delivers rich browseable project information with SEO.
- **Web chat channel components** found in the registry provide a reusable React-based Eve chat frontend.
- **Scaffolding code** manages creation/updating of starter templates including channel source files and dependency injection.

Together, these assets enable users to explore, deploy, and interact with Eve agents from curated templates, whether building Slack bots, web chat apps, or multi-model councils.

---

## Sources

- `apps/docs/lib/templates/manifest.ts:1-164`
- `apps/docs/lib/templates/data.ts:1-40`
- `apps/docs/app/[lang]/templates/[slug]/page.tsx:1-166`
- `apps/docs/app/[lang]/templates/integration-icons.tsx:1-35`
- `apps/docs/registry/channel/web/app/_components/agent-chat.tsx:1-197`
- `packages/eve/src/setup/scaffold/create/project.ts:55-164`
- `packages/eve/src/setup/scaffold/create/web-template.ts:1-7`
- `packages/eve/src/setup/scaffold/index.integration.test.ts:6-180`

---

# Page: Infrastructure & CI/CD

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/scripts/discover-e2e-fixtures.mjs](.github/scripts/discover-e2e-fixtures.mjs)
- [.github/scripts/discover-e2e-fixtures.test.mjs](.github/scripts/discover-e2e-fixtures.test.mjs)
- [.github/workflows/bundle-analysis.yml](.github/workflows/bundle-analysis.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-local.yml](.github/workflows/e2e-local.yml)
- [.github/workflows/e2e-postgres.yml](.github/workflows/e2e-postgres.yml)
- [.github/workflows/e2e-vercel.yml](.github/workflows/e2e-vercel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.syncpackrc.json](.syncpackrc.json)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/agent-prompt-cache/agent/agent.ts](e2e/fixtures/agent-prompt-cache/agent/agent.ts)
- [e2e/fixtures/agent-prompt-cache/agent/instructions.md](e2e/fixtures/agent-prompt-cache/agent/instructions.md)
- [e2e/fixtures/agent-prompt-cache/evals/evals.config.ts](e2e/fixtures/agent-prompt-cache/evals/evals.config.ts)
- [e2e/fixtures/agent-prompt-cache/package.json](e2e/fixtures/agent-prompt-cache/package.json)
- [e2e/fixtures/agent-prompt-cache/tsconfig.json](e2e/fixtures/agent-prompt-cache/tsconfig.json)
- [e2e/fixtures/agent-self-modification/.gitignore](e2e/fixtures/agent-self-modification/.gitignore)
- [e2e/fixtures/agent-self-modification/.vercelignore](e2e/fixtures/agent-self-modification/.vercelignore)
- [e2e/fixtures/agent-self-modification/agent/agent.ts](e2e/fixtures/agent-self-modification/agent/agent.ts)
- [e2e/fixtures/agent-self-modification/agent/channels/eve.ts](e2e/fixtures/agent-self-modification/agent/channels/eve.ts)
- [e2e/fixtures/agent-self-modification/agent/instructions.md](e2e/fixtures/agent-self-modification/agent/instructions.md)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts)
- [package.json](package.json)
- [packages/eve-buzz-acp-adapter/CHANGELOG.md](packages/eve-buzz-acp-adapter/CHANGELOG.md)
- [packages/eve-buzz-acp-adapter/package.json](packages/eve-buzz-acp-adapter/package.json)
- [packages/eve-self-modification/CHANGELOG.md](packages/eve-self-modification/CHANGELOG.md)
- [packages/eve-self-modification/package.json](packages/eve-self-modification/package.json)
- [packages/eve/CHANGELOG.md](packages/eve/CHANGELOG.md)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/src/harness/prompt-cache-accounting.test.ts](packages/eve/src/harness/prompt-cache-accounting.test.ts)
- [scripts/assert-changeset-publish-packages.mjs](scripts/assert-changeset-publish-packages.mjs)

</details>



This section provides a high-level overview of the infrastructure components that support the development, continuous integration, continuous delivery, and deployment of the Eve framework. The repository is organized as a performant monorepo optimized for rapid iteration, rigorous validation, and automated release processes. Emphasizing a "filesystem-first" approach, Eve's infrastructure spans tooling, build pipelines, release management, and deployment strategies, ensuring consistency and reliability from source code to runtime environments.

---

### Monorepo & Tooling Overview

Eve employs a **pnpm workspace** alongside **Turborepo** to orchestrate dependency management and execute tasks efficiently across its multiple packages and applications. This setup facilitates parallel and incremental builds, optimizing developer and CI turnaround times. Consistency is strongly enforced by:

- **Node.js Version Pinning**: The repository requires Node.js version `>=24`, declared in the `engines` field of the root `package.json` and ensured in CI through `.nvmrc` [package.json:47-51](), [.github/workflows/ci.yml:40-45]().

- **Code Quality**: Code formatting and linting utilize `oxfmt` and `oxlint`, invoked through defined npm scripts to maintain uniform style and detect issues early [package.json:18-21]().

- **Dependency Version Synchronization**: `syncpack` manages alignment of dependency versions across all workspace packages. Certain packages, such as published extensions and separate Eve packages, have specific version pinning rules to prevent incompatible upgrades [`.syncpackrc.json:1-94`()].

- **Internal Guard Scripts**: Custom Node.js scripts like `guard:invariants` and `guard:fixtures` automatically detect mechanical code regressions and validate test fixtures integrity, safeguarding against accidental repository inconsistencies [package.json:19-22]().

Together, these tooling policies enable a stable and maintainable development environment that scales as the codebase evolves.

For implementation details, see [Monorepo Tooling](#8.1).

---

### CI/CD Pipeline

Eve’s continuous integration pipeline is orchestrated via GitHub Actions workflows that subdivide validation logically to improve feedback speed and coverage fidelity. Key workflows include:

- `ci.yml`: The main CI pipeline that runs linting, type checking, unit tests, integration and scenario tests, plus documentation checks and internal guard validations.

- `bundle-analysis.yml`: Analyzes bundle sizes and reports to maintain visibility into deployment artifact storage budgets.

- `container.yml`: Builds and pushes Docker images to container registries with caching strategies.

- `e2e-local.yml` and `e2e-vercel.yml`: Execute end-to-end test suites, running fixture agents against local workflow execution and live Vercel deployments respectively, ensuring correctness at multiple integration levels [`.github/workflows/ci.yml:9-171`()] [`.github/workflows/e2e-local.yml:1-170`()] [`.github/workflows/e2e-vercel.yml:1-162`()].

The overall CI validation graph maps jobs to executed commands and guard scripts as follows:

```mermaid
graph TD
  subgraph "GitHub Actions Workflows"
    CI["ci.yml"]
    BUNDLE["bundle-analysis.yml"]
    CONTAINER["container.yml"]
    E2E_Local["e2e-local.yml"]
    E2E_Vercel["e2e-vercel.yml"]
  end

  subgraph "pnpm Scripts & Utilities"
    GuardInvariants["pnpm guard:invariants"]
    GuardFixtures["pnpm guard:fixtures"]
    Typecheck["pnpm typecheck"]
    UnitTests["pnpm test:unit"]
    IntegrationTests["pnpm test:integration"]
    ScenarioTests["pnpm test:scenario"]
    E2E_Evals["eve eval --strict"]
    DocsCheck["pnpm docs:check"]
  end

  CI --> GuardInvariants
  CI --> GuardFixtures
  CI --> DocsCheck
  CI --> Typecheck
  CI --> UnitTests
  CI --> IntegrationTests
  CI --> ScenarioTests
  E2E_Local --> E2E_Evals
  E2E_Vercel --> E2E_Evals
  BUNDLE --> BundleReport["build-profile-report.mjs"]
  CONTAINER --> DockerBuild["docker buildx build"]
```

This modular structure allows selective execution based on changed files, reducing CI costs and providing timely feedback on relevant changes.

For full workflow definitions and step details, see [CI Workflows](#8.2).

---

### Release & Versioning

Eve uses **Changesets**, a robust versioning and changelog system, to automate the release lifecycle across its monorepo packages. Key practices and components include:

- The root package manages `@changesets/cli` to create, version, and publish changesets.

- A dedicated GitHub Actions workflow (`release.yml`) automates the release procedure on the main branch, which includes:

  - Full dependency installation with frozen lockfiles.
  
  - Version stamping through `pnpm version-packages`.
  
  - Publishing to npm and container registries.
  
  - Version token stamping integrated with build pipelines to embed package versions in release artifacts [`.github/workflows/release.yml:20-167`()], [package.json:11-33]().

- To ensure that released versions maintain registry consistency and do not reference unpublished package versions, the `materialize-registry-release-requirements.mjs` script verifies registry requirements prior to publishing [scripts/materialize-registry-release-requirements.mjs:1-67]().

This process guarantees transparent semver progression, changelog accuracy, and seamless publication of packages and container images.

For an in-depth explanation, see [Release & Versioning](#8.3).

---

### Containerization & Deployment

Eve supports flexible deployment models optimized for both Vercel's serverless infrastructure and self-hosted container environments:

- A centralized `Dockerfile` in `packages/eve` builds the sandbox base image for Eve agents. It ensures a stable, reproducible runtime environment standardized across deployments [packages/eve/Dockerfile:1-43](), [.github/workflows/container.yml:80-183]().

- The Docker build process leverages Buildx for multi-platform builds and uses layer caching to speed up rebuilds. Artifacts are pushed to both the GitHub Container Registry (GHCR) and Vercel Container Registry (VCR) with OIDC authentication for secure automated builds [`.github/workflows/release.yml:50-160`()].

- The `.dockerignore` and `.vercelignore` files optimize container and production deploy size by excluding unnecessary source files.

- A typical deployment workflow involves building Eve artifacts using `eve build` (which invokes `.output` directory production bundles), deploying containers to registries, and running fixture tests in Vercel preview deployments through `vc deploy --prebuilt` commands in the CI pipeline [`.github/workflows/e2e-vercel.yml:138-162`()].

The diagram below describes the relationship between build tools, generated artifacts, and deployment targets:

```mermaid
graph LR
  subgraph "Build Phase"
    EveBuild["eve build"]
    DockerBuild["docker buildx build (packages/eve/Dockerfile)"]
    ChangesetPublish["changeset publish"]
  end

  subgraph "Artifacts"
    ContainerImage["VCR / GHCR Docker Image"]
    NitroDist[".output / dist bundles"]
    NpmPackages["npm Packages (eve, extensions)"]
  end

  subgraph "Deployment & Consumption"
    VercelDeploy["Vercel Project/Preview Deployments"]
    Sandbox["Eve Sandbox Container Runtime"]
    UserInit["User-facing: `npx eve init` & apps"]
  end

  DockerBuild --> ContainerImage
  EveBuild --> NitroDist
  ChangesetPublish --> NpmPackages
  ContainerImage --> Sandbox
  NitroDist --> VercelDeploy
  NpmPackages --> UserInit
```

This architecture enables robust deployments ranging from local Docker-based hosting to fully managed Vercel serverless environments.

For deployment guidelines and image optimization strategies, see [Containerization & Self-Hosting](#8.4).

---

## Summary

The Eve framework’s infrastructure and CI/CD systems provide a comprehensive foundation for:

- Managing multiple packages and applications with strict dependency alignment and tooling consistency.

- Validating code correctness, documentation, bundle, and container sizes via specialized GitHub Actions workflows.

- Automating versioning, changelog generation, and publishing of npm packages and container images through Changesets and integrated workflows.

- Supporting both cloud-targeted (Vercel) and containerized self-hosting deployment options with clear artifact workflows.

Explore the linked child pages for detailed insights into each of these critical system areas:

- [Monorepo Tooling](#8.1)
- [CI Workflows](#8.2)
- [Release & Versioning](#8.3)
- [Containerization & Self-Hosting](#8.4)

---

**Sources:**  
- [package.json:1-51]()  
- [package.json:5-46]()  
- [.syncpackrc.json:1-94]()  
- [.github/workflows/ci.yml:1-171]()  
- [.github/workflows/e2e-local.yml:1-170]()  
- [.github/workflows/e2e-vercel.yml:1-162]()  
- [.github/workflows/release.yml:20-167]()  
- [.github/workflows/container.yml:80-183]()  
- [scripts/materialize-registry-release-requirements.mjs:1-67]()

---

# Page: Monorepo Tooling

# Monorepo Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.syncpackrc.json](.syncpackrc.json)
- [NOTICE](NOTICE)
- [packages/eve-buzz-acp-adapter/CHANGELOG.md](packages/eve-buzz-acp-adapter/CHANGELOG.md)
- [packages/eve-buzz-acp-adapter/package.json](packages/eve-buzz-acp-adapter/package.json)
- [packages/eve-self-modification/CHANGELOG.md](packages/eve-self-modification/CHANGELOG.md)
- [packages/eve-self-modification/package.json](packages/eve-self-modification/package.json)
- [packages/eve/CHANGELOG.md](packages/eve/CHANGELOG.md)
- [packages/eve/bin/eve.js](packages/eve/bin/eve.js)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/scripts/build-rolldown.mjs](packages/eve/scripts/build-rolldown.mjs)
- [packages/eve/scripts/vendor-compiled.mjs](packages/eve/scripts/vendor-compiled.mjs)
- [packages/eve/scripts/vendor-compiled/@ai-sdk/code-mode.mjs](packages/eve/scripts/vendor-compiled/@ai-sdk/code-mode.mjs)
- [packages/eve/scripts/vendor-compiled/@eve/catalog.mjs](packages/eve/scripts/vendor-compiled/@eve/catalog.mjs)
- [packages/eve/scripts/vendor-compiled/@vercel/sandbox.mjs](packages/eve/scripts/vendor-compiled/@vercel/sandbox.mjs)
- [packages/eve/scripts/vendor-compiled/_shared.mjs](packages/eve/scripts/vendor-compiled/_shared.mjs)
- [packages/eve/scripts/vendor-compiled/index.mjs](packages/eve/scripts/vendor-compiled/index.mjs)
- [packages/eve/src/execution/sandbox/shell-quote.ts](packages/eve/src/execution/sandbox/shell-quote.ts)
- [packages/eve/src/internal/authored-package-boundary.test.ts](packages/eve/src/internal/authored-package-boundary.test.ts)
- [packages/eve/src/internal/authored-package-boundary.ts](packages/eve/src/internal/authored-package-boundary.ts)
- [packages/eve/src/internal/vercel/build-command.ts](packages/eve/src/internal/vercel/build-command.ts)
- [packages/eve/src/public/channels/github/checkout.ts](packages/eve/src/public/channels/github/checkout.ts)
- [packages/eve/src/public/sandbox/vercel.ts](packages/eve/src/public/sandbox/vercel.ts)
- [packages/eve/src/self-modification/git-workspace.test.ts](packages/eve/src/self-modification/git-workspace.test.ts)
- [packages/eve/src/self-modification/git-workspace.ts](packages/eve/src/self-modification/git-workspace.ts)
- [packages/eve/src/self-modification/git.ts](packages/eve/src/self-modification/git.ts)
- [packages/eve/src/self-modification/network-policy.ts](packages/eve/src/self-modification/network-policy.ts)
- [packages/eve/src/setup/scaffold/channels-catalog.test.ts](packages/eve/src/setup/scaffold/channels-catalog.test.ts)
- [packages/eve/src/setup/scaffold/channels-catalog.ts](packages/eve/src/setup/scaffold/channels-catalog.ts)
- [packages/eve/src/setup/scaffold/connections/catalog.test.ts](packages/eve/src/setup/scaffold/connections/catalog.test.ts)
- [packages/eve/src/setup/scaffold/connections/catalog.ts](packages/eve/src/setup/scaffold/connections/catalog.ts)
- [packages/eve/src/setup/scaffold/update/connections.integration.test.ts](packages/eve/src/setup/scaffold/update/connections.integration.test.ts)
- [packages/eve/src/shared/git.test.ts](packages/eve/src/shared/git.test.ts)
- [packages/eve/src/shared/sandbox-network-policy.ts](packages/eve/src/shared/sandbox-network-policy.ts)
- [packages/eve/src/shared/shell-quote.ts](packages/eve/src/shared/shell-quote.ts)
- [packages/eve/test/bin-bootstrap.test.ts](packages/eve/test/bin-bootstrap.test.ts)
- [packages/eve/test/scenarios/compiled-vendor-assets.scenario.test.ts](packages/eve/test/scenarios/compiled-vendor-assets.scenario.test.ts)
- [scripts/assert-changeset-publish-packages.mjs](scripts/assert-changeset-publish-packages.mjs)
- [scripts/guard-invariants.mjs](scripts/guard-invariants.mjs)

</details>



The Eve repository is organized as a high-performance TypeScript monorepo managed by `pnpm` and `Turborepo`. The tooling stack is selected for speed and consistency, utilizing Rust-based tools like `oxlint` and `oxfmt` for nearly instantaneous linting and formatting across the codebase.

## Workspace Management

Eve uses `pnpm` workspaces to manage dependencies and internal package linking. Node.js versioning is strictly enforced to ensure environment parity across developer machines and CI runners.

### Node Version Pinning
The repository pins the Node.js version to `>=24` via `.nvmrc` [`.nvmrc:1-1`]() and is reflected in the package `engines` field in `packages/eve/package.json` and companion packages [packages/eve/package.json:71-73](). This ensures all developers and CI environments run compatible Node.js releases:

```text
node >= 24
```

The precise pnpm version used is pinned in `package.json` under `packageManager`:

```json
"packageManager": "pnpm@7.29.0"
```

### Workspace Structure and Scope
The workspace encompasses multiple directories and packages, reflecting Eve's multi-package architecture:

| Directory / Package                   | Purpose                                                                                     |
|-------------------------------------|---------------------------------------------------------------------------------------------|
| `packages/eve`                      | The core Eve framework package and CLI binary [packages/eve/package.json:2-43]()          |
| `packages/eve-buzz-acp-adapter`     | Buzz ACP compatibility adapter [packages/eve-buzz-acp-adapter/package.json:2-51]()         |
| `packages/eve-self-modification`    | The self-modification extension entrypoint [packages/eve-self-modification/package.json:2-80]() |
| `apps/docs`                         | The documentation site and integrations gallery                                            |
| `e2e/fixtures/`                    | End-to-end test agents and fixtures                                                        |

This workspace layout uses pnpm's `workspace:*` protocol liberally for intra-monorepo package dependencies to guarantee consistent linking and upgrading policies [package.json:36-38]().

### Dependency Version Alignment with Syncpack
Eve employs `syncpack` to mechanically enforce version alignment and prevent dependency drift across the workspace workspace. The `.syncpackrc.json` configuration declares multiple version groups and policies:

- Peer dependencies like `eve` in extensions are ignored for strict version checks.
- Workspace packages use `workspace:*` pins for their internal dependencies.
- Some key dev dependencies such as `typescript` are pinned exactly for selected projects.
- Shared third-party libraries enforce the `catalog:` protocol and aligned versions.

The syncpack commands exposed:

| Script Command      | Description                           |
|---------------------|-------------------------------------|
| `pnpm check:deps`   | Runs `syncpack lint` to detect mismatches. |
| `pnpm fix:deps`     | Runs `syncpack fix-mismatches` and `syncpack format`. |

The overall configuration is found in `.syncpackrc.json` [`.syncpackrc.json:1-94`]():

```json
{
  "versionGroups": [
    {
      "dependencies": ["eve-*", "eve"],
      "pinVersion": "workspace:*"
    },
    {
      "dependencies": ["typescript"],
      "pinVersion": "6.0.3",
      "packages": ["eve-docs", "framework-next", "..."]
    },
    {
      "policy": "catalog",
      "dependencies": ["next", "react", "typescript", "vitest", "zod"],
      "dependencyTypes": ["dev", "prod", "peer"]
    }
    // Other groups and ignores...
  ]
}
```

---

## Linting and Formatting

Eve leverages the **Oxc** ecosystem for code quality enforcement, chosen for its speed over traditional ESLint/Prettier setups.

### Configuration Details
- **Linter**: `oxlint` runs linting with autofix (`pnpm lint`) [package.json:21-25]() and enforces consistency rules.
- **Formatter**: `oxfmt` handles code formatting (`pnpm fmt`) [package.json:21-21]().
- **Git Hook Integration**: `simple-git-hooks` is configured to run `scripts/pre-commit-fmt.mjs` on every commit to ensure code format compliance pre-commit [package.json:51]().

### Developer Experience
For editor integration, Eve provides first-class support for the new **Zed** editor via `.zed/settings.json` (not shown in the source content but mentioned in docs). Zed uses the fast Rust-backed tooling:

- Runs `oxlint` with `safe_fix` on typing.
- Runs `oxfmt` on save for instant feedback on formatting.

This setup dramatically reduces developer feedback loops during authoring.

---

## Syncpack Dependency Alignment

Syncpack is configured with a detailed `.syncpackrc.json`. This file defines how dependency versions are muscled into alignment across the workspace, using version groups, pinning policies, and exception lists.

Key groups include:

- Workspace packages (`eve-*`, `eve`) must use the `workspace:*` protocol for dependencies.
- Some packages pin `typescript` at a strict version `6.0.3` across multiple subprojects.
- Peer dependencies and packages like `next` and `react` have broad peer version ranges controlled but ignored by syncpack for strict alignment.
- External published dependency references are enforced to use the `catalog:` protocol for source consistency.

These rules prevent version drifts causing hard-to-debug runtime or type incompatibilities.

---

## Scripts Directory Utilities

The `scripts/` directory hosts a suite of tooling utilities integral to maintaining code quality, release correctness, and package artifacts.

### `guard-invariants.mjs`
This script enforces critical framework code invariants mechanically. It is designed with rule IDs, each guarding a concrete architectural principle. Key enforced rules include:

| Rule | Description                                               |
|-------|----------------------------------------------------------|
| 9     | No symlinks anywhere in the repository                   |
| 13    | No spread-ternary object composition                      |
| 15    | No `@workflow/*` imports in `src/channel`, `src/harness`, or `src/tracing` |
| 19    | Single `AsyncLocalStorage` instance enforcing `EveContext` flow |
| 21    | No authored `name:` fields in `define*` calls in authored source (identity via path) |
| 28    | Import layering for scaffold code                         |
| 33    | Workflow runtime imports must pass through facade         |
| 36    | Extension capability epochs must have hedged API metadata  |

Violations print detailed error messages with guidance. The guards consult a `guard-invariants-baseline.json` which ratchets current violations, only allowing fixes to reduce the count [scripts/guard-invariants.mjs:1-105]().

### Documentation and Registry Validation Guards
Several scripts help ensure docs and registry coherence:

- `pnpm docs:check`: Runs snippet, frontmatter, and MDX validation scripts [package.json:19-19]().
- `validate-public-registry-requirements.mjs`: Validates that the published registry data does not mandate Eve versions that aren't public yet [scripts/validate-public-registry-requirements.mjs:29-55]().
- Rule 32 ensures Markdown files in the `research/` directory contain required frontmatter fields `issue`, `status`, and `last_updated` [scripts/guard-invariants.mjs:75-79]().

### Release Registry Materialization
The script `materialize-registry-release-requirements.mjs` merges staged Eve version requirements into the persisted registry (`registry.json`) during release and cleans up the staging sidecar [scripts/materialize-registry-release-requirements.mjs:38-65]().

---

## Vendor-Compiled Assets

Eve bundles external dependencies and submodules into a single, flat "compiled vendor" tree for runtime efficiency and distribution correctness.

The public entrypoint `scripts/vendor-compiled/index.mjs` aggregates per-package bundling configs and modules [packages/eve/scripts/vendor-compiled/index.mjs:1-111](). This imports a curated list of packages that Eve re-bundles, including but not limited to:

- Core AI SDKs: `anthropic`, `openai`, `google`, `mcp`, `otel`
- Workflow packages: `workflow-core`, `workflow-world`, `workflow-builders`, `workflow-errors`
- Chat Adapters: `slack`, `twilio`, `state-memory`, `chat`
- Vercel platform helpers: `vercel-blob`, `vercel-oidc`, `vercel-sandbox`
- Utility libraries: `zod`, `jose`, `semver`, `marked`, `picocolors`, `typescript`, `jsonc-parser`

These compiled assets are generated through Nitro/Rolldown bundling powered by scripts in `scripts/vendor-compiled/`, which supports declaration copying, type emission, and source rewrite rules [packages/eve/scripts/vendor-compiled/_shared.mjs:1-160]().

This mechanism minimizes runtime dependency loading errors and maximizes type safety by shipping vetted `.d.ts` typings alongside bundled JS assets.

---

## Package Boundary Plugins

Eve's build process uses custom Rollup plugins in `src/internal/authored-package-boundary.ts` to enforce package import boundaries:

- `createGenerationPackageBoundaryPlugin` ensures authored code's imports resolve and remain portable, blocking out-of-bound imports and resolving private `#shared/*` modules [packages/eve/src/internal/authored-package-boundary.ts:42-85]().
- `createRuntimeLoaderPackageBoundaryPlugin` binds runtime imports to the installed Eve package, mapping `#` imports to dist outputs, allowing node_modules imports to remain external [packages/eve/src/internal/authored-package-boundary.ts:86-186]().

Tests verify these plugins catch boundary violations and resolve imports correctly [packages/eve/src/internal/authored-package-boundary.test.ts:1-170]().

---

## System Diagrams

### Monorepo Natural Language to Code Entity Association

```mermaid
graph TD
    subgraph "Workspace_Management"
        PNPM["pnpm workspace"]
        TURBO["Turborepo"]
        NODE_VER["Node.js >=24 (.nvmrc & engines)"]
        SYNC["syncpack alignment"]
    end

    subgraph "Code_Packages"
        EVE["packages/eve"]
        EVE_SELF["packages/eve-self-modification"]
        EVE_BUZZ["packages/eve-buzz-acp-adapter"]
        APPS["apps/ (docs, fixtures, templates)"]
        E2E["e2e/fixtures"]
    end

    PNPM --> EVE
    PNPM --> EVE_SELF
    PNPM --> EVE_BUZZ
    PNPM --> APPS
    PNPM --> E2E

    TURBO --> PNPM
    NODE_VER --> EVE
    SYNC --> EVE
```

### Invariants Guarding Code Architecture

```mermaid
graph TD
    subgraph "Guard_Invariant_Scripts" ["scripts/guard-invariants.mjs"]
        RULE9["Rule 9: No Symlinks"]
        RULE15["Rule 15: No @workflow/* in channel/harness/tracing"]
        RULE21["Rule 21: No authored 'name:' in define* calls"]
        RULE28["Rule 28: Scaffold import layering"]
        RULE33["Rule 33: Runtime imports facade"]
        RULE36["Rule 36: Extension capabilities contract"]
    end

    subgraph "Framework_Code_Locations"
        CHANNELS["src/channel/**"]
        HARNESS["src/harness/**"]
        TRACING["src/tracing/**"]
        SCAFFOLD["packages/eve/src/setup/scaffold/**"]
        RUNTIME_FACADE["src/internal/workflow/runtime.ts"]
        EXTENSION_CAP["packages/eve-self-modification"]
    end

    RULE15 -. Blocks .-> CHANNELS
    RULE15 -. Blocks .-> HARNESS
    RULE15 -. Blocks .-> TRACING
    RULE21 -. Rejects names in .-> SCAFFOLD
    RULE28 -. Limits imports in .-> SCAFFOLD
    RULE33 -. Requires facade .-> RUNTIME_FACADE
    RULE36 -. Applies to .-> EXTENSION_CAP
```

---

This tooling setup underpins Eve's robust, consistent developer experience and release engineering at scale.

**Sources:**  
[.nvmrc:1-1](), [package.json:2-51](), [.syncpackrc.json:1-94](),  
[packages/eve/scripts/guard-invariants.mjs:1-105](),  
[packages/eve/scripts/validate-public-registry-requirements.mjs:29-55](),  
[packages/eve/scripts/materialize-registry-release-requirements.mjs:38-65](),  
[packages/eve/scripts/vendor-compiled/index.mjs:1-111](),  
[packages/eve/scripts/vendor-compiled/_shared.mjs:1-160](),  
[packages/eve/src/internal/authored-package-boundary.ts:1-186](),  
[packages/eve/src/internal/authored-package-boundary.test.ts:1-170](),  
[packages/eve-buzz-acp-adapter/package.json:2-51](),  
[packages/eve-self-modification/package.json:2-80]()

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/discover-e2e-fixtures.mjs](.github/scripts/discover-e2e-fixtures.mjs)
- [.github/scripts/discover-e2e-fixtures.test.mjs](.github/scripts/discover-e2e-fixtures.test.mjs)
- [.github/workflows/bundle-analysis.yml](.github/workflows/bundle-analysis.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-image-size-analysis.yml](.github/workflows/docker-image-size-analysis.yml)
- [.github/workflows/e2e-local.yml](.github/workflows/e2e-local.yml)
- [.github/workflows/e2e-postgres.yml](.github/workflows/e2e-postgres.yml)
- [.github/workflows/e2e-vercel.yml](.github/workflows/e2e-vercel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/agent-prompt-cache/agent/agent.ts](e2e/fixtures/agent-prompt-cache/agent/agent.ts)
- [e2e/fixtures/agent-prompt-cache/agent/instructions.md](e2e/fixtures/agent-prompt-cache/agent/instructions.md)
- [e2e/fixtures/agent-prompt-cache/evals/evals.config.ts](e2e/fixtures/agent-prompt-cache/evals/evals.config.ts)
- [e2e/fixtures/agent-prompt-cache/package.json](e2e/fixtures/agent-prompt-cache/package.json)
- [e2e/fixtures/agent-prompt-cache/tsconfig.json](e2e/fixtures/agent-prompt-cache/tsconfig.json)
- [e2e/fixtures/agent-self-modification/.gitignore](e2e/fixtures/agent-self-modification/.gitignore)
- [e2e/fixtures/agent-self-modification/.vercelignore](e2e/fixtures/agent-self-modification/.vercelignore)
- [e2e/fixtures/agent-self-modification/agent/agent.ts](e2e/fixtures/agent-self-modification/agent/agent.ts)
- [e2e/fixtures/agent-self-modification/agent/channels/eve.ts](e2e/fixtures/agent-self-modification/agent/channels/eve.ts)
- [e2e/fixtures/agent-self-modification/agent/instructions.md](e2e/fixtures/agent-self-modification/agent/instructions.md)
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts](e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts)
- [package.json](package.json)
- [packages/eve/.dockerignore](packages/eve/.dockerignore)
- [packages/eve/Dockerfile](packages/eve/Dockerfile)
- [packages/eve/src/execution/sandbox/bindings/docker-options.test.ts](packages/eve/src/execution/sandbox/bindings/docker-options.test.ts)
- [packages/eve/src/execution/sandbox/bindings/docker-options.ts](packages/eve/src/execution/sandbox/bindings/docker-options.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-network.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-network.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-options.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-options.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox.test.ts](packages/eve/src/execution/sandbox/bindings/microsandbox.test.ts)
- [packages/eve/src/harness/prompt-cache-accounting.test.ts](packages/eve/src/harness/prompt-cache-accounting.test.ts)
- [scripts/docker-image-size-budget.mjs](scripts/docker-image-size-budget.mjs)
- [scripts/docker-image-size-report.mjs](scripts/docker-image-size-report.mjs)

</details>



The Eve repository utilizes GitHub Actions workflows to automate building, testing, verifying, analyzing, and releasing the entire monorepo. These workflows orchestrate linting, typechecking, unit/integration/scenario/TUI tests, bundle and docker image size analysis, end-to-end (E2E) test executions (local, Vercel, and Postgres worlds), fixture discovery, and the release pipeline.

This page documents the technical details of each workflow, explaining their implementation, data flow, and integration points within the codebase.

---

## Main CI Pipeline

This primary workflow enforces code correctness and hygiene across all pull requests and pushes to the `main` branch. It emphasizes linting, type assurance, and diverse test suites.

### Jobs and Responsibilities

- **lint**: Performs code linting via `pnpm lint`, enforces dependency version synchronization with `pnpm check:deps`, guards against accidental committed test fixtures (`pnpm guard:fixtures`), verifies mechanical invariants (`pnpm guard:invariants`), and validates documentation frontmatter with `pnpm docs:check`.

- **typecheck**: Verifies TypeScript types by running `pnpm typecheck` for all packages.

- **test-unit**: Executes unit tests in the `eve` package and other packages, ensuring core code correctness with `pnpm test:unit`.

- **test-integration**: Runs integration tests on matrix OSes (`ubuntu-latest` and `windows-latest`), verifying cross-platform behavior.

- **test-scenario**: Runs higher-level scenario tests, including environment setup with Bun (a JavaScript runtime), followed by scenario test execution.

- **test-templates**: Checks templates against the packed eve package to ensure compatibility (`pnpm check:templates`).

- **test-tui**: Smoke-tests the interactive Terminal UI (TUI) using `pnpm test:tui`, leveraging the `AI_GATEWAY_API_KEY` secret for live-model integration.

- **test-dev-windows**: Disabled currently, designed to run `eve dev` scenarios on Windows.

### Workflow Data Flow

Each job checks out the source code, installs dependencies using pnpm with caching, sets up Node.js using `.nvmrc` version, and finally runs the designated commands.

This workflow guards the repository health comprehensively before merges.

---

## Bundle Analysis Workflow

Eve maintains strict enforcement of bundle size limits to prevent regression in deployment artifact size or runtime cost.

### Key Steps and Behavior

- Creates a baseline git worktree at the `main` branch tip to generate a baseline bundle report by building fixture agents (e.g., `weather-agent`) with `pnpm`.

- Runs `scripts/nitro-bundle-report-budget.mjs` to compare the current PR's bundle report with baseline data, checking size limits against predefined budgets.

- Supports label-driven acknowledgment of bundle warnings with the `acknowledge-bundle-warning` GitHub label. This label disables failure status but is automatically removed on new commits to ensure repeated evaluation.

- Generates build profiling data and produces detailed build artifact size reports using `scripts/build-profile-report.mjs` and the `ApplicationBuildProfile` system.

This workflow imposes size discipline, providing early feedback on bundle expansions.

---

## End-to-End (E2E) Testing

Eve's E2E coverage uses fixture-owned `eve eval` runs, split across multiple workflows to isolate model-dependent flakiness and infrastructure stability.

### Fixture Discovery

Across all E2E matrix workflows, a dedicated job (`discover-fixtures`) runs the Node.js script `.github/scripts/discover-e2e-fixtures.mjs`. This script:

- Scans the filesystem roots `e2e/fixtures` and `apps/fixtures` for fixture directories containing an `evals/` subdirectory.

- Reads `package.json` metadata for e2e settings like `modelMatrix`, `additionalModels`, `optionalModels`, and selected `worlds`.

- Validates and returns multiple JSON matrices:

  - `model_matrix`: Used in the local E2E workflow, it includes fixture paths paired with real model identifiers. Fixtures marked `"full"` run against every model; others run once on the default.

  - `world_matrix_<world>`: Used in the world-specific E2E workflows (e.g., vercel, postgres), this matrix includes fixtures for a particular simulated environment, running with mock models (`EVE_E2E_MODEL=mock`).

The fixture discovery enables dynamic, data-driven E2E matrix jobs.

### Local E2E (`.github/workflows/e2e-local.yml`)

- Triggered on pull requests.

- Runs all relevant fixtures against real model providers via the AI gateway (`AI_GATEWAY_API_KEY`).

- Steps per matrix job:

  - Checkout code and install dependencies.

  - Build the `eve` package fully, including extensions used by fixtures.

  - Stage extension fixtures as dist-only by renaming sources, ensuring compiled artifacts are loaded.

  - Run fixture evals with `pnpm exec eve eval --strict`.

  - Capture workflow event orderings on failure.

  - Upload test artifacts including JUnit XML reports, event captures, and agent traces.

- Uses a "changes" job to determine if e2e-related files changed in the PR; matrix jobs skip if no relevant files changed, marking the status check as passed quickly.

### Vercel E2E (`.github/workflows/e2e-vercel.yml`)

- Also runs on pull requests with relevant code changes.

- Fixtures deploy to a single shared Vercel project.

- Deploys the agent via `vc deploy --prebuilt` for each fixture.

- After deployment, runs `eve eval --strict --url <deployment>` against the live URL enforcing durability and streaming correctness in a cloud environment.

- Uses only the deterministic mock model (`EVE_E2E_MODEL=mock`) to remove flakiness from live model behavior.

- Supports a "redeploy" tag for tests related to redeployment semantics.

### Postgres E2E

- (Not shown fully here but similarly structured, deploys and tests fixtures using a Postgres-backed workflow world.)

### Natural Language to Code Entity Mapping: E2E

```mermaid
graph TD
    subgraph "Natural Language: Testing Goals"
        A["Verify Sandbox Glob Pattern Tests"]
        B["Verify Sandbox Grep Behavior"]
        C["Verify E2E Local Runs (Real Models)"]
        D["Verify E2E Vercel Runs (Mock Models)"]
    end

    subgraph "Code Entity Space: Implementation Detail"
        E[executeGlobOnSandbox]
        F[executeGrepOnSandbox]
        G[.github/workflows/e2e-local.yml]
        H[.github/scripts/discover-e2e-fixtures.mjs]
        I[.github/workflows/e2e-vercel.yml]
    end

    A --> E
    B --> F
    C --> G
    D --> I

    G --> H
    I --> H
    E --> ripgrepIsAvailable
    F --> buildRipgrepCommand
```

---

## Containerization and Docker Image Size Analysis

Eve uses container images as sandbox environments for agents and CI tests.

### Dockerfile Overview ([packages/eve/Dockerfile])

- Based on Ubuntu 26.04.

- Installs essential tooling: `node` (v24), `pnpm`, Python3, `ripgrep`, git, and various utilities.

- Uses logic to download Node.js binaries depending on system architecture.

- Configures a non-root user `vercel-sandbox` for executing sandboxed commands.

- Sets up environment variables and working directory `/workspace`.

### Docker Image Size Analysis Workflow (`.github/workflows/docker-image-size-analysis.yml`)

- Triggered on pull requests affecting Dockerfile or dockerignore.

- Builds a baseline image from `main` branch using a git worktree.

- Builds the current image for the PR.

- Captures image sizes via `docker image inspect`.

- Runs a budget check with `scripts/docker-image-size-budget.mjs`.

- Validates permissions inside the container to ensure sandbox user is properly configured.

- Uploads a markdown report as a GitHub artifact and updates or posts a comment on the PR with detailed size changes.

- Uses GitHub concurrency groups and caching to optimize build times.

---

## Release Workflow

The release process is automated and uses Changesets [https://github.com/changesets/changesets].

### Implementation Highlights (`.github/workflows/release.yml`)

- Triggered on pushes to the `main` branch and manually via the workflow_dispatch event.

- Runs with `cancel-in-progress: false` to avoid corrupting partial publishing.

- Checks out full git history (unshallow clone) for proper Changeset operation.

- Installs dependencies and builds the entire monorepo to get ready for publication.

- Determines version tags from `packages/eve/package.json`.

- Authenticates with GitHub and Vercel container registries (GHCR and VCR).

- Checks if container images for the current version already exist; skips building and pushing if so.

- Builds and publishes container images targeting multiple platforms (amd64 and arm64).

- Runs the `changeset publish` command to publish npm packages.

### Release Pipeline and Image Management

The workflow includes careful handling of image builds and caching, image metadata labels, and cross-platform tags.

---

## CI Workflows Summary

| Workflow              | Trigger                 | Major Tasks & Commands                            | Notes                                    |
|-----------------------|-------------------------|-------------------------------------------------|------------------------------------------|
| **Main CI**           | Push/PR on `main`       | lint, typecheck, unit/integration/scenario/TUI  | Broad code correctness and hygiene       |
| **Bundle Analysis**   | PR involving `packages/eve` | `nitro-bundle-report-budget.mjs`                | Enforces bundle size budgets             |
| **E2E Local**         | PR with changes in fixtures | `eve eval --strict` (real models)                | Model-suite tests, deterministic         |
| **E2E Vercel**        | PR with changes in fixtures | deploy fixtures & run `eve eval` (mock model)    | Infrastructure and streaming correctness |
| **Docker Image Analysis** | PR on Dockerfile-related | Build and compare Docker images, size report     | Prevent regressions in sandbox image     |
| **Release**           | Push on `main`           | Build, publish images, Changesets publish        | Monorepo release and container image push|

---

## Code and Data Flow Diagrams Bridging Concepts to Code Entities

### Natural Language "CI Pipeline Concept" to GitHub Actions Files

```mermaid
graph LR
  "Main CI Pipeline" --> ".github/workflows/ci.yml"
  "Bundle Analysis" --> ".github/workflows/bundle-analysis.yml"
  "E2E Local Tests" --> ".github/workflows/e2e-local.yml"
  "E2E Vercel Tests" --> ".github/workflows/e2e-vercel.yml"
  "Docker Image Size Analysis" --> ".github/workflows/docker-image-size-analysis.yml"
  "Release Process" --> ".github/workflows/release.yml"
```

### System Names to Key Code Entities for E2E

```mermaid
graph TD
  "Fixture Discovery" --> [".github/scripts/discover-e2e-fixtures.mjs"]

  "Matrix Model Selection" --> ["model_matrix"]

  "E2E Local Evaluation" --> [".github/workflows/e2e-local.yml"]
  "E2E Vercel Evaluation" --> [".github/workflows/e2e-vercel.yml"]

  [".github/scripts/discover-e2e-fixtures.mjs"] --> [".github/workflows/e2e-local.yml"]
  [".github/scripts/discover-e2e-fixtures.mjs"] --> [".github/workflows/e2e-vercel.yml"]
```

---

# Summary

Eve’s continuous integration ecosystem is comprehensive, running multiple deeply integrated workflows in GitHub Actions to maintain code quality, enforce performance budgets, validate runtime behavior in various environments, and automate delivery pipelines.

This design facilitates high confidence in code changes, prevents regressions, and ensures durable, performant agent deployments.

---

**Sources:**  
- [.github/workflows/ci.yml:1-180]()  
- [.github/workflows/bundle-analysis.yml:19-165]()  
- [.github/workflows/e2e-local.yml:1-173]()  
- [.github/workflows/e2e-vercel.yml:1-162]()  
- [.github/workflows/docker-image-size-analysis.yml:1-176]()  
- [.github/workflows/release.yml:1-167]()  
- [.github/scripts/discover-e2e-fixtures.mjs:1-171]()  
- [packages/eve/Dockerfile:1-102]()  
- [e2e/README.md:1-158]()  
- [e2e/fixtures/agent-tools-sandbox/evals/sandbox/redeploy.eval.ts:1-163]()

---

# Page: Release & Versioning

# Release & Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.syncpackrc.json](.syncpackrc.json)
- [apps/package-artifacts/README.md](apps/package-artifacts/README.md)
- [apps/package-artifacts/api/package.js](apps/package-artifacts/api/package.js)
- [apps/package-artifacts/api/package.test.mjs](apps/package-artifacts/api/package.test.mjs)
- [apps/package-artifacts/lib/deployment-target.mjs](apps/package-artifacts/lib/deployment-target.mjs)
- [apps/package-artifacts/lib/deployment-target.test.mjs](apps/package-artifacts/lib/deployment-target.test.mjs)
- [apps/package-artifacts/lib/package.mjs](apps/package-artifacts/lib/package.mjs)
- [apps/package-artifacts/lib/package.test.mjs](apps/package-artifacts/lib/package.test.mjs)
- [apps/package-artifacts/lib/publication-current.mjs](apps/package-artifacts/lib/publication-current.mjs)
- [apps/package-artifacts/lib/publication-current.test.mjs](apps/package-artifacts/lib/publication-current.test.mjs)
- [apps/package-artifacts/package.json](apps/package-artifacts/package.json)
- [apps/package-artifacts/scripts/build.mjs](apps/package-artifacts/scripts/build.mjs)
- [apps/package-artifacts/vercel.json](apps/package-artifacts/vercel.json)
- [packages/eve-buzz-acp-adapter/CHANGELOG.md](packages/eve-buzz-acp-adapter/CHANGELOG.md)
- [packages/eve-buzz-acp-adapter/package.json](packages/eve-buzz-acp-adapter/package.json)
- [packages/eve-self-modification/CHANGELOG.md](packages/eve-self-modification/CHANGELOG.md)
- [packages/eve-self-modification/package.json](packages/eve-self-modification/package.json)
- [packages/eve/CHANGELOG.md](packages/eve/CHANGELOG.md)
- [packages/eve/package.json](packages/eve/package.json)
- [packages/eve/scripts/stamp-version-tokens.mjs](packages/eve/scripts/stamp-version-tokens.mjs)
- [scripts/assert-changeset-publish-packages.mjs](scripts/assert-changeset-publish-packages.mjs)

</details>



The Eve framework implements a comprehensive release and versioning system centered around **Changesets**, combined with a robust package artifact publication and GitHub Actions workflows. This page details the implementation and data flow of the Changesets-based pipeline, version token stamping, package artifacts publication, publish allowlist enforcement, and the automated release workflow.

---

## 1. Changesets-Based Release Pipeline

Eve uses [Changesets](https://github.com/changesets/changesets) to manage semantic versioning, changelog generation, and package publishing across its monorepo. This system enables coordinated version bumps and changelog updates for all packages and workspaces.

### Key CLI Scripts

Several NPM scripts related to versioning and release are defined in the root `package.json`:

| Script | Command | Purpose |
|--------|---------|---------|
| `changeset` | `changeset` | Interactive CLI for creating changesets. Authors run this locally to generate version bump proposals. |
| `version-packages` | `changeset version && node ./scripts/materialize-registry-release-requirements.mjs` | Applies version bumps and changelog updates; materializes staged registry requirements based on the new Eve version. |
| `release` | `pnpm build && node ./scripts/assert-changeset-publish-packages.mjs && changeset publish` | Builds all packages, verifies publish allowlist constraints, and publishes packages to npm. |

These scripts invoke Changesets utilities for version bumping and publishing, with additional custom logic for Eve's registry and publishing constraints [package.json:14-37]().

### Registry Staging & Materialization

Eve maintains a public registry of integration items (tools, channels, etc.) under `apps/docs/registry.json`. To ensure registry items do not refer to an Eve version that is not yet published, Eve employs a soft-staging approach:

- The `scripts/validate-public-registry-requirements.mjs` script verifies no item requires an Eve version greater than the current published version [scripts/validate-public-registry-requirements.mjs:29-55]().

- Items requiring the *next* unreleased Eve version are placed temporarily in `apps/docs/registry.staged-requirements.json` [scripts/materialize-registry-release-requirements.mjs:5]().

- During the `version-packages` step, the script `materializeRegistryReleaseRequirements` moves these staged items into the primary registry and stamps them with the just-calculated next Eve version [scripts/materialize-registry-release-requirements.mjs:13-36]().

This decouples registry item version enforcement from the main published registry state, facilitating orderly public releases aligned with Eve version increments.

---

## 2. Publish Allowlist Enforcement

The script `assert-changeset-publish-packages.mjs` enforces a publish allowlist—a guardrail ensuring only sanctioned packages are published on release. This helps protect the registry integrity and controls scope of published packages. It runs as part of the `release` script prior to invoking `changeset publish` to avoid accidental publication of unauthorized packages [package.json:34]().

---

## 3. Version Token Stamping

Eve stamps packages with build- and source-linked version tokens following a stable but unique format that combines the semver version and a slice of the commit SHA.

The package version is computed using several helpers located in `apps/package-artifacts/lib/package.mjs`:

- `packageVersion(stableVersion, sourceSha, channel)`:  
  Produces a version string combining the base semver version, the release channel (`main` or `git`), and the first 16 chars of the commit SHA.  
  Example: `0.33.0+main.aaaaaaaaaaaaaaaa` [apps/package-artifacts/lib/package.mjs:26-30]()

- `preparePackageJson(packageJson, sourceSha, channel)`:  
  Returns a new package.json object with the `version` property set using `packageVersion`, without mutating the original [apps/package-artifacts/lib/package.mjs:32-34]().

This stamping occurs dynamically during package packaging to produce traceable, immutable artifacts linked back to git commits.

---

## 4. The `apps/package-artifacts` Publication Service

The `apps/package-artifacts` workspace builds and serves versioned Eve package tarballs on a private Vercel Blob store with OIDC authentication. It provides immutable per-commit artifacts alongside mutable pointers for branches and PRs.

### Features

- **Immutable Artifacts:** Stored under `packages/<sha>/eve.tgz`, immutable tarballs tagged by exact commit SHA [lib/package.mjs:5-11]().
- **Mutable Pointers:** Lightweight JSON manifest files under `packages/refs/main.json` and `packages/refs/pr/<number>.json` that point to immutable artifacts, enabling latest-version resolution [lib/package.mjs:13-17]().
- **HTTPS-only URLs:** Enforce secure URLs for artifact downloads to maintain supply chain security [lib/package.mjs:18-24]().

### Publishing Process

The `build.mjs` script orchestrates the publication:

1. Reads and prepares the `package.json`, stamping the version token.
2. Packs the Eve package to a tarball.
3. Uploads the tarball to the Vercel Blob store at an immutable path.
4. Uploads a manifest JSON describing the artifact.
5. Updates mutable pointer manifests atomically with retries to maintain consistency.
6. Writes a user-facing landing page directing to latest artifacts.

It rejects publication if the commit SHA has already been published with differing contents, enforcing immutability [apps/package-artifacts/scripts/build.mjs:20-144]().

### Package Retrieval API

The API route in `apps/package-artifacts/api/package.js` serves package tarballs and manifests:

- Resolves branch or PR refs to the correct immutable artifact via pointer manifests.
- Redirects clients with HTTP 302 to immutable artifact URLs.
- Serves manifest metadata JSON on demand.
- Rejects invalid or insecure external redirect URIs [apps/package-artifacts/api/package.test.mjs]().

---

## 5. Release GitHub Actions Workflow

Eve's release process is fully automated via a GitHub Actions workflow (`.github/workflows/release.yml`) tied to pushes on the `main` branch.

### Workflow Steps and Features

- **Checkout Full History:** Uses `fetch-depth: 0` to enable the `changeset version` command to detect commit ancestry [release.yml:30]().

- **Environment Setup:** Installs pnpm and Node.js using the version pinned in `.nvmrc` for reproducibility [release.yml:33-40]().

- **Workspace Cleanup:** Removes stale Git temp packfiles prefixed by `.tmp-` prior to versioning to avoid `isomorphic-git` errors used internally by Changesets [release.yml:51-52]().

- **Changeset Action Configuration:**  
  - `versionCommand`: runs `pnpm version-packages`, bumping versions and materializing registry requirements.  
  - `publishCommand`: runs `pnpm release`, building and publishing packages.  
  - `commitMode`: 'github-api' to push version commits via GitHub's API [release.yml:57-59]().

- **Concurrency Control:** Uses `cancel-in-progress: false` to prevent cancelling runs mid-publish, avoiding partial publication states [release.yml:12]().

### Release Flow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Action (release.yml)
    participant CS as Changeset Action
    participant Script as materialize-registry-release-requirements.mjs
    participant NPM as npm Registry

    Dev->>Dev: "pnpm changeset" (create .md)
    Dev->>GH: Push to main
    GH->>CS: "version-packages" (version & registry update)
    CS->>Script: Update registry with staged requirements
    CS->>GH: Create/Update Release PR if needed
    Dev->>GH: Merge Release PR
    GH->>CS: "release" (build & publish)
    CS->>NPM: Publish packages
```

**Sources:** [.github/workflows/release.yml:1-62](), [package.json:14-37](), [scripts/materialize-registry-release-requirements.mjs:1-65]()

---

## 6. Summary Mermaid Diagrams

### Mapping Eve Release Pipeline Components

```mermaid
graph TD
  Changeset[Changeset CLI\n("pnpm changeset")]
  VersionScript[Version Script\n("pnpm version-packages")]
  PublishScript[Publish Script\n("pnpm release")]
  RegistryScript["materializeRegistryReleaseRequirements\n(scripts/materialize-registry-release-requirements.mjs)"]
  PublishAllowlist["assert-changeset-publish-packages.mjs"]
  PackageArtifacts["apps/package-artifacts\n(build & publication service)"]
  PackageJson["packages/eve/package.json"]
  GHWorkflow["GitHub Actions\n('.github/workflows/release.yml')"]
  NPM[npm Registry / Publishing]
  VercelBlob["Vercel Blob Store\n(package artifacts)"]

  Changeset --> GHWorkflow
  GHWorkflow --> VersionScript
  VersionScript --> RegistryScript
  VersionScript --> PackageJson
  GHWorkflow --> PublishScript
  PublishScript --> PublishAllowlist
  PublishScript --> NPM
  PublishScript --> PackageArtifacts
  PackageArtifacts --> VercelBlob
```

### Data Flow in Package Artifact Publication

```mermaid
sequenceDiagram
  participant BuildMJS as build.mjs (package-artifacts)
  participant VercelBlob as Vercel Blob Store
  participant PackageJson as packages/eve/package.json
  participant Registry as Package Registry

  BuildMJS->>PackageJson: Read and prepare package.json
  BuildMJS->>BuildMJS: Stamp version tokens based on git SHA
  BuildMJS->>BuildMJS: Pack tarball "eve.tgz"
  BuildMJS->>VercelBlob: Upload tarball (immutable path)
  BuildMJS->>VercelBlob: Upload manifest JSON
  BuildMJS->>VercelBlob: Update mutable pointers atomically
```

---

## Summary

The Eve project embraces modern and reproducible release practices:

- **Changesets** ensures semantic versioning and changelog automation across the monorepo.
- **Custom materialization of staged registry requirements** allows for careful version dependency management.
- **Publish allowlist enforcement** prevents unauthorized package publication.
- **Version tokens** embed precise git commit references into released packages.
- **The `apps/package-artifacts` workspace** builds and publishes immutable release artifacts to an OIDC-secured Vercel Blob store, serving both immutable per-commit tarballs and mutable pointers.
- **The GitHub Actions release workflow** integrates all above steps safely, with concurrency controls and environment cleanup.
  
This robust release & versioning infrastructure ensures consistent, traceable, and secure delivery of Eve packages.

---

**Sources:**  
- [package.json:14-37]()  
- [scripts/materialize-registry-release-requirements.mjs:1-65]()  
- [scripts/validate-public-registry-requirements.mjs:29-55]()  
- [apps/package-artifacts/scripts/build.mjs:1-178]()  
- [apps/package-artifacts/lib/package.mjs:1-34]()  
- [apps/package-artifacts/api/package.test.mjs:1-102]()  
- [.github/workflows/release.yml:1-62]()

---

# Page: Containerization & Self-Hosting

# Containerization & Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image-size-analysis.yml](.github/workflows/docker-image-size-analysis.yml)
- [docs/guides/deployment/vercel.mdx](docs/guides/deployment/vercel.mdx)
- [packages/eve/.dockerignore](packages/eve/.dockerignore)
- [packages/eve/Dockerfile](packages/eve/Dockerfile)
- [packages/eve/src/execution/sandbox/bindings/docker-options.test.ts](packages/eve/src/execution/sandbox/bindings/docker-options.test.ts)
- [packages/eve/src/execution/sandbox/bindings/docker-options.ts](packages/eve/src/execution/sandbox/bindings/docker-options.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-network.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-network.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox-options.ts](packages/eve/src/execution/sandbox/bindings/microsandbox-options.ts)
- [packages/eve/src/execution/sandbox/bindings/microsandbox.test.ts](packages/eve/src/execution/sandbox/bindings/microsandbox.test.ts)
- [packages/eve/src/internal/vercel-agent-summary.ts](packages/eve/src/internal/vercel-agent-summary.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts](packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts)
- [packages/eve/src/internal/vercel/build-agent-workspace.ts](packages/eve/src/internal/vercel/build-agent-workspace.ts)
- [packages/eve/src/internal/vercel/eve-service-contribution.ts](packages/eve/src/internal/vercel/eve-service-contribution.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.test.ts](packages/eve/src/internal/vercel/vercel-services-config.test.ts)
- [packages/eve/src/internal/vercel/vercel-services-config.ts](packages/eve/src/internal/vercel/vercel-services-config.ts)
- [packages/eve/src/public/vercel/index.integration.test.ts](packages/eve/src/public/vercel/index.integration.test.ts)
- [packages/eve/src/public/vercel/index.ts](packages/eve/src/public/vercel/index.ts)
- [packages/eve/src/shared/vercel-services.integration.test.ts](packages/eve/src/shared/vercel-services.integration.test.ts)
- [packages/eve/src/shared/vercel-services.test.ts](packages/eve/src/shared/vercel-services.test.ts)
- [packages/eve/src/shared/vercel-services.ts](packages/eve/src/shared/vercel-services.ts)
- [scripts/docker-image-size-budget.mjs](scripts/docker-image-size-budget.mjs)
- [scripts/docker-image-size-report.mjs](scripts/docker-image-size-report.mjs)

</details>



This section details the technical implementation of containerizing Eve agents, the ignore-file strategies for efficient builds, image size budgeting in continuous integration, and deployment strategies for both Vercel-managed and self-hosted container environments.

---

## Eve Agent Containerization: The Dockerfile

Eve provides a Dockerfile designed to build a minimal, self-contained sandbox base image for running Eve agents with consistent dependencies and tooling.

### Implementation Details

- **Base Image**: Uses `ubuntu:26.04` as the foundational image, ensuring a modern and stable Linux environment with support for multi-architecture targeting (`amd64`, `arm64`) [Dockerfile:3-3, 37-41]().
  
- **System Dependencies**: Installs essential utilities for Eve's tooling and agent operations:
  - Node.js (major version 24) installed via upstream binaries.
  - `pnpm` package manager (version 11.5.2) globally installed.
  - Python 3 and `pip` for Python tooling support.
  - Utilities like `ripgrep`, `jq`, `git`, `curl`, `dnsutils` (`dig`), `sudo`, `unzip`, and `zstd` for parsing, network, and compression [Dockerfile:18-35]().
  
- **User Account & Permissions**:
  - Creates a dedicated non-root user `vercel-sandbox` for running agent workloads, with a home directory and bash shell [Dockerfile:73-74]().
  - Configures passwordless `sudo` for the `vercel-sandbox` user with `Defaults !fqdn` to suppress hostname warnings [Dockerfile:89-94]().
  - Removes `.bash_logout` to prevent `TERM environment variable not set` errors on non-TTY login shells invoked during backend command runs [Dockerfile:75-80]().

- **Environment**: Sets environment variables for locale (`LANG`, `LC_ALL`) and paths to ensure tools are discoverable and user-local binaries are preferred [Dockerfile:14-16, 97-99]().
  
- **Working Directory**: The container sets `/workspace` as the working directory and ensures ownership for `vercel-sandbox`, which aligns with agent file I/O and sandbox workflows [Dockerfile:87-88]().

### Containerization Flow Diagram

This diagram maps high-level sandbox concepts to Dockerfile implementation entities.

```mermaid
graph TD
    subgraph "Conceptual Sandbox Environment"
        SANDBOX["Agent Sandbox Container"]
        USER_NS["Non-root User 'vercel-sandbox'"]
        SYSTEM_PKGS["System Packages & Tools"]
        WORKDIR["Working Directory /workspace"]
    end

    subgraph "Dockerfile Entities"
        BASE_IMG["FROM ubuntu:26.04"]
        NODE_SETUP["Node.js v24 & pnpm@11.5.2 Install"]
        DEP_PKGS["Install utilities: git, jq, ripgrep, sudo, python3, zstd"]
        CREATE_USER["useradd vercel-sandbox"]
        SUDO_CONF["Configure /etc/sudoers.d/vercel-sandbox"]
        CLEAN_LOGOUT["Remove .bash_logout to suppress shell errors"]
        SET_ENV["Set LANG, LC_ALL, PATH env vars"]
        SET_WORKDIR["WORKDIR /workspace"]
        CHOWN_WS["chown vercel-sandbox /workspace"]
    end

    SANDBOX --> BASE_IMG
    SANDBOX --> WORKDIR
    USER_NS --> CREATE_USER
    USER_NS --> SUDO_CONF
    USER_NS --> CLEAN_LOGOUT
    SYSTEM_PKGS --> DEP_PKGS
    SYSTEM_PKGS --> NODE_SETUP
    WORKDIR --> SET_WORKDIR
    WORKDIR --> CHOWN_WS
    SET_ENV --> NODE_SETUP
```

Sources: [Dockerfile:1-103]()

---

## Ignore Files Strategy: `.dockerignore` and `.vercelignore`

Eve utilizes specific ignore files to optimize Docker builds and Vercel deployments, significantly reducing build context sizes and upload payloads.

### `.dockerignore`

- Purpose: Ensures Docker builds remain efficient by excluding unnecessary files and folders from the Docker build context. This includes:
  - Local environment files (e.g. `.env`, `.env.local`).
  - Build artifacts such as `.eve`, `.turbo`, `.nitro`, `.output`, `.next`.
  - Dependency folders like `node_modules` to avoid large uploads when using remote build processes.

Monitoring `.dockerignore` changes triggers container rebuilds in CI, guaranteeing images stay updated with respect to excluded files.

### `.vercelignore`

- Purpose: Used by the Vercel CLI to prevent uploading unnecessary or sensitive files during deployment.
- Philosophy: Favors "build from source" deploying the source files and installing dependencies remotely via lockfiles, rather than pushing vendorized builds.
- Key excluded paths mimic `.dockerignore`: excludes local durable state, artifact directories, and `node_modules`.

This separation ensures minimal transfer sizes and secure remote builds.

Sources: [.github/workflows/container.yml:3-17](), [.github/workflows/docker-image-size-analysis.yml:1-170]() (implied by context), [Dockerfile]()

---

## Image Size Budgeting in CI

Container size is an important metric for runtime performance and cost control. The repository includes an automated CI workflow dedicated to Docker image size analysis.

### Overview of the Workflow

- Runs on Pull Requests affecting Docker-related files (`Dockerfile`, `.dockerignore`, container scripts).
- Builds a baseline image from the `main` branch and the current PR branch image using `docker buildx`.
- Inspects the image sizes and verifies runtime sanity within the image by running tests validating:
  - User `vercel-sandbox` existence.
  - Ownership of `/workspace`.
  - Availability and permissions of critical executables.
  - `sudo` access for the sandbox user.
- Generates a size report in markdown and JSON, which is uploaded as an artifact and published as a PR comment.
- Enforces budgets via an external script (`docker-image-size-budget.mjs`) to prevent regressions.

### Size Analysis Workflow Diagram

```mermaid
graph LR
    A[Pull Request on Dockerfiles] --> B[Build Baseline Image (main)]
    A --> C[Build Current PR Image]
    B --> D[Inspect Baseline Image Size]
    C --> E[Inspect Current Image Size]
    E --> F[Run Image Permission & User Tests]
    F --> G[Generate Size Report]
    G --> H[Upload Report Artifact]
    H --> I[Post PR Comment with Report]
    I --> J[Enforce Size Budget]
```

Sources: [.github/workflows/docker-image-size-analysis.yml:1-170]()

---

## Deploying Eve Agents to Vercel

Eve's native deployment integration with Vercel streamlines building and running agents with robust support for workflows, sandboxes, and routes.

### Project Setup & Linking

- Use `eve link` to connect your agent's directory to a Vercel project.
- Supports team scoping and non-interactive usage via `--team` and `--non-interactive`.
- Pulls environment variables from Vercel to local `.env`.

### Workspace Layout & Build Output

- Agents arranged as workspace members under `agents/<name>/agent`.
- Agent directory names become public route prefixes, e.g., `/support/eve/v1/*`.
- The layout allows hosting multiple agents with independent routes and services.
- Run `eve build` at workspace root to generate distinct Vercel services and routes for each agent.

### Programmatic Configuration with `vercel.ts`

- Supports composing Eve agents with other Vercel services (e.g., Next.js frontend).
- Use `withEve()` from `eve/vercel` to inject Eve services and transport routes.
- Ensures no naming or route conflicts with authored services.
- Automatically adds transport routes for agents at `/<agent-name>/eve/v1/*`.

### Exported Vercel Service & Route Creation

Key functions in the codebase:

- `createEveServiceName(name)` — Generates stable Vercel service names with hashing if necessary [eve-service-contribution.ts:55-66]().
- `createEveServiceRouteSrc(publicRoutePrefix)` — Generates regex route for each agent's route prefix [eve-service-contribution.ts:73-77]().
- `compileEveVercelService()` — Compiles a single Eve agent into an isolated Vercel service with corresponding build commands and routes [eve-service-contribution.ts:130-170]().
- `withEve()` — Public API that discovers all agents in a workspace and returns a Vercel config object with properly wired services and routes for Vercel to build independently [vercel/index.ts:90-162]().

### Vercel Deployment Flow Diagram

```mermaid
graph TD
    A[Developer Workspace]
    B[Agents (support/, research/, ...)]
    C[Run eve build / eve deploy]
    D[Vercel Build & Deploy]
    E[Vercel Multi-Agent Services & Routes]
    F[Agent HTTP API at /{agent}/eve/v1/*]

    A --> B --> C --> D --> E --> F
```

Sources: [docs/guides/deployment/vercel.mdx:6-143](), [packages/eve/src/internal/vercel/build-agent-workspace.ts:37-93](), [packages/eve/src/internal/vercel/eve-service-contribution.ts:130-170](), [packages/eve/src/public/vercel/index.ts:90-162]()

---

## Self-Hosting Guidance

For deployments requiring custom infrastructure and container orchestration, Eve supports a self-hosted mode using standard container runtimes.

### Building & Running Agents in Containers

- Use the built Dockerfile (`packages/eve/Dockerfile`) to build a sandbox image.
- Build the agent using `eve build`, producing Nitro bundled artifacts.
- Run the agent server with `eve start`.
- The container image is designed as minimal and secure, suitable for orchestration on Kubernetes or other platforms.

### CI Validations for Local Environments

- The repository provides end-to-end validation workflows (`e2e-local.yml`) to test agents on local or on-premise hosts.
- These tests confirm agent compatibility with container images and local resource policies.

---

## Summary Table: Deployment Approaches

| Aspect                  | Vercel Deployment                         | Self-Hosting / Containers                |
|-------------------------|------------------------------------------|-----------------------------------------|
| Build orchestration     | Managed by Vercel, via `eve deploy` CLI  | Self-managed: build + docker build + run|
| Sandbox backend          | Vercel Sandbox (default)                   | Built Docker image with `eve` Dockerfile|
| Routing                  | Automatic route and service creation using `withEve` | Manual route configuration required     |
| Dependency handling      | Remote install from lockfiles on Vercel  | Bundled inside container or mounted volumes |
| Observability & tracing | Integrated with Vercel infrastructure     | Requires custom observability setup     |

---

## Essential Merkle Diagrams Connecting Concepts to Code Entities

### 1. Natural Language "Eve Agent Deployment" → Containerization Code

```mermaid
graph TD
    NL["Eve Agent Deployment"] --> CI["CI Pipelines"]
    NL --> Dockerfile["Sandbox Dockerfile"]
    NL --> Vercel["Vercel Platform Integration"]
    NL --> SelfHost["Self-Hosting with Containers"]

    CI --> WorkflowYAML[".github/workflows/container.yml"]
    CI --> SizeAnalysis[".github/workflows/docker-image-size-analysis.yml"]

    Dockerfile --> DockerfileCode["packages/eve/Dockerfile"]

    Vercel --> BuildWorkspace["buildAgentWorkspace()"]
    Vercel --> withEveAPI["withEve() API"]
    Vercel --> ServiceContribution["compileEveVercelService()"]
    Vercel --> DocsVercelMD["docs/guides/deployment/vercel.mdx"]

    SelfHost --> DockerfileCode
    SelfHost --> CLICommands["eve build/start"]
```

### 2. Vercel Services & Routes: Natural Language → Code Entities

```mermaid
graph TD
    NL["Vercel Agent Services & Routing"]
    NL --> AgentWorkspace["Eve Workspace with multiple agents"]
    AgentWorkspace --> SummaryJSON["agent-summary.json"]
    AgentWorkspace --> buildAgentWS["buildAgentWorkspace()"]
    AgentWorkspace --> assembleServices["assembleEveVercelServices()"]

    buildAgentWS --> VercelConfigJSON[".vercel/output/config.json"]
    buildAgentWS --> MultiAgentLandingPage["static/index.html"]

    assembleServices --> ServiceConfig["Generated Vercel service configs"]
    ServiceConfig --> RoutesConfig["Generated routing rules"]

    withEveAPI["withEve()"]
    withEveAPI --> AgentDiscovery["resolveEveProjectContext()"]
    withEveAPI --> assembleServices
    withEveAPI --> EnsureServicesConfig["ensureEveVercelServicesConfig()"]

    NL --- withEveAPI
```

Sources:  
- [Dockerfile:1-103](),  
- [.github/workflows/docker-image-size-analysis.yml:1-170](),  
- [docs/guides/deployment/vercel.mdx:6-143](),  
- [packages/eve/src/internal/vercel/build-agent-workspace.ts:37-93](),  
- [packages/eve/src/internal/vercel/eve-service-contribution.ts:55-170](),  
- [packages/eve/src/public/vercel/index.ts:90-162](),  
- [packages/eve/src/internal/vercel/build-agent-workspace.integration.test.ts:1-135]()

---

# Page: Contributing & Community

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-pr-description/SKILL.md](.agents/skills/gh-pr-description/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dco.yml](.github/dco.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DCO.txt](DCO.txt)
- [apps/docs/registry/tsconfig.json](apps/docs/registry/tsconfig.json)

</details>



This page outlines protocols and workflows for contributing to the eve framework. It provides a high-level overview of local development setup, coding principles, testing strategies, the registry contribution process, observability practices, and community standards. For detailed instructions and conventions, see the linked child pages:

- [Contribution Workflow & Conventions](#9.1)
- [Research & Design Documents](#9.2)

---

## Local Development Setup

Eve is managed as a `pnpm` workspace orchestrated by Turborepo. The repository requires **Node.js 24+** and **pnpm** (version pinned in `package.json`) for local development and build consistency.

### Bootstrap Sequence

```bash
git clone https://github.com/vercel/eve.git
cd eve
pnpm install
pnpm build
pnpm dev
```

- The `pnpm dev` command runs the `packages/eve` package in watch mode and launches the `apps/fixtures/weather-agent` fixture on a localhost port for live testing.

### Monorepo Layout

| Path                     | Purpose                                       |
|--------------------------|-----------------------------------------------|
| `packages/eve`           | Core framework and CLI                         |
| `packages/eve-scaffold`  | Internal scaffolding helpers for `eve init`  |
| `packages/eve-catalog`   | Internal integration metadata library          |
| `apps/fixtures`          | Shared fixtures for tests and local dev       |
| `apps/frameworks`        | Framework integration apps (Next.js, Nuxt, SvelteKit) |
| `apps/templates`         | Starter templates and source apps              |
| `docs`                   | Published documentation site content           |
| `e2e/`                   | Fixture-owned end-to-end (eval) tests          |
| `research/`              | Design documents and proposals                  |

**Sources:** [CONTRIBUTING.md:23-51](), [AGENTS.md:17-26]()

---

## Coding Principles & Invariants

### Core Principles

- **Signed Commits & DCO:** All commits must be cryptographically signed with a GitHub-verified key and include a DCO `Signed-off-by` trailer via `git commit -s`. Both are enforced on protected branches.
- **Lean, Expressive Core:** Modifications to core modules such as `execution/` and `harness/` are made only when necessary. Hooks and internal APIs enable extensibility.
- **Third-Party Dependencies:** Eve wraps external dependencies; the `eve` package keeps `nitro` as its sole runtime dependency to minimize install size and attack surface.
- **Filesystem-First Naming:** Tools, connections, and similar identities derive automatically from their file paths—avoid redundant naming fields in code.

### Mechanical Invariants (enforced by `pnpm guard:invariants`)

- No importing `@workflow/*` APIs inside channel or harness source code to maintain isolation.
- All ambient runtime state flows exclusively through the `EveContext` container.
- No explicit `name:` or `id:` fields in authoring definitions; all identity derives from file paths.
- Markdown research documents must include valid YAML frontmatter.

**Sources:** [AGENTS.md:29-114](), [CONTRIBUTING.md:5-20](), [scripts/guard-invariants.mjs:1-99]()

---

## Testing Strategy

Eve uses a hierarchical testing strategy with four tiers. Contributors should select the most precise tier applicable to their change:

| Tier       | Command             | Description                                           |
|------------|---------------------|-------------------------------------------------------|
| Unit       | `pnpm test:unit`    | Pure logic tests in `src/**/*.test.ts`, no FS or network |
| Integration| `pnpm test:integration` | Multi-module tests without IO                          |
| Scenario   | `pnpm test:scenario`| Real subprocesses and HTTP ports, uses scenario apps  |
| E2E        | `pnpm test:e2e`     | Fixture-owned eval suites in `e2e/` running real models|

**Sources:** [AGENTS.md:133-152](), [CONTRIBUTING.md:55-81]()

---

## Adding Integrations to the Registry

The integration registry lives in `apps/docs/registry/`.

### Registration Workflow:

1. Author the integration source file, e.g., `registry/connections/linear.ts`.
2. Register the integration metadata in `registry.json`, specifying fields such as `name`, `type`, `dependencies`, and `target`.
3. Validate registry correctness with `pnpm --filter eve-docs registry:check`.
4. If the integration requires a not-yet-published Eve version, add it to `registry.staged-requirements.json`.

This process enables `eve add` to automatically scaffold integrations into consuming agents.

**Sources:** [CONTRIBUTING.md:125-155](), [scripts/validate-public-registry-requirements.mjs:1-55]()

---

## Observability & Instrumentation

Eve implements a provider-neutral observability lifecycle, described in documents under `research/provider-neutral-local-observability.md`. Instrumentation hooks are configured via:

- `defineInstrumentation()` in the Eve API.
- Lifecycle events such as `session.started`, `turn.started`, `model.call.started` emitted internally.
- Mappings for AI SDK callbacks into Eve lifecycle events, enabling rich monitoring and tracing.

This integration supports local trace storage, OpenTelemetry compatibility, and CLI trace viewing.

**Sources:** [research/provider-neutral-local-observability.md:1-140](), [docs/guides/instrumentation.md:1-100](), [packages/eve/src/harness/instrumentation-lifecycle.ts:1-191]()

---

## Community & Submission Process

### Issue & Pull Request Guidelines

- File bugs and feature requests via GitHub Issues using provided templates for reproducible minimal examples.
- For security disclosures, contact `responsible.disclosure@vercel.com` rather than opening public issues.
- Follow the Code of Conduct as stated in the repository.
- Draft PR descriptions focused on reviewer needs, summarizing the problem, solution, and validation steps. Use the `gh-pr-description` skill in `.agents/skills` to assist [`.agents/skills/gh-pr-description/SKILL.md`]().
- Include a changeset for any change affecting the published Eve package.
- Use `git commit -s` to pass the DCO check for every commit.

---

### Contributor Intent to Code Entity Mapping

This diagram shows how contributor goals map to code areas and validations:

```mermaid
graph TD
    subgraph "Contributor Intent"
        "AddRegistry"["Add Connection to Registry"]
        "ProposeCore"["Propose Core Change"]
        "FixBug"["Fix Lifecycle Bug"]
        "UpdateDocs"["Update Documentation"]
    end

    subgraph "Code Entity Space"
        "RegistrySrc"["apps/docs/registry/"]
        "ResearchDocs"["research/*.md"]
        "HarnessSrc"["packages/eve/src/harness/"]
        "DocsSrc"["docs/"]
    end

    subgraph "Validation Space"
        "RegistryCheck"["pnpm registry:check"]
        "InvariantGuard"["pnpm guard:invariants"]
        "ScenarioTests"["pnpm test:scenario"]
        "DocsCheck"["pnpm docs:check"]
    end

    AddRegistry --> RegistrySrc
    ProposeCore --> ResearchDocs
    FixBug --> HarnessSrc
    UpdateDocs --> DocsSrc

    RegistrySrc --> RegistryCheck
    ResearchDocs --> InvariantGuard
    HarnessSrc --> ScenarioTests
    DocsSrc --> DocsCheck
```

### PR Lifecycle to Release

This sequence diagram illustrates the contributor workflow from local formatting and linting through CI validation, review, and release:

```mermaid
sequenceDiagram
    participant C as Contributor
    participant CI as GitHub CI
    participant M as Maintainer
    
    C->>C: pnpm fmt && pnpm lint
    C->>C: pnpm changeset
    C->>CI: git commit -s && git push
    CI->>CI: run test:unit && test:integration
    CI->>CI: run guard:invariants
    M->>CI: Approve & Merge
    Note over CI: Release workflow runs changeset versioning & publish
```

---

## Child Pages

For comprehensive details on contributing workflows and research/design documentation, see:

- [Contribution Workflow & Conventions](#9.1) — Details on local setup, coding style from `AGENTS.md`, authoring helpers under `.agents/skills`, PR templates, signed commit and DCO requirements, issue templates, CODEOWNERS, security disclosure, and the Code of Conduct.

- [Research & Design Documents](#9.2) — Guide to the `research/` directory containing technical proposals such as subagents-as-tasks, tools-as-tasks, first-class memory, leased session stream responses, channel audience content policies, and local observability instrumentation.

---

**Sources:**  
[AGENTS.md:1-143](), [CONTRIBUTING.md:1-155](), [.agents/skills/gh-pr-description/SKILL.md:1-35](), [.github/pull_request_template.md:1-25](), [research/provider-neutral-local-observability.md:1-140]()

---

# Page: Contribution Workflow & Conventions

# Contribution Workflow & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-pr-description/SKILL.md](.agents/skills/gh-pr-description/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dco.yml](.github/dco.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DCO.txt](DCO.txt)
- [apps/docs/AGENTS.md](apps/docs/AGENTS.md)
- [apps/docs/app/(nights)/layout.tsx](apps/docs/app/(nights)/layout.tsx)
- [apps/docs/app/(nights)/nights/nights-galaxy.tsx](apps/docs/app/(nights)/nights/nights-galaxy.tsx)
- [apps/docs/app/(nights)/nights/rasterize-svg-to-texture.ts](apps/docs/app/(nights)/nights/rasterize-svg-to-texture.ts)
- [apps/docs/app/(nights)/nights/rgb-logo.ts](apps/docs/app/(nights)/nights/rgb-logo.ts)
- [apps/docs/app/styles/geistdocs.css](apps/docs/app/styles/geistdocs.css)
- [apps/docs/public/eve-nights-og.png](apps/docs/public/eve-nights-og.png)
- [apps/docs/registry/tsconfig.json](apps/docs/registry/tsconfig.json)

</details>



This page outlines the detailed workflow and coding conventions for contributing to the Eve codebase. It documents local setup for development, the coding principles derived from `AGENTS.md`, authoring helpers available in the `.agents/skills` directory, and repository governance files including the PR template, Developer Certificate of Origin (DCO), issue templates, CODEOWNERS, security disclosure, and the code of conduct.

---

## 1. Local Setup for Development

To contribute effectively, you first need a working Eve development environment.

### Prerequisites

- **Node.js 24+** — Use version management tools like `nvm` or `fnm` to match the version defined in `.nvmrc`.
- **pnpm** — The preferred package manager, enabled via `corepack enable`, with version pinned in `package.json`.

### Initial Setup

```bash
git clone https://github.com/vercel/eve.git
cd eve
pnpm install
pnpm build
```

- The repo is a pnpm workspace orchestrated using Turborepo for optimal build and task caching.
- Key directories include:
  - `packages/eve` (main framework and CLI)
  - `apps/fixtures` (shared agent fixtures used for tests and development)
  - `apps/frameworks`, `apps/templates`, `docs` (integrations, templates, and published documentation)
  - `e2e` (end-to-end tests via fixture-owned `eve eval` suites)

### Development Mode

Run the following to start the development server and watch builds:

```bash
pnpm dev
```

This command builds the framework in watch mode and hosts a development fixture agent (`weather-agent`) on a dynamic local port, which it outputs upon startup.

### Testing

Execute tests with granular scope:

```bash
pnpm test              # Runs unit + integration tests
pnpm test:unit         # Fast unit tests
pnpm test:integration  # Integration tests
pnpm test:scenario     # Scenario tests (build required)
pnpm test:e2e          # End-to-end eval tests (CI only)
pnpm test:tui          # Terminal UI smoke tests
```

E2E test fixtures are under `e2e/fixtures/` and tested against real models with proper credentials in environment variables.

### Linting, Formatting, and Type Checking

Run these frequently to catch errors early:

```bash
pnpm fmt          # Formatter (oxfmt)
pnpm lint         # Linter (oxlint with autofix)
pnpm typecheck    # TypeScript type checks
pnpm check:deps   # Dependency version consistency via syncpack
pnpm guard:invariants # Code invariant validation (used in CI)
pnpm docs:check   # Documentation frontmatter and nav validation
```

---

## 2. Coding Conventions

The repository's coding conventions are detailed in `AGENTS.md`. This file defines core philosophy and style guides essential for contributor alignment.

### Key Principles

1. **Framework Name Styling**: Always refer to the framework as `eve` (all lowercase) in comments, docs, prompts, and branding.  
2. **Git Commit Requirements**:
   - Commits must have cryptographically verified signatures via GitHub-verified keys.
   - Every commit requires a `Signed-off-by` trailer for the Developer Certificate of Origin (DCO). Use `git commit -s` to automate this.
3. **PR Descriptions**:
   - Focus on human-readable, reviewer-oriented explanations (problem, decision, and solution).
   - Avoid listing files or commit logs.
   - Link related issues if applicable.
4. **Testing Policy**:
   - Run quick local tests often.
   - Run integration/scenario tests when validating behavior.
   - CI is the definitive gatekeeper.
5. **Documentation as #1 Priority**:
   - Complete docs prevent agents and humans from getting lost.
6. **Authentication**: It's a primary failure point; clear setup and error reporting are vital.
7. **Error Messages**:
   - Make errors precise and actionable as they act as documentation to agents and developers.
8. **Avoid Interactive Prompts in CLI**: Agents do not handle manual inputs.
9. **Discoverability**:
   - Implement machine-readable specs and typed SDKs so other agents can easily find and use your capabilities.
10. **Public API Changes**:
    - Usually require a research doc, comprehensive e2e tests, and proper documentation.
11. **Keep Core Lean and Powerful**:
    - Most behavior is composable on this core.
    - Modify core only when strictly necessary.
12. **Keep It Simple (KISS)**:
    - Favor the simplest, clearest approach.
13. **Don't Introduce Unnecessary Code**:
    - Reuse abstractions; avoid bloat.
14. **Wrap Third-party Dependencies**:
    - Do not expose them directly; prefer vendored or dev dependencies.
15. **Pre-1.0 Releases**:
    - Breaking changes are acceptable.
16. **Name Derivation from File Path**:
    - No redundant `name` fields; use the filesystem path to infer identifiers.
17. **All Runtime Code Lives in the `eve` Package**:
    - Avoid runtime reliance on emitted/generated code.
18. **Comments Should Explain the "Why," Not the "What"**.

### Commands for Development & Validation

Key commands you will frequently run during development:

| Command               | Description                                           |
|-----------------------|-------------------------------------------------------|
| `pnpm install`        | Installs dependencies                                 |
| `pnpm build`          | Builds all packages                                   |
| `pnpm dev`            | Development build with watcher and sample fixture    |
| `pnpm typecheck`      | TypeScript checks across workspace                    |
| `pnpm lint`           | Runs linter (automatic fixes applied)                |
| `pnpm fmt`            | Formats code with oxfmt                               |
| `pnpm guard:invariants` | Mechanical code invariant checks (CI validation)    |
| `pnpm docs:check`     | Validates documentation frontmatter and navigation   |

---

## 3. Authoring Helpers: `.agents/skills`

The `.agents/skills` directory contains authored "skills" designed to assist contributors and agent maintainers in repository workflows.

A key example:

- **`gh-pr-description` Skill**: This skill inspects the branch diff, commits, related issues, tests, and changesets to draft or review a GitHub Pull Request description. It is optimized for:

  - Writing clear, reviewer-focused PR summaries.
  - Enforcing brevity and clarity.
  - Avoiding file or commit narration.
  - Encouraging references to existing issues/discussions.
  
This skill is documented in `.agents/skills/gh-pr-description/SKILL.md` and is recommended for use when creating or updating PR descriptions to help maintain high-quality reviewer communication.

---

## 4. Pull Request (PR) Template

The repository enforces a standardized PR template located at `.github/pull_request_template.md`. The template guides contributors to fill their PR descriptions with:

- **Summary**: Focus on the core problem, changes, and solutions without listing file or commit details. Link related issues via "Closes #N" or "Related to #N".
- **Validation**: Commands run, manual checks done, known limitations.
- **Checklist**:
  - Maintainer approval.
  - Relevant checks run (`pnpm fmt`, `lint`, `typecheck`).
  - Added tests/docs where applicable.
  - A changeset added if `eve` package is modified.
  - DCO signoff verified for all commits.

This consistent approach helps maintain clarity for reviewers and project maintainers.

---

## 5. Developer Certificate of Origin (DCO)

The project requires all commits be signed off with a `Signed-off-by` trailer for legal assurance. This is documented in the `DCO.txt` file and enforced via `.github/dco.yml` configuration.

**DCO Summary**:

- Contributors certify they have the rights to submit code under the project's open source license.
- Commits lacking DCO sign-offs or required GPG/SSH signatures will be rejected.
- Commands:
  - Use `git commit -s` to add sign-off automatically.
  - Amend existing commits with `git commit --amend -s --no-edit`.

This legal check combined with cryptographic commit signing ensures compliance and trustworthiness in contributions.

---

## 6. Issue Templates

Two main issue templates live under `.github/ISSUE_TEMPLATE`:

- **Bug Report (`bug_report.yml`)**: Guides reporters to:
  - Search existing issues first.
  - Provide minimal, public reproduction repositories.
  - State steps to reproduce, expected vs actual behavior.
  - Provide version details and environment.
  - Attach logs with debug-level info if needed.
  - Optional suggested implementation prompt for maintainers.
- **Feature Request (`feature_request.yml`)**: Requires descriptions of:
  - The problem and why current behavior is insufficient.
  - Proposed solution and API sketches if applicable.
  - Optional implementation details prompt.
  - Alternatives considered.

Well-crafted templates improve issue triage and developer productivity.

---

## 7. CODEOWNERS

The `CODEOWNERS` file declares maintainers responsible for code review and approval in core packages.

Example entry:

```
/packages/*/package.json @andrewbarba @ctgowrie @ruiconti @ijjk @cmpadden @prha @OwenKephart @benpankow @chadhietala
```

This ensures that any changes to package manifests must be reviewed by core team members, preserving codebase integrity.

---

## 8. Security Disclosure and Code of Conduct

While the content for security disclosure and code of conduct wasn't fully included, these files serve critical roles:

- **Security Disclosure Policy**: Defines how security vulnerabilities should be reported privately and responsibly.
- **Code of Conduct**: Outlines expected community behavior to maintain a respectful, welcoming contribution environment.

Contributors are expected to review and comply with these documents.

---

## 9. Data Flow and Code Entity Mapping

The contribution workflow fits inside a cycle bridging natural language tasks (writing descriptions, reporting issues) and code artifacts (commits, PRs, tests).

```mermaid
flowchart TB
  NL["Natural Language Space"] -->|Use skill| Skill["`.agents/skills/gh-pr-description`"]
  Skill -->|Draft PR description| PR["Pull Request Template (`.github/pull_request_template.md`)"]
  PR -->|Submit| Repo["GitHub Repository"]
  Repo -->|Git Commit Sign & Sign-off| Commit["Git Commits (signed & DCO)"]
  Commit -->|Trigger CI| CI["CI Workflows (lint, tests, docs:check)"]
  CI -->|Pass?| Merge["Merge to main"]
  Merge -->|Trigger| Docs["Docs (`docs/`), Issues, Labels"]
  Repo -->|Issue Templates| Issue["GitHub Issues (`.github/ISSUE_TEMPLATE/`)"]
  Issue -->|Report & Triage| Maintainers["Maintainers (via CODEOWNERS)"]

  subgraph Repository Files
    PR
    Commit
    Issue
    Skill
  end

  subgraph Repository Policies
    CI
    Merge
    Maintainers
  end
```

This diagram summarizes how authored skills and templates within the repo facilitate contributions that flow into commits, which are signed and verified, triggering automatic checks and maintaining code integrity through maintainer reviews.

---

## 10. Naming & Identification Conventions Bridging Natural Language to Code Entities

The Eve framework mandates that key names for tools, connections, and other authoring entities derive from their filesystem paths, enhancing discoverability and consistency.

Diagram illustrating the mapping of authored natural language concepts to file paths and runtime code entities:

```mermaid
graph LR
  NLName["Natural Language Name"] -->|Derived From File Path| File["File System\n`agent/connections/linear.ts`"]
  File -->|Defines| CodeEntity["Code Entity\n`defineMcpClientConnection('linear', ...)`"]
  CodeEntity -->|Used In| Runtime["Runtime System\n`packages/eve/src/execution/session.ts`"]

  subgraph Authoring
    File
    NLName
  end

  subgraph Runtime
    CodeEntity
    Runtime
  end
```

The strict naming policy avoids redundant `name` fields in code definitions and helps when searching or indexing capabilities programmatically by their canonical paths.

---

# Summary

This page integrates the following aspects for contributor onboarding and best practices:

- Local environment setup with pinned dependencies, build/watch/test commands.
- Coding conventions emphasizing simple, secure, and maintainable code.
- Use of authored agent skills such as `gh-pr-description` to aid contribution quality.
- Standardized PR and issue templates to ensure consistent communication.
- Strict requirements for commit signing and DCO compliance.
- Ownership and review guidelines via CODEOWNERS.
- Links from natural language tasks (e.g., drafting PRs) into code entities, reflecting Eve’s filesystem-first design.

Adherence to these workflows and conventions ensures smooth collaboration, high-quality contributions, and long-term sustainability of the Eve project.

---

## Sources

- `AGENTS.md:1-143`  
- `CONTRIBUTING.md:1-155`  
- `.agents/skills/gh-pr-description/SKILL.md:1-36`  
- `.github/pull_request_template.md:1-26`  
- `DCO.txt:1-38`  
- `.github/dco.yml:1-5`  
- `.github/ISSUE_TEMPLATE/bug_report.yml:1-122`  
- `.github/ISSUE_TEMPLATE/feature_request.yml:1-41`  
- `CODEOWNERS:1-2`

---

# Page: Research & Design Documents

# Research & Design Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/eve/src/cli/dev/tui/tool-presentation.test.ts](packages/eve/src/cli/dev/tui/tool-presentation.test.ts)
- [packages/eve/src/cli/dev/tui/tool-presentation.ts](packages/eve/src/cli/dev/tui/tool-presentation.ts)
- [packages/eve/src/client/agent-info-schema.ts](packages/eve/src/client/agent-info-schema.ts)
- [packages/eve/src/client/ndjson.ts](packages/eve/src/client/ndjson.ts)
- [packages/eve/src/client/open-stream.test.ts](packages/eve/src/client/open-stream.test.ts)
- [packages/eve/src/client/open-stream.ts](packages/eve/src/client/open-stream.ts)
- [packages/eve/src/compiler/normalize-memory.ts](packages/eve/src/compiler/normalize-memory.ts)
- [packages/eve/src/context/memory-tools.ts](packages/eve/src/context/memory-tools.ts)
- [packages/eve/src/eve-channel/index.ts](packages/eve/src/eve-channel/index.ts)
- [packages/eve/src/eve-channel/request.stream.test.ts](packages/eve/src/eve-channel/request.stream.test.ts)
- [packages/eve/src/eve-channel/request.ts](packages/eve/src/eve-channel/request.ts)
- [packages/eve/src/execution/tasks/parent/dispatch.test.ts](packages/eve/src/execution/tasks/parent/dispatch.test.ts)
- [packages/eve/src/execution/tasks/parent/dispatch.ts](packages/eve/src/execution/tasks/parent/dispatch.ts)
- [packages/eve/src/harness/advertised-tools.test.ts](packages/eve/src/harness/advertised-tools.test.ts)
- [packages/eve/src/harness/advertised-tools.ts](packages/eve/src/harness/advertised-tools.ts)
- [packages/eve/src/internal/authored-definition/memory.ts](packages/eve/src/internal/authored-definition/memory.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.test.ts)
- [packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts](packages/eve/src/internal/nitro/routes/agent-info/build-agent-info-response.ts)
- [packages/eve/src/internal/testing/task-cancel-notification-workflow.ts](packages/eve/src/internal/testing/task-cancel-notification-workflow.ts)
- [packages/eve/src/protocol/message.ts](packages/eve/src/protocol/message.ts)
- [packages/eve/src/public/memory/index.test.ts](packages/eve/src/public/memory/index.test.ts)
- [packages/eve/src/public/memory/index.ts](packages/eve/src/public/memory/index.ts)
- [packages/eve/src/react/use-eve-agent.test.ts](packages/eve/src/react/use-eve-agent.test.ts)
- [packages/eve/src/runtime/prompt/compose.test.ts](packages/eve/src/runtime/prompt/compose.test.ts)
- [packages/eve/src/runtime/prompt/compose.ts](packages/eve/src/runtime/prompt/compose.ts)
- [packages/eve/src/runtime/resolve-memory.ts](packages/eve/src/runtime/resolve-memory.ts)
- [packages/eve/src/tasks/json.test.ts](packages/eve/src/tasks/json.test.ts)
- [packages/eve/src/tasks/json.ts](packages/eve/src/tasks/json.ts)
- [packages/eve/src/tasks/task-id.ts](packages/eve/src/tasks/task-id.ts)
- [packages/eve/src/tasks/transitions.test.ts](packages/eve/src/tasks/transitions.test.ts)
- [packages/eve/src/tasks/transitions.ts](packages/eve/src/tasks/transitions.ts)
- [packages/eve/src/tasks/types.ts](packages/eve/src/tasks/types.ts)
- [packages/eve/src/tools/framework/agent-contract.ts](packages/eve/src/tools/framework/agent-contract.ts)
- [packages/eve/test/runtime-subagent-registry.test.ts](packages/eve/test/runtime-subagent-registry.test.ts)
- [research/first-class-memory.md](research/first-class-memory.md)
- [research/leased-session-stream-responses.md](research/leased-session-stream-responses.md)
- [research/subagents-as-tasks-implementation.md](research/subagents-as-tasks-implementation.md)
- [research/tools-as-tasks.md](research/tools-as-tasks.md)

</details>



This page provides a detailed guide to the `research/` directory within the Eve codebase. It catalogs the key design proposals and experimental features under consideration or development in Eve, including subagents-as-tasks, tools-as-tasks, first-class memory architecture, leased session stream responses, channel audience content policies, and provider-neutral local observability. Each section explains the design goals, implementation approach, data flow, and core code entities involved, enabling contributors and users to understand how these research ideas translate into the system's concrete behavior.

---

## Subagents as Tasks

### Overview

The **Subagents as Tasks** design restructures how Eve manages delegated subagent work by representing long-lived subagent activities as durable, addressable tasks rather than transient synchronous calls. This approach, gated behind the `experimental.tasks` feature flag, ensures seamless additive evolution without changing existing behaviors when the flag is off.

Traditional subagent calls in Eve block the parent's turn execution until completion. The tasks model decouples parent and child, enabling the parent turn to continue immediately after dispatching subagent work. Lifecycle notifications—completion, progress, input requests, or failure—are delivered asynchronously to the parent, which can cancel or steer the task using framework-owned tools.

### Design Goals & Invariants

- **Additivity:** The feature is opt-in, with zero behavioral changes when disabled.
- **Durable Task Representation:** Tasks have stable identities and lifecycle states (`working`, `input_required`, terminal states like `completed`, `failed`, or `cancelled`).
- **Seamless Addressing:** Utilizes the existing agent handle store for durable child addresses; tasks build on top without duplicating addressing.
- **Unified Lifecycle:** Both local and remote subagents utilize the same task lifecycles and protocols, hiding transport differences.
- **Explicit Progress & Input:** Children communicate progress and input requests intentionally, not by inference.
- **Parent Wake-Up:** Lifecycle transitions wake the parent through dedicated notifications, avoiding polling.
- **Adherence to MCP Tasks Semantics:** Aligns status and control semantics with MCP Tasks where applicable.
- **Tool API Compatibility:** Uses a generic background `defineTool` contract so that subagents appear as background tools.

### Implementation Stages

A 5-stage additive plan is outlined:

1. **Flag Plumbing:** Adds the `experimental.tasks` flag through agent definition to the compiled manifest without changing runtime behavior.

2. **Task Foundation:** Implements core task lifecycle state types (`TaskStatus`, `TaskView`, `TaskMetadata`), transition functions enforcing state invariants, and a dedicated durable workflow per task to serialize lifecycle commands. Adds a session-scoped task index for lookup.

3. **Task Tools:** Registers internal task tools like `task_cancel` and `task_update` as framework tools, hidden unless the flag is enabled.

4. **Delegated Execution Mode:** Alters the runtime-action dispatch step to create and delegate work as tasks, returning immediate task receipts from subagent calls. The child session lifecycle is bound to the task lifecycle.

5. **Runtime and UI Integration:** Updates UI and execution tooling to reflect task lifecycles and support cancellation, updates, and progress.

### Data Flow & Key Functions

- **Dispatching a Subagent as a Task:**

  - The parent session initiates a task by creating a durable task workflow and registering it in the session task index.
  - The child subagent is dispatched with a task binding containing the child session ID and executor context.
  - The parent immediately receives a task receipt `{ taskId, status: "working" }` without waiting for child completion.

- **Task Cancellation:**

  - The `task_cancel` tool call issues a cancellation command to the targeted task by its ID.
  - The cancellation commits to the task workflow and triggers stopping of child work (`cancelTaskOwnedWork`).
  - The parent is woken after cancellation commits to continue processing.

- **Lifecycle Notifications:**

  - Children report progress, completion, failure, or input requests by sending updates to the task workflow.
  - The workflow serializes these events and delivers updates to the parent session’s inbox.
  - The parent receive notifications and may respond with new instructions or cancellations.

- **Code Entities:**

  - `executeTaskControlAction()` executes task control tools like cancellation [packages/eve/src/execution/tasks/parent/dispatch.ts:25-121]().
  - `cancelOwnedTask()` implements the cancellation lifecycle and child task shutdown [packages/eve/src/execution/tasks/parent/dispatch.ts:73-115]().
  - `sendTaskCommand()` is used to send commands such as cancel or update to the task workflow [packages/eve/src/execution/tasks/parent/run-parent.ts (not shown here)].
  - Task lifecycle states and transition functions are defined in the tasks module [referenced in research tools-as-tasks.md].

### Diagram: Subagents as Tasks - From Invocation to Lifecycle Updates

```mermaid
flowchart TD
  subgraph Natural Language Space
    UI["User triggers Subagent Work"]
    ParentAgent["Parent Agent Turn"]
    Subagent["Subagent Execution"]
  end

  subgraph Code Entity Space
    Dispatch["executeTaskControlAction()"]
    TaskWorkflow["Durable Task Workflow"]
    TaskIndex["Session Task Index"]
    TaskCancelTool["task_cancel Tool"]
    CancelOwnedWork["cancelOwnedTask()"]
  end

  UI --> ParentAgent
  ParentAgent --> Dispatch
  Dispatch --> TaskWorkflow
  TaskWorkflow --> TaskIndex
  TaskCancelTool --> CancelOwnedWork
  CancelOwnedWork --> TaskWorkflow
  TaskWorkflow --> ParentAgent
  TaskWorkflow --> Subagent
```

**Explanation:**  
User action triggers subagent work within a parent agent turn, the turn calls `executeTaskControlAction()` which manages durable task workflows and session task index updates. Cancellation flows through the `task_cancel` tool and lifecycle cancellation code, communicating with the task workflow and subagent execution.

Sources: 
- research/subagents-as-tasks-implementation.md:1-130  
- packages/eve/src/execution/tasks/parent/dispatch.ts:25-122  

---

## Tools as Tasks

### Overview

The **Tools as Tasks** design expands the background task model to authored tools, applying the durable task lifecycle and execution contract to long-running tool work beyond subagents. Currently focused on subagents, this model represents a first step towards enabling authored tools to be backgrounded with lifecycle management.

### Key Concepts

- Tools running in `"background"` execution mode return a delegated task result (`task.delegated()`) immediately after delegating work.
- The delegated executor manages the work lifecycle, reporting progress, input requests, results, or failures to the task mechanism.
- Parent sessions do not block on task completion but receive lifecycle notifications asynchronously.
- Usage is opt-in via `experimental.tasks` flag to preserve compatibility.

### Authoring Contract

```ts
defineTool({
  execution: "background",
  async execute(input, ctx, task) {
    const executor = await startExternalWork(input, task.binding);
    return task.delegated({
      executor: executor.binding,
      receipt: executor.receipt,
    });
  },
});
```

Tools conforming to this contract use the task binding to start work and immediately return a delegated task receipt.

### Current Limitations and Goals

- No changes to authored files other than enabling the experimental flag.
- Align local and remote subagents behaviors under the tasks protocol first.
- Eventually generalize task lifecycles to all background-capable tools.

### Lifecycle Comparison

| Aspect                     | Current (Subagents)               | Proposed (Tools as Tasks)           |
|----------------------------|----------------------------------|------------------------------------|
| Execution blocking         | Parent waits for completion      | Parent continues immediately       |
| Lifecycle updates         | Limited, runtime-internal         | Explicit progress, input requests  |
| Cancellation             | Separate local/remote paths       | Unified task cancellation tool     |
| Durability                 | Durable child session             | Durable task run with snapshots    |
| UI Updating                | Implicit via model step timing    | Explicit lifecycle notifications   |

Sources:  
- research/tools-as-tasks.md:1-136  

---

## First-Class Memory

### Overview

Eve introduces **First-Class Memory** as explicit, durable, and queryable session state items, exposed as a capability that authors invoke and manage via the `defineMemory` API and corresponding memory tools.

Key memory features:

- **Memory Scopes:** Define discrete memory slots scoped per session or agent lifecycle.
- **Memory Providers:** Backends implementing interfaces to store and retrieve memory data, including file or blob backends.
- **Memory Tools:** Authorable helpers that operate on memory slots, such as read/write/update operations.
- **Memory Integration Registry:** Connects memory scopes to provider implementations for runtime resolution.

### Implementation Approach

- Memory definitions are normalized in the compiler pipeline and embedded into the agent manifest.
- Authoring uses `defineMemory()` to declare memory slots with visibility and description.
- The runtime resolves memory to providers and exposes durable state APIs.
- Memory tools interoperate with the context system and can be dynamically discovered.

### Benefits

- Facilitates richer long-term session state persistence.
- Provides consistent tooling for memory access in authoring.
- Enables flexible backends and pluggable storage.

Sources:  
- research/first-class-memory.md (content implied, not fully provided)  
- packages/eve/src/public/memory/index.ts (code references)  

---

## Leased Session Stream Responses

### Overview

This design enhances the **session event streaming API** to support HTTP response leasing, allowing clients to renew long-lived session event streams periodically without breaking the durable event iterator contract.

### Key Features

- Streams emit an internal control event `$eve: "stream.lease-ended"` to signal lease expiry.
- Clients react by re-opening the session stream from the last known event index (cursor).
- The streaming implementation supports transparent reconnects, idle and open stream retry policies.
- Strict ordering, no duplicate delivery, and gapless event reading are guaranteed during lease renewals.

### Implementation Details

- The client-side code includes `followStreamIterable()`, which follows the session stream by repeatedly opening HTTP connections, reading NDJSON event lines, and handling lease-end control events [packages/eve/src/client/open-stream.ts:119-201]().
- `openStreamBody()` fetches one streaming response from the server and exposes a cancelable body reader.
- Idle timeouts and controlled reconnection delays ensure robustness.
- Headers such as `x-eve-stream-tail-index` convey the durable tail to bound reads.
- Control versions (`EVE_STREAM_CONTROL_VERSION`) and stream versions (`EVE_MESSAGE_STREAM_VERSION`) manage protocol compatibility [packages/eve/src/protocol/message.ts:20-50]().

### Data Flow

```mermaid
sequenceDiagram
  participant Client
  participant EveAgentServer

  Client->>EveAgentServer: HTTP GET /session/stream?startIndex=0 (with control version)
  EveAgentServer-->>Client: Event stream (NDJSON)
  Client->>Client: Read events, detect lease ended control event
  Client->>EveAgentServer: Reconnect with updated startIndex after lease end
  EveAgentServer-->>Client: New event stream from last delivered event
```

Sources:  
- packages/eve/src/client/open-stream.ts:119-201  
- packages/eve/src/client/ndjson.ts:41-151  
- packages/eve/src/protocol/message.ts:1-50  

---

## Channel Audience Content Policy

### Overview

The **Channel Audience Content Policy** governs the classification, authorization, and filtering of incoming and outgoing content based on channel types and audience intent.

- Audience is computed per request and governs what content may be delivered or accepted.
- The default Eve HTTP channel (`eveChannel()`) supports audience classification hooks.
- Audience classifiers influence consent, moderation, and trace policies.
- Upload and attachment policies are merged with audience constraints.

### Implementation Highlights

- The `eveChannel` function builds the `/eve/v1` HTTP channel endpoints with authentication, audience, upload policy, and routing layers [packages/eve/src/eve-channel/index.ts:101-164]().
- Audience input may be direct values or functional classifiers evaluated per message or session.
- Upload policies detected during request parsing run alongside audience classifiers, harmonizing content policy across channels.

### Data Flow

```mermaid
flowchart TD
  ChannelRequest["Channel HTTP Request"]
  Auth["routeAuth()"]
  AudienceClassifier["Audience Classifier Function"]
  UploadPolicyChecker["Upload Policy Checker"]
  ChannelHandler["Channel Route Handler"]

  ChannelRequest --> Auth
  Auth -->|Authorized| AudienceClassifier
  AudienceClassifier --> UploadPolicyChecker
  UploadPolicyChecker --> ChannelHandler
  ChannelHandler --> ChannelResponse["Response"]
```

Sources:  
- packages/eve/src/eve-channel/index.ts:90-164  
- packages/eve/src/eve-channel/request.ts:1-200 (partial)  

---

## Provider-Neutral Local Observability

### Overview

Eve integrates **provider-neutral local observability** built on OpenTelemetry (OTel) to instrument and trace agent execution lifecycle events.

Key concepts:

- Agent span contracts define scope and idempotency for traces.
- Trace state stores maintain context propagation across workers, agents, and transports.
- Content redaction policies protect sensitive data from leaking into traces.
- Local traces can be stored durably and viewed interactively via CLI/TUI commands.
- The observability design supports overlays for multiple observability backends without coupling to any single provider.

### Implementation Notes

- Instrumentation hooks are embedded in the runtime, harness, and channel layers.
- Trace context, baggage, and forwarded audience are parsed from protocol headers to propagate tracing seamlessly.
- Redaction and viewer tooling ensure trace usability and security.

Sources:  
- (Not explicitly covered in the content provided here, but described as overview in the Wiki ToC section 2.5)  

---

# Summary

The `research/` directory hosts crucial design documents that guide evolving experiments and architectural refinements in Eve. The tasks system redefines subagent and background work execution, first-class memory enhances session state power, and leased session streams improve stream durability. Content policy integration ensures safe content in multi-audience scenarios, while provider-neutral observability enables rigorous tracing across agent components. Together, these research documents underpin Eve’s ongoing innovation in reliable, durable, and user-centric agent architectures.

---

# Additional Diagrams

### Mapping Natural Language Concepts to Code Entities (1)

```mermaid
graph TD
  NLS1["Subagent as Task (Concept)"]
  NLS2["Background Tool Execution (Concept)"]
  NLS3["Durable Task Lifecycle (Concept)"]

  CE1["executeTaskControlAction()"]
  CE2["defineTool({ execution: 'background' })"]
  CE3["Task Workflow (Durable Workflow)"]

  NLS1 --> CE1
  NLS2 --> CE2
  NLS3 --> CE3
```

### Mapping Natural Language Concepts to Code Entities (2)

```mermaid
graph TD
  NLS1["Session Stream Leasing (Concept)"]
  NLS2["Leased HTTP Response Control Event"]
  NLS3["Durable Cursor Reconnection"]

  CE1["followStreamIterable(input)"]
  CE2["EVE_STREAM_LEASE_ENDED_CONTROL"]
  CE3["openStreamBody()"]

  NLS1 --> CE2
  NLS2 --> CE2
  NLS3 --> CE1
  CE1 --> CE3
```

---

# References

- `research/subagents-as-tasks-implementation.md` [research/subagents-as-tasks-implementation.md:1-130]()
- `research/tools-as-tasks.md` [research/tools-as-tasks.md:1-136]()
- `packages/eve/src/execution/tasks/parent/dispatch.ts` [packages/eve/src/execution/tasks/parent/dispatch.ts:25-121]()
- `packages/eve/src/client/open-stream.ts` [packages/eve/src/client/open-stream.ts:119-201]()
- `packages/eve/src/client/ndjson.ts` [packages/eve/src/client/ndjson.ts:41-150]()
- `packages/eve/src/protocol/message.ts` [packages/eve/src/protocol/message.ts:1-50]()
- `packages/eve/src/eve-channel/index.ts` [packages/eve/src/eve-channel/index.ts:90-164]()
- `packages/eve/src/eve-channel/request.ts` [packages/eve/src/eve-channel/request.ts:1-200]()

---

This concludes the comprehensive technical overview of the research and design documents guiding the key proposals in the Eve framework.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/lib/geistdocs/config.tsx](apps/docs/lib/geistdocs/config.tsx)
- [apps/docs/lib/integrations/connection-setup.test.ts](apps/docs/lib/integrations/connection-setup.test.ts)
- [apps/docs/lib/integrations/connection-setup.ts](apps/docs/lib/integrations/connection-setup.ts)
- [apps/docs/lib/integrations/data.ts](apps/docs/lib/integrations/data.ts)
- [apps/docs/lib/integrations/discovery.test.ts](apps/docs/lib/integrations/discovery.test.ts)
- [apps/docs/lib/integrations/discovery.ts](apps/docs/lib/integrations/discovery.ts)
- [apps/docs/lib/integrations/logos.tsx](apps/docs/lib/integrations/logos.tsx)
- [apps/docs/lib/integrations/source.ts](apps/docs/lib/integrations/source.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/registry.json](apps/docs/registry.json)
- [apps/docs/scripts/validate-connection-registry.ts](apps/docs/scripts/validate-connection-registry.ts)
- [docs/agent-config.md](docs/agent-config.md)
- [docs/channels/custom.mdx](docs/channels/custom.mdx)
- [docs/channels/eve.mdx](docs/channels/eve.mdx)
- [docs/concepts/sessions-runs-and-streaming.md](docs/concepts/sessions-runs-and-streaming.md)
- [docs/guides/frontend/overview.mdx](docs/guides/frontend/overview.mdx)
- [packages/eve-catalog/src/index.test.ts](packages/eve-catalog/src/index.test.ts)
- [packages/eve-catalog/src/index.ts](packages/eve-catalog/src/index.ts)
- [packages/eve/src/execution/node-step.test.ts](packages/eve/src/execution/node-step.test.ts)
- [packages/eve/src/execution/node-step.ts](packages/eve/src/execution/node-step.ts)
- [packages/eve/src/harness/emission-state.ts](packages/eve/src/harness/emission-state.ts)
- [packages/eve/src/harness/emission.test.ts](packages/eve/src/harness/emission.test.ts)
- [packages/eve/src/harness/emission.ts](packages/eve/src/harness/emission.ts)
- [packages/eve/src/harness/interruptible-stream.ts](packages/eve/src/harness/interruptible-stream.ts)
- [packages/eve/src/harness/ordered-stream-emitter.test.ts](packages/eve/src/harness/ordered-stream-emitter.test.ts)
- [packages/eve/src/harness/ordered-stream-emitter.ts](packages/eve/src/harness/ordered-stream-emitter.ts)
- [packages/eve/src/harness/step-hooks.test.ts](packages/eve/src/harness/step-hooks.test.ts)
- [packages/eve/src/harness/step-hooks.ts](packages/eve/src/harness/step-hooks.ts)
- [packages/eve/src/harness/stream-actions.ts](packages/eve/src/harness/stream-actions.ts)
- [packages/eve/src/harness/tool-call-input-errors.ts](packages/eve/src/harness/tool-call-input-errors.ts)
- [packages/eve/src/harness/tool-loop-compaction-accounting.test.ts](packages/eve/src/harness/tool-loop-compaction-accounting.test.ts)
- [packages/eve/src/harness/tool-loop.test.ts](packages/eve/src/harness/tool-loop.test.ts)
- [packages/eve/src/harness/tool-loop.ts](packages/eve/src/harness/tool-loop.ts)
- [packages/eve/src/harness/types.ts](packages/eve/src/harness/types.ts)
- [packages/eve/src/instrumentation/lifecycle.ts](packages/eve/src/instrumentation/lifecycle.ts)
- [packages/eve/src/instrumentation/native-events.ts](packages/eve/src/instrumentation/native-events.ts)
- [packages/eve/src/instrumentation/runtime.test.ts](packages/eve/src/instrumentation/runtime.test.ts)
- [packages/eve/src/instrumentation/runtime.ts](packages/eve/src/instrumentation/runtime.ts)
- [packages/eve/src/instrumentation/session-context.ts](packages/eve/src/instrumentation/session-context.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.test.ts)
- [packages/eve/src/internal/nitro/routes/channel-dispatch.ts](packages/eve/src/internal/nitro/routes/channel-dispatch.ts)
- [packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts](packages/eve/src/internal/nitro/routes/channel-request-instrumentation.ts)
- [packages/eve/src/public/channels/eve.test.ts](packages/eve/src/public/channels/eve.test.ts)
- [packages/eve/src/public/channels/eve.ts](packages/eve/src/public/channels/eve.ts)
- [packages/eve/src/tracing/agent-action-instrumentation.ts](packages/eve/src/tracing/agent-action-instrumentation.ts)
- [packages/eve/src/tracing/agent-approval-instrumentation.ts](packages/eve/src/tracing/agent-approval-instrumentation.ts)
- [packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts](packages/eve/src/tracing/agent-channel-delivery-instrumentation.ts)
- [packages/eve/src/tracing/agent-otel-provider.test.ts](packages/eve/src/tracing/agent-otel-provider.test.ts)
- [packages/eve/src/tracing/agent-otel-provider.ts](packages/eve/src/tracing/agent-otel-provider.ts)
- [packages/eve/src/tracing/agent-otel-runtime-context.ts](packages/eve/src/tracing/agent-otel-runtime-context.ts)
- [packages/eve/src/tracing/agent-otel-session-context.ts](packages/eve/src/tracing/agent-otel-session-context.ts)
- [packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts](packages/eve/src/tracing/agent-telemetry-contract.integration.test.ts)
- [packages/eve/src/tracing/agent-trace-context-codec.ts](packages/eve/src/tracing/agent-trace-context-codec.ts)
- [packages/eve/src/tracing/agent-trace-context-store.test.ts](packages/eve/src/tracing/agent-trace-context-store.test.ts)
- [packages/eve/src/tracing/agent-trace-context-store.ts](packages/eve/src/tracing/agent-trace-context-store.ts)
- [packages/eve/src/tracing/agent-trace-state.ts](packages/eve/src/tracing/agent-trace-state.ts)
- [packages/eve/src/tracing/install-instrumentation-runtime.ts](packages/eve/src/tracing/install-instrumentation-runtime.ts)
- [packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts](packages/eve/src/tracing/local-instrumentation-runtime.scenario.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This glossary defines Eve-specific terms, abbreviations, and domain concepts essential for understanding the framework's architecture, runtime behavior, authoring model, and integrations.

---

## Core Concepts

### Filesystem-First
Eve organizes agent capabilities using a filesystem-first approach. The directory structure under `agent/` is scanned recursively during compilation and discovery. Each file or folder defines a capability—tools, skills, channels, hooks, extensions, subagents, etc.—with their identifiers derived deterministically from the relative path.

For example, a tool implemented at `agent/tools/get_weather.ts` is referenced as `get_weather`. This convention drives manifest compilation, runtime routing, and telemetry correlation.

**Sources:** [packages/eve/src/compiler/discovery.ts:30-70](), [docs/concepts/sessions-runs-and-streaming.md:10-22]()

---

### Durable Sessions, Turns, and Steps
Eve models conversational interactions as a hierarchy of durable units tracked by unique IDs:

- **Session:** A long-lived conversation context. Durable for up to 30 days by default, maintaining state, history, and context.
- **Turn:** A session's atomic interaction, representing a single user input and its corresponding agent reaction. Turns have sequential IDs.
- **Step:** The smallest durable unit inside a turn, typically representing a single language model call or tool invocation.

These units collectively form the durable **workflow execution** model. The runtime persists the durable session state and can resume from interruptions or process restarts. 

The `turnStep` function marks the durable execution boundary: it wraps one turn's lifecycle, managing language model calls, tool execution, input requests, and state compaction.

**Sources:** [packages/eve/src/execution/workflow-steps.ts:63-127](), [docs/concepts/sessions-runs-and-streaming.md:34-87](), [packages/eve/src/harness/tool-loop.ts:1-185]()

---

### Harness
The **harness** is Eve’s core tool-execution loop driving model interactions and orchestrating tool calls, input resolutions, authorization decisions, and compaction. It manages:

- Language Model (LM) streaming and intermediate events.
- Tool call scheduling and execution.
- Human-in-the-Loop (HITL) blocking and queuing pending approvals.
- Emission of structured trace and lifecycle events.
- Token tracking and context window compaction.

Implemented in `createToolLoopHarness`, the harness consumes model messages, invokes tools with typed inputs/outputs, and emits normalized message events for the runtime protocol.

**Sources:** [packages/eve/src/harness/tool-loop.ts:50-185](), [packages/eve/src/harness/emission.ts:90-130]()

---

### Compaction
Compaction reduces historic message volume to fit into model context window limits by summarizing or pruning prior turns/messages. It is triggered when usage thresholds are crossed and is driven by:

- The `shouldCompact` heuristic checks token counts against limits.
- `compactMessages` creates a checkpoints state for the session history.
- Compaction emits `compaction.requested` and `compaction.completed` events in the stream.

The compaction strategy ensures continuous context without exceeding provider limits.

**Sources:** [packages/eve/src/harness/compaction.ts:70-110](), [docs/concepts/sessions-runs-and-streaming.md:74-75]()

---

### HITL (Human-in-the-Loop)
**HITL** refers to execution pauses requiring human approval, input, or authorization before proceeding. This includes tool call approvals, `ask_question` prompt inputs, and authorization challenges like OAuth flows.

During HITL:

- The harness emits `input.requested` events with pending input batches.
- The session is *parked* awaiting user response (see "Parked Work").
- On receiving input, the session resume is triggered to continue processing.

Eve tracks HITL states with input batches and authorization challenges in the harness state.

**Sources:** [packages/eve/src/harness/input-requests.ts:70-90](), [packages/eve/src/protocol/message.ts:213-220](), [packages/eve/src/harness/tool-loop.ts:113-118]()

---

### Parked Work
Parked work represents any execution suspended while waiting for external input — either human actions (HITL) or asynchronous subagent tasks. While parked:

- The durable session emits a `session.waiting` event.
- Incoming continuation tokens are held.
- No further turns proceed until the park condition is resolved.

Parking is represented as an `action: 'park'` in the durable step result, indicating the session must wait.

**Sources:** [packages/eve/src/execution/workflow-steps.ts:112-122](), [packages/eve/src/harness/tool-loop.ts:115-120]()

---

### Continuation Token
A **continuation token** is a channel-local opaque handle representing the current state or cursor in a conversation (e.g., a Slack thread context). It's distinct from the durable session ID and allows the channel to map incoming events to the correct session backend.

Channels emit and accept continuation tokens to support reconnects, resumptions, and parallel interactions.

**Sources:** [packages/eve/src/harness/types.ts:120-130](), [docs/concepts/sessions-runs-and-streaming.md:18-22]()

---

### Audience
The **audience** designates who can interact with an Eve agent via a channel, defining content policies, observability scopes, and authorization boundaries. Audiences include `public`, `internal`, and `private`.

The concept integrates in context keys and tracing instrumentation to segregate traffic and data visibility.

**Sources:** [packages/eve/src/shared/channel-audience.ts:10](), [packages/eve/src/harness/tool-loop.ts:153-160]()

---

### Manifest
The agent **manifest** is the compiled configuration object derived from the filesystem and authored code. It includes definitions for tools, instructions, channels, schedules, extensions, and more, mapping file paths to runtime entities.

The manifest drives runtime loading, route generation, and workflow execution.

**Sources:** [packages/eve/src/compiler/discovery.ts:20-60](), [packages/eve/src/compiler/compile.ts:30-90]()

---

### Extension
An **extension** is a locally or externally authored package of tools, skills, and integrations that augment an Eve agent's capabilities. Extensions can be installed via the registry and mounted under the `agent/extensions/` directory.

The self-modification system itself is implemented as a special extension mounted as a subagent.

**Sources:** [apps/docs/registry.json:4-192](), [packages/eve-catalog/src/index.ts:60-72]()

---

### Registry Item
A **registry item** is a package or integration published in the Eve registry. It contains metadata, dependencies, and file target mappings for installation via the `eve add` CLI.

Items include channels (e.g., Slack), extensions (e.g., browser automation), memory providers, and more.

**Sources:** [apps/docs/registry.json:5-200](), [apps/docs/lib/integrations/data.ts:10-50]()

---

### ACP (Agent Control Panel)
ACP is Eve's desktop Harness environment implemented as a channel with extended capabilities like steering and background task management. ACP provides authors and users visual feedback, input interfaces, and workflow steering controls.

Buzz is an example ACP adapter channel.

**Sources:** [apps/docs/lib/integrations/data.ts:150-160]()

---

### BYOK (Bring Your Own Key)
A cryptographic configuration mode allowing users to supply their own encryption keys for private data at rest within an agent. BYOK ensures data isolation and compliance with security policies.

**Sources:** Not explicitly defined in code snippets; noted in documentation context for encryption and security.

---

### Steering
**Steering** is the external influence on model generations, such as vetoing, replacement, or amendments to model outputs before they are accepted by the runtime. Used primarily in the harness for interactive session control or HITL approval flows.

The `GenerationSteering` class orchestrates steering decisions.

**Sources:** [packages/eve/src/harness/generation-steering.ts:5-40](), [packages/eve/src/harness/tool-loop.ts:2-20]()

---

### Subagent Pump
The **subagent pump** is the mechanism that manages and tracks background or delegated subagent executions. Subagents run as nested agents each with a scoped session ID; the pump polls or replays subagent task completions and manages their lifecycle.

Subagents are invoked via special tools and managed by the harness and durable workflow engine.

**Sources:** [packages/eve/src/harness/tool-loop.ts:50-180](), [packages/eve/src/subagents/handles/prompt.ts:10-50]()

---

## Technical Terms and Code Pointers

| Term                   | Definition                                                                                  | Code / Files                                                                                  |
|------------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| **Action**             | A request that the model emits to perform a task like calling a tool or subagent invocation.| `ActionsRequestedStreamEvent` in [src/protocol/message.ts:204-212]()                          |
| **Channel**            | Message delivery interface (Slack, Web, Discord, etc.)                                     | `defineChannel` API in [src/public/definitions/channel.ts:60-67]()                           |
| **Compaction**         | Summarizing or pruning historic message history to maintain token limits                   | `compactMessages` function in [src/harness/compaction.ts:70-110]()                           |
| **Connection**         | Remote integration via MCP or OpenAPI with auth and provisioning                            | Registry/connection definitions in [eve-catalog/src/index.ts:40-75]() and [apps/docs/registry.json]() |
| **Continuation Token** | Channel-scoped opaque token for continuation/reconnection                                | Context key and protocol in [src/harness/types.ts:120-130]()                                |
| **Durable Session**    | Persisted conversation execution state across restarts                                    | Managed in [src/execution/workflow-steps.ts:50-128]()                                       |
| **Harness**            | Core runtime orchestrator of LM calls, tools, HITL, and emission                          | `createToolLoopHarness` [src/harness/tool-loop.ts:50-185]()                                 |
| **HITL**               | Human in the Loop—manual approvals/input pauses to execution                            | Input requests in [src/harness/input-requests.ts:60-90](), Events [src/protocol/message.ts:215-219]() |
| **Instruction**        | System prompt instructions guiding the agent behavior                                  | `defineInstructions` [packages/eve/package.json:189-193]()                                  |
| **Sandbox**            | Isolated environment for running tools safely                                         | `defineSandbox` [packages/eve/package.json:139-143]()                                       |
| **Skill**              | Reusable logical units comprised of instructions or code                            | `defineSkill` [packages/eve/package.json:184-188]()                                         |
| **Subagent**           | Nested agent invoked for sub-tasks, managed with a subagent pump                      | Subagent tooling in [src/harness/tool-loop.ts:50-185](), prompt management in [src/subagents/handles/prompt.ts]() |
| **Tool**               | Typed action callable by the model, with input/output validation and authorization    | `defineTool` API [packages/eve/package.json:109-113]()                                     |
| **Turn**               | Single user input/agent output interaction covering one conversation step             | Events and durable execution in [src/protocol/message.ts:156-162]()                         |

---

## Diagrams

### Mapping: Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        NL_Slack["'The agent should talk on Slack'"]
        NL_Weather["'The agent needs to check weather'"]
        NL_Instructions["'The agent must follow these rules'"]
        NL_HITL["'Wait for me to approve this'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        CE_SlackChannel["slackChannel()"]
        CE_DefineTool["defineTool()"]
        CE_DefineInstructions["defineInstructions()"]
        CE_NeedsApproval["needsApproval: true"]
    end

    subgraph "FilesystemSpace" ["Filesystem Space"]
        FS_SlackPath["agent/channels/slack.ts"]
        FS_WeatherTool["agent/tools/get_weather.ts"]
        FS_InstructionsMd["agent/instructions.md"]
    end

    NL_Slack --> CE_SlackChannel
    NL_Weather --> CE_DefineTool
    NL_Instructions --> CE_DefineInstructions
    NL_HITL --> CE_NeedsApproval

    CE_SlackChannel -.-> FS_SlackPath
    CE_DefineTool -.-> FS_WeatherTool
    CE_DefineInstructions -.-> FS_InstructionsMd
```

**Sources:** [packages/eve/src/public/channels/slack/slackChannel.ts:34-36](), [packages/eve/package.json:109-113](), [packages/eve/package.json:189-193](), [apps/docs/lib/integrations/data.ts:170-175]()

---

### Durable Runtime Execution Flow

```mermaid
sequenceDiagram
    participant User as "User / Channel"
    participant Workflow as "Workflow Runtime"
    participant Step as "turnStep (Durable)"
    participant Harness as "ToolLoopHarness"
    participant LM as "LanguageModel (AI SDK)"
    participant Tool as "Tool.execute()"

    User->>Workflow: POST /eve/v1/session (new message)
    Workflow->>Step: turnStep(TurnStepInput)
    Step->>Harness: createToolLoopHarness()
    Harness->>LM: streamText() request to LM
    LM-->>Harness: returns Tool Call requesting approval
    
    alt Human-in-the-Loop (HITL)
        Harness-->>Step: throws ToolInterrupt (pending approval)
        Step-->>Workflow: DurableStepResult action='park' (waiting input)
        Workflow-->>User: HTTP 200 with input.requested event
        User->>Workflow: POST /eve/v1/session (input approved)
        Workflow->>Step: Resumes turnStep with input
    end

    Step->>Harness: Resume tool execution
    Harness->>Tool: execute() tool call
    Tool-->>Harness: returns result
    Harness->>LM: Continue with assistant response
    LM-->>Harness: final assistant message
    Harness-->>Step: StepResult with output
    Step-->>Workflow: DurableStepResult action='done'
    Workflow-->>User: message.completed event
```

**Sources:** [packages/eve/src/execution/workflow-steps.ts:98-127](), [packages/eve/src/harness/tool-loop.ts:50-180](), [docs/concepts/sessions-runs-and-streaming.md:34-87]()

---

## Abbreviations

| Abbreviation | Meaning                                  | Description / Context                                                             | Source Locations                                      |
|--------------|------------------------------------------|----------------------------------------------------------------------------------|-------------------------------------------------------|
| ALS          | AsyncLocalStorage                        | Internal context system for durable state and runtime context storage.           | [packages/eve/src/harness/tool-loop.ts:25-33]()      |
| ACP          | Agent Control Panel                      | Specialized Harness environment, e.g., Buzz ACP channel adapter.                  | [apps/docs/lib/integrations/data.ts:154-159]()       |
| BYOK         | Bring Your Own Key                      | User-supplied encryption keys for secure data handling (not explicit in code).   | Security / documentation context                       |
| CLI          | Command Line Interface                   | The `eve` CLI binary and tooling entrypoint.                                    | [packages/eve/package.json:33-35]()                    |
| HITL         | Human-in-the-Loop                        | Interaction points requiring human approvals or inputs during agent execution.   | [packages/eve/CHANGELOG.md:13-15](), [packages/eve/src/harness/input-requests.ts:70-90]() |
| MCP          | Model Context Protocol                   | Wire protocol used by connections to communicate.                               | [packages/eve-catalog/src/index.ts:25-35]()           |
| NDJSON       | Newline Delimited JSON                   | Streaming format of turn/session events over HTTP.                              | [packages/eve/src/protocol/message.ts:17-19]()        |
| OIDC         | OpenID Connect                          | Authentication protocol used in Vercel Connect for OAuth and identity tokens.    | [apps/docs/lib/integrations/data.ts:32-40]()          |
| TUI          | Terminal User Interface                  | Interactive console interface exposed by `eve dev`.                            | [packages/eve/CHANGELOG.md:57-60](), [docs/reference/cli.md:16-16]() |

---

# Summary

This glossary provides essential definitions and mappings linking Eve’s conceptual model, authoring surface, and runtime implementation. Core concepts like durability, harness, compaction, and HITL illustrate how the system maintains robust conversational state and controlled execution of AI-powered agents.

The diagrams bridge the natural language intent to concrete code entities and runtime operation flow, aiding authors and developers navigating Eve’s complex architecture.

---

**Overall Sources:**  
- [packages/eve/src/harness/tool-loop.ts:1-185]()  
- [packages/eve/src/execution/workflow-steps.ts:20-130]()  
- [packages/eve/src/protocol/message.ts:150-211]()  
- [packages/eve/src/public/definitions/channel.ts:50-70]()  
- [apps/docs/lib/integrations/data.ts:10-60]()  
- [packages/eve-catalog/src/index.ts:40-80]()  
- [apps/docs/registry.json:1-200]()  
- [docs/concepts/sessions-runs-and-streaming.md:1-87]()