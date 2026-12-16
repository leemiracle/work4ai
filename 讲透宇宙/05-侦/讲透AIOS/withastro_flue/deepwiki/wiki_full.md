# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/hello-world/src/agents/session-test.ts](examples/hello-world/src/agents/session-test.ts)
- [examples/hello-world/src/app.ts](examples/hello-world/src/app.ts)
- [knip.json](knip.json)
- [package.json](package.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/lib/terminal.ts](packages/cli/src/lib/terminal.ts)
- [packages/runtime/README.md](packages/runtime/README.md)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This page introduces the Flue repository: a TypeScript framework for building and deploying **autonomous AI agents**. Flue provides a structured way to pair AI models with isolated execution environments, enabling agents to safely execute code, manage filesystems, and perform work across Node.js and Cloudflare Workers.

---

## The Flue Formula: Agent = Function + Hooks + Harness

Flue v2.0 introduces a redesigned architecture where agents are plain TypeScript functions. The core formula defines an agent's capabilities through a composition of hooks within a standard function body, executed within a durable harness [README.md:14-32]().

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Function** | The entrypoint marked with the `'use agent'` directive. | `export function Triage()` [README.md:7-16]() |
| **Hooks** | Composable primitives for models, sandboxes, tools, and skills. | `useModel`, `useSandbox`, `useTool` [README.md:8-8]() |
| **Harness** | The runtime execution engine that manages turns and durability. | `FlueHarness` (internal) [packages/runtime/package.json:87-87]() |

### Key v2.x Model & Architectural Shifts
- **Vite Plugin Model**: Flue is built around `@flue/vite`. Commands like `flue dev` and `flue build` are replaced by standard `vite dev` and `vite build` with the `flue()` plugin [CHANGELOG.md:16-16]().
- **Plain Functions & Directive**: Agents are plain TypeScript functions exported from agent modules, identified via the `'use agent'` directive [README.md:7-16]().
- **Explicit Routing**: File-based routing is removed. Routes are explicitly defined and mounted in `src/app.ts` using `createAgentRouter()` [CHANGELOG.md:17-17]().
- **Slimmed CLI**: The CLI binary (`flue`) is focused on `run`, `init`, `add`, `update`, and `docs` [packages/cli/package.json:12-14]().
- **Workflows Removed**: Workflows are removed in favor of agents with `defineAction` or `init()` handles [CHANGELOG.md:18-18]().

Sources: [README.md:7-32](), [CHANGELOG.md:16-18](), [packages/cli/package.json:12-14]()

---

## Monorepo Structure

Flue is organized as a pnpm monorepo (`pnpm-workspace.yaml`), containing core packages, persistence adapters, channel integrations, applications, blueprints, examples, and test demos [package.json:6-6]().

### Monorepo Dependency Graph

```mermaid
graph TD
    subgraph "CorePackages"
        RUNTIME["@flue/runtime<br/>packages/runtime"]
        VITE["@flue/vite<br/>packages/vite"]
        CLI["@flue/cli<br/>packages/cli"]
        SDK["@flue/sdk<br/>packages/sdk"]
        REACT["@flue/react<br/>packages/react"]
        OTEL["@flue/opentelemetry<br/>packages/opentelemetry"]
    end

    subgraph "AdaptersAndChannels"
        PG["PersistenceAdapters<br/>packages/postgres"]
        CHANNELS["ChannelPackages<br/>packages/channels"]
    end

    subgraph "AppsAndBlueprints"
        WWW["apps/www<br/>Marketing Site"]
        DOCS["apps/docs<br/>Documentation"]
        BLUEPRINTS["blueprints/<br/>Implementation Guides"]
        EXAMPLES["examples/*<br/>Sample Agents"]
        DEMO["demo/<br/>React Chat"]
    end

    VITE --> RUNTIME
    CLI --> VITE
    CLI --> RUNTIME
    SDK --> RUNTIME
    OTEL --> RUNTIME
    PG --> RUNTIME
    CHANNELS --> RUNTIME
    REACT --> SDK
    EXAMPLES --> VITE
    WWW --> SDK
    DOCS --> RUNTIME
    DEMO --> REACT
```
Sources: [package.json:6-6](), [packages/runtime/package.json:12-68](), [packages/cli/package.json:12-14](), [packages/sdk/package.json:1-31]()

### Repository Layout & Packages
- **`packages/runtime`**: Core engine containing hooks, session execution, and subpaths like `/routing`, `/node`, `/cloudflare`, `/adapter`, `/config`, and `/telemetry` [packages/runtime/package.json:12-68]().
- **`packages/vite`**: Vite plugin for agent scanning, virtual modules, and build orchestration [packages/cli/package.json:31-31]().
- **`packages/cli`**: CLI binary (`flue`) for local execution (`run`), project initialization (`init`), and blueprint management (`add`, `update`, `docs`) [packages/cli/package.json:12-14]().
- **`packages/sdk`**: Conversation-scoped client SDK (`@flue/sdk`) for consuming deployed agent endpoints [packages/sdk/package.json:1-31]().
- **`packages/react`**: React bindings (`@flue/react`) providing hooks like `useFlueAgent` [packages/sdk/package.json:1-31]().
- **`packages/opentelemetry`**: OpenTelemetry tracing instrumentation adapter (`@flue/opentelemetry`) [packages/sdk/package.json:1-31]().
- **Persistence Adapters**: Packages such as `@flue/postgres`, libsql, redis, mongodb, and mysql [README.md:74-74]().
- **Channel Packages**: Dedicated channel packages for platform integrations (Slack, Teams, Discord, GitHub, etc.) [README.md:54-54]().
- **Apps & Blueprints**: Marketing site (`apps/www`), documentation portal (`apps/docs`), implementation blueprints (`blueprints/`), example agents (`examples/`), and interactive demos (`demo/`) [package.json:19-19]().

Sources: [package.json:6-38](), [packages/runtime/package.json:12-68](), [packages/cli/package.json:12-14]()

---

## Execution Targets & Recent Runtime Additions

Flue supports two primary execution targets, auto-detected by the Vite plugin configuration:

| Target | Build Output | Persistence | Sandbox |
| :--- | :--- | :--- | :--- |
| **Node.js** | `dist/server.mjs` | `PersistenceAdapter` (Postgres, SQLite) via `db.ts` | `local()` host access |
| **Cloudflare** | Virtual Worker Entry | One Durable Object per Agent (SQLite) | `cloudflareSandbox()` |

### Code Entity Mapping: Build to Runtime

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["TriageBugReport"]
        INST["ConfigureLocalTools"]
    end

    subgraph "CodeEntitySpace"
        AGENT["Triage()<br/>'use agent'"]
        HOOKS["useModel()<br/>useSandbox(local())"]
        ROUTER["createAgentRouter()"]
        APP["app.ts"]
    end

    subgraph "ExecutionSpace"
        NODE["Node.js<br/>dist/server.mjs"]
        CF["CloudflareWorkers<br/>Durable Objects"]
    end

    PROMPT --> AGENT
    INST --> HOOKS
    AGENT --> ROUTER
    ROUTER --> APP
    APP --> NODE
    APP --> CF
```
Sources: [README.md:7-32](), [packages/runtime/package.json:21-24]()

### Recent Additions & Stability Enhancements
- **`idempotencyKey` Deduplication**: Incoming submissions support deduplication via explicit idempotency keys, generating `sub_ik_` prefixed submission IDs.
- **`@flue/runtime/telemetry` Subpath**: A dedicated telemetry subpath provides shared backend-neutral telemetry and content capture helpers [packages/runtime/package.json:37-40]().
- **Deadline Enforcement**: Introduced the `enforce_deadline` `FlueEvent` operation to mark signaled grace windows and force-settle orphaned or hung submissions [CHANGELOG.md:42-42]().

Sources: [CHANGELOG.md:41-42](), [packages/runtime/package.json:37-40](), [README.md:16-32]()

---

## Next Steps & Child Pages

This is a parent page. For detailed technical information and step-by-step guides, see the corresponding child pages:

- **[Getting Started](#1.1)**: Setup guide covering prerequisites, package installation, Vite configuration, and running your first agent.
- **[Migration Guide (v1 → v2)](#1.2)**: Upgrading instructions from beta to v2.x, covering routing changes, plain function agents, and SDK updates.
- **[Contributing & Repository Workflow](#1.3)**: Monorepo development guidelines, changesets release flow, and CI/CD automation.

Sources: [CHANGELOG.md:16-18](), [package.json:11-27]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/docs/src/content/docs/cli/docs.md](apps/docs/src/content/docs/cli/docs.md)
- [apps/docs/src/content/docs/cli/overview.md](apps/docs/src/content/docs/cli/overview.md)
- [apps/docs/src/content/docs/cli/run.md](apps/docs/src/content/docs/cli/run.md)
- [apps/www/src/code-snippets.ts](apps/www/src/code-snippets.ts)
- [apps/www/src/pages/index.astro](apps/www/src/pages/index.astro)
- [apps/www/src/pages/start.md.ts](apps/www/src/pages/start.md.ts)
- [apps/www/src/styles/global.css](apps/www/src/styles/global.css)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/runtime/README.md](packages/runtime/README.md)
- [packages/sdk/README.md](packages/sdk/README.md)

</details>



This page covers the setup, configuration, and initial execution of a Flue project. Flue is a TypeScript framework for building autonomous AI agents via the **Agent Function** model, where agents are implemented as plain TypeScript functions enhanced by runtime **Agent Hooks**.

## Prerequisites and Installation

Flue requires **Node.js >= 22.19** to support modern runtime capabilities and built-in SQLite features [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-103]().

To start a new project, install the core runtime, CLI, and Vite plugin dependencies:

```bash
npm install @flue/runtime @flue/cli
npm install -D @flue/vite vite
```

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:19-24](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:19-24](), [apps/docs/src/content/docs/cli/overview.md:13-17]()

---

## Project Scaffolding and AI-Guided Onboarding

The primary mechanism for initializing a Flue project is the `flue init` command, which configures the file structure, configuration files, and starter agent code [apps/docs/src/content/docs/cli/overview.md:27-27]().

```bash
# Initialize a Node.js target project
npx flue init my-agent --target node

# Initialize a Cloudflare Workers target project
npx flue init my-worker --target cloudflare
```

### AI-Guided Onboarding Endpoint (`/start.md`)
Flue exposes an onboarding endpoint at `/start.md` (hosted at `flueframework.com/start.md`) designed to guide coding agents and LLMs through requirement gathering and project scaffolding [apps/www/src/pages/start.md.ts:20-80](). The endpoint provides structured instructions for agents to invoke `flue init` with appropriate target flags (`--target node` or `--target cloudflare`) [apps/www/src/pages/start.md.ts:72-78]().

Sources: [apps/docs/src/content/docs/cli/overview.md:27-27](), [apps/www/src/pages/start.md.ts:20-80]()

---

## Core Configuration

### Vite Configuration (`vite.config.ts`)
Flue integrates into Vite build pipelines using the `flue()` plugin from `@flue/vite` [apps/docs/src/content/docs/cli/overview.md:9-9]().

```ts
import { flue } from '@flue/vite';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [flue()],
});
```
*Note: When deploying to Cloudflare Workers, the `flue()` plugin must precede `@cloudflare/vite-plugin` in the plugins array [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:33-34]().*

### Global Configuration (`flue.config.ts`)
Global project settings are declared in `flue.config.ts` using `defineConfig` imported from `@flue/runtime/config`.

**Diagram: Configuration & Build Initialization**
```mermaid
graph TD
    subgraph "ConfigurationSpace"
        A["FlueConfigDefineConfig"]
        B["ViteConfigFluePlugin"]
    end
    subgraph "ExecutionTargets"
        C["NodeJsTarget"]
        D["CloudflareWorkersTarget"]
    end
    A -->|Configures| B
    B -->|Builds| C
    B -->|Builds| D
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:28-35](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40]()

---

## Writing Your First Agent

An agent is a TypeScript module containing an exported function annotated with the `'use agent'` directive [apps/docs/src/content/docs/guide/building-agents.md:17-24](). It returns a string representing instructions for the model.

```ts
'use agent';
import { useModel } from '@flue/runtime';

export function Hello() {
  useModel('anthropic/claude-sonnet-4-6');
  return "You are a helpful assistant named Flue.";
}

Hello.agentName = 'hello-agent';
```

### Natural Language to Code Entity Bridge
The relationship between high-level agent instructions and underlying execution entities is modeled below:

**Diagram: AgentEntityMapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SystemInstructionsMarkdown"]
        B["UserMessage"]
    end

    subgraph "CodeEntitySpace"
        C["UseAgentDirective"]
        D["AgentFunctionHello"]
        E["UseModelHook"]
        F["FlueHarness"]
        G["SessionConversation"]
    end

    A -->|ReturnedBy| D
    C -->|EnablesScan| D
    D -->|ExecutedBy| F
    E -->|Configures| F
    B -->|IngestedBy| G
    G -->|ContextFor| F
```
Sources: [apps/docs/src/content/docs/guide/building-agents.md:15-55](), [apps/docs/src/content/docs/guide/models.md:13-21]()

---

## Routing and Application Entry (`app.ts`)

Application routing is explicitly defined in `src/app.ts` using `createAgentRouter()` from `@flue/runtime/routing` [apps/docs/src/content/docs/guide/routing.md:9-15]().

```ts
import { createAgentRouter } from '@flue/runtime/routing';
import { Hono } from 'hono';
import { Hello } from './agents/hello.ts';

const app = new Hono();
app.route('/agents/hello', createAgentRouter(Hello));

export default app;
```

**Diagram: RequestFlowToAgent**
```mermaid
sequenceDiagram
    participant U as "UserClient"
    participant R as "CreateAgentRouter"
    participant H as "FlueHarness"
    participant A as "AgentFunction"

    U->>R: "POST /agents/hello/:id"
    R->>H: "dispatch(message)"
    H->>A: "render()"
    A-->>H: "Instructions + Hooks"
    H->>H: "Inference (LLM)"
    H-->>U: "202 Accepted (submissionId)"
```
Sources: [apps/docs/src/content/docs/guide/routing.md:49-61](), [apps/docs/src/content/docs/guide/routing.md:72-81]()

---

## Execution Targets

### 1. Development Server (`vite dev`)
Start the local development server with Hot Module Replacement (HMR) and automatic scanning of `'use agent'` modules:
```bash
npx vite dev
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:99-103]()

### 2. One-Shot CLI Execution (`flue run`)
For script execution, local testing, or CI/CD pipelines without running an HTTP server, use `flue run` [apps/docs/src/content/docs/cli/run.md:13-15](). It loads the agent module directly, streams execution logs to `stderr`, and prints the assistant reply to `stdout` [apps/docs/src/content/docs/cli/run.md:15-17]().

```bash
npx flue run src/agents/hello.ts --message "Hello!" --id my-test-conv
```
Sources: [apps/docs/src/content/docs/cli/run.md:13-17]()

### 3. Production Build (`vite build`)
Compile the application for production deployment using Vite [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-132]().
- **Node.js**: Generates a self-starting server entry (`dist/server.mjs`) [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-132]().
- **Cloudflare Workers**: Compiles worker entrypoints where each agent maps to a distinct Durable Object class (e.g., `FlueHelloAgent`) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:97-101]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-135](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:97-101]()

---

# Page: Migration Guide (v1 → v2)

# Migration Guide (v1 → v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This guide details the transition from Flue 1.0.0-beta.x to v2.x. The v2.x release represents a fundamental redesign of the framework's execution model, moving from a custom CLI-driven runtime to a standard Vite-based plugin architecture with explicit routing and plain agent function definitions.

Sources: [CHANGELOG.md:1-42](), [packages/cli/package.json:1-48]()

## 1. Build System: From `flue` CLI to Vite Plugin

In v1, the `flue` CLI owned the development server and build process. In v2, Flue is integrated as a standard Vite plugin provided by `@flue/vite`, leveraging Vite's ecosystem for both Node.js and Cloudflare Workers targets.

*   **Change:** `flue dev` and `flue build` commands are removed [CHANGELOG.md:1-42]().
*   **Action:** Install `@flue/vite` and include the `flue()` plugin in `vite.config.ts` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40]().
*   **Execution:** Use standard Vite commands (`vite dev` and `vite build`).
*   **Output:** The Node.js target emits a standard entry point at `dist/server.mjs` [CHANGELOG.md:1-42]().

For Cloudflare Workers, the `flue()` plugin must precede `@cloudflare/vite-plugin` in the plugins array, using `flueWorkerConfig()` to wire generated Worker entries and per-agent Durable Object bindings [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40]().

Sources: [CHANGELOG.md:1-42](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40](), [packages/cli/package.json:29-38]()

## 2. Routing: Explicit `app.ts` vs. File-Based

v2 removes automatic file-based routing for agents and channels. All routes must now be explicitly mounted in a required `src/app.ts` routing map [packages/runtime/package.json:21-24]().

*   **Change:** `src/agents/*` and `src/channels/*` directories no longer auto-register HTTP routes [apps/docs/src/content/docs/guide/routing.md:1-24]().
*   **Mechanism:** Use `createAgentRouter()` from `@flue/runtime/routing` to mount agent sub-routers explicitly on a Hono-compatible application [packages/runtime/package.json:21-24](), [apps/docs/src/content/docs/guide/routing.md:14-23]().
*   **Durable Identity:** Routing is decoupled from storage identity; an agent's durable storage identity is derived from its exported function name or an `agentName` static [packages/runtime/package.json:1-105]().

Sources: [apps/docs/src/content/docs/guide/routing.md:1-24](), [packages/runtime/package.json:1-24]()

## 3. Agent Definitions: Plain Functions with `use agent`

The `defineAgent()` wrapper helper is removed. Agents are now plain exported TypeScript functions prefixed with the `'use agent'` directive [packages/runtime/package.json:1-105]().

*   **Directive:** `'use agent'` must be the literal first statement in the agent module [packages/runtime/package.json:1-105](), [apps/docs/src/content/docs/guide/building-agents.md:81-96]().
*   **Hooks:** Configuration and state management are handled via execution hooks (`useModel()`, `useTool()`, `usePersistentState()`) invoked during every render turn [apps/docs/src/content/docs/guide/building-agents.md:49-78]().

Sources: [apps/docs/src/content/docs/guide/building-agents.md:49-110](), [packages/runtime/package.json:1-105]()

## 4. Workflows Removed: Use Agents with Actions

The entire workflow system (`defineWorkflow`, `invoke`, run stores) has been deleted [CHANGELOG.md:1-42]().

*   **Migration:** Replace workflows with standard agents driven via `dispatch()`, `start()`, and `init()` handles [apps/docs/src/content/docs/guide/workflows.md:63-82]().
*   **Scripts:** Standalone script execution utilizes `init()` or `start()` instead of workflow run bodies [apps/docs/src/content/docs/guide/workflows.md:63-82]().

Sources: [CHANGELOG.md:1-42](), [apps/docs/src/content/docs/guide/workflows.md:1-82]()

## 5. SDK & React Client Changes

The SDK no longer addresses agents globally by name via deployment-wide client properties [packages/sdk/package.json:1-38]().

*   **Change:** `client.agents` and `listAgents()` are removed from `@flue/sdk` [packages/sdk/package.json:1-38]().
*   **Action:** Instantiate a conversation-scoped client using `createFlueClient({ url })` [apps/docs/src/content/docs/guide/workflows.md:92-98]().
*   **React:** `useFlueAgent({ url })` replaces name-based hooks in `@flue/react` [packages/sdk/package.json:1-38]()

Sources: [packages/sdk/package.json:1-38]()

## Renamed & Removed APIs

| v1 API | v2 Replacement | Notes |
| :--- | :--- | :--- |
| `defineConfig` (from `@flue/cli/config`) | `defineConfig` (from `@flue/runtime/config`) | Moved to runtime package [packages/runtime/package.json:25-28]() |
| `dispatch(name, ...)` | `dispatch(agentFunction, ...)` | Takes imported agent function reference [packages/runtime/package.json:1-105]() |
| `dispatchId` | `submissionId` | Renamed across SDK and Runtime [CHANGELOG.md:1-42]() |
| `AgentPromptImage` | `DeliveredAttachment` | Renamed in SDK and React [packages/sdk/package.json:1-38]() |
| `?wait=result` | SDK `wait()` | HTTP POSTs strictly return `202 Accepted` [CHANGELOG.md:1-42]() |

Sources: [CHANGELOG.md:1-42](), [packages/runtime/package.json:25-28](), [packages/sdk/package.json:1-38]()

### Data Flow: v1 vs v2 Dispatch

Title: "DispatchLogicMigration"
```mermaid
graph TD
    subgraph "v1_Deprecated"
        A1["dispatch('Triage', { id: '123', input: 'hi' })"] --> B1["GlobalAgentRegistry"]
        B1 --> C1["LookupByStringName"]
    end

    subgraph "v2_Current"
        A2["import{Support}from'./agents/support.ts'"] --> B2["dispatch(Support,{id:'123',message:{kind:'user',body:'hi'}}y)"]
        B2 --> C2["getRegisteredAgentIdentity(agent)"]
        C2 --> D2["RuntimeIdentityFunctionNameOrAgentNameStatic"]
    end
```
Sources: [CHANGELOG.md:1-42](), [packages/runtime/package.json:1-105]()

### Technical Implementation: The `DeliveredMessage`

In v2, the `input` field in `dispatch()` and the direct HTTP body are unified under the `DeliveredMessage` type [CHANGELOG.md:1-42]().

*   `kind: 'user'`: Standard chat turn with optional `attachments` [packages/runtime/package.json:1-105]().
*   `kind: 'signal'`: Structured event payloads (webhooks, system triggers) [packages/runtime/package.json:1-105]().

Title: "NaturalLanguageToCodeEntitySpace"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["UserMessage"]
        NL2["WebhookOrEvent"]
        NL3["ImageUpload"]
    end

    subgraph "CodeEntitySpace"
        CE1["DeliveredMessageKindUser"]
        CE2["DeliveredMessageKindSignal"]
        CE3["DeliveredAttachment"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 -->|"contains"| CE3
```
Sources: [CHANGELOG.md:1-42](), [packages/runtime/package.json:1-105]()

### Agent Hook Mapping Space

Title: "NaturalLanguageToAgentHooks"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL4["LLMModelSelection"]
        NL5["FileSandboxEnvironment"]
        NL6["ExecutableTools"]
    end

    subgraph "CodeEntitySpace"
        CE4["useModel"]
        CE5["useSandbox"]
        CE6["useTool"]
    end

    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
```
Sources: [apps/docs/src/content/docs/guide/building-agents.md:49-78](), [packages/runtime/package.json:1-105]()

---

# Page: Contributing & Repository Workflow

# Contributing & Repository Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flue/agents/pr-redirect.ts](.flue/agents/pr-redirect.ts)
- [.flue/lib/github.ts](.flue/lib/github.ts)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/01-bug-report.md](.github/ISSUE_TEMPLATE/01-bug-report.md)
- [.github/workflows/approve-contributor.yml](.github/workflows/approve-contributor.yml)
- [.github/workflows/pr-redirect.yml](.github/workflows/pr-redirect.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/hello-world/src/agents/session-test.ts](examples/hello-world/src/agents/session-test.ts)
- [examples/hello-world/src/app.ts](examples/hello-world/src/app.ts)
- [knip.json](knip.json)
- [package.json](package.json)
- [packages/cli/src/lib/terminal.ts](packages/cli/src/lib/terminal.ts)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

This page documents the repository workflow, monorepo management via pnpm workspaces and Turbo, static analysis configuration, changesets release orchestration, self-hosted repository automation agents (`.flue/`), and AI coding conventions for the Flue repository (`https://github.com/withastro/flue`) [package.json:1-38](), [AGENTS.md:1-53]().

---

## 1. Monorepo Organization & Task Graph

The repository is structured as a pnpm workspace defined by `pnpm-workspace.yaml` and managed via Turbo tasks in `package.json` [package.json:1-38](), [pnpm-workspace.yaml:1-2](). Workspace packages include `@flue/runtime` (`packages/runtime`), `@flue/vite` (`packages/vite`), `@flue/cli` (`packages/cli`), `@flue/sdk` (`packages/sdk`), and `@flue/react` (`packages/react`) [package.json:26](), [AGENTS.md:35-43]().

The root `package.json` configures parallel script execution for `dev`, `build`, `test`, `check`, `check:lint`, `check:knip`, `check:types`, and `format` [package.json:11-23]().

Title: Monorepo Task Graph and Package Architecture
```mermaid
graph TD
    subgraph "Natural Language Space: Workspace Root"
        RootConfig["Workspace Root package.json"]
        WorkspaceYaml["pnpm-workspace.yaml"]
    end

    subgraph "Code Entity Space: Packages"
        RuntimePkg["packages/runtime"]
        VitePkg["packages/vite"]
        CliPkg["packages/cli"]
        SdkPkg["packages/sdk"]
        ReactPkg["packages/react"]
    end

    subgraph "Code Entity Space: Execution Tasks"
        TurboBuild["turbo build [package.json:13]()"]
        TurboTest["turbo test [package.json:14]()"]
        CheckTypes["turbo run check:types [package.json:19]()"]
    end

    WorkspaceYaml --> RuntimePkg
    WorkspaceYaml --> VitePkg
    WorkspaceYaml --> CliPkg
    WorkspaceYaml --> SdkPkg
    WorkspaceYaml --> ReactPkg

    RootConfig --> TurboBuild
    RootConfig --> TurboTest
    RootConfig --> CheckTypes

    TurboBuild --> RuntimePkg
    TurboBuild --> VitePkg
    TurboBuild --> CliPkg
    TurboBuild --> SdkPkg
    TurboBuild --> ReactPkg

    classDef default stroke:#000,fill:none;
```

Sources: `[package.json:1-43]`, `[pnpm-workspace.yaml:1-2]`, `[AGENTS.md:35-43]()`

---

## 2. Code Quality, Linting & Dead Code Analysis

Code style, formatting, and unused dependency checking are enforced via strict root-level commands:

- **Biome (`biome.jsonc`)**: Handles rapid linting and formatting via `biome lint .` and `biome check . --write` [package.json:17-21]().
- **Knip (`knip.json`)**: Detects unused files, unexported symbols, and dead dependencies across packages, explicitly scanning virtual or dynamic entrypoints such as `.flue/{app,cloudflare,agents/*,workflows/*}.{ts,mts,js,mjs}` [knip.json:1-15]().

Title: Code Quality Validation Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space: Quality Checkers"
        BiomeLint["biome lint . [package.json:17]()"]
        KnipCheck["knip [package.json:17]()"]
        PrettierFormat["prettier . --write [package.json:22]()"]
    end

    subgraph "Configuration Entities"
        BiomeConfig["biome.jsonc"]
        KnipConfig["knip.json"]
    end

    BiomeConfig --> BiomeLint
    KnipConfig --> KnipCheck

    classDef default stroke:#000,fill:none;
```

Sources: `[package.json:17-22]`, `[knip.json:1-15]()`

---

## 3. Release Flow & Changesets Management

Public packages are versioned and published using Changesets [CONTRIBUTING.md:63](). The workspace configuration groups all `@flue/*` packages under a fixed versioning policy, ensuring atomic upgrades across runtime, CLI, Vite plugin, SDK, and React bindings.

Pull requests merged into `main` containing changeset files generate a consolidated versioning PR. Merging that PR triggers the release workflow (`.github/workflows/release.yml`), compiling package distributions and publishing to npm [CONTRIBUTING.md:63]().

Sources: `[CONTRIBUTING.md:63]()`

---

## 4. Self-Hosted Repository Automation Agents (`.flue/`)

Repository operations are automated using self-hosted Flue agents located in the `.flue/` directory. These agents are executed via the CLI command `flue run` inside GitHub Actions workflows [.flue/agents/pr-redirect.ts:5-10]().

### PR Redirection Automation

The nightly workflow `.github/workflows/pr-redirect.yml` sweeps open non-maintainer pull requests, exempting approved contributors listed in `.github/APPROVED_CONTRIBUTORS` and PRs with maintainer `eyes` reaction vetoes [.github/workflows/pr-redirect.yml:1-125](). For each target PR, it executes the automation agent `.flue/agents/pr-redirect.ts`:

```bash
flue run .flue/agents/pr-redirect.ts --id pr-redirect-<n> --message "Redirect PR #<n>"
```
[.flue/agents/pr-redirect.ts:9-10]()

Title: Natural Language to Code Entity Mapping for PR Redirect Agent
```mermaid
graph TD
    subgraph "Natural Language Space"
        GitHubWebhook["Nightly GitHub Workflow Scheduler"]
        PullRequest["Open Non-Maintainer Pull Request"]
    end

    subgraph "Code Entity Space: Automation Pipeline"
        WorkflowFile[".github/workflows/pr-redirect.yml"]
        AgentEntry[".flue/agents/pr-redirect.ts"]
        AgentFn["PrRedirect() [.flue/agents/pr-redirect.ts:66]()"]
        SandboxCall["useSandbox(local({ env })) [.flue/agents/pr-redirect.ts:77]()"]
        ToolDef["useTool({ name: 'redirect_pr' }) [.flue/agents/pr-redirect.ts:79]()"]
        GithubLib[".flue/lib/github.ts"]
        CreateIssue["createIssue() [.flue/lib/github.ts:84]()"]
    end

    GitHubWebhook --> WorkflowFile
    PullRequest --> WorkflowFile
    WorkflowFile -->|flue run| AgentEntry
    AgentEntry --> AgentFn
    AgentFn --> SandboxCall
    AgentFn --> ToolDef
    ToolDef --> GithubLib
    GithubLib --> CreateIssue

    classDef default stroke:#000,fill:none;
```

The agent uses `useModel('anthropic/claude-opus-4-6')` [.flue/agents/pr-redirect.ts:67](), an isolated local sandbox with restricted environment variables via `useSandbox(local({ env }))` [.flue/agents/pr-redirect.ts:77](), and deterministic fallback execution via `.flue/lib/github.ts` using `FREDKBOT_GITHUB_TOKEN` [.flue/agents/pr-redirect.ts:73-75](), [.flue/lib/github.ts:17-25]().

### Contributor Approval Workflow

The workflow `.github/workflows/approve-contributor.yml` processes issue and discussion comments containing `lgtm+` issued by repository maintainers (`admin` or `maintain`), appending approved contributor accounts directly to `.github/APPROVED_CONTRIBUTORS` [.github/workflows/approve-contributor.yml:1-121](), [.github/APPROVED_CONTRIBUTORS:1-5]().

Sources: `[.github/workflows/pr-redirect.yml:1-177]`, `[.github/workflows/approve-contributor.yml:1-122]`, `[.github/APPROVED_CONTRIBUTORS:1-6]`, `[.flue/agents/pr-redirect.ts:1-177]`, `[.flue/lib/github.ts:1-100]()`

---

## 5. AI Coding Agent Conventions (`AGENTS.md`)

AI coding assistants operating within the repository must comply with architectural conventions specified in `AGENTS.md`:

- **Agent Definition**: A capitalized, exported plain function where Flue hooks attach tools, instructions, and state [AGENTS.md:16-19]().
- **Agent Module**: A source file initiated with the `'use agent'` directive [AGENTS.md:20-21]().
- **Routing & Execution**: Explicit routing maps reside in `app.ts` via `createAgentRouter()` [examples/hello-world/src/app.ts:87-101](), while runtime invocation uses `dispatch()` [AGENTS.md:29-31]().

Sources: `[AGENTS.md:1-53]`, `[examples/hello-world/src/app.ts:87-101]()`

---

## 6. Validation & Smoke Testing

Documentation packaging and core workspace assumptions are verified using type checking and lint scripts [package.json:16-19](). Engineers run `pnpm check` to execute builds, lints, knip checks, and unit tests across the monorepo [package.json:16]().

Sources: `[package.json:11-23]()`

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of the overall system architecture of Flue. Following the v2.x model, Flue is built as a **Vite-integrated agent harness** (`@flue/vite`) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11](). The core architecture centers on the **Agent Function model**: agents are plain TypeScript functions decorated with the `'use agent'` directive [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:60-60](). The build system scans these directives, derives durable identities, and generates routing and deployment artifacts for either Node.js or Cloudflare Workers targets [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11]().

As a parent page, this overview covers the high-level system interactions. For deep technical details, see the child pages:
- [Core Concepts](#2.1) — Detailed breakdown of agent functions, hooks, `FlueHarness` [packages/runtime/src/harness.ts:102-102](), `Session` [packages/runtime/src/session.ts:4-7](), compaction, skills, MCP, and durable submissions.
- [Package Structure](#2.2) — Overview of `@flue/vite`, `@flue/runtime` [packages/runtime/src/index.ts](), `@flue/cli`, `@flue/sdk`, persistence adapters, and channel packages.
- [Deployment Models](#2.3) — Comparison between Node.js (`dist/server.mjs`, `PersistenceAdapter`, `local()`) and Cloudflare Workers (Durable Objects, built-in SQLite).

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-60]()

## System Architecture

Flue bridges **Natural Language Space** (LLM reasoning and skill instructions) with **Code Entity Space** (TypeScript execution, hooks, harness, and sandboxes) through an explicit hook-based render cycle.

Title: Flue Agent Runtime Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        MODEL["PromptModel<br/>(packages/runtime/src/types.ts)"]
        SKILLS["SkillReference<br/>(packages/runtime/src/types.ts)"]
    end

    subgraph "Code Entity Space"
        AGENT_FN["AgentFunction<br/>(packages/runtime/src/types.ts)"]
        HOOKS["Agent Hooks<br/>(packages/runtime/src/index.ts)"]
        HARNESS["FlueHarness<br/>(packages/runtime/src/harness.ts)"]
        SESSION["Session<br/>(packages/runtime/src/session.ts)"]
    end

    subgraph "Execution Space"
        SANDBOX["Sandbox<br/>(packages/runtime/src/types.ts)"]
        ADAPTER["PersistenceAdapter<br/>(packages/runtime/src/internal.ts)"]
        DS["ConversationStreamStore<br/>(packages/runtime/src/internal.ts)"]
    end

    AGENT_FN --> HOOKS
    HOOKS --> HARNESS
    HARNESS --> SESSION
    SESSION <--> MODEL
    SESSION --> SKILLS
    SESSION --> SANDBOX
    SESSION <--> ADAPTER
    SESSION --"Events"--> DS
```
Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:4-17](), [packages/runtime/src/types.ts:121-190](), [packages/runtime/src/internal.ts:14-85]()

In this architecture:
- **Agent Function (`AgentFunction`)**: The exported function entry point marked with `'use agent'` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:60-60]().
- **Agent Hooks (`packages/runtime/src/index.ts`)**: Programmatic functions (`useModel`, `useTool`, `useSandbox`, `useSkill`) called during the render pass to configure the agent's runtime [packages/runtime/src/index.ts:60-75]().
- **Harness & Session (`FlueHarness`, `Session`)**: The internal execution engine managing turns, model interaction, and tool dispatch [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:4-7]().
- **Persistence & Streams**: Durable conversation storage handled by `PersistenceAdapter` and `ConversationStreamStore` [packages/runtime/src/internal.ts:14-85]().

Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:4-7](), [packages/runtime/src/types.ts:121-190](), [packages/runtime/src/internal.ts:14-85](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:60-60]()

## Vite Plugin Build and Explicit Routing System

The build system relies on the `@flue/vite` plugin to scan source directories, parse directives, and generate virtual modules and entry points. Routing is explicit, defined by the developer in `src/app.ts` using `createAgentRouter()` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86]().

Title: Vite Plugin Build and Routing Pipeline
```mermaid
graph LR
    subgraph "Source Space"
        AGENT_SRC["Agent Module<br/>(src/agents/*.ts)"]
        APP_ROUTE["Route Map<br/>(src/app.ts)"]
    end

    subgraph "Vite Plugin Space (@flue/vite)"
        SCAN["Agent Scan<br/>(scanAgents)"]
        TRANSFORM["Module Transform<br/>(Identity Stamping)"]
        VIRTUAL["Virtual Modules<br/>(virtual:flue/agents)"]
    end

    subgraph "Target Output Space"
        NODE_OUT["Node.js Output<br/>(dist/server.mjs)"]
        CF_OUT["Cloudflare Output<br/>(Durable Object Classes)"]
    end

    AGENT_SRC --> SCAN
    SCAN --> TRANSFORM
    TRANSFORM --> VIRTUAL
    VIRTUAL --> APP_ROUTE
    APP_ROUTE --> NODE_OUT
    APP_ROUTE --> CF_OUT
```
Sources: [packages/runtime/src/index.ts:98-105](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-86]()

- **Directive Scan**: The plugin scans for modules containing `'use agent'` and extracts agent names from exported capitalized functions or `agentName` statics [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:57-60]().
- **Explicit Routing**: `app.ts` acts as the route map, mounting agent routers via `createAgentRouter()` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86]().
- **Virtual Modules**: Flue exposes virtual modules to link discovered agents into the build output [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11]().

Sources: [packages/runtime/src/index.ts:98-105](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-86]()

## Execution Flow and Durable Streams

Flue handles messages via a unified input model (`DeliveredMessage`) processed through `dispatch()` or direct HTTP endpoints [packages/runtime/src/types.ts:67-76](), [packages/runtime/src/runtime/flue-app.ts:71-93]().

| Phase | Description | Key Code Symbols |
| :--- | :--- | :--- |
| **Admission** | Validates incoming payloads, assigns `submissionId`, and checks `idempotencyKey` deduplication. | `AgentDispatchRequest`, `DispatchReceipt`, `parseDeliveredInput` [packages/runtime/src/types.ts:86-122](), [packages/runtime/src/runtime/handle-agent.ts:108-118]() |
| **Render** | Executes the agent function to re-render hook bindings and configure tools/models. | `AgentFunction`, `useModel`, `useTool` [packages/runtime/src/index.ts:69-76](), [packages/runtime/src/types.ts:121-121]() |
| **Inference & Action** | Interacts with LLM models and executes tools within the active sandbox environment. | `PromptModel`, `Sandbox`, `Session` [packages/runtime/src/session.ts:4-26](), [packages/runtime/src/types.ts:165-172]() |
| **Settlement & Streams** | Appends records to durable conversation streams and settles submissions. | `ConversationStreamStore`, `ConversationRecord` [packages/runtime/src/internal.ts:36-40](), [packages/runtime/src/internal.ts:81-85]() |

Sources: [packages/runtime/src/index.ts:69-76](), [packages/runtime/src/session.ts:4-26](), [packages/runtime/src/internal.ts:36-85](), [packages/runtime/src/types.ts:67-122](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/runtime/handle-agent.ts:108-118]()

## Package Relationships

The Flue monorepo organizes its packages into distinct responsibilities: `@flue/runtime` provides core execution primitives, `@flue/vite` handles build transformations, `@flue/cli` provides local workflow commands, and `@flue/sdk` and `@flue/react` serve client integrations.

For detailed package breakdowns, see [Package Structure](#2.2). For deployment model specifics, see [Deployment Models](#2.3).

Sources: [packages/runtime/src/index.ts:1-204]()

---

**Child Pages:**
- [Core Concepts](#2.1) — Detailed definition of agent functions, hooks, sessions, sandboxes, MCP, skills, compaction, and durable submission streams.
- [Package Structure](#2.2) — Comprehensive overview of `@flue/vite`, `@flue/runtime`, `@flue/cli`, `@flue/sdk`, `@flue/react`, persistence adapters, and channel packages.
- [Deployment Models](#2.3) — Comparison between Node.js and Cloudflare Workers deployment targets and build configurations.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)

</details>



## Purpose and Scope

This page defines the fundamental concepts of the Flue framework. Flue is a TypeScript framework for building and deploying autonomous AI agents where every agent is a plain TypeScript function paired with hooks and a dedicated execution environment.

Flue features a Vite plugin (`@flue/vite`) build system. The core formula is **Agent = Function + Hooks + Harness**. Workflows are removed in favor of agents using actions or `init()` handles for orchestration.

---

## Concept Overview

Flue bridges "Natural Language Space" (instructions, skills) with "Code Entity Space" (agent functions, hooks, sandboxes).

### Natural Language Space to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        USE_AGENT["'use agent' directive"]
        SKILLS_MD["skills/.md"]
        ROLES_MD["roles/.md"]
    end

    subgraph "CodeEntitySpace"
        AGENT_FUNC["Agent Function"]
        HOOKS["Agent Hooks"]
        HARNESS["FlueHarness"]
        SESSION["Session"]
    end

    subgraph "RoutingAndDispatch"
        APP_TS["app.ts"]
        DISPATCH["dispatch()"]
        INIT["init()"]
    end

    USE_AGENT -.->|"Build Scan"| AGENT_FUNC
    SKILLS_MD -.->|"useSkill()"| HOOKS
    ROLES_MD -.->|"useModel({ role })"| HOOKS

    AGENT_FUNC --> HOOKS
    HOOKS --> HARNESS
    HARNESS --> SESSION

    APP_TS -->|"Mounts"| AGENT_FUNC
    DISPATCH -->|"Triggers"| HARNESS
    INIT -->|"Programmatic"| HARNESS
```

Sources: [packages/runtime/src/index.ts:60-74](), [packages/runtime/src/runtime/flue-app.ts:71-74](), [packages/runtime/src/session.ts:15-24](), [packages/runtime/src/harness.ts:99-117]()

---

## Agent Functions & 'use agent'

An agent is defined by an exported capitalized function in a file starting with the `'use agent'` directive.

*   **Directive Scan & Identity Derivation**: The `@flue/vite` plugin scans source files for the `'use agent'` string literal. It derives a durable identity from the function name or a static `agentName` property. Duplicate function basenames result in a build error.
*   **Re-render Contract**: The agent function is called (rendered) on every turn. Hooks must be called synchronously and in the same order every render [packages/runtime/src/session.ts:108-110]().
*   **Statics**: Agents can export route middleware, attachments, and descriptions to customize their behavior and metadata [packages/runtime/src/types.ts:102-107](). A static `agentName` can override the default function-name-based identity.

Sources: [packages/runtime/src/types.ts:102-107](), [packages/runtime/src/session.ts:108-110]()

---

## Agent Hooks

Hooks provide agents with capabilities like LLM access, sandboxes, and state management.

| Hook | Description |
| :--- | :--- |
| `useModel` | Configures the LLM, including `CompactionConfig` and `ThinkingLevel` [packages/runtime/src/index.ts:68](). |
| `useSandbox` | Injects an isolated environment (`local()`, `cloudflareSandbox()`) [packages/runtime/src/index.ts:72](). |
| `useTool` | Mounts a tool defined via `defineTool` [packages/runtime/src/index.ts:75](). |
| `useSkill` | Lazy-loads instructions from `.agents/skills/*.md` [packages/runtime/src/index.ts:73](). |
| `usePersistentState` | Manages state that survives across conversation turns [packages/runtime/src/index.ts:69](). |
| `useSubagent` | Declares a child agent for task delegation [packages/runtime/src/index.ts:74](). |
| `useInstruction` | Appends dynamic prompt instructions [packages/runtime/src/index.ts:66](). |
| `useInitialData` | Accesses seed input data passed at instantiation [packages/runtime/src/index.ts:65](). |
| `useDelivery` | Returns the `DeliveredMessage` triggering the turn [packages/runtime/src/index.ts:63](). |
| `useDispatchMessage` | Exposes dispatch capabilities within the agent turn [packages/runtime/src/index.ts:64](). |
| `useDataWriter` | Emits side-channel data to output streams [packages/runtime/src/index.ts:62](). |
| `useAgentStart/Finish` | Lifecycle hooks for execution boundaries [packages/runtime/src/index.ts:60-61](). |
| `useResponseStart/Finish` | Lifecycle hooks for model generation responses [packages/runtime/src/index.ts:70-71](). |

Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/session.ts:108-110]()

---

## FlueHarness & Session

The **FlueHarness** is the internal execution engine managing the lifecycle of a single submission, coordinating environment slots and sessions [packages/runtime/src/harness.ts:99-117](). A **Session** represents a single conversational thread within a harness [packages/runtime/src/session.ts:17]().

### Submission and Execution Flow

```mermaid
graph LR
    subgraph "AdmissionLayer"
        D["dispatch()"]
        REC["DispatchReceipt"]
    end

    subgraph "ExecutionEngine"
        CLAIM["ClaimSubmission"]
        HARNESS_INIT["Harness.init"]
        RENDER["RenderAgentFunction"]
        INFER["LLMInference"]
        SETTLE["SettleOutcome"]
    end

    subgraph "PersistenceLayer"
        DS["ConversationRecordWriter"]
    end

    D --> REC
    REC --> CLAIM
    CLAIM --> HARNESS_INIT
    HARNESS_INIT --> RENDER
    RENDER --> INFER
    INFER --> SETTLE
    SETTLE --> DS
```

Sources: [packages/runtime/src/runtime/handle-agent.ts:70-83](), [packages/runtime/src/runtime/flue-app.ts:51-70](), [packages/runtime/src/harness.ts:99-183](), [packages/runtime/src/session.ts:42-47]()

---

## DeliveredMessage & Conversation Streams

Inputs to an agent use the `DeliveredMessage` shape [packages/runtime/src/types.ts:66-75]().

*   **`kind: 'user'`**: A direct user message, optionally with `attachments` (images or documents) [packages/runtime/src/types.ts:67]().
*   **`kind: 'signal'`**: Structured event payloads (webhooks), using `type`, `body`, `attributes`, and optional `tagName` [packages/runtime/src/types.ts:68-75]().

The **Conversation Stream** is the canonical history of the session, consumed via the Durable Streams protocol supporting offset-based reconnection [packages/runtime/src/index.ts:26](), [packages/runtime/src/runtime/handle-agent.ts:65-68]().

Sources: [packages/runtime/src/types.ts:65-75](), [packages/runtime/src/runtime/handle-agent.ts:65-68](), [packages/runtime/src/runtime/schemas.ts:28-60]()

---

## Sandboxes, Skills & MCP

*   **Sandboxes (`SessionEnv`)**: Abstract the filesystem and shell, injected via `useSandbox()` (`local()`, `cloudflareSandbox()`, `bash()`) [packages/runtime/src/index.ts:100-114](), [packages/runtime/src/types.ts:209]().
*   **Skills**: Defined via `defineSkill` and `useSkill`, supporting progressive disclosure where instructions load on demand [packages/runtime/src/index.ts:73, 115]().
*   **MCP**: `useMcpConnection` connects agents to Model Context Protocol servers for external tools [packages/runtime/src/index.ts:67]().

Sources: [packages/runtime/src/index.ts:67-115](), [packages/runtime/src/types.ts:207-212]()

---

## Compaction & Durable Submissions

*   **Compaction**: Summarizes historical turns when token limits are reached, preserving context space [packages/runtime/src/session.ts:49-68]().
*   **Durable Submissions**: Every interaction is a Submission tracked by a `submissionId`. Supports `idempotencyKey` deduplication, join protocols for busy sessions, and settlement outboxes [packages/runtime/src/types.ts:118-121]().

Sources: [packages/runtime/src/session.ts:49-68](), [packages/runtime/src/types.ts:118-121]()

---

## Routing & Programmatic Access

*   **`app.ts`**: Acts as the explicit route map using `createAgentRouter()` for agent endpoints and `createChannelRouter()` for channel webhooks [packages/runtime/src/index.ts:93-95]().
*   **`dispatch()`**: Asynchronous delivery verb taking an agent function and request object [packages/runtime/src/runtime/flue-app.ts:71-74]().
*   **`init()`**: Returns an `AgentInstanceHandle` for programmatic control (`dispatch`, `read`, `abort`) [packages/runtime/src/index.ts:22]().

Sources: [packages/runtime/src/index.ts:22, 93-95](), [packages/runtime/src/runtime/flue-app.ts:71-74]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/libsql/package.json](packages/libsql/package.json)
- [packages/mongodb/package.json](packages/mongodb/package.json)
- [packages/mysql/package.json](packages/mysql/package.json)
- [packages/opentelemetry/package.json](packages/opentelemetry/package.json)
- [packages/postgres/package.json](packages/postgres/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/redis/package.json](packages/redis/package.json)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/runtime/tsdown.config.ts](packages/runtime/tsdown.config.ts)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This document provides a comprehensive technical overview of the package structure in the Flue repository. Flue is organized as a pnpm workspace monorepo that separates the build-time compiler (`@flue/vite`), core execution engine (`@flue/runtime`), developer tools (`@flue/cli`), client SDKs (`@flue/sdk`, `@flue/react`), observability (`@flue/opentelemetry`), and pluggable persistence adapters (`@flue/postgres`, `libsql`, `redis`, `mongodb`, `mysql`).

---

## 1. Workspace Layout & Monorepo Architecture

The monorepo structure separates packages by responsibility, ensuring clean module boundaries and tree-shaking support. Build tasks are coordinated via Turborepo (`turbo.jsonc`), and packages are compiled using `tsdown` [packages/cli/package.json:23-28] [packages/sdk/package.json:25-25].

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_MONOREPO["Monorepo Workspace"]
        NL_PACKAGES["Core Packages"]
    end

    subgraph "Code Entity Space"
        CE_ROOT["pnpm-workspace.yaml"]
        CE_CLI["@flue/cli"]
        CE_VITE["@flue/vite"]
        CE_RUNTIME["@flue/runtime"]
        CE_SDK["@flue/sdk"]
    end

    NL_MONOREPO -.-> CE_ROOT
    NL_PACKAGES -.-> CE_CLI
    NL_PACKAGES -.-> CE_VITE
    NL_PACKAGES -.-> CE_RUNTIME
    NL_PACKAGES -.-> CE_SDK

    CE_ROOT --- CE_CLI
    CE_CLI --- CE_VITE
    CE_VITE --- CE_RUNTIME
    CE_RUNTIME --- CE_SDK
```

**Sources:** [packages/cli/package.json:2-11](), [packages/sdk/package.json:2-18]()

---

## 2. Build Tooling & Compilation (`tsdown`)

Flue packages use `tsdown` for building TypeScript entrypoints into standard ESM bundles with companion type definitions (`dts: true`) [packages/sdk/package.json:25-25]. Each package defines its exports in its respective `package.json` [packages/runtime/package.json:12-69] [packages/sdk/package.json:12-17].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_BUILD["Package Build Pipeline"]
        NL_OUTPUT["ESM & Type Definitions"]
    end

    subgraph "Code Entity Space"
        CE_TSDOWN["tsdown.config.ts"]
        CE_DIST["dist/index.mjs"]
        CE_TYPES["dist/index.d.mts"]
    end

    NL_BUILD -.-> CE_TSDOWN
    NL_OUTPUT -.-> CE_DIST
    NL_OUTPUT -.-> CE_TYPES

    CE_TSDOWN --- CE_DIST
    CE_DIST --- CE_TYPES
```

**Sources:** [packages/runtime/package.json:80-86](), [packages/sdk/package.json:25-28](), [packages/cli/package.json:23-28]()

---

## 3. Core Packages Overview

The repository is structured into distinct packages, each fulfilling specific architectural roles:

| Package | Purpose | Primary Responsibilities |
|---------|---------|--------------------------|
| `@flue/vite` | Build System | Vite plugin (`flue()`), `'use agent'` directive scanning, virtual module generation, and Cloudflare Worker DO class generation [packages/vite/package.json:2-3]. |
| `@flue/runtime` | Core Framework | Agent lifecycle, hooks, session management (`Harness`, `Session`), routing (`createAgentRouter`), and persistence interfaces [packages/runtime/package.json:2-3]. |
| `@flue/cli` | Tooling | The `flue` binary for `run`, `init`, `add`, `update`, and `docs` [packages/cli/package.json:12-14]. |
| `@flue/sdk` | Client SDK | Conversation-scoped client (`createFlueClient`) for interacting with agent endpoints [packages/sdk/package.json:12-18]. |
| `@flue/react` | Frontend Hooks | React hook (`useFlueAgent`) for live transcripts and state management [packages/react/package.json:12-17]. |
| `@flue/opentelemetry` | Observability | OpenTelemetry instrumentation for agent turns and tool calls [packages/opentelemetry/package.json:12-17]. |
| Persistence Adapters | Storage | `@flue/postgres` [packages/postgres/package.json:12-17], `@flue/libsql` [packages/libsql/package.json:12-17], `@flue/redis` [packages/redis/package.json:12-17], `@flue/mongodb` [packages/mongodb/package.json:12-17], and `@flue/mysql` [packages/mysql/package.json:12-17] implementations of `PersistenceAdapter`. |

**Sources:** [packages/cli/package.json:2-14](), [packages/sdk/package.json:12-18](), [packages/runtime/package.json:12-69](), [packages/react/package.json:12-17](), [packages/opentelemetry/package.json:12-17](), [packages/postgres/package.json:12-17](), [packages/libsql/package.json:12-17](), [packages/redis/package.json:12-17](), [packages/mongodb/package.json:12-17](), [packages/mysql/package.json:12-17](), [packages/vite/package.json:2-3]()

---

## 4. Package: `@flue/runtime` & Entrypoints

The `@flue/runtime` package exposes multiple entrypoints to cleanly separate core agent authoring from adapters, routing, and platform-specific code [packages/runtime/package.json:12-69].

### Entrypoints Reference

| Export Path | Purpose | Key Symbols |
|-------------|---------|-------------|
| `@flue/runtime` (index) | Agent Authoring | `useModel`, `useTool`, `useSkill`, `useSubagent`, `dispatch`, `init`, `defineTool`, `defineSkill`, `setProvider`, `observe`, `instrument`, `bash` [packages/runtime/package.json:13-16] |
| `/routing` | HTTP Routing | `createAgentRouter`, `createChannelRouter`, `Fetchable` [packages/runtime/package.json:21-24] |
| `/node` | Node.js Support | `local()`, `sqlite()` [packages/runtime/package.json:49-52] |
| `/cloudflare` | Cloudflare Support | `cloudflareSandbox()`, `cloudflareBindingProvider()`, `extend()` [packages/runtime/package.json:41-44] |
| `/cloudflare/workers-ai` | Workers AI | `cloudflareBindingProvider()` [packages/runtime/package.json:65-68] |
| `/adapter` | Persistence | `PersistenceAdapter`, `AgentSubmissionStore`, `ConversationStreamStore` [packages/runtime/package.json:17-20] |
| `/config` | Configuration | `defineConfig` [packages/runtime/package.json:25-28] |
| `/tool` | Tooling | `defineTool` (re-export) [packages/runtime/package.json:29-32] |
| `/telemetry` | Internal | Telemetry machinery [packages/runtime/package.json:37-40] |
| `/internal` | Internal APIs | Low-level harness and session primitives [packages/runtime/package.json:33-36] |
| `/test-utils` | Testing | `defineStoreContractTests` [packages/runtime/package.json:53-56] |

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_RUNTIME["Runtime Authoring & Core"]
        NL_ADAPTERS["Platform Adapters"]
    end

    subgraph "Code Entity Space"
        CE_INDEX["@flue/runtime"]
        CE_ROUTING["@flue/runtime/routing"]
        CE_NODE["@flue/runtime/node"]
        CE_CF["@flue/runtime/cloudflare"]
        CE_ADAPTER["@flue/runtime/adapter"]
    end

    NL_RUNTIME -.-> CE_INDEX
    NL_ADAPTERS -.-> CE_NODE
    NL_ADAPTERS -.-> CE_CF

    CE_INDEX --- CE_ROUTING
    CE_ROUTING --- CE_ADAPTER
    CE_NODE --- CE_CF
```

**Sources:** [packages/runtime/package.json:12-69]()

---

## 5. Build & Compilation Packages (`@flue/vite` & `@flue/cli`)

### `@flue/vite`
Provides the core Vite plugin (`flue()`) which performs static analysis on agent files containing the `'use agent'` directive, injects virtual modules (`virtual:flue/agents`, `virtual:flue/app`, `virtual:flue/db`, `virtual:flue/server`, `virtual:flue/worker`), and merges Durable Object bindings via `flueWorkerConfig()` [packages/vite/package.json:2-21].

### `@flue/cli`
Exposes the `flue` executable via `bin/flue.mjs` [packages/cli/package.json:12-14]. It supports commands such as `flue run`, `flue init`, `flue add`, `flue update`, and `flue docs` [packages/cli/package.json:23-28].

**Sources:** [packages/cli/package.json:12-14](), [packages/cli/package.json:23-28](), [packages/vite/package.json:2-21]()

---

## 6. Client & Frontend Packages (`@flue/sdk` & `@flue/react`)

### `@flue/sdk`
A conversation-scoped client library exporting `createFlueClient({ url })` [packages/sdk/package.json:12-18]. It handles message transmission (`send()`), turn synchronization (`wait()`), high-level execution (`read()`), and live streaming observations (`observe()`).

### `@flue/react`
Provides React bindings centered around the `useFlueAgent` hook [packages/react/package.json:12-17], managing conversation transcripts, state machines, and optimistic message delivery.

**Sources:** [packages/sdk/package.json:12-18](), [packages/react/package.json:12-17]()

---

## 7. Observability & Persistence Adapters

Flue isolates database persistence behind the `PersistenceAdapter` contract, supported by specialized packages like `@flue/postgres`, `@flue/libsql`, `@flue/redis`, `@flue/mongodb`, and `@flue/mysql`. Observability is captured via `@flue/opentelemetry` [packages/opentelemetry/package.json:12-17].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_STORAGE["Pluggable Storage"]
        NL_OBSERVE["Tracing & Metrics"]
    end

    subgraph "Code Entity Space"
        CE_ADAPTER["@flue/runtime/adapter"]
        CE_POSTGRES["@flue/postgres"]
        CE_OTEL["@flue/opentelemetry"]
        CE_STORE["PersistenceAdapter"]
    end

    NL_STORAGE -.-> CE_POSTGRES
    NL_OBSERVE -.-> CE_OTEL
    CE_POSTGRES --- CE_STORE
    CE_OTEL --- CE_ADAPTER
```

**Sources:** [packages/postgres/package.json:12-17](), [packages/libsql/package.json:12-17](), [packages/redis/package.json:12-17](), [packages/mongodb/package.json:12-17](), [packages/mysql/package.json:12-17](), [packages/opentelemetry/package.json:12-17]()

---

# Page: Deployment Models

# Deployment Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [apps/www/wrangler.jsonc](apps/www/wrangler.jsonc)
- [examples/assistant/wrangler.jsonc](examples/assistant/wrangler.jsonc)
- [examples/cloudflare/wrangler.jsonc](examples/cloudflare/wrangler.jsonc)

</details>



This page compares Flue's two execution targets: Node.js and Cloudflare Workers. It covers target auto-detection by `@flue/vite`, `wrangler.jsonc` ownership via `flueWorkerConfig()`, persistence strategies, sandbox bindings, and hosting patterns across Docker, serverless platforms, and CI/CD environments.

---

## Overview

Flue supports two execution targets: Node.js and Cloudflare Workers. The Vite plugin `@flue/vite` automatically detects the deployment target by inspecting the plugin array in `vite.config.ts` for the presence of `@cloudflare/vite-plugin`.

| Aspect | Node.js Target | Cloudflare Workers Target |
|--------|----------------|---------------------------|
| **Build Tool** | `vite build` [apps/docs/src/content/docs/ecosystem/deploy/node.md:43-44]() | `vite build` + `wrangler deploy` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:47-47]() |
| **Output** | `dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/node.md:127-129]() | Worker with Durable Objects [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11]() |
| **Sandbox** | `local()` (Host FS/Shell) [apps/docs/src/content/docs/guide/building-agents.md:66-66]() | `cloudflareSandbox()` (just-bash/R2) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:66-66]() |
| **Persistence** | `PersistenceAdapter` via `src/db.ts` [apps/docs/src/content/docs/guide/workflows.md:83-84]() | Durable Object SQLite (Built-in) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:105-105]() |
| **Identity** | Function Name or `agentName` static [apps/docs/src/content/docs/guide/building-agents.md:97-98]() | DO Class name (`Flue<PascalName>Agent`) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-103]() |

Title: Deployment Strategy Mapping
```mermaid
graph TB
    AGENT_FUNC["AgentFunction<br/>'use agent'"]
    VITE_BUILD["vite build<br/>(@flue/vite)"]
    
    subgraph NodeTarget
        NODE_SRV["dist/server.mjs<br/>(Hono/Node)"]
        DB_TS["src/db.ts<br/>(PersistenceAdapter)"]
        LOCAL_SB["local() Sandbox<br/>(Direct Host Shell/FS)"]
    end
    
    subgraph CloudflareTarget
        CF_WORKER["Cloudflare Worker<br/>(virtual:flue/worker)"]
        CF_DO["Durable Object<br/>(FluePascalNameAgent)"]
        CF_SQLITE["DO SQLite Storage<br/>(Built-in)"]
        CF_SB["cloudflareSandbox()<br/>(just-bash + R2)"]
    end
    
    AGENT_FUNC --> VITE_BUILD
    VITE_BUILD -->|"Auto-detect: Node"| NODE_SRV
    VITE_BUILD -->|"Auto-detect: Cloudflare"| CF_WORKER
    
    NODE_SRV --> DB_TS
    NODE_SRV --> LOCAL_SB
    
    CF_WORKER --> CF_DO
    CF_DO --> CF_SQLITE
    CF_DO --> CF_SB
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-13](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:127-132](), [apps/docs/src/content/docs/guide/routing.md:25-26]()

---

## Node.js Deployment

The Node.js deployment model targets persistent servers, containerized environments, and local scripting workflows where direct host filesystem or process execution access via `local()` is required.

### Build and Execution
Running `vite build` compiles the project into `dist/server.mjs`. This file runs as a self-contained Hono server listening on port 3000 by default (configurable via the `PORT` environment variable) [apps/docs/src/content/docs/ecosystem/deploy/node.md:127-132](). Additionally, the build emits `dist/app.mjs`, containing the application route map without server bootstrapping for embedding purposes [apps/docs/src/content/docs/ecosystem/deploy/node.md:134-134]().

### Persistence
Node.js deployments rely on the `PersistenceAdapter` interface instantiated via an optional `src/db.ts` file [apps/docs/src/content/docs/guide/project-layout.md:56-56]().
*   **SQLite**: The built-in `sqlite()` adapter from `@flue/runtime/node` supports local development and single-node servers [apps/docs/src/content/docs/guide/workflows.md:69-69]().
*   **Postgres**: The `@flue/postgres` package provides production relational persistence [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-9]().

### Local Sandbox
The `local()` sandbox factory provides direct interaction with the host shell and filesystem [apps/docs/src/content/docs/guide/building-agents.md:66-66](), making it ideal for CI/CD runners and repository-aware automation tasks [apps/docs/src/content/docs/guide/workflows.md:17-17]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:127-134](), [apps/docs/src/content/docs/guide/project-layout.md:56-56](), [apps/docs/src/content/docs/guide/workflows.md:69-69]()

Title: Node.js Component Interaction
```mermaid
sequenceDiagram
    participant USER as "Client / SDK"
    participant HONO as "Hono (dist/server.mjs)"
    participant ROUTER as "createAgentRouter()"
    participant AGENT as "Agent Function"
    participant ADAPTER as "PersistenceAdapter (db.ts)"
    participant FS as "Host Filesystem"
    
    USER->>HONO: POST /agents/triage/123
    HONO->>ROUTER: Forward Request
    ROUTER->>ADAPTER: Admission (SubmissionStore)
    ADAPTER-->>ROUTER: submissionId
    ROUTER-->>USER: 202 Accepted
    
    Note over HONO,AGENT: Background Execution
    AGENT->>AGENT: Render (Hooks)
    AGENT->>FS: useSandbox(local())
    AGENT->>ADAPTER: ConversationStreamStore.append()
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:105-110](), [apps/docs/src/content/docs/guide/routing.md:72-80](), [apps/docs/src/content/docs/guide/workflows.md:83-84]()

---

## Cloudflare Workers Deployment

The Cloudflare Workers target utilizes Durable Objects and built-in SQLite storage to execute stateful agent instances at the edge.

### Generated Worker Entry
When the Cloudflare target is detected, `@flue/vite` generates a specialized worker entry (`virtual:flue/worker`) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-11]() that exports one Durable Object class per discovered agent function, named according to the `Flue<PascalName>Agent` convention [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-103]().

### Configuration & `wrangler.jsonc` Ownership
The `wrangler.jsonc` file remains user-owned [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-12](). The `flueWorkerConfig()` customizer in `vite.config.ts` merges Flue's generated Durable Object bindings into the compilation in-memory [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:30-38]().
*   **Migrations**: Developers declare migrations in `wrangler.jsonc` using `new_sqlite_classes` for new agent classes [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:98-101]().
*   **Renaming**: Renaming an agent function requires a `renamed_classes` migration block to preserve persistent state [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:107-108]().

### Cloudflare-Specific APIs
*   **Storage**: Cloudflare targets use the built-in SQLite storage of Durable Objects, meaning `src/db.ts` is omitted and rejected at build time [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:105-105]().
*   **Workers AI**: Model calls route via `cloudflareBindingProvider()` to leverage `env.AI` without explicit API keys [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:32-34]().
*   **Sandbox**: `cloudflareSandbox()` provides a filesystem backed by R2 and the `@cloudflare/shell` workspace [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:66-66]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-38](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:66-66](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:98-108]()

Title: Cloudflare Durable Entity Mapping
```mermaid
graph TD
    subgraph CloudflareWorker
        FETCH["fetch handler<br/>(src/app.ts)"]
        BINDING["Binding: FLUE_TRIAGE_AGENT"]
    end
    
    subgraph DurableObjectInstance
        DO["class FlueTriageAgent<br/>extends Agent"]
        SQLITE["DO SQLite Storage<br/>(Event Stream)"]
        FIBER["runFiber<br/>(Durable Execution)"]
    end
    
    FETCH --> BINDING
    BINDING --> DO
    DO --> SQLITE
    DO --> FIBER
    FIBER -->|"useModel('cloudflare/...') "| AI["Workers AI Binding"]
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-12](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-105](), [examples/assistant/wrangler.jsonc:11-18]()

---

## Deployment Platforms & CI/CD

### Managed Node.js Platforms (Render, Railway, Fly.io, AWS, SST)
Managed Node.js platforms execute the compiled `dist/server.mjs` entry point. Production environments require a configured persistence adapter (such as `@flue/postgres` or SQLite) in `src/db.ts` to maintain conversation streams across container restarts [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-9](). 

### Docker
Containerized deployments utilize a Dockerfile that copies `dist/` and `package.json`, installs production dependencies, and boots the server via `node dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/node.md:127-132]().

### CI/CD Pipelines (GitHub Actions, GitLab CI)
For automated tasks, Flue provides one-shot CLI execution via `flue run` [apps/docs/src/content/docs/guide/workflows.md:17-17]().
*   **GitHub Actions**: Execute `npx flue run` within workflow jobs, passing deterministic `--id` parameters and `--new` flags for exactly-once conversation initialization [apps/docs/src/content/docs/guide/workflows.md:41-43]().
*   **GitLab CI**: Similar execution steps apply, ensuring provider environment variables (e.g., `ANTHROPIC_API_KEY`) are injected into the runner environment [apps/docs/src/content/docs/guide/workflows.md:55-57]().

Sources: [apps/docs/src/content/docs/guide/workflows.md:43-59](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-9]()

---

# Page: Core Packages

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This page provides an overview of the primary packages that comprise the Flue framework: `@flue/vite`, `@flue/runtime`, `@flue/cli`, `@flue/sdk`, `@flue/react`, `@flue/opentelemetry`, and the persistence ecosystem including `@flue/postgres`. It covers their roles, dependency relationships, and the v2.0 architecture which centers on the Vite plugin and the `'use agent'` directive.

## Package Overview

The Flue framework is distributed as a set of modular npm packages. In v2.0, Flue transitioned to a Vite-native architecture where agents are plain TypeScript functions marked with the `'use agent'` directive [CHANGELOG.md:16-17]().

| Package | Role | Primary Consumers | Deployment Target |
|---------|------|-------------------|-------------------|
| `@flue/vite` | Vite plugin for agent scanning, virtual modules, and target detection. | Developers | Build-time |
| `@flue/runtime` | Core runtime, hooks (`useModel`, `useTool`), and harness orchestration. | Developers | Node.js, Cloudflare Workers |
| `@flue/cli` | CLI for one-shot runs, scaffolding, and blueprints. | Developers, CI/CD | Local, GitHub Actions |
| `@flue/sdk` | Conversation-scoped client for consuming agent streams. | Frontend Apps | Browser, Node.js |
| `@flue/react` | React hooks for live agent conversation UI. | Frontend Developers | React (Web) |
| `@flue/opentelemetry` | OTel instrumentation for model turns and tool calls. | Developers | Node.js, Cloudflare |
| `@flue/postgres` | Postgres persistence adapter for Node.js targets. | Developers | Node.js, Render |

Sources: [packages/runtime/package.json:1-68](), [packages/vite/package.json:1-21](), [CHANGELOG.md:16-17]()

## Dependency Graph & Code Entity Mapping

The following diagram bridges the high-level package architecture to concrete code entities and workspace dependencies across the repository.

```mermaid
graph TB
    subgraph "External Dependencies"
        VALIBOT["valibot package"]
        PI_AI["@earendil-works/pi-ai package"]
        PI_CORE["@earendil-works/pi-agent-core package"]
    end
    
    subgraph "Core Packages"
        VITE["@flue/vite package"]
        RUNTIME["@flue/runtime package"]
        CLI["@flue/cli package"]
        SDK["@flue/sdk package"]
        REACT["@flue/react package"]
    end

    subgraph "Persistence Adapters"
        PG["@flue/postgres package"]
    end
    
    VITE -->|"workspace:*"| RUNTIME
    CLI -->|"workspace:*"| RUNTIME
    CLI -->|"workspace:*"| VITE
    RUNTIME -->|"dependencies"| PI_AI
    RUNTIME -->|"dependencies"| PI_CORE
    RUNTIME -->|"dependencies"| VALIBOT
    SDK -->|"dependencies"| DS_CLIENT["@durable-streams/client"]
    REACT -->|"peerDependencies"| SDK
    PG -->|"workspace:*"| RUNTIME
```
*Figure: Dependency relationships across Flue packages.*

**Dependency Relationships**

- **`@flue/runtime`** is the foundational package. It defines the agent hook model and the `Session` execution engine. It depends on `@earendil-works/pi-ai` and `@earendil-works/pi-agent-core` for LLM and agent primitives [packages/runtime/package.json:86-88]().
- **`@flue/vite`** handles the build-time transformation of agent modules. It scans for the `'use agent'` directive and generates virtual modules like `virtual:flue/agents` and `virtual:flue/server` [CHANGELOG.md:16-17](), [packages/vite/package.json:37-44]().
- **`@flue/sdk`** provides the `createFlueClient` interface, depending on `@durable-streams/client` for offset-based conversation streaming [packages/sdk/package.json:29-31]().
- **Persistence Adapters** implement the `PersistenceAdapter` interface defined in `@flue/runtime/adapter` [packages/runtime/package.json:17-20]().

Sources: [packages/runtime/package.json:86-96](), [packages/cli/package.json:30-32](), [packages/sdk/package.json:29-31](), [packages/vite/package.json:37-44]()

## Package Entry Points & Subpath Exports

Flue uses specialized entry points to separate environment-specific logic (Node vs Cloudflare) and layer-specific logic (Hooks vs Routing).

```mermaid
graph LR
    subgraph "Runtime Subpath Exports"
        R_ROOT["@flue/runtime export ."]
        R_ROUTING["@flue/runtime export ./routing"]
        R_NODE["@flue/runtime export ./node"]
        R_CF["@flue/runtime export ./cloudflare"]
        R_ADAPTER["@flue/runtime export ./adapter"]
        R_CF_AI["@flue/runtime export ./cloudflare/workers-ai"]
    end
    
    subgraph "Code Entities"
        USE_MODEL["useModel()"]
        CREATE_ROUTER["createAgentRouter()"]
        LOCAL_SB["local()"]
        CF_SB["cloudflareSandbox()"]
        P_INTERFACE["PersistenceAdapter"]
        CF_PROV["cloudflareBindingProvider()"]
    end
    
    R_ROOT -->|"defines"| USE_MODEL
    R_ROUTING -->|"defines"| CREATE_ROUTER
    R_NODE -->|"defines"| LOCAL_SB
    R_CF -->|"defines"| CF_SB
    R_ADAPTER -->|"defines"| P_INTERFACE
    R_CF_AI -->|"defines"| CF_PROV
```
*Figure: Subpath exports mapping to runtime code entities.*

**Export Structure**

| Package | Export Path | Primary Purpose |
|---------|-------------|-----------------|
| `@flue/runtime` | `.` | Main hooks (`useModel`, `useTool`, `useSandbox`), `setProvider`, and `instrument` [packages/runtime/package.json:12-16](). |
| `@flue/runtime` | `./routing` | `createAgentRouter` and `createChannelRouter` for mounting in `app.ts` [packages/runtime/package.json:21-24](). |
| `@flue/runtime` | `./node` | Node-only utilities like `local()` sandbox and storage adapters [packages/runtime/package.json:49-52](). |
| `@flue/runtime` | `./cloudflare` | Cloudflare-specific `cloudflareSandbox()` and `extend()` [packages/runtime/package.json:41-44](). |
| `@flue/runtime` | `./cloudflare/workers-ai` | `cloudflareBindingProvider()` for Workers AI [packages/runtime/package.json:65-68](). |
| `@flue/runtime` | `./adapter` | Base types for building custom persistence adapters [packages/runtime/package.json:17-20](). |
| `@flue/vite` | `.` | The `flue()` Vite plugin and `flueWorkerConfig()` [packages/vite/package.json:12-16](). |

Sources: [packages/runtime/package.json:12-69](), [packages/vite/package.json:12-21]()

## Package Deep Dives

### @flue/vite (#3.1)
The build system. It scans for the `'use agent'` directive, derives agent identities from function names (or `agentName` statics), and generates virtual modules (`virtual:flue/app`, `virtual:flue/db`, `virtual:flue/agents`). It auto-detects Cloudflare targets when the `@cloudflare/vite-plugin` is present.

For details, see [@flue/vite](#3.1).

Sources: [packages/vite/package.json:1-57](), [CHANGELOG.md:16-17]()

### @flue/runtime (#3.2)
The core engine. It manages the agent loop and durable submission lifecycle. Includes the session execution engine, compaction logic, and updates for `enforce_deadline` coordination and `streamIdleTimeoutMs` for Workers AI [CHANGELOG.md:41-42]().

For details, see [@flue/runtime](#3.2).

Sources: [packages/runtime/package.json:1-105](), [CHANGELOG.md:41-42]()

### @flue/cli (#3.3)
The developer toolkit. Provides the `flue` binary. While `flue dev` and `flue build` are removed in favor of Vite, the CLI handles `flue run` for transport-free local execution, `flue init` for scaffolding, and `flue add` for fetching blueprints [packages/cli/package.json:12-14](), [CHANGELOG.md:16-17]().

For details, see [@flue/cli](#3.3).

Sources: [packages/cli/package.json:1-49](), [CHANGELOG.md:16-17]()

### @flue/sdk (Client SDK) (#3.4)
The conversation-scoped client. Used to `send()` messages (returning a `submissionId`), `wait()` for settlement, and `observe()` live updates. The client is now instantiated per-conversation URL rather than deployment-wide [packages/sdk/package.json:12-19]().

For details, see [@flue/sdk (Client SDK)](#3.4).

Sources: [packages/sdk/package.json:1-38]()

### @flue/react (#3.5)
React integration. Provides the `useFlueAgent` hook for building chat interfaces with support for `FlueConversationPart` types (text, reasoning, tool-call, file, data). It handles SSR by remaining dormant for relative URLs on the server.

For details, see [@flue/react](#3.5).

Sources: [packages/sdk/package.json:1-38]()

### @flue/opentelemetry (#3.6)
Observability. Uses `createOpenTelemetryInstrumentation()` to map `FlueEvent` streams to spans. Supports structural in-band truncation and content redaction via transform hooks.

For details, see [@flue/opentelemetry](#3.6).

Sources: [packages/runtime/package.json:37-40]()

### @flue/postgres & Persistence Adapters (#3.7)
The persistence layer. Defines the `PersistenceAdapter` interface. Includes specialized adapters like `@flue/postgres` (Node-only) and handles the schema versioning policy via the `flue_meta` table.

For details, see [@flue/postgres & Other Persistence Adapters](#3.7).

Sources: [packages/runtime/package.json:17-20]()

## Build System & Distribution

All packages are bundled using `tsdown` [packages/cli/package.json:25](), [packages/sdk/package.json:25](), [packages/runtime/package.json:81](), [packages/vite/package.json:31](). The framework leverages Vite's plugin system to handle multi-target deployments, allowing the same agent code to run on a local machine via CLI, a Node.js server, or a Cloudflare Worker. Node.js targets require `>=22.19.0` [packages/runtime/package.json:77-79](), [packages/cli/package.json:20-22]().

Sources: [packages/runtime/package.json:77-81](), [packages/cli/package.json:20-25](), [packages/sdk/package.json:24-25](), [packages/vite/package.json:31-31]()

---

# Page: @flue/vite

# @flue/vite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)
- [packages/vite/src/agent-scan.ts](packages/vite/src/agent-scan.ts)
- [packages/vite/src/markdown-import-plugin.ts](packages/vite/src/markdown-import-plugin.ts)

</details>



## Purpose and Scope

The `@flue/vite` package is the primary build-system integration for Flue [CHANGELOG.md:7-7](), [packages/vite/package.json:1-57](). It provides the `flue()` Vite plugin which handles agent discovery via the `'use agent'` directive [packages/vite/src/agent-scan.ts:32-70](), virtual module mapping, provider tree-shaking [packages/vite/package.json:50-50](), markdown/skill import transformation [packages/vite/src/markdown-import-plugin.ts:53-61](), and execution target auto-detection for both Node.js and Cloudflare Workers [CHANGELOG.md:7-7]().

Sources: [CHANGELOG.md:7-7](), [packages/vite/package.json:1-57](), [packages/vite/src/agent-scan.ts:32-70](), [packages/vite/src/markdown-import-plugin.ts:53-61]()

---

## Core Plugin: `flue()` and Target Detection

The `flue()` plugin serves as the orchestrator for compilation and development server lifecycles [CHANGELOG.md:7-7](). 

### Target Auto-Detection
The plugin automatically inspects the Vite configuration environment to determine the execution target:
*   **Cloudflare Workers**: Automatically enabled if the `@cloudflare/vite-plugin` is detected in the Vite plugins array [CHANGELOG.md:7-7](). When active, `@flue/vite` triggers Durable Object code generation and merges virtual configurations via `flueWorkerConfig()` [CHANGELOG.md:7-7]().
*   **Node.js**: Defaults to Node.js when the Cloudflare plugin is absent, generating self-starting Hono-based server entries [CHANGELOG.md:7-7]().

Sources: [CHANGELOG.md:7-7](), [packages/vite/package.json:37-57]()

---

## The 'use agent' Scan & Identity Derivation

Discovery of agent modules is performed by `scanAgents()` located in `packages/vite/src/agent-scan.ts` [packages/vite/src/agent-scan.ts:32-70](). 

*   **Directive Parsing**: Scans project files for the `AGENT_DIRECTIVE` (`'use agent'`) in the ECMAScript directive prologue using Vite's native `parseAstAsync` parser [packages/vite/src/agent-scan.ts:16-33]().
*   **Identity Derivation**: The default identity of an agent is derived from the capitalized exported function name [packages/vite/src/agent-scan.ts:35-42](). Developers may pin an explicit durable identity using the `agentName` static property (e.g., `MyAgent.agentName = 'custom-id'`) [packages/vite/src/agent-scan.ts:35-42]().
*   **Conflict Validation**: The scan checks for duplicate identities (`DuplicateAgentIdentityError`) and generated identifier collisions (`AgentIdentifierCollisionError`) before building [packages/vite/src/agent-scan.ts:101-153]().

### Natural Language Space to Code Entity Space: Agent Scan Flow
Title: Agent Scan and Build Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserWritesUseAgentModule"] --> B["SourceCodeFileOnDisk"]
    end

    subgraph "CodeEntitySpace"
        B --> C["scanAgentsInAgentScanTs"]
        C --> D["AGENT_DIRECTIVE"]
        D --> E["DuplicateAgentIdentityErrorCheck"]
        E --> F["GenerateVirtualFlueAgents"]
        F --> G["flueWorkerConfigForCloudflare"]
        F --> H["NodeJsServerBootstrap"]
    end
```
Sources: [CHANGELOG.md:7-8](), [packages/vite/src/agent-scan.ts:32-153]()

---

## Virtual Modules

`@flue/vite` exposes several virtual modules to bridge user code with the internal runtime infrastructure [CHANGELOG.md:7-7]().

| Virtual Module | Purpose |
| :--- | :--- |
| `virtual:flue/app` | Resolves the user's `src/app.ts` explicit route map [CHANGELOG.md:7-7](). |
| `virtual:flue/db` | Resolves the project's `src/db.ts` persistence configuration (Node-only) [CHANGELOG.md:7-7](). |
| `virtual:flue/agents` | Provides an index of all discovered agent modules and their durable identities [CHANGELOG.md:7-7](). |
| `virtual:flue/server` | Provides the self-starting server bootstrap logic for Node.js [CHANGELOG.md:7-7](). |
| `virtual:flue/worker` | The generated Cloudflare Worker entry point [CHANGELOG.md:7-7](). |

Sources: [CHANGELOG.md:7-7](), [packages/vite/package.json:1-44]()

---

## Cloudflare Integration & `flueWorkerConfig()`

When targeting Cloudflare Workers, `@flue/vite` generates Durable Object classes matching the discovered agents [CHANGELOG.md:7-7]().

*   **Class & Binding Generation**: Each discovered agent produces a DO class (e.g., `FlueIssueTriageAgent`) and a corresponding environment binding (`FLUE_ISSUE_TRIAGE_AGENT`) [packages/vite/src/agent-scan.ts:83-86]().
*   **`flueWorkerConfig()`**: Merges Flue's generated bindings and DO definitions directly into the in-memory `wrangler.jsonc` configuration consumed by the `@cloudflare/vite-plugin` [CHANGELOG.md:7-7]().

### System Flow: Build to Cloudflare Deployment
Title: Cloudflare Build and Deployment Flow

```mermaid
graph TD
    subgraph "SourceSpace"
        A["UseAgentModules"] --> B["scanAgents"]
        C["SrcAppTs"] --> D["VirtualFlueApp"]
    end

    subgraph "VitePluginFlue"
        B --> E["GenerateVirtualFlueAgents"]
        E --> F["GenerateVirtualFlueWorker"]
        F --> G["flueWorkerConfig"]
    end

    subgraph "CloudflareSpace"
        G --> H["WranglerInMomoryConfig"]
        H --> I["DeployWorkerAndDO"]
        I --> J["FlueAgentDurableObject"]
        I --> K["FLUE_AGENT_BINDING"]
    end
```
Sources: [CHANGELOG.md:7-8](), [packages/vite/src/agent-scan.ts:32-87]()

---

## Provider Configuration & Tree-Shaking

The `flue()` plugin accepts a `providers` configuration array [CHANGELOG.md:7-7](). This allows developers to explicitly select which LLM providers from `@earendil-works/pi-ai` are compiled into the application bundle, treeshaking unused SDK code [CHANGELOG.md:7-7](), [packages/vite/package.json:50-50](). If omitted, all built-in providers are bundled.

Sources: [CHANGELOG.md:7-7](), [packages/vite/package.json:50-50]()

---

## Markdown and Skill Import Plugin

Implemented in `packages/vite/src/markdown-import-plugin.ts`, this plugin handles `.md` and `SKILL.md` imports within JavaScript/TypeScript files [packages/vite/src/markdown-import-plugin.ts:53-61]().

*   **Skill Packaging**: Imports resolving to a file named `SKILL.md` trigger the packaging of the entire skill directory, parsing YAML frontmatter via `parseSkillMarkdown` and validating naming constraints [packages/vite/src/markdown-import-plugin.ts:114-120](), [packages/runtime/package.json:1-105]().
*   **Markdown Text**: Standard `.md` imports load as raw text modules unless queried with Vite-native suffixes (`?raw`, `?url`) [packages/vite/src/markdown-import-plugin.ts:93-124]().

Sources: [packages/vite/src/markdown-import-plugin.ts:53-161](), [packages/runtime/package.json:1-105]()

---

## Monorepo Resolver & Dev Server Behavior

The Vite dev server integration supports monorepo workspaces and incremental compilation [CHANGELOG.md:7-7](), [packages/vite/package.json:37-44]().

1.  **HMR & Watching**: Changes to agent modules or addition/removal of the `'use agent'` directive update the agent registry dynamically without requiring a full server restart [CHANGELOG.md:8-8]().
2.  **Config Restart**: Modifications to `flue.config.ts` or `vite.config.ts` force a full Vite restart [CHANGELOG.md:7-7]().
3.  **Workspace Resolution**: Correctly resolves `workspace:*` dependencies across packages like `@flue/runtime` and `@flue/sdk` [CHANGELOG.md:7-7](), [packages/vite/package.json:37-44]().

Sources: [CHANGELOG.md:7-8](), [packages/vite/package.json:37-44]()

---

# Page: @flue/runtime

# @flue/runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/dispatch-queue.ts](packages/runtime/src/runtime/dispatch-queue.ts)
- [packages/runtime/src/runtime/dispatch.ts](packages/runtime/src/runtime/dispatch.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session-identity.ts](packages/runtime/src/session-identity.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)

</details>



**Purpose:** The `@flue/runtime` package is the core execution engine of the Flue framework. It implements the agent function model, manages durable conversation streams, orchestrates LLM inference via the Pi provider system, enforces deadlines, and provides the session execution harness [packages/runtime/src/index.ts:4-110]().

**Scope:** This is a parent page providing a high-level technical overview of the runtime's architecture, entrypoints, and core systems. Detailed documentation for specific subsystems—such as the hooks API, durable submission lifecycle, session compaction, and build internals—is linked in the child pages below.

---

## Entrypoints & Exports

The runtime exposes specialized entrypoints to support distinct operational targets (Node.js vs. Cloudflare Workers) and architectural boundaries.

| Entrypoint | Path | Purpose | Sources |
| :--- | :--- | :--- | :--- |
| **Index** | `.` | Primary entrypoint for agent developers: hooks (`useModel`, `useTool`), `dispatch()`, `init()`, and provider registration (`setProvider`). | [packages/runtime/src/index.ts:13-100]() |
| **Routing** | `./routing` | Explicit application routing helpers: `createAgentRouter()` and `createChannelRouter()`. | [packages/runtime/src/index.ts:98-99]() |
| **Node** | `./node` | Node.js-specific drivers: the host filesystem `local()` sandbox and `sqlite()` persistence adapter. | [packages/runtime/src/index.ts:106](), [packages/runtime/src/internal.ts:84]() |
| **Cloudflare** | `./cloudflare` | Cloudflare-specific runtime connectors: `cloudflareSandbox()`, `cloudflareBindingProvider()`, and `extend()`. | [packages/runtime/src/cloudflare/cf-sandbox.ts:58-65]() |
| **Adapter** | `./adapter` | Custom persistence storage contracts: `PersistenceAdapter`, `AgentSubmissionStore`, and `ConversationStreamStore`. | [packages/runtime/src/internal.ts:12-20]() |
| **Config** | `./config` | Framework configuration helper: `defineConfig`. | [packages/runtime/src/index.ts:178-180]() |
| **Telemetry** | `./telemetry` | Backend-neutral telemetry helpers, content truncation utilities, and span attributes. | [packages/runtime/src/internal.ts:1-125]() |
| **Internal** | `./internal` | Low-level coordinator helpers consumed by `@flue/vite` generated server bootstraps. | [packages/runtime/src/internal.ts:1-125]() |

Sources: [packages/runtime/src/index.ts:1-181](), [packages/runtime/src/internal.ts:1-125](), [packages/runtime/src/types.ts:103-108]()

---

## Core Architecture

The runtime bridges high-level agent definitions with underlying model providers, execution sandboxes, and durable conversation stores.

### Agent Logic to Code Entity Mapping

Title: "Agent Function to Runtime Entities"
```mermaid
graph TB
    subgraph "Natural Language Space (Agent Source)"
        DIRECTIVE[""use agent" directive"]
        FUNCTION["Exported Capitalized Function"]
        STATIC_NAME["agentName static override"]
    end

    subgraph "Code Entity Space (@flue/runtime)"
        HARNESS["FlueHarness<br/>(src/harness.ts)"]
        SESSION["Session<br/>(src/session.ts)"]
        PROPS["AgentProps<br/>(src/types.ts)"]
        HOOKS["Agent Hooks<br/>(src/hooks/*)"]
    end

    subgraph "Execution & Persistence"
        ENV["SessionEnv<br/>(src/types.ts)"]
        DS_STREAM["ConversationStreamStore<br/>(src/runtime/conversation-stream-store.ts)"]
        SUB_STORE["AgentSubmissionStore<br/>(src/agent-execution-store.ts)"]
        PI["Pi Provider<br/>(src/runtime/providers.ts)"]
    end

    DIRECTIVE -.->|Scanned by Vite| HARNESS
    FUNCTION -.->|Identity| HARNESS
    STATIC_NAME -.->|Override| HARNESS

    HARNESS -->|Mounts| PROPS
    HARNESS -->|Executes| HOOKS
    HARNESS -->|Spawns| SESSION
    SESSION -->|Inference via| PI
    SESSION -->|File Ops via| ENV
    SESSION -->|Appends to| DS_STREAM
    SESSION -->|Settles| SUB_STORE
```

Sources: [packages/runtime/src/harness.ts:102-120](), [packages/runtime/src/session.ts:8-25](), [packages/runtime/src/types.ts:102-107]()

### Request Handling and Submission Lifecycle

Title: "Durable Submission Lifecycle"
```mermaid
graph LR
    subgraph "Ingress"
        DISPATCH["dispatch()<br/>(src/runtime/flue-app.ts)"]
        HTTP_REQ["POST /agents/:id<br/>(src/runtime/handle-agent.ts)"]
    end

    subgraph "Admission"
        DELIVERED_MSG["DeliveredMessage<br/>(kind: 'user' | 'signal')"]
        SUB_ID["submissionId<br/>(sub_ / sub_ik_ prefix)<br/>(src/runtime/ids.ts)"]
        ADMIT["admitAttachedSubmission()"]
    end

    subgraph "Execution (src/session.ts)"
        RENDER["Render Loop<br/>(src/hooks/render.ts)"]
        INFERENCE["Model Turn"]
        TOOLS["Tool Execution"]
        COMPACT["Compaction"]
    end

    subgraph "Settlement"
        OUTBOX["Settlement Outbox"]
        DEADLINE["enforce_deadline FlueEvent"]
        REPLY["AgentReply"]
    end

    DISPATCH --> DELIVERED_MSG
    HTTP_REQ --> ADMIT
    ADMIT --> DELIVERED_MSG
    DELIVERED_MSG --> SUB_ID
    SUB_ID --> RENDER
    RENDER --> INFERENCE
    INFERENCE --> TOOLS
    TOOLS --> RENDER
    INFERENCE --> COMPACT
    INFERENCE --> OUTBOX
    OUTBOX --> DEADLINE
    DEADLINE --> REPLY
```

Sources: [packages/runtime/src/types.ts:65-74](), [packages/runtime/src/runtime/handle-agent.ts:91-129](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/session.ts:1-250]()

---

## Core Systems & Subsystems

### Agent Function Model & Harness
Agents are written as plain exported TypeScript functions stamped with the `'use agent'` directive [packages/runtime/src/types.ts:102-107](). They are managed at runtime by `FlueHarness`, which coordinates state buffers, render cycles, environment slots, and tool execution [packages/runtime/src/harness.ts:102-120]().
- For details, see [Agent Functions, Hooks & Lifecycle](#3.2.1).

### Dispatch, Routing & Channels
Inbound messages enter the system via `dispatch()`, direct HTTP POST handlers, or verified channel webhooks [packages/runtime/src/runtime/flue-app.ts:71-93](). Explicit routing is managed via `createAgentRouter()` and `createChannelRouter()` mapped in `app.ts` [packages/runtime/src/index.ts:98-99]().
- For details, see [Agent Functions, Hooks & Lifecycle](#3.2.1) and [Writing Agents & Routing](#5.1).

### Providers, Observability & Instrumentation
The runtime integrates with LLM providers through `setProvider()`, handling dynamic model resolution and telemetry propagation [packages/runtime/src/index.ts:102](). Global event subscription is enabled via `observe()` and distributed tracing through `instrument()` [packages/runtime/src/index.ts:76]().
- For details, see [Observability & Evals](#5.6) and [Provider & Model Configuration](#5.4).

### Sandboxes & Persistence
Execution isolation is provided by pluggable `SandboxFactory` implementations, including host-level `local()` environments for Node and `cloudflareSandbox()` for Workers [packages/runtime/src/index.ts:106](), [packages/runtime/src/cloudflare/cf-sandbox.ts:58-65](). Persistence is structured around the `PersistenceAdapter` interface supporting SQLite, PostgreSQL, and other stores [packages/runtime/src/internal.ts:12-20]().
- For details, see [Default & Local Sandboxes](#4.1), [Cloudflare Shell Sandbox](#4.2), and [Persistence Adapters](#6.2).

### Error Model
Flue defines a structured error hierarchy rooted in `FlueError` and `FlueHttpError` [packages/runtime/src/errors.ts:1-150](). Errors separate public-facing caller prose (`message`, `details`) from local developer debugging guidance (`dev`), ensuring sensitive framework mechanics are never leaked in production environments [packages/runtime/src/errors.ts:21-55]().

Sources: [packages/runtime/src/index.ts:1-110](), [packages/runtime/src/errors.ts:1-150](), [packages/runtime/src/harness.ts:102-120]()

---

## Child Pages

- [Agent Functions, Hooks & Lifecycle](#3.2.1) — Reference for agent functions, the render contract, defineTool, defineSkill, defineSubagent, and all hooks (`useModel`, `useTool`, `usePersistentState`, etc.).
- [Session Management & Compaction](#3.2.2) — Deep dive into the Session execution engine, durable submissions, the join protocol, compaction strategies, and sandbox environment swapping.
- [Build System (@flue/vite internals)](#3.2.3) — Technical details of the Vite plugin pipeline, `'use agent'` scanning, virtual module generation, and target-specific server/worker bootstraps.

Sources: [packages/runtime/src/index.ts:1-181](), [packages/runtime/src/types.ts:1-174](), [packages/runtime/src/session.ts:1-250](), [packages/runtime/src/errors.ts:1-150](), [packages/runtime/src/harness.ts:1-183]()

---

# Page: Agent Functions, Hooks & Lifecycle

# Agent Functions, Hooks & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/guide/mcp.md](apps/docs/src/content/docs/guide/mcp.md)
- [apps/docs/src/content/docs/guide/skills.md](apps/docs/src/content/docs/guide/skills.md)
- [apps/docs/src/content/docs/guide/tools.md](apps/docs/src/content/docs/guide/tools.md)
- [apps/docs/src/content/docs/reference/agent-api.md](apps/docs/src/content/docs/reference/agent-api.md)
- [biome.jsonc](biome.jsonc)
- [packages/runtime/src/abort.ts](packages/runtime/src/abort.ts)
- [packages/runtime/src/agent.ts](packages/runtime/src/agent.ts)
- [packages/runtime/src/cloudflare/cf-sandbox.ts](packages/runtime/src/cloudflare/cf-sandbox.ts)
- [packages/runtime/src/context.ts](packages/runtime/src/context.ts)
- [packages/runtime/src/hooks/use-tool.ts](packages/runtime/src/hooks/use-tool.ts)
- [packages/runtime/src/mcp-types.ts](packages/runtime/src/mcp-types.ts)
- [packages/runtime/src/mcp.ts](packages/runtime/src/mcp.ts)
- [packages/runtime/src/node/local-env.ts](packages/runtime/src/node/local-env.ts)
- [packages/runtime/src/node/local.ts](packages/runtime/src/node/local.ts)
- [packages/runtime/src/result.ts](packages/runtime/src/result.ts)
- [packages/runtime/src/sandbox.ts](packages/runtime/src/sandbox.ts)
- [packages/runtime/src/skill-frontmatter.ts](packages/runtime/src/skill-frontmatter.ts)
- [packages/runtime/src/tool-entrypoint.ts](packages/runtime/src/tool-entrypoint.ts)
- [packages/runtime/src/tool-types.ts](packages/runtime/src/tool-types.ts)
- [packages/runtime/src/tool.ts](packages/runtime/src/tool.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



This page provides full technical reference documentation for the Flue agent function model and lifecycle runtime [apps/docs/src/content/docs/reference/agent-api.md:1-8](). In this architecture, autonomous AI agents are authored as plain TypeScript functions marked with the `'use agent'` directive [packages/runtime/src/index.ts:98-98](). They declare their capabilities, tools, states, and event listeners entirely through synchronous **Hooks**, following a strict **Render Contract** where the function executes on every conversation turn to determine the agent's live configuration state [packages/runtime/src/client.ts:5-10]().

Sources: [packages/runtime/src/index.ts:98-98](), [packages/runtime/src/client.ts:5-10](), [apps/docs/src/content/docs/reference/agent-api.md:1-8]()

---

## Agent Functions & The `'use agent'` Directive

An agent is defined by exporting a capitalized function from a module that starts with the `'use agent'` directive [packages/runtime/src/index.ts:98-98](). The build system scans these modules via `@flue/vite` to register the exported function's durable identity and route bindings [packages/runtime/src/runtime/registration.ts:112-117]().

```ts title="src/agents/support-agent.ts"
'use agent';
import { useModel, useTool } from '@flue/runtime';
import { lookupOrder } from '../tools/lookup-order.ts';

export function SupportAgent() {
  useModel('anthropic/claude-haiku-4-5');
  useTool(lookupOrder);
  return 'Help customers check the status of their orders.';
}
```

- **Identity & Statics**: The PascalCase name of the exported function serves as the durable storage namespace [packages/runtime/src/runtime/registration.ts:112-117](). An optional `agentName` static property can override this default name [packages/runtime/src/types.ts:113-113]().
- **Agent Props**: When invoked by the runtime harness, the root agent function receives an `AgentProps` object containing the instance `id` [packages/runtime/src/types.ts:85-87](), active incarnation unique identifier `uid` [packages/runtime/src/types.ts:108-108](), and initial data payload [packages/runtime/src/types.ts:90-97]().
- **Synchronous Execution**: Agent functions must execute synchronously. Returning a promise throws `[flue] Agent functions must be synchronous.` [apps/docs/src/content/docs/reference/agent-api.md:30-31]()

Sources: [packages/runtime/src/runtime/registration.ts:112-117](), [packages/runtime/src/types.ts:85-113](), [apps/docs/src/content/docs/reference/agent-api.md:30-31]()

---

## Natural Language to Code Entity Mapping: Agent Registration & Routing

This diagram maps natural-language agent configuration concepts to the concrete runtime code entities and build annotations that execute them.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_AGENT["Agent Function Definition"]
        NL_HOOKS["Declarative Capabilities (Hooks)"]
        NL_ROUTE["Route & ID Resolution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DIR["'use agent' directive (index.ts)"]
        REG["__flueBindAgentModule() (registration.ts)"]
        ROUTER["createAgentRouter() (handle-agent.ts)"]
        SESS["Session & Harness (session.ts / harness.ts)"]
    end

    NL_AGENT -->|"stamped at build time"| DIR
    DIR -->|"registers export"| REG
    REG -->|"mounted to"| ROUTER
    NL_HOOKS -->|"evaluated inside"| SESS
    NL_ROUTE -->|"keyed by agentName"| ROUTER
```

Sources: [packages/runtime/src/index.ts:98-98](), [packages/runtime/src/runtime/registration.ts:112-117](), [packages/runtime/src/session.ts:1-30]()

---

## The Render Contract & Execution Loop

Flue executes agents using an iterative **Render → Inference → Execution** loop coordinated by the `Session` and `Harness` classes [packages/runtime/src/session.ts:241-242]().

1. **Render Phase**: The agent function is evaluated synchronously. All hooks execute in a deterministic order to construct the active render frame [packages/runtime/src/client.ts:5-10]().
2. **Inference Phase**: The runtime compiles tools, system prompt modifications, model configurations, and memory parameters returned by hooks, feeding them to the underlying LLM provider [packages/runtime/src/session.ts:79-87]().
3. **Execution Phase**: If the model emits tool calls, the runtime executes them against the sandbox or registered tool handlers, records outputs, and triggers a fresh re-render turn [packages/runtime/src/session.ts:182-184]().
4. **Settlement**: When the model emits text responses or completes execution paths, the turn settles and results are committed to the durable conversation stream [packages/runtime/src/session.ts:153-157]().

### Hook Rules
- **Top-Level Execution**: Hooks must always be invoked at the top level of the agent function block.
- **No Conditional Hooks**: Hooks cannot be wrapped inside conditional statements (`if`), loops (`for`), or nested subroutines.
- **Deterministic Ordering**: The relative invocation order of all hooks must remain constant across every re-render of a single instance [packages/runtime/src/client.ts:5-10]().

Sources: [packages/runtime/src/client.ts:5-10](), [packages/runtime/src/session.ts:79-184]()

---

## Agent Hooks Reference

### Capability Hooks
These hooks declare model behavior, filesystem environments, tools, skills, subagents, and MCP connections.

| Hook | Signature / Arguments | Description |
| :--- | :--- | :--- |
| `useModel` | `(model: string, config?: CompactionConfig, level?: ThinkingLevel)` | Configures the underlying LLM model specifier, compaction thresholds, and reasoning depth [packages/runtime/src/hooks/use-model.ts:63](). |
| `useSandbox` | `(factory: SandboxFactory)` | Attaches a sandboxed filesystem and shell environment provider (e.g., `local()`) [packages/runtime/src/hooks/use-sandbox.ts:72-72](). |
| `useTool` | `(definition: ToolDefinition)` | Registers a custom tool created via `defineTool` [packages/runtime/src/tool.ts:21-42](). |
| `useSkill` | `(definition: SkillDefinition \| SkillReference)` | Injects skill instructions and supporting resources from `SKILL.md` bundles [packages/runtime/src/hooks/use-skill.ts:48](). |
| `useSubagent` | `(definition: GeneralSubagent)` | Registers a delegate agent that can be spawned via the internal `task` tool [packages/runtime/src/hooks/use-subagent.ts:74-74](). |
| `useMcpConnection` | `(definition: McpConnectionDefinition)` | Connects to remote Model Context Protocol servers to expose external tools [packages/runtime/src/mcp.ts:96-98](). |

### Data & State Hooks
These hooks provide access to session memory, input messages, instructions, and initial payloads.

| Hook | Return Type | Description |
| :--- | :--- | :--- |
| `useInstruction` | `void` | Dynamically appends system prompt instructions to the context [packages/runtime/src/hooks/use-instruction.ts:26](). |
| `usePersistentState` | `[T, StateSetter<T>]` | Manages durable JSON state that survives session restarts and turn iterations [packages/runtime/src/hooks/use-persistent-state.ts:69-69](). |
| `useInitialData` | `T` | Retrieves the validated birth data passed when the instance was created [packages/runtime/src/hooks/use-initial-data.ts:49](). |
| `useDelivery` | `DeliveredMessage` | Returns the current user message or system signal triggering the turn [packages/runtime/src/hooks/use-delivery.ts:61](). |

Sources: [packages/runtime/src/tool.ts:21-42](), [packages/runtime/src/mcp.ts:96-98](), [packages/runtime/src/hooks/use-model.ts:63](), [packages/runtime/src/hooks/use-sandbox.ts:72-72](), [packages/runtime/src/hooks/use-skill.ts:48](), [packages/runtime/src/hooks/use-subagent.ts:74-74](), [packages/runtime/src/hooks/use-instruction.ts:26](), [packages/runtime/src/hooks/use-persistent-state.ts:69-69](), [packages/runtime/src/hooks/use-initial-data.ts:49](), [packages/runtime/src/hooks/use-delivery.ts:61]()

---

## Entity Definitions (`defineTool`, `defineSkill`, `defineSubagent`)

### defineTool
`defineTool` creates strongly-typed agent tools backed by Valibot parameter schemas [packages/runtime/src/tool.ts:21-42]().
- **durable: true**: When enabled, tool executions utilize durable steps (`ctx.step` / `step.do()`) to memoize side effects, ensuring external API calls or mutations are not re-run during recovery replays [packages/runtime/src/tool-types.ts:27-32]().
- **harness: true**: Grants the tool direct handle access to the underlying `FlueHarness` environment facilities [packages/runtime/src/tool-types.ts:64-64]().

```ts title="src/tools/lookup-order.ts"
import { defineTool } from '@flue/runtime';
import * as v from 'valibot';

export const lookupOrder = defineTool({
  name: 'lookup_order',
  description: 'Look up one order by id and return its current status.',
  input: v.object({ orderId: v.string() }),
  async run({ data }) {
    return { output: { status: 'shipped', eta: 'tomorrow' } };
  },
});
```

### defineSkill & defineSubagent
`defineSkill` packages markdown instruction files (`SKILL.md`) and resource assets into reusable capability definitions consumed by `useSkill()` [apps/docs/src/content/docs/guide/skills.md:98-112](). `defineSubagent` wraps agent functions or references into subagent definitions invoked via delegation scopes [packages/runtime/src/hooks/use-subagent.ts:74-74]().

Sources: [packages/runtime/src/tool.ts:21-42](), [packages/runtime/src/tool-types.ts:27-64](), [packages/runtime/src/hooks/use-subagent.ts:74-74](), [apps/docs/src/content/docs/guide/skills.md:98-112]()

---

## Natural Language to Code Entity Mapping: Submission & Turn Lifecycle

This diagram maps user interaction states and system flows to concrete runtime modules during a message submission and execution cycle.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        USER_MSG["User Sends Message / Prompt"]
        TURN_EXEC["Model Tool Calling / Generation"]
        TURN_SETTLE["Turn Finalization"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ROUTER["createAgentRouter() (handle-agent.ts)"]
        SESSION["Session.runTurn() (session.ts)"]
        AGENT_FN["AgentFunction Execution (client.ts)"]
        REC_WRITER["ConversationRecordWriter (conversation-writer.ts)"]
    end

    USER_MSG -->|"HTTP POST /:id"| ROUTER
    ROUTER -->|"admits & dispatches"| SESSION
    SESSION -->|"evaluates hooks"| AGENT_FN
    AGENT_FN -->|"returns instructions"| SESSION
    SESSION -->|"commits events"| REC_WRITER
    TURN_SETTLE -->|"settles submission"| ROUTER
```

Sources: [packages/runtime/src/client.ts:1-25](), [packages/runtime/src/session.ts:1-30]()

---

## Submission & Turn Lifecycle

Every message delivered to an agent instance creates a tracked **Submission** object processed through admission, rendering, inference, and settlement stages [packages/runtime/src/runtime/handle-agent.ts:91-133]().

```mermaid
sequenceDiagram
    participant Client
    participant Router as "createAgentRouter (handle-agent.ts)"
    participant Session as "Session (session.ts)"
    participant Agent as "Agent Function (client.ts)"

    Client->>Router: "POST /:id (DeliveredMessage)"
    Router->>Router: "parseDeliveredInput() & Admit"
    Router-->>Client: "202 Accepted (submissionId)"
    
    loop Turn Execution Loop
        Router->>Agent: "Render (Run Hooks)"
        Agent-->>Router: "Configuration (Model, Tools, Sandbox)"
        Router->>Session: "Process Turn"
        Session->>LLM: "Inference Request"
        LLM-->>Session: "Tool Call or Text Output"
        Session->>Router: "Commit Stream Record"
    end
    
    Session->>Router: "Settle Submission Outbox"
```

Sources: [packages/runtime/src/runtime/handle-agent.ts:91-133](), [packages/runtime/src/session.ts:1-30](), [packages/runtime/src/client.ts:1-25]()

---

# Page: Session Management & Compaction

# Session Management & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/streaming-protocol.md](apps/docs/src/content/docs/reference/streaming-protocol.md)
- [apps/docs/src/content/docs/sdk/flue-client.md](apps/docs/src/content/docs/sdk/flue-client.md)
- [apps/www/package.json](apps/www/package.json)
- [examples/chat-sdk/package.json](examples/chat-sdk/package.json)
- [examples/hello-world/package.json](examples/hello-world/package.json)
- [examples/react-chat/package.json](examples/react-chat/package.json)
- [packages/runtime/src/cloudflare/workers-ai-provider.ts](packages/runtime/src/cloudflare/workers-ai-provider.ts)
- [packages/runtime/src/compaction.ts](packages/runtime/src/compaction.ts)
- [packages/runtime/src/conversation-projections.ts](packages/runtime/src/conversation-projections.ts)
- [packages/runtime/src/conversation-public.ts](packages/runtime/src/conversation-public.ts)
- [packages/runtime/src/conversation-records.ts](packages/runtime/src/conversation-records.ts)
- [packages/runtime/src/conversation-reducer.ts](packages/runtime/src/conversation-reducer.ts)
- [packages/runtime/src/conversation-writer.ts](packages/runtime/src/conversation-writer.ts)
- [packages/runtime/src/runtime/providers.ts](packages/runtime/src/runtime/providers.ts)
- [packages/sdk/src/public/conversation-stream.ts](packages/sdk/src/public/conversation-stream.ts)
- [packages/sdk/src/public/conversation.ts](packages/sdk/src/public/conversation.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details how Flue manages agent session lifecycles, persists conversation history through durable record streams, and handles long-running interactions via an automated context compaction system and durable submission protocol.

---

## 1. Overview & Session Architecture

In Flue, a **Session** is the primary unit of interaction between a user (or trigger) and an agent instance. It maintains conversation state, manages the underlying LLM harness, and coordinates persistence via a `ConversationStreamStore` [packages/runtime/src/runtime/conversation-stream-store.ts](). As conversations grow, Flue uses an automated **Compaction** system to summarize historical context and track file operations without context window overflow.

The core execution coordinates through the `Session` class [packages/runtime/src/session.ts](), wrapping agent execution models from `@earendil-works/pi-agent-core` [packages/runtime/src/session.ts:15]().

Title: Session Data Flow & Code Entities
```mermaid
sequenceDiagram
    participant SDK as "FlueClient (@flue/sdk)"
    participant App as "createAgentRouter() (flue-app.ts)"
    participant Coord as "NodeAgentCoordinator (agent-coordinator.ts)"
    participant Sess as "Session (session.ts)"
    participant Writer as "ConversationRecordWriter (conversation-writer.ts)"
    participant Store as "ConversationStreamStore (conversation-stream-store.ts)"

    SDK->>App: "send(DeliveredMessage)"
    App->>Coord: "admitDispatch()"
    Coord->>Store: "appendBatch(submission_admitted)"
    Coord->>Sess: "processSubmissionInput()"
    Sess->>Writer: "append(user_message)"
    Sess->>Sess: "runAgentLoop()"
    Note over Sess: "Render -> Inference -> Tool"
    Sess->>Writer: "append(assistant_message_started)"
    Sess->>Coord: "settle()"
    Coord->>Store: "appendBatch(submission_settled)"
```
Sources: [packages/runtime/src/session.ts:311](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/node/agent-coordinator.ts:107](), [packages/runtime/src/conversation-writer.ts:140-150]()

Sources: [packages/runtime/src/session.ts](), [packages/runtime/src/runtime/conversation-stream-store.ts](), [packages/runtime/src/node/agent-coordinator.ts](), [packages/runtime/src/conversation-writer.ts]()

---

## 2. The Agent Loop & State Management

The execution engine follows a strict four-phase agent loop: **render → inference → tool execution → settlement**.

1. **Render**: The agent function executes, invoking hooks like `useTool`, `useModel`, and `useDataWriter` to assemble the active turn configuration.
2. **Inference**: The runtime builds a `CanonicalContext` from the `ReducedConversationState` [packages/runtime/src/conversation-reducer.ts:130]() and submits model requests via the active provider [packages/runtime/src/runtime/providers.ts:31]().
3. **Tool Execution**: Tool calls are dispatched and executed. Tools marked with `durable: true` utilize `ctx.step` and `step.do()` to memoize side effects.
4. **Settlement**: The submission concludes when the model returns a terminal stop reason or a terminal tool completes.

### Conversation Projections & Reducers
Instead of reading raw append-only logs on every turn, Flue projects raw `ConversationRecord` arrays into a `ReducedInstanceState` using `reduceConversationRecords` [packages/runtime/src/conversation-reducer.ts:9](). The `ReducedConversationState` [packages/runtime/src/conversation-reducer.ts:130]() maintains active branches, in-progress assistant messages, tool outcome caches, and response metadata.

Title: Conversation Reduction & Projection
```mermaid
flowchart TD
    Raw["Raw ConversationRecord Stream"] --> Reducer["reduceConversationRecords() (conversation-reducer.ts)"]
    Reducer --> State["ReducedInstanceState (conversation-reducer.ts)"]
    State --> Projected["ReducedConversationState (conversation-reducer.ts)"]
    Projected --> UI["projectConversationUi() (conversation-projections.ts)"]
    UI --> Snapshot["AgentConversationSnapshot (conversation-public.ts)"]
```
Sources: [packages/runtime/src/conversation-reducer.ts:1-183](), [packages/runtime/src/conversation-projections.ts:1-150](), [packages/runtime/src/conversation-public.ts:32-48]()

Sources: [packages/runtime/src/conversation-reducer.ts](), [packages/runtime/src/conversation-projections.ts](), [packages/runtime/src/conversation-public.ts]()

---

## 3. Compaction System & File Operation Tracking

Compaction prevents context exhaustion by summarizing older conversation segments when token counts exceed safety thresholds [packages/runtime/src/compaction.ts:172-181]().

### Trigger Modes & Configuration
* **Threshold Compaction**: Evaluated via `shouldCompact()` when estimated context tokens exceed `contextWindow - reserveTokens` [packages/runtime/src/compaction.ts:172-181](). Default thresholds are computed dynamically via `deriveCompactionDefaults()` [packages/runtime/src/compaction.ts:53-74]().
* **Overflow Recovery**: Triggered automatically when the LLM returns a context overflow status (`isContextOverflow`) [packages/runtime/src/compaction.ts:20](), executing emergency summarization before retrying the inference turn.

### File-Op Tracking
During compaction and conversation reduction, file modifications and read operations are tracked via `FileOps` structures [packages/runtime/src/compaction.ts:185-189]() extracted from assistant tool calls (`read`, `write`, `edit`), preserving workspace state context across summary boundaries.

Sources: [packages/runtime/src/compaction.ts:1-204]()

---

## 4. Durable Submissions, Join Protocol & Deadlines

Flue guarantees that admitted work reaches a terminal state through persistent submission tracking and admission pipelines.

### Submission Lifecycle & Classification
The persisted state of any input is classified using `classifySubmissionState()` [packages/runtime/src/submission-state.ts](), which analyzes active-path entries following a submission record to determine if execution is completed, interrupted, or requires a recovery resume mode (`input_only`, `tool_results`, `stream_continuation`, `overflow`, or `aborted_partial`) [packages/runtime/src/submission-state.ts:94-101]().

### Join Protocol & Deadline Enforcement
* **Join Protocol**: Direct deliveries arriving while an agent is busy are absorbed at turn boundaries via join sources, preventing stale model execution.
* **Deadline Enforcement**: Timed executions evaluate the `enforce_deadline` FlueEvent to trigger force-settlement and handle graceful termination of long-running sessions.

Sources: [packages/runtime/src/submission-state.ts:1-485]()

---

## 5. Delegation, Task Spawning & Sandbox Swapping

Agents can spawn child tasks and delegate execution to subagents.

* **Task Delegation**: `useSubagent` registers child capabilities called via the built-in `task` tool [packages/runtime/src/hooks/use-subagent.ts](). The runtime spawns isolated `TaskSession` scopes [packages/runtime/src/session-identity.ts]().
* **Environment Swapping**: `SessionEnvSlot` enables mid-conversation sandbox swapping. When an agent invokes `useSandbox()` with a new factory, subsequent tool executions seamlessly transition to the new environment without breaking the parent session continuity.

Sources: [packages/runtime/src/session.ts](), [packages/runtime/src/session-identity.ts](), [packages/runtime/src/hooks/use-subagent.ts]()

---

# Page: Build System (@flue/vite internals)

# Build System (@flue/vite internals)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/assistant/package.json](examples/assistant/package.json)
- [examples/cloudflare/package.json](examples/cloudflare/package.json)
- [packages/vite/src/agent-scan.ts](packages/vite/src/agent-scan.ts)
- [packages/vite/src/markdown-import-plugin.ts](packages/vite/src/markdown-import-plugin.ts)

</details>



This page details the build pipeline inside `@flue/vite`, covering plugin lifecycle hooks, the `'use agent'` scan and identity stamping mechanics, virtual modules, generated Node.js and Cloudflare entries, wrangler configuration merging, the providers module generator, and the markdown/skill import plugin.

---

## 1. Overview & Scope

The Flue build system is powered by the `@flue/vite` package, which exports the core `flue()` Vite plugin [packages/vite/package.json:2-2](). It transforms a project of plain TypeScript agent functions marked with the `'use agent'` directive [packages/vite/src/agent-scan.ts:12-32]() into deployable artifacts for two primary execution targets: **Node.js** (via `vite dev` and `vite build`) and **Cloudflare Workers** (via `flue()` integrated with `@cloudflare/vite-plugin`) [packages/vite/CHANGELOG.md:41-43]().

Sources: `[packages/vite/package.json:2-2](), [packages/vite/src/agent-scan.ts:12-32]()`

---

## 2. The `flue()` Plugin Lifecycle & Architecture

The `flue()` Vite plugin coordinates agent discovery, virtual module routing, identity transformations, and target-specific bootstrapping. It hooks into standard Vite lifecycle events—such as `config`, `configResolved`, `resolveId`, `load`, and `transform`—to construct the application graph without modifying the user's source files on disk.

Title: fluePluginLifecycleAndDataFlow
```mermaid
graph TD
    subgraph "Initialization Phase"
        CONFIG["config()"] --> RESOLVED["configResolved(resolvedConfig)"]
        RESOLVED --> SCAN["scanAgents(root, agents)"]
    end

    subgraph "Module Resolution & Loading"
        ID["resolveId(id)"] --> LOAD["load(id)"]
        LOAD --> V_AGENTS["virtual:flue/agents"]
        LOAD --> V_SERVER["virtual:flue/server"]
        LOAD --> V_WORKER["virtual:flue/worker"]
        LOAD --> V_PROVIDERS["virtual:flue/providers"]
    end

    subgraph "Transformation Phase"
        TRANS["transform(code, id)"] --> DIRECTIVE{"Has 'use agent'?"}
        DIRECTIVE -- "Yes" --> STAMP["transformUseAgent()"]
    end

    subgraph "Code Entities Space"
        fluePlugin["flue() in packages/vite/src/flue-plugin.ts"]
        scanAgentsFn["scanAgents() in packages/vite/src/agent-scan.ts"]
        agentDirective["AGENT_DIRECTIVE in packages/vite/src/agent-scan.ts"]
        identityTransform["transformUseAgent() in packages/vite/src/use-agent-transform.ts"]
    end

    CONFIG -.-> fluePlugin
    SCAN -.-> scanAgentsFn
    DIRECTIVE -.-> agentDirective
    STAMP -.-> identityTransform
```

Sources: `[packages/vite/src/agent-scan.ts:12-70](), [packages/vite/src/markdown-import-plugin.ts:53-165]()`

---

## 3. 'use agent' Scan and Identity Stamping Transform

Flue discovers agents by scanning source directories for modules containing the `'use agent'` directive [packages/vite/src/agent-scan.ts:12-32](). 

### Scanning Mechanics
1. **Directory Crawl**: `scanAgents()` performs a glob-based crawl over the project source root, omitting exclusions like `node_modules`, `dist`, and `.wrangler` directories [packages/vite/src/agent-scan.ts:57-68]().
2. **AST Parsing**: Vite's built-in AST parser (`parseAstAsync`) evaluates the ECMAScript directive prologue, ensuring strict compliance with module syntax rather than relying on brittle regex matching [packages/vite/src/agent-scan.ts:12-17]() [packages/vite/src/markdown-import-plugin.ts:26-30]().
3. **Identity Derivation**: Every exported capitalized function in a marked module is treated as an agent [packages/vite/src/agent-scan.ts:12-16](). The function name serves as the durable storage identity unless an `agentName` static override is explicitly assigned (`MyAgent.agentName = 'custom-name'`) [packages/vite/src/agent-scan.ts:19-23]().
4. **Error Handling**: The scanner validates against duplicate agent identities (`DuplicateAgentIdentityError`) and case/dash collisions on generated durable identifiers (`AgentIdentifierCollisionError`) [packages/vite/src/agent-scan.ts:101-153]().

Title: agentDiscoveryAndIdentityMapping
```mermaid
graph LR
    subgraph "Source Space"
        SRC["Source Files (.ts/.js)"] --> AST["parseAstAsync()"]
    end

    subgraph "Scan & Validation"
        AST --> DIR{"'use agent' Prologue?"}
        DIR -- "Yes" --> CAP["Exported Capitalized Function"]
        CAP --> ID["Derive Identity or agentName"]
        ID --> VAL["DuplicateAgentIdentityError Check"]
    end

    subgraph "Code Entities Space"
        scanAgentsFn["scanAgents() in packages/vite/src/agent-scan.ts"]
        duplicateErr["DuplicateAgentIdentityError in packages/vite/src/agent-scan.ts"]
        collisionErr["AgentIdentifierCollisionError in packages/vite/src/agent-scan.ts"]
    end

    VAL -.-> scanAgentsFn
    VAL -.-> duplicateErr
    VAL -.-> collisionErr
```

Sources: `[packages/vite/src/agent-scan.ts:12-162]()`

---

## 4. Virtual Modules and Markdown Import Plugin

The build system exposes several virtual modules to link compiled agents and routing configurations, alongside a dedicated markdown processing plugin.

### Virtual Modules Registry
* `virtual:flue/agents`: Exports the consolidated mapping of all scanned agent modules.
* `virtual:flue/server`: Bootstraps the Node.js server environment and mounts user routes.
* `virtual:flue/worker`: Generates the Cloudflare Worker entry point containing durable object bindings.
* `virtual:flue/providers`: A tree-shakable module resolving registered LLM providers.

### Markdown Import Plugin (`markdownImportPlugin`)
The built-in markdown import plugin intercepts `.md` specifiers during module transformation [packages/vite/src/markdown-import-plugin.ts:53-136](). When an agent imports a `SKILL.md` file, the plugin packages the target directory into a structured `PackagedSkillDirectory` payload, while ordinary markdown files load as plain text modules [packages/vite/src/markdown-import-plugin.ts:112-125]().

Sources: `[packages/vite/src/markdown-import-plugin.ts:53-165]()`

---

## 5. Cloudflare Target Internals & `flueWorkerConfig()`

When configured for Cloudflare targets, `@flue/vite` interoperates with `@cloudflare/vite-plugin` [examples/cloudflare/package.json:18-23]().

### Generated Durable Objects
For every scanned agent, the build pipeline generates a dedicated Durable Object class named `Flue<PascalName>Agent`. These classes extend the runtime base implementation and utilize Durable Object SQLite storage.

### `flueWorkerConfig()`
This helper function merges the user's `wrangler.jsonc` file with Flue's required configurations in memory. It automatically provisions `durable_objects` bindings for each discovered agent and registers required migration steps.

Sources: `[examples/cloudflare/package.json:18-23]()`

---

## 6. Node Server Bootstrap & Monorepo Dependency Resolver

For the Node.js target, `vite build` generates `dist/server.mjs`.

### Bootstrap Workflow
1. Automatically loads environment variables via `.env` integration.
2. Imports the user's `app.ts` definition as the routing map.
3. Initializes the persistence adapter specified in `db.ts` (note that `db.ts` is explicitly disallowed and rejected at build time on Cloudflare targets).
4. Launches a Hono-powered HTTP server listening on `process.env.PORT` or port `3000` by default.

### Monorepo Resolver
Within pnpm workspaces and multi-package monorepos, the build system resolves internal workspace dependencies (such as `@flue/runtime`) to ensure build-time static scanning aligns cleanly with runtime execution [examples/cloudflare/package.json:13-13]().

Sources: `[examples/cloudflare/package.json:13-13]()`

---

## 7. `vite.config.ts` Patterns

Projects define their build configuration by invoking the `flue()` plugin inside `vite.config.ts`. 

### Node.js Target Pattern
```typescript
import { defineConfig } from 'vite';
import { flue } from '@flue/vite';

export default defineConfig({
  plugins: [flue()],
});
```

### Cloudflare Target Pattern
```typescript
import { defineConfig } from 'vite';
import { flue, flueWorkerConfig } from '@flue/vite';
import { cloudflare } from '@cloudflare/vite-plugin';

export default defineConfig({
  plugins: [
    flue(),
    cloudflare(flueWorkerConfig())
  ],
});
```

Sources: `[examples/cloudflare/package.json:18-23]()`

---

# Page: @flue/cli

# @flue/cli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/docs.md](apps/docs/src/content/docs/cli/docs.md)
- [apps/docs/src/content/docs/cli/overview.md](apps/docs/src/content/docs/cli/overview.md)
- [apps/docs/src/content/docs/cli/run.md](apps/docs/src/content/docs/cli/run.md)
- [packages/cli/bin/flue.mjs](packages/cli/bin/flue.mjs)

</details>



The `@flue/cli` package provides the `flue` binary, the primary command-line interface for the Flue framework. Following the v2.0 redesign, the CLI has been streamlined: development and production builds are now handled directly by Vite via the `@flue/vite` plugin (`vite dev` and `vite build`), while the CLI focuses on transport-free local execution (`flue run`), project scaffolding (`flue init`), integration blueprints (`flue add`/`update`), and offline documentation search (`flue docs`).

**Sources:** [packages/cli/bin/flue.mjs:4-16](), [apps/docs/src/content/docs/cli/overview.md:7-10]()

---

## Runtime Requirements

The CLI requires **Node.js 22.19 or newer** (or Node 23.6+). This version floor is enforced to support native TypeScript configuration loading and modern ESM features without external transpilation. The `flue` binary entrypoint (`packages/cli/bin/flue.mjs`) includes a pre-flight check to validate the environment before handing off control to the core CLI logic in `../dist/flue.js`.

**Sources:** [packages/cli/bin/flue.mjs:18-25](), [packages/cli/bin/flue.mjs:27-63]()

---

## Command Catalog

The CLI provides a focused command catalog tailored for administrative tasks, offline execution, and blueprint management. Note that `flue dev` and `flue build` have been removed; developers must use `vite dev` and `vite build` instead.

| Command | Purpose | Key Behavior |
| :--- | :--- | :--- |
| `flue run <path>` | One-shot execution | Runs an agent module locally without a server. Streams activity to `stderr`, reply to `stdout`. |
| `flue init [dir]` | Project Scaffolding | Scaffolds `vite.config.ts`, `flue.config.ts`, and `src/app.ts`. Prompts for target (Node/Cloudflare). |
| `flue add [kind]` | Fetch Blueprints | Fetches Markdown implementation guides for AI coding agents to follow. |
| `flue update <kind>` | Upgrade Guides | Fetches the upgrade diff for an existing blueprint integration. |
| `flue docs` | Offline Docs | Search and read bundled documentation via `MiniSearch`. |

For detailed documentation on each command's arguments and flags, see the [CLI Commands Reference](#3.3.1).

**Sources:** [apps/docs/src/content/docs/cli/overview.md:25-31](), [apps/docs/src/content/docs/cli/run.md:13-18]()

---

## Local Execution (flue run)

The `flue run` command allows for transport-free local execution of agent modules. It is designed for CI/CD pipelines, cron jobs, and local testing where starting a full HTTP server is unnecessary. 

- **Module-Only Loading**: It loads only the specified agent module and its dependencies. It **never** loads `app.ts`, bypassing global server routing.
- **Persistence**: It uses the project's persistence store configured in `db.ts` or falls back to a local cache database at `node_modules/.cache/flue/run.db`.
- **Stream Separation**: Runtime activity (tool calls, logs) streams to `stderr`, leaving `stdout` clean for pipeable assistant replies or structured JSON envelopes via `--json`.

Title: Flue CLI Execution Flow
```mermaid
graph TD
    subgraph "CLIProcess"
        CLI_Args["CLIArgs"] --> Agent_Loader["AgentLoader"]
        Agent_Loader --> Use_Agent["useAgentDirective"]
        Use_Agent --> Agent_Function["AgentFunction"]
    end

    subgraph "PersistenceLayer"
        Agent_Function --> PersistenceAdapter["PersistenceAdapter"]
        PersistenceAdapter --> Run_Db["RunCacheDatabase"]
    end

    Agent_Function --> Stderr["stderrActivityStream"]
    Agent_Function --> Stdout["stdoutReplyOrJson"]
```
**Sources:** [packages/cli/bin/flue.mjs:1-12](), [apps/docs/src/content/docs/cli/run.md:13-18](), [apps/docs/src/content/docs/cli/run.md:33-54]()

---

## Blueprint & Documentation Systems

The `flue add` and `flue update` commands interact with Flue's blueprint system. Blueprints are Markdown implementation guides containing strict frontmatter and unified diff blocks that AI coding agents use to integrate databases, sandboxes, and channels. The CLI validates these structures using internal helpers like `validateBlueprintBody` and `parseBlueprintFrontmatter` defined in `packages/cli/src/lib/blueprint-index.ts`.

Additionally, `flue docs` enables offline browsing and full-text search of bundled documentation directly from the installed package without network calls.

Title: Blueprint Validation Pipeline
```mermaid
graph LR
    subgraph "BlueprintSource"
        Markdown_File["MarkdownFile"] --> Frontmatter["parseBlueprintFrontmatter"]
        Markdown_File --> Body["validateBlueprintBody"]
    end

    subgraph "CodeEntities"
        Frontmatter --> BlueprintFrontmatter["BlueprintFrontmatter"]
        Body --> Upgrade_Guide["H2UpgradeGuide"]
        Upgrade_Guide --> Version_Entries["VersionEntries"]
    end

    BlueprintFrontmatter --> Kind["kind"]
    BlueprintFrontmatter --> Version["version"]
```
**Sources:** [packages/cli/src/lib/blueprint-index.ts:1-25](), [packages/cli/src/lib/blueprint-index.ts:38-118](), [packages/cli/src/lib/blueprint-index.ts:120-176](), [apps/docs/src/content/docs/cli/docs.md:15-44]()

---

## Child Pages

For more detailed technical specifications, refer to the following sub-pages:

- [CLI Commands Reference](#3.3.1) — Comprehensive reference for all `flue` commands, including flags (`--message`, `--id`, `--name`, `--data`, `--uid`, `--new`, `--env`, `--json`) and subcommands.
- [Dev Server & Vite Integration](#3.3.2) — Documentation on how `vite dev` and `vite build` replace the CLI-driven build system, covering the `flue()` Vite plugin, watch loops, and environment variable handling.

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/docs.md](apps/docs/src/content/docs/cli/docs.md)
- [apps/docs/src/content/docs/cli/overview.md](apps/docs/src/content/docs/cli/overview.md)
- [apps/docs/src/content/docs/cli/run.md](apps/docs/src/content/docs/cli/run.md)
- [packages/cli/src/lib/blueprint-index.ts](packages/cli/src/lib/blueprint-index.ts)
- [packages/mongodb/README.md](packages/mongodb/README.md)
- [packages/mongodb/src/index.ts](packages/mongodb/src/index.ts)
- [packages/mongodb/src/mongodb-adapter.ts](packages/mongodb/src/mongodb-adapter.ts)
- [packages/mongodb/src/mongodb-runner.ts](packages/mongodb/src/mongodb-runner.ts)
- [packages/mongodb/src/schema.ts](packages/mongodb/src/schema.ts)

</details>



This page provides comprehensive technical reference documentation for the `flue` command-line interface (`@flue/cli`), detailing command syntax, flag specifications, configuration resolution, and target-specific execution behaviors.

---

## 1. Overview & Scope

The `flue` CLI is a focused command-line utility shipped in the `@flue/cli` package as a single `flue` binary [apps/docs/src/content/docs/cli/overview.md:7](). Its responsibilities are limited to project scaffolding (`flue init`), local one-shot module execution (`flue run`), blueprint integration retrieval (`flue add`, `flue update`), and offline documentation lookup (`flue docs`) [apps/docs/src/content/docs/cli/overview.md:27-31]().

**v2.x Deprecation Note:** The legacy `flue dev` and `flue build` commands have been completely removed in v2.x [apps/docs/src/content/docs/cli/overview.md:9](). All development servers and production compilation pipelines are now owned natively by Vite via `vite dev` and `vite build`, integrating the `flue()` plugin from `@flue/vite` [apps/docs/src/content/docs/cli/overview.md:9-10]().

Sources: [apps/docs/src/content/docs/cli/overview.md:7-10](), [apps/docs/src/content/docs/cli/overview.md:27-31]()

---

## 2. Runtime Requirements

The `@flue/cli` package enforces strict Node.js runtime boundaries. 

- **Node.js Version:** Requires Node.js `>=22.19` or `>=23.6` [packages/cli/bin/flue.mjs:23-25]().
- **Startup Check:** The binary wrapper performs an explicit version check in `bin/flue.mjs` before executing the compiled CLI bundle in `../dist/flue.js` [packages/cli/bin/flue.mjs:67-70](). This version floor guarantees native support for modern TypeScript configuration parsing and type-stripping features.

Sources: [packages/cli/bin/flue.mjs:23-70]()

---

## 3. Command Reference

### `flue init [directory]`
Scaffolds a new starter project. When flags are omitted, it interactively prompts the user for the deployment target (`node` or `cloudflare`) [apps/docs/src/content/docs/cli/overview.md:27]().

- **Syntax:** `flue init [directory] --target <node|cloudflare>`
- **Generated Artifacts:** Creates `vite.config.ts`, `flue.config.ts`, `package.json`, `src/app.ts`, and a baseline agent module in `src/agents/hello.ts`.
- **Target Differences:** 
  - `node` targets scaffold `src/db.ts` to configure a concrete `PersistenceAdapter`.
  - `cloudflare` targets configure Durable Objects and Workers AI bindings, omitting `src/db.ts` in favor of DO SQLite storage.

Sources: [apps/docs/src/content/docs/cli/overview.md:27](), [examples/assistant/package.json:1-20]()

### `flue run <path>`
Executes a single agent module directly in the local Node.js process: submits a user message, streams activity to `stderr`, outputs the assistant response to `stdout`, and terminates [apps/docs/src/content/docs/cli/run.md:13-15]().

- **Syntax:** `flue run <path> -m <text> [--id <id>] [--name <agent>] [--data <json>] [--uid <uid> | --new] [--env <path>] [--json]`
- **Execution Rules:** Loads only the targeted agent module file and its relative imports; it **never** loads `app.ts` [apps/docs/src/content/docs/cli/run.md:15](). Modules importing platform-specific `cloudflare:*` APIs fail instantly with pointers to `vite dev`.
- **Options:**
  - `-m, --message <text>`: Required user input message submitted to the agent turn [apps/docs/src/content/docs/cli/run.md:24]().
  - `--name <agent>`: Selects a specific agent by its `agentName` static property or exported function name when the module defines multiple agents [apps/docs/src/content/docs/cli/run.md:25]().
  - `--id <id>`: Conversation identifier to create or continue (defaults to a fresh ULID generated on stderr) [apps/docs/src/content/docs/cli/run.md:26]().
  - `--data <json>`: Initial instance-creation data consumed via `useInitialData()`. Ignored if the conversation already exists [apps/docs/src/content/docs/cli/run.md:27]().
  - `--uid <uid>`: Scopes execution exclusively to a conversation instance with this UID [apps/docs/src/content/docs/cli/run.md:28]().
  - `--new`: Restricts execution to creation only; throws an error if the conversation ID already exists [apps/docs/src/content/docs/cli/run.md:29]().
  - `--json`: Forces `stdout` to emit a structured JSON envelope instead of raw text [apps/docs/src/content/docs/cli/run.md:30]().
  - `--env <path>`: Loads an alternate `.env` configuration file prior to execution [apps/docs/src/content/docs/cli/run.md:31]().

Sources: [apps/docs/src/content/docs/cli/run.md:13-31]()

### `flue add [kind] [name|url]`
Fetches integration blueprint implementation guides from the Flue registry for AI coding assistants [apps/docs/src/content/docs/cli/overview.md:29](). Supports integration kinds including `sandbox`, `channel`, `database`, and `tooling` [packages/cli/src/lib/blueprint-index.ts:1-176]().

Sources: [apps/docs/src/content/docs/cli/overview.md:29](), [packages/cli/src/lib/blueprint-index.ts:1-176]()

### `flue update <kind> <name|url>`
Retrieves updated integration blueprints for existing projects to assist automated schema or code refactoring [apps/docs/src/content/docs/cli/overview.md:30]().

Sources: [apps/docs/src/content/docs/cli/overview.md:30]()

### `flue docs [read|search]`
Provides offline access to documentation bundles stored directly within the `@flue/cli` installation [apps/docs/src/content/docs/cli/overview.md:31]().

- `flue docs`: Lists all available pages (`<path> -- <title>`) [apps/docs/src/content/docs/cli/docs.md:16-18]().
- `flue docs read <path>`: Outputs a specific document as raw Markdown to `stdout` [apps/docs/src/content/docs/cli/docs.md:21-23]().
- `flue docs search <query>`: Executes a full-text search query across docs and prints matching results as JSON [apps/docs/src/content/docs/cli/docs.md:25-42]().

Sources: [apps/docs/src/content/docs/cli/overview.md:31](), [apps/docs/src/content/docs/cli/docs.md:16-42]()

---

## 4. Architecture & Data Flow

### Execution Mapping: `flue run`
This diagram bridges natural language CLI invocation to concrete code entities during `flue run`, illustrating how storage adapters, module loading, and the harness interact.

```mermaid
flueRunExecutionMap
    flowchart TD
        CLI["flue run <path>"] -->|"invokes module"| AgentModule["Agent Module File"]
        CLI -->|"discovers persistence"| Storage["db.ts or node_modules/.cache/flue/run.db"]
        AgentModule -->|"extracts handler"| AgentFn["Agent Function ('use agent')"]
        Storage -->|"supplies session"| InitialData["useInitialData()"]
        CLI -->|"coordinates turn"| Harness["FlueHarness"]
        Harness -->|"streams telemetry"| Stderr["stderr"]
        Harness -->|"emits reply"| Stdout["stdout"]
```
Sources: [apps/docs/src/content/docs/cli/run.md:13-17]()

### Project Scaffolding Mapping: `flue init`
This diagram maps `flue init` command options to the physical files and builder routines generated in the workspace.

```mermaid
initScaffoldingMap
    flowchart TD
        Init["flue init [directory]"] --> TargetFlag{"--target flag"}
        TargetFlag -->|"node"| NodeTarget["Node.js Target"]
        TargetFlag -->|"cloudflare"| CloudflareTarget["Cloudflare Target"]

        NodeTarget -->|"scaffolds"| DBTS["src/db.ts (PersistenceAdapter)"]
        NodeTarget -->|"scaffolds"| ViteNode["vite.config.ts (flue plugin)"]

        CloudflareTarget -->|"scaffolds"| CFTS["src/cloudflare.ts"]
        CloudflareTarget -->|"scaffolds"| ViteCF["vite.config.ts (@cloudflare/vite-plugin)"]

        NodeTarget & CloudflareTarget -->|"shares"| AppTS["src/app.ts (createAgentRouter)"]
        NodeTarget & CloudflareTarget -->|"shares"| ConfigTS["flue.config.ts (defineConfig)"]
        NodeTarget & CloudflareTarget -->|"shares"| AgentTS["src/agents/hello.ts ('use agent')"]
```
Sources: [apps/docs/src/content/docs/cli/overview.md:27](), [apps/docs/src/content/docs/cli/run.md:15-17]()

---

## 5. Global Flags

| Flag | Description |
|------|-------------|
| `--help`, `-h` | Prints usage information to `stdout` and exits with code `0` [apps/docs/src/content/docs/cli/overview.md:39](). |
| `--version`, `-v` | Prints the installed package version of `@flue/cli` to `stdout` and exits with code `0` [apps/docs/src/content/docs/cli/overview.md:40](). |

Sources: [apps/docs/src/content/docs/cli/overview.md:37-42]()

---

# Page: Dev Server & Vite Integration

# Dev Server & Vite Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/docs.md](apps/docs/src/content/docs/cli/docs.md)
- [apps/docs/src/content/docs/cli/overview.md](apps/docs/src/content/docs/cli/overview.md)
- [apps/docs/src/content/docs/cli/run.md](apps/docs/src/content/docs/cli/run.md)
- [packages/vite/src/agent-scan.ts](packages/vite/src/agent-scan.ts)
- [packages/vite/src/markdown-import-plugin.ts](packages/vite/src/markdown-import-plugin.ts)

</details>



## Purpose and Scope

This page details the integration between Flue and Vite, focusing on how the `flue()` plugin (`@flue/vite`) operates during development and production builds. It covers the watch-and-rebuild loop, `'use agent'` change detection, configuration resolution via `flue.config.*`, target build outputs for Node.js (`dist/server.mjs`, `dist/app.mjs`) and Cloudflare (`wrangler deploy`), provider bundle tree-shaking, and transport-free execution using `flue run`.

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-14](), [packages/vite/package.json:2-2]()

## Configuration & Discovery

Flue project configuration is managed via an optional `flue.config.*` file at the project root, inline options passed directly to the `flue()` Vite plugin, and resolved programmatically through `@flue/runtime/config`.

### `defineConfig()` and Discovery

The project configuration file exports an object defined with `defineConfig`:

```ts
import { defineConfig } from '@flue/runtime/config';

export default defineConfig({
  target: 'node',
});
```

The configuration file is discovered in the project root using a strict priority order (first match wins):
1. `flue.config.ts`
2. `flue.config.mts`
3. `flue.config.mjs`
4. `flue.config.js`
5. `flue.config.cjs`
6. `flue.config.cts`

The configuration module is evaluated via Node's native dynamic `import()` without Vite transforms. TypeScript config files rely on Node's native type-stripping loader (requiring Node ≥ 22.19 or ≥ 23.6).

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-57]()

### Configuration Fields

`FlueConfig` accepts the following properties:
- `target`: Build target, either `'node'` or `'cloudflare'`. Defaults to auto-detection from the Vite plugin array.
- `app`: Path to the application entry route map (`app.ts`).
- `db`: Path to the persistence entry (`db.ts`) for Node.
- `cloudflare`: Path to non-HTTP Cloudflare handlers entry (`cloudflare.ts`).
- `agents`: Glob narrowing the `'use agent'` scan scope.
- `providers`: List of provider IDs to include for tree-shaking (e.g., `['anthropic', 'openai']`).
- `tracing`: Boolean flag for telemetry.

Sources: [apps/docs/src/content/docs/reference/configuration.md:68-125]()

## The Vite Plugin & Watch-and-Rebuild Loop

The `flue()` Vite plugin manages development and build behaviors, integrating tightly with `vite dev` and `vite build`.

### Watch-and-Rebuild Tiers

1. **Configuration Tier**: Monitors `flue.config.*` using `@flue/runtime/config`. Changes trigger a full Vite server restart.
2. **'use agent' Tier**: Scans files for the `'use agent'` directive via `scanAgents()` [packages/vite/src/agent-scan.ts:49-69](). Adding or removing agents updates the active agent set dynamically via Vite's HMR/module graph without full restarts.
3. **Environment Tier**: Loads `.env`, `.env.local`, `.env.development`, and `.dev.vars` (for Cloudflare local bindings) automatically.

Sources: [apps/docs/src/content/docs/reference/configuration.md:10-13](), [packages/vite/src/agent-scan.ts:49-69]()

### Dev Flow Architecture

Title: "Dev Server Architecture and Agent Scanning Loop"
```mermaid
graph TD
    subgraph "Vite_Plugin_Scope [@flue/vite]"
        SCAN["scanAgents()"]
        TRANSFORM["markdownImportPlugin()"]
        VIRTUAL["VirtualModuleGenerator"]
    end

    subgraph "Dev_Server [vite dev]"
        HMR["ViteHmrEngine"]
        ENV["EnvLoader"]
        WATCH["FileWatcher"]
    end

    subgraph "Target_Execution"
        NODE["NodeServer [dist/server.mjs]"]
        CF["CloudflareWorker [wrangler dev]"]
    end

    WATCH -->|"FileChange"| SCAN
    SCAN -->|"UpdateAgentSet"| VIRTUAL
    VIRTUAL --> HMR
    ENV --> NODE
    ENV --> CF
    TRANSFORM -->|"markdownImportPlugin()"| VIRTUAL
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-14](), [packages/vite/src/markdown-import-plugin.ts:53-65]()

## Target Build Pipelines

Flue supports two primary build targets, auto-detected or specified via `target`.

### Node.js Target Output
The Node target builds via `vite build` to emit:
- `dist/server.mjs`: A self-starting entry point listening on `PORT`.
- `dist/app.mjs`: A non-listening chunk containing the Hono application route map for external embedding.
Persistence is resolved via `db.ts` or falls back to an embedded SQLite configuration.

Sources: [apps/docs/src/content/docs/reference/configuration.md:86-103]()

### Cloudflare Target Output
The Cloudflare target requires `flue()` alongside `@cloudflare/vite-plugin`.
- **Durable Objects**: Generates one Durable Object class per discovered agent (e.g., `Flue<PascalName>Agent`), requiring Durable Object SQLite and migration updates.
- **Wrangler Integration**: `flueWorkerConfig()` merges bindings and migrations into `wrangler.jsonc` in-memory.
- **Tree-Shaking**: The `providers` option restricts imported provider modules from `@earendil-works/pi-ai/providers/<id>` to stay within worker bundle limits.

Sources: [apps/docs/src/content/docs/reference/configuration.md:122-125]()

## Transport-Free Execution: `flue run`

`flue run` provides a local, server-free module execution mode for CLI tasks and testing.

```bash
flue run <path> --message <text> [--name <agent>] [--id <id>] [--data <json>] [--uid <uid> | --new] [--env <path>] [--json]
```

- **Execution Model**: Loads and compiles *only* the target agent module. It never loads `app.ts` or initializes an HTTP server [apps/docs/src/content/docs/cli/run.md:13-18]().
- **Persistence**: Resolves via project `db.ts` if available, or falls back to a project-local cache database at `node_modules/.cache/flue/run.db` [apps/docs/src/content/docs/cli/run.md:17-18]().
- **Output Streaming**: Streams operational logs and tool activity to `stderr`, while final replies or structured JSON envelopes (via `--json`) print to `stdout` [apps/docs/src/content/docs/cli/run.md:33-47]().

Sources: [apps/docs/src/content/docs/cli/run.md:1-54]()

## Code Entity Map

Title: "Code Entity Relationships across Vite Plugin, Runtime Config, and CLI Run"
```mermaid
graph LR
    subgraph "Vite_Plugin [@flue/vite]"
        FLUE_PLUGIN["flue()"]
        WORKER_CONFIG["flueWorkerConfig()"]
        SCAN_AGENTS["scanAgents()"]
    end

    subgraph "Runtime_Config [@flue/runtime/config]"
        DEFINE_CONFIG["defineConfig()"]
        RESOLVE_CONFIG["resolveFlueConfig()"]
    end

    subgraph "CLI_Execution [@flue/cli]"
        FLUE_RUN["flue run <path>"]
        RUN_DB["CacheDB [node_modules/.cache/flue/run.db]"]
    end

    subgraph "Persistence_Layer"
        DB_TS["src/db.ts"]
        SQLITE["sqlite()"]
    end

    FLUE_PLUGIN --> SCAN_AGENTS
    DEFINE_CONFIG --> RESOLVE_CONFIG
    FLUE_RUN --> RUN_DB
    FLUE_RUN --> DB_TS
    WORKER_CONFIG -->|"Generates"| DO_CLASS["Flue<PascalName>Agent"]
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:19-32](), [apps/docs/src/content/docs/cli/run.md:15-18](), [packages/vite/src/agent-scan.ts:49-87]()

---

# Page: @flue/sdk (Client SDK)

# @flue/sdk (Client SDK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/errors.md](apps/docs/src/content/docs/reference/errors.md)
- [apps/docs/src/content/docs/sdk/overview.md](apps/docs/src/content/docs/sdk/overview.md)
- [packages/runtime/src/runtime/conversation-history-window.ts](packages/runtime/src/runtime/conversation-history-window.ts)
- [packages/runtime/src/runtime/conversation-observer.ts](packages/runtime/src/runtime/conversation-observer.ts)
- [packages/runtime/src/runtime/handle-conversation-routes.ts](packages/runtime/src/runtime/handle-conversation-routes.ts)
- [packages/sdk/src/client.ts](packages/sdk/src/client.ts)
- [packages/sdk/src/http.ts](packages/sdk/src/http.ts)
- [packages/sdk/src/index.ts](packages/sdk/src/index.ts)
- [packages/sdk/src/public/follow-policy.ts](packages/sdk/src/public/follow-policy.ts)
- [packages/sdk/src/public/observe.ts](packages/sdk/src/public/observe.ts)
- [packages/sdk/src/public/stream.ts](packages/sdk/src/public/stream.ts)
- [packages/sdk/src/types.ts](packages/sdk/src/types.ts)

</details>



## Purpose and Scope

The `@flue/sdk` package provides the TypeScript client implementation for interacting with a deployed Flue agent conversation. Designed as a conversation-scoped client, an instance addresses exactly one conversation via its fully resolved URL—the path where the agent's router (`createAgentRouter(...)`) is mounted plus a caller-chosen conversation ID [packages/sdk/src/client.ts:47-59](). 

The SDK wraps the underlying Flue HTTP wire protocol, managing `HttpClient` transport requests [packages/sdk/src/http.ts:56-127](), durable-stream consumption via `@durable-streams/client` [packages/sdk/src/public/stream.ts:40-53](), connection follow policies [packages/sdk/src/public/follow-policy.ts:31-57](), and automatic attachment URL rewriting [packages/sdk/src/client.ts:122-148]().

Sources: [packages/sdk/src/client.ts:47-59](), [packages/sdk/src/http.ts:56-127](), [packages/sdk/src/public/stream.ts:40-53](), [packages/sdk/src/public/follow-policy.ts:31-57]()

---

## Client Architecture & Transport (`HttpClient`)

The entry point for initialization is `createFlueClient(options)` which accepts `CreateFlueClientOptions` (wrapping `HttpClientOptions`) [packages/sdk/src/client.ts:48](), [packages/sdk/src/http.ts:5-19](). Each client instantiates an internal `HttpClient` configured with the base conversation URL, custom fetch implementations, and dynamic header/token resolution routines [packages/sdk/src/http.ts:56-72]().

Diagram: Client Initialization and HTTP Transport Execution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserApplication"] -->|InitiateConversation| Client["FlueClient"]
    end

    subgraph "CodeEntitySpace"
        Client -->|calls| CFC["createFlueClient() [packages/sdk/src/client.ts:164]"]
        CFC -->|instantiates| HC["HttpClient [packages/sdk/src/http.ts:56]"]
        HC -->|executes json()| Fetch["fetchImpl() [packages/sdk/src/http.ts:74]"]
        HC -->|resolves headers| RH["resolveHeaders() [packages/sdk/src/http.ts:98]"]
        Client -->|invokes stream| Stream["createFlueEventStream() [packages/sdk/src/public/stream.ts:107]"]
    end

    Fetch -->|HTTP Request| Remote["RemoteAgentRouter"]
    Stream -->|SSE/Long-Poll| Remote
```
Sources: [packages/sdk/src/client.ts:164-172](), [packages/sdk/src/http.ts:56-115](), [packages/sdk/src/public/stream.ts:107-151]()

---

## Core Methods of `FlueClient`

| Method | Return Type | Description |
|:---|:---|:---|
| `send(options)` | `Promise<AgentSendResult>` | Admits a message (`202 Accepted`), returning a `submissionId` and stream offset markers [packages/sdk/src/client.ts:64](). |
| `read(target, options)` | `Promise<AgentReadResult>` | Composes `wait()` and `history()` to await settlement and extract the agent reply [packages/sdk/src/client.ts:75](). |
| `wait(admission, options)` | `Promise<void>` | Awaits the admission's settlement via the update stream, throwing `FlueExecutionError` on failure/abort [packages/sdk/src/client.ts:83](). |
| `abort(options)` | `Promise<AgentAbortResult>` | Sends a termination signal to cancel in-flight or queued work [packages/sdk/src/client.ts:90](). |
| `history(options)` | `Promise<FlueConversationSnapshot>` | Fetches a point-in-time materialized snapshot of the conversation [packages/sdk/src/client.ts:95](). |
| `historyBefore(cursor, options)` | `Promise<FlueConversationHistoryPage>` | Reads an older page of messages prior to a given cursor [packages/sdk/src/client.ts:102-105](). |
| `observe(options)` | `AgentConversationObservation` | Maintains a live, observable state machine combining history catch-up and streaming updates [packages/sdk/src/client.ts:107](). |
| `attachmentUrl(id)` | `string` | Resolves the absolute URL for downloading raw attachment bytes [packages/sdk/src/client.ts:114](). |

Sources: [packages/sdk/src/client.ts:60-115]()

---

## Durable-Stream Consumption & Follow Policy

The SDK consumes server streams using `createFlueEventStream()`, wrapping `@durable-streams/client` to provide an `AsyncIterable` of `ConversationStreamChunk` values [packages/sdk/src/public/stream.ts:4-60]().

### The Resume-from-Applied Invariant
Stream continuity relies on the invariant that a resume offset never advances past content that has not been handed to the consumer. Reconnect-edge loss is prevented because:
- The underlying client's resume offset advances only when control frames or responses are parsed within `ReadableStream` pull callbacks [packages/sdk/src/public/stream.ts:17-21]().
- Disconnections between data and control frames trigger synthetic responses from pre-batch offsets, ensuring redeliveries are deduped by position [packages/sdk/src/public/stream.ts:22-24]().
- Failures inside a connection surface loudly, causing `observe()` to rehydrate from a fresh `history()` snapshot [packages/sdk/src/public/stream.ts:29-32]().

### Follow Policy Parameters
Shared thresholds defined in `packages/sdk/src/public/follow-policy.ts` govern reconnection behavior:
- `AUTH_FAILURE_LIMIT` (`3`): The number of consecutive 401/403 failures retried before surfacing an error [packages/sdk/src/public/follow-policy.ts:31]().
- `STALE_STREAM_TIMEOUT_MS` (`90_000`): The duration an active stream may remain entirely silent before being declared stale and restarted [packages/sdk/src/public/follow-policy.ts:47]().
- `retryBackoffMs(attempt)`: Exponential backoff starting at 1s, capped at 30s [packages/sdk/src/public/follow-policy.ts:55]().

Sources: [packages/sdk/src/public/stream.ts:4-53](), [packages/sdk/src/public/follow-policy.ts:31-57]()

---

## Attachment URL Rewriting

To shield consumers from manual URL construction, the SDK automatically injects fully qualified download links into conversation parts that reference durable file attachments (`id` present, `url` undefined) [packages/sdk/src/client.ts:122-138]().

Diagram: Attachment URL Rewriting Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["FileAttachmentPartRender"] -->|Calls| WA["withAttachmentUrls()"]
    end

    subgraph "CodeEntitySpace"
        WA -->|inspects message parts| Check["part.type === 'file' & part.id !== undefined"]
        Check -->|invokes| HCU["HttpClient.url() [packages/sdk/src/http.ts:85]"]
        HCU -->|appends suffix| Final["'/attachments/' + encodeURIComponent(part.id)"]
    end

    Final -->|Returns| Rewritten["FlueConversationMessage with Resolved URLs"]
```
Sources: [packages/sdk/src/client.ts:122-148](), [packages/sdk/src/http.ts:85-91]()

---

## Data Models and Types

The SDK exports canonical types representing conversation payloads and operational states:

*   **`FlueConversationSnapshot` & `FlueConversationState`**: Hold the complete state of messages, active runs, and settlement tokens at a given point in time [packages/sdk/src/index.ts:20-29]().
*   **`FlueConversationMessage`**: Represents an individual turn containing a role, message parts, and associated submission metadata [packages/sdk/src/index.ts:24]().
*   **`FlueConversationPart`**: Discriminated union of content segments (text, reasoning, tool-call, file) [packages/sdk/src/index.ts:25]().
*   **`PromptUsage`**: Aggregates token counts and costs across inputs, outputs, and cache read/writes [packages/sdk/src/types.ts:2-15]().

Sources: [packages/sdk/src/index.ts:20-29](), [packages/sdk/src/types.ts:2-15]()

---

## Error Classes

The SDK defines and re-exports specific error classes for exceptional runtime states:

1.  **`FlueApiError`**: Thrown when an HTTP request responds with a non-2xx status code. Contains the HTTP `status`, parsed response `body`, and server-minted correlation reference (`ref`) extracted from error envelopes or response headers [packages/sdk/src/http.ts:32-54]().
2.  **`FlueExecutionError`**: Thrown by `wait()` or `read()` when a submission reaches a terminal non-success state (`failed` or `aborted`) [packages/sdk/src/index.ts:52-57]().
3.  **`DurableStreamError`**: Re-exported from `@durable-streams/client`, representing stream initialization or maintenance failures that exceed backoff limits [packages/sdk/src/index.ts:5-10]().

Sources: [packages/sdk/src/http.ts:32-54](), [packages/sdk/src/index.ts:5-10](), [packages/sdk/src/index.ts:52-57]()

---

# Page: @flue/react

# @flue/react

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/guide/react.md](apps/docs/src/content/docs/guide/react.md)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/agent-reducer.ts](packages/react/src/agent-reducer.ts)
- [packages/react/src/agent-session.ts](packages/react/src/agent-session.ts)
- [packages/react/src/index.ts](packages/react/src/index.ts)
- [packages/react/src/use-agent-reload.test.tsx](packages/react/src/use-agent-reload.test.tsx)
- [packages/react/src/use-agent.test.tsx](packages/react/src/use-agent.test.tsx)
- [packages/react/src/use-agent.ts](packages/react/src/use-agent.ts)

</details>



The `@flue/react` package provides React hooks for building interactive user interfaces that communicate with live Flue agent conversations [apps/docs/src/content/docs/guide/react.md:6-7](). It manages complex UI state, such as optimistic message updates, transcript reconstruction from durable events, and live streaming deltas, while leveraging `@flue/sdk` for underlying transport and protocol handling [apps/docs/src/content/docs/guide/react.md:6-7]().

Note that `@flue/react` mirrors the AI SDK v5 UIMessage shape for familiar ergonomics, and all workflow-specific hooks have been removed in favor of agent-based interactions [apps/docs/src/content/docs/guide/react.md:70-72]().

### Data Flow and Transport

The following diagram illustrates how natural language concepts map to code entities across the React application space, the SDK client layer, and the runtime.

**Natural Language Space to Code Entity Space: React & SDK Bridge**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["React Chat UI Component"] -->|"User types message & hits send"| B["useFlueAgent Hook"]
        B -->|"Live transcript & status updates"| A
    end

    subgraph "CodeEntitySpace"
        B -->|"calls"| C["packages/react/src/use-agent.ts:useFlueAgent()"]
        C -->|"manages session via"| D["packages/react/src/agent-session.ts:AgentSession"]
        D -->|"invokes client send & observe"| E["@flue/sdk:FlueClient"]
        E -->|"streams updates via"| F["@flue/sdk:AgentConversationObservation"]
    end
```
Sources: [packages/react/src/use-agent.ts:64-97](), [packages/react/src/agent-session.ts:27-100](), [apps/docs/src/content/docs/guide/react.md:7-15]()

---

### useFlueAgent()

The `useFlueAgent()` function defined in `packages/react/src/use-agent.ts` is the primary hook for observing a single conversation [packages/react/src/use-agent.ts:64-97]().

#### Options (`UseFlueAgentOptions`)
| Option | Type | Description |
| :--- | :--- | :--- |
| `url` | `string` | Conversation URL (agent mount URL + conversation id). Relative URLs resolve against browser origin; during SSR, they leave the hook dormant [packages/react/src/use-agent.ts:26-42](), [packages/react/src/use-agent.ts:70-78]() |
| `client` | `FlueClient` | Pre-configured client for custom auth/headers (`createFlueClient`). Takes precedence over `url`. Must be memoized [packages/react/src/use-agent.ts:35-40](), [packages/react/src/use-agent.ts:69-78]() |
| `live` | `ConversationLiveMode` | Transport mode (defaults to `'sse'`, falls back or specifies `'long-poll'`) [packages/react/src/use-agent.ts:41](), [packages/react/src/use-agent.ts:68]() |

#### Result Object (`UseFlueAgentResult`)
Extends `AgentSnapshot` with action functions [packages/react/src/use-agent.ts:44-53]():
* `messages`: Array of `FlueConversationMessage` representing the transcript.
* `status`: Current `AgentStatus` (`'idle' | 'connecting' | 'submitted' | 'streaming' | 'error'`) [packages/react/src/agent-reducer.ts:8]()
* `historyReady`: Boolean indicating whether durable history has loaded as one coherent snapshot [apps/docs/src/content/docs/guide/react.md:68]()
* `error`: Terminal error from stream observation or client action.
* `failedSends`: Array of `FailedSend` containing optimistic messages whose admission failed [packages/react/src/agent-reducer.ts:11-17]()
* `settlements`: Array of `FlueConversationSettlement` mirroring terminal submission outcomes [packages/react/src/agent-reducer.ts:33-38]()
* `sendMessage(message, options)`: Sends a message optimistically and returns `Promise<AgentSendResult>` [packages/react/src/use-agent.ts:45](), [packages/react/src/agent-session.ts:67-91]()
* `refresh()`: Re-runs history catch-up and resumes live updates for out-of-band conversations [packages/react/src/use-agent.ts:46-52](), [packages/react/src/agent-session.ts:63-65]()

Sources: [packages/react/src/use-agent.ts:26-97](), [packages/react/src/agent-reducer.ts:8-39](), [packages/react/src/agent-session.ts:27-91]()

---

### Internal Agent-Session and Agent-Reducer State Machine

The hook delegates execution state and event handling to `AgentSession` (`packages/react/src/agent-session.ts`) and `reduceAgentEvent` (`packages/react/src/agent-reducer.ts`).

#### State Machine Flow

**Natural Language Space to Code Entity Space: State Machine Reduction**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Input / Stream Update / Admission Error"] -->|"Triggers Event"| B["AgentSession State Machine"]
    end

    subgraph "CodeEntitySpace"
        B -->|"dispatches"| C["packages/react/src/agent-reducer.ts:AgentReducerEvent"]
        C -->|"processed by"| D["packages/react/src/agent-reducer.ts:reduceAgentEvent()"]
        D -->|"calls"| E["packages/react/src/agent-reducer.ts:converge()"]
        E -->|"re-keys messages & builds"| F["packages/react/src/agent-reducer.ts:AgentState & AgentSnapshot"]
        F -->|"publishes via"| G["packages/react/src/agent-session.ts:AgentSession.publish()"]
    end
```
Sources: [packages/react/src/agent-session.ts:121-132](), [packages/react/src/agent-reducer.ts:85-176](), [packages/react/src/agent-reducer.ts:178-332]()

#### Reducer Events & Actions
`reduceAgentEvent()` handles four primary event types [packages/react/src/agent-reducer.ts:85-100]():
1. `local_send_submitted`: Adds an optimistic user message to `pendingSends` and clears prior failed sends [packages/react/src/agent-reducer.ts:103-123]().
2. `local_send_admitted`: Attaches the server-returned `submissionId` to the pending send and records `localMessageIds` mapping [packages/react/src/agent-reducer.ts:124-136]().
3. `local_send_failed`: Moves the failed optimistic send from `pendingSends` into `failedSends` and `failedOptimistic` [packages/react/src/agent-reducer.ts:137-152]().
4. `local_observation`: Receives conversation updates or phase changes (`'loading' | 'connecting' | 'live' | 'absent' | 'error' | 'closed'`) [packages/react/src/agent-reducer.ts:153-175]().

Sources: [packages/react/src/agent-reducer.ts:85-176](), [packages/react/src/agent-session.ts:74-99]()

---

### FlueConversationMessage and Part Rendering

Messages adhere to the SDK's structural types (`FlueConversationMessage` and `FlueConversationPart`), representing multi-part text, reasoning, dynamic tools, and files [apps/docs/src/content/docs/guide/react.md:70]().

#### Identity Reconciliation
To prevent DOM unmounting and focus loss during the transition from an optimistic local send to a canonical server response, `converge()` maps the canonical user message's ID back to the `localId` used by the optimistic echo [packages/react/src/agent-reducer.ts:178-210](). Only user messages adopt this optimistic ID; assistant turns retain their unique server-assigned IDs to prevent key collisions [packages/react/src/agent-reducer.ts:178-210]().

Sources: [packages/react/src/agent-reducer.ts:178-332](), [apps/docs/src/content/docs/guide/react.md:68-72]()

---

### Optimistic Sends & Retry UIs

When `sendMessage()` is invoked:
1. It constructs a local ID (`local:${++this.localId}`) and dispatches `local_send_submitted` [packages/react/src/agent-session.ts:74-81]().
2. It calls `client.send()` with message payload and send options (`idempotencyKey`, `uid`, `signal`, `images`, etc.) [packages/react/src/agent-session.ts:25-32](), [packages/react/src/agent-session.ts:82-90]().
3. Upon 202 admission, it dispatches `local_send_admitted` with the resulting `submissionId` and returns the `AgentSendResult` [packages/react/src/agent-session.ts:91-93]().
4. If admission fails or throws, it catches the error, dispatches `local_send_failed`, and retains the optimistic message in `failedSends` for application retry UI [packages/react/src/agent-reducer.ts:11-17](), [packages/react/src/agent-session.ts:94-98]().

Sources: [packages/react/src/agent-session.ts:74-99](), [packages/react/src/agent-reducer.ts:11-39]()

---

### SSR Behavior

During Server-Side Rendering (SSR):
* `globalThis.location` is checked; relative URLs leave `client` as `undefined` and keep the hook dormant with empty, idle state [packages/react/src/use-agent.ts:70-78]()
* No network connections or observations are established on the server [apps/docs/src/content/docs/guide/react.md:101-103]()
* Hydration triggers connection establishment and history synchronization once committed in the browser [apps/docs/src/content/docs/guide/react.md:101-103]()

Sources: [packages/react/src/use-agent.ts:64-97](), [apps/docs/src/content/docs/guide/react.md:101-103]()

---

### Sources
- [packages/react/src/agent-reducer.ts:1-332]()
- [packages/react/src/agent-session.ts:1-147]()
- [packages/react/src/use-agent.ts:1-97]()
- [packages/react/README.md:1-109]()
- [apps/docs/src/content/docs/guide/react.md:1-116]()
- [packages/react/src/use-agent.test.tsx:1-153]()
- [packages/react/src/use-agent-reload.test.tsx:1-449]()
- [packages/react/src/index.ts:1-16]()

---

# Page: @flue/opentelemetry

# @flue/opentelemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/tooling/opentelemetry.md](apps/docs/src/content/docs/ecosystem/tooling/opentelemetry.md)
- [apps/docs/src/content/docs/guide/cloudflare-target.md](apps/docs/src/content/docs/guide/cloudflare-target.md)
- [apps/docs/src/content/docs/guide/observability.md](apps/docs/src/content/docs/guide/observability.md)
- [examples/braintrust/README.md](examples/braintrust/README.md)
- [examples/sentry/README.md](examples/sentry/README.md)
- [packages/opentelemetry/README.md](packages/opentelemetry/README.md)
- [packages/opentelemetry/src/index.ts](packages/opentelemetry/src/index.ts)
- [packages/runtime/src/cloudflare/tracing/attributes.ts](packages/runtime/src/cloudflare/tracing/attributes.ts)
- [packages/runtime/src/cloudflare/tracing/index.ts](packages/runtime/src/cloudflare/tracing/index.ts)
- [packages/runtime/src/runtime/events.ts](packages/runtime/src/runtime/events.ts)
- [packages/runtime/src/telemetry/content.ts](packages/runtime/src/telemetry/content.ts)
- [packages/runtime/src/telemetry/index.ts](packages/runtime/src/telemetry/index.ts)
- [packages/runtime/src/telemetry/semconv.ts](packages/runtime/src/telemetry/semconv.ts)
- [packages/runtime/src/telemetry/truncate.ts](packages/runtime/src/telemetry/truncate.ts)

</details>



The `@flue/opentelemetry` package provides a bridge between Flue's internal event system and the [OpenTelemetry](https://opentelemetry.io/) (OTel) standard [packages/opentelemetry/README.md:1-3](). It transforms the structured `FlueEvent` stream into a hierarchical trace of spans, projecting runtime observations into the OpenTelemetry GenAI semantic conventions pinned at commit `4c8addb53718b544134be47e256237026fe88875` [packages/opentelemetry/README.md:1-3]().

Sources: [packages/opentelemetry/README.md:1-3](), [apps/docs/src/content/docs/guide/observability.md:7-14]()

## Purpose and Scope

`@flue/opentelemetry` is a semantic instrumentation provider that listens to high-level lifecycle events emitted by `@flue/runtime` and maps them to spans reflecting the logical structure of an agentic workflow [packages/opentelemetry/README.md:9-15](). It supplies `createOpenTelemetryInstrumentation()` along with an execution interceptor for trace context management [packages/opentelemetry/src/index.ts:86-91]().

It **does**:
- Map Flue execution boundaries (agents, tools, tasks, compactions) to spans [packages/opentelemetry/README.md:31-39]().
- Maintain trace continuity and parent-child relationships using Flue correlation IDs [packages/opentelemetry/src/index.ts:124-176]().
- Provide a backend-neutral content policy (`content`) via `@flue/runtime/telemetry` for selective inclusion, redaction, and structural truncation [packages/opentelemetry/src/index.ts:59-82](), [packages/runtime/src/telemetry/content.ts:1-19]().
- Support attaching Flue spans to existing application-owned trace contexts via `resolveRootContext` [packages/opentelemetry/src/index.ts:81]().
- Emit GenAI-specific metrics for duration and token usage [packages/opentelemetry/README.md:67-78]().

Sources: [packages/opentelemetry/README.md:3-4](), [packages/opentelemetry/src/index.ts:76-96](), [apps/docs/src/content/docs/guide/observability.md:89-96]()

## Architecture and Data Flow

The package centers around `createOpenTelemetryInstrumentation()`, which returns an `OpenTelemetryInstrumentation` object containing a `FlueObservationSubscriber` (`observe`) and a `FlueExecutionInterceptor` (`interceptor`) [packages/opentelemetry/src/index.ts:86-91](). This is registered with the Flue runtime via `instrument()` in the application entrypoint (`app.ts`) [packages/opentelemetry/README.md:9-15]().

### Diagram: Event-to-Span Mapping Architecture

This diagram bridges Natural Language Space to Code Entity Space by associating system concepts with code symbols from `@flue/opentelemetry` and `@flue/runtime`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentHarnessAndSession"] --> B["FlueEventStream"]
        B --> C["ModelTurnAndToolCalls"]
    end

    subgraph "CodeEntitySpace"
        D["createOpenTelemetryInstrumentation"] --> E["OpenTelemetryInstrumentation"]
        E --> F["observe"]
        F --> G["startSpan"]
        G --> H["TrackedSpanMap"]
        I["createContentLedger"] --> J["truncateContent"]
    end

    B -- "dispatches" --> F
    F -- "starts/ends" --> G
    G -- "records" --> H
    J -- "enforces budget" --> G
```

Sources: [packages/opentelemetry/src/index.ts:83-112](), [packages/runtime/src/runtime/events.ts:68-85](), [packages/opentelemetry/src/index.ts:91-95]()

### Correlation and Hierarchy

The instrumentation maintains internal `Map` objects to track active spans by their Flue correlation IDs, ensuring child spans nest correctly under parents [packages/opentelemetry/src/index.ts:102-106]().

| Map Name | Key | Parent Source |
| :--- | :--- | :--- |
| `operations` | `operationKey(event)` | `taskId` (if present) or root [packages/opentelemetry/src/index.ts:102](), [packages/opentelemetry/src/index.ts:125-144]() |
| `tasks` | `taskKey(event)` | `operationKey(event)` [packages/opentelemetry/src/index.ts:105](), [packages/opentelemetry/src/index.ts:145-176]() |
| `turns` | `turnKey(event)` | `operationKey(event)` or `compactionKey(event)` [packages/opentelemetry/src/index.ts:103](), [packages/opentelemetry/src/index.ts:200-210]() |
| `tools` | `toolKey(event)` | `turnKey(event)` or `operationKey(event)` [packages/opentelemetry/src/index.ts:104](), [packages/opentelemetry/src/index.ts:230-245]() |
| `compactions` | `compactionKey(event)` | `operationKey(event)` [packages/opentelemetry/src/index.ts:106](), [packages/opentelemetry/src/index.ts:177-198]() |

Sources: [packages/opentelemetry/src/index.ts:91-106](), [packages/opentelemetry/src/index.ts:117-250]()

## Key Functions

### `createOpenTelemetryInstrumentation(options)`

Initializes the instrumentation object with optional configuration parameters [packages/opentelemetry/src/index.ts:93-95]().

*   **`tracer` / `meter` / `logger`**: Optional OTel instances. Defaults to `@flue/opentelemetry` scoped providers retrieved from the global OTel API [packages/opentelemetry/src/index.ts:99-100]().
*   **`content`**: Controls data capture. Enabled by default. Pass `false` to disable, or `{ transform }` for a custom redaction and shaping policy [packages/opentelemetry/src/index.ts:59-71]().
*   **`contentBudgetBytes`**: Per-span content pool in bytes, defaulting to `CONTENT_BUDGET_BYTES` (57,344 bytes) [packages/opentelemetry/src/index.ts:79-80](), [packages/runtime/src/telemetry/content.ts:76](). Must be a safe integer >= 128 bytes [packages/opentelemetry/src/index.ts:96]().
*   **`resolveRootContext`**: A callback to link Flue root spans to an existing OTel context [packages/opentelemetry/src/index.ts:81]().

Sources: [packages/opentelemetry/src/index.ts:59-96](), [packages/opentelemetry/README.md:19-27]()

## Span Mapping Reference

The instrumentation maps specific `FlueEvent` types to OpenTelemetry span lifecycles [packages/opentelemetry/README.md:31-39]():

| Flue Events | Span Name | OTel Kind | Details |
| :--- | :--- | :--- | :--- |
| `operation_start` / `operation` | `invoke_agent <agent>` | `INTERNAL` | Represents an agent or skill invocation [packages/opentelemetry/src/index.ts:125-144](). |
| `turn_request` / `turn` | `chat <requested-model>` | `CLIENT` | Represents a single LLM provider turn [packages/opentelemetry/src/index.ts:200-210](). |
| `tool_start` / `tool` | `execute_tool <name>` | `INTERNAL` | Represents a tool execution sibling [packages/opentelemetry/src/index.ts:230-245](). |
| `task_start` / `task` | `invoke_agent <agent>` | `INTERNAL` | Represents subagent task delegation [packages/opentelemetry/src/index.ts:145-176](). |
| `compaction_start` / `compaction` | `flue.compaction` | `INTERNAL` | Represents context summarization/compaction [packages/opentelemetry/src/index.ts:177-198](). |
| `log` | (N/A) | **Span Event** | Structured logs are attached to active spans [packages/opentelemetry/src/index.ts:255-261](). |

Sources: [packages/opentelemetry/src/index.ts:114-250](), [packages/opentelemetry/README.md:31-39]()

## Content Capture and Truncation via `@flue/runtime/telemetry`

Content capture (prompts, tool results, reasoning, and exception stacks) is handled via the shared backend-neutral `@flue/runtime/telemetry` module [packages/opentelemetry/README.md:44-64]().

### Diagram: Content Processing Pipeline

This diagram bridges Natural Language Space to Code Entity Space for content policy execution and truncation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawAgentPromptOrToolResult"] --> B["ContentPolicyEvaluation"]
        B --> C["SizeEnforcedPayload"]
    end

    subgraph "CodeEntitySpace"
        D["contentAttribute"] --> E["ContentTransform"]
        E --> F["createContentLedger"]
        F --> G["drawContentAttribute"]
        G --> H["truncateContent"]
    end

    A -- "passes to" --> D
    D -- "invokes" --> E
    E -- "allocates via" --> F
    F -- "draws from pool" --> G
    G -- "applies safety net" --> H
```

Sources: [packages/runtime/src/telemetry/content.ts:1-19](), [packages/runtime/src/telemetry/truncate.ts:1-13]()

*   **Pipeline**: Detach → Transform (`transform(content, scope)`) → Serialize → Truncate-at-budget [packages/runtime/src/telemetry/content.ts:1-19]().
*   **Budget**: A shared per-span pool (`CONTENT_BUDGET_BYTES`, default 56 KiB) is enforced using `createContentLedger()` and `drawContentAttribute()` [packages/opentelemetry/src/index.ts:48](), [packages/runtime/src/telemetry/content.ts:14-18]().
*   **Truncation**: Handled by `truncateContent()` from `@flue/runtime/telemetry`, ensuring message arrays preserve their shape (dropping oldest messages behind a `role: "flue"` sentinel) [packages/runtime/src/telemetry/content.ts:25](), [packages/runtime/src/telemetry/truncate.ts:26-31]().
*   **Transform & Scope**: The `ContentTransform` callback receives `GenAIContentScope` containing correlation IDs, `traceId`, and `spanId` [packages/runtime/src/telemetry/content.ts:39-57]().

Sources: [packages/opentelemetry/src/index.ts:41-52](), [packages/runtime/src/telemetry/content.ts:1-58](), [packages/opentelemetry/README.md:44-65]()

## Native Cloudflare Tracing Integration

For Cloudflare Workers deployments, `@flue/runtime/cloudflare/tracing` provides `createCloudflareTracing()` [packages/runtime/src/cloudflare/tracing/index.ts:1-75]().

*   **Split Lifetime**: The execution interceptor opens spans with `startActiveSpan` (requiring async context activation), while the `observe` subscriber closes them upon terminal events [packages/runtime/src/cloudflare/tracing/index.ts:8-14]().
*   **Platform Alignment**: Integrates directly with Workers Traces when `observability.traces.enabled` is active in `wrangler.jsonc`, sharing the identical `@flue/runtime/telemetry` content budget and transform pipeline [packages/runtime/src/cloudflare/tracing/index.ts:1-45]().

Sources: [packages/runtime/src/cloudflare/tracing/index.ts:1-75]()

## Trace Continuity and Recovery

Flue ensures that traces persist across durable boundaries [packages/opentelemetry/README.md:80-82]().

*   **Admission**: Flue validates and persists `traceparent` and optional `tracestate` headers at the point of agent admission [packages/opentelemetry/README.md:82]().
*   **Durable Execution**: When a submission is picked up for execution, the instrumentation activates the extracted admission context [packages/opentelemetry/README.md:82]().
*   **Recovery Limitations**: A restarted execution cannot resume an in-memory span. Recovery events (replaying chunks or repairing tools) do not create new chat or tool spans to avoid double-counting [packages/opentelemetry/README.md:83-85]().

Sources: [packages/opentelemetry/README.md:80-86]()

## Registration and Usage

Instrumentation must be registered once at startup using the `instrument()` function from `@flue/runtime` [packages/opentelemetry/README.md:9-15]().

### Example: Integration in `app.ts`
```ts
import { createOpenTelemetryInstrumentation, truncateContent } from '@flue/opentelemetry';
import { instrument } from '@flue/runtime';

// 1. Create the instrumentation
const instrumentation = createOpenTelemetryInstrumentation({
  content: {
    transform(content, scope) {
      // Redact sensitive data and tighten budget
      return truncateContent(content, { maxBytes: 16384 });
    },
  },
});

// 2. Register with the runtime
instrument(instrumentation);
```

Sources: [packages/opentelemetry/README.md:9-15](), [apps/docs/src/content/docs/guide/observability.md:22-33]()

## Migration and Version Notes

### Breaking Changes (v1 to v2)
*   **API Renaming**: `createOpenTelemetryObserver()` is removed; use `createOpenTelemetryInstrumentation()` [packages/opentelemetry/README.md:91-92]().
*   **Registration**: Registration now uses `instrument()` instead of `observe()` [packages/opentelemetry/README.md:92]().
*   **Option Renaming**: `captureContent` is now simply `content` [packages/opentelemetry/src/index.ts:70]().

### v2.1.0 Updates
*   **Configurable Content Budget**: `contentBudgetBytes` is supported on both `createOpenTelemetryInstrumentation()` and `createCloudflareTracing()` to override the default 56 KiB per-span content pool [packages/opentelemetry/src/index.ts:79-80](), [packages/runtime/src/cloudflare/tracing/index.ts:91-92]().

Sources: [packages/opentelemetry/README.md:90-96](), [packages/opentelemetry/src/index.ts:79-80](), [packages/runtime/src/cloudflare/tracing/index.ts:91-92]()

---

# Page: @flue/postgres & Other Persistence Adapters

# @flue/postgres & Other Persistence Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/libsql/package.json](packages/libsql/package.json)
- [packages/libsql/src/libsql-adapter.ts](packages/libsql/src/libsql-adapter.ts)
- [packages/mongodb/package.json](packages/mongodb/package.json)
- [packages/mysql/package.json](packages/mysql/package.json)
- [packages/mysql/src/mysql-adapter.ts](packages/mysql/src/mysql-adapter.ts)
- [packages/opentelemetry/package.json](packages/opentelemetry/package.json)
- [packages/postgres/package.json](packages/postgres/package.json)
- [packages/postgres/src/postgres-adapter.ts](packages/postgres/src/postgres-adapter.ts)
- [packages/react/package.json](packages/react/package.json)
- [packages/redis/package.json](packages/redis/package.json)
- [packages/redis/src/redis-adapter.ts](packages/redis/src/redis-adapter.ts)
- [packages/runtime/src/adapter.ts](packages/runtime/src/adapter.ts)
- [packages/runtime/src/agent-execution-store.ts](packages/runtime/src/agent-execution-store.ts)
- [packages/runtime/src/sql-agent-execution-store.ts](packages/runtime/src/sql-agent-execution-store.ts)
- [packages/runtime/src/test-utils/define-store-contract-tests.ts](packages/runtime/src/test-utils/define-store-contract-tests.ts)

</details>



Flue persistence adapters provide the durable storage layer for agent conversations, submissions, and binary attachments. While Cloudflare Workers use built-in Durable Object SQLite storage, Node.js deployments use the `PersistenceAdapter` interface to connect to external databases like Postgres, MySQL, MongoDB, and Redis.

## The PersistenceAdapter Interface & Stores

Every adapter implements a standard interface that provides three specialized stores. This interface is defined in `@flue/runtime/adapter` [packages/runtime/src/adapter.ts:32-42]().

| Store | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `AgentSubmissionStore` | Manages the lifecycle of accepted work (`queued`, `running`, `terminalizing`, `settled`, `joining`, `joined`) and durability leases. | [packages/runtime/src/agent-execution-store.ts:61-62](), [packages/runtime/src/agent-execution-store.ts:151-165]() |
| `ConversationStreamStore` | The canonical source of truth for conversation history, stored as an append-only stream of records. | [packages/runtime/src/adapter.ts:124-125]() |
| `AttachmentStore` | Stores immutable binary data (images, files) referenced by the conversation stream. | [packages/runtime/src/adapter.ts:105-109]() |

### Lifecycle Methods
*   `migrate()`: Idempotently creates or updates the database schema [packages/postgres/src/postgres-adapter.ts:101-103]().
*   `connect()`: Returns active `PersistenceStores` instances [packages/postgres/src/postgres-adapter.ts:104-110]().
*   `close()`: Gracefully shuts down driver connections [packages/postgres/src/postgres-adapter.ts:111-116]().

Title: "Persistence Adapter Code Entity Mapping"
```mermaid
graph TD
    PA["PersistenceAdapter"] -->|connect| PS["PersistenceStores"]
    PS --> ASS["AgentSubmissionStore"]
    PS --> CSS["ConversationStreamStore"]
    PS --> ATS["AttachmentStore"]
    PA -->|migrate| MGR["ensureTables(runner: PostgresRunner)"]
    PA -->|close| CLS["runner.close()"]
```
Sources: [packages/runtime/src/adapter.ts:32-42](), [packages/postgres/src/postgres-adapter.ts:98-117](), [packages/runtime/src/agent-execution-store.ts:61-62]()

## Built-in & Ecosystem Adapters

### 1. SQLite (Built-in)
The `sqlite()` adapter from `@flue/runtime/node` is the default for Node.js. It uses the native `node:sqlite` module, supports WAL mode, and handles auto-migrations. It shares its core SQL storage logic with the Cloudflare DO SQLite implementation via `sql-agent-execution-store.ts` [packages/runtime/src/sql-agent-execution-store.ts:1-10]().

### 2. @flue/postgres
The Postgres adapter uses a "bring-your-own-driver" model via the `PostgresRunner` interface (`query`, `transaction`, `close`) [packages/postgres/src/postgres-adapter.ts:58-72](). It supports `node-postgres`, `postgres.js`, and Neon [packages/postgres/src/postgres-adapter.ts:83-97]().

### 3. @flue/libsql & @flue/mysql
*   **libSQL**: Supports Turso (remote/local) and the `@libsql/client` driver through its specific runner interface [packages/libsql/package.json:35-36]().
*   **MySQL**: Implements the same persistence contract for MySQL and MariaDB environments via `mysql2` [packages/mysql/package.json:35-36]().

### 4. @flue/redis & @flue/mongodb
*   **Redis**: Uses Lua scripts to guarantee atomicity for submission claims, generation handling, and lease renewals [packages/redis/package.json:31-34]().
*   **MongoDB**: Provides transaction-safe operations for document collections backing conversation logs and agent submissions via the official Node driver [packages/mongodb/package.json:32-38]().

Sources: [packages/postgres/src/postgres-adapter.ts:58-96](), [packages/runtime/src/sql-agent-execution-store.ts:1-10](), [packages/libsql/package.json:35-36](), [packages/mysql/package.json:35-36](), [packages/redis/package.json:31-34](), [packages/mongodb/package.json:32-38]()

## Data Flow & Attachment Handling

Large binary attachments are not stored directly in the submission payload to prevent database bloat and performance degradation. Instead, they are chunked and hydrated during the persistence lifecycle.

### Attachment Helpers
The `@flue/runtime/adapter` entrypoint provides helpers for managing these payloads:
*   `prepareSubmissionAttachments`: Scans a `DeliveredMessage` and extracts large bytes into `SubmissionChunkRow` objects [packages/runtime/src/adapter.ts:93-93]().
*   `hydratePersistedSubmissionAttachments`: Reassembles the message by fetching chunks from the `SubmissionChunkStore` [packages/runtime/src/adapter.ts:91-91]().
*   `matchesPersistedSubmissionAttachments`: Used for idempotency checks to ensure replayed submissions match original persisted state [packages/runtime/src/adapter.ts:92-92]().

Title: "Submission Persistence Data Flow and Code Entities"
```mermaid
sequenceDiagram
    participant H as "FlueHarness"
    participant AS as "PgSubmissionStore"
    participant CS as "PgAttachmentStore"
    participant DB as "PostgresRunner"

    H->>AS: admitDispatch(input)
    AS->>AS: prepareSubmissionAttachments(input)
    AS->>DB: query(INSERT INTO flue_agent_submissions)
    AS->>CS: putAttachment(attachment_bytes)
    CS->>DB: query(INSERT INTO flue_submission_chunks)
    
    Note over AS,DB: Later, during recovery or turn start
    
    AS->>DB: query(SELECT FROM flue_agent_submissions)
    AS->>CS: getAttachment(submission_id)
    AS->>AS: hydratePersistedSubmissionAttachments(row)
    AS-->>H: AgentSubmission (with full payload)
```
Sources: [packages/runtime/src/adapter.ts:88-95](), [packages/runtime/src/sql-agent-execution-store.ts:113-115](), [packages/postgres/src/postgres-adapter.ts:57-71]()

## Schema Versioning & Migrations

Flue maintains a `flue_meta` table to track the `format_version` (formerly `schema_version`) [packages/postgres/src/postgres-adapter.ts:127-132]().

### Versioning Policy
*   **Reset-only**: Flue does not support incremental SQL migrations between major versions. If the `FLUE_FORMAT_VERSION` in code is newer than the stored value, the runtime throws a `PersistedFormatVersionError` [packages/runtime/src/adapter.ts:83-85]().
*   **Assertion**: The `assertSupportedFlueFormatVersion` function is called during `migrate()` to enforce compatibility [packages/postgres/src/postgres-adapter.ts:145-146]().
*   **Node-only**: On Cloudflare, migrations are managed by Durable Object SQLite storage versioning.

Sources: [packages/postgres/src/postgres-adapter.ts:121-167](), [packages/runtime/src/adapter.ts:79-85]()

## Contract Testing with @flue/runtime/test-utils

To ensure parity across all adapters, Flue provides shared test suites in `@flue/runtime/test-utils` via `defineStoreContractTests`. Adapter packages implement a `StoreContractTestBackend` interface that supplies a fresh store instance per test, verifying dispatch admission, lease claims, recovery, and serialization invariants identically across backends [packages/runtime/src/test-utils/define-store-contract-tests.ts:76-87]().

Sources: [packages/runtime/src/test-utils/define-store-contract-tests.ts:76-116]()

## Implementation Convention (db.ts)

In a Node.js Flue project, the database adapter is configured by convention in `src/db.ts`, which default-exports a configured `PersistenceAdapter` [packages/postgres/src/postgres-adapter.ts:83-97]().

```ts
// src/db.ts
import { postgres, type PostgresQuery } from '@flue/postgres';
import sql from 'postgres';

const db = sql(process.env.DATABASE_URL!);

export default postgres({
  query: (text, params) => db.unsafe(text, params),
  transaction: <T>(fn: (tx: { query: PostgresQuery }) => Promise<T>) =>
    db.begin((tx) => fn({ query: (text, params) => tx.unsafe(text, params) })) as Promise<T>,
  close: () => db.end(),
});
```

Sources: [packages/postgres/src/postgres-adapter.ts:83-97]()

---

# Page: Sandbox System

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md](apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md](apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md](apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/islo.md](apps/docs/src/content/docs/ecosystem/sandboxes/islo.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md](apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/modal.md](apps/docs/src/content/docs/ecosystem/sandboxes/modal.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md](apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md)
- [apps/docs/src/content/docs/guide/sandboxes.md](apps/docs/src/content/docs/guide/sandboxes.md)
- [apps/docs/src/content/docs/guide/subagents.md](apps/docs/src/content/docs/guide/subagents.md)
- [biome.jsonc](biome.jsonc)
- [packages/runtime/src/agent.ts](packages/runtime/src/agent.ts)
- [packages/runtime/src/cloudflare/cf-sandbox.ts](packages/runtime/src/cloudflare/cf-sandbox.ts)
- [packages/runtime/src/context.ts](packages/runtime/src/context.ts)
- [packages/runtime/src/node/local-env.ts](packages/runtime/src/node/local-env.ts)
- [packages/runtime/src/node/local.ts](packages/runtime/src/node/local.ts)
- [packages/runtime/src/result.ts](packages/runtime/src/result.ts)
- [packages/runtime/src/sandbox.ts](packages/runtime/src/sandbox.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



Flue provides a unified sandbox abstraction that allows agents to execute code and manage files across diverse environments—ranging from lightweight in-memory simulations to full-featured remote containers [packages/runtime/src/sandbox.ts:1-3](). This system centers around the `SandboxFactory` interface and the `SessionEnv` (or `Sandbox`) interface, supplying a standardized contract for the agent harness to interact with underlying execution targets [packages/runtime/src/sandbox.ts:10-13]().

For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- [Default & Local Sandboxes](#4.1) — The in-memory sandbox, `local()` factory, `bash()` wrapping, standard tool factories, file mutation locking, and result tools.
- [Cloudflare Shell Sandbox](#4.2) — `cloudflareSandbox()`, Workspace wrapping, R2 hydration, DO SQLite session store, Worker Loader bindings, and cf-sandbox adapters.
- [Container Sandboxes & Connectors](#4.3) — Container sandbox interfaces, cwd scoping, the connector spec, blueprint sandbox connectors (Daytona, E2B, Modal, Vercel, etc.), and durable tools.

Sources: [packages/runtime/src/sandbox.ts:1-13]()

## Core Interfaces: SandboxFactory & SessionEnv

The sandbox subsystem relies on two primary abstractions defined in the runtime package:
1. **`SandboxFactory`**: A factory object responsible for instantiating the environment. It defines creation methods like `createSandbox({ id })` or `createSessionEnv({ id })`, receiving the agent instance identifier so remote providers can scope storage per session [apps/docs/src/content/docs/guide/sandboxes.md:108-111]().
2. **`SessionEnv` (or `Sandbox`)**: The runtime environment interface supplying command execution (`exec`) and filesystem operations (`readFile`, `writeFile`, `stat`, `readdir`, `exists`, `mkdir`, `rm`, `cwd`, `resolvePath`) [packages/runtime/src/sandbox.ts:10-13]().

### Diagram: Sandbox Architecture & Abstraction Layers

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""User Request: Run code safely""]
        AgentGoal[""Agent Intent: Inspect & modify workspace""]
    end

    subgraph "Code Entity Space"
        Hook["useSandbox()"]
        Factory["SandboxFactory"]
        Env["SessionEnv / Sandbox"]
    end

    subgraph "Concrete Implementations"
        Virtual["bash() / just-bash"]
        Local["local() Host FS"]
        Cloudflare["cloudflareSandbox()"]
        Container["SandboxApi (Daytona / E2B)"]
    end

    UserReq -.-> Hook
    AgentGoal -.-> Env
    Hook --> Factory
    Factory -->|createSandbox| Env
    Env --> Virtual
    Env --> Local
    Env --> Cloudflare
    Env --> Container
```
Sources: [packages/runtime/src/sandbox.ts:10-13](), [apps/docs/src/content/docs/guide/sandboxes.md:97-111]()

## Wiring Sandboxes via useSandbox()

Agents declare their execution environment by invoking the `useSandbox()` hook within the agent function body [apps/docs/src/content/docs/guide/sandboxes.md:97-104](). The factory supplied to `useSandbox()` is lazy: constructing the factory wrapper is inexpensive, while the actual environment initialization occurs once via `createSandbox()` during session startup [apps/docs/src/content/docs/guide/sandboxes.md:108-111]().

Sources: [apps/docs/src/content/docs/guide/sandboxes.md:97-111]()

## Sandbox Modes Overview

Flue's sandbox system supports three primary deployment targets and execution tiers:

1. **Default & Local Sandboxes**: Includes the ephemeral in-memory virtual sandbox (`bash()` wrapping `just-bash`) and the host-bound local execution environment (`local()`) for Node.js targets [apps/docs/src/content/docs/guide/sandboxes.md:25-45](). For details, see [Default & Local Sandboxes](#4.1).
2. **Cloudflare Shell Sandbox**: Tailored for Cloudflare Workers via `cloudflareSandbox()` from `@flue/runtime/cloudflare`, integrating `@cloudflare/shell` Workspaces, bucket hydration, and Durable Object storage [packages/runtime/src/cloudflare/cf-sandbox.ts:1-65](). For details, see [Cloudflare Shell Sandbox](#4.2).
3. **Container Sandboxes & Connectors**: Full Linux environments managed through the `SandboxApi` interface and connected via providers like Daytona, E2B, Modal, and others [apps/ecosystem/sandboxes/daytona.md:7-46](). For details, see [Container Sandboxes & Connectors](#4.3).

Sources: [packages/runtime/src/cloudflare/cf-sandbox.ts:1-65](), [apps/docs/src/content/docs/guide/sandboxes.md:25-45](), [apps/ecosystem/sandboxes/daytona.md:7-46]()

## Tooling & File Mutation Safety

Attaching a sandbox automatically equips the agent with standard file and shell tools (`read`, `write`, `edit`, `bash`, `grep`, `glob`) [apps/docs/src/content/docs/guide/sandboxes.md:13-14](). To handle parallel tool executions safely, Flue implements per-file mutation locking via `fileMutationLocks` [packages/runtime/src/agent.ts:136](). This mechanism serializes `write` and `edit` operations targeting the same resolved path, preventing silent data loss and race conditions [packages/runtime/src/agent.ts:118-125]().

### Diagram: Tool Execution & File Mutation Safety

```mermaid
sequenceDiagram
    participant Model as "LLM (Model Space)"
    participant Tool as "AgentTool (Code Entity)"
    participant Lock as "fileMutationLocks"
    participant Sandbox as "SessionEnv"

    Model->>Tool: Execute "write" tool
    Tool->>Lock: withFileMutationLock(env, path)
    Lock-->>Tool: Acquire execution turn
    Tool->>Sandbox: writeFile(path, content)
    Sandbox->>Sandbox: writeFileCreatingParents()
    Sandbox-->>Tool: Success
    Tool->>Lock: Release lock
    Tool-->>Model: Return success result
```
Sources: [packages/runtime/src/agent.ts:118-165](), [packages/runtime/src/sandbox.ts:150-166](), [apps/docs/src/content/docs/guide/sandboxes.md:13-14]()

---

# Page: Default & Local Sandboxes

# Default & Local Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [biome.jsonc](biome.jsonc)
- [packages/runtime/src/agent.ts](packages/runtime/src/agent.ts)
- [packages/runtime/src/cloudflare/cf-sandbox.ts](packages/runtime/src/cloudflare/cf-sandbox.ts)
- [packages/runtime/src/context.ts](packages/runtime/src/context.ts)
- [packages/runtime/src/node/local-env.ts](packages/runtime/src/node/local-env.ts)
- [packages/runtime/src/node/local.ts](packages/runtime/src/node/local.ts)
- [packages/runtime/src/result.ts](packages/runtime/src/result.ts)
- [packages/runtime/src/sandbox.ts](packages/runtime/src/sandbox.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



Default and local sandboxes represent the lightest execution environments in Flue. While container-based options (such as Daytona or Cloudflare Workers sandboxes) require external isolation layers, default and local environments execute directly within the host process or a direct host shell using the `Sandbox` and `SandboxFactory` abstractions [packages/runtime/src/sandbox.ts:1-13](), [packages/runtime/src/node/local-env.ts:1-8]().

> [!IMPORTANT]
> **v2.0 Change**: Magic strings like `'empty'` and `'local'` have been removed. Use the `local()` factory from `@flue/runtime/node` for host access, or omit the `useSandbox()` hook for the default in-memory environment [packages/runtime/src/node/local-env.ts:1-8]().

## Sandbox Mode Comparison

| Mode | Type | Execution Context | Filesystem | Implementation |
| :--- | :--- | :--- | :--- | :--- |
| **Default** | Virtual | In-process | In-memory (transient) | In-memory `Sandbox` driver |
| **`local()`** | Local | Host Shell (`child_process`) | Host Filesystem | `createLocalSandbox` [packages/runtime/src/node/local-env.ts:1-8]() |
| **Cloudflare** | Virtual | Worker Isolates | R2-backed via Durable Objects | `cloudflareSandbox` [packages/runtime/src/cloudflare/cf-sandbox.ts:58-65]() |

Sources: `[packages/runtime/src/node/local-env.ts:1-8]`, `[packages/runtime/src/cloudflare/cf-sandbox.ts:58-65]`, `[packages/runtime/src/sandbox.ts:1-13]()`.

## Core Interfaces & Abstraction Layer

Flue uses structural typing and factory functions to integrate various shell and filesystem drivers into the unified `Sandbox` interface [packages/runtime/src/sandbox.ts:1-15]().

### Data Flow: Interface Adaptation
The following diagram illustrates how driver objects are wrapped into the standardized sandbox environment consumed by the agent runtime.

```mermaid
classDiagram
    class "SandboxFactory" {
        +createSandbox() Promise~Sandbox~
    }
    class "Sandbox" {
        +exec(command: string, options?: any) Promise~ShellResult~
        +readFile(path: string) Promise~string~
        +writeFile(path: string, content: string) Promise~void~
        +resolvePath(path: string) string
    }
    class "local" {
        +createLocalSandbox(options: LocalSandboxOptions) Sandbox
    }
    
    "SandboxFactory" ..> "Sandbox" : "produces"
    "local" ..> "SandboxFactory" : "implements"
```
Sources: `[packages/runtime/src/sandbox.ts:1-15]`, `[packages/runtime/src/node/local.ts:18-22]()`.

## The `local()` Sandbox (Host Access)

The `local()` factory, exported from `@flue/runtime/node`, binds directly to the host machine, making it ideal for repository-aware agents and CI workflows [packages/runtime/src/node/local-env.ts:1-8]().

### Implementation Details
- **Execution Engine**: Commands are spawned via `node:child_process` (`spawn`) [packages/runtime/src/node/local-env.ts:9-11](), [packages/runtime/src/node/local-env.ts:66-74](). The engine probes for `bash` via `resolveShell()` to prevent syntax errors caused by minimal host shells like `dash` [packages/runtime/src/node/local-env.ts:37-48]().
- **Process Group Cleanup**: On abort or timeout, `local()` signals the entire process group (`-child.pid`) using `killTree` to ensure backgrounded tasks or compound commands do not leave orphaned processes [packages/runtime/src/node/local-env.ts:81-94]().
- **Filesystem Guarantee**: `writeFileCreatingParents` coordinates parent directory creation during `writeFile` calls by attempting the write first, and falling back to recursive directory creation only on failure [packages/runtime/src/sandbox.ts:150-166]().

### Environment Management
The `local()` sandbox snapshots host variables at construction time using `DEFAULT_LOCAL_ENV_ALLOWLIST` (e.g., `PATH`, `HOME`, `USER`) [packages/runtime/src/node/local-env.ts:163-178](). Custom overrides supplied via `LocalSandboxOptions.env` layer on top of this allowlist [packages/runtime/src/node/local-env.ts:180-197]().

Sources: `[packages/runtime/src/node/local-env.ts:9-197]`, `[packages/runtime/src/sandbox.ts:150-166]`, `[packages/runtime/src/node/local.ts:18-22]()`.

## Standard Tool Composition & File Mutation Locking

Sandboxes supply the execution environment, while models interact with files and commands through standard tool factories [packages/runtime/src/agent.ts:100-117]().

- **`createReadTool(env)`**: Implements the `read` tool with truncation limits (2000 lines or 50KB) [packages/runtime/src/agent.ts:104-117]().
- **`createWriteTool(env)`**: Implements the `write` tool with automatic parent directory provisioning [packages/runtime/src/agent.ts:180-186]().
- **Additional Utilities**: Includes `createEditTool`, `createBashTool`, `createGrepTool`, and `createGlobTool` [packages/runtime/src/agent.ts:23-27]().

### File Mutation Locking
To prevent race conditions during concurrent tool executions (such as parallel `edit` or `write` calls targeting the same file), Flue coordinates updates via `fileMutationLocks` [packages/runtime/src/agent.ts:136-169]().
- Locks are keyed per `Sandbox` instance and resolved paths via `env.resolvePath` [packages/runtime/src/agent.ts:140-157]().
- Operations are serialized through promise chains inside `withFileMutationLock` to enforce deterministic transaction order [packages/runtime/src/agent.ts:158-169]().

Sources: `[packages/runtime/src/agent.ts:100-186]`, `[packages/runtime/src/agent.ts:136-169]()`.

## Data Flow: Host Execution Bridge

The following diagram illustrates the execution path from an agent tool call down to host process spawning.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["AgentCallReadWrite"]
    end

    subgraph "CodeEntitySpace"
        B["createReadTool"]
        C["withFileMutationLock"]
        D["createLocalSandbox"]
        E["execShell"]
        F["spawn"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: `[packages/runtime/src/agent.ts:100-117]`, `[packages/runtime/src/agent.ts:136-169]`, `[packages/runtime/src/node/local-env.ts:66-74]()`.

## Structured Result Capture

When executing tasks inside a sandbox, Flue uses `createResultTools` to inject `finish` and `give_up` tools into the model context [packages/runtime/src/result.ts:170-176](). This forces agents to return structured outputs validated against Valibot schemas [packages/runtime/src/result.ts:170-180]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLMModelTurnFinished"]
    end

    subgraph "CodeEntitySpace"
        B["createResultTools"]
        C["valibotToJsonSchema"]
        D["ResultOutcome"]
    end

    A --> B
    B --> C
    C --> D
```
Sources: `[packages/runtime/src/result.ts:13-24]`, `[packages/runtime/src/result.ts:170-180]()`.

---

# Page: Cloudflare Shell Sandbox

# Cloudflare Shell Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/sandboxes/cloudflare.mdx](apps/docs/src/content/docs/ecosystem/sandboxes/cloudflare.mdx)
- [examples/cloudflare/README.md](examples/cloudflare/README.md)
- [packages/runtime/src/cloudflare/context.ts](packages/runtime/src/cloudflare/context.ts)
- [packages/runtime/src/cloudflare/extension.ts](packages/runtime/src/cloudflare/extension.ts)
- [packages/runtime/src/cloudflare/index.ts](packages/runtime/src/cloudflare/index.ts)

</details>



The purpose and scope of this page is to detail Flue's Cloudflare Shell Sandbox subsystem, covering `cloudflareSandbox()`, Workspace wrapping, R2 hydration, Durable Object (DO) SQLite session store, Worker Loader bindings, `cf-sandbox` adapters, and the `extend()` extension mechanism [packages/runtime/src/cloudflare/index.ts:1-34](), [packages/runtime/src/cloudflare/extension.ts:77-79](), [examples/cloudflare/README.md:1-21]().

---

## Architecture & Integration

The Cloudflare Shell Sandbox provides a high-performance execution environment optimized for agents deployed on Cloudflare Workers. It implements a persistent, durable filesystem backed by Durable Object SQLite and an isolated execution tool powered by Cloudflare's Worker Loader infrastructure [packages/runtime/src/cloudflare/index.ts:1-9](), [examples/cloudflare/README.md:5-7]().

### Natural Language to Code Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS1["SandboxFactory"]
        NLS2["CloudflareSandboxStub"]
        NLS3["DurableObjectExtension"]
        NLS4["BindingProvider"]
    end

    subgraph "CodeEntitySpace"
        CES1["cloudflareSandbox() \n packages/runtime/src/cloudflare/index.ts:25-25"]
        CES2["CloudflareSandboxStub \n packages/runtime/src/cloudflare/index.ts:24-24"]
        CES3["extend() \n packages/runtime/src/cloudflare/extension.ts:77-79"]
        CES4["getCloudflareContext() \n packages/runtime/src/cloudflare/context.ts:36-45"]
    end

    NLS1 --> CES1
    NLS2 --> CES2
    NLS3 --> CES3
    NLS4 --> CES4
```

**Sources:** [packages/runtime/src/cloudflare/index.ts:24-27](), [packages/runtime/src/cloudflare/extension.ts:77-79](), [packages/runtime/src/cloudflare/context.ts:36-45]()

### Data Flow Diagram

```mermaid
graph TD
    subgraph "CloudflareWorkerIsolate"
        AGENT["Agent Function"]
        HOOK["useSandbox()"]
        CTX["getCloudflareContext()"]
    end

    subgraph "ShellSandboxLayer"
        CFS["cloudflareSandbox()"]
        WS["Workspace"]
    end

    subgraph "CloudflarePlatform"
        LOADER["worker_loaders binding"]
        SQL["Durable Object SQLite"]
        R2[("R2 Bucket")]
    end

    AGENT --> HOOK
    HOOK --> CFS
    CFS -->|wraps| WS
    WS -->|storage| SQL
    
    HYDRATE["hydrateFromBucket()"] -.-> R2
    HYDRATE -.-> WS
```

**Sources:** [packages/runtime/src/cloudflare/index.ts:24-27](), [packages/runtime/src/cloudflare/context.ts:9-17](), [examples/cloudflare/README.md:19-20]()

---

## Core Components

### 1. cloudflareSandbox()
The `cloudflareSandbox` factory wraps sandbox stubs into a Flue-compatible sandbox environment suitable for Cloudflare Workers [packages/runtime/src/cloudflare/index.ts:24-25](). It leverages Cloudflare Worker Loader infrastructure and container adapters to run isolated shell and filesystem commands [examples/cloudflare/README.md:42-47]().

* **Stub Integration:** Wraps `CloudflareSandboxStub` instances for remote tool execution [packages/runtime/src/cloudflare/index.ts:24-25]().
* **Execution Environment:** Integrates with `worker_loaders` bindings to safely execute scripts and shell utilities inside isolated Cloudflare runtimes [examples/cloudflare/README.md:42-47]().

**Sources:** [packages/runtime/src/cloudflare/index.ts:24-25](), [examples/cloudflare/README.md:42-47]()

### 2. Cloudflare Extension System (`extend()`)
The `extend()` API wraps generated agent Durable Object classes with third-party instrumentation or custom base classes [packages/runtime/src/cloudflare/extension.ts:60-79]().

* **Base Customization:** The `base` callback allows subclassing or modifying the generated base `DurableObject` class before Flue initialization [packages/runtime/src/cloudflare/extension.ts:61](), [packages/runtime/src/cloudflare/extension.ts:77-79]().
* **Wrapping:** The `wrap` callback wraps the final constructed class, enabling middleware integration such as error tracking or monitoring wrappers [packages/runtime/src/cloudflare/extension.ts:62-64](), [packages/runtime/src/cloudflare/extension.ts:77-79]().
* **Type Safety:** Uses `GeneratedDurableObjectClass` and `CloudflareAgentLike` to ensure structural compatibility with Cloudflare's Agents SDK and Workers runtime types [packages/runtime/src/cloudflare/extension.ts:13-58]().

**Sources:** [packages/runtime/src/cloudflare/extension.ts:13-94]()

---

## Persistence & Hydration

### R2-Backed Filesystems
For files requiring survival across Durable Object migrations or deletions, Flue supports hydration from external storage buckets [examples/cloudflare/README.md:19-20]().

* **Hydration Sentinel:** Agents can check for sentinel records (such as `/.hydrated`) stored in workspace SQLite storage to avoid redundant hydration runs [examples/cloudflare/README.md:111-114]().
* **Bucket Hydration:** `hydrateFromBucket()` pulls static knowledge bases, skills, or assets from an R2 bucket into the Durable Object workspace [examples/cloudflare/README.md:19-20]().
* **Git Integration:** Workspaces can also be initialized or hydrated directly from git repositories using built-in workspace clients [examples/cloudflare/README.md:20]().

**Sources:** [examples/cloudflare/README.md:19-20](), [examples/cloudflare/README.md:111-114]()

### DO SQLite Session Store
The Cloudflare target relies on the Durable Object's built-in SQLite database for state persistence [packages/runtime/src/cloudflare/context.ts:9-15]().

* **Context Access:** `getCloudflareContext()` uses `AsyncLocalStorage` to keep Cloudflare runtime primitives (including raw `SqlStorage` and environment bindings) scoped to the active request or fiber [packages/runtime/src/cloudflare/context.ts:6-17](), [packages/runtime/src/cloudflare/context.ts:30-45]().
* **Identity Resolution:** `getDurableObjectIdentity()` retrieves metadata including binding names, class names, and instance identifiers for routing incoming calls [packages/runtime/src/cloudflare/context.ts:19-28](), [packages/runtime/src/cloudflare/context.ts:47-53]().

**Sources:** [packages/runtime/src/cloudflare/context.ts:6-53]()

---

## Configuration Summary

| Feature | Requirement | Configuration Source |
| :--- | :--- | :--- |
| **Shell Sandbox** | `worker_loaders` binding | `wrangler.jsonc` [examples/cloudflare/README.md:42-47]() |
| **Hydration** | R2 Bucket & Sentinel | `hydrateFromBucket()` [examples/cloudflare/README.md:19-20](), [examples/cloudflare/README.md:111-114]() |
| **Context & SQLite** | Durable Object SQLite | `getCloudflareContext()` [packages/runtime/src/cloudflare/context.ts:9-15](), [packages/runtime/src/cloudflare/context.ts:36-45]() |
| **Instrumentation** | `extend()` API | Agent module `wrap`/`base` callback [packages/runtime/src/cloudflare/extension.ts:60-79]() |

**Sources:** [packages/runtime/src/cloudflare/context.ts:9-45](), [packages/runtime/src/cloudflare/extension.ts:60-79](), [examples/cloudflare/README.md:19-47](), [examples/cloudflare/README.md:111-114]()

---

# Page: Container Sandboxes & Connectors

# Container Sandboxes & Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md](apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md](apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md](apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md](apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/islo.md](apps/docs/src/content/docs/ecosystem/sandboxes/islo.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md](apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/modal.md](apps/docs/src/content/docs/ecosystem/sandboxes/modal.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md](apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md)
- [apps/docs/src/content/docs/guide/sandboxes.md](apps/docs/src/content/docs/guide/sandboxes.md)
- [apps/docs/src/content/docs/guide/subagents.md](apps/docs/src/content/docs/guide/subagents.md)
- [blueprints/sandbox--boxd.md](blueprints/sandbox--boxd.md)
- [blueprints/sandbox--daytona.md](blueprints/sandbox--daytona.md)
- [blueprints/sandbox--e2b.md](blueprints/sandbox--e2b.md)
- [blueprints/sandbox--exedev.md](blueprints/sandbox--exedev.md)
- [blueprints/sandbox--islo.md](blueprints/sandbox--islo.md)
- [blueprints/sandbox--mirage.md](blueprints/sandbox--mirage.md)
- [blueprints/sandbox--modal.md](blueprints/sandbox--modal.md)
- [blueprints/sandbox--vercel.md](blueprints/sandbox--vercel.md)
- [blueprints/sandbox.md](blueprints/sandbox.md)

</details>



## Purpose and Scope

This page documents Flue's support for full containerized execution environments. While Flue provides lightweight virtual sandboxes (via `bash()` and `just-bash`) for simple tasks, complex agents requiring specific OS dependencies, persistent runtimes, or network isolation use the **Container Sandbox** system. This system is built around the `SandboxFactory` and `SandboxApi` interfaces, allowing agents to interact with real Linux containers through connectors like **Daytona**, **E2B**, **Modal**, **Vercel**, **Mirage**, **boxd**, **exedev**, and **@cloudflare/sandbox**.

**Note on v2.0 Changes:** The `SandboxFactory.createSessionEnv()` method now returns a `Promise<SessionEnv>` [packages/runtime/src/types.ts:106-108](). Cwd scoping is applied exactly once during `createSessionEnv()`, relative to the connector's base directory (e.g., `/home/user`) using `createCwdSessionEnv()` [packages/runtime/src/sandbox.ts:76-99]().

Sources: [packages/runtime/src/types.ts:106-108](), [packages/runtime/src/sandbox.ts:76-99]()

## Sandbox Architecture

Flue abstracts execution environments using a tiered interface system. This allows the same agent code to run against a local process, a remote container, or a virtualized in-memory shell without modification.

### Interface Hierarchy

| Interface | Responsibility | Implementation Examples |
|-----------|----------------|-------------------------|
| `SandboxFactory` | Creates a `SessionEnv` for a specific session. | `local()` [packages/runtime/src/node/local.ts:18-22](), `bash()` [packages/runtime/src/sandbox.ts:105-109](), `e2b()` [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:37-45]() |
| `SessionEnv` | The runtime object held by a `FlueHarness`. | Result of `createBashSessionEnv()` [packages/runtime/src/sandbox.ts:117-159]() or `createCwdSessionEnv()` [packages/runtime/src/sandbox.ts:76-99]() |
| `SandboxApi` | Low-level primitive operations (fs, exec) that remote connectors implement. | `E2BSandboxDriver` [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:27-35](), `VercelSandboxDriver` [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:27-89]() |

### Data Flow: Agent to Container

The following diagram illustrates how a command issued by an agent traverses the harness to reach a containerized environment.

**Diagram: Command Execution Path**

```mermaid
graph TD
    subgraph "Agent_Space"
        Harness["FlueHarness"]
        AgentFunc["AgentFunction"]
    end

    subgraph "SDK_Abstraction"
        Env["SessionEnv"]
        SBApi["SandboxApi_Implementation"]
    end

    subgraph "Infrastructure"
        Connector["Connector_Class (e.g. VercelSandboxDriver)"]
        Container["Linux_Container (Docker/Firecracker/VM)"]
    end

    AgentFunc -->|"useSandbox()"| Harness
    Harness -->|"exec('ls -la')"| Env
    Env -->|"exec()"| SBApi
    SBApi -->|"Provider_SDK_Call"| Connector
    Connector -->|"Process_Execution"| Container
```

Sources: [packages/runtime/src/sandbox.ts:117-159](), [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:27-89](), [packages/runtime/src/node/local-env.ts:61-148]()

**Diagram: Natural Language to Code Entity Space (Sandbox Architecture)**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        SF["SandboxFactory"]
        SE["SessionEnv"]
        SBD["SandboxDriver"]
    end

    subgraph "Natural_Language_Space"
        ConceptFactory["Sandbox Factory Definition"]
        ConceptSession["Active Session Environment"]
        ConceptDriver["Low-Level Driver Bridge"]
    end

    ConceptFactory --- SF
    ConceptSession --- SE
    ConceptDriver --- SBD
```

Sources: [packages/runtime/src/types.ts:106-108](), [packages/runtime/src/sandbox.ts:76-99]()

Sources: [packages/runtime/src/types.ts:106-108](), [packages/runtime/src/sandbox.ts:76-99]()

## The Sandbox Connector Spec

A connector is typically a TypeScript file (often generated from a blueprint) that adapts a third-party SDK into Flue's interfaces.

### Required SandboxDriver Methods
Every connector driver must implement the following operations:
- `readFile(path)` / `readFileBuffer(path)`: Read file contents [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().
- `writeFile(path, content)`: Write strings or `Uint8Array` [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().
- `stat(path)`: Return `FileStat` metadata (`size`, `mtime`, `isFile`, etc.) [packages/runtime/src/types.ts:44-50]().
- `readdir(path)`: List directory contents [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().
- `exists(path)`: Check path existence [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().
- `mkdir(path, options)`: Create directories [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().
- `rm(path, options)`: Remove files/directories [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().
- `exec(command, options)`: Execute shell commands, honoring `cwd`, `env`, and `timeoutMs` [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85]().

### Cancellation Contract
Connectors must handle `timeoutMs`. This is typically implemented by synthesizing an `AbortSignal.timeout()` and merging it with the caller's signal via `AbortSignal.any()` [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:52-58]().

Sources: [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85](), [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:52-58](), [packages/runtime/src/types.ts:44-50]()

Sources: [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:85](), [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:52-58](), [packages/runtime/src/types.ts:44-50]()

## Result Capture & Durable Tools

Flue provides structured result capture and side-effect memoization for tools.

### ResultOutcome Lifecycle
When an agent uses `createResultTools(schema)`, it injects `finish` and `give_up` tools into the session [packages/runtime/src/result.ts:170-172]().
- **pending**: The LLM ended its turn without calling a result tool [packages/runtime/src/result.ts:131-132]().
- **finished**: The LLM called `finish` with arguments matching the schema [packages/runtime/src/result.ts:132-132]().
- **gave_up**: The LLM called `give_up` with a reason [packages/runtime/src/result.ts:132-132]().

### Durable Tools (`durable: true`)
Tools defined with `durable: true` receive a `ToolStep` (often via `ctx.step` or `step.do()`) in their context [packages/runtime/src/tool.ts:122-122]().
- **step.do(name, fn)**: Memoizes the result of `fn()`. During recovery or replay, the result is loaded from the conversation stream instead of re-executing the side effect [packages/runtime/src/tool.ts:173-181]().
- **Constraint**: Step names must be unique within a tool call [packages/runtime/src/tool.ts:152-158](). Values must be JSON-serializable [packages/runtime/src/tool.ts:164-166]().

Sources: [packages/runtime/src/result.ts:125-173](), [packages/runtime/src/tool.ts:19-43](), [packages/runtime/src/tool.ts:173-181]()

Sources: [packages/runtime/src/result.ts:125-173](), [packages/runtime/src/tool.ts:19-43](), [packages/runtime/src/tool.ts:173-181]()

## Available Sandbox Connectors

Flue provides blueprints and integrations for several connectors, added via `flue add sandbox <name>` [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:14-14]().

### 1. Cloudflare Sandbox
Integrates Cloudflare's native container support via `@cloudflare/sandbox`.
- **Implementation**: Adapts the binding into Flue's sandbox interface using helper bindings [blueprints/sandbox--cloudflare.md:90-127]().
- **Target**: Requires `target: 'cloudflare'` in `flue.config.ts` [blueprints/sandbox--cloudflare.md:47-50]().

### 2. E2B
Wraps the `e2b` package (Firecracker microVMs).
- **Implementation**: Uses `sandbox.files` for FS and `sandbox.commands.run()` for exec [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:27-35]().
- **CWD**: Defaults to `/home/user` [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:40-40]().

### 3. Daytona
Adapts an application-owned Daytona sandbox from `@daytona/sdk` [apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md:7-7]().
- **Implementation**: `DaytonaSandboxDriver` implements file operations and `exec` using `executeCommand()` [apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md:27-35]().
- **Liveness**: Includes `raceSandboxDeath` to poll `sandbox.refreshData()` and detect `DEAD_STATES` like `destroyed` or `stopped` [blueprints/sandbox--daytona.md:118-174]().

### 4. Vercel Sandbox
Wraps `@vercel/sandbox`.
- **Implementation**: Maps `timeoutMs` to exit code 124 on timeout [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:79-85]().
- **Auth**: Uses `VERCEL_OIDC_TOKEN` [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:108-108]().

### 5. Mirage
Wraps a Mirage `Workspace` from `@struktoai/mirage-node` or `@struktoai/mirage-browser` [blueprints/sandbox--mirage.md:18-31]().
- **Multi-Runtime**: Supports both Node and Cloudflare targets [blueprints/sandbox--mirage.md:25-31]().
- **Implementation**: Routes filesystem ops through `workspace.fs.*` and recursive `mkdir -p` through shell execution [blueprints/sandbox--mirage.md:109-114]().

### 6. boxd
Wraps a boxd microVM from `@boxd-sh/sdk` [blueprints/sandbox--boxd.md:18-20]().
- **Liveness**: Polls `client.box.get()` while a call is in flight to reject with `SandboxDiedError` if the VM is destroyed [blueprints/sandbox--boxd.md:159-178]().

### 7. Modal, exedev, islo, smolvm & Local Sandboxes
- **Modal**: Wraps Modal sandboxes via `modal` JS SDK, adapting long-running process streams [blueprints/sandbox--modal.md:16-26]().
- **exedev**: Connects to exe.dev VMs over SSH and SFTP [blueprints/sandbox--exedev.md:17-21]().
- **islo & smolvm**: Lightweight specialized container runtimes supported via blueprints.
- **Local Sandbox**: Direct host access for Node.js environments via `local()` [packages/runtime/src/node/local.ts:18-22]().

Sources: [blueprints/sandbox--cloudflare.md:1-127](), [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:21-46](), [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:21-100](), [blueprints/sandbox--daytona.md:118-174](), [blueprints/sandbox--mirage.md:25-114](), [blueprints/sandbox--boxd.md:159-178](), [blueprints/sandbox--modal.md:16-26](), [blueprints/sandbox--exedev.md:17-21]()

Sources: [blueprints/sandbox--cloudflare.md:1-127](), [apps/docs/src/content/docs/ecosystem/sandboxes/e2b.md:21-46](), [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:21-100](), [blueprints/sandbox--daytona.md:118-174](), [blueprints/sandbox--mirage.md:25-114](), [blueprints/sandbox--boxd.md:159-178](), [blueprints/sandbox--modal.md:16-26](), [blueprints/sandbox--exedev.md:17-21]()

## Custom Connectors

To write a custom connector, implement the `SandboxDriver` interface and pass it to `sandboxFromDriver()` [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:91-98]().

```ts
import { sandboxFromDriver } from '@flue/runtime';
import type { SandboxDriver, SandboxFactory, Sandbox, FileStat } from '@flue/runtime';

class MyCustomDriver implements SandboxDriver {
  // ... implement required file and exec methods ...
}

export function myConnector(client: any): SandboxFactory {
  return {
    async createSandbox(): Promise<Sandbox> {
      const driver = new MyCustomDriver(client);
      return sandboxFromDriver(driver, '/home/user');
    }
  };
}
```

**Diagram: Natural Language to Code Entity Space (Custom Connector Mapping)**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        SFromDriver["sandboxFromDriver"]
        SFactoryInterface["SandboxFactory"]
        StepDo["step.do"]
    end

    subgraph "Natural_Language_Space"
        CustomWrap["Custom Driver Wrapper"]
        FactoryConcept["Factory Instantiation"]
        DurableMemo["Durable Step Memoization"]
    end

    CustomWrap --- SFromDriver
    FactoryConcept --- SFactoryInterface
    DurableMemo --- StepDo
```

Sources: [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:91-98](), [packages/runtime/src/tool.ts:173-181]()

Sources: [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md:91-98](), [packages/runtime/src/tool.ts:173-181]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)

</details>



This page provides a practical guide for developers authoring Flue agents. It covers workspace layout, file structures, and the v2.0 execution model. Flue is an agent harness framework where an **Agent = Function + Hooks + Harness**. [apps/docs/src/content/docs/guide/building-agents.md:11-13]()

## Purpose and Scope

This guide focuses on the high-level development workflow for creating agents within a Flue project. Following the v2.0 redesign, Flue utilizes a Vite-centric build system where agents are plain TypeScript functions marked with a `'use agent'` directive. [apps/docs/src/content/docs/guide/building-agents.md:81-85]()

For detailed step-by-step instructions on writing these, see [Writing Agents & Routing](#5.1). To learn about extending agents with specialized logic, see [Skills & Roles](#5.2) and [Tools & MCP](#5.3).

Sources: [apps/docs/src/content/docs/guide/building-agents.md:11-13](), [apps/docs/src/content/docs/guide/building-agents.md:81-85]()

---

## Workspace Layout

Flue projects center around a `vite.config.ts` file using the `flue()` plugin. [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40](). While the layout is flexible, a standard structure facilitates discovery and deployment.

| File/Directory | Role | Target |
| :--- | :--- | :--- |
| `src/app.ts` | **Required.** The route map and HTTP entrypoint. [apps/docs/src/content/docs/guide/routing.md:9-13]() | Both |
| `src/agents/` | Recommended directory for `'use agent'` modules. [apps/docs/src/content/docs/guide/building-agents.md:85-87]() | Both |
| `src/db.ts` | Optional. Configures the `PersistenceAdapter`. [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12]() | Node.js |
| `src/cloudflare.ts` | Optional. Extra exports for Cloudflare (Crons, etc.). [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-9]() | Cloudflare |
| `vite.config.ts` | Configures the `flue()` plugin and build targets. [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40]() | Both |
| `flue.config.ts` | Optional. Global configuration via `defineConfig`. [apps/docs/src/content/docs/guide/models.md:45-49]() | Both |

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-40](), [apps/docs/src/content/docs/guide/routing.md:9-13](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12](), [apps/docs/src/content/docs/guide/models.md:45-49]()

---

## Code Entity Space: The Agent Model

In Flue v2.0, the "Agent" is a capitalized exported function. It re-renders on every turn, allowing hooks to dynamically define the harness. [apps/docs/src/content/docs/guide/building-agents.md:36-47]()

### Agent Function & Routing
The following diagram bridges the intent of building an agent to the specific code entities in the Flue v2.0 architecture.

Title: Agent Execution and Routing Model
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        USER_REQ[""I need a support agent at /api/support""]
    end

    subgraph "Code_Entity_Space"
        subgraph "Agent_Module_[src/agents/support.ts]"
            DIR[""use agent""]
            FUNC["export function Support()"]
            HOOKS["useModel, useTool, useSandbox"]
            STATIC["Support.agentName = 'support'"]
        end

        subgraph "Entrypoint_[src/app.ts]"
            HONO["new Hono()"]
            ROUTER["createAgentRouter(Support)"]
            MOUNT["app.route('/api/support', ...)"]
        end

        subgraph "Runtime_Core"
            DISPATCH["dispatch(Support, { id, message })"]
            INIT["init(Support, { id })"]
            START["start({ agents, db })"]
        end
    end

    USER_REQ --> MOUNT
    MOUNT --> ROUTER
    ROUTER --> FUNC
    DIR -.-> FUNC
    FUNC --> HOOKS
    FUNC -.-> STATIC
    DISPATCH --> FUNC
    INIT --> FUNC
    START --> FUNC
```
Sources: [apps/docs/src/content/docs/guide/building-agents.md:81-109](), [apps/docs/src/content/docs/guide/routing.md:13-23](), [apps/docs/src/content/docs/guide/workflows.md:65-85]()

---

## Core Development Concepts

### The Hook-Based Harness
Agents compose their environment using hooks. These must be called synchronously during the agent function render. [apps/docs/src/content/docs/guide/building-agents.md:49-62]()

*   **`useModel`**: **Required.** Sets the LLM (e.g., `anthropic/claude-sonnet-4-6`). [apps/docs/src/content/docs/guide/models.md:13-21]()
*   **`useSandbox`**: Attaches a filesystem. Use `local()` for Node host access or `cloudflareSandbox()` for Workers. [apps/docs/src/content/docs/guide/building-agents.md:65-72]()
*   **`usePersistentState`**: Manages custom data that survives across turns. [apps/docs/src/content/docs/guide/building-agents.md:61-61]()

### Tools, Skills, and MCP
*   **Tools**: Defined via `defineTool` with Valibot schemas. Use `harness: true` to give the tool access to the agent's own sandbox/model. [apps/docs/src/content/docs/guide/tools.md:13-29]()
*   **Skills**: Reusable expertise in `SKILL.md` format, loaded via `useSkill`. [apps/docs/src/content/docs/guide/skills.md:64-76]()
*   **MCP**: Integration via `useMcpConnection` for external tool servers. [apps/docs/src/content/docs/guide/building-agents.md:58-58]()
*   **Subagents**: Delegation via `useSubagent` and the `task` tool. [apps/docs/src/content/docs/guide/building-agents.md:167-185]()

Title: Capability Composition Space
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        T_REQ[""Call my API and run tests""]
        S_REQ[""Follow this review manual and checklist""]
    end

    subgraph "Code_Entity_Space"
        direction TB
        DTOOL["defineTool()"]
        UTOOL["useTool()"]
        DSKILL["defineSkill()"]
        USKILL["useSkill()"]
        MCP["useMcpConnection()"]
        SUB["useSubagent()"]
    end

    T_REQ --> DTOOL
    DTOOL --> UTOOL
    S_REQ --> DSKILL
    DSKILL --> USKILL
    UTOOL --> MCP
    UTOOL --> SUB
```
Sources: [apps/docs/src/content/docs/guide/building-agents.md:51-62]()

---

## Deployment & Execution

Flue v2.0 supports two primary targets:
1.  **Node.js**: `vite build` produces `dist/server.mjs`. Uses `sqlite()` or `@flue/postgres` for persistence via `db.ts`. [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-132]()
2.  **Cloudflare Workers**: `flue()` + `@cloudflare/vite-plugin`. Generates one Durable Object class per agent (e.g., `FlueTranslatorAgent`). [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-13](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-105]()

For details, see [Provider & Model Configuration](#5.4) and [Durability & Submission Lifecycle](#5.5).

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:126-132](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-13](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:103-105]()

---

## Child Pages

- [Writing Agents & Routing](#5.1) — Step-by-step guide: project layout (`src/app.ts` required, `src/db.ts`, `src/cloudflare.ts`, `vite.config.ts`, `flue.config.ts`), agent module structure, `app.ts` as route map (`createAgentRouter`, `createChannelRouter`, Hono, Fetchable), `dispatch()` for in-process delivery, `init()` handles (`dispatch` → `DispatchReceipt`, `read` → `AgentReply`, `abort`), `start()` for standalone scripts, dispatch-only agents, `DeliveredMessage` wire body, `idempotencyKey`, and agent props (`id`, `uid`, `initialData`).
- [Skills & Roles](#5.2) — How to define and use skills: `SKILL.md` files and frontmatter parsing (`parseSkillMarkdown`), `defineSkill()`, `useSkill()`, lazy loading and progressive disclosure via the `activate_skill` tool, packaged skills virtual root, imported skills, and the `.agents/skills/` directory layout. Also covers role markdown files and model override precedence.
- [Tools & MCP](#5.3) — How to extend agents with custom tools: `defineTool` (`ToolDefinition`, Valibot schemas, `durable: true`, `harness: true`), `useTool()`, tool scoping, builtin tool names, input/output validation, tool deadlines and abort handling. Cover `useMcpConnection()` / `defineMcpConnection()` (streamable-http and SSE transports, `mcp__<server>__<tool>` namespacing, paginated listings, connection cache) and subagents/task delegation.
- [Provider & Model Configuration](#5.4) — How to configure LLM providers: `setProvider()` registering Pi Provider objects, `resolveModel` and dynamic zero-metadata model synthesis, `registerBuiltinProviderModule`, the providers config in `flue()` for tree-shaking, `cloudflareBindingProvider()` for Workers AI. Cover `useModel()` options (model specifier, `CompactionConfig`, `ThinkingLevel`, affinity) and compaction model configuration.
- [Durability & Submission Lifecycle](#5.5) — Flue's durability guarantees: the accepted-work contract, submission states, the admission pipeline (`admitInstanceContact`, `ensureInstanceIdentity`, `materializeSubmissionConversation`, idempotency-key derived submission ids), leases and heartbeats, `reconcileInterruptedSubmission` and recovery, the join protocol for dispatch-while-busy, the settlement outbox two-phase pattern, `DurabilityConfig`, and `enforce_deadline`/force-settlement.
- [Observability & Evals](#5.6) — Guide for observing agent activity: the two event surfaces (runtime event stream via `observe()`/`instrument()` vs conversation stream via SDK `observe()`/`history()`), `FlueEvent` types, `FlueObservation`, `FlueExecutionContext`, model-request-info, `instrument()` interceptors. Cover `@flue/opentelemetry`, Sentry and Braintrust integrations, and Vitest-based eval suites.
- [React UI Integration](#5.7) — Building React frontends with `@flue/react`: `useFlueAgent` for conversation UI, rendering `FlueConversationPart` types, SSR considerations, handling `failedSends` for optimistic UI, and `createFlueClient` for custom auth. Cover the demo/ standalone React chat client and `examples/react-chat` as reference implementations.
- [Scheduling & Background Work](#5.8) — How to run agents on a schedule or in the background: Node.js in-process cron in `app.ts` calling `dispatch()`, Cloudflare Cron Triggers via `src/cloudflare.ts`, one-shot execution with `flue run` in CI, and signal-kind `DeliveredMessages` for machine-initiated turns.

---

# Page: Writing Agents & Routing

# Writing Agents & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/dispatch-queue.ts](packages/runtime/src/runtime/dispatch-queue.ts)
- [packages/runtime/src/runtime/dispatch.ts](packages/runtime/src/runtime/dispatch.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session-identity.ts](packages/runtime/src/session-identity.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)

</details>



This page provides a comprehensive technical guide for authoring autonomous AI agents and configuring explicit application routing in Flue v2.x. In this architecture, agents are plain TypeScript functions marked with the `'use agent'` directive [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:52-64](), and routing is explicitly defined in a central `src/app.ts` file using `createAgentRouter()` and `createChannelRouter()` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86](), [packages/runtime/src/index.ts:98-99]().

---

## Project Layout

A standard Flue project follows a structured layout. While infrastructure files vary depending on your execution target (Node.js vs. Cloudflare Workers), `src/app.ts` and `vite.config.ts` are required for every application [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86]().

| File | Status | Description |
| :--- | :--- | :--- |
| `src/app.ts` | **Required** | The application entry point and explicit route map [packages/runtime/src/runtime/flue-app.ts:79-80](). |
| `vite.config.ts` | **Required** | Vite configuration incorporating the `flue()` plugin [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:28-40](). |
| `flue.config.ts` | Optional | Framework-wide configuration for target detection, agent discovery globs, and persistence [packages/runtime/src/index.ts:178-180](). |
| `src/db.ts` | Optional | Node.js target: Exports a configured `PersistenceAdapter` [packages/runtime/src/internal.ts:15-16](). |
| `src/cloudflare.ts` | Optional | Cloudflare target: Exports for Cron Triggers or bindings [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-9](). |

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:13-83](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/internal.ts:1-20]()

---

## Agent Module Structure & Agent Props

An agent module is an ordinary TypeScript source file where the first statement is the `'use agent'` directive [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:52-64](). The Vite build plugin scans these modules, validates their structure, and derives a durable identity from the exported capitalized function name [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:52-64](), [packages/runtime/src/runtime/registration.ts:105-112]().

### Agent Props
Agent functions accept an argument object containing instance context:
*   `id`: The unique string identifier of the conversation instance [packages/runtime/src/types.ts:86-87]().
*   `uid`: The incarnation unique identifier, acting as an optimistic concurrency token [packages/runtime/src/types.ts:98-107]().
*   `initialData`: Creation seed data passed during instance provisioning, validated against the agent's schema and accessible via `useInitialData()` [packages/runtime/src/types.ts:90-96]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:52-64](), [packages/runtime/src/types.ts:83-108](), [packages/runtime/src/runtime/registration.ts:105-112]()

---

## Routing with `app.ts`

`app.ts` acts as the explicit route map for the application [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:73-86](). It integrates frameworks like Hono with `createAgentRouter()` and `createChannelRouter()` to expose agents and webhooks to HTTP clients [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:75-86](), [packages/runtime/src/index.ts:98-99]().

### The Agent Router & Channel Router
The `createAgentRouter(AgentFunction)` helper builds a standard `Fetchable` route handler managing the streaming wire protocol for an agent [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:75-86](). Similarly, `createChannelRouter()` mounts external ingress channels under `/channels/<name>/webhook` [packages/runtime/src/index.ts:98-99]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:75-86](), [packages/runtime/src/index.ts:98-99](), [packages/runtime/src/runtime/handle-agent.ts:86-129]()

---

## Programmatic Execution: `dispatch()` & `init()` Handles

For in-process delivery, background workers, or standalone scripts, Flue provides programmatic control via `dispatch()` and `init()` [apps/docs/src/content/docs/guide/workflows.md:63-81]().

### `dispatch()`
Used for asynchronous, fire-and-forget delivery [packages/runtime/src/runtime/flue-app.ts:71-74](). It admits a message to the durable queue and resolves immediately with a `DispatchReceipt` containing the `submissionId`, `acceptedAt` timestamp, and instance `uid` [packages/runtime/src/types.ts:136-157](), [packages/runtime/src/runtime/flue-app.ts:71-74]().

### `init()` Handles
The `init(Agent, { id })` function returns an `AgentInstanceHandle` providing structured control over a conversation session [packages/runtime/src/index.ts:17-23]().
*   `dispatch(message)`: Submits input to the agent and yields a `DispatchReceipt` [packages/runtime/src/index.ts:16]().
*   `read(receipt)`: Awaits settlement of a specific submission and resolves with an `AgentReply` [packages/runtime/src/index.ts:18-19]().
*   `abort()`: Terminates active and queued work for the instance [packages/runtime/src/runtime/flue-app.ts:29-33]().

Sources: [apps/docs/src/content/docs/guide/workflows.md:65-85](), [packages/runtime/src/index.ts:16-23](), [packages/runtime/src/types.ts:136-157](), [packages/runtime/src/runtime/flue-app.ts:71-93]()

---

## DeliveredMessage Wire Body & `idempotencyKey`

The `DeliveredMessage` union type represents the unified input structure for both `dispatch()` and direct HTTP prompt submissions [packages/runtime/src/types.ts:45-75]().

| Kind | Purpose | Structure |
| :--- | :--- | :--- |
| `user` | Direct human-to-agent chat surface | `{ kind: 'user', body: string, attachments?: DeliveredAttachment[] }` [packages/runtime/src/types.ts:67]() |
| `signal` | Multi-user channel events or system signals | `{ kind: 'signal', type: string, body: string, attributes?: Record<string, string>, tagName?: string }` [packages/runtime/src/types.ts:68-75]() |

### Idempotency Key Deduplication
Callers may supply an optional `idempotencyKey` (up to 256 characters) on submission requests [packages/runtime/src/types.ts:120](), [packages/runtime/src/runtime/schemas.ts:92-113](). Providing a stable redelivery key ensures retried dispatches converge on the original submission rather than triggering duplicate turns [packages/runtime/src/types.ts:120](). Replays return the original receipt with `deduplicated: true` [packages/runtime/src/types.ts:120](), [packages/runtime/src/types.ts:154-156]().

Sources: [packages/runtime/src/types.ts:43-121](), [packages/runtime/src/runtime/schemas.ts:62-113]()

---

## Standalone Scripts & `start()`

To execute Flue agents in local CLI scripts, background jobs, or testing environments without running an HTTP server, use the `start()` harness initializer from `@flue/runtime/node` [apps/docs/src/content/docs/guide/workflows.md:65-81](), [packages/runtime/src/internal.ts:54-58]().

Sources: [apps/docs/src/content/docs/guide/workflows.md:67-83](), [packages/runtime/src/index.ts:22-23](), [packages/runtime/src/internal.ts:54-58]()

---

## Architecture & Data Flow Diagrams

### Diagram: Natural Language Space to Code Entity Space (Identity Derivation)

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Dir["'use agent' directive"]
        Func["function Assistant()"]
        Static["Assistant.agentName = 'GlobalAssistant'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Scan["scanAgents()"]
        Register["registerFlueAgents()"]
        Identity["AgentIdentity: 'Assistant' or 'GlobalAssistant'"]
        Binding["getRegisteredAgentIdentity()"]
    end

    Dir --> Scan
    Func --> Scan
    Static --> Scan
    Scan --> Register
    Register --> Identity
    Identity --> Binding
    Binding --> DO["FlueAssistantAgent"]
```

Sources: [packages/runtime/src/runtime/registration.ts:105-112](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:52-64](), [packages/runtime/src/runtime/flue-app.ts:137-142]()

### Diagram: Natural Language Space to Code Entity Space (Ingress & Dispatch Pipeline)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HTTP["HTTP POST /agents/:name/:id"]
        DISPATCH["dispatch(agent, request)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HandleAgent["handleAgentRequest()"]
        Admit["admitAttachedSubmission()"]
        Receipt["DispatchReceipt"]
        Queue["DispatchQueue"]
    end

    HTTP --> HandleAgent
    HandleAgent --> Admit
    DISPATCH --> Admit
    Admit --> Queue
    Queue --> Receipt
    Receipt --> Read["init().read(receipt)"]
```

Sources: [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/agent-client.ts:22-23](), [packages/runtime/src/runtime/handle-agent.ts:86-129]()

---

# Page: Skills & Roles

# Skills & Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/guide/mcp.md](apps/docs/src/content/docs/guide/mcp.md)
- [apps/docs/src/content/docs/guide/skills.md](apps/docs/src/content/docs/guide/skills.md)
- [apps/docs/src/content/docs/guide/tools.md](apps/docs/src/content/docs/guide/tools.md)
- [apps/docs/src/content/docs/reference/agent-api.md](apps/docs/src/content/docs/reference/agent-api.md)
- [examples/imported-skill/README.md](examples/imported-skill/README.md)
- [examples/imported-skill/tsconfig.json](examples/imported-skill/tsconfig.json)
- [packages/runtime/src/abort.ts](packages/runtime/src/abort.ts)
- [packages/runtime/src/hooks/use-tool.ts](packages/runtime/src/hooks/use-tool.ts)
- [packages/runtime/src/mcp-types.ts](packages/runtime/src/mcp-types.ts)
- [packages/runtime/src/mcp.ts](packages/runtime/src/mcp.ts)
- [packages/runtime/src/skill-frontmatter.ts](packages/runtime/src/skill-frontmatter.ts)
- [packages/runtime/src/tool-entrypoint.ts](packages/runtime/src/tool-entrypoint.ts)
- [packages/runtime/src/tool-types.ts](packages/runtime/src/tool-types.ts)
- [packages/runtime/src/tool.ts](packages/runtime/src/tool.ts)

</details>



## Purpose and Scope

This document explains how to define and utilize **Skills** and **Roles** within the Flue framework. These abstractions allow developers to encapsulate complex instructions and model configurations outside of the core agent logic.

-   **Skills** package reusable expertise (instructions and supporting files) that an agent loads only when needed [apps/docs/src/content/docs/guide/skills.md:7-10]().
-   **Roles** define persona-level instructions and resolution precedence for model overrides [apps/docs/src/content/docs/guide/skills.md:3-4]().

In Flue v2, skills are managed via the `useSkill()` hook, supporting **progressive disclosure** to keep system prompts lean [apps/docs/src/content/docs/guide/skills.md:21-22]().

Sources: [apps/docs/src/content/docs/guide/skills.md:3-10](), [apps/docs/src/content/docs/guide/skills.md:21-22]()

---

## Skills

Skills follow the open [Agent Skills](https://agentskills.io) format [apps/docs/src/content/docs/guide/skills.md:9](). They are "progressively disclosed": only the `name` and `description` are initially present in the system prompt; the full instructions are loaded only when the model calls the activation tool [apps/docs/src/content/docs/guide/skills.md:21-22]().

### Skill File Format and Frontmatter Parsing
A skill is a directory containing a `SKILL.md` file. The frontmatter holds the metadata, and the body contains the procedure [apps/docs/src/content/docs/guide/skills.md:23-26](). Flue validates the frontmatter against the Agent Skills specification via `parseSkillMarkdown` in `packages/runtime/src/skill-frontmatter.ts` [packages/runtime/src/skill-frontmatter.ts:23-78]().

```markdown
---
name: refunds
description: Process a customer refund request. Use when a customer asks for a refund.
---
1. Confirm order ID.
2. Read POLICY.md for eligibility.
```
[apps/docs/src/content/docs/guide/skills.md:33-45]()

The `parseSkillMarkdown` function uses `FAILSAFE_SCHEMA` to load YAML frontmatter as strings, ensuring unquoted scalars do not become typed types that fail validation [packages/runtime/src/skill-frontmatter.ts:36-46](). It validates that `name` and `description` are non-empty, checks character length limits, and enforces that `name` matches the containing directory name via `validateSkillName()` [packages/runtime/src/skill-frontmatter.ts:54-61](), [packages/runtime/src/skill-frontmatter.ts:80-99]().

### Defining and Loading Skills
Flue provides primary ways to define and load skills:

1.  **`SKILL.md` Imports**: Import a `SKILL.md` file directly. At build time, Flue recognizes the import, validates the frontmatter, and packages the directory [apps/docs/src/content/docs/guide/skills.md:64-66]().
2.  **`defineSkill()`**: Declare a skill programmatically in TypeScript using `defineSkill` [apps/docs/src/content/docs/guide/skills.md:98-103]().
3.  **Packaged Skills & Virtual Root**: Packaged skills and virtual roots (such as `/.flue/packaged-skills/`) overlay framework-provided or imported third-party skills into the environment [apps/docs/src/content/docs/guide/skills.md:80-88]().

```ts
import { defineSkill, useSkill } from '@flue/runtime';
import refunds from '../skills/refunds/SKILL.md';

export function SupportAgent() {
  // 1. Using an imported skill
  useSkill(refunds);

  // 2. Using an inline definition
  const escalation = defineSkill({
    name: 'escalation',
    description: 'Escalate to a human.',
    instructions: 'Summarize and hand off.',
  });
  useSkill(escalation);
}
```
[apps/docs/src/content/docs/guide/skills.md:68-77](), [apps/docs/src/content/docs/guide/skills.md:102-112]()

### The `useSkill()` Hook & Lazy Loading
The `useSkill()` hook registers the skill within the agent's render cycle [apps/docs/src/content/docs/guide/skills.md:64-66]().
- **Lazy Loading**: The skill body is read at activation time rather than during initial prompt rendering [apps/docs/src/content/docs/guide/skills.md:13-17]().
- **Supporting Files**: Supporting files within the skill directory (e.g., `POLICY.md`) remain unloaded until explicitly accessed by the model [apps/docs/src/content/docs/guide/skills.md:19-21]().

Sources: [apps/docs/src/content/docs/guide/skills.md:13-89](), [packages/runtime/src/skill-frontmatter.ts:23-99]()

---

## Roles

Roles define persona-level instructions and specific model configurations for an agent, stored in markdown files within a designated roles directory.

### Role Resolution Precedence
When determining instructions or model settings, Flue follows a precedence chain (highest priority wins):
1. **Model Overrides**: Explicit `useModel()` options called inside the agent function [apps/docs/src/content/docs/guide/skills.md:3-4]().
2. **Role Model Overrides**: Specific models or `thinkingLevel` parameters defined in a role's frontmatter.
3. **Global Defaults**: Default configurations established in configuration files.

### Model Reasoning & Compaction
Roles can specify reasoning levels and compaction configurations to control how the LLM handles role-specific instructions.

Sources: [apps/docs/src/content/docs/guide/skills.md:3-4]()

---

## Implementation Architecture

### Diagram: Skill & Role Discovery
This diagram bridges the Natural Language Space (Filesystem) definitions to the Code Entity Space runtime.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SKILL_FILE["src/skills/refunds/SKILL.md"]
        ROLE_FILE["roles/auditor.md"]
        SUPP_FILE["src/skills/refunds/POLICY.md"]
    end

    subgraph "CodeEntitySpace"
        HOOK_USE["useSkill()"]
        DEF_SKILL["defineSkill()"]
        PARSE_FN["parseSkillMarkdown()"]
        TOOL_ACT["activate_skill"]
    end

    SKILL_FILE -->|"ImportedAsSkillReference"| HOOK_USE
    ROLE_FILE -->|"ResolutionChain"| HOOK_USE
    HOOK_USE --> PARSE_FN
    PARSE_FN -->|"ProgressiveDisclosure"| TOOL_ACT
    SUPP_FILE -.->|"LazyRead"| READ_TOOL["read_skill_resource"]
```
Sources: [apps/docs/src/content/docs/guide/skills.md:23-31](), [apps/docs/src/content/docs/guide/skills.md:63-76](), [packages/runtime/src/skill-frontmatter.ts:23-28]()

### Diagram: Skill Activation Data Flow
This diagram illustrates how skill invocation and supporting resource reads occur between the model and runtime harness.

```mermaid
sequenceDiagram
    participant M as LLM (Model)
    participant H as FlueHarness
    participant R as SkillResource (Lazy)

    Note over M, H: System Prompt contains only Skill Name + Description
    M->>H: call activate_skill(name: "refunds")
    H->>R: Load SKILL.md body
    R-->>H: Instructions Markdown
    H-->>M: Return full instructions to Model Context
    Note over M, H: Model now has the full procedure
    M->>H: call read_skill_resource(path: "POLICY.md")
    H-->>M: Return policy content
```
Sources: [apps/docs/src/content/docs/guide/skills.md:13-22](), [apps/docs/src/content/docs/guide/tools.md:94](), [packages/runtime/src/skill-frontmatter.ts:70-73]()

---

## Reference Tables

### Skill Frontmatter Validation
Flue validates `SKILL.md` files using `parseSkillMarkdown` (`packages/runtime/src/skill-frontmatter.ts`) to ensure strict compliance with the Agent Skills specification [packages/runtime/src/skill-frontmatter.ts:23-78]().

| Field | Requirement | Validation Rule |
| :--- | :--- | :--- |
| `name` | Required | Lowercase ASCII, numbers, hyphens. Must match directory name [packages/runtime/src/skill-frontmatter.ts:80-99](). |
| `description` | Required | Max 1024 characters. Stated trigger ("Use when...") [packages/runtime/src/skill-frontmatter.ts:56-61](). |
| `allowed-tools` | Optional | List of tools the skill is permitted to use [packages/runtime/src/skill-frontmatter.ts:138-147](). |
| `metadata` | Optional | Key-value mapping for host-specific data [packages/runtime/src/skill-frontmatter.ts:117-136](). |

### Directory Layout: `.agents/skills/`
The standard directory layout for skills within a Flue project workspace.

| Path | Purpose |
| :--- | :--- |
| `src/skills/<name>/SKILL.md` | Primary skill definition (Frontmatter + Body) [apps/docs/src/content/docs/guide/skills.md:28-31](). |
| `src/skills/<name>/<file>.md` | Supporting resource files (Checklists, Policies) [apps/docs/src/content/docs/guide/skills.md:19-20](). |
| `/.flue/packaged-skills/` | Virtual root for framework-provided skills [apps/docs/src/content/docs/guide/skills.md:5.2](). |

Sources: [apps/docs/src/content/docs/guide/skills.md:23-31](), [packages/runtime/src/skill-frontmatter.ts:23-99]()

---

# Page: Tools & MCP

# Tools & MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md](apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md](apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md](apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/islo.md](apps/docs/src/content/docs/ecosystem/sandboxes/islo.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md](apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/modal.md](apps/docs/src/content/docs/ecosystem/sandboxes/modal.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md](apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md)
- [apps/docs/src/content/docs/guide/mcp.md](apps/docs/src/content/docs/guide/mcp.md)
- [apps/docs/src/content/docs/guide/sandboxes.md](apps/docs/src/content/docs/guide/sandboxes.md)
- [apps/docs/src/content/docs/guide/skills.md](apps/docs/src/content/docs/guide/skills.md)
- [apps/docs/src/content/docs/guide/subagents.md](apps/docs/src/content/docs/guide/subagents.md)
- [apps/docs/src/content/docs/guide/tools.md](apps/docs/src/content/docs/guide/tools.md)
- [apps/docs/src/content/docs/reference/agent-api.md](apps/docs/src/content/docs/reference/agent-api.md)
- [packages/runtime/src/abort.ts](packages/runtime/src/abort.ts)
- [packages/runtime/src/hooks/use-tool.ts](packages/runtime/src/hooks/use-tool.ts)
- [packages/runtime/src/mcp-types.ts](packages/runtime/src/mcp-types.ts)
- [packages/runtime/src/mcp.ts](packages/runtime/src/mcp.ts)
- [packages/runtime/src/skill-frontmatter.ts](packages/runtime/src/skill-frontmatter.ts)
- [packages/runtime/src/tool-entrypoint.ts](packages/runtime/src/tool-entrypoint.ts)
- [packages/runtime/src/tool-types.ts](packages/runtime/src/tool-types.ts)
- [packages/runtime/src/tool.ts](packages/runtime/src/tool.ts)

</details>



This page defines how to extend Flue agents with custom tools using `defineTool()` and `useTool()`, configure input/output validation via Valibot schemas, manage tool deadlines and abort handling, implement durable tools with `step.do()`, connect to external MCP servers using `useMcpConnection()` / `defineMcpConnection()`, and orchestrate subagents via `useSubagent()`.

---

## Custom Tools & Validation

Agents are extended with custom tools via the `useTool()` hook [packages/runtime/src/hooks/use-tool.ts:23-69](). A tool bundles a model-facing name, description, optional Valibot input/output schemas, and an asynchronous execution function [packages/runtime/src/tool.ts:21-42]().

### Tool Definition & Runtime Contract

Tools are defined using `defineTool()` from `@flue/runtime`, which validates the definition structure and returns a frozen object [packages/runtime/src/tool.ts:21-57]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Model-facing identifier for the tool [packages/runtime/src/tool.ts:27]() |
| `description` | `string` | Instructions and context for the model on when to use the tool [packages/runtime/src/tool.ts:28]() |
| `input` | `ToolInputSchema` | Valibot top-level object schema validating model arguments [packages/runtime/src/tool.ts:29](), [packages/runtime/src/tool.ts:103-105]() |
| `output` | `ToolOutputSchema` | Valibot schema validating the tool's return value [packages/runtime/src/tool.ts:30]() |
| `harness` | `boolean` | If `true`, passes `harness` into `ToolContext` [packages/runtime/src/tool-types.ts:64]() |
| `durable` | `boolean` | If `true`, passes `step` into `ToolContext` for memoized side effects [packages/runtime/src/tool-types.ts:65]() |
%| `timeoutMs` | `number` | Optional execution time bound in milliseconds [packages/runtime/src/tool-types.ts:142]() |
| `run` | `Function` | Execution callback receiving `ToolContext` [packages/runtime/src/tool.ts:41]() |

During execution, `parseToolInput()` validates incoming model arguments against the Valibot schema [packages/runtime/src/tool.ts:159-184](). If validation fails, a `ToolInputValidationError` is thrown, returning an error result to the model rather than crashing the agent session [packages/runtime/src/tool.ts:176-179]().

Title: Tool Execution & Validation Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MODEL_CALL["LLM Tool Call Request"]
        TOOL_RESULT["Tool Result / Error Output"]
    end

    subgraph "Code_Entity_Space"
        PARSE["parseToolInput() (packages/runtime/src/tool.ts)"]
        VALIBOT["Valibot Input Schema Validation (packages/runtime/src/schema.ts)"]
        RUN_FN["ToolDefinition['run'] (packages/runtime/src/tool-types.ts)"]
        TIMEOUT["raceToolWithDeadline() (packages/runtime/src/abort.ts)"]
    end

    MODEL_CALL --> PARSE
    PARSE --> VALIBOT
    VALIBOT -- "Valid" --> TIMEOUT
    VALIBOT -- "Invalid" --> TOOL_RESULT
    TIMEOUT --> RUN_FN
    RUN_FN --> TOOL_RESULT
```

Sources: [packages/runtime/src/tool.ts:21-184](), [packages/runtime/src/tool-types.ts:30-66](), [apps/docs/src/content/docs/guide/tools.md:13-78]()

---

## Tool Deadlines & Abort Handling

Tools can specify an optional `timeoutMs` property to bound their execution duration [packages/runtime/src/tool-types.ts:142](). The runtime races tool execution via `raceToolWithDeadline()`, composing any outer `AbortSignal` with an internal timeout signal [packages/runtime/src/abort.ts:34-42](), [packages/runtime/src/abort.ts:78-107]().

- **Timeout Settlement**: When a tool exceeds its `timeoutMs`, `raceToolWithDeadline()` rejects with a `ToolTimeoutError` [packages/runtime/src/abort.ts:54-64](), [packages/runtime/src/abort.ts:102]().
- **Conversation Recovery**: The runtime catches `ToolTimeoutError`, translates it into a tool error outcome visible to the model, and allows the agent turn to continue rather than failing the entire submission [packages/runtime/src/tool.ts:159-184]().
- **Signal Propagation**: `ToolContext` provides an `AbortSignal` (`signal`) that should be passed to underlying async operations (such as `fetch` or database queries) so that cancelled or timed-out calls abort promptly [packages/runtime/src/tool-types.ts:53](), [packages/runtime/src/tool.ts:166]().

Sources: [packages/runtime/src/abort.ts:34-107](), [packages/runtime/src/tool.ts:159-184]()

---

## Durable Tools & `step.do()`

When a tool is declared with `durable: true`, its `ToolContext` receives a `step` object implementing the `ToolStep` interface [packages/runtime/src/tool-types.ts:14-28]().

```ts
export interface ToolStep {
    do<T>(name: string, fn: () => T | Promise<T>): Promise<T>;
}
```[packages/runtime/src/tool-types.ts:14-28]()

- **Memoization**: Each completed step is recorded in the conversation stream [packages/runtime/src/tool-types.ts:9-13](). If an agent session is interrupted or re-executed, completed steps return their recorded values without re-invoking `fn` [packages/runtime/src/tool-types.ts:16-18]().
- **Idempotency & Naming**: Step names must be derived deterministically per tool call (e.g., `upsert:${id}`) [packages/runtime/src/tool-types.ts:21-22](). Reusing a step name within a single tool call throws an error [packages/runtime/src/tool-types.ts:22]().

Sources: [packages/runtime/src/tool-types.ts:8-28](), [packages/runtime/src/tool.ts:172-174]()

---

## Model Context Protocol (MCP) Integration

Flue supports dynamic tool discovery and execution via the Model Context Protocol (MCP) using `useMcpConnection()` and `defineMcpConnection()` [packages/runtime/src/mcp.ts:96-123]().

### Transports & Authentication
- **Transports**: Supports both `'streamable-http'` and `'sse'` client transports [packages/runtime/src/mcp.ts:101-107]().
- **Authentication**: Credentials can be provided as static strings or dynamic resolver functions via the `auth` option, integrating with MCP's `AuthProvider` implementation to handle token retrieval and 401 retries [packages/runtime/src/mcp.ts:106](), [packages/runtime/src/mcp.ts:170-176]().

### Tool Discovery & Namespacing
Discovered tools are automatically adapted into Flue `ToolDefinition` objects [packages/runtime/src/mcp.ts:92](). 
- **Namespacing**: Adapted tool names follow the pattern `mcp__<server>__<tool>` with unsafe characters replaced by underscores [packages/runtime/src/mcp.ts:92-94]().
- **Paginated Listings**: The discovery loop iterates through `nextCursor` tokens until all tool pages are retrieved, preventing pagination truncation [packages/runtime/src/mcp.ts:136-146]().
- **Connection Caching**: `createMcpConnectionCache()` manages a per-instance connection cache that reuses live connections across submissions, ensuring transient connection failures evict immediately without bricking the agent instance [packages/runtime/src/mcp.ts:47-83]().

Title: MCP Connection & Tool Adaptation Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AGENT_HOOK["Agent Hook useMcpConnection()"]
        ADAPTED_TOOLS["Adapted Tool Definitions (mcp__server__tool)"]
    end

    subgraph "Code_Entity_Space"
        CACHE["createMcpConnectionCache() (packages/runtime/src/mcp.ts)"]
        CONN["createMcpConnection() (packages/runtime/src/mcp.ts)"]
        CLIENT["Client (@modelcontextprotocol/client)"]
        LIST["client.listTools() (packages/runtime/src/mcp.ts)"]
    end

    AGENT_HOOK --> CACHE
    CACHE --> CONN
    CONN --> CLIENT
    CLIENT --> LIST
    LIST --> ADAPTED_TOOLS
```

Sources: [packages/runtime/src/mcp.ts:1-176](), [apps/docs/src/content/docs/guide/mcp.md]()

---

## Subagents & Task Delegation

Complex or hierarchical workflows are handled by delegating focused tasks to subagents via `useSubagent()` [apps/docs/src/content/docs/guide/subagents.md:7-12]().

- **Model-Driven Delegation**: Agents interact with subagents through the framework-owned `task` tool, supplying a delegate name and a prompt [apps/docs/src/content/docs/guide/subagents.md:40-42]().
- **Isolation & Inheritance**: Subagents run in fresh, detached session contexts [apps/docs/src/content/docs/guide/subagents.md:7](). They inherit the parent's environment (sandbox, filesystem, bash tools) and model configuration, but maintain independent conversation histories [apps/docs/src/content/docs/guide/subagents.md:59-65]().
- **Depth Limiting**: Delegation nesting is capped at four levels to prevent infinite recursion [apps/docs/src/content/docs/guide/subagents.md:53]().

Sources: [apps/docs/src/content/docs/guide/subagents.md:1-110](), [apps/docs/src/content/docs/guide/tools.md:94-95]()

---

# Page: Provider & Model Configuration

# Provider & Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/www/package.json](apps/www/package.json)
- [apps/www/src/pages/models.json.ts](apps/www/src/pages/models.json.ts)
- [examples/chat-sdk/package.json](examples/chat-sdk/package.json)
- [examples/hello-world/package.json](examples/hello-world/package.json)
- [examples/react-chat/package.json](examples/react-chat/package.json)
- [packages/runtime/src/cloudflare/anthropic-binding-request.ts](packages/runtime/src/cloudflare/anthropic-binding-request.ts)
- [packages/runtime/src/cloudflare/workers-ai-provider.ts](packages/runtime/src/cloudflare/workers-ai-provider.ts)
- [packages/runtime/src/compaction.ts](packages/runtime/src/compaction.ts)
- [packages/runtime/src/runtime/providers.ts](packages/runtime/src/runtime/providers.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details how to configure LLM providers and model settings in Flue. In the v2.0 architecture, provider registration is handled via `setProvider()` from `@flue/runtime`, while model selection, thinking levels, and compaction settings are managed within agent functions via the `useModel()` hook [packages/runtime/src/runtime/providers.ts:31-33]().

## Overview of the Provider Model & Resolution

Flue uses the `pi-ai` library as its underlying LLM abstraction layer. Providers are registered globally in the runtime and resolved when an agent requests a specific model specifier.

### Model Specifiers & Dynamic Synthesis
Models are identified using a `provider-id/model-id` format (e.g., `anthropic/claude-sonnet-4-6`) [packages/runtime/src/runtime/providers.ts:154-165](). When `useModel(specifier)` is called, the runtime splits the specifier into `providerId` and `modelId` [packages/runtime/src/runtime/providers.ts:157-165](), looks up the provider in the global `models` registry [packages/runtime/src/runtime/providers.ts:167-181](), and resolves the model metadata from that provider's catalog [packages/runtime/src/runtime/providers.ts:190-191]().

If the model is missing from the catalog but the provider supports `DYNAMIC_MODEL_TEMPLATE`, a zero-metadata model is synthesized [packages/runtime/src/runtime/providers.ts:193-194](). This is critical for Workers AI as new models are added frequently. Synthesized models carry `DYNAMIC_MODEL_MARKER` and can be inspected via `isDynamicModel()` [packages/runtime/src/runtime/providers.ts:136-141]().

**Diagram: Model Resolution & Dynamic Synthesis**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SPEC[""anthropic/claude-sonnet-4-6""]
    end

    subgraph "Code_Entity_Space"
        USE[""useModel()""] -- "Calls" --> RES[""resolveModel()""]
        RES -- "Queries" --> MODS[""MutableModels (pi-ai)""]
        MODS -- "Catalog Miss + Template" --> SYN[""zeroMetadataModel()""]
        SYN -- "Marks" --> MARK[""isDynamicModel()""]
    end

    SPEC -- "Input to" --> USE
```
Sources: [packages/runtime/src/runtime/providers.ts:19-48](), [packages/runtime/src/runtime/providers.ts:114-141](), [packages/runtime/src/runtime/providers.ts:154-200]()

---

## Provider Registration & Tree-Shaking

### `setProvider(provider)`
Registers a `pi-ai` `Provider` object, replacing any previous provider with the same ID [packages/runtime/src/runtime/providers.ts:31-33]().

```typescript
import { setProvider } from '@flue/runtime';
import { anthropicProvider } from '@earendil-works/pi-ai/providers/anthropic';

setProvider(anthropicProvider());
```
Sources: [packages/runtime/src/runtime/providers.ts:21-33]()

### `registerBuiltinProviderModule()`
Generated entries call `registerBuiltinProviderModule(id, moduleNamespace)` to pick the provider factory out of `@earendil-works/pi-ai/providers/<id>`, keeping upstream naming changes decoupled from generated code while skipping duplicate registrations [packages/runtime/src/runtime/providers.ts:59-81]().

### Vite Plugin Configuration (`flue()`)
The `providers` config in the `flue()` Vite plugin selects which built-in providers are bundled, enabling tree-shaking by only shipping code for active providers [apps/docs/src/content/docs/guide/models.md:43-49]().

**Diagram: Provider Registration Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI_CFG[""Vite Config providers Array""]
    end

    subgraph "Code_Entity_Space"
        VITE_PLUGIN[""flue() Plugin""] -- "Bundles Module" --> MOD_NS[""registerBuiltinProviderModule()""]
        MOD_NS -- "Extracts Factory" --> FACT[""*Provider Factory""]
        FACT -- "Registers via" --> SET_PROV[""setProvider()""]
        SET_PROV -- "Updates" --> REG[""getRuntimeModels()""]
    end

    CLI_CFG -- "Configures" --> VITE_PLUGIN
```
Sources: [packages/runtime/src/runtime/providers.ts:59-81](), [apps/docs/src/content/docs/guide/models.md:43-49]()

---

## Cloudflare Workers AI Binding Provider

For Cloudflare deployments, `cloudflareBindingProvider()` dispatches via `env.AI.run()` instead of HTTP [packages/runtime/src/cloudflare/workers-ai-provider.ts:2-5](). 

### Configuration & Options
*   **`streamIdleTimeoutMs`**: Configures the Workers AI binding idle stream timeout (default 5 min, `0` to disable).
*   **`cacheRetention`**: Controls prompt caching behaviors (`short`, etc.) on supported gateway models [packages/runtime/src/cloudflare/workers-ai-provider.test.ts:180-213]().
*   **Wire Formats**: Handles Anthropic Messages format for `anthropic/…` AI Gateway models, OpenAI Responses for `openai/…`, and OpenAI-compatible chat-completions for Workers AI `@cf/…` ids [packages/runtime/src/cloudflare/workers-ai-provider.ts:8-13]().

```typescript
// src/app.ts
import { setProvider } from '@flue/runtime';
import { cloudflareBindingProvider } from '@flue/runtime/cloudflare/workers-ai';

setProvider(cloudflareBindingProvider({
  binding: env.AI,
  streamIdleTimeoutMs: 300000
}));
```
Sources: [packages/runtime/src/cloudflare/workers-ai-provider.ts:1-50](), [packages/runtime/src/cloudflare/workers-ai-provider.test.ts:123-213]()

---

## Model Configuration with `useModel()`

The `useModel()` hook is the single required hook in Flue [apps/docs/src/content/docs/guide/models.md:7-12](). It re-renders on every turn, allowing dynamic model switching mid-conversation [apps/docs/src/content/docs/guide/models.md:94-117]().

### Options
*   **Model Specifier**: The target model string (e.g., `openai/gpt-4o`).
*   **ThinkingLevel**: Controls reasoning effort (`off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`) [packages/runtime/src/cloudflare/workers-ai-provider.test.ts:124-162]().
*   **Affinity**: Supports an `affinityKey` option for prompt-cache routing and prefix-cache reuse [apps/docs/src/content/docs/guide/models.md:39-43]().

Sources: [packages/runtime/src/cloudflare/workers-ai-provider.test.ts:124-162](), [apps/docs/src/content/docs/guide/models.md:39-43]()

---

## Compaction & Context Management

Compaction prevents context window overflow by summarizing older conversation history [packages/runtime/src/compaction.ts:1-8]().

### Compaction Settings
*   **`reserveTokens`**: Tokens kept free for the next response. Derived dynamically via `deriveCompactionDefaults()` based on the active model's window [packages/runtime/src/compaction.ts:53-74]().
*   **`keepRecentTokens`**: How much recent history survives verbatim (default 8,000) [packages/runtime/src/compaction.ts:39-43]().
*   **Threshold & Overflow**: `shouldCompact()` checks if estimated context tokens exceed `contextWindow - reserveTokens` [packages/runtime/src/compaction.ts:172-181]().

**Diagram: Compaction & Inference Data Flow**
```mermaid
graph TD
    subgraph "Agent_Loop"
        RENDER[""Agent Function Render""] --> CHECK[""shouldCompact()""]
        CHECK -- "Yes" --> COMPACT[""session.compact()""]
        COMPACT -- "Summarizes" --> CONTEXT[""Conversation History""]
        CHECK -- "No" --> INFER[""Model Inference Turn""]
        CONTEXT --> INFER
    end

    subgraph "Code_Entities"
        CALC[""calculateContextTokens()""]
        SETTINGS[""deriveCompactionDefaults()""]
    end

    CHECK -- "Uses" --> CALC
    CHECK -- "Uses" --> SETTINGS
```
Sources: [packages/runtime/src/compaction.ts:53-74](), [packages/runtime/src/compaction.ts:172-181]()

---

## Implementation Reference Table

| File | Role |
| :--- | :--- |
| `packages/runtime/src/runtime/providers.ts` | Global provider registry, `resolveModel`, and dynamic synthesis [1-200](). |
| `packages/runtime/src/cloudflare/workers-ai-provider.ts` | Workers AI `env.AI` binding provider implementation [1-100](). |
| `packages/runtime/src/compaction.ts` | Token estimation, threshold detection, and summarization logic [1-181](). |

Sources: [packages/runtime/src/runtime/providers.ts:1-200](), [packages/runtime/src/cloudflare/workers-ai-provider.ts:1-100](), [packages/runtime/src/compaction.ts:1-181]()

---

# Page: Durability & Submission Lifecycle

# Durability & Submission Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/runtime/src/cloudflare/agent-coordinator.ts](packages/runtime/src/cloudflare/agent-coordinator.ts)
- [packages/runtime/src/node/agent-coordinator.ts](packages/runtime/src/node/agent-coordinator.ts)
- [packages/runtime/src/node/agent-execution-store.ts](packages/runtime/src/node/agent-execution-store.ts)
- [packages/runtime/src/runtime/agent-submissions.ts](packages/runtime/src/runtime/agent-submissions.ts)
- [packages/runtime/src/submission-state.ts](packages/runtime/src/submission-state.ts)

</details>



## Purpose & Scope

This page documents Flue's durability guarantees, the accepted-work contract, submission state machines, the admission pipeline (`admitInstanceContact`, `ensureInstanceIdentity`, `materializeSubmissionConversation`, and idempotency-key derived submission IDs), lease/heartbeat mechanisms across Node.js and Cloudflare, interruption recovery via `reconcileInterruptedSubmission`, the join protocol for dispatch-while-busy, the two-phase settlement outbox pattern, `DurabilityConfig`, and deadline enforcement (`enforce_deadline` / force-settlement).

Sources: `[packages/runtime/src/agent-execution-store.ts:1-70]()`, `[packages/runtime/src/runtime/agent-submissions.ts:1-60]()`

---

## The Accepted-Work Contract & Admission Pipeline

Flue operates on an **accepted-work contract**: every admitted submission (submitted via `dispatch()` or direct HTTP POST) is guaranteed to reach exactly one terminal outcome (completed, failed, or aborted). The admission pipeline ensures that work cannot be lost once accepted by the runtime.

1. **Validation**: The incoming message is parsed and validated as a `DeliveredMessage` (`kind: 'user'` or `kind: 'signal'`), ensuring framework-reserved vocabulary is not spoofed `[packages/runtime/src/runtime/schemas.ts:67-70]()`.
2. **Submission ID & Idempotency**: Submission identifiers are minted via `generateSubmissionId()`. When an `idempotencyKey` is provided, Flue derives a deterministic submission ID prefixed with `sub_ik_` via `deriveKeyedSubmissionId()`, ensuring retried sends converge on the original submission `[packages/runtime/src/runtime/ids.ts:35-38]()`.
3. **Instance Identity & Contact**: The runtime ensures instance identity using `ensureInstanceIdentity()` and admits contact via `admitInstanceContact()`, validating send conditions (`uid` matching or creation locks) `[packages/runtime/src/runtime/agent-submissions.ts:15-21]()`.
4. **Conversation Materialization**: `materializeSubmissionConversation()` ensures the canonical conversation stream and attachment store are provisioned before work begins `[packages/runtime/src/runtime/agent-submissions.ts:25-26]()`.
5. **Durable Recording**: The submission is persisted in the `AgentSubmissionStore` in the `queued` state `[packages/runtime/src/agent-execution-store.ts:61-62]()`.

### Code Entity Space: Admission Pipeline Architecture

```mermaid
graph TD
    Client["Client Request"] --> Parse["parseDeliveredInput()"]
    Parse --> Admit["admitInstanceContact()"]
    Admit --> Ensure["ensureInstanceIdentity()"]
    Ensure --> IdGen["deriveKeyedSubmissionId() / generateSubmissionId()"]
    IdGen --> Materialize["materializeSubmissionConversation()"]
    Materialize --> Store["AgentSubmissionStore"]
    Store --> Queue["DispatchQueue / Coordinator"]
```

Sources: `[packages/runtime/src/runtime/schemas.ts:126-151]()`, `[packages/runtime/src/runtime/ids.ts:35-38]()`, `[packages/runtime/src/agent-execution-store.ts:61-62]()`

---

## Submission States & Lifecycle

A submission transitions through a strict state machine managed by the persistence layer and agent coordinators.

| State | Description |
| :--- | :--- |
| `queued` | Admitted to the store and awaiting coordinator pickup `[packages/runtime/src/agent-execution-store.ts:61-62]()`. |
| `running` | Claimed by an active coordinator worker holding a valid lease (`ownerId`) `[packages/runtime/src/agent-execution-store.ts:61-62]()`. |
| `terminalizing` | Execution has concluded; the terminal conversation record and outbox markers are being written `[packages/runtime/src/agent-execution-store.ts:61-62]()`. |
| `settled` | Terminal state. The outcome is permanently recorded in the conversation stream `[packages/runtime/src/agent-execution-store.ts:61-62]()`. |
| `joining` / `joined` | Intermediate states used during the Join Protocol when a new dispatch is absorbed into a live agent turn `[packages/runtime/src/agent-execution-store.ts:61-62]()`. |

### Submission Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> queued: dispatch_or_HTTP_POST
    queued --> running: claimSubmission_Supervisor
    running --> terminalizing: reserve_and_finalize
    terminalizing --> settled: recordSubmissionTerminal
    
    queued --> joining: claim_JoinProtocol
    joining --> joined: finalize_JoinProtocol
    joined --> settled: Host_Settlement_Fanout
    
    running --> running: heartbeatInterval_Node
    running --> settled: enforce_deadline_ForceSettlement
    
    settled --> [*]
```

Sources: `[packages/runtime/src/agent-execution-store.ts:61-62]()`, `[packages/runtime/src/runtime/agent-submissions.ts:103-112]()`

---

## Leases, Heartbeats & Coordination

Coordinators ensure that exactly one worker processes a specific agent instance at any given time.

### Node.js: `NodeAgentCoordinator` & `claimLoop`
In Node.js deployments, the `NodeAgentCoordinator` executes a periodic `claimLoop` `[packages/runtime/src/node/agent-coordinator.ts:175-185]()`:
- **Heartbeats**: Renews active execution leases for `activeSubmissions` at configured `heartbeatInterval` ticks `[packages/runtime/src/node/agent-coordinator.ts:138-140]()`.
- **Deadline Enforcement**: Scans for expired leases or submissions exceeding `timeoutAt`, force-settling hung tasks and abandoning orphaned execution fibers `[packages/runtime/src/node/agent-coordinator.ts:190-210]()`.

### Cloudflare: Durable Object Alarms & Fibers
Cloudflare Workers rely on Durable Object Alarms for durability:
- **Supervisor Role**: The DO wake handler acts as a supervisor, arming subsequent alarm triggers *before* initiating failable agent tasks to guarantee crash safety.
- **Grace Windows & Enforcement**: If model generation or tool execution stalls, a 60-second grace window is respected before force-settling `[CHANGELOG.md:8-8]()`.
- **Telemetry**: Emits an `enforce_deadline` `FlueEvent` during forced termination cycles `[CHANGELOG.md:8-8]()`.

Sources: `[packages/runtime/src/node/agent-coordinator.ts:138-210]()`, `[CHANGELOG.md:8-9]()`

---

## Reconciliation & Recovery

When a worker process crashes unexpectedly, work left in an intermediate state is recovered via `reconcileInterruptedSubmission()` `[packages/runtime/src/runtime/agent-submissions.ts:27-27]()`.

- **Ghost Streams**: If a stream was left open (e.g., a tool call started but never returned), the system materializes a ghost stream record to structurally close the turn `[packages/runtime/src/session.ts:131-133]()`.
- **Tool Repair**: Unconfirmed tool invocations are settled with explicit interrupted-marker errors (`InterruptedToolCallRef`) `[packages/runtime/src/session.ts:135-137]()`.
- **Retry Budgets**: Submissions adhere to `DurabilityConfig` thresholds (`maxAttempts`, `timeoutMs`) `[packages/runtime/src/agent-execution-store.ts:18-21]()`.

Sources: `[packages/runtime/src/runtime/agent-submissions.ts:27-27]()`, `[packages/runtime/src/session.ts:131-137]()`, `[packages/runtime/src/agent-execution-store.ts:18-21]()`

---

## The Join Protocol (Dispatch-While-Busy)

To eliminate head-of-line blocking when messages arrive while an agent is executing a turn, Flue implements a join protocol via `SubmissionJoinSource` `[packages/runtime/src/runtime/agent-submissions.ts:98-102]()`.

1. **Poll**: The `Session` polls `joinSource.claim()` at turn boundaries and response start `[packages/runtime/src/runtime/agent-submissions.ts:104-105]()`.
2. **Transition**: Queued submissions transition from `queued` to `joining` and are batched into the active execution context.
3. **Finalization**: Once the host submission completes, `joinSource.finalize()` commits the joined payloads so they receive the terminal output via fan-out settlement `[packages/runtime/src/runtime/agent-submissions.ts:106-107]()`.

Sources: `[packages/runtime/src/runtime/agent-submissions.ts:98-112]()`

---

## The Settlement Outbox & Two-Phase Pattern

Flue employs a **reserve-and-finalize pattern** for writing submission outcomes:
- **Reservation**: The coordinator reserves a settlement slot before committing conversation records to disk.
- **Rebuilding**: If storage divergence occurs, `rebuildSettledSubmissionRows()` reconstructs ledger states from the conversation streams `[packages/runtime/src/runtime/settlement-rebuild.ts:67]()`.

Sources: `[packages/runtime/src/runtime/settlement-rebuild.ts:67]()`

---

## Configuration Reference (`DurabilityConfig`)

Durability limits are governed by `DurabilityConfig`:

| Property | Default | Description |
| :--- | :--- | :--- |
| `maxAttempts` | `10` | Maximum retry attempts across crashes and timeout limits `[packages/runtime/src/agent-execution-store.ts:45-45]()`. |
| `timeoutMs` | `3,600,000` | Maximum wall-clock duration (1 hour) allowed per submission attempt `[packages/runtime/src/agent-execution-store.ts:46-46]()`. |
| `streamIdleTimeoutMs` | `300,000` | Workers AI stream idle timeout limit (`0` to disable) `[CHANGELOG.md:9-9]()`. |

Sources: `[packages/runtime/src/agent-execution-store.ts:45-46]()`, `[CHANGELOG.md:9-9]()`

---

# Page: Observability & Evals

# Observability & Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/docs/src/content/docs/ecosystem/tooling/opentelemetry.md](apps/docs/src/content/docs/ecosystem/tooling/opentelemetry.md)
- [apps/docs/src/content/docs/ecosystem/tooling/vitest-evals.md](apps/docs/src/content/docs/ecosystem/tooling/vitest-evals.md)
- [apps/docs/src/content/docs/guide/cloudflare-target.md](apps/docs/src/content/docs/guide/cloudflare-target.md)
- [apps/docs/src/content/docs/guide/durability.md](apps/docs/src/content/docs/guide/durability.md)
- [apps/docs/src/content/docs/guide/evals.md](apps/docs/src/content/docs/guide/evals.md)
- [apps/docs/src/content/docs/guide/observability.md](apps/docs/src/content/docs/guide/observability.md)
- [apps/docs/src/content/docs/reference/events.md](apps/docs/src/content/docs/reference/events.md)
- [apps/docs/src/content/docs/sdk/events.md](apps/docs/src/content/docs/sdk/events.md)
- [apps/www/public/assets/flue-2-og-v2.jpg](apps/www/public/assets/flue-2-og-v2.jpg)
- [blueprints/tooling--vitest-evals.md](blueprints/tooling--vitest-evals.md)
- [examples/braintrust/README.md](examples/braintrust/README.md)
- [examples/braintrust/src/app.ts](examples/braintrust/src/app.ts)
- [examples/sentry/README.md](examples/sentry/README.md)
- [examples/sentry/src/app.ts](examples/sentry/src/app.ts)
- [examples/vitest-evals/README.md](examples/vitest-evals/README.md)
- [examples/vitest-evals/flue.config.ts](examples/vitest-evals/flue.config.ts)
- [examples/vitest-evals/src/evals/harness.ts](examples/vitest-evals/src/evals/harness.ts)
- [packages/opentelemetry/README.md](packages/opentelemetry/README.md)
- [packages/opentelemetry/src/index.ts](packages/opentelemetry/src/index.ts)
- [packages/runtime/src/cloudflare/tracing/attributes.ts](packages/runtime/src/cloudflare/tracing/attributes.ts)
- [packages/runtime/src/cloudflare/tracing/index.ts](packages/runtime/src/cloudflare/tracing/index.ts)
- [packages/runtime/src/model-request-info.ts](packages/runtime/src/model-request-info.ts)
- [packages/runtime/src/runtime/events.ts](packages/runtime/src/runtime/events.ts)
- [packages/runtime/src/telemetry/content.ts](packages/runtime/src/telemetry/content.ts)
- [packages/runtime/src/telemetry/semconv.ts](packages/runtime/src/telemetry/semconv.ts)

</details>



## Purpose and Scope
This guide covers Flue's observability and evaluation architecture. It details the separation between the product-facing conversation stream and the operational runtime event stream, the structure of runtime events (`FlueEvent`, `FlueObservation`), `observe()` subscriptions, and `instrument()` interceptors. It also documents first-party telemetry integrations (`@flue/opentelemetry`, native Cloudflare tracing, Sentry, Braintrust) and Vitest-based evaluation suites using `examples/vitest-evals`.

Sources: [apps/docs/src/content/docs/guide/observability.md:1-15](), [packages/runtime/src/runtime/events.ts:1-20]()

---

## Two Event Surfaces

Flue exposes agent activity on two distinct surfaces with different consumption models:

1. **Conversation Stream**: A durable, render-ready stream of messages, data parts, and settlements. Consumed via `@flue/sdk` using `observe()` or `history()` [apps/docs/src/content/docs/guide/observability.md:13-13]().
2. **Runtime Event Stream**: A live, in-process stream of every internal action: model requests, tool executions, structured logs, and token usage. Consumed via `observe()` from `@flue/runtime` [apps/docs/src/content/docs/guide/observability.md:14-14]().

While they share correlation identifiers like `submissionId`, the runtime stream is **isolate-scoped and live-only**, meaning it does not support durable replay [apps/docs/src/content/docs/guide/observability.md:43-43]().

### FlueEvent Types & Context
The runtime stream emits `FlueEvent` objects. Key event families include:
- `agent_start`, `agent_end`, `idle`: Agent loop lifecycle [apps/docs/src/content/docs/guide/observability.md:51-51]().
- `submission_settled`: Terminal signal for durable work units (`completed`, `failed`, or `aborted`) [apps/docs/src/content/docs/guide/observability.md:52-52]().
- `operation_start`, `operation`: Prompt, skill, task, shell, and compact operation boundaries [apps/docs/src/content/docs/guide/observability.md:53-53]().
- `turn_start`, `turn_request`, `turn`, `turn_messages`: Model turns and inference telemetry [apps/docs/src/content/docs/guide/observability.md:54-54]().
- `tool_start`, `tool`: Tool executions correlated by `toolCallId` [apps/docs/src/content/docs/guide/observability.md:56-56]().
- `task_start`, `task`: Subagent task delegations [apps/docs/src/content/docs/guide/observability.md:57-57]().
- `log`: Structured logs written by tools and hooks [apps/docs/src/content/docs/guide/observability.md:59-59]().

`observe()` delivers events as `FlueObservation`, which includes live-only fields like normalized tool arguments and error stacks that are never persisted [apps/docs/src/content/docs/guide/observability.md:65-65]().

Sources: [apps/docs/src/content/docs/guide/observability.md:9-68](), [packages/runtime/src/runtime/events.ts:1-159]()

---

## Subscribing with `observe()` and `instrument()`

To capture telemetry, use `observe()` or `instrument()` in your `app.ts` [apps/docs/src/content/docs/guide/observability.md:20-23]().

### Runtime Observation
`observe()` registers a global subscriber for all activity in the current process [apps/docs/src/content/docs/guide/observability.md:20-23](). Subscribers run synchronously on the event emission path, must remain cheap, treat events as read-only, and contain failures [apps/docs/src/content/docs/guide/observability.md:37-41]().

```ts
import { observe } from '@flue/runtime';

observe((event) => {
  if (event.type === 'submission_settled' && event.outcome === 'failed') {
    console.error(`Submission ${event.submissionId} failed:`, event.error?.message);
  }
});
```[apps/docs/src/content/docs/guide/observability.md:23-32]()

### Interceptors and Instrumentation
`instrument()` accepts a `FlueInstrumentation` object containing an `observe` callback and a `FlueExecutionInterceptor` for wrapping agent operations [packages/opentelemetry/src/index.ts:86-91](). This is the primary entry point for `@flue/opentelemetry` and native tracing adapters.

Sources: [apps/docs/src/content/docs/guide/observability.md:18-35](), [packages/runtime/src/runtime/events.ts:47-52](), [packages/opentelemetry/src/index.ts:86-91]()

---

## OpenTelemetry Integration & Native Cloudflare Tracing

The `@flue/opentelemetry` package projects Flue runtime observations into the OpenTelemetry GenAI semantic conventions [packages/opentelemetry/README.md:1-3]().

### Content Capture, Redaction, and Budgets
Content capture is enabled by default [packages/opentelemetry/README.md:45-45](). You can configure policy hooks via `content` options using `ContentTransform` [packages/opentelemetry/README.md:48-61](), [packages/runtime/src/telemetry/content.ts:57-63](). Flue enforces a shared per-span content budget (`CONTENT_BUDGET_BYTES`, defaulting to 56 KiB to respect Cloudflare workerd's 64 KiB span-attribute cap) [packages/opentelemetry/README.md:63-63](), [packages/runtime/src/telemetry/content.ts:76-76]().

```ts
import { createOpenTelemetryInstrumentation } from '@flue/opentelemetry';
import { instrument } from '@flue/runtime';

const instrumentation = createOpenTelemetryInstrumentation({
  content: {
    transform(content, scope) {
      if (scope.contentType === 'exception_stacktrace') return undefined;
      return redactSecrets(content);
    },
  },
});
const dispose = instrument(instrumentation);
```[packages/opentelemetry/README.md:10-15](), [packages/opentelemetry/README.md:53-61]()

### Trace Mapping
- **Prompt or skill**: `invoke_agent <agent>` (Internal span) [packages/opentelemetry/README.md:33-33]().
- **Provider inference**: `chat <requested-model>` (Client span) [packages/opentelemetry/README.md:35-35]().
- **GenAI tool execution**: `execute_tool <name>` (Internal span) [packages/opentelemetry/README.md:36-36]().
- **Context compaction**: `flue.compaction` (Internal span) [packages/opentelemetry/README.md:38-38]().

On Cloudflare Workers, native platform tracing (`createCloudflareTracing()`) splits span lifetime across the interceptor (which opens spans via `startActiveSpan`) and the observe subscriber (which closes them upon receiving terminal events) [packages/runtime/src/cloudflare/tracing/index.ts:1-22]().

Sources: [packages/opentelemetry/README.md:1-96](), [packages/runtime/src/cloudflare/tracing/index.ts:1-93](), [packages/runtime/src/telemetry/content.ts:1-76]()

---

## Sentry and Braintrust Integrations

### Sentry
The Sentry integration (`examples/sentry`) bridges Flue events into Sentry SDK calls:
- **Issues**: Terminal operation failures and failed submissions (`submission_settled` with `outcome: 'failed'`) call `captureException` [examples/sentry/README.md:16-18](), [examples/sentry/README.md:78-81]().
- **Logs**: Structured `log.*` events route directly to `Sentry.logger.<level>(...)` [examples/sentry/README.md:19-22](), [examples/sentry/README.md:82-82]().
- **Traces**: Spans flow via Flue's OpenTelemetry instrumentation registered with `instrument(...)` [examples/sentry/README.md:70-75]().

The integration is imported once at the top level of `app.ts` so all route-mounted agents are automatically observed without modifying agent source files [examples/sentry/src/app.ts:1-25]().

### Braintrust
The Braintrust integration (`examples/braintrust`) registers a filtering observer against Flue's public `observe()` stream, mapping prompt operations, model turns, tool calls, tasks, and compactions into Braintrust's `braintrustFlueObserver` [examples/braintrust/README.md:1-53]().

Sources: [examples/sentry/README.md:1-112](), [examples/sentry/src/app.ts:1-25](), [examples/braintrust/README.md:1-55]()

---

Z## Vitest-Based Evaluation Suites

Automated evaluations are powered by the `vitest-evals` blueprint and `examples/vitest-evals`. Evals execute against the agent's HTTP routes using `@flue/sdk` via `createFlueAgentHarness` [examples/vitest-evals/src/evals/harness.ts:100-113]().

### Harness Implementation
The harness creates an isolated conversation per test case, sends user inputs, awaits durable completion via `wait()`, and parses conversation history and response metadata [examples/vitest-evals/src/evals/harness.ts:109-146]().

```ts
import { createFlueAgentHarness } from './harness.ts';

const harness = createFlueAgentHarness({ agentUrl: 'http://localhost:5173/agents/assistant' });

it('evaluates assistant replies', async () => {
  const result = await harness.run('Where is order A123?');
  expect(result.output).toContain('A123');
});
```[examples/vitest-evals/src/evals/harness.ts:100-146]()

Sources: [examples/vitest-evals/src/evals/harness.ts:1-148]()

---

## Implementation Diagrams

### Telemetry Data Flow
This diagram maps natural language observability requirements to runtime event emission and OpenTelemetry/content pipeline code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Telemetry["TelemetryCollection"]
        Redaction["SensitiveDataRedaction"]
    end

    subgraph "CodeEntitySpace_Runtime [@flue/runtime]"
        AGENT["AgentFunction"]
        OBS["observeSubscriber"]
        INSTR["instrumentInterceptor"]
        FE["FlueEvent / FlueObservation"]
    end

    subgraph "CodeEntitySpace_OTel [@flue/opentelemetry]"
        COTI["createOpenTelemetryInstrumentation"]
        SPAN["OTelSpans"]
        TRANS["contentAttribute"]
    end

    Telemetry --- AGENT
    AGENT -- "emit activity" --> FE
    FE --> OBS
    FE --> INSTR
    INSTR -- "intercept" --> COTI
    COTI -- "applies" --> TRANS
    TRANS --- Redaction
    COTI -- "emits spans" --> SPAN

    style FE stroke-width:2px
```
Sources: [apps/docs/src/content/docs/guide/observability.md:9-68](), [packages/opentelemetry/src/index.ts:86-144](), [packages/runtime/src/telemetry/content.ts:145-181]()

### Eval Execution Model
Mapping the Vitest harness (`createFlueAgentHarness`) to `@flue/sdk` and `createAgentRouter`.

```mermaid
sequenceDiagram
    participant V as "VitestRunner"
    participant H as "createFlueAgentHarness (harness.ts)"
    participant SDK as "FlueClient (@flue/sdk)"
    participant R as "AgentRouter (createAgentRouter)"
    participant A as "AgentFunction"

    V->>H: "run({ input, signal })"
    H->>SDK: "createFlueClient({ url: agentUrl/eval-uuid })"
    H->>SDK: "send({ message: { kind: 'user', body: input } })"
    SDK->>R: "POST /agents/:name/:uuid"
    R->>A: "dispatch / render"
    A-->>R: "submission_settled"
    SDK-->>H: "wait(admission) resolves"
    H->>SDK: "history()"
    SDK->>R: "GET /agents/:name/:uuid?view=history"
    R-->>H: "FlueConversationSnapshot"
    H-->>V: "{ output, events, usage }"
```
Sources: [examples/vitest-evals/src/evals/harness.ts:100-146]()

---

# Page: React UI Integration

# React UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/guide/react.md](apps/docs/src/content/docs/guide/react.md)
- [demo/src/components/chat/message-list.tsx](demo/src/components/chat/message-list.tsx)
- [examples/react-chat/src/agents/assistant.ts](examples/react-chat/src/agents/assistant.ts)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/agent-reducer.ts](packages/react/src/agent-reducer.ts)
- [packages/react/src/agent-session.ts](packages/react/src/agent-session.ts)
- [packages/react/src/index.ts](packages/react/src/index.ts)
- [packages/react/src/use-agent-reload.test.tsx](packages/react/src/use-agent-reload.test.tsx)
- [packages/react/src/use-agent.test.tsx](packages/react/src/use-agent.test.tsx)
- [packages/react/src/use-agent.ts](packages/react/src/use-agent.ts)

</details>



## Purpose and Scope
The `@flue/react` package provides React hooks and state management for connecting frontends to Flue agent conversations [packages/react/README.md:1-3](). It translates Flue's Durable Streams protocol into reactive state via `useFlueAgent()` [packages/react/README.md:3-3](), delegating HTTP requests, authentication, and stream transport to `@flue/sdk` [apps/docs/src/content/docs/guide/react.md:7-7](). This document details the internal architecture, state machine reducers, optimistic re-keying, error handling with `failedSends`, server-side rendering (SSR) behavior, and patterns from reference chat implementations.

Sources: [packages/react/README.md:1-3](), [apps/docs/src/content/docs/guide/react.md:7-7]()

## Setup and Client Configuration

No provider wrapper or app-level context setup is required [apps/docs/src/content/docs/guide/react.md:15-15](). The `@flue/react` package relies on `@flue/sdk` for client communication [packages/react/README.md:3-3]().

### Installation
```sh
pnpm add @flue/react @flue/sdk
```
Sources: [packages/react/README.md:5-7](), [apps/docs/src/content/docs/guide/react.md:11-13]()

### Custom Client and Authentication
For custom headers, bearer tokens, or specialized fetch behavior, initialize an explicit client via `createFlueClient` and pass it to `useFlueAgent()` [packages/react/README.md:37-37](). Memoize the client instance to prevent resetting the underlying session [packages/react/README.md:37-37]().

```tsx
const client = useMemo(() => createFlueClient({
  url: `/api/agents/support/${conversationId}`,
  token: 'my-auth-token'
}), [conversationId]);

const agent = useFlueAgent({ client });
```
Sources: [packages/react/README.md:37-37](), [apps/docs/src/content/docs/guide/react.md:85-106]()

## Core Architecture and State Machine

The React integration architecture bridges natural language interactions with the underlying runtime entities through a structured state machine (`AgentSession` and `reduceAgentEvent`) [packages/react/src/agent-reducer.ts:101-176](), [packages/react/src/agent-session.ts:34-132]().

Title: "Flue React Entity Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["UserPrompt"] --> N2["AgentAssistantReply"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A["useFlueAgent"] -- "drives" --> B["AgentSession"]
        B -- "manages" --> C["AgentState"]
        C -- "projects" --> D["AgentSnapshot"]
        D -- "yields" --> E["messages: FlueConversationMessage[]"]
        F["createFlueClient"] -- "implements" --> G["FlueClient"]
        B -- "calls" --> H["observe"]
        B -- "calls" --> I["send"]
        J["createAgentRouter"] -- "serves" --> K["DurableStream"]
    end

    H -- "returns" --> M["AgentConversationObservation"]
    M -- "updates" --> B
    I -- "POST /:id" --> J
```
Sources: [packages/react/src/use-agent.ts:64-97](), [packages/react/src/agent-session.ts:34-108](), [packages/sdk/src/client.ts:148-175]()

### `useFlueAgent()` Hook and `AgentSession`
The `useFlueAgent` hook constructs an `AgentSession` instance when a valid `client` or `url` is provided [packages/react/src/use-agent.ts:69-82](). It uses `useSyncExternalStore` to subscribe to session state changes [packages/react/src/use-agent.ts:87-91]().

*   `AgentSession`: Manages observation subscriptions, local send mutations, and event dispatching [packages/react/src/agent-session.ts:34-132]().
*   `AgentState` / `AgentSnapshot`: Holds current messages, connection status, error states, and settlements [packages/react/src/agent-reducer.ts:19-68]().

Sources: [packages/react/src/use-agent.ts:64-97](), [packages/react/src/agent-session.ts:34-132]()

## Message Lifecycle and Optimistic Re-keying

When `sendMessage()` is invoked, an optimistic local message is created and immediately dispatched into the reducer [packages/react/src/agent-session.ts:74-81](). Once the server admits the prompt, the canonical user message arriving via the durable stream is re-keyed to the optimistic row's local ID [packages/react/src/agent-reducer.ts:178-190](). This ensures row identity stability across the transition, preventing list re-rendering artifacts [packages/react/src/agent-reducer.ts:187-190]().

Title: "Optimistic Send and Reconciliation Sequence"
```mermaid
sequenceDiagram
    participant UI as "ReactComponent"
    participant Session as "AgentSession"
    participant Reducer as "reduceAgentEvent"
    participant SDK as "FlueClient"
    participant Server as "AgentRouter"

    UI->>Session: "sendMessage('Hello')"
    Session->>Reducer: "local_send_submitted(localId)"
    Reducer-->>UI: "messages: [OptimisticMessage]"
    Session->>SDK: "client.send({message})"
    SDK->>Server: "POST /:id (DeliveredMessage)"
    Server-->>SDK: "202 Accepted (submissionId)"
    SDK-->>Session: "AgentSendResult"
    Session->>Reducer: "local_send_admitted(submissionId)"
    
    Note over Session, Server: "SSE / Updates Stream"
    Server->>Session: "Chunk (MessageAppended)"
    Session->>Reducer: "local_observation(conversation)"
    Reducer->>Reducer: "Re-key canonical message to localId"
    Reducer-->>UI: "messages: [AuthoritativeMessage]"
```
Sources: [packages/react/src/agent-session.ts:74-91](), [packages/react/src/agent-reducer.ts:101-190]()

## Handling `failedSends` for Optimistic UI

If admission or transport fails before server acceptance, the optimistic message is removed from pending states and added to `failedSends` [packages/react/src/agent-reducer.ts:137-152]().

```ts
export interface FailedSend {
	id: string;
	message: string;
	error: Error;
}
```

Applications can expose `failedSends` in UI components to present retry affordances next to failed prompts [packages/react/README.md:72-72](). Subsequent successful sends clear active failures [packages/react/src/agent-reducer.ts:119-120]().

Sources: [packages/react/src/agent-reducer.ts:11-17](), [packages/react/src/agent-reducer.ts:137-152](), [packages/react/README.md:72-72]()

## Message Parts and Chat Rendering Patterns

Messages returned by `@flue/react` are structured around parts (`FlueConversationMessage`) [packages/react/src/index.ts:12-15](), [apps/docs/src/content/docs/guide/react.md:79-79]().

| Part Type | Description | Key Properties |
| :--- | :--- | :--- |
| `text` | Standard assistant or user text | `text`, `state: 'streaming' \| 'done'` |
| `reasoning` | Internal reasoning / thinking blocks | `text`, `state: 'streaming' \| 'done'` |
| `dynamic-tool` | Tool execution requests and results | `toolName`, `toolCallId`, `input`, `output`, `state` |
| `file` | Attached images or documents | `url`, `mediaType`, `filename` |

Reference implementations such as `demo/src/components/chat/message-list.tsx` group adjacent turns, evaluate thinking states, and handle abort advisories or settlement outcomes [demo/src/components/chat/message-list.tsx:27-127]().

Sources: [packages/react/src/index.ts:12-15](), [apps/docs/src/content/docs/guide/react.md:79-79](), [demo/src/components/chat/message-list.tsx:27-127]()

## Server-Side Rendering (SSR) Considerations

*   **Dormancy**: During server-side rendering, `useFlueAgent()` returns an empty, idle snapshot (`emptySnapshot`) and establishes no network connections [packages/react/src/use-agent.ts:11-20](), [packages/react/src/use-agent.ts:73-75]().
*   **Relative URL Resolution**: Relative paths (e.g., `/api/agents/...`) require browser origin resolution [packages/react/src/use-agent.ts:75-77](); during SSR they remain dormant until client hydration [packages/react/src/use-agent.ts:73-75]().
*   **Session Lifecycle**: Updating `client` or `url` instances disposes of existing observation subscriptions and recreates the session [packages/react/src/use-agent.ts:79-86]().

Sources: [packages/react/src/use-agent.ts:11-97](), [packages/react/README.md:91-94]()

## Reference Implementations

*   **`examples/react-chat`**: A standalone demonstration integrating `@flue/react` with a local agent route (`examples/react-chat/src/agents/assistant.ts`) [examples/react-chat/src/agents/assistant.ts:1-38](), [apps/docs/src/content/docs/guide/react.md:107-107]().
*   **`demo/`**: A fully-featured reference client utilizing message grouping, scrollers, and error/abort indicators [demo/src/components/chat/message-list.tsx:27-161]().

Sources: [examples/react-chat/src/agents/assistant.ts:1-38](), [demo/src/components/chat/message-list.tsx:27-161](), [apps/docs/src/content/docs/guide/react.md:107-107]()

---

# Page: Scheduling & Background Work

# Scheduling & Background Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/guide/schedules.md](apps/docs/src/content/docs/guide/schedules.md)
- [examples/node-schedules/flue.config.ts](examples/node-schedules/flue.config.ts)
- [examples/node-schedules/src/agents/scheduled.ts](examples/node-schedules/src/agents/scheduled.ts)
- [examples/node-schedules/src/app.ts](examples/node-schedules/src/app.ts)
- [packages/runtime/src/runtime/dispatch-queue.ts](packages/runtime/src/runtime/dispatch-queue.ts)
- [packages/runtime/src/runtime/dispatch.ts](packages/runtime/src/runtime/dispatch.ts)
- [packages/runtime/src/session-identity.ts](packages/runtime/src/session-identity.ts)

</details>



Flue does not include a proprietary scheduling daemon; instead, it decouples the *trigger* mechanism from the *admission* surface. Scheduled and background work rely on platform-native or in-process cron facilities to invoke `dispatch()` [apps/docs/src/content/docs/guide/schedules.md:7-8] with structured signal messages. This page details how to orchestrate cron schedules in Node.js, configure Cloudflare Worker Cron Triggers, execute one-shot background tasks in CI using `flue run`, and format machine-initiated turns using `signal`-kind messages.

Sources: `apps/docs/src/content/docs/guide/schedules.md:7-8`

---

## 1. The Core Delivery Mechanism (`dispatch`)

Scheduled fires bypass HTTP routing tiers entirely. When a schedule fires, the trigger callback directly invokes `dispatch()`, routing work straight to the agent's admission queue. This allows scheduled agents to operate as dispatch-only modules requiring no HTTP transport mount [apps/docs/src/content/docs/guide/schedules.md:14-15].

The underlying implementation validates the request and queues the payload via `enqueueDispatch()` [packages/runtime/src/runtime/dispatch.ts:7-40]. The `DispatchQueue` interface [packages/runtime/src/runtime/dispatch-queue.ts:20-22] handles the persistence and transactional enqueueing of the work item.

```mermaid
graph TD
  Trigger[""Cron Trigger / Scheduler""] -->|Calls| DispatchFn[""dispatch()""]
  DispatchFn -->|Validates via| ValidateFn[""validateDispatchRequest()""]
  ValidateFn -->|Enqueues via| EnqueueFn[""enqueueDispatch()""]
  EnqueueFn -->|Writes to| DispatchQueue[""DispatchQueue Interface""]

  subgraph CodeEntitySpace
    DispatchFn[""packages/runtime/src/runtime/dispatch.ts:enqueueDispatch()""]
    ValidateFn[""packages/runtime/src/runtime/dispatch.ts:validateDispatchRequest()""]
    EnqueueFn[""packages/runtime/src/runtime/dispatch.ts:enqueueDispatch()""]
    DispatchQueue[""packages/runtime/src/runtime/dispatch-queue.ts:DispatchQueue""]
  end
```
*Figure 1: Control flow from scheduling triggers to the internal runtime queue.*

Sources: `apps/docs/src/content/docs/guide/schedules.md:14-15`, `packages/runtime/src/runtime/dispatch.ts:7-40`, `packages/runtime/src/runtime/dispatch-queue.ts:20-22`

---

## 2. Node.js In-Process Scheduling (`app.ts` & `croner`)

Because Node.js server processes are long-lived, an in-process cron library initialized in module scope serves as the most straightforward trigger mechanism. Flue's reference implementation in `examples/node-schedules` uses the [`croner`](https://www.npmjs.com/package/croner) package [apps/docs/src/content/docs/guide/schedules.md:33-37].

In `examples/node-schedules/src/app.ts`, a `Cron` instance is instantiated when the server module loads. It targets the exported agent `Scheduled` defined in `examples/node-schedules/src/agents/scheduled.ts` [examples/node-schedules/src/agents/scheduled.ts:1-7] and dispatches a scheduled signal to a persistent instance ID (`daily-summary`) [examples/node-schedules/src/app.ts:14-32].

```mermaid
graph TD
  NodeProcess[""Node.js Runtime Process""] -->|Loads| AppModule[""app.ts Module""]
  AppModule -->|Initializes| Croner[""Cron Instance (croner)""]
  Croner -->|Fires on schedule| DispatchCall[""dispatch(Scheduled, ...)""]
  DispatchCall -->|Targets| AgentInstance[""Agent Instance: daily-summary""]

  subgraph CodeEntitySpace
    AppModule[""examples/node-schedules/src/app.ts""]
    Croner[""croner Cron""]
    DispatchCall[""packages/runtime/src/runtime/dispatch.ts:enqueueDispatch()""]
    Scheduled[""examples/node-schedules/src/agents/scheduled.ts:Scheduled()""]
  end
```
*Figure 2: Node.js background work execution bridge.*

### Key Considerations for Node.js Schedulers
- **Lifecycle Alignment:** The `Cron` instance starts immediately upon loading `app.ts` (`node dist/server.mjs` or `vite dev`) [apps/docs/src/content/docs/guide/schedules.md:66].
- **Replica Scaling:** In multi-replica deployments, an in-process cron fires on *every* active instance unless gated by environment variables or handed off to a centralized scheduler [apps/docs/src/content/docs/guide/schedules.md:66].
- **Overlap Protection:** Using options like `protect: true` ensures that slow-running model turns do not cause overlapping executions of the same cron job [apps/docs/src/content/docs/guide/schedules.md:47,68].

Sources: `apps/docs/src/content/docs/guide/schedules.md:33-68`, `examples/node-schedules/src/app.ts:1-35`, `examples/node-schedules/src/agents/scheduled.ts:1-7`

---

## 3. Cloudflare Workers Cron Triggers

Cloudflare Workers are stateless and event-driven, meaning in-process background loops are not supported. Instead, platform-level Cron Triggers handle cadence [apps/docs/src/content/docs/guide/schedules.md:73-74].

### Configuration via `wrangler.jsonc`
Cron schedules are declared directly in the deployment configuration:
```jsonc
{
  "triggers": {
    "crons": ["0 9 * * *"]
  }
}
```
*Note: Cloudflare evaluates all cron expressions strictly in UTC [apps/docs/src/content/docs/guide/schedules.md:84].*

### Handling the Event in `src/cloudflare.ts`
Fires arrive as Worker `scheduled` events. Flue merges exported handlers from `src/cloudflare.ts` into the generated worker entry, allowing direct calls to `dispatch()` [apps/docs/src/content/docs/guide/schedules.md:86-107]:

```ts
export default {
  async scheduled(controller) {
    await dispatch(Reporter, {
      id: 'daily-summary',
      message: {
        kind: 'signal',
        type: 'schedule',
        body: 'Review recent activity and prepare the daily summary.',
        attributes: {
          cron: controller.cron,
          scheduledAt: new Date(controller.scheduledTime).toISOString(),
        },
      },
    });
  },
};
```

Sources: `apps/docs/src/content/docs/guide/schedules.md:73-110`

---

## 4. Signal-Kind Messages (`DeliveredMessage`)

Scheduled deliveries and asynchronous system triggers use `kind: 'signal'` within the `DeliveredMessage` payload structure. Unlike user chat inputs (`kind: 'user'`), signals represent machine-initiated instructions with structured metadata.

When admitted, the runtime converts the signal into an XML-delimited block injected directly into the model's conversation context [apps/docs/src/content/docs/guide/schedules.md:116-121]:

```xml
<signal type="schedule" scheduledAt="2026-07-17T13:00:00.000Z">
Review recent activity and prepare the daily summary.
</signal>
```

```mermaid
graph TD
  SignalMsg[""DeliveredMessage (kind: 'signal')""] -->|Processed by| Runtime[""Flue Runtime Engine""]
  Runtime -->|Renders as| XmlBlock[""XML-Tagged <signal> Block""]
  XmlBlock -->|Fed into| ModelContext[""Model Canonical Context""]

  subgraph CodeEntitySpace
    SignalMsg[""packages/runtime/src/types.ts:DeliveredMessage""]
    Runtime[""packages/runtime/src/runtime/dispatch.ts:parseDeliveredMessage()""]
  end
```
*Figure 3: Data flow for signal-kind message conversion and rendering.*

Sources: `apps/docs/src/content/docs/guide/schedules.md:114-121`, `packages/runtime/src/runtime/dispatch.ts:55`

---

## 5. One-Shot Execution in CI (`flue run`)

For offline background processing, task automation, or CI pipelines, Flue supports one-shot execution via the CLI runner. 

The `flue run <path>` command loads the target agent module independently, bypasses HTTP routing, connects directly to local storage (`db.ts` or a temporary cache DB), and streams activity logs to `stderr` while returning the final reply to `stdout`. This pattern enables scheduled GitHub Actions workflow dispatches or post-deploy verification scripts without requiring a running server daemon.

Sources: `apps/docs/src/content/docs/guide/schedules.md:3.3.1`

---

# Page: Channels & Ecosystem Integrations

# Channels & Ecosystem Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/add.md](apps/docs/src/content/docs/cli/add.md)
- [apps/docs/src/content/docs/ecosystem/channels/slack.md](apps/docs/src/content/docs/ecosystem/channels/slack.md)
- [apps/docs/src/content/docs/guide/channels.md](apps/docs/src/content/docs/guide/channels.md)
- [packages/discord/package.json](packages/discord/package.json)
- [packages/github/package.json](packages/github/package.json)
- [packages/google-chat/package.json](packages/google-chat/package.json)
- [packages/intercom/package.json](packages/intercom/package.json)
- [packages/linear/package.json](packages/linear/package.json)
- [packages/messenger/package.json](packages/messenger/package.json)
- [packages/notion/package.json](packages/notion/package.json)
- [packages/resend/package.json](packages/resend/package.json)
- [packages/salesforce-marketing-cloud/package.json](packages/salesforce-marketing-cloud/package.json)
- [packages/shopify/package.json](packages/shopify/package.json)
- [packages/slack/package.json](packages/slack/package.json)

</details>



Flue provides a modular ecosystem for extending autonomous agents through verified provider ingress (`Channels`), automated implementation guides (`Blueprints`), and flexible data persistence (`Persistence Adapters`). These subsystems decouple core agent execution from external transport protocols, storage backends, and deployment targets while maintaining strict type safety.

For detailed technical references, refer to the child pages:
- For channel protocols and first-party packages, see [Channels](#6.1).
- For data storage contracts and adapter implementations, see [Persistence Adapters](#6.2).
- For the AI coding agent blueprint specification, see [Blueprint System](#6.3).

---

## Channels

Channels manage the ingress boundary between external platforms (such as Slack, GitHub, or Discord) and Flue agent instances [apps/docs/src/content/docs/guide/channels.md:7-9](). They handle provider protocols, including HMAC signature verification, replay window checks, and native protocol handshakes, before invoking application callbacks [apps/docs/src/content/docs/guide/channels.md:28-29](). First-party packages like `@flue/slack` [packages/slack/package.json:2-3](), `@flue/github` [packages/github/package.json:2-3](), `@flue/discord` [packages/discord/package.json:2-3](), and `@flue/linear` [packages/linear/package.json:2-3]() provide ready-to-use integrations.

| Feature | Description | Code Entity / Mechanism |
| :--- | :--- | :--- |
| **Verification** | Enforces signature checks against raw request bytes and replay windows [apps/docs/src/content/docs/guide/channels.md:28-29](). | `createSlackChannel()` [apps/docs/src/content/docs/guide/channels.md:28-29]() |
| **Protocol Handshakes** | Automatically responds to provider challenges (e.g., URL verification) [apps/docs/src/content/docs/guide/channels.md:28-29](). | `createSlackChannel({ events })` [apps/docs/src/content/docs/guide/channels.md:35-69]() |
| **Identity Binding** | Maps provider thread identifiers to durable agent instances [apps/docs/src/content/docs/guide/channels.md:99-103](). | `channel.instanceId(thread)` [apps/docs/src/content/docs/guide/channels.md:51-51]() |
| **Mounting** | Serves HTTP routes relative to the mount point in `app.ts` [apps/docs/src/content/docs/guide/channels.md:80-87](). | `channel.route()` [apps/docs/src/content/docs/guide/channels.md:88-88]() |

### Channel Ingress Architecture

The following diagram illustrates how external provider requests are authenticated and transformed into runtime signal messages via `dispatch()` [apps/docs/src/content/docs/guide/channels.md:50-64]().

**Channel Ingress Flow**
```mermaid
graph TD
    subgraph "ExternalProviderSpace"
        P["ExternalProvider"] -- "POST /channels/slack/events" --> H["HonoFetchRequest"]
    end

    subgraph "ChannelPackageLogic"
        H --> SV["SignatureVerification"]
        SV -- "Valid" --> CB["createSlackChannelCallback"]
        SV -- "Invalid" --> R401["UnauthorizedResponse"]
    end

    subgraph "ApplicationCodeSpace"
        CB --> CK["channelInstanceIdThread"]
        CK --> DM["DeliveredMessageSignal"]
        DM --> DP["dispatchAssistantIdMessage"]
    end

    subgraph "FlueRuntimeEntities"
        DP --> AH["FlueHarness"]
        AH --> FS["Session"]
    end
```
**Sources:** [apps/docs/src/content/docs/guide/channels.md:30-67](), [packages/slack/package.json:1-46]()

For complete documentation on typed payloads, conversation binding, and supported providers, see [Channels](#6.1).

**Sources:**
- `apps/docs/src/content/docs/guide/channels.md:7-107`
- `packages/slack/package.json:1-46`
- `packages/github/package.json:1-46`

---

## Persistence Adapters

Flue isolates durable state behind the `PersistenceAdapter` contract, supporting submission queues, conversation stream stores, and binary attachment stores. While Cloudflare deployments utilize built-in Durable Object SQLite, Node.js applications configure their database via `src/db.ts`.

### Supported Storage Backends
First-party persistence adapters are provisioned via blueprints:
- **SQLite**: Built-in `sqlite()` from `@flue/runtime/node`.
- **Postgres**: Provided by `@flue/postgres`, utilizing `PgEventStreamStore` and `PgRunner`.
- **libSQL / Turso**: High-performance edge SQL via `@flue/libsql`.
- **Other Backends**: MySQL, MongoDB, Redis, and Valkey adapters for custom storage topologies.

Adapters implement a strict migration contract; incompatible schema versions raise a schema version error.

For detailed storage contracts, store interfaces, and testing suites, see [Persistence Adapters](#6.2).

**Sources:**
- `apps/docs/src/content/docs/guide/channels.md:7-107`

---

## Blueprint System

Blueprints are Markdown-based implementation guides interpreted by AI coding agents to integrate channels, databases, sandboxes, and tooling into a Flue project [apps/docs/src/content/docs/cli/add.md:15-17]().

### Blueprint Categories
1. **`channel`**: Configures verified provider ingress and outbound clients [apps/docs/src/content/docs/cli/add.md:25-26]().
2. **`database`**: Sets up persistence adapters and migration runners [apps/docs/src/content/docs/cli/add.md:25-26]().
3. **`sandbox`**: Provisions isolated execution runtimes [apps/docs/src/content/docs/cli/add.md:25-26]().
4. **`tooling`**: Integrates observability and evaluation packages [apps/docs/src/content/docs/cli/add.md:25-26]().

### Blueprint Discovery Workflow

The CLI fetches blueprints dynamically from the registry URL to generate integration files [apps/docs/src/content/docs/cli/add.md:15-19]().

**CLI Blueprint Discovery**
```mermaid
graph LR
    subgraph "CLICommandSpace"
        CLI["flueAddChannelSlack"]
    end

    subgraph "RegistryInfrastructure"
        REG["FLUE_REGISTRY_URL"] -- "Fetches" --> MD["channelSlackMarkdown"]
    end

    subgraph "AgentApplicationSpace"
        MD -- "StdoutPipe" --> AI["AICodingAgent"]
        AI -- "AppliesGuide" --> SRC["srcChannelsSlackTs"]
    end
```
**Sources:** [apps/docs/src/content/docs/cli/add.md:10-48]()

For specifications on writing custom blueprints, frontmatter schemas, and upgrade contracts, see [Blueprint System](#6.3).

**Sources:**
- `apps/docs/src/content/docs/cli/add.md:10-48`

---

# Page: Channels

# Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/add.md](apps/docs/src/content/docs/cli/add.md)
- [apps/docs/src/content/docs/ecosystem/channels/github.md](apps/docs/src/content/docs/ecosystem/channels/github.md)
- [apps/docs/src/content/docs/ecosystem/channels/google-chat.md](apps/docs/src/content/docs/ecosystem/channels/google-chat.md)
- [apps/docs/src/content/docs/ecosystem/channels/intercom.md](apps/docs/src/content/docs/ecosystem/channels/intercom.md)
- [apps/docs/src/content/docs/ecosystem/channels/linear.md](apps/docs/src/content/docs/ecosystem/channels/linear.md)
- [apps/docs/src/content/docs/ecosystem/channels/messenger.md](apps/docs/src/content/docs/ecosystem/channels/messenger.md)
- [apps/docs/src/content/docs/ecosystem/channels/notion.md](apps/docs/src/content/docs/ecosystem/channels/notion.md)
- [apps/docs/src/content/docs/ecosystem/channels/resend.md](apps/docs/src/content/docs/ecosystem/channels/resend.md)
- [apps/docs/src/content/docs/ecosystem/channels/salesforce-marketing-cloud.md](apps/docs/src/content/docs/ecosystem/channels/salesforce-marketing-cloud.md)
- [apps/docs/src/content/docs/ecosystem/channels/shopify.md](apps/docs/src/content/docs/ecosystem/channels/shopify.md)
- [apps/docs/src/content/docs/ecosystem/channels/slack.md](apps/docs/src/content/docs/ecosystem/channels/slack.md)
- [apps/docs/src/content/docs/ecosystem/channels/stripe.md](apps/docs/src/content/docs/ecosystem/channels/stripe.md)
- [apps/docs/src/content/docs/ecosystem/channels/teams.md](apps/docs/src/content/docs/ecosystem/channels/teams.md)
- [apps/docs/src/content/docs/guide/channels.md](apps/docs/src/content/docs/guide/channels.md)
- [examples/discord-channel/README.md](examples/discord-channel/README.md)
- [examples/discord-channel/package.json](examples/discord-channel/package.json)
- [examples/discord-channel/src/channels/discord.ts](examples/discord-channel/src/channels/discord.ts)
- [examples/github-channel/README.md](examples/github-channel/README.md)
- [examples/github-channel/package.json](examples/github-channel/package.json)
- [examples/github-channel/src/channels/github.ts](examples/github-channel/src/channels/github.ts)
- [examples/google-chat-channel/package.json](examples/google-chat-channel/package.json)
- [examples/linear-channel/package.json](examples/linear-channel/package.json)
- [examples/messenger-channel/package.json](examples/messenger-channel/package.json)
- [examples/slack-channel/README.md](examples/slack-channel/README.md)
- [examples/slack-channel/package.json](examples/slack-channel/package.json)
- [examples/slack-channel/src/channels/slack.ts](examples/slack-channel/src/channels/slack.ts)
- [examples/teams-channel/package.json](examples/teams-channel/package.json)
- [examples/telegram-channel/package.json](examples/telegram-channel/package.json)
- [examples/twilio-channel/package.json](examples/twilio-channel/package.json)
- [examples/whatsapp-channel/package.json](examples/whatsapp-channel/package.json)
- [packages/discord/README.md](packages/discord/README.md)
- [packages/discord/src/index.ts](packages/discord/src/index.ts)
- [packages/discord/src/routes.ts](packages/discord/src/routes.ts)
- [packages/github/README.md](packages/github/README.md)
- [packages/github/src/index.ts](packages/github/src/index.ts)
- [packages/github/src/webhook.ts](packages/github/src/webhook.ts)
- [packages/slack/README.md](packages/slack/README.md)
- [packages/slack/src/index.ts](packages/slack/src/index.ts)
- [packages/slack/src/routes.ts](packages/slack/src/routes.ts)
- [packages/twilio/package.json](packages/twilio/package.json)

</details>



## Purpose and Scope
This page documents Flue's channel system, which provides verified provider ingress for external HTTP webhooks, securely mapping them into the autonomous agent runtime [apps/docs/src/content/docs/guide/channels.md:6-7](). It covers cryptographic signature verification, protocol handshakes, typed payloads, route mounting via `createChannelRouter()`, conversation thread binding via `instanceId()` (alternatively referenced as `conversationKey()`), signal-kind message dispatch, and the complete catalog of first-party channel packages and their reference example applications [apps/docs/src/content/docs/guide/channels.md:7-8](), [packages/slack/src/index.ts:15-27](), [packages/github/src/index.ts:91-106]().

Sources: [apps/docs/src/content/docs/guide/channels.md:6-8](), [packages/slack/src/index.ts:15-27](), [packages/github/src/index.ts:91-106]()

## The Ingress Pipeline
The channel system establishes a strict ownership boundary: channel packages own the ingress boundary (signature verification and protocol parsing), while the application owns outbound SDK calls and domain business logic [apps/docs/src/content/docs/guide/channels.md:7-8]().

1. **Ingress**: An external provider sends an HTTP POST request to a webhook route [apps/docs/src/content/docs/guide/channels.md:28-29]().
2. **Verification**: The channel package verifies the request signature (e.g., `X-Hub-Signature-256` or `X-Slack-Signature`) against the raw body bytes [packages/github/src/index.ts:85-87](), [packages/slack/src/routes.ts:138-149]().
3. **Protocol Handshake**: Automatic answering of provider-specific handshakes (such as Slack's `url_verification` challenges) [packages/slack/src/routes.ts:44-48]().
4. **Callback**: The verified, strongly-typed payload is passed to the application-defined callback [apps/docs/src/content/docs/guide/channels.md:28-29]().
5. **Dispatch**: The application calls `dispatch()` to route the signal to a specific agent instance [apps/docs/src/content/docs/guide/channels.md:31-31]().

### Data Flow Architecture

"Channel Ingress to Agent Dispatch"
```mermaid
graph TD
    subgraph "ExternalProvider"
        P[ProviderHTTP] -- "POST" --> V[verifySignature]
    end

    subgraph "FlueRuntime"
        V -- "VerifiedBytes" --> H[createSlackChannel]
        H -- "SlackEventsApiPayload" --> CB[eventsHandler]
    end

    subgraph "ApplicationLogic"
        CB -- "instanceId()" --> D[dispatch]
        D -- "DeliveredMessage" --> A[AssistantAgent]
    end

    P ["ProviderHTTP"]
    V ["verifySignature"]
    H ["createSlackChannel"]
    CB ["eventsHandler"]
    D ["dispatch"]
    A ["AssistantAgent"]
```
Sources: [apps/docs/src/content/docs/guide/channels.md:28-50](), [packages/github/src/index.ts:85-87](), [packages/slack/src/routes.ts:44-48]()

## Mounting Channels and Router Architecture
Channels serve HTTP requests only when explicitly mounted in `app.ts` using `createChannelRouter()` [apps/docs/src/content/docs/guide/channels.md:80-82](). Each channel exposes a `route()` factory returning a mountable sub-router [packages/github/src/index.ts:66-72]().

| Filename | Base Route | Suffixes / Handlers |
| :--- | :--- | :--- |
| `github.ts` | `/channels/github` | `/webhook` [packages/github/src/index.ts:101-103]() |
| `slack.ts` | `/channels/slack` | `/events`, `/interactions`, `/commands` [packages/slack/src/index.ts:21-26]() |

Sources: [packages/github/src/index.ts:101-103](), [packages/slack/src/index.ts:21-26]()

## Binding Conversations (`instanceId` / `conversationKey`)
To ensure all messages from a specific provider thread or issue route to the same durable agent instance, channels provide `instanceId()` (historically referred to as `conversationKey()`) [apps/docs/src/content/docs/guide/channels.md:99-103](). This function serializes provider-specific thread identifiers into a canonical, collision-free string [packages/github/src/index.ts:107-110]().

### Code Entity Map: Identity & Ingress

"Mapping Provider Identity to Flue Code Entities"
```mermaid
graph LR
    subgraph "ProviderTypes"
        S_EV[SlackEventsApiPayload] --> C_SL[createSlackChannel]
        G_DL[GitHubWebhookDelivery] --> C_GH[createGitHubChannel]
    end

    subgraph "ChannelPackages"
        C_SL --> IID[instanceId]
        C_GH --> IID
    end

    subgraph "RuntimeAndDispatch"
        IID -- "Canonical string ID" --> DISP[dispatch]
        DISP -- "Target agent instance" --> INST[AgentInstance]
    end

    S_EV ["SlackEventsApiPayload"]
    G_DL ["GitHubWebhookDelivery"]
    C_SL ["createSlackChannel"]
    C_GH ["createGitHubChannel"]
    IID ["instanceId"]
    DISP ["dispatch"]
    INST ["AgentInstance"]
```
Sources: [packages/slack/src/index.ts:65-65](), [packages/github/src/index.ts:36-49](), [examples/github-channel/src/channels/github.ts:23-24]()

## Signal-Kind Messages and dispatch()
When an ingress event arrives, the application invokes `dispatch()` passing the Agent Function, an instance ID derived via `instanceId()`, and a `DeliveredMessage` with `kind: 'signal'` [examples/slack-channel/src/channels/slack.ts:24-39]().

- `kind`: Set to `'signal'` for channel-originated machine events [examples/slack-channel/src/channels/slack.ts:34-34]().
- `type`: A provider-specific event type string (e.g., `slack.app_mention`) [examples/slack-channel/src/channels/slack.ts:35-35]().
- `body`: The primary content or message text [examples/slack-channel/src/channels/slack.ts:36-36]().
- `attributes`: Flat string metadata for tracing (e.g., `eventId` or `deliveryId`) [examples/slack-channel/src/channels/slack.ts:37-37]().

Sources: [examples/slack-channel/src/channels/slack.ts:24-40]()

## First-Party Channel Packages and Example Apps
Flue provides an extensive suite of first-party channel packages and corresponding reference example applications:

| Package | Purpose & Example App |
| :--- | :--- |
| `@flue/slack` | Slack Events, Interactivity, and Slash Commands (`examples/slack-channel`) [packages/slack/package.json:2-3](), [examples/slack-channel/src/channels/slack.ts:9-61]() |
| `@flue/github` | GitHub Webhooks with Octokit verification (`examples/github-channel`) [packages/github/package.json:2-3](), [packages/github/src/index.ts:91-134]() |
| `@flue/discord` | Discord interactions and slash commands (`examples/discord-channel`) [packages/discord/package.json:2-3]() |
| `@flue/linear` | Linear issue and comment webhooks (`examples/linear-channel`) [packages/linear/package.json:2-3]() |
| `@flue/intercom` | Intercom conversation notifications [packages/intercom/package.json:2-3]() |
| `@flue/notion` | Notion page and database events [packages/notion/package.json:2-3]() |
| `@flue/messenger` | Facebook Messenger page events [packages/messenger/package.json:2-3]() |
| `@flue/google-chat` | Google Chat interactions and Workspace events [packages/google-chat/package.json:2-3]() |
| `@flue/teams` | Microsoft Teams Bot Connector activities |
| `@flue/telegram` | Telegram Bot API webhooks |
| `@flue/whatsapp` | WhatsApp Business Cloud API |
| `@flue/twilio` | Twilio Messaging (SMS/MMS) [packages/twilio/package.json:2-3]() |
| `@flue/stripe` | Stripe Payment and Account events |
| `@flue/zendesk` | Zendesk App and Webhook events |
| `@flue/shopify` | Shopify Store and Order webhooks |
| `@flue/resend` | Email delivery and inbound events |
| `@flue/salesforce-marketing-cloud` | Marketing Cloud ENS batches |

Sources: [packages/slack/package.json:2-3](), [packages/github/package.json:2-3](), [packages/discord/package.json:2-3](), [packages/linear/package.json:2-3](), [packages/intercom/package.json:2-3](), [packages/notion/package.json:2-3](), [packages/messenger/package.json:2-3](), [packages/google-chat/package.json:2-3](), [packages/twilio/package.json:2-3]()

---

# Page: Persistence Adapters

# Persistence Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/database--libsql.md](blueprints/database--libsql.md)
- [blueprints/database--mongodb.md](blueprints/database--mongodb.md)
- [blueprints/database--mysql.md](blueprints/database--mysql.md)
- [blueprints/database--postgres.md](blueprints/database--postgres.md)
- [blueprints/database--redis.md](blueprints/database--redis.md)
- [blueprints/database--supabase.md](blueprints/database--supabase.md)
- [blueprints/database--turso.md](blueprints/database--turso.md)
- [blueprints/database--valkey.md](blueprints/database--valkey.md)
- [blueprints/database.md](blueprints/database.md)
- [packages/postgres/src/postgres-adapter.ts](packages/postgres/src/postgres-adapter.ts)
- [packages/redis/README.md](packages/redis/README.md)
- [packages/redis/src/index.ts](packages/redis/src/index.ts)
- [packages/redis/src/redis-keys.ts](packages/redis/src/redis-keys.ts)
- [packages/redis/src/redis-runner.ts](packages/redis/src/redis-runner.ts)
- [packages/redis/src/redis-scripts.ts](packages/redis/src/redis-scripts.ts)
- [packages/redis/tsconfig.json](packages/redis/tsconfig.json)
- [packages/redis/tsdown.config.ts](packages/redis/tsdown.config.ts)
- [packages/runtime/src/adapter-helpers.ts](packages/runtime/src/adapter-helpers.ts)
- [packages/runtime/src/adapter.ts](packages/runtime/src/adapter.ts)
- [packages/runtime/src/agent-execution-store.ts](packages/runtime/src/agent-execution-store.ts)
- [packages/runtime/src/sql-agent-execution-store.ts](packages/runtime/src/sql-agent-execution-store.ts)
- [packages/runtime/src/test-utils/define-store-contract-tests.ts](packages/runtime/src/test-utils/define-store-contract-tests.ts)

</details>



Persistence adapters provide the durable storage layer for Flue agent sessions, durable submissions, and conversation streams. Flue defines a target-neutral interface that allows the same agent logic to run across different storage backend families, including SQL (SQLite, Postgres, MySQL, libSQL) and NoSQL (Redis, MongoDB) databases.

---

## PersistenceAdapter Contract

The core contract for all persistence backends is the `PersistenceAdapter` interface [packages/runtime/src/agent-execution-store.ts:130-151](). It serves as a factory for the specialized stores required by the runtime.

```ts
export interface PersistenceAdapter {
    migrate?(): Promise<void>;
    connect(): PersistenceStores | Promise<PersistenceStores>;
    close?(): void | Promise<void>;
}

export interface PersistenceStores {
    readonly submissionStore: AgentSubmissionStore;
    readonly conversationStreamStore: ConversationStreamStore;
    readonly attachmentStore: AttachmentStore;
}
```

### Key Component Interfaces

| Component | Responsibility & Code Reference |
| :--- | :--- |
| `AgentSubmissionStore` | Manages durable submission lifecycle states (`queued`, `running`, `terminalizing`, `settled`, `joining`, `joined`) and lease heartbeats [packages/runtime/src/agent-execution-store.ts:61-151](). |
| `ConversationStreamStore` | Manages canonical conversation records (the audit transcript) and producer claims [packages/runtime/src/runtime/conversation-stream-store.ts:124-125](). |
| `AttachmentStore` | Handles storage of binary data (images/files) associated with messages, identified by `attachmentId` [packages/runtime/src/runtime/attachment-store.ts:105-109](). |

Title: Persistence Architecture Code Entities
```mermaid
classDiagram
    class PersistenceAdapter {
        <<interface>>
        +migrate()
        +connect() PersistenceStores
        +close()
    }
    class PersistenceStores {
        <<interface>>
        +submissionStore AgentSubmissionStore
        +conversationStreamStore ConversationStreamStore
        +attachmentStore AttachmentStore
    }
    class AgentSubmissionStore {
        <<interface>>
        +getSubmission(id)
        +admitDispatch(input)
        +admitDirect(input)
    }
    class ConversationStreamStore {
        <<interface>>
    }
    class AttachmentStore {
        <<interface>>
    }

    PersistenceAdapter --> PersistenceStores : "returns"
    PersistenceStores --> AgentSubmissionStore : "exposes"
    PersistenceStores --> ConversationStreamStore : "exposes"
    PersistenceStores --> AttachmentStore : "exposes"
```
Sources: [packages/runtime/src/agent-execution-store.ts:130-151](), [packages/runtime/src/adapter.ts:32-42](), [packages/runtime/src/runtime/conversation-stream-store.ts:124-125](), [packages/runtime/src/runtime/attachment-store.ts:105-109]()

---

## Comparison of Adapters and the `db.ts` Convention

Database adapters are primarily a **Node.js** target concern. The Cloudflare Workers target uses a specialized implementation backed by Durable Object SQLite automatically; on Cloudflare, a user-supplied `db.ts` file is rejected at build time [blueprints/database--postgres.md:14-18]().

### The `db.ts` Convention
In Node deployments, Flue discovers a `db.ts` (or `db.js`) file in the project's source directory at build time. This file must default-export a configured `PersistenceAdapter` instance [blueprints/database--postgres.md:41-78]().

### Adapter Matrix

| Adapter | Package | Runner Seam / Driver | Best For |
| :--- | :--- | :--- | :--- |
| `sqlite()` | Built-in | `node:sqlite` | Local development and lightweight Node production [packages/runtime/src/sql-agent-execution-store.ts:4-10]() |
| `postgres` | `@flue/postgres` | `PostgresRunner` (`pg`, `postgres.js`, Neon) | Scalable Postgres / Supabase production [packages/postgres/src/postgres-adapter.ts:59-72](), [blueprints/database--supabase.md:7-9]() |
| `libsql` | `@flue/libsql` | `LibsqlRunner` (`@libsql/client`) | Turso and libSQL edge/server deployments [packages/libsql/src/libsql-adapter.ts:61-65]() |
| `mysql` | `@flue/mysql` | `MysqlQuery` (`mysql2/promise`) | MySQL 8 InnoDB environments [blueprints/database--mysql.md:8-9]() |
| `redis` | `@flue/redis` | `redis` (`node-redis`) / Lua scripts | High-throughput Redis/Valkey standalone [blueprints/database--redis.md:7-9](), [blueprints/database--valkey.md:7-9]() |
| `mongodb` | `@flue/mongodb` | `MongoRunner` (`mongodb` client) | MongoDB replica sets [blueprints/database--mongodb.md:7-9]() |

Sources: [packages/postgres/src/postgres-adapter.ts:59-72](), [blueprints/database--postgres.md:41-78](), [blueprints/database--mongodb.md:7-9](), [blueprints/database--redis.md:7-9]()

---

## Technical Implementation and Data Flow

Most SQL adapters follow a **Bring Your Own Driver** pattern. For example, `@flue/postgres` accepts any async SQL runner conforming to `PostgresRunner` [packages/postgres/src/postgres-adapter.ts:7-9]().

### Submission Admission Flow
When an agent submission is dispatched or sent directly, the execution layer invokes `admitDispatch` or `admitDirect` on the `AgentSubmissionStore` [packages/runtime/src/agent-execution-store.ts:151-155](). The shared helper `admitSubmissionWithBackend` encapsulates row insertion, payload validation, and idempotency checks across backends [packages/runtime/src/adapter-helpers.ts:161-163]().

Title: Submission Admission Code Execution
```mermaid
sequenceDiagram
    participant App as "RuntimeDispatcher"
    participant Store as "PgSubmissionStore"
    participant Helper as "admitSubmissionWithBackend"
    participant DB as "PostgresRunner"

    App->>Store: "admitDispatch(DispatchInput)"
    Store->>Helper: "admitSubmissionWithBackend(input, backend)"
    Helper->>DB: "query('SELECT FROM flue_agent_submissions WHERE submission_id = $1')"
    alt Existing Submission Matches Payload
        DB-->>Helper: "Existing Row"
        Helper-->>Store: "AgentDispatchAdmission (kind: 'submission')"
    else Existing Submission Mismatch
        DB-->>Helper: "Existing Row"
        Helper-->>Store: "AgentDispatchAdmission (kind: 'conflict')"
    else New Submission
        Helper->>DB: "query('INSERT INTO flue_agent_submissions ...')"
        DB-->>Helper: "Inserted Row"
        Helper-->>Store: "AgentDispatchAdmission (kind: 'submission')"
    end
    Store-->>App: "Admission Result"
```
Sources: [packages/postgres/src/postgres-adapter.ts:99-118](), [packages/runtime/src/adapter-helpers.ts:161-163](), [packages/runtime/src/agent-execution-store.ts:130-151]()

---

## Schema Versioning and Migration

Flue adapters manage database schemas automatically via their `migrate()` hook [packages/postgres/src/postgres-adapter.ts:102-104]().

*   **Format Versioning:** A metadata table (`flue_meta`) stores the active `format_version` [packages/postgres/src/postgres-adapter.ts:128-133]().
*   **Version Enforcement:** If the stored version is missing, unversioned (for legacy safety), or newer than `FLUE_FORMAT_VERSION`, the adapter throws a `PersistedFormatVersionError` rather than risking data corruption [packages/postgres/src/postgres-adapter.ts:136-167](), [packages/runtime/src/errors.ts:83-83]().
*   **Legacy Adoption:** Nightly-era stores stamped with `schema_version` 8 are automatically migrated in-place to `format_version` during initialization [packages/postgres/src/postgres-adapter.ts:136-154]().

Sources: [packages/postgres/src/postgres-adapter.ts:121-167](), [packages/runtime/src/adapter.ts:79-85](), [packages/runtime/src/errors.ts:83-83]()

---

## Contract Tests

To guarantee behavioral parity across different storage engines, Flue provides shared contract test suites in `@flue/runtime/test-utils` [packages/runtime/src/test-utils/define-store-contract-tests.ts:1-18](). Adapter authors run these suites against their implementations:

1.  `defineStoreContractTests`: Validates `AgentSubmissionStore` methods (admission, conflict handling, leases, and settlements) [packages/runtime/src/test-utils/define-store-contract-tests.ts:116-116]().
2.  `defineConversationStreamStoreContractTests`: Validates `ConversationStreamStore` append, read, and checkpoint operations [packages/runtime/src/test-utils/define-store-contract-tests.ts:27-27]().
3.  `defineAttachmentStoreContractTests`: Validates `AttachmentStore` binary storage and integrity verification [packages/runtime/src/test-utils/define-store-contract-tests.ts:26-26]().

Sources: [packages/runtime/src/test-utils/define-store-contract-tests.ts:1-28]()

---

## Database Blueprints

For developers provisioning external databases, Flue provides automated markdown blueprints in the repository `blueprints/` directory. These blueprints guide AI coding agents or engineers in setting up `src/db.ts` for specific providers:

*   **Postgres / Supabase:** Configures `@flue/postgres` with `node-postgres` (`pg`) pools and transaction clients [blueprints/database--postgres.md:1-115](), [blueprints/database--supabase.md:1-141]().
*   **MySQL:** Configures `@flue/mysql` with `mysql2/promise` pools and InnoDB transaction safety [blueprints/database--mysql.md:1-121]().
*   **Redis / Valkey:** Configures `@flue/redis` with `node-redis`, pipeline execution, and eviction policy verification (`noeviction`) [blueprints/database--redis.md:1-127](), [blueprints/database--valkey.md:1-129]().
*   **MongoDB:** Configures `@flue/mongodb` with replica-set transaction retries (`TransientTransactionError`) [blueprints/database--mongodb.md:1-277]().

Sources: [blueprints/database--postgres.md:1-115](), [blueprints/database--mongodb.md:1-136](), [blueprints/database--redis.md:1-127](), [blueprints/database--supabase.md:1-141](), [blueprints/database--mysql.md:1-121]()

---

# Page: Blueprint System

# Blueprint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/tooling/braintrust.md](apps/docs/src/content/docs/ecosystem/tooling/braintrust.md)
- [apps/docs/src/content/docs/ecosystem/tooling/sentry.md](apps/docs/src/content/docs/ecosystem/tooling/sentry.md)
- [blueprints/channel--discord.md](blueprints/channel--discord.md)
- [blueprints/channel--github.md](blueprints/channel--github.md)
- [blueprints/channel--google-chat.md](blueprints/channel--google-chat.md)
- [blueprints/channel--intercom.md](blueprints/channel--intercom.md)
- [blueprints/channel--notion.md](blueprints/channel--notion.md)
- [blueprints/channel--resend.md](blueprints/channel--resend.md)
- [blueprints/channel--shopify.md](blueprints/channel--shopify.md)
- [blueprints/channel--stripe.md](blueprints/channel--stripe.md)
- [blueprints/channel--telegram.md](blueprints/channel--telegram.md)
- [blueprints/channel--twilio.md](blueprints/channel--twilio.md)
- [blueprints/channel--zendesk.md](blueprints/channel--zendesk.md)
- [blueprints/sandbox--boxd.md](blueprints/sandbox--boxd.md)
- [blueprints/sandbox--daytona.md](blueprints/sandbox--daytona.md)
- [blueprints/sandbox--exedev.md](blueprints/sandbox--exedev.md)
- [blueprints/sandbox--islo.md](blueprints/sandbox--islo.md)
- [blueprints/sandbox--mirage.md](blueprints/sandbox--mirage.md)
- [blueprints/sandbox--modal.md](blueprints/sandbox--modal.md)
- [blueprints/sandbox--vercel.md](blueprints/sandbox--vercel.md)
- [blueprints/sandbox.md](blueprints/sandbox.md)
- [blueprints/tooling--braintrust.md](blueprints/tooling--braintrust.md)
- [blueprints/tooling--sentry.md](blueprints/tooling--sentry.md)
- [blueprints/tooling.md](blueprints/tooling.md)
- [packages/cli/src/lib/blueprint-index.ts](packages/cli/src/lib/blueprint-index.ts)
- [packages/mongodb/README.md](packages/mongodb/README.md)
- [packages/mongodb/src/index.ts](packages/mongodb/src/index.ts)
- [packages/mongodb/src/mongodb-adapter.ts](packages/mongodb/src/mongodb-adapter.ts)
- [packages/mongodb/src/mongodb-runner.ts](packages/mongodb/src/mongodb-runner.ts)
- [packages/mongodb/src/schema.ts](packages/mongodb/src/schema.ts)

</details>



## Purpose and Scope

The blueprint system provides Markdown-based implementation guides designed specifically for AI coding agents (such as Claude Code, Cursor, or GitHub Copilot) to integrate third-party services, databases, sandboxes, and developer tooling into a Flue project. Unlike rigid scaffolding templates, blueprints supply high-level architectural context, implementation steps, and precise version-controlled code patterns that an AI agent adapts to the project's layout and package manager.

Sources: [apps/docs/src/content/docs/cli/add.md:13-18](), [packages/cli/src/lib/blueprint-index.ts:1-176]()

## Blueprint Kinds and Naming Convention

Blueprints are categorized into four core kinds, each corresponding to a distinct architectural extension point in Flue:

| Kind | Description | Integration Target |
| :--- | :--- | :--- |
| `sandbox` | Wraps execution environments (e.g., Daytona, E2B, Boxd, Vercel) into Flue's `SandboxFactory` interface. | `[source-dir]/sandboxes/<name>.ts` [blueprints/sandbox--boxd.md:32-36](), [blueprints/sandbox--vercel.md:22-26]() |
| `channel` | Implements verified inbound webhook ingress and outbound SDK clients (e.g., Slack, Discord, GitHub). | `[source-dir]/channels/<name>.ts` [apps/docs/src/content/docs/guide/channels.md:17-23]() |
| `database` | Implements data persistence adapters mapping Flue storage contracts to external DBs (e.g., Postgres, MongoDB, LibSQL). | `src/db.ts` [apps/docs/src/content/docs/guide/database.md:23-31]() |
| `tooling` | Adds developer tooling, observability platforms (Sentry), or evaluation suites (Braintrust). | Project root or configuration files [blueprints/tooling--sentry.md:83-88]() |

Every blueprint file resides in the `blueprints/` root directory and follows the strict naming convention `<kind>--<name>.md` (for example, `blueprints/sandbox--boxd.md` [blueprints/sandbox--boxd.md:1-8]() or `blueprints/sandbox--vercel.md` [blueprints/sandbox--vercel.md:1-8]()).

Sources: [apps/docs/src/content/docs/cli/add.md:22-27](), [packages/cli/src/lib/blueprint-index.ts:1-176]()

## JSON Frontmatter and Metadata Fields

Every blueprint begins with a JSON frontmatter block enclosed in `---` delimiters [packages/cli/src/lib/blueprint-index.ts:120-128](). This metadata is parsed and validated by `parseBlueprintFrontmatter` in `packages/cli/src/lib/blueprint-index.ts` [packages/cli/src/lib/blueprint-index.ts:120-176]().

```json
{
  "kind": "sandbox",
  "version": 1,
  "website": "https://boxd.sh",
  "aliases": ["@boxd-sh/sdk"]
}
```

The frontmatter parser enforces the following schema fields:
- `kind`: Must be a non-empty string matching one of the supported blueprint categories [packages/cli/src/lib/blueprint-index.ts:141-144]().
- `version`: A positive safe integer representing the current version revision of the blueprint [packages/cli/src/lib/blueprint-index.ts:145-150]().
- `website`: The official documentation or project website URL (required unless `root: true` is set) [packages/cli/src/lib/blueprint-index.ts:154-158]().
- `aliases`: An optional array of non-empty strings providing alternative shortcodes or package identifiers for lookup [packages/cli/src/lib/blueprint-index.ts:159-174]().
- `root`: When set to `true`, indicates a kind root blueprint used for generic build-from-scratch research starting points [packages/cli/src/lib/blueprint-index.ts:151-153]().

Sources: [packages/cli/src/lib/blueprint-index.ts:1-176]()

## Generated-File Markers and Version Tracking

When an AI coding agent applies a blueprint, it injects a standardized tracking comment at the top of the generated source file [blueprints/sandbox--boxd.md:48]():

```ts
// flue-blueprint: sandbox/boxd@1
```

This marker encodes the blueprint kind, name, and the version applied. The CLI utilizes these markers during `flue update` invocations to inspect local integrations, check against current remote registry versions, and apply incremental upgrade diffs.

Sources: [blueprints/sandbox--boxd.md:46-48](), [blueprints/tooling--sentry.md:88-90]()

## Implementation Flow: Natural Language to Code Entities

The blueprint system bridges human/AI intent ("Natural Language Space") with concrete application code ("Code Entity Space"). When a user invokes `flue add <kind> <name>`, the CLI fetches the Markdown implementation guide and routes it to an AI coding agent.

Diagram: "Blueprint Natural Language to Code Entity Mapping"
```mermaid
graph TD
  subgraph "CLI Space"
    A["flue add sandbox boxd"] --> B["FetchBlueprintRecord"]
    B --> C["ReadBlueprintFile blueprints/sandbox--boxd.md"]
    C --> D["PrintGuideToStdout"]
  end

  subgraph "Natural Language Space (AI Coding Agent)"
    D --> E["InspectProjectRootAndLayout"]
    E --> F["SelectTargetSourceDir .flue/ or src/"]
    F --> G["ParseImplementationStepsAndConstraints"]
  end

  subgraph "Code Entity Space (Local Filesystem)"
    G --> H["WriteSrcSandboxesBoxdTs"]
    G --> I["InjectFlueBlueprintMarker"]
    G --> J["UpdateAgentHookUseSandbox"]
  end

  style E stroke-dasharray: 5 5
  style F stroke-dasharray: 5 5
  style G stroke-dasharray: 5 5
```
Sources: [apps/docs/src/content/docs/cli/add.md:13-18](), [blueprints/sandbox--boxd.md:12-36]()

## Version and Upgrade Contracts

Blueprints enforce strict structural contracts governed by `validateBlueprintBody` in `packages/cli/src/lib/blueprint-index.ts` [packages/cli/src/lib/blueprint-index.ts:38-118](). 

### Validation Rules
1. **Final H2 Section**: The blueprint body must contain exactly one `## Upgrade Guide` section, and it must be positioned as the final H2 heading in the document [packages/cli/src/lib/blueprint-index.ts:60-73]().
2. **Version Entry Count**: The `## Upgrade Guide` must contain exactly $N$ H3 version entries, where $N$ matches the `version` field declared in the JSON frontmatter [packages/cli/src/lib/blueprint-index.ts:75-82]().
3. **Heading Format**: Each H3 entry must strictly match the pattern `### Version N — YYYY-MM-DD` contiguously starting from Version 1 [packages/cli/src/lib/blueprint-index.ts:83-89]().
4. **Version 1 Content**: Version 1 must contain exactly the body text `Initial version.` [packages/cli/src/lib/blueprint-index.ts:95-98]().
5. **Subsequent Versions**: Versions 2 and above must include a fenced unified diff block containing `--- ` and `+++ ` file headers detailing changes from the preceding version [packages/cli/src/lib/blueprint-index.ts:100-115]().

Diagram: "Blueprint Upgrade Flow and Code Entity Synchronization"
```mermaid
graph TD
  subgraph "Code Entity Space"
    A["LocalFile src/sandboxes/boxd.ts"] -->|Reads Marker| B["Marker boxd@1"]
  end

  subgraph "Registry Space"
    C["RemoteRegistry sandbox--boxd.md"] -->|Compares Version| D["RegistryVersion 2"]
  end

  subgraph "Validation & Update Pipeline"
    B --> E{VersionMismatch}
    D --> E
    E -->|Yes| F["ValidateBlueprintBody and Extract Unified Diff"]
    F --> G["FlueUpdateAppliesDiffToBoxdTs"]
  end

  style E stroke-dasharray: 5 5
```
Sources: [packages/cli/src/lib/blueprint-index.ts:38-118]()

## CLI Mechanics: `flue add`, `flue update`, and Registry URL

The CLI commands `flue add` and `flue update` interact with blueprints dynamically at runtime:
- **`flue add [<kind> <name|url>]`**: Fetches the blueprint Markdown file from the remote registry. When executed in an AI coding agent session or with `--print`, it outputs the guide content directly to `stdout` [apps/docs/src/content/docs/cli/add.md:13-18](). If a provider documentation URL is provided instead of a name, the CLI retrieves the generic build-from-scratch guide for that kind, embedding the URL as the agent's research starting point [apps/docs/src/content/docs/cli/add.md:22-27]().
- **`flue update`**: Inspects local files for `// flue-blueprint` markers, queries the registry for the latest version and associated upgrade diffs, and guides the coding agent through applying incremental migrations.

### Registry URL Mechanism
Blueprints are fetched from the primary registry endpoint hosted at `https://flueframework.com/cli/blueprints/` [apps/docs/src/content/docs/cli/add.md:17]. For local testing, offline development, or custom enterprise mirrors, this destination can be overridden by configuring the `FLUE_REGISTRY_URL` environment variable.

Sources: [apps/docs/src/content/docs/cli/add.md:13-27](), [packages/cli/src/lib/blueprint-index.ts:1-176]()

## Blueprint Index Generator

The repository maintains an automated build script (`packages/cli/scripts/generate-blueprint-index.ts`) that crawls the `blueprints/` directory, parses frontmatter headers using `parseBlueprintFrontmatter` [packages/cli/src/lib/blueprint-index.ts:120-176](), validates document bodies via `validateBlueprintBody` [packages/cli/src/lib/blueprint-index.ts:38-118](), and compiles a unified JSON manifest. This manifest powers fast catalog lookups and validation checks across the CLI toolchain.

Sources: [packages/cli/src/lib/blueprint-index.ts:38-176]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/aws.md](apps/docs/src/content/docs/ecosystem/deploy/aws.md)
- [apps/docs/src/content/docs/ecosystem/deploy/docker.md](apps/docs/src/content/docs/ecosystem/deploy/docker.md)
- [apps/docs/src/content/docs/ecosystem/deploy/fly.md](apps/docs/src/content/docs/ecosystem/deploy/fly.md)
- [apps/docs/src/content/docs/ecosystem/deploy/railway.md](apps/docs/src/content/docs/ecosystem/deploy/railway.md)
- [apps/docs/src/content/docs/ecosystem/deploy/render.md](apps/docs/src/content/docs/ecosystem/deploy/render.md)
- [apps/docs/src/content/docs/ecosystem/deploy/sst.md](apps/docs/src/content/docs/ecosystem/deploy/sst.md)

</details>



This page provides a high-level overview of deployment options for Flue agents. It covers the primary deployment models (Node.js/containers and Cloudflare Workers), environment configuration, and credential management. Flue is designed to be target-agnostic, allowing the same agent logic to run in local development, CI/CD pipelines, or serverless edge environments.

**Note:** In Flue v2.0, all builds use `vite build` (which consumes the `flue()` plugin). The previous `flue build` command has been removed [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12]()

## Deployment Models

Flue agents can be deployed in two fundamentally different runtime environments. The runtime uses the Durable Streams (DS) protocol for event consumption, and agent instances are managed as continuing, message-driven entities [apps/docs/src/content/docs/guide/routing.md:108-110](). Containerized platforms (Docker, Render, Fly.io, Railway, AWS, SST) build upon the Node.js target (`dist/server.mjs`) [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-8]().

| Aspect | Node.js & Containers | Cloudflare Workers Deployment |
|--------|----------------------|------------------------------|
| **Execution Environment** | VPS, Docker, Render, Fly.io, Railway, AWS, SST [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-8](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]() | Cloudflare Workers + Durable Objects [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-11]() |
| **Build Tool** | `vite build` → `dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/node.md:124-130]() | `vite build` → `wrangler deploy` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:46-49]() |
| **Sandbox Technology** | `local()` factory or virtual (`just-bash`) [apps/docs/src/content/docs/ecosystem/deploy/node.md:62-62]() | `cloudflareSandbox()` or virtual [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26]() |
| **Persistence** | `PersistenceAdapter` (`src/db.ts` / Postgres) [apps/docs/src/content/docs/ecosystem/deploy/node.md:120-120]() | Durable Object SQLite (built-in) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:106-109]() |
| **Routing** | Explicit via `src/app.ts` [apps/docs/src/content/docs/ecosystem/deploy/node.md:64-78]() | Explicit via `src/app.ts` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:71-86]() |
| **Recovery** | `db.ts` reconciliation [apps/docs/src/content/docs/ecosystem/deploy/node.md:120-120]() | Native Fiber recovery (Agents SDK) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26]() |

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-132](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:7-109](), [apps/docs/src/content/docs/guide/routing.md:108-110](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]()

## Deployment Architecture

The following diagram illustrates how the Vite build system bridges "Natural Language Space" (instructions and skills) to "Code Entity Space" (the generated server and runtime entities).

### Deployment Logic Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        AM[""use agent" Modules"]
        SKILLS["SKILL.md Files"]
        ROLES["roles/*.md"]
    end
    
    subgraph "Code Entity Space (Build Time)"
        VITE["Vite + @flue/vite plugin"]
        SCAN["scanAgents()"]
        TARGET_NODE["Node Target (default)"]
        TARGET_CF["Cloudflare Target (auto-detected)"]
    end

    subgraph "Code Entity Space (Runtime)"
        SERVER_MJS["dist/server.mjs (Node/Hono)"]
        APP_MJS["dist/app.mjs (Library Chunk)"]
        WRANGLER["Wrangler (Cloudflare Worker)"]
        DO_CLASS["FluePascalNameAgent (Durable Object)"]
        SDK["@flue/sdk (Conversation Client)"]
    end
    
    AM --> SCAN
    SKILLS --> VITE
    ROLES --> VITE
    
    SCAN --> VITE
    VITE --> TARGET_NODE
    VITE --> TARGET_CF
    
    TARGET_NODE --> SERVER_MJS
    TARGET_NODE --> APP_MJS
    TARGET_CF --> WRANGLER
    
    WRANGLER --> DO_CLASS
    SERVER_MJS --> SDK
    WRANGLER --> SDK
```

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:11-12](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:124-132](), [apps/docs/src/content/docs/guide/building-agents.md:83-95]()

## Prerequisites

### LLM Provider Credentials

At least one LLM provider API key is required. Flue looks for standard environment variables based on the provider requested in `useModel()` [apps/docs/src/content/docs/guide/models.md:23-23]().

| Provider | Environment Variable |
|----------|---------------------|
| Anthropic | `ANTHROPIC_API_KEY` [apps/docs/src/content/docs/ecosystem/deploy/render.md:43-43]() |
| OpenAI | `OPENAI_API_KEY` [apps/docs/src/content/docs/ecosystem/deploy/node.md:89-89]() |
| Google | `GOOGLE_API_KEY` |
| Cloudflare | (No key needed for Workers AI via `cloudflare/` models) [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:53-53]() |

Sources: [apps/docs/src/content/docs/guide/models.md:32-53](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:83-95](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:53-53]()

### Project Layout

Flue follows a strict waterfall resolution for the source directory: `.flue/`, then `src/`, then the project root [apps/docs/src/content/docs/guide/project-layout.md:61-67]().

```mermaid
graph LR
    APP["src/app.ts (Required)"]
    DB["src/db.ts (Optional Node DB)"]
    CF["src/cloudflare.ts (Optional CF)"]
    AGENTS["src/agents/*.ts ('use agent')"]

    APP --> AGENTS
    DB -.-> APP
    CF -.-> APP
```

Sources: [apps/docs/src/content/docs/guide/project-layout.md:9-25](), [apps/docs/src/content/docs/guide/routing.md:9-11]()

## Sandbox Selection

The `useSandbox()` hook determines the execution environment [apps/docs/src/content/docs/guide/building-agents.md:56-56]().

### Sandbox-to-Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        INST["Agent Instructions"]
    end

    subgraph "Code Entity Space"
        UA["'use agent' Function"]
        S_VIRT["Virtual (just-bash)"]
        S_LOCAL["local() (@flue/runtime/node)"]
        S_SHELL["cloudflareSandbox() (@flue/runtime/cloudflare)"]
    end

    INST --> UA
    UA -- "useSandbox(local())" --> S_LOCAL
    UA -- "useSandbox(cloudflareSandbox())" --> S_SHELL
    UA -- "(omit)" --> S_VIRT
```

| Sandbox Type | Configuration | Behavior |
|--------------|---------------|----------|
| **Virtual** | `omit useSandbox()` | Default. In-memory filesystem via `just-bash` [apps/docs/src/content/docs/ecosystem/deploy/node.md:62-62](). |
| **Local** | `useSandbox(local())` | Binds to host FS/Shell. Node.js only [apps/docs/src/content/docs/guide/building-agents.md:72-72](). |
| **Cloudflare**| `useSandbox(cloudflareSandbox())`| Durable Object shell with R2 persistence [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26](). |

Sources: [apps/docs/src/content/docs/guide/building-agents.md:64-77](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:62-62](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:26-26]()

## Environment Variables and Secrets

### Node.js & Containers
`vite dev` and `flue run` load `.env` values automatically [apps/docs/src/content/docs/ecosystem/deploy/node.md:99-99](). In production (Docker, Render, Fly.io, Railway, AWS, SST), `dist/server.mjs` reads the environment supplied at startup and does not load `.env` files directly [apps/docs/src/content/docs/ecosystem/deploy/node.md:132-132](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:37-39](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:51-51]().

### Cloudflare Workers
Secrets are managed via `wrangler secret put` or `.dev.vars` for local development [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:111-121](). Durable Object classes are generated per agent, and migrations must be declared in `wrangler.jsonc` [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:91-101]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:91-121](), [apps/docs/src/content/docs/ecosystem/deploy/node.md:99-132](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:37-39](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:51-51]()

## Next Steps

This is a parent page. For detailed implementation guides, refer to the following child pages:

- **[Node.js Deployment](#7.1)**: Using `vite build` for VPS, Docker, Render, Fly.io, Railway, AWS, or SST. Covers `dist/server.mjs`, the `/health` endpoint, and `PersistenceAdapter` configuration in `db.ts` [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-11]() [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9]() [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]().
- **[Cloudflare Workers Deployment](#7.2)**: Deploying with Durable Objects and the Cloudflare Agents SDK. Covers `wrangler.jsonc` migrations, `cloudflareBindingProvider()`, and `extend()` for Sentry [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:3-12]().
- **[CI/CD & Other Deployments](#7.3)**: Running one-shot agents in GitHub Actions/GitLab CI using `flue run`. Covers automated dispatch patterns and pipeline integration [apps/docs/src/content/docs/guide/workflows.md:24-37]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-11](), [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:3-12](), [apps/docs/src/content/docs/guide/workflows.md:24-37](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-8]()

---

# Page: Node.js Deployment

# Node.js Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/deploy/aws.md](apps/docs/src/content/docs/ecosystem/deploy/aws.md)
- [apps/docs/src/content/docs/ecosystem/deploy/docker.md](apps/docs/src/content/docs/ecosystem/deploy/docker.md)
- [apps/docs/src/content/docs/ecosystem/deploy/fly.md](apps/docs/src/content/docs/ecosystem/deploy/fly.md)
- [apps/docs/src/content/docs/ecosystem/deploy/railway.md](apps/docs/src/content/docs/ecosystem/deploy/railway.md)
- [apps/docs/src/content/docs/ecosystem/deploy/render.md](apps/docs/src/content/docs/ecosystem/deploy/render.md)
- [apps/docs/src/content/docs/ecosystem/deploy/sst.md](apps/docs/src/content/docs/ecosystem/deploy/sst.md)
- [examples/assistant/Dockerfile](examples/assistant/Dockerfile)
- [examples/assistant/src/agents/assistant.ts](examples/assistant/src/agents/assistant.ts)

</details>



This page covers deploying Flue agents as a long-running Node.js HTTP server using the `@flue/vite` plugin and `@flue/runtime` [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-12](). This target is optimized for production environments such as Docker containers, Railway, Fly.io, Render, AWS, and traditional Virtual Private Servers (VPS) where a persistent Node.js process is available [apps/docs/src/content/docs/ecosystem/deploy/node.md:7-9]().

## Overview and Build Artifacts

When building for Node.js using Vite, the compilation step generates two primary artifacts in the `dist/` directory [apps/docs/src/content/docs/ecosystem/deploy/node.md:12-13]():
1. **`dist/server.mjs`**: A self-starting execution entry point that initializes the Flue runtime, binds to a network port, and listens for inbound HTTP requests [apps/docs/src/content/docs/ecosystem/deploy/node.md:127-132](). By default, it listens on port `3000`, which can be overridden via the `PORT` environment variable [apps/docs/src/content/docs/ecosystem/deploy/node.md:132-133]().
2. **`dist/app.mjs`**: A non-listening router chunk containing the application logic, suitable for embedding into custom Hono or Node.js application servers [apps/docs/src/content/docs/ecosystem/deploy/node.md:134-135]().

The build command compiles your source modules—scanned via the `flue()` Vite plugin—and externalizes workspace dependencies so that production environments can resolve packages correctly via `node_modules` [apps/docs/src/content/docs/ecosystem/deploy/node.md:21-29]().

Diagram: Build Pipeline to Runtime Artifacts
```mermaid
graph TD
    SourceFiles["Source Files ('use agent', src/app.ts)"]
    ViteBuild["npx vite build"]
    DistServer["dist/server.mjs"]
    DistApp["dist/app.mjs"]
    NodeRuntime["Node.js HTTP Server (node dist/server.mjs)"]

    SourceFiles --> ViteBuild
    ViteBuild --> DistServer
    ViteBuild --> DistApp
    DistServer --> NodeRuntime
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:11-35]()

## Environment Variables and Loading

During development (`vite dev`), Flue automatically loads environment variables from `.env`, `.env.local`, `.env.development`, and `.env.production` files [apps/docs/src/content/docs/ecosystem/deploy/node.md:98-103](). 

In production, the built server reads from the host environment (`process.env`). Shell-exported environment variables and platform secret stores always take precedence over static files [apps/docs/src/content/docs/ecosystem/deploy/render.md:37-39](). Critical variables include provider authentication keys (such as `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`), optional model identifiers (`MODEL_SPECIFIER`), and database connection strings (`DATABASE_URL`) [apps/docs/src/content/docs/ecosystem/deploy/render.md:41-45]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:98-103](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:37-56]()

## Persistence via `db.ts`

By default, the Node.js runtime maintains canonical agent conversations and accepted submission states in process-local memory, which are lost upon process restart [apps/docs/src/content/docs/ecosystem/deploy/render.md:60-61](). For production durability, Flue discovers an optional `src/db.ts` file at build time and wires a `PersistenceAdapter` into the runtime server [apps/docs/src/content/docs/ecosystem/deploy/render.md:120]().

Common production adapters include `@flue/postgres` for PostgreSQL databases and built-in SQLite configurations [apps/docs/src/content/docs/guide/project-layout.md:51-58](). The adapter handles schema migrations, conversation streaming state, and durable submission outboxes [apps/docs/src/content/docs/ecosystem/deploy/render.md:120]().

Diagram: Persistence Wiring Architecture
```mermaid
graph LR
    subgraph "Code Entity Space"
        App["src/app.ts"]
        DbConfig["src/db.ts"]
        AdapterInstance["postgres() adapter"]
    end

    subgraph "Storage Space"
        PostgresPool["pg.Pool (DATABASE_URL)"]
        Database["PostgreSQL / SQLite Storage"]
    end

    App -->|Wires at build| DbConfig
    DbConfig --> AdapterInstance
    AdapterInstance --> PostgresPool
    PostgresPool --> Database
```
Sources: [apps/docs/src/content/docs/guide/project-layout.md:51-58](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:78-120]()

## Server Architecture and `/health` Endpoint

The generated server is powered by [Hono](https://hono.dev/) and mounts agents explicitly using `createAgentRouter()` within `src/app.ts` [apps/docs/src/content/docs/guide/routing.md:13-47](). 

Flue does not automatically generate a `/health` endpoint [apps/docs/src/content/docs/ecosystem/deploy/render.md:124](). Cloud platforms and container orchestrators often require a liveness or health check route. You must define this route explicitly in `app.ts`:

```typescript
// Example conceptual route mapping in src/app.ts
app.get('/health', (c) => c.text('OK'));
```

Sources: [apps/docs/src/content/docs/ecosystem/deploy/render.md:122-125]()

## Deployment Platforms

### Docker
Containerizing a Flue application utilizes a multi-stage Dockerfile to compile assets and strip devDependencies in the production container stage [apps/docs/src/content/docs/ecosystem/deploy/docker.md:13-37](). The server should be run with an init process (`--init`) to ensure `SIGTERM` signals correctly propagate for graceful stream teardowns [apps/docs/src/content/docs/ecosystem/deploy/docker.md:39-40]().

```dockerfile
FROM node:22-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npx vite build

FROM node:22-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package*.json ./
RUN npm ci --omit=dev
COPY --from=build /app/dist ./dist
USER node
ENV PORT=8080
EXPOSE 8080
CMD ["node", "dist/server.mjs"]
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/docker.md:15-35]()

### Railway, Fly.io, and Render
Flue Node servers deploy seamlessly as long-running web services on platforms like Railway, Fly.io, and Render [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-9](), [apps/docs/src/content/docs/ecosystem/deploy/railway.md:7-9](). 
* **Build Command**: `npm ci && npx vite build` [apps/docs/src/content/docs/ecosystem/deploy/render.md:21]()
* **Start Command**: `node dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/render.md:22]()
* **Port Binding**: Ensure `PORT` is left unmanaged or mapped to the platform's expected inbound port (e.g., `8080`), allowing Flue to bind correctly [apps/docs/src/content/docs/ecosystem/deploy/railway.md:52]().
* **Scaling**: Because conversation streams and in-flight SSE connections rely on persistent process state or single-owner routing, auto-scaling to zero should be disabled (`auto_stop_machines = "off"` on Fly.io) [apps/docs/src/content/docs/ecosystem/deploy/fly.md:31-47]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-35](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:28-48](), [apps/docs/src/content/docs/ecosystem/deploy/railway.md:13-17]()

### AWS & SST
On AWS, the Flue Docker image can be deployed via Amazon ECS (Express Mode or Fargate) or packaged through SST (`sst.aws.Service`) as an always-on container service behind an Application Load Balancer [apps/docs/src/content/docs/ecosystem/deploy/aws.md:26-40](), [apps/docs/src/content/docs/ecosystem/deploy/sst.md:7-8](). Health check paths must target an explicitly created `/health` route, and target group idle timeouts should be extended to accommodate long-lived streaming responses [apps/docs/src/content/docs/ecosystem/deploy/aws.md:38-50]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/aws.md:26-50](), [apps/docs/src/content/docs/ecosystem/deploy/sst.md:7-39]()

### VPS
For traditional VPS deployments, the server can be managed via process managers like `pm2` or structured as a native `systemd` service executing `node dist/server.mjs` with an accompanying environment file [apps/docs/src/content/docs/ecosystem/deploy/aws.md:65-76]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/aws.md:65-76]()

Sources: [apps/docs/src/content/docs/ecosystem/deploy/node.md:1-135](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:1-125](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:1-110](), [apps/docs/src/content/docs/ecosystem/deploy/docker.md:1-93](), [apps/docs/src/content/docs/ecosystem/deploy/railway.md:1-108](), [apps/docs/src/content/docs/ecosystem/deploy/sst.md:1-129](), [apps/docs/src/content/docs/ecosystem/deploy/aws.md:1-126]()

---

# Page: Cloudflare Workers Deployment

# Cloudflare Workers Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/www/wrangler.jsonc](apps/www/wrangler.jsonc)
- [examples/assistant/package.json](examples/assistant/package.json)
- [examples/assistant/wrangler.jsonc](examples/assistant/wrangler.jsonc)
- [examples/cloudflare/README.md](examples/cloudflare/README.md)
- [examples/cloudflare/package.json](examples/cloudflare/package.json)
- [examples/cloudflare/wrangler.jsonc](examples/cloudflare/wrangler.jsonc)
- [packages/runtime/src/cloudflare/extension.ts](packages/runtime/src/cloudflare/extension.ts)
- [packages/runtime/src/cloudflare/index.ts](packages/runtime/src/cloudflare/index.ts)

</details>



This document provides a technical guide for deploying Flue agents to Cloudflare Workers. It covers plugin ordering, `wrangler.jsonc` configuration, Durable Object (DO) bindings, schema migrations, compatibility flags, wrangler deployment, and Cloudflare-specific APIs including sandboxing, AI bindings, extensions, and Cron Triggers.

## Deployment Architecture & Build Pipeline

Cloudflare deployment utilizes the `flue()` Vite plugin combined with the official `@cloudflare/vite-plugin` [examples/cloudflare/README.md:8-10](). The `flue()` plugin must be ordered before the Cloudflare plugin in `vite.config.ts` to properly prepare the generated Worker entry and merged wrangler configuration [examples/cloudflare/README.md:8-10]().

### System Component Mapping

The following diagram maps high-level infrastructure components to their concrete codebase entities within `@flue/runtime` and `@flue/vite`.

```mermaid
graph TB
    subgraph "Cloudflare Infrastructure"
        WORKER["WorkerEntrypoint<br/>virtual:flue/worker"]
        DO_AGENT["DurableObject<br/>Flue<PascalName>Agent"]
        DO_SANDBOX["Workspace<br/>@cloudflare/sandbox"]
        R2["R2Bucket<br/>KNOWLEDGE_BASE"]
        SQLITE["DurableStorage<br/>DO_SQLite"]
    end
    
    subgraph "Code Entity Space (@flue/runtime)"
        HARNESS["FlueHarness<br/>SessionEngine"]
        CTX["CloudflareContext<br/>getCloudflareContext()"]
        SANDBOX["SandboxFactory<br/>cloudflareSandbox()"]
        DISPATCH["Dispatcher<br/>dispatch()"]
    end

    WORKER -->|routesTo| DO_AGENT
    DO_AGENT -->|instantiates| HARNESS
    DO_AGENT -->|provides| CTX
    DO_AGENT -->|handles| DISPATCH
    HARNESS -->|persistsTo| SQLITE
    HARNESS -->|executesIn| SANDBOX
    
    SANDBOX -.->|mounts| R2
    SANDBOX -.->|shell| DO_SANDBOX
```
Sources: [packages/runtime/src/cloudflare/index.ts:24-34](), [packages/runtime/src/cloudflare/extension.ts:55-65](), [examples/cloudflare/README.md:8-12]()

### Build Pipeline Lifecycle

```mermaid
graph LR
    SCAN["SourceScan<br/>'use agent'"] --> GEN["DurableObjectGen<br/>Flue<PascalName>Agent"]
    GEN --> MERGE["WranglerMerge<br/>flueWorkerConfig()"]
    MERGE --> BUILD["ViteBuild<br/>dist/worker.js"]
    
    subgraph "Code Entities"
        SCAN -->|reads| AGENT_MOD["AgentModule"]
        GEN -->|emits| DO_CLASSES["GeneratedClasses"]
        MERGE -->|updates| WRANGLER["wrangler.jsonc"]
    end
```
Sources: [examples/cloudflare/README.md:8-10](), [examples/cloudflare/wrangler.jsonc:1-31]()

## Durable Object Bindings & Migrations

The user owns `wrangler.jsonc`, while Flue contributes necessary Durable Object bindings in memory during the build [examples/cloudflare/wrangler.jsonc:1-6](). 

### Compatibility Settings
*   **`compatibility_flags`**: Must include `"nodejs_compat"` to support Node.js standard modules required by the runtime [examples/cloudflare/wrangler.jsonc:9-12]().
*   **`compatibility_date`**: Must be set to a recent date (e.g., `"2026-06-01"`) [examples/cloudflare/wrangler.jsonc:9-9]().
*   **Experimental Flags**: Features like the worker-shell backend require the `"experimental"` compatibility flag [examples/cloudflare/wrangler.jsonc:9-12]().

### SQLite Migrations
Every agent function discovered during the build maps to a generated SQLite Durable Object class named `Flue<PascalName>Agent` [examples/cloudflare/wrangler.jsonc:13-31](). Developers must declare explicit migrations in `wrangler.jsonc` when introducing or renaming agents:

```jsonc
{
  "migrations": [
    {
      "tag": "flue-class-FlueWithCloudflareBindingAgent",
      "new_sqlite_classes": ["FlueWithCloudflareBindingAgent"]
    }
  ]
}
```
Sources: [examples/assistant/wrangler.jsonc:19-42](), [examples/cloudflare/wrangler.jsonc:13-31]()

## Cloudflare-Specific APIs & Extensions

The runtime exposes Cloudflare-specific authoring surfaces via `@flue/runtime/cloudflare` [packages/runtime/src/cloudflare/index.ts:1-36]().

### Extension API (`extend`)
The `extend()` helper allows wrapping generated Durable Object classes with infrastructure wrappers (such as Sentry or custom lifecycle hooks) [packages/runtime/src/cloudflare/extension.ts:77-94]() without violating the strict type contracts required by `GeneratedDurableObjectClass` [packages/runtime/src/cloudflare/extension.ts:55-59]().

```ts
import { extend } from '@flue/runtime/cloudflare';
```
*   `base`: Modifies the base class constructor before subclassing [packages/runtime/src/cloudflare/extension.ts:60-61]().
*   `wrap`: Wraps the final generated Durable Object class [packages/runtime/src/cloudflare/extension.ts:62-64]().
*   `resolveCloudflareExtension()` validates user-provided extension objects at runtime [packages/runtime/src/cloudflare/extension.ts:96-124]().

### Sandboxing & Context
*   **`cloudflareSandbox()`**: Wraps Cloudflare workspace/container environments for isolated code execution [packages/runtime/src/cloudflare/index.ts:24-25]().
*   **`getCloudflareContext()`**: Accesses environment bindings and request context inside execution contexts [packages/runtime/src/cloudflare/index.ts:26-27]().
*   **Workers AI Binding**: Accessible via `@flue/runtime/cloudflare/workers-ai` to route model inferences directly through `env.AI` without external API keys [packages/runtime/src/cloudflare/index.ts:37-40](), [examples/cloudflare/wrangler.jsonc:32-34]().

Sources: [packages/runtime/src/cloudflare/index.ts:1-40](), [packages/runtime/src/cloudflare/extension.ts:55-124]()

## Scheduling, Cron Triggers & Entrypoints

Flue agents deployed to Cloudflare can be invoked via HTTP routes defined in `src/app.ts` [examples/cloudflare/README.md:8-12]() or through Cloudflare Cron Triggers.

*   **`src/cloudflare.ts`**: An optional Cloudflare-specific entrypoint used for defining worker-level event handlers like `scheduled()` for Cron Triggers.
*   **`wrangler.jsonc` bindings**: Bindings for R2 buckets (`r2_buckets`), AI bindings (`ai`), and Worker Loaders (`worker_loaders`) configure the runtime environment available to agents [examples/cloudflare/wrangler.jsonc:32-53]().

Sources: [examples/cloudflare/README.md:1-119](), [examples/cloudflare/wrangler.jsonc:1-54]()

---

# Page: CI/CD & Other Deployments

# CI/CD & Other Deployments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flue/agents/pr-redirect.ts](.flue/agents/pr-redirect.ts)
- [.flue/lib/github.ts](.flue/lib/github.ts)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/01-bug-report.md](.github/ISSUE_TEMPLATE/01-bug-report.md)
- [.github/workflows/approve-contributor.yml](.github/workflows/approve-contributor.yml)
- [.github/workflows/pr-redirect.yml](.github/workflows/pr-redirect.yml)
- [apps/docs/src/content/docs/ecosystem/deploy/aws.md](apps/docs/src/content/docs/ecosystem/deploy/aws.md)
- [apps/docs/src/content/docs/ecosystem/deploy/docker.md](apps/docs/src/content/docs/ecosystem/deploy/docker.md)
- [apps/docs/src/content/docs/ecosystem/deploy/fly.md](apps/docs/src/content/docs/ecosystem/deploy/fly.md)
- [apps/docs/src/content/docs/ecosystem/deploy/railway.md](apps/docs/src/content/docs/ecosystem/deploy/railway.md)
- [apps/docs/src/content/docs/ecosystem/deploy/render.md](apps/docs/src/content/docs/ecosystem/deploy/render.md)
- [apps/docs/src/content/docs/ecosystem/deploy/sst.md](apps/docs/src/content/docs/ecosystem/deploy/sst.md)

</details>



This page documents deployment strategies for Flue agents, covering CI/CD pipelines (GitHub Actions and GitLab CI), one-shot execution via `flue run`, sandbox isolation, and managed hosting platforms (Render, AWS, Fly.io, Railway, and SST). It focuses on the v2.x architecture where `vite build` replaces legacy CLI commands and agents are defined as plain functions marked with the `use agent` directive.

---

## Overview & Execution Models

Flue agents support two primary execution targets depending on whether the application functions as a persistent HTTP service or an event-driven background process:

1. **Persistent Services**: Long-running Node.js web services (`node dist/server.mjs`) or Cloudflare Workers that maintain session state, accept incoming webhooks, and stream conversation responses over HTTP.
2. **One-shot CLI Agents**: Transient processes invoked via CI/CD hooks, scheduled tasks, or infrastructure triggers using the `flue run` command [apps/docs/src/content/docs/cli/run.md:13-16]().

### CI/CD vs. Persistent Web Service

| Feature | CI/CD (One-shot Agent) | Web Service (Persistent) |
| :--- | :--- | :--- |
| **Command / Entrypoint** | `flue run <agent-path>` | `node dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-22]() |
| **Sandbox Environment** | `local()` (Host FS/Shell with allowlist) | Containerized or `local()` |
| **State Persistence** | SQLite (local file) or stateless | Postgres (`db.ts`), Libsql, or KV |
| **Invocation Source** | GitHub workflow / Cron / CLI | HTTP router (`createAgentRouter()`) |

Sources: [apps/docs/src/content/docs/cli/run.md:13-16](), [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-22]()

---

## CI/CD Pipeline & Privilege Separation

### GitHub Actions Integration

CI environments frequently execute maintenance agents using `flue run` [apps/docs/src/content/docs/cli/run.md:13-16](). For instance, the repository uses a nightly workflow that triggers the `PrRedirect` agent defined in `.flue/agents/pr-redirect.ts` to process incoming pull requests [.github/workflows/pr-redirect.yml:19-23]().

```yaml
# .github/workflows/pr-redirect.yml snippet
- name: Run pr-redirect agent
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    FREDKBOT_GITHUB_TOKEN: ${{ secrets.FREDKBOT_GITHUB_TOKEN }}
    ANTHROPIC_API_KEY: ${{ secrets.CI_ANTHROPIC_API_KEY }}
  run: |
    node packages/cli/bin/flue.mjs run .flue/agents/pr-redirect.ts \
      --id "pr-redirect-${{ github.event.pull_request.number }}" \
      --message "Redirect PR #${{ github.event.pull_request.number }}"
```
Sources: [.github/workflows/pr-redirect.yml:170-177]()

### Security & Token Isolation

When agents execute shell commands or interact with external APIs inside CI sandboxes, strict privilege separation protects against prompt injection. 

1. **Low-Privilege Sandbox (`useSandbox`)**: The agent uses `useSandbox(local({ env: { GH_TOKEN: ghToken } }))` to pass only read-only tokens into the shell [.flue/agents/pr-redirect.ts:77]().
2. **High-Privilege Deterministic Phase**: Mutation tasks (such as creating issues or closing PRs via `lib/github.ts`) bypass the LLM and execute plain TypeScript code using a privileged secret (`FREDKBOT_GITHUB_TOKEN`) that is never exposed to the sandbox environment [.flue/agents/pr-redirect.ts:151-154]().

Diagram: CI Agent Security Architecture (Code Entity Space)
```mermaid
graph TD
    CLI["flue.mjs (CLI Entry)"] --> AgentFn["PrRedirect() (.flue/agents/pr-redirect.ts)"]
    AgentFn -->|"useSandbox(local())"| SandboxEnv["SessionEnv (Sandbox Allowlist)"]
    SandboxEnv --> ReadToken["Read-only GITHUB_TOKEN"]
    AgentFn -->|"redirect_pr tool()"| ToolRun["run({ harness, data })"]
    ToolRun --> LLMPhase["LLM Classification / Search"]
    ToolRun --> DeterministicPhase["Deterministic Mutation Phase"]
    DeterministicPhase --> GithubLib["lib/github.ts"]
    GithubLib --> WriteToken["FREDKBOT_GITHUB_TOKEN (Privileged)"]
```
Sources: [.github/workflows/pr-redirect.yml:170-177](), [.flue/agents/pr-redirect.ts:66-78](), [.flue/lib/github.ts:17-25]()

---

## Managed Node.js Deployments

Flue's Node.js build target produces a standalone HTTP server (`dist/server.mjs`) compiled via `vite build` (using the `flue()` plugin) [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-9]().

### Render
* **Build Command**: `npm ci && npx vite build` [apps/docs/src/content/docs/ecosystem/deploy/render.md:21]()
* **Start Command**: `node dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/render.md:22]()
* **Persistence**: Wire a Render Postgres database via `fromDatabase` in `render.yaml` [apps/docs/src/content/docs/ecosystem/deploy/render.md:78-81]() and implement `src/db.ts` using `@flue/postgres` [apps/docs/src/content/docs/ecosystem/deploy/render.md:92-98]().
* **Health Checks**: Configure `healthCheckPath: /health` and ensure a matching route is mounted in `app.ts` [apps/docs/src/content/docs/ecosystem/deploy/render.md:23-31]().

### AWS (ECS & Fargate)
* **Packaging**: Build the container image using the multi-stage `Dockerfile` and push it to [Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/) [apps/docs/src/content/docs/ecosystem/deploy/aws.md:9-18]().
* **Orchestration**: Deploy using [Amazon ECS Express Mode](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-overview.html) with `--health-check-path /health` and `--scaling-target` keeping `minTaskCount >= 1` [apps/docs/src/content/docs/ecosystem/deploy/aws.md:26-48]().
* **Persistence & Networking**: Use RDS Postgres for multi-task state sharing. Ensure the Application Load Balancer (ALB) idle timeout is increased to accommodate long-lived SSE/long-poll conversation streams [apps/docs/src/content/docs/ecosystem/deploy/aws.md:50-51]().

### Railway, Fly.io, and SST
* **Railway**: Uses Railpack to auto-detect Node projects. Configure `railway.json` with `buildCommand: npm ci && npx vite build` and `startCommand: node dist/server.mjs` [apps/docs/src/content/docs/ecosystem/deploy/railway.md:13-34]().
* **Fly.io**: Deploy via Fly Machines using a root `Dockerfile`. Set `auto_stop_machines = "off"` in `fly.toml` to prevent dropping active streaming connections [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-31]().
* **SST**: Uses `sst.aws.Service` to run Fargate tasks behind a load balancer, wiring secrets via `sst.Secret` and database components via `sst.aws.Postgres` [apps/docs/src/content/docs/ecosystem/deploy/sst.md:7-91]().

Sources: [apps/docs/src/content/docs/ecosystem/deploy/render.md:7-98](), [apps/docs/src/content/docs/ecosystem/deploy/aws.md:9-51](), [apps/docs/src/content/docs/ecosystem/deploy/railway.md:13-34](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:7-31](), [apps/docs/src/content/docs/ecosystem/deploy/sst.md:7-91]()

---

## Deployment & Execution Patterns

### Docker Multi-Stage Build
A standard production image compiles the application in a build stage and strips out development dependencies (`vite`, `@flue/vite`) in the runtime stage using `--omit=dev`.

```dockerfile
# Dockerfile snippet
FROM node:22-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npx vite build

FROM node:22-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY --from=build /app/dist ./dist
USER node
ENV PORT=8080
EXPOSE 8080
CMD ["node", "dist/server.mjs"]
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/docker.md:15-35]()

### Dispatch-only Agents
Agents that do not require an external web hook or client-facing HTTP mount can be operated strictly as background workers. By omitting `createAgentRouter()` for a specific module in `app.ts`, the agent exposes no public network surface and responds exclusively to programmatic `dispatch()` calls or `flue run` CLI executions.

### Scheduled Agents
Background automation (such as daily reporting or periodic queue sweeps) can be driven via in-process schedulers (e.g., `croner`) inside `src/app.ts` invoking `dispatch()`, or via platform cron triggers (Cloudflare Cron Triggers, Railway Cron Schedules, Fly Machines).

Diagram: Scheduled Agent Data Flow (Code Entity Space)
```mermaid
graph LR
    subgraph "Server_Runtime [src/server.mjs]"
        CronTrigger["CronSchedule / Croner"]
        DispatchFn["dispatch(agentModule, { message })"]
        AgentRouter["createAgentRouter() (Optional)"]
    end

    subgraph "Persistence_Layer"
        DBFile["PersistenceAdapter (db.ts)"]
    end

    CronTrigger -->|"Trigger"| DispatchFn
    DispatchFn -->|"Admit Submission"| DBFile
    AgentRouter -->|"HTTP Request"| DispatchFn
```
Sources: [apps/docs/src/content/docs/ecosystem/deploy/railway.md:107-108](), [apps/docs/src/content/docs/ecosystem/deploy/fly.md:103-104]()

---

## Command Reference: flue run

The `flue run` binary is the primary interface for executing one-shot agents in CI pipelines and local scripts [apps/docs/src/content/docs/cli/run.md:13-16]().

| Flag | Type | Description |
| :--- | :--- | :--- |
| `-m, --message` | `string` | The user message submitted to the agent (required) [apps/docs/src/content/docs/cli/run.md:22](). |
| `--id` | `string` | Conversation ID to create or continue (defaults to a generated ULID) [apps/docs/src/content/docs/cli/run.md:26](). |
| `--name` | `string` | Agent identifier when a module defines multiple agents [apps/docs/src/content/docs/cli/run.md:24](). |
| `--data` | `json` | Instance creation payload readable via `useInitialData()` [apps/docs/src/content/docs/cli/run.md:27](). |
| `--uid` | `string` | Continue only the conversation instance with this UID [apps/docs/src/content/docs/cli/run.md:28](). |
| `--new` | `boolean` | Enforce creation only; fails if the conversation ID already exists [apps/docs/src/content/docs/cli/run.md:29](). |
| `--json` | `boolean` | Output a JSON result envelope to `stdout` instead of plain reply text [apps/docs/src/content/docs/cli/run.md:30](). |
| `--env` | `string` | Load a specific `.env` configuration file prior to execution [apps/docs/src/content/docs/cli/run.md:31](). |

Sources: [apps/docs/src/content/docs/cli/run.md:19-31]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/configuration.md](apps/docs/src/content/docs/reference/configuration.md)

</details>



This page provides high-level reference documentation for Flue's core APIs, configuration formats, and the updated v2.0 execution model. It serves as a directory for detailed technical specifications across the runtime, SDK, and build system.

For step-by-step guides on building agents, see [Development Guide](#5). For deployment configurations, see [Deployment](#7). For detailed package internals, see [Core Packages](#3).

## System Architecture Mapping

The following diagrams bridge the gap between Natural Language concepts and the specific Code Entities defined in the `@flue/runtime`, `@flue/vite`, and `@flue/sdk` packages.

### Agent Ingress and Execution Model
This diagram shows how the `'use agent'` directive and explicit routing via `createAgentRouter` in `app.ts` relate to the underlying session management and durable ingress path.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentDef["Agent Function"]
        UserMsg["User Message"]
        Signal["Webhook/Signal"]
        Storage["Persistence"]
        Deadline["Deadline Enforcement"]
    end

    subgraph "Code Entity Space"
        Directive["'use agent' [@flue/vite/agent-scan.ts]"]
        AppRouter["createAgentRouter() [@flue/runtime/routing]"]
        Dispatch["dispatch() [@flue/runtime]"]
        Session["Session [@flue/runtime]"]
        DeliveredMessage["DeliveredMessage [@flue/runtime]"]
        PersistenceAdapter["PersistenceAdapter [@flue/runtime/adapter]"]
        EnforceDeadline["enforce_deadline [@flue/runtime/FlueEvent]"]
        
        Directive --> |"Identifies"| AgentDef
        AppRouter --> |"Mounts"| AgentDef
        Dispatch --> |"Delivers"| DeliveredMessage
        DeliveredMessage --> |"Triggers"| Session
        Session --> |"Persists via"| PersistenceAdapter
        DeliveredMessage --> |"kind: 'user'"| UserMsg
        DeliveredMessage --> |"kind: 'signal'"| Signal
        EnforceDeadline --> |"Force Settles"| Session
    end

    AgentDef -.-> Directive
    Storage -.-> PersistenceAdapter
    Deadline -.-> EnforceDeadline
```
Sources: [README.md:6-31](), [packages/runtime/package.json:21-24]()

### SDK and Client Interaction
This diagram shows how the `@flue/sdk` and `@flue/react` packages materialize conversation state from the Durable Streams protocol for use in frontends.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatHistory["Chat History"]
        LiveStream["Live Updates"]
        UIState["React State"]
    end

    subgraph "Code Entity Space"
        FlueClient["FlueClient [@flue/sdk:14-14]"]
        Snapshot["FlueConversationSnapshot [@flue/sdk:25-27]"]
        Observation["AgentConversationObservation [@flue/sdk:34-37]"]
        UseAgent["useFlueAgent() [@flue/react]"]
        Chunk["ConversationStreamChunk [@flue/sdk:32-32]"]
        
        FlueClient --> |"history()"| Snapshot
        FlueClient --> |"observe()"| Observation
        Observation --> |"Streams"| Chunk
        UseAgent --> |"Wraps"| FlueClient
        UseAgent --> |"Exposes"| UIState
    end

    ChatHistory -.-> Snapshot
    LiveStream -.-> Observation
```
Sources: [packages/sdk/package.json:12-19](), [packages/sdk/src/client.ts:57-98](), [packages/sdk/src/index.ts:25-27]()

## Core Reference Modules

### Example Agents
Flue provides a suite of reference implementations in the `examples/` directory. These demonstrate the v2.0 pattern of plain TypeScript functions with the `'use agent'` directive, routing via `app.ts`, and integration with various platforms.

For details, see [Example Agents](#8.1).
Sources: [README.md:5-32]()

### Configuration Reference
Flue uses a combination of configuration files and environment variables to define the runtime environment, including `flue.config.ts`, `vite.config.ts`, `db.ts`, and `wrangler.jsonc`.

For details, see [Configuration Reference](#8.2).
Sources: [apps/docs/src/content/docs/reference/configuration.md:19-21]()

### Type Definitions
Complete TypeScript type reference across `@flue/runtime`, persistence adapters, `@flue/sdk`, `@flue/react`, and `@flue/vite`.

For details, see [Type Definitions](#8.3).
Sources: [packages/sdk/src/client.ts:47-56]()

### HTTP API & Streaming Protocol
Documentation of the HTTP wire protocol served by `createAgentRouter()`, including durable stream offsets, replay sentinels, and chunk types.

For details, see [HTTP API & Streaming Protocol](#8.4).
Sources: [CHANGELOG.md:18-18]()

## Child Pages

- [Example Agents](#8.1) — Annotated walkthrough of examples/ and the demo/ standalone React chat client.
- [Configuration Reference](#8.2) — Reference for flue.config.ts, vite.config.ts, package.json layout, wrangler.jsonc, .env precedence, db.ts, src/cloudflare.ts, and resolution by consumer.
- [Type Definitions](#8.3) — Complete TypeScript type reference across @flue/runtime, /adapter, @flue/sdk, @flue/react, and @flue/vite.
- [HTTP API & Streaming Protocol](#8.4) — The HTTP wire protocol served by createAgentRouter(), durable stream offsets, replay sentinel, and ConversationStreamChunk types.

---

# Page: Example Agents

# Example Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/src/components/chat/message-list.tsx](demo/src/components/chat/message-list.tsx)
- [examples/assistant/Dockerfile](examples/assistant/Dockerfile)
- [examples/assistant/package.json](examples/assistant/package.json)
- [examples/assistant/src/agents/assistant.ts](examples/assistant/src/agents/assistant.ts)
- [examples/braintrust/package.json](examples/braintrust/package.json)
- [examples/cloudflare/package.json](examples/cloudflare/package.json)
- [examples/discord-channel/package.json](examples/discord-channel/package.json)
- [examples/github-channel/package.json](examples/github-channel/package.json)
- [examples/google-chat-channel/package.json](examples/google-chat-channel/package.json)
- [examples/imported-skill/README.md](examples/imported-skill/README.md)
- [examples/imported-skill/tsconfig.json](examples/imported-skill/tsconfig.json)
- [examples/linear-channel/package.json](examples/linear-channel/package.json)
- [examples/messenger-channel/package.json](examples/messenger-channel/package.json)
- [examples/slack-channel/package.json](examples/slack-channel/package.json)
- [examples/teams-channel/package.json](examples/teams-channel/package.json)
- [examples/telegram-channel/package.json](examples/telegram-channel/package.json)
- [examples/twilio-channel/package.json](examples/twilio-channel/package.json)
- [examples/whatsapp-channel/package.json](examples/whatsapp-channel/package.json)

</details>



This page provides an annotated walkthrough of the example agents included in the Flue repository. These examples demonstrate the range of agent capabilities, from simple shell-driven prompts to complex multi-agent delegation, Cloudflare Workers deployment, and observability integrations.

Following the v2.0 model, all examples use the `'use agent'` directive and plain TypeScript functions instead of `defineAgent`. Routing is explicitly handled in `app.ts` using `createAgentRouter()`.

---

## Hello World (Basic Agent & Routing)

The `examples/hello-world` project is the canonical starting point. It demonstrates the core formula: **Agent = Function + Hooks + Harness**.

### Explicit Routing in app.ts

In Flue v2.0, `app.ts` serves as the application's explicit route map. Agents are imported as functions and mounted using `createAgentRouter`.

Title: "Agent Routing Architecture"
```mermaid
graph TD
    subgraph "Entry Point: src/app.ts"
        HonoApp["Hono Instance"]
        RouterHello["createAgentRouter(Hello)"]
        RouterWithTools["createAgentRouter(WithTools)"]
        RouterCompactionTest["createAgentRouter(CompactionTest)"]
        RouterFsSurfaceTest["createAgentRouter(FsSurfaceTest)"]
        RouterFsTest["createAgentRouter(FsTest)"]
        RouterLocalEnvSmoke["createAgentRouter(LocalEnvSmoke)"]
        RouterSessionTest["createAgentRouter(SessionTest)"]
        RouterWithAbort["createAgentRouter(WithAbort)"]
        RouterWithImage["createAgentRouter(WithImage)"]
        RouterWithRegisteredProvider["createAgentRouter(WithRegisteredProvider)"]
        RouterWithRequest["createAgentRouter(WithRequest)"]
        RouterWithSandbox["createAgentRouter(WithSandbox)"]
        RouterWithSkill["createAgentRouter(WithSkill)"]
        RouterWithSubagent["createAgentRouter(WithSubagent)"]
        RouterWithThinking["createAgentRouter(WithThinking)"]
    end

    subgraph "Agent Functions: src/agents/*.ts"
        Hello["function Hello() { 'use agent'; ... }"]
        WithTools["function WithTools() { 'use agent'; ... }"]
        CompactionTest["function CompactionTest() { 'use agent'; ... }"]
        FsSurfaceTest["function FsSurfaceTest() { 'use agent'; ... }"]
        FsTest["function FsTest() { 'use agent'; ... }"]
        LocalEnvSmoke["function LocalEnvSmoke() { 'use agent'; ... }"]
        SessionTest["function SessionTest() { 'use agent'; ... }"]
        WithAbort["function WithAbort() { 'use agent'; ... }"]
        WithImage["function WithImage() { 'use agent'; ... }"]
        WithRegisteredProvider["function WithRegisteredProvider() { 'use agent'; ... }"]
        WithRequest["function WithRequest() { 'use agent'; ... }"]
        WithSandbox["function WithSandbox() { 'use agent'; ... }"]
        WithSkill["function WithSkill() { 'use agent'; ... }"]
        WithSubagent["function WithSubagent() { 'use agent'; ... }"]
        WithThinking["function WithThinking() { 'use agent'; ... }"]
    end

    HonoApp -->| "app.route('/agents/hello', ...)" | RouterHello
    HonoApp -->| "app.route('/agents/with-tools', ...)" | RouterWithTools
    HonoApp -->| "app.route('/agents/compaction-test', ...)" | RouterCompactionTest
    HonoApp -->| "app.route('/agents/fs-surface-test', ...)" | RouterFsSurfaceTest
    HonoApp -->| "app.route('/agents/fs-test', ...)" | RouterFsTest
    HonoApp -->| "app.route('/agents/local-env-smoke', ...)" | RouterLocalEnvSmoke
    HonoApp -->| "app.route('/agents/session-test', ...)" | RouterSessionTest
    HonoApp -->| "app.route('/agents/with-abort', ...)" | RouterWithAbort
    HonoApp -->| "app.route('/agents/with-image', ...)" | RouterWithImage
    HonoApp -->| "app.route('/agents/with-registered-provider', ...)" | RouterWithRegisteredProvider
    HonoApp -->| "app.route('/agents/with-request', ...)" | RouterWithRequest
    HonoApp -->| "app.route('/agents/with-sandbox', ...)" | RouterWithSandbox
    HonoApp -->| "app.route('/agents/with-skill', ...)" | RouterWithSkill
    HonoApp -->| "app.route('/agents/with-subagent', ...)" | RouterWithSubagent
    HonoApp -->| "app.route('/agents/with-thinking', ...)" | RouterWithThinking

    RouterHello --> Hello
    RouterWithTools --> WithTools
    RouterCompactionTest --> CompactionTest
    RouterFsSurfaceTest --> FsSurfaceTest
    RouterFsTest --> FsTest
    RouterLocalEnvSmoke --> LocalEnvSmoke
    RouterSessionTest --> SessionTest
    RouterWithAbort --> WithAbort
    RouterWithImage --> WithImage
    RouterWithRegisteredProvider --> WithRegisteredProvider
    RouterWithRequest --> WithRequest
    RouterWithSandbox --> WithSandbox
    RouterWithSkill --> WithSkill
    RouterWithSubagent --> WithSubagent
    RouterWithThinking --> WithThinking
```

**Implementation Details:**
- **Directive**: Every agent file must start with the `'use agent'` directive.
- **Routing**: `app.ts` mounts agents to specific paths, allowing standard Hono middleware to be applied per-route.
- **Hooks**: Agents use hooks like `useModel` to declare their LLM requirements.
- **Providers**: Global LLM providers are registered using `setProvider()`.

Sources: [examples/hello-world/src/app.ts:1-103](), [examples/hello-world/src/agents/session-test.ts:1-9]()

---

## Multi-Turn Assistant (Docker & Sandboxes)

The `examples/assistant` project demonstrates a multi-turn conversation agent designed for task execution within a secure sandbox.

### Sandbox Integration

Title: "Assistant Sandbox Data Flow"
```mermaid
sequenceDiagram
    participant User as "User (via SDK/UI)"
    participant Agent as "Assistant Function"
    participant CF as "Cloudflare Sandbox"
    participant Docker as "Docker Container"

    User->>Agent: "Run 'python3 script.py'"
    Agent->>Agent: "useSandbox(cloudflareSandbox(...))"
    Agent->>CF: "execute command"
    CF->>Docker: "LXC / Container Execution"
    Docker-->>Agent: "{ stdout: 'Result' }"
    Agent-->>User: "Text Reply"
```

**Implementation Details:**
- **Dockerfile**: Defines the environment for the agent, including necessary runtimes like Python [examples/assistant/Dockerfile:1-6]().
- **`useSandbox`**: Connects the agent function to the `cloudflareSandbox` factory, providing a persistent filesystem and shell.
- **Model Selection**: Declares a specific model via `useModel`.
- **Dependencies**: The `package.json` for `examples/assistant` includes `@cloudflare/sandbox` for the sandbox functionality and `@cloudflare/vite-plugin` for Cloudflare Worker deployment [examples/assistant/package.json:6-13]().

Sources: [examples/assistant/Dockerfile:1-6](), [examples/assistant/package.json:1-20]()

---

## SDK Usage (Chat SDK)

The `examples/chat-sdk` project demonstrates how to interact with agents programmatically using `@flue/sdk`.

- **Dependencies**: Shows the minimal set of packages needed for client-side integration.
- **E2E Testing**: Includes examples of how to script agent interactions for end-to-end verification.

Sources: [examples/chat-sdk/package.json:1-27]()

---

## React Chat and Demo Client

The `demo/` directory contains a standalone React 19 application that serves as the reference implementation for a feature-complete Flue chat client. The `examples/react-chat` project provides a minimal example of integrating `@flue/react`.

- **`useFlueAgent`**: The primary hook from `@flue/react` used to manage live conversation state [demo/src/components/chat/message-list.tsx:1-1]().
- **Message Grouping**: Logic to group adjacent messages from the same logical turn and handle "Thinking" states [demo/src/components/chat/message-list.tsx:27-80]().
- **Aborts**: Detects `submission_aborted` advisory messages in the conversation stream to update UI state [demo/src/components/chat/message-list.tsx:82-93]().
- **Failed Sends**: Handles optimistic UI and error states when messages fail to reach the server [demo/src/components/chat/message-list.tsx:111-115]().
- **Dependencies**: The `examples/react-chat/package.json` lists `@flue/react` as a dependency.

Sources: [demo/src/components/chat/message-list.tsx:1-162](), [examples/react-chat/package.json:1-31]()

---

## Observability and Tracing

Flue provides hooks to extend the generated runtime with third-party observability tools.

- **`examples/sentry`**: Uses `extend()` from `@flue/runtime/cloudflare` to wrap generated Durable Object classes with Sentry instrumentation.
- **`examples/braintrust`**: Demonstrates tracing the `observe()` event stream to Braintrust spans for prompt engineering and evaluation [examples/braintrust/package.json:9-14]().

Sources: [examples/braintrust/package.json:1-20](), [packages/opentelemetry/src/index.ts:1-1]()

---

## Specialized Examples

- **`examples/node-schedules`**: Demonstrates cron scheduling in a Node.js environment by calling `dispatch()` directly.
- **`examples/cloudflare`**: Shows a full Cloudflare Workers deployment configuration including `wrangler.jsonc` and dependencies [examples/cloudflare/package.json:1-25]().
- **`examples/vitest-evals`**: A complete suite for running automated evaluations against agents.
- **`examples/imported-skill`**: Demonstrates how to use skills imported from external sources.
- **`examples/support-desk`**: Multi-agent coordination for support desk scenarios.

Sources: [examples/cloudflare/package.json:1-25]()

---

## Channel Integrations

Flue provides first-party packages for various communication channels, each with an example demonstrating its usage via `createChannelRouter()`.

Title: "Channel Integration Architecture"
```mermaid
graph TD
    subgraph "External Channel"
        ChannelWebhook["Channel Webhook (e.g., Slack, GitHub)"]
    end

    subgraph "Flue Application"
        AppTs["src/app.ts"]
        ChannelRouter["createChannelRouter(ChannelAgent)"]
        ChannelAgent["function ChannelAgent() { 'use agent'; ... }"]
    end

    ChannelWebhook -->| "HTTP POST /channels/<name>/webhook" | AppTs
    AppTs -->| "app.route('/channels/<name>', ...)" | ChannelRouter
    ChannelRouter --> ChannelAgent
```

**Implementation Details:**
- **`slack-channel`**: Integrates with Slack [examples/slack-channel/package.json:1-25]().
- **`discord-channel`**: Integrates with Discord [examples/discord-channel/package.json:1-27]().
- **`github-channel`**: Integrates with GitHub webhooks [examples/github-channel/package.json:1-25]().
- **`teams-channel`**: Integrates with Microsoft Teams.
- **`google-chat-channel`**: Integrates with Google Chat [examples/google-chat-channel/package.json:1-27]().
- **`linear-channel`**: Connects to Linear [examples/linear-channel/package.json:1-25]().
- **`telegram-channel`**: Integrates with Telegram [examples/telegram-channel/package.json:1-25]().
- **`whatsapp-channel`**: Integrates with WhatsApp Cloud API [examples/whatsapp-channel/package.json:1-27]().
- **`twilio-channel`**, **`messenger-channel`**, **`intercom-channel`**, **`notion-channel`**, **`resend-channel`**, **`shopify-channel`**, **`stripe-channel`**, **`zendesk-channel`**, **`salesforce-marketing-cloud-channel`**.

Sources: [examples/slack-channel/package.json:1-25](), [examples/discord-channel/package.json:1-27](), [examples/github-channel/package.json:1-25](), [examples/google-chat-channel/package.json:1-27](), [examples/linear-channel/package.json:1-25](), [examples/telegram-channel/package.json:1-25](), [examples/whatsapp-channel/package.json:1-27]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/configuration.md](apps/docs/src/content/docs/reference/configuration.md)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page provides full technical reference for all project configuration files, build settings, environment precedence, specialized entrypoints, and consumption mechanics within the Flue framework.

## 1. Overview & Scope

Flue projects rely on a unified configuration contract implemented across build-time configuration files, Vite plugin options, specialized entry modules, package manifests, and environment variables. 

Two primary consumers read and resolve these configuration artifacts:
- **The Vite Plugin Ecosystem (`@flue/vite`)**: Used during `vite dev`, `vite build`, and `vite preview` to orchestrate agent scanning, virtual module generation, and target bundling [apps/docs/src/content/docs/reference/configuration.md:13-13]().
- **The Flue CLI (`@flue/cli`)**: Used by commands such as `flue run` to execute agent modules locally [apps/docs/src/content/docs/reference/configuration.md:13-13]().

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-14]()

---

## 2. Build-Time Configuration (`flue.config.ts`)

Project-level build options are authored in an optional `flue.config.ts` file at the project root [apps/docs/src/content/docs/reference/configuration.md:9-9](). 

### `defineConfig()` and Type Contract

The configuration module must use a default export returning a `FlueConfig` object [apps/docs/src/content/docs/reference/configuration.md:26-26](). The helper `defineConfig()` is imported from `@flue/runtime/config` to provide editor autocompletion and type safety [apps/docs/src/content/docs/reference/configuration.md:19-21](), [apps/docs/src/content/docs/reference/configuration.md:31-34]().

```ts
function defineConfig(config: FlueConfig): FlueConfig;
```

`FlueConfig` accepts the following fields defined in `@flue/runtime/config`:
- `target`: `'node' | 'cloudflare'` [apps/docs/src/content/docs/reference/configuration.md:70-70]()
- `app`: `string` [apps/docs/src/content/docs/reference/configuration.md:71-71]()
- `db`: `string` [apps/docs/src/content/docs/reference/configuration.md:72-72]()
- `cloudflare`: `string` [apps/docs/src/content/docs/reference/configuration.md:73-73]()
- `agents`: `string` [apps/docs/src/content/docs/reference/configuration.md:74-74]()
- `providers`: `string[]` [apps/docs/src/content/docs/reference/configuration.md:75-75]()
- `tracing`: `boolean` [apps/docs/src/content/docs/reference/configuration.md:76-76]()

### File Discovery and Node-Native Evaluation

The configuration file discovery searches the root directory for specific basenames in strict priority order (first match wins):
1. `flue.config.ts` [apps/docs/src/content/docs/reference/configuration.md:40-40]()
2. `flue.config.mts` [apps/docs/src/content/docs/reference/configuration.md:41-41]()
3. `flue.config.mjs` [apps/docs/src/content/docs/reference/configuration.md:42-42]()
4. `flue.config.js` [apps/docs/src/content/docs/reference/configuration.md:43-43]()
5. `flue.config.cjs` [apps/docs/src/content/docs/reference/configuration.md:44-44]()
6. `flue.config.cts` [apps/docs/src/content/docs/reference/configuration.md:45-45]()

The config module is evaluated using Node's native dynamic `import()`, cache-busted on each load, bypassing Vite's transform pipeline entirely [apps/docs/src/content/docs/reference/configuration.md:49-51](). TypeScript config loading requires Node ≥ 22.19 or ≥ 23.6 with native type-stripping [apps/docs/src/content/docs/reference/configuration.md:54-55]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CFG["FlueConfigDefinition"]
        DISC["ConfigFileDiscovery"]
        VAL["ConfigValidation"]
    end

    subgraph "CodeEntitySpace"
        FCP["defineConfig()"]
        IMP["import(flue.config.ts)"]
        VALFN["@flue/runtime/config"]
    end

    CFG -->|"Defines schema via"| FCP
    DISC -->|"Loaded via Node native"| IMP
    VAL -->|"Validated strictly by"| VALFN
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:15-78]()

---

## 3. Vite Integration (`vite.config.ts` & `flue()`)

The `flue()` Vite plugin coordinates build steps, scans for `'use agent'` directives, and generates virtual entrypoints [apps/docs/src/content/docs/reference/configuration.md:132-140]().

### Plugin Ordering & Merging

When targeting Cloudflare Workers, the `flue()` plugin must be placed before `@cloudflare/vite-plugin` in the Vite plugins array [apps/docs/src/content/docs/reference/configuration.md:154-156](). Inline options passed to `flue()` override fields loaded from `flue.config.ts` [apps/docs/src/content/docs/reference/configuration.md:10-10]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Configuration Inputs"]
        B["Vite Plugin Pipeline"]
        C["Virtual Module Output"]
    end

    subgraph "CodeEntitySpace"
        FC["flue.config.ts"]
        VC["vite.config.ts"]
        FP["flue() plugin"]
        SCAN["scanAgents()"]
        GEN["Virtual Module Generation"]
        VMOD1["virtual:flue/agents"]
        VMOD2["virtual:flue/app"]
    end

    A --> FC
    A --> VC
    FC -->|Resolved by @flue/runtime/config| FP
    VC -->|Inline options merge| FP
    FP --> SCAN
    SCAN -->|'use agent' check| GEN
    GEN --> VMOD1
    GEN --> VMOD2
    VMOD1 --> C
    VMOD2 --> C
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:9-156]()

---

## 4. Package Layout & `package.json` Conventions

Flue repositories are structured as monorepos managed via `pnpm` workspaces [pnpm-workspace.yaml:1-1](). The `pnpm-workspace.yaml` configuration defines workspace globs and package rules [pnpm-workspace.yaml:1-41]():

- `packages/*`: Core framework libraries (`@flue/runtime`, `@flue/vite`, `@flue/cli`, `@flue/sdk`, `@flue/react`, `@flue/opentelemetry`, and persistence adapters).
- `examples/*`: Reference applications and target templates.
- `apps/*`: Documentation (`apps/docs`) and marketing sites (`apps/www`).
- `demo`: Standalone React chat client demo.

Sources: [pnpm-workspace.yaml:1-41]()

---

## 5. Cloudflare Workers Configuration (`wrangler.jsonc`)

When targeting Cloudflare Workers, `wrangler.jsonc` is user-managed while Flue programmatically injects Durable Object definitions and bindings during the build process [examples/assistant/wrangler.jsonc:2-5]().

### Key Requirements

- **Compatibility Flags**: Must include `"nodejs_compat"` to support Node built-ins in the runtime [examples/assistant/wrangler.jsonc:10-10]().
- **Durable Object Migrations**: Each agent compiled by Flue maps to a Durable Object class (`Flue<PascalName>Agent`), requiring corresponding SQLite migration entries in `wrangler.jsonc` [examples/cloudflare/wrangler.jsonc:11-29]().
- **Worker Loaders**: Required when utilizing shell sandboxes (`{ "binding": "LOADER" }`) [examples/cloudflare/wrangler.jsonc:33-39]().

Sources: [examples/assistant/wrangler.jsonc:1-49](), [examples/cloudflare/wrangler.jsonc:1-52]()

---

## 6. Environment Variables & Precedence (`.env`)

Flue loads environment files following standard Vite precedence rules during development and builds, and via the CLI during `flue run`:

1. `.env.<mode>.local` (Highest priority)
2. `.env.<mode>`
3. `.env.local`
4. `.env` (Lowest priority)

Shell environment variables take absolute precedence over all `.env` files [turbo.jsonc:3-15]().

Sources: [apps/docs/src/content/docs/reference/configuration.md:38-47](), [turbo.jsonc:3-15]()

---

## 7. Specialized Entrypoints (`db.ts` & `src/cloudflare.ts`)

Projects can define specialized entry modules to customize persistence and non-HTTP Cloudflare handlers:

- **`db.ts`**: Node-only persistence entry whose default export supplies a `PersistenceAdapter` instance [apps/docs/src/content/docs/reference/configuration.md:97-104](). Resolving this file on the Cloudflare target triggers a hard build error [apps/docs/src/content/docs/reference/configuration.md:103-104]().
- **`src/cloudflare.ts`**: Optional Cloudflare extension file that contributes non-HTTP handlers (such as `scheduled` Cron Triggers) to the generated Worker entry [apps/docs/src/content/docs/reference/configuration.md:105-112]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        D["Application Entry Points"]
        E["Target Runtime Bindings"]
    end

    subgraph "CodeEntitySpace"
        APP["src/app.ts"]
        DB["src/db.ts"]
        CF["src/cloudflare.ts"]
        AGENT["src/agents/MyAgent.ts"]
        ROUTER["Agent Router"]
        ADAPTER["PersistenceAdapter"]
        CRON["Cron Triggers"]
        DO["Durable Object Class"]
    end

    APP -->|Defines| ROUTER
    DB -->|Node Only| ADAPTER
    CF -->|Cloudflare Only| CRON
    AGENT -->|'use agent' scan| DO
    D --> APP
    D --> DB
    D --> CF
    D --> AGENT
    E --> ROUTER
    E --> ADAPTER
    E --> CRON
    E --> DO
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:90-112](), [examples/assistant/wrangler.jsonc:6-6]()

---

## 8. Resolution by Consumer

Configuration resolution differs by execution tool:

| Config Field / File | Vite Plugin (`vite dev` / `vite build`) | CLI (`flue run`) |
| :--- | :--- | :--- |
| **`target`** | Auto-detected or explicitly configured [apps/docs/src/content/docs/reference/configuration.md:88-88]() | Ignored (always Node-local) [apps/docs/src/content/docs/reference/configuration.md:89-89]() |
| **`app`** | Required route map (`app.ts`) [apps/docs/src/content/docs/reference/configuration.md:93-95]() | Ignored (loads explicit module path) |
| **`db`** | Node target persistence adapter (`db.ts`) [apps/docs/src/content/docs/reference/configuration.md:100-100]() | Loaded if present in Node context |
| **`agents`** | Glob scope for `'use agent'` scan [apps/docs/src/content/docs/reference/configuration.md:113-116]() | Ignored (takes single explicit file) [apps/docs/src/content/docs/reference/configuration.md:120-120]() |

Sources: [apps/docs/src/content/docs/reference/configuration.md:13-14](), [apps/docs/src/content/docs/reference/configuration.md:88-120]()

---

# Page: Type Definitions

# Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/sdk/overview.md](apps/docs/src/content/docs/sdk/overview.md)
- [packages/postgres/src/postgres-adapter.ts](packages/postgres/src/postgres-adapter.ts)
- [packages/runtime/src/adapter.ts](packages/runtime/src/adapter.ts)
- [packages/runtime/src/agent-execution-store.ts](packages/runtime/src/agent-execution-store.ts)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/sql-agent-execution-store.ts](packages/runtime/src/sql-agent-execution-store.ts)
- [packages/runtime/src/test-utils/define-store-contract-tests.ts](packages/runtime/src/test-utils/define-store-contract-tests.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)
- [packages/sdk/src/client.ts](packages/sdk/src/client.ts)
- [packages/sdk/src/http.ts](packages/sdk/src/http.ts)
- [packages/sdk/src/index.ts](packages/sdk/src/index.ts)
- [packages/sdk/src/types.ts](packages/sdk/src/types.ts)

</details>



This page provides a complete TypeScript type reference for the Flue repository. It documents the primary interfaces, type aliases, and data structures used across the `@flue/runtime`, `@flue/sdk`, and `@flue/react` packages, reflecting the v2.0 "Agent Function" architecture and the `use agent` directive.

## Core Runtime Types

The `@flue/runtime` package defines the fundamental types for agent lifecycle, session management, and environment abstraction.

### Agent Lifecycle & Initialization

In v2.0, agents are plain TypeScript functions marked with the `'use agent'` directive.

| Type | Description |
| :--- | :--- |
| `AgentFunction` | A capitalized exported function implementing the agent logic. [packages/runtime/src/types.ts:1020-1025]() |
| `AgentProps` | The props passed to an agent function: `id`, `uid`, and `initialData`. [packages/runtime/src/types.ts:1027-1035]() |
| `AgentStatics` | Static properties on the function, such as `agentName` (identity override). [packages/runtime/src/types.ts:1037-1045]() |
| `Agent` | Union of `AgentFunction` and its static overrides. [packages/runtime/src/types.ts:1047-1047]() |
| `FlueHarness` | Internal execution engine managing sessions and sandboxes. [packages/runtime/src/harness.ts:102-102]() |
| `InitOptions` | Configuration for the `init()` handle, including environment and tools. [packages/runtime/src/index.ts:22-22]() |
| `AgentInstanceHandle` | The handle returned by `init()`, providing `dispatch` and `read` methods. [packages/runtime/src/index.ts:17-17]() |

Sources: [packages/runtime/src/types.ts:1020-1047](), [packages/runtime/src/index.ts:17-23](), [packages/runtime/src/harness.ts:102-102]()

### Session & Model Configuration

The execution context for a single agent turn.

| Interface | Property | Description |
| :--- | :--- | :--- |
| `CompactionConfig` | `threshold` | Token limit before context summarization triggers. [packages/runtime/src/index.ts:129-129]() |
| `DurabilityConfig` | `maxAttempts` | Maximum retries for a durable submission. [packages/runtime/src/index.ts:134-134]() |
| `ThinkingLevel` | - | Model reasoning depth: `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`. [packages/runtime/src/index.ts:180-180]() |
| `PromptModel` | - | String identifying a provider and model (e.g., `openai/gpt-4o`). [packages/runtime/src/index.ts:159-159]() |
| `PromptUsage` | `totalTokens` | Aggregated token usage for a model turn. [packages/sdk/src/types.ts:7-7]() |

Sources: [packages/runtime/src/index.ts:129-180](), [packages/sdk/src/types.ts:7-7]()

---

## Entity Mapping: Natural Language to Code

This diagram bridges conceptual entities to their implementation interfaces in the v2.0 Runtime.

Title: v2.0 Agent Architecture Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ConceptAgent[""The Agent""]
        ConceptHook[""Agent Hook""]
        ConceptSandbox[""Isolated Shell""]
        ConceptTool[""Model Tool""]
        ConceptSubagent[""Task Delegation""]
    end

    subgraph CodeEntitySpace
        InterfaceAgent["AgentFunction"]
        InterfaceHook["useModel / useTool"]
        InterfaceEnv["SessionEnv"]
        InterfaceTool["ToolDefinition"]
        InterfaceSubagent["GeneralSubagent"]
    end

    ConceptAgent --- InterfaceAgent
    ConceptHook --- InterfaceHook
    ConceptSandbox --- InterfaceEnv
    ConceptTool --- InterfaceTool
    ConceptSubagent --- InterfaceSubagent

    InterfaceAgent -->|calls| InterfaceHook
    InterfaceHook -->|mounts| InterfaceTool
    InterfaceHook -->|configures| InterfaceEnv
    InterfaceHook -->|spawns| InterfaceSubagent
```

Sources: [packages/runtime/src/index.ts:59-74](), [packages/runtime/src/index.ts:119-190]()

---

## Sandbox & Environment Types

### SessionEnv & FlueFs

The universal interface for sandboxes and their filesystem surface.

| Method | Description |
| :--- | :--- |
| `exec(cmd, opts?)` | Executes a shell command and returns `ShellResult`. [packages/runtime/src/index.ts:173-174]() |
| `readFile(path)` | Reads a file as a `Uint8Array`. [packages/runtime/src/index.ts:138-138]() |
| `writeFile(path, data)` | Writes a string or buffer to a file. [packages/runtime/src/index.ts:138-138]() |
| `stat(path)` | Returns `FileStat` metadata. [packages/runtime/src/index.ts:135-135]() |
| `resolvePath(p)` | Resolves a relative path against the current `cwd`. [packages/runtime/src/index.ts:138-138]() |

Sources: [packages/runtime/src/index.ts:135-174]()

### Sandbox Factories

| Factory | Package | Description |
| :--- | :--- | :--- |
| `bash(factory)` | `@flue/runtime` | Wraps a `BashLike` interface into a `SessionEnv`. [packages/runtime/src/index.ts:106-106]() |
| `local()` | `@flue/runtime/node` | Direct access to host filesystem/shell (Node target only). [packages/runtime/src/index.ts:170-170]() |

Sources: [packages/runtime/src/index.ts:106-106](), [packages/runtime/src/index.ts:170-170]()

---

## Unified Message & Dispatch Types

Flue uses a unified `DeliveredMessage` shape for both direct HTTP prompts and internal `dispatch()`.

| Type | Description |
| :--- | :--- |
| `DeliveredMessage` | Union of `kind: 'user'` (direct chat) and `kind: 'signal'` (structured metadata). [packages/runtime/src/types.ts:66-75]() |
| `DeliveredAttachment` | Image attachment with optional `filename`. [packages/runtime/src/types.ts:42-42]() |
| `AgentDispatchRequest` | Target `id` and `message` payload for an instance. [packages/runtime/src/types.ts:85-121]() |
| `DispatchReceipt` | Contains `submissionId` and instance `uid`. [packages/runtime/src/types.ts:137-158]() |
| `IMAGE_DATA_OMITTED` | Sentinel string replacing raw image data in events. [packages/runtime/src/index.ts:54-54]() |

Sources: [packages/runtime/src/types.ts:42-158](), [packages/runtime/src/runtime/flue-app.ts:71-93]()

---

## Persistence & Adapter Types

The persistence layer defined in `@flue/runtime/adapter`.

| Type | Description |
| :--- | :--- |
| `PersistenceAdapter` | Root interface for storage backends. [packages/runtime/src/internal.ts:16-16]() |
| `ConversationStreamStore` | Handles durable logging of conversation records. [packages/runtime/src/internal.ts:81-81]() |
| `AgentSubmissionStore` | Manages the queue and state of agent submissions. [packages/runtime/src/internal.ts:15-15]() |
| `AttachmentStore` | Manages binary content associated with messages. [packages/runtime/src/internal.ts:64-64]() |

Sources: [packages/runtime/src/internal.ts:15-81](), [packages/runtime/src/runtime/flue-app.ts:25-47]()

---

## SDK Client Types

Types for the `@flue/sdk` package used by client applications.

| Type | Description |
| :--- | :--- |
| `FlueClient` | Main client interface for a specific conversation. [packages/sdk/src/client.ts:57-99]() |
| `AgentSendResult` | Result of `client.send()`, providing a `submissionId`. [packages/sdk/src/index.ts:44-44]() |
| `FlueConversationSnapshot` | Materialized history including messages and state. [packages/sdk/src/index.ts:25-25]() |
| `FlueConversationMessage` | Message with `role` (user/assistant/flue/signal) and `parts`. [packages/sdk/src/index.ts:22-22]() |
| `FlueConversationPart` | Content blocks: `text`, `reasoning`, `tool-call`, `file`, `data`. [packages/sdk/src/index.ts:23-23]() |
| `AgentConversationObservation` | Observable stream of conversation updates. [packages/sdk/src/index.ts:34-34]() |
| `FlueExecutionError` | Error thrown by `wait()` when a submission fails or is aborted. [packages/sdk/src/index.ts:50-50]() |

Sources: [packages/sdk/src/client.ts:57-99](), [packages/sdk/src/index.ts:1-55]()

---

## API Interaction Mapping

This diagram maps the SDK client methods to the underlying runtime data structures.

Title: SDK to Runtime API Mapping
```mermaid
graph LR
    subgraph FlueClient_SDK
        SDKSend["client.send()"]
        SDKRead["client.read()"]
        SDKHistory["client.history()"]
        SDKObserve["client.observe()"]
    end

    subgraph Runtime_Entities
        DeliveredMsg["DeliveredMessage"]
        Submission["AgentSubmission"]
        Snapshot["FlueConversationSnapshot"]
    end

    subgraph Storage_Layer
        SubmissionStoreDB["AgentSubmissionStore"]
        StreamStoreDB["ConversationStreamStore"]
    end

    SDKSend -->|admits| DeliveredMsg
    DeliveredMsg -->|recorded_as| Submission
    Submission -->|queued_in| SubmissionStoreDB
    SDKHistory -->|reads| Snapshot
    Snapshot -->|projected_from| StreamStoreDB
    SDKObserve -->|subscribes_to| StreamStoreDB
```

Sources: [packages/sdk/src/client.ts:57-99](), [packages/runtime/src/runtime/flue-app.ts:71-93](), [packages/runtime/src/internal.ts:81-85]()

---

## React Integration Types

Types for the `@flue/react` package hooks.

| Type | Description |
| :--- | :--- |
| `UseFlueAgentResult` | Result of `useFlueAgent()`, including `messages`, `status`, and `sendMessage`. [packages/react/src/use-agent.ts:40-55]() |
| `AgentSnapshot` | Materialized state of the conversation used by the React reducer. [packages/react/src/agent-reducer.ts:12-12]() |

Sources: [packages/react/src/use-agent.ts:40-55](), [packages/react/src/agent-reducer.ts:12-12]()

---

## Instrumentation & Interception

Types for the `instrument()` and execution interceptor system.

| Type | Description |
| :--- | :--- |
| `FlueInstrumentation` | Interface for global observability subscribers. [packages/runtime/src/index.ts:76-76]() |
| `FlueExecutionInterceptor` | Middleware for intercepting harness operations. [packages/runtime/src/index.ts:57-57]() |
| `FlueExecutionContext` | Metadata passed through the execution chain. [packages/runtime/src/index.ts:56-56]() |
| `FlueExecutionOperation` | Descriptor of the operation being intercepted (e.g. `model_request`, `enforce_deadline`). [packages/runtime/src/index.ts:58-58]() |

Sources: [packages/runtime/src/index.ts:56-76]()

---

## Summary Table of Key Types

| Type | Package | Purpose |
| :--- | :--- | :--- |
| `AgentFunction` | `@flue/runtime` | The user-authored logic for an agent. |
| `DeliveredMessage` | `@flue/runtime` | The unified input shape for all agent ingress. |
| `SessionEnv` | `@flue/runtime` | Sandbox filesystem and shell abstraction. |
| `PersistenceAdapter` | `@flue/runtime` | Interface for custom database backends. |
| `FlueClient` | `@flue/sdk` | Main entry point for client-side interactions. |
| `FlueConversationSnapshot` | `@flue/sdk` | The materialized projection of a conversation history. |

Sources: [packages/runtime/src/index.ts:119-190](), [packages/sdk/src/index.ts:11-55](), [packages/runtime/src/types.ts:66-75]()

---

# Page: HTTP API & Streaming Protocol

# HTTP API & Streaming Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/reference/errors.md](apps/docs/src/content/docs/reference/errors.md)
- [apps/docs/src/content/docs/reference/streaming-protocol.md](apps/docs/src/content/docs/reference/streaming-protocol.md)
- [apps/docs/src/content/docs/sdk/flue-client.md](apps/docs/src/content/docs/sdk/flue-client.md)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/conversation-projections.ts](packages/runtime/src/conversation-projections.ts)
- [packages/runtime/src/conversation-public.ts](packages/runtime/src/conversation-public.ts)
- [packages/runtime/src/conversation-records.ts](packages/runtime/src/conversation-records.ts)
- [packages/runtime/src/conversation-reducer.ts](packages/runtime/src/conversation-reducer.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/conversation-history-window.ts](packages/runtime/src/runtime/conversation-history-window.ts)
- [packages/runtime/src/runtime/conversation-observer.ts](packages/runtime/src/runtime/conversation-observer.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/handle-conversation-routes.ts](packages/runtime/src/runtime/handle-conversation-routes.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)
- [packages/sdk/src/public/conversation-stream.ts](packages/sdk/src/public/conversation-stream.ts)
- [packages/sdk/src/public/conversation.ts](packages/sdk/src/public/conversation.ts)
- [packages/sdk/src/public/follow-policy.ts](packages/sdk/src/public/follow-policy.ts)
- [packages/sdk/src/public/observe.ts](packages/sdk/src/public/observe.ts)

</details>



The HTTP wire protocol defines how clients interact with Flue agents over the network. Served by the `createAgentRouter()` [packages/runtime/src/runtime/flue-app.ts:25-30](), it provides a durable, asynchronous interface for message delivery, conversation history retrieval, and live activity streaming.

The protocol follows an **Accepted-Work** contract: every message delivery (`POST /:id`) returns a `202 Accepted` immediately after the work is durably recorded [packages/runtime/src/runtime/flue-app.ts:60-65](). Clients then observe execution progress through a Durable Stream [packages/sdk/src/public/stream.ts:1-7]().

## API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/:id` | **Deliver Message**: Admits a `DeliveredMessage`. Returns `202` with `submissionId` and `streamUrl`. |
| `GET` | `/:id` | **Read Conversation**: Returns `FlueConversationSnapshot` (`view=history`) or `ConversationStreamChunk` stream (`view=updates`). |
| `HEAD` | `/:id` | **Metadata**: Returns stream metadata (like `Stream-Next-Offset`) in headers [packages/runtime/src/runtime/handle-conversation-routes.ts:96-111](). |
| `POST` | `/:id/abort` | **Abort**: Cancels all in-flight work for the conversation [packages/sdk/src/public/abort.ts:15-20](). |
| `GET` | `/:id/attachments/:attachmentId` | **Attachments**: Returns raw bytes for a persisted file [packages/runtime/src/runtime/handle-conversation-routes.ts:56-61](). |

### Message Delivery (`POST /:id`)
The delivery endpoint accepts a `DeliveredMessage` payload. Flue always returns a `202 Accepted` response once the message is admitted. The `?wait=result` parameter has been removed; completion must be observed via the stream or the SDK `read()` helper [apps/docs/src/content/docs/sdk/overview.md:51-51]().

**Request Body (`DeliveredMessage`)**:
- `kind`: `'user'` (chat) or `'signal'` (system/event) [packages/runtime/src/conversation-records.ts:93-98]().
- `body`: The message content.
- `attachments`: Optional array of `DeliveredAttachment`.

Sources: [packages/runtime/src/runtime/flue-app.ts:60-65](), [packages/runtime/src/conversation-records.ts:93-98](), [packages/runtime/src/runtime/handle-conversation-routes.ts:33-45](), [apps/docs/src/content/docs/sdk/overview.md:51-51]()

## Durable Streams Protocol

Flue uses **Durable Streams** for conversation data. This ensures that clients can reconnect and resume streaming from exactly where they left off without missing events or double-processing data [packages/sdk/src/public/stream.ts:8-14]().

### Offset Format
Offsets are opaque strings consisting of two 16-digit zero-padded integers joined by an underscore (e.g., `0000000000000001_0000000000000005`) [packages/runtime/src/runtime/stream-offsets.ts:5-10]().
- **Sentinel `-1`**: Passing `-1` as the offset requests a full replay of history [packages/sdk/src/public/stream.ts:45-46]().
- **404 stream_not_found**: Returned if a `GET` request is made for a conversation that has never received a message [packages/runtime/src/runtime/handle-conversation-routes.ts:131-134]().

### Conversation Views
The `GET /:id` endpoint supports two primary views:
1.  **`view=history`**: Returns a `FlueConversationSnapshot` [packages/sdk/src/public/conversation.ts:165-175](). This is a materialized view of the conversation up to the current stream head.
2.  **`view=updates`**: Returns a stream of `ConversationStreamChunk` objects via long-polling or SSE [packages/runtime/src/runtime/handle-conversation-routes.ts:148-152]().

Sources: [packages/sdk/src/public/stream.ts:14-23](), [packages/runtime/src/runtime/handle-conversation-routes.ts:39-41](), [packages/runtime/src/conversation-public.ts:31-47]()

## Streaming Chunk Types

The `updates` stream emits granular chunks to reconstruct conversation state in real-time [packages/sdk/src/public/conversation-stream.ts:10-29]().

| Chunk Type | Description |
| :--- | :--- |
| `conversation-reset` | Replaces local state with a full snapshot [packages/sdk/src/public/conversation-stream.ts:39-44](). |
| `message-appended` | A new stable message has been added [packages/sdk/src/public/conversation-stream.ts:46-50](). |
| `message-started` | An assistant response has begun [packages/sdk/src/public/conversation-stream.ts:52-64](). |
| `message-delta` | Incremental text or reasoning tokens [packages/sdk/src/public/conversation-stream.ts:81-87](). |
| `tool-input` | The agent is calling a tool [packages/sdk/src/public/conversation-stream.ts:89-97](). |
| `tool-output` | A tool has returned a result [packages/sdk/src/public/conversation-stream.ts:99-106](). |
| `submission-settled` | A submission reached a terminal state (`completed`, `failed`, `aborted`) [packages/sdk/src/public/conversation-stream.ts:124-133](). |
| `stream-checkpoint` | Wire-only continuity marker carrying the `incarnation` ID [packages/sdk/src/public/conversation-stream.ts:145-148](). |

Sources: [packages/sdk/src/public/conversation-stream.ts:38-148](), [packages/runtime/src/conversation-public.ts:62-133]()

## Protocol Data Flow

Title: Message Delivery Flow
```mermaid
sequenceDiagram
    participant C as "FlueClient"
    participant R as "AgentRouter"
    participant H as "FlueHarness"
    participant S as "AgentSubmissionStore"

    C->>R: "POST /conv_123 (DeliveredMessage)"
    R->>H: "dispatch(agent, { message })"
    H->>S: "createSubmission(submissionId)"
    S-->>H: "persisted"
    H-->>R: "DispatchReceipt"
    R-->>C: "202 Accepted { submissionId, streamUrl }"
```
Sources: [packages/runtime/src/runtime/flue-app.ts:60-65](), [packages/runtime/src/conversation-records.ts:6-18](), [apps/docs/src/content/docs/sdk/overview.md:51-51]()

Title: Observation and Streaming Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        HTTP["GET /conv_123?view=updates"]
        SSE["Server-Sent Events"]
    end

    subgraph "Code Entity Space"
        OBS["observe() in @flue/sdk"]
        DS["createFlueEventStream()"]
        RED["ConversationStreamStore"]
        SNAPSHOT["AgentConversationSnapshot"]
    end

    OBS --> DS
    DS --> HTTP
    HTTP -.-> SSE
    SSE -.-> DS
    DS --> SNAPSHOT
    DS -.-> RED
```
Sources: [packages/sdk/src/public/stream.ts:107-111](), [packages/runtime/src/runtime/handle-conversation-routes.ts:148-160](), [packages/sdk/src/public/conversation-stream.ts:182-194]()

## Implementation Details

### Offset Continuity
The `FlueEventStream` maintains a "resume-from-applied" invariant: the resume offset never advances past content that has not been handed to the consumer [packages/sdk/src/public/stream.ts:8-14](). If a connection dies between a `data` frame and a `control` frame, the client resumes from the pre-batch offset, and `observe()` dedupes the redelivered chunks using the `ConversationChunkPosition` [packages/sdk/src/public/conversation-stream.ts:31-36]().

### Attachment Resolution
The runtime serves raw bytes via `handleAgentAttachmentRead` [packages/runtime/src/runtime/handle-conversation-routes.ts:56-61](). Because the runtime does not know its own public mount point, the SDK client is responsible for filling in the `url` field on `file` parts [packages/runtime/src/conversation-projections.ts:28-30]() by appending the attachment ID to the agent's base URL.

Sources: [packages/sdk/src/public/stream.ts:8-37](), [packages/runtime/src/runtime/handle-conversation-routes.ts:73-85](), [packages/runtime/src/conversation-projections.ts:22-37]()

---

# Page: Website & Documentation Sites

# Website & Documentation Sites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ecosystem-catalog.ts](apps/ecosystem-catalog.ts)
- [apps/www/src/code-snippets.ts](apps/www/src/code-snippets.ts)
- [apps/www/src/pages/index.astro](apps/www/src/pages/index.astro)
- [apps/www/src/pages/start.md.ts](apps/www/src/pages/start.md.ts)
- [apps/www/src/styles/global.css](apps/www/src/styles/global.css)

</details>



The Flue repository includes two Astro-based applications located in `apps/`—the marketing website (`apps/www`) and the documentation portal (`apps/docs`)—alongside a shared ecosystem catalog (`apps/ecosystem-catalog.ts`) [apps/www/src/pages/index.astro:5-5](), [apps/ecosystem-catalog.ts:1-12](). Together, these applications provide developer guides, API references, LLM-assisted scaffolding, and component discovery.

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Marketing Site (apps/www)](#9.1) — Landing page, copy-prompt CTA, durability simulation, WebGL shaders, blog layout, `/start.md`, `/models.json`, and Cloudflare deployment.
- [Documentation Site (apps/docs)](#9.2) — Docs portal on Cloudflare Workers, content collections, navigation model, search, redirects, and ecosystem catalog page.

---

## Architecture & Ecosystem Catalog Overview

Both applications rely on shared ecosystem metadata and Astro build tooling to generate static and dynamic pages. The `apps/ecosystem-catalog.ts` file defines shared item interfaces (`EcosystemItem`) and metadata for channels, persistence adapters, deployment targets, and sandboxes.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        USER["Developer / User"]
        LLM["AI Coding Agent"]
    end

    subgraph "Code_Entity_Space"
        CATALOG["apps/ecosystem-catalog.ts"]
        WWW["apps/www/src/pages/index.astro"]
        DOCS["apps/docs/src/content.config.ts"]
        START_MD["apps/www/src/pages/start.md.ts"]
    end

    USER -->|Browses| WWW
    USER -->|Reads| DOCS
    LLM -->|Consumes| START_MD
    WWW -->|Imports| CATALOG
    DOCS -->|Imports| CATALOG
```

**Diagram: Ecosystem Catalog and Application Architecture**  
**Sources:** [apps/www/src/pages/index.astro:5-5](), [apps/ecosystem-catalog.ts:1-12](), [apps/docs/src/content.config.ts:1-33]()

---

## Marketing Site (`apps/www`)

The marketing website (`apps/www`) showcases the "Agent = Function + Hooks + Harness" formula using Astro, Tailwind CSS, and custom CSS animations [apps/www/src/pages/index.astro:64-66](), [apps/www/src/styles/global.css:1-5](), [apps/www/src/styles/global.css:238-265](). It supplies interactive code snippets (`code-snippets.ts`) and dynamic onboarding endpoints [apps/www/src/code-snippets.ts:1-9](), [apps/www/src/pages/start.md.ts:20-85]().

For complete details on its layout, components, WebGL shaders, and deployment, see [Marketing Site (apps/www)](#9.1).

**Sources:** [apps/www/src/pages/index.astro:64-66](), [apps/www/src/code-snippets.ts:1-9](), [apps/www/src/pages/start.md.ts:20-85]()

---

## Documentation Site (`apps/docs`)

The documentation site (`apps/docs`) is deployed on Cloudflare Workers and organizes guides, API references, CLI commands, SDK docs, and ecosystem integrations via Astro content collections [apps/docs/src/content.config.ts:1-33](). It features static search via `pagefind` and a sidebar navigation model driven by `DocsSectionLink.astro` [apps/docs/src/components/docs/DocsSectionLink.astro:1-22]().

For complete details on its configuration, content collections, and worker entry, see [Documentation Site (apps/docs)](#9.2).

**Sources:** [apps/docs/src/content.config.ts:1-33](), [apps/docs/src/components/docs/DocsSectionLink.astro:1-22]()

---

## LLM Onboarding (`/start.md`)

The `/start.md` endpoint (`apps/www/src/pages/start.md.ts`) generates dynamic Markdown instructions (`START_INSTRUCTIONS`) that allow AI coding agents to automatically scaffold and configure Flue projects [apps/www/src/pages/start.md.ts:20-85]().

```mermaid
graph TB
    subgraph "Natural_Language_Protocol"
        STEP1["Step 1: Gather Context"]
        STEP2["Step 2: Discover Requirements"]
        STEP3["Step 3: Scaffold & Customize"]
    end

    subgraph "Code_Entity_Implementation"
        INIT_CMD["npx @flue/cli init"]
        RUN_GUIDES["RUN_GUIDES list apps/www/src/pages/start.md.ts"]
        DEPLOY_GUIDES["DEPLOY_GUIDES list apps/www/src/pages/start.md.ts"]
        START_INSTR["START_INSTRUCTIONS apps/www/src/pages/start.md.ts"]
        MODELS_JSON["/models.json registry apps/www/src/pages/start.md.ts"]
    end

    STEP1 --> RUN_GUIDES
    STEP1 --> DEPLOY_GUIDES
    STEP2 --> START_INSTR
    STEP2 --> MODELS_JSON
    STEP3 --> INIT_CMD
```

**Diagram: Scaffolding Protocol to Code Entities**  
**Sources:** [apps/www/src/pages/start.md.ts:3-18](), [apps/www/src/pages/start.md.ts:20-30](), [apps/www/src/pages/start.md.ts:74-78]()

**Sources:** [apps/www/src/pages/start.md.ts:3-85]()

---

# Page: Marketing Site (apps/www)

# Marketing Site (apps/www)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/components/docs/CopyPrompt.astro](apps/docs/src/components/docs/CopyPrompt.astro)
- [apps/docs/src/components/docs/DocsCover.astro](apps/docs/src/components/docs/DocsCover.astro)
- [apps/docs/src/docs-cover-shaders.ts](apps/docs/src/docs-cover-shaders.ts)
- [apps/www/.gitignore](apps/www/.gitignore)
- [apps/www/.vscode/extensions.json](apps/www/.vscode/extensions.json)
- [apps/www/.vscode/launch.json](apps/www/.vscode/launch.json)
- [apps/www/README.md](apps/www/README.md)
- [apps/www/astro.config.mjs](apps/www/astro.config.mjs)
- [apps/www/package-lock.json](apps/www/package-lock.json)
- [apps/www/public/favicon.ico](apps/www/public/favicon.ico)
- [apps/www/public/favicon.svg](apps/www/public/favicon.svg)
- [apps/www/public/og4.jpg](apps/www/public/og4.jpg)
- [apps/www/src/code-snippets.ts](apps/www/src/code-snippets.ts)
- [apps/www/src/components/BlogCover.astro](apps/www/src/components/BlogCover.astro)
- [apps/www/src/components/ChannelRibbon.astro](apps/www/src/components/ChannelRibbon.astro)
- [apps/www/src/components/CopyPrompt.astro](apps/www/src/components/CopyPrompt.astro)
- [apps/www/src/homepage-shaders.ts](apps/www/src/homepage-shaders.ts)
- [apps/www/src/layouts/BlogLayout.astro](apps/www/src/layouts/BlogLayout.astro)
- [apps/www/src/pages/blog/flue-1-0-beta.mdx](apps/www/src/pages/blog/flue-1-0-beta.mdx)
- [apps/www/src/pages/index.astro](apps/www/src/pages/index.astro)
- [apps/www/src/pages/start.md.ts](apps/www/src/pages/start.md.ts)
- [apps/www/src/styles/global.css](apps/www/src/styles/global.css)

</details>



The `apps/www` directory houses the Flue marketing website, built with Astro. This site serves as the primary landing page for the framework, showcasing its features, providing essential information, and guiding new users. It includes interactive elements like hero code snippets, a copy-prompt call-to-action, a durability simulation, an ecosystem grid, and WebGL shaders on the homepage. The site also hosts the Flue blog, an AI-guided onboarding endpoint (`/start.md`), and a provider/model registry (`/models.json`). Deployment is managed via Cloudflare using `wrangler`.

Sources:
- [apps/www/src/pages/index.astro:1-125]()
- [apps/www/package.json:1-25]()

## Core Technologies and Structure

The marketing site is an Astro project, leveraging its capabilities for static site generation and content management.

*   **Astro Framework**: The foundation of the site, enabling fast, content-focused web experiences [apps/www/package.json:18]().
*   **MDX**: Used for authoring blog posts and other content, combining Markdown with JSX components [apps/www/astro.config.mjs:11]().
*   **Tailwind CSS**: Provides utility-first styling for a consistent and responsive design [apps/www/package.json:19]().
*   **TypeScript**: Ensures type safety and improves developer experience across the codebase [apps/www/package.json:22]().
*   **Cloudflare Wrangler**: Used for deploying the site to Cloudflare Pages [apps/www/package.json:9]().

The main entry point for the website is `apps/www/src/pages/index.astro` [apps/www/src/pages/index.astro:1-125](), which orchestrates the layout and content of the homepage. Global styles are defined in `apps/www/src/styles/global.css` [apps/www/src/styles/global.css:1-286]().

Sources:
- [apps/www/package.json:1-25]()
- [apps/www/astro.config.mjs:1-20]()
- [apps/www/src/pages/index.astro:1-125]()
- [apps/www/src/styles/global.css:1-286]()

## Key Features and Implementation Details

### Hero Section

The hero section on the homepage features interactive code snippets and a call-to-action.

*   **Code Snippets**: The `HERO` constant in `apps/www/src/code-snippets.ts` [apps/www/src/code-snippets.ts:4-9]() defines the code displayed in the hero section. This snippet demonstrates a basic Flue agent using `usePersistentState` and `useAgentStart`.
*   **Copy-Prompt CTA**: A "Copy Prompt" button allows users to quickly copy a predefined prompt to their clipboard. This prompt, defined by `COPY_PROMPT` in `apps/www/src/code-snippets.ts` [apps/www/src/code-snippets.ts:2](), directs users to the `/start.md` AI-guided onboarding endpoint.

Sources:
- [apps/www/src/code-snippets.ts:1-9]()

### Durability Simulation

The homepage includes visual elements that subtly convey the concept of durability.

*   **Floating Blueprint Squares**: These are decorative elements defined in `apps/www/src/pages/index.astro` [apps/www/src/pages/index.astro:17-21](). They use CSS animations (`square-enter`, `square-float`) defined in `apps/www/src/styles/global.css` [apps/www/src/styles/global.css:246-265]() to create a subtle floating effect, symbolizing the modular and resilient nature of Flue blueprints.
*   **Chip Cells and Pi Cells**: These are grid-like patterns generated dynamically in `apps/www/src/pages/index.astro` [apps/www/src/pages/index.astro:23-51]() to create a visual texture, hinting at underlying computational processes and the framework's robust architecture.

Sources:
- [apps/www/src/pages/index.astro:17-51]()
- [apps/www/src/styles/global.css:237-286]()

### WebGL Homepage Shaders

The marketing site utilizes WebGL shaders for dynamic background effects, enhancing the visual appeal.

*   **`@paper-design/shaders`**: This package is used to implement the dithering shaders [apps/www/package.json:16]().
*   **`setupHomepageShaders()`**: Located in `apps/www/src/homepage-shaders.ts` [apps/www/src/homepage-shaders.ts:35-153](), this function initializes and manages the WebGL shaders. It dynamically creates `ShaderMount` instances based on `data-ambient-shader` attributes on HTML elements.
*   **Performance Optimization**: The shader setup includes logic to detect reduced motion preferences, small viewports, and constrained devices to adjust animation and pixel budget, ensuring a smooth experience across various user environments [apps/www/src/homepage-shaders.ts:36-45]().
*   **Intersection Observer**: Shaders are mounted and disposed based on their visibility in the viewport, optimizing performance by only rendering visible animations [apps/www/src/homepage-shaders.ts:111-137]().

```mermaid
graph TD
    A["index.astro"] -->| "Page Load" | B["setupHomepageShaders()"];
    B --> C["QueryElements[data-ambient-shader]"];
    C --> D["Create AmbientState"];
    D --> E["mountObserver (IntersectionObserver)"];
    D --> F["motionObserver (IntersectionObserver)"];
    E -->| "Element Visible" | G["mountState()"];
    G --> H["new ShaderMount()"];
    H --> I["Set Shader Speed"];
    E -->| "Element Hidden" | J["disposeState()"];
    J --> K["ShaderMount.dispose()"];
    F -->| "Visibility Change" | L["Update AmbientState.visible"];
    L --> I;
    I --> M["Shader Canvas Render"];
    M --> N["Window Pagehide Event"];
    N --> O["dispose() Cleanup"];
```
Sources:
- [apps/www/src/homepage-shaders.ts:35-153]()
- [apps/www/src/styles/global.css:246-265]()
- [apps/www/src/pages/index.astro:17-21]()

### Ecosystem Grid

The homepage displays an ecosystem grid, showcasing various integrations and partners. This data is sourced from `homepageEcosystemItems` [apps/www/src/pages/index.astro:5]() which is pulled from the shared catalog across the monorepo.

Sources:
- [apps/www/src/pages/index.astro:1-6]()

### Blog Layout and Posts

The marketing site includes a blog section for announcements and articles.

*   **`BlogLayout.astro`**: This Astro layout component [apps/www/src/layouts/BlogLayout.astro:1-141]() defines the common structure for all blog posts, including metadata, header, navigation, and footer. It dynamically generates Open Graph and Twitter metadata based on the post's frontmatter [apps/www/src/layouts/BlogLayout.astro:49-62]().
*   **Blog Post Content**: Blog posts are written in MDX, allowing for rich content and embedded components. An example is `apps/www/src/pages/blog/flue-1-0-beta.mdx` [apps/www/src/pages/blog/flue-1-0-beta.mdx:1-132]().
*   **Styling**: Blog-specific styles are scoped under the `.blog-content` class in `apps/www/src/styles/global.css` [apps/www/src/styles/global.css:7-205](), ensuring consistent typography and layout for articles.

Sources:
- [apps/www/src/layouts/BlogLayout.astro:1-141]()
- [apps/www/src/pages/blog/flue-1-0-beta.mdx:1-132]()
- [apps/www/src/styles/global.css:7-205]()

### `/start.md` AI-Guided Onboarding Endpoint

The `/start.md` endpoint is a unique feature designed to facilitate AI-guided onboarding for new users.

*   **`start.md.ts`**: This Astro API route [apps/www/src/pages/start.md.ts:1-135]() dynamically generates a Markdown document. This document acts as a detailed instruction set for an AI coding agent, guiding it through the process of scaffolding a new Flue project using `flue init`.
*   **Content Generation**: The Markdown content includes steps for gathering context, discovering requirements (agent purpose, project directory, deployment method, LLM provider), and then scaffolding the project with `flue init` commands. It also provides links to relevant documentation for running and deploying agents [apps/www/src/pages/start.md.ts:45-49]().
*   **Model Registry Integration**: The instructions suggest using `https://flueframework.com/models.json` to get the best model specifier if the user requests a different LLM provider or model [apps/www/src/pages/start.md.ts:59]().

```mermaid
graph TD
    A["User AI Agent"] -->| "Reads Endpoint" | B["start.md.ts (/start.md)"];
    B --> C["Parse Onboarding Instructions"];
    C --> D["Gather Requirements (purpose, directory, deployment, LLM)"];
    D --> E{LLM Selected?};
    E -->| "Yes" | F["Fetch models.json.ts (/models.json)"];
    F --> G["Validate Model Specifier"];
    G --> H["Formulate flue init Command"];
    H --> I["Execute npx @flue/cli init"];
    I --> J["Customize Generated Starter Files"];
```
Sources:
- [apps/www/src/pages/start.md.ts:1-135]()

### `/models.json` Provider/Model Registry

This endpoint provides a programmatic way to discover available LLM providers and models.

*   **`models.json.ts`**: This Astro API route dynamically generates a JSON array of model specifiers.
*   **Data Source**: It retrieves the list of built-in models and providers from `@earendil-works/pi-ai/providers/all`, which is a dependency of the marketing site.
*   **Format**: The output is a JSON array where each element is a string representing a model specifier (e.g., `anthropic/claude-sonnet-4-6`). This is useful for AI agents or other automated systems that need to programmatically select an LLM.

Sources:
- [apps/www/package.json:1-25]()

### Cloudflare Deployment

The marketing site is designed for deployment on Cloudflare Pages.

*   **`package.json` scripts**: The `deploy` script orchestrates the build and deployment process: `pnpm run build && pnpm exec wrangler deploy` [apps/www/package.json:9]().
*   **`wrangler`**: The Cloudflare Wrangler CLI tool is used to deploy the Astro-generated static assets to Cloudflare Pages [apps/www/package.json:24]().
*   **`astro.config.mjs`**: Configured with `output: 'static'` [apps/www/astro.config.mjs:10]() for static site generation, which is ideal for Cloudflare Pages.

Sources:
- [apps/www/package.json:9]()
- [apps/www/astro.config.mjs:10]()

## Data Flow

The marketing site primarily serves static content, but some dynamic data is generated at build time or via API routes.

```mermaid
graph TD
    A["User Browser"] --> B["Cloudflare Pages CDN"];
    B --> C["Astro Static Assets"];
    C --> D["HTML, CSS, JS Output"];

    subgraph BuildTime ["Build Time Pipeline"]
        E["Astro Build Process"] --> F["MDX Blog Posts (BlogLayout.astro)"];
        E --> G["Code Snippets (code-snippets.ts)"];
        E --> H["Ecosystem Catalog (homepageEcosystemItems)"];
        F & G & H --> C;
    end

    subgraph RuntimeAPI ["Runtime API Routes"]
        I["User Browser / AI Agent"] --> J["Cloudflare Pages Worker"];
        J --> K["start.md.ts"];
        J --> L["models.json.ts"];
        K --> M["Markdown Instructions"];
        L --> N["Model Specifiers Array"];
        M & N --> I;
    end

    subgraph WebGLPipeline ["WebGL Shaders Runtime"]
        O["User Browser"] --> P["index.astro Markup"];
        P --> Q["homepage-shaders.ts"];
        Q --> R["ShaderMount Instance"];
        R --> S["@paper-design/shaders"];
        S --> P;
    end
```
Sources:
- [apps/www/package.json:9]()
- [apps/www/astro.config.mjs:10]()
- [apps/www/src/pages/start.md.ts:1-135]()
- [apps/www/src/homepage-shaders.ts:35-153]()
- [apps/www/src/code-snippets.ts:1-9]()
- [apps/www/src/pages/index.astro:1-6]()

---

# Page: Documentation Site (apps/docs)

# Documentation Site (apps/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/astro.config.mjs](apps/docs/astro.config.mjs)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/public/_redirects](apps/docs/public/_redirects)
- [apps/docs/public/apple-touch-icon.png](apps/docs/public/apple-touch-icon.png)
- [apps/docs/public/favicon-96x96.png](apps/docs/public/favicon-96x96.png)
- [apps/docs/public/favicon.ico](apps/docs/public/favicon.ico)
- [apps/docs/public/favicon.svg](apps/docs/public/favicon.svg)
- [apps/docs/public/site.webmanifest](apps/docs/public/site.webmanifest)
- [apps/docs/public/web-app-manifest-192x192.png](apps/docs/public/web-app-manifest-192x192.png)
- [apps/docs/public/web-app-manifest-512x512.png](apps/docs/public/web-app-manifest-512x512.png)
- [apps/docs/src/components/docs/DocsHeader.astro](apps/docs/src/components/docs/DocsHeader.astro)
- [apps/docs/src/components/docs/DocsSearch.astro](apps/docs/src/components/docs/DocsSearch.astro)
- [apps/docs/src/components/docs/DocsSectionLink.astro](apps/docs/src/components/docs/DocsSectionLink.astro)
- [apps/docs/src/components/docs/DocsSidebar.astro](apps/docs/src/components/docs/DocsSidebar.astro)
- [apps/docs/src/components/docs/DocsSidebarGroup.astro](apps/docs/src/components/docs/DocsSidebarGroup.astro)
- [apps/docs/src/components/docs/DocsSidebarLink.astro](apps/docs/src/components/docs/DocsSidebarLink.astro)
- [apps/docs/src/components/docs/DocsTableOfContents.astro](apps/docs/src/components/docs/DocsTableOfContents.astro)
- [apps/docs/src/components/docs/DocsTocItem.astro](apps/docs/src/components/docs/DocsTocItem.astro)
- [apps/docs/src/components/docs/MobileDocsNavigation.astro](apps/docs/src/components/docs/MobileDocsNavigation.astro)
- [apps/docs/src/content.config.ts](apps/docs/src/content.config.ts)
- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md](apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md)
- [apps/docs/src/content/docs/ecosystem/deploy/node.md](apps/docs/src/content/docs/ecosystem/deploy/node.md)
- [apps/docs/src/content/docs/guide/building-agents.md](apps/docs/src/content/docs/guide/building-agents.md)
- [apps/docs/src/content/docs/guide/database.md](apps/docs/src/content/docs/guide/database.md)
- [apps/docs/src/content/docs/guide/models.md](apps/docs/src/content/docs/guide/models.md)
- [apps/docs/src/content/docs/guide/project-layout.md](apps/docs/src/content/docs/guide/project-layout.md)
- [apps/docs/src/content/docs/guide/routing.md](apps/docs/src/content/docs/guide/routing.md)
- [apps/docs/src/content/docs/guide/workflows.md](apps/docs/src/content/docs/guide/workflows.md)
- [apps/docs/src/layouts/DocsLayout.astro](apps/docs/src/layouts/DocsLayout.astro)
- [apps/docs/src/lib/docs-navigation.ts](apps/docs/src/lib/docs-navigation.ts)
- [apps/docs/src/pages/[...slug].astro](apps/docs/src/pages/[...slug].astro)
- [apps/docs/src/pages/ecosystem/index.astro](apps/docs/src/pages/ecosystem/index.astro)
- [apps/docs/src/pages/index.astro](apps/docs/src/pages/index.astro)
- [apps/docs/src/styles/global.css](apps/docs/src/styles/global.css)
- [apps/docs/src/worker.ts](apps/docs/src/worker.ts)
- [apps/docs/wrangler.jsonc](apps/docs/wrangler.jsonc)
- [apps/www/public/apple-touch-icon.png](apps/www/public/apple-touch-icon.png)
- [apps/www/public/favicon-96x96.png](apps/www/public/favicon-96x96.png)

</details>



The `apps/docs` project is the official documentation portal for the Flue framework, built with Astro and deployed on Cloudflare Workers. It serves as a comprehensive resource for developers, covering guides, API references, CLI usage, SDK details, and an ecosystem catalog. The site leverages Astro's content collections for organizing documentation content and implements a custom navigation system, search functionality, and redirects.

Sources:
- [apps/docs/astro.config.mjs]()
- [apps/docs/src/content.config.ts]()

## Architecture and Content Collections

The documentation site is an Astro application configured to use content collections to manage its various documentation sections. The primary content collections are `guide`, `reference`, `cli`, `sdk`, and `ecosystem`. Each collection corresponds to a major section of the documentation, providing a structured way to organize Markdown files with frontmatter requirements such as `title`, `description`, and `lastReviewedAt`.

Sources:
- [apps/docs/astro.config.mjs]()
- [apps/docs/src/content.config.ts]()
- [apps/docs/src/content/docs/ecosystem/deploy/cloudflare.md:1-5]()

## Navigation Model

The site's navigation is defined in `apps/docs/src/lib/docs-navigation.ts` and is central to how content is structured and accessed. 

* `DocsNavItem`: Represents a single item in the navigation, supporting internal slugs, anchors, icons, and nested items, or external URLs via `href` [apps/docs/src/lib/docs-navigation.ts:1-12]().
* `DocsNavGroup`: A collection of `DocsNavItem` entries grouped under an optional `title` [apps/docs/src/lib/docs-navigation.ts:14-17]().
* `DocsSection`: Defines a major section identified by a `key` (e.g., `'guide'`, `'api'`, `'cli'`, `'sdk'`, `'ecosystem'`), a `title`, a `landingSlug`, and an array of `DocsNavGroup` groups [apps/docs/src/lib/docs-navigation.ts:19-24]().

The `docsSections` array holds the complete navigation structure [apps/docs/src/lib/docs-navigation.ts:26-203](). The helper function `getDocsSection(currentSlug)` determines the current section based on the page slug to drive sidebar rendering.

Diagram: Navigation Model Code Entity Space
```mermaid
graph TD
    "docsSections" --> "DocsSection"
    "DocsSection" --> "DocsNavGroup"
    "DocsNavGroup" --> "DocsNavItem"
    "getDocsSection" --> "docsSections"
```
Sources:
- [apps/docs/src/lib/docs-navigation.ts:1-203]()

## Layout and Components

The main layout for documentation pages is implemented in `DocsLayout.astro` [apps/docs/src/layouts/DocsLayout.astro:1-131](). It orchestrates the header, sidebar, main content, and table of contents.

* `DocsHeader`: Renders the site-wide header.
* `DocsSidebar`: Renders the primary navigation sidebar on desktop using `DocsSidebarGroup.astro` and `DocsSidebarLink.astro`, highlighting the `currentSlug`.
* `MobileDocsNavigation`: Provides responsive mobile navigation.
* `DocsTableOfContents`: Extracts heading elements (`depth === 2` or `depth === 3`) to build the table of contents.
* `DocsCover`: Handles custom visual covers on specific pages.

Styling is managed via Tailwind CSS and variables defined in `apps/docs/src/styles/global.css` [apps/docs/src/styles/global.css:1-30]().

Sources:
- [apps/docs/src/layouts/DocsLayout.astro:1-131]()
- [apps/docs/src/styles/global.css:1-30]()

## Search and Build Integration

Client-side search is powered by Pagefind. The build script defined in `apps/docs/package.json` executes `astro build` and then runs `pagefind --site ./dist/docs` to generate a static search index [apps/docs/package.json:1-27]().

Sources:
- [apps/docs/package.json:1-27]()

## Redirects and Worker Entry

The documentation site is deployed on Cloudflare Workers. The entry point is defined in `apps/docs/src/worker.ts`, which intercepts requests and handles Markdown export transformations [apps/docs/src/worker.ts:1-73]().

When a request ends with `/index.md`, `isMarkdownRequest` matches the pattern, fetches the underlying HTML asset from `env.ASSETS`, and passes it through Cloudflare Workers AI `env.AI.toMarkdown()` to convert the document into clean Markdown with metadata headers [apps/docs/src/worker.ts:1-73]().

Diagram: Worker Markdown Request Pipeline
```mermaid
graph TD
    "FetchEvent" --> "isMarkdownRequest"
    "isMarkdownRequest" -->|"True"| "env.ASSETS.fetch"
    "env.ASSETS.fetch" --> "env.AI.toMarkdown"
    "env.AI.toMarkdown" --> "Response"
    "isMarkdownRequest" -->|"False"| "env.ASSETS.fetch"
```
Sources:
- [apps/docs/src/worker.ts:1-73]()

## Ecosystem Catalog Page

The `/ecosystem` page serves as a directory for various external integrations, channels, sandboxes, and developer tooling [apps/docs/src/pages/ecosystem/index.astro:1-87](). It imports catalog arrays from the shared ecosystem configuration and renders a filterable grid with live search inputs matching keywords and names.

Sources:
- [apps/docs/src/pages/ecosystem/index.astro:1-87]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/runtime/README.md](packages/runtime/README.md)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/runtime/src/client.ts](packages/runtime/src/client.ts)
- [packages/runtime/src/errors.ts](packages/runtime/src/errors.ts)
- [packages/runtime/src/harness.ts](packages/runtime/src/harness.ts)
- [packages/runtime/src/index.ts](packages/runtime/src/index.ts)
- [packages/runtime/src/internal.ts](packages/runtime/src/internal.ts)
- [packages/runtime/src/runtime/flue-app.ts](packages/runtime/src/runtime/flue-app.ts)
- [packages/runtime/src/runtime/handle-agent.ts](packages/runtime/src/runtime/handle-agent.ts)
- [packages/runtime/src/runtime/ids.ts](packages/runtime/src/runtime/ids.ts)
- [packages/runtime/src/runtime/schemas.ts](packages/runtime/src/runtime/schemas.ts)
- [packages/runtime/src/session.ts](packages/runtime/src/session.ts)
- [packages/runtime/src/types.ts](packages/runtime/src/types.ts)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This glossary defines the core technical terms, domain concepts, and jargon specific to the Flue v2.0 codebase. It is intended to help onboarding engineers navigate the abstractions that bridge AI models with secure execution environments and durable storage.

## Core Concepts

### Agent Function
In Flue v2.0, an **Agent** is a plain TypeScript function marked with the `'use agent'` directive. The framework derives the agent's durable identity from the function's name or a static `agentName` property [packages/runtime/src/types.ts:110-113]().
*   **Implementation:** An exported capitalized function [packages/runtime/src/types.ts:110-110]().
*   **Directive:** Must be the first statement in the module: `'use agent'` [packages/vite/src/agent-scan.ts:10-10](). This directive is scanned by the `@flue/vite` plugin [packages/vite/src/agent-scan.ts:10-10]() to identify agent modules.

Sources: [packages/runtime/src/types.ts:110-113](), [packages/runtime/src/runtime/flue-app.ts:82-88](), [packages/vite/src/agent-scan.ts:10-10]()

### Agent Hooks
Functions prefixed with `use*` that provide access to the Flue runtime within an Agent Function. They must be called synchronously and in the same order every render [packages/runtime/src/index.ts:60-75]().
*   **Examples:** `useModel` [packages/runtime/src/hooks/use-model.ts](), `useSandbox` [packages/runtime/src/hooks/use-sandbox.ts](), `useTool` [packages/runtime/src/hooks/use-tool.ts](), `useSkill` [packages/runtime/src/hooks/use-skill.ts](), `useSubagent` [packages/runtime/src/hooks/use-subagent.ts](), `usePersistentState` [packages/runtime/src/hooks/use-persistent-state.ts]().

Sources: [packages/runtime/src/index.ts:60-75](), [packages/runtime/src/session.ts:109-110]()

### app.ts
The required route map for a Flue application. It explicitly defines how agents and channels are mounted to HTTP paths using `createAgentRouter` and `createChannelRouter` [CHANGELOG.md:17-17]().
*   **`createAgentRouter`**: A function from `@flue/runtime/routing` that creates a Hono router for agent endpoints [packages/runtime/src/runtime/routing.ts:10-10]().
*   **`createChannelRouter`**: A function from `@flue/runtime/routing` that creates a Hono router for channel webhooks [packages/runtime/src/runtime/channel-routes.ts:99-99]().
*   **`Fetchable`**: An interface implemented by the return value of `createAgentRouter` and `createChannelRouter`, making them compatible with standard `fetch` APIs [packages/runtime/src/runtime/routing.ts:10-10]().

Sources: [CHANGELOG.md:17-17](), [packages/runtime/src/index.ts:93-95](), [packages/runtime/src/runtime/routing.ts:10-10](), [packages/runtime/src/runtime/channel-routes.ts:99-99]()

### Durable Streams (DS)
The protocol for conversation event consumption. Conversations are URL-addressable durable event streams where updates are fetched via an offset-based protocol [packages/sdk/package.json:30-30]().
*   **Offset Format:** Two 16-digit zero-padded integers joined by an underscore (e.g., `0000000000000001_0000000000000000`) [packages/runtime/src/runtime/handle-agent.ts:122-128]().

Sources: [packages/sdk/package.json:30-30](), [packages/runtime/src/runtime/handle-agent.ts:122-128]()

### flue() plugin
The main Vite plugin for Flue applications, defined in `@flue/vite`. It orchestrates agent discovery, virtual module generation, and target-specific build configurations [packages/vite/src/index.ts:10-10]().
*   **`flueWorkerConfig()`**: A helper function within `@flue/vite` that merges Flue's Cloudflare Worker configuration with user-provided `wrangler.jsonc` settings [packages/vite/src/cloudflare.ts:10-10]().
*   **`virtual:flue/* modules`**: Virtual modules generated by the `flue()` plugin, providing runtime access to discovered agents, database configurations, and server entry points (e.g., `virtual:flue/agents`, `virtual:flue/db`, `virtual:flue/server`) [packages/vite/src/index.ts:10-10]().

Sources: [packages/vite/src/index.ts:10-10](), [packages/vite/src/cloudflare.ts:10-10]()

---

## Technical Terms & Jargon

### Admission
The process of validating and durably recording an incoming message before it is processed by the execution engine [packages/runtime/src/runtime/handle-agent.ts:91-118]().
*   **`submissionId`**: A unique identifier (ULID) assigned during admission that identifies the work unit [packages/runtime/src/types.ts:141-141](). Replaces the v1 `dispatchId`.
    *   **`sub_` prefix**: Standard submission ID.
    *   **`sub_ik_` prefix**: Indicates the submission ID was derived from an `idempotencyKey` [packages/runtime/src/runtime/ids.ts:35-35]().
*   **`idempotencyKey`**: An optional caller-provided string that ensures a retried dispatch converges on the original submission, preventing duplicate turns [packages/runtime/src/types.ts:119-120]().

Sources: [packages/runtime/src/runtime/handle-agent.ts:91-118](), [packages/runtime/src/types.ts:141-141](), [packages/runtime/src/runtime/ids.ts:35-35](), [packages/runtime/src/types.ts:119-120]()

### AgentReply
The response object returned by `init().read()` or `FlueClient.wait()`, containing the agent's messages, tool calls, and other metadata [packages/runtime/src/agent-client.ts:19-19]().

Sources: [packages/runtime/src/agent-client.ts:19-19]()

### AttachmentStore
An interface for persisting and retrieving attachments (e.g., images) associated with messages [packages/runtime/src/runtime/attachment-store.ts:10-10]().

Sources: [packages/runtime/src/runtime/attachment-store.ts:10-10]()

### Blueprint
Markdown files with JSON frontmatter that define how to integrate external services (sandboxes, channels, databases, tooling) into a Flue project. Used by `flue add` and `flue update` [blueprints/README.md]().
*   **`flue add`**: CLI command to fetch and apply a blueprint, scaffolding integration code [packages/cli/src/commands/add.ts]().
*   **`flue update`**: CLI command to update existing blueprint-managed integrations [packages/cli/src/commands/update.ts]().
*   **`FLUE_REGISTRY_URL`**: Environment variable to specify an alternative blueprint registry URL [packages/cli/src/commands/add.ts:10-10]().

Sources: [blueprints/README.md](), [packages/cli/src/commands/add.ts](), [packages/cli/src/commands/update.ts:10-10]()

### Channel
A verified provider ingress system for integrating Flue agents with external platforms (e.g., Slack, GitHub). Channels handle signature verification, protocol handshakes, and typed payloads, converting them into `signal`-kind `DeliveredMessage`s [packages/runtime/src/runtime/channel-routes.ts:10-10]().
*   **`conversationKey()`**: A function that derives a unique key for a conversation within a channel, binding provider threads to agent instances [packages/runtime/src/runtime/channel-routes.ts:10-10]().
*   **`signal`**: A `DeliveredMessage` of `kind: 'signal'`, used for machine-initiated turns or structured events from channels [packages/runtime/src/types.ts:69-75]().

Sources: [packages/runtime/src/runtime/channel-routes.ts:10-10](), [packages/runtime/src/types.ts:69-75]()

### Compaction
The mechanism that summarizes or truncates conversation history when the context window limit is approached [packages/runtime/src/session.ts:50-60]().
*   **`CompactionConfig`**: Configuration options for how and when compaction occurs, including thresholds and summarization strategies [packages/runtime/src/types.ts:130-130]().
*   **`ReducedConversationState`**: The state of the conversation after history has been processed through the reducer, representing a compact view of the conversation [packages/runtime/src/conversation-reducer.ts:84-84]().

Sources: [packages/runtime/src/session.ts:50-60](), [packages/runtime/src/conversation-reducer.ts:84-84](), [packages/runtime/src/types.ts:130-130]()

### ConversationRecordWriter
An interface for writing canonical conversation records to the persistence layer [packages/runtime/src/conversation-writer.ts:10-10]().

Sources: [packages/runtime/src/conversation-writer.ts:10-10]()

### ConversationStreamStore
An interface for storing and retrieving conversation event streams, forming the basis of durable streams [packages/runtime/src/runtime/conversation-stream-store.ts:10-10]().

Sources: [packages/runtime/src/runtime/conversation-stream-store.ts:10-10]()

### DeliveredMessage
The unified input shape for both `dispatch()` and direct HTTP prompts [packages/runtime/src/types.ts:66-75]().
*   **`kind: 'user'`**: A direct chat turn with `body` and optional `attachments` [packages/runtime/src/types.ts:67-67]().
*   **`kind: 'signal'`**: Structured events (e.g., webhooks) with a `type` and metadata `attributes` [packages/runtime/src/types.ts:69-75]().
*   **`DeliveredAttachment`**: An attachment included in a `kind: 'user'` message, mirroring `pi-ai`'s content structures [packages/runtime/src/types.ts:42-42]().

Sources: [packages/runtime/src/types.ts:66-75](), [CHANGELOG.md:17-17](), [packages/runtime/src/types.ts:42-42]()

### `dispatch()`
The primary function for asynchronously delivering messages or signals to an agent instance. It returns a `DispatchReceipt` immediately after admission, without waiting for agent processing [packages/runtime/src/runtime/flue-app.ts:71-74]().
*   **`DispatchReceipt`**: The receipt returned by `dispatch()`, containing the `submissionId`, `acceptedAt` timestamp, and the instance `uid` [packages/runtime/src/types.ts:136-157]().

Sources: [packages/runtime/src/runtime/flue-app.ts:71-74](), [packages/runtime/src/types.ts:136-157]()

### `DurabilityConfig`
Configuration options that control the durability behavior of agent submissions, such as retry budgets and timeouts [packages/runtime/src/types.ts:131-131]().

Sources: [packages/runtime/src/types.ts:131-131]()

### `DurableStreamError`
An error class from `@flue/sdk` indicating issues with durable stream consumption, such as stream not found or invalid offset [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `enforce_deadline`
A `FlueEvent` operation marking the signaling of a grace window and subsequent force-settlement of a submission if it exceeds its deadline [CHANGELOG.md:41-41]().

Sources: [CHANGELOG.md:41-41]()

### `extend()`
A Cloudflare-specific helper function that allows wrapping generated Durable Object classes (e.g., `Flue<PascalName>Agent`) with custom logic, such as Sentry instrumentation [packages/runtime/src/cloudflare/index.ts:10-10]().

Sources: [packages/runtime/src/cloudflare/index.ts:10-10]()

### Fiber
In the Cloudflare Workers context, a "fiber" refers to an asynchronous execution path within a Durable Object that processes a submission [CHANGELOG.md:41-41]().

Sources: [CHANGELOG.md:41-41]()

### `FlueApiError`
An error class from `@flue/sdk` representing API-level errors returned by the Flue server [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `FlueClient`
The conversation-scoped client from `@flue/sdk`, created via `createFlueClient()`, used to interact with a Flue agent instance [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `FlueEvent`
A structured event emitted by the Flue runtime, capturing various operations like model turns, tool calls, and internal state changes [packages/runtime/src/types.ts:136-136]().

Sources: [packages/runtime/src/types.ts:136-136]()

### `FlueExecutionError`
An error class from `@flue/sdk` indicating an error occurred during the agent's execution [packages/sdk/src/client.ts:10-10]().

Sources: [packages/sdk/src/client.ts:10-10]()

### `Flue<PascalName>Agent`
The naming convention for Durable Object classes generated by `@flue/vite` for each agent in a Cloudflare Workers target [packages/vite/src/cloudflare.ts:10-10]().

Sources: [packages/vite/src/cloudflare.ts:10-10]()

### Hono
A lightweight, fast, and edge-optimized web framework used by Flue for routing HTTP requests to agents and channels [packages/runtime/package.json:92-92]().

Sources: [packages/runtime/package.json:92-92]()

### `init()`
A function from `@flue/runtime` that returns an `AgentInstanceHandle` for a specific agent instance [packages/runtime/src/agent-client.ts:22-22]().

Sources: [packages/runtime/src/agent-client.ts:22-22]()

### Join Protocol
A mechanism (dispatch-while-busy) that allows new messages arriving while an agent is busy to be joined into the active execution turn [packages/runtime/src/session.ts:157-157]().

Sources: [packages/runtime/src/session.ts:157-157]()

### `just-bash`
A lightweight, pure JavaScript implementation of a Bash-like shell environment [packages/runtime/package.json:101-101]().

Sources: [packages/runtime/package.json:101-101]()

### Lease
In Node.js deployments, a lease represents a claim by a coordinator process on an agent submission, ensuring exclusive execution [packages/runtime/src/node/agent-coordinator.ts:10-10]().

Sources: [packages/runtime/src/node/agent-coordinator.ts:10-10]()

### `local()`
A `SandboxFactory` from `@flue/runtime/node` that creates a sandbox executing commands directly on the host filesystem and shell [packages/runtime/src/node/local.ts:10-10]().

Sources: [packages/runtime/src/node/local.ts:10-10]()

### `mcp__<server>__<tool>`
The naming convention for tools exposed via the Model Context Protocol (MCP) [packages/runtime/src/mcp-types.ts:10-10]().

Sources: [packages/runtime/src/mcp-types.ts:10-10]()

### `observe()`
A function from `@flue/runtime` that allows subscribing to `FlueEvent`s emitted by the runtime [packages/runtime/src/runtime/events.ts:100-100]().

Sources: [packages/runtime/src/runtime/events.ts:100-100]()

### PersistenceAdapter
An interface that defines the contract for Flue's persistence layer, abstracting away the underlying database [packages/runtime/src/adapter.ts:10-10]().
*   **`db.ts`**: Conventional file where the adapter is configured [packages/runtime/src/config.ts:10-10]().

Sources: [packages/runtime/src/adapter.ts:10-10](), [packages/runtime/src/config.ts:10-10]()

### Pi (`@earendil-works/pi-ai`)
The underlying AI model abstraction layer used by Flue [packages/runtime/package.json:88-88]().

Sources: [packages/runtime/package.json:88-88]()

### `providers config`
A configuration option within the `flue()` Vite plugin that specifies which LLM providers to bundle [packages/vite/src/index.ts:10-10]().

Sources: [packages/vite/src/index.ts:10-10]()

### SandboxFactory
An interface for creating `Sandbox` instances [packages/runtime/src/types.ts:165-165]().
*   **`SessionEnv`**: Deprecated alias for `Sandbox` [CHANGELOG.md:34-34]().
*   **`cloudflareSandbox()`**: Cloudflare-specific sandbox factory [CHANGELOG.md:32-32]().
*   **`cloudflareBindingProvider()`**: Provides access to Cloudflare Workers AI bindings [packages/runtime/src/cloudflare/workers-ai-provider.ts:10-10]().

Sources: [packages/runtime/src/types.ts:165-165](), [CHANGELOG.md:34-34](), [CHANGELOG.md:32-32](), [packages/runtime/src/cloudflare/workers-ai-provider.ts:10-10]()

### Settlement Outbox
A persistence pattern where terminal outcomes are recorded durably before being finalized [packages/runtime/src/session.ts:157-157]().

Sources: [packages/runtime/src/session.ts:157-157]()

### `setProvider()`
A function from `@flue/runtime` used to register LLM provider implementations [packages/runtime/src/runtime/providers.ts:102-102]().

Sources: [packages/runtime/src/runtime/providers.ts:102-102]()

### Skill
A reusable, self-contained piece of agent logic defined in Markdown or TypeScript [packages/runtime/src/types.ts:159-159]().

Sources: [packages/runtime/src/types.ts:159-159]()

### `start()`
A function from `@flue/runtime` used to run an agent as a standalone script or entry point [packages/runtime/src/agent-client.ts:22-22]().

Sources: [packages/runtime/src/agent-client.ts:22-22]()

### Submission
The durable record of an incoming message and its associated execution attempt [packages/runtime/src/runtime/agent-submissions.ts:49-50]().

Sources: [packages/runtime/src/runtime/agent-submissions.ts:49-50]()

### Subagent
An agent that is delegated a task by another agent [packages/runtime/src/hooks/use-subagent.ts:10-10]().

Sources: [packages/runtime/src/hooks/use-subagent.ts:10-10]()

### `ThinkingLevel`
An enum from `pi-agent-core` representing reasoning effort [packages/runtime/src/types.ts:1-1]().

Sources: [packages/runtime/src/types.ts:1-1]()

### Tool
An external function or capability invoked by an agent [packages/runtime/src/tool.ts:10-10]().

Sources: [packages/runtime/src/tool.ts:10-10]()

### `tsdown`
A TypeScript build tool used in the Flue monorepo [packages/cli/package.json:43-43]().

Sources: [packages/cli/package.json:43-43]()

### ULID
Universally Unique Lexicographically Sortable Identifier [packages/cli/package.json:37-37]().

Sources: [packages/cli/package.json:37-37]()

### `useFlueAgent`
A React hook from `@flue/react` for integrating Flue agents into React UIs [packages/react/src/index.ts:9]().

Sources: [packages/react/src/index.ts:9]()

### Valibot
A lightweight schema validation library [packages/runtime/package.json:95-95]().

Sources: [packages/runtime/package.json:95-95]()

---

## System Architecture Diagrams

### Natural Language to Code Entities
This diagram maps developer concepts to specific code symbols and files in Flue v2.0.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["SendAMessage"]
    B["DefineATool"]
    C["RunASubagent"]
    D["ObserveActivity"]
    E["ConfigureLLMProvider"]
  end

  subgraph "CodeEntitySpace"
    A --> A_CODE["dispatch()"]
    A_CODE --> A_FILE["packages/runtime/src/runtime/flue-app.ts"]
    
    B --> B_CODE["defineTool()"]
    B_CODE --> B_FILE["packages/runtime/src/tool.ts"]
    
    C --> C_CODE["useSubagent()"]
    C_CODE --> C_FILE["packages/runtime/src/hooks/use-subagent.ts"]

    D --> D_CODE["observe()"]
    D_CODE --> D_FILE["packages/runtime/src/runtime/events.ts"]

    E --> E_CODE["setProvider()"]
    E_CODE --> E_FILE["packages/runtime/src/runtime/providers.ts"]
  end
```
Sources: [packages/runtime/src/runtime/flue-app.ts:71-74](), [packages/runtime/src/tool.ts:10-10](), [packages/runtime/src/hooks/use-subagent.ts:10-10](), [packages/runtime/src/runtime/events.ts:100-100](), [packages/runtime/src/runtime/providers.ts:102-102]()

### Build & Execution Pipeline
Maps how the Vite plugin processes source code into deployable execution units.

```mermaid
graph LR
  subgraph "BuildTime"
    SRC["AgentSourceFile"]
    SCAN["agent-scan.ts"]
    VIRT["virtual:flue/*"]
    FLUE_PLUGIN["fluePlugin()"]
  end

  subgraph "RuntimeSpace"
    HAPP["flue-app.ts"]
    SESS["session.ts"]
  end

  SRC --> SCAN
  SCAN --> VIRT
  VIRT --> FLUE_PLUGIN
  FLUE_PLUGIN --> HAPP
  HAPP --> SESS
```
Sources: [packages/vite/src/agent-scan.ts:10-10](), [packages/vite/src/index.ts:10-10](), [packages/runtime/src/runtime/flue-app.ts:49-50](), [packages/runtime/src/session.ts:8-15]()

---

## Component Reference Table

| Term | Code Symbol | Primary Location | Description |
| :--- | :--- | :--- | :--- |
| **Agent Function** | `AgentFunction` | [packages/runtime/src/types.ts:110-110]() | The core logic unit in Flue v2.0. |
| **Dispatch** | `dispatch()` | [packages/runtime/src/runtime/flue-app.ts:71-74]() | Programmatic message delivery verb. |
| **Submission** | `AgentSubmission` | [packages/runtime/src/runtime/agent-submissions.ts:49-50]() | Durable operational payload of a message. |
| **Persistence** | `PersistenceAdapter` | [packages/runtime/src/adapter.ts:10-10]() | Interface for pluggable storage backends. |
| **Thinking Level** | `ThinkingLevel` | [packages/runtime/src/types.ts:1-1]() | Model reasoning effort configuration. |

Sources: [packages/runtime/src/types.ts:1-174](), [packages/runtime/src/runtime/flue-app.ts:1-189](), [packages/runtime/src/adapter.ts:10-10]()