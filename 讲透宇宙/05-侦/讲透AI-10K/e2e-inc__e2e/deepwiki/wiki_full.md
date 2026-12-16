# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples-registry.yml](.github/workflows/examples-registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/site.yml](.github/workflows/site.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/mobile-benchmark/package.json](apps/mobile-benchmark/package.json)
- [apps/testbed/package.json](apps/testbed/package.json)
- [apps/web-benchmark/package.json](apps/web-benchmark/package.json)
- [docs/ci.mdx](docs/ci.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/package.json](docs/package.json)
- [examples/icons/angular.svg](examples/icons/angular.svg)
- [package.json](package.json)
- [packages/decision/package.json](packages/decision/package.json)
- [packages/e2e/package.json](packages/e2e/package.json)
- [packages/kernel/package.json](packages/kernel/package.json)
- [packages/limrun/package.json](packages/limrun/package.json)
- [packages/mobile/package.json](packages/mobile/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/check-docs-examples.ts](scripts/check-docs-examples.ts)

</details>



`e2e` is an agentic end-to-end testing framework designed for web and mobile applications [README.md:15-15]. It bridges natural-language intent with deterministic test authoring, allowing developers to drive applications using AI agents while asserting exact application state with traditional locators and assertions in the same test file [README.md:15-28].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Goal["Natural Language Instruction ('upgrade to Pro')"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AgentAct["agent.act() [packages/e2e/src/agent/]"]
        ScreenQuery["screen.getByRole() [packages/e2e/src/locator/]"]
        Runner["Runner Engine [packages/e2e/src/run/]"]
        WebPkg["@e2e-dev/web [packages/web/]"]
        MobPkg["@e2e-dev/mobile [packages/mobile/]"]
    end

    Goal --> AgentAct
    AgentAct --> Runner
    ScreenQuery --> Runner
    Runner --> WebPkg
    Runner --> MobPkg
```

Sources: [README.md:15-28], [AGENTS.md:37-96], [packages/e2e/package.json:42-58]

## High-Level Architecture

The core framework is housed within the `packages/e2e` package, providing the test runner, CLI, SDK entrypoints, and the execution engine socket [AGENTS.md:37-59]. Platform capabilities (such as browser automation or mobile device emulation) are modularized into independent engine packages like `@e2e-dev/web` and `@e2e-dev/mobile` [AGENTS.md:77-92]. These packages communicate with core via well-defined wire contracts and JSON-RPC protocols [AGENTS.md:97-103], ensuring that core runner logic remains strictly decoupled from platform-specific automation implementations.

```mermaid
graph TD
    subgraph MonorepoLayout ["Monorepo Topology"]
        Root["e2e-monorepo [package.json]"]
        CorePkg["e2e [packages/e2e/]"]
        WebPkg["@e2e-dev/web [packages/web/]"]
        MobPkg["@e2e-dev/mobile [packages/mobile/]"]
        DecisionPkg["@e2e-dev/decision [packages/decision/]"]
        TestbedApp["apps/testbed [apps/testbed/]"]
    end

    Root --> CorePkg
    Root --> WebPkg
    Root --> MobPkg
    Root --> DecisionPkg
    Root --> TestbedApp
    CorePkg -.-> WebPkg
    CorePkg -.-> MobPkg
```

Sources: [CONTRIBUTING.md:88-98], [AGENTS.md:32-110], [package.json:11-40]

## Child Pages

The documentation is organized into focused child pages covering specific subsystems:

- **[Getting Started](#1.1)** — Installation guides, `npx e2e init` scaffolding, quickstart tutorials, `e2e.config.ts` setup, writing your first test, and using `e2e doctor`. For details, see [Getting Started](#1.1).
- **[Core Concepts](#1.2)** — Targets, engines, agent steps vs. locators, test verdicts, replay caching, fixtures, and page object model patterns. For details, see [Core Concepts](#1.2).
- **[Monorepo & Workspace Topology](#1.3)** — `pnpm` workspace structure, package boundaries across `packages/`, `apps/`, and `examples/`, build and release scripts, and changesets management. For details, see [Monorepo & Workspace Topology](#1.3).

Sources: [CONTRIBUTING.md:86-105], [README.md:38-44], [AGENTS.md:32-110]

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/skill-doctor-json-flag.md](.changeset/skill-doctor-json-flag.md)
- [docs/agent-steps.mdx](docs/agent-steps.mdx)
- [docs/core-concepts.mdx](docs/core-concepts.mdx)
- [docs/fixtures.mdx](docs/fixtures.mdx)
- [docs/migrate/cypress.mdx](docs/migrate/cypress.mdx)
- [docs/migrate/detox.mdx](docs/migrate/detox.mdx)
- [docs/migrate/maestro.mdx](docs/migrate/maestro.mdx)
- [docs/migrate/selenium.mdx](docs/migrate/selenium.mdx)
- [docs/migrate/testerarmy.mdx](docs/migrate/testerarmy.mdx)
- [docs/page-object-model.mdx](docs/page-object-model.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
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



## Purpose and Scope
This section covers the foundational setup for `e2e`, an agentic end-to-end testing framework for web and mobile platforms. It outlines installation prerequisites, project initialization via `npx e2e init`, configuration structures in `e2e.config.ts`, writing and executing a first test, and validating environment health using `e2e doctor`.

Sources: [docs/quickstart.mdx:1-46](), [docs/reference/cli.mdx:8-38]()

---

## Installation & Scaffolding (`npx e2e init`)

The `e2e` CLI is designed to scaffold projects non-destructively, preserving existing configuration and test files [packages/e2e/src/cli/init.ts:1-112](). It supports interactive prompts via `@clack/prompts` or fully automated scaffolding when invoked with `--yes` [packages/e2e/tests/unit/cli-init.test.ts:17-97]().

```mermaid
graph TD
    A["User CLI Invocation: npx e2e init"] --> B["CLI EntryPoint: main() packages/e2e/src/cli/index.ts:34"]
    B --> C["Init Wizard: init() packages/e2e/src/cli/init.ts:112"]
    C --> D["Scaffold Generator: createScaffold() packages/e2e/src/cli/init/scaffold.ts:28"]
    D --> E["Write package.json package.json"]
    D --> F["Write e2e.config.ts e2e.config.ts"]
    D --> G["Write Example Test tests/example.e2e.ts"]
    D --> H["Register MCP .mcp.json"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```

*Diagram 1: Scaffolding Flow from CLI Command to File Generation.*

Sources: [packages/e2e/src/cli/index.ts:34-49](), [packages/e2e/src/cli/init.ts:1-112](), [packages/e2e/tests/unit/cli-init.test.ts:96-140]()

---

## Configuration (`e2e.config.ts`)

The configuration file `e2e.config.ts` defines agent options, model bindings, and testing targets. It conforms to the `E2EConfig` interface [docs/quickstart.mdx:82-91]().

```ts
import type { E2EConfig } from 'e2e';
import { web } from '@e2e-dev/web';
import { gateway } from 'ai';

export default {
  agents: { default: { model: gateway('openai/gpt-6-luna-fast') } },
  targets: [{ engine: web(), app: { url: 'http://localhost:3000' } }],
} satisfies E2EConfig;
```

### Key Configuration Elements:
- **`agents`**: Configures the underlying model provider (e.g., Vercel AI Gateway via `gateway('openai/gpt-6-luna-fast')`) used for agentic steps [docs/quickstart.mdx:87-88]().
- **`targets`**: Declares test execution surfaces. Web targets use `web()` from `@e2e-dev/web`, while mobile targets use `mobile({ platform })` [docs/quickstart.mdx:84-89](), [docs/quickstart.mdx:114-119]().

```mermaid
graph TD
    A["Config File: e2e.config.ts"] --> B["Module Loader: loadConfigModule() packages/e2e/tests/integration/cli-init.test.ts:16"]
    B --> C["Config Resolver: resolveConfig() packages/e2e/tests/integration/cli-init.test.ts:18"]
    C --> D["Test Collector: collect() packages/e2e/tests/integration/cli-init.test.ts:20"]
    D --> E["Execution Registry: collect.ts"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```

*Diagram 2: Configuration Resolution and Test Collection Pipeline.*

Sources: [docs/quickstart.mdx:82-92](), [packages/e2e/tests/integration/cli-init.test.ts:14-22]()

---

## First Test Authoring & Execution

Tests are authored in TypeScript under the `tests/` directory with the `.e2e.ts` suffix [docs/quickstart.mdx:93-101](). 

```ts
import { test } from '@e2e-dev/web';
import { expect } from 'e2e';

test('app opens', async ({ app, browser }) => {
  await app.open('/');
  await expect(browser.locator('body')).toBeVisible();
});
```

### Execution Flow:
1. Run tests via `npx e2e run` [docs/quickstart.mdx:142]().
2. The runner parses options and executes tests through the orchestrator [packages/e2e/src/cli/index.ts:17]().
3. Results, traces, and artifacts are output to the configured directory (default `.e2e`) [skills/e2e/references/running.md:55]().

Sources: [docs/quickstart.mdx:93-101](), [packages/e2e/src/cli/index.ts:17](), [skills/e2e/references/running.md:14-66]()

---

## System Health Check (`e2e doctor`)

Before executing test suites, verify your runtime and environment readiness using the diagnostic command:

```bash
npx e2e doctor [--check-model]
```

`e2e doctor` validates:
- Node.js or Bun runtime versions against the minimum requirements (Node.js 24.8+ or 22.22.3+, Bun 1.4.3+) [docs/quickstart.mdx:43-45]().
- Engine and driver setup (e.g., Playwright binaries or mobile simulators/emulators) [skills/e2e/references/running.md:17-18]().
- Model gateway API keys and subscription credentials when `--check-model` is supplied [skills/e2e/references/running.md:17-18]().

Sources: [docs/quickstart.mdx:42-45](), [skills/e2e/references/running.md:17-18]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-steps.mdx](docs/agent-steps.mdx)
- [docs/core-concepts.mdx](docs/core-concepts.mdx)
- [docs/fixtures.mdx](docs/fixtures.mdx)
- [docs/migrate/cypress.mdx](docs/migrate/cypress.mdx)
- [docs/migrate/detox.mdx](docs/migrate/detox.mdx)
- [docs/migrate/maestro.mdx](docs/migrate/maestro.mdx)
- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/migrate/selenium.mdx](docs/migrate/selenium.mdx)
- [docs/migrate/testerarmy.mdx](docs/migrate/testerarmy.mdx)
- [docs/page-object-model.mdx](docs/page-object-model.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



## Purpose and Scope

This page outlines the core architectural and runtime concepts of the `e2e` framework. It details how test targets and underlying engine drivers interact, contrasts model-driven agent steps with deterministic code locators, explains model judgments (verdicts), describes trace-based replay caching, outlines the fixture extension model, and reviews page object composition.

---

## 1. Targets and Engines

A target configures an environment instance for test execution. Each target binds a user interface driver—called an **engine**—to an application setup. Engines implement the engine contract via `defineEngine`, yielding an `EngineHandle` that exposes capabilities like observation, action dispatch, and state management.

```mermaid
graph TD
  Config[""e2e.config.ts Targets Array""] -->|defines| TargetObj[""Target Definition""]
  TargetObj -->|invokes| EngineFn[""Engine Factory (e.g. web() or mobile())""]
  EngineFn -->|calls| DefineEngine[""defineEngine() [docs/reference/engine.mdx:25-45]()""]
  DefineEngine -->|returns| Handle[""EngineHandle [docs/reference/engine.mdx:73-76]()""]
  Handle -->|drives| Remote[""UI Runtime / Browser / Device""]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for engine initialization and target binding.*

Sources: `docs/reference/engine.mdx:20-76`, `skills/e2e/references/writing-tests.md:117-122`

---

## 2. Agent Steps vs. Locators

Testing in `e2e` bridges high-level semantic intent with precise element querying. 
- **Agent Steps (`agent.act`)**: Delegate actions to a vision or tree-backed model using semantic goals (e.g., `await agent.act('add a todo named {title}', { params: { title: 'Release' } })`). The model evaluates the semantic observation tree or captured screenshots to decide coordinates or interaction points.
- **Locators (`screen.getBy*`)**: Execute deterministic queries (`screen.getByRole()`, `screen.getByTestId()`, `screen.getByText()`) against the semantic observation feed. They resolve at runtime when assertions or actions (like `.tap()`, `.fill()`) execute.

```mermaid
graph TD
  TestFile[""Test Body [skills/e2e/references/writing-tests.md:27-35]()""] -->|calls agent.act| AgentExecutor[""Tool Loop / Model SDK Bindings""]
  TestFile -->|calls screen.getByRole| ScreenImpl[""ScreenImpl [packages/e2e/src/locator/screen.ts:160-168]()""]
  ScreenImpl -->|resolves expression via| LocatorEngine[""LocatorEngine [packages/e2e/src/locator/engine.ts]()""]
  AgentExecutor -->|queries observation tree| SemanticObs[""Semantic Observation Feed""]
  LocatorEngine -->|matches target nodes| NodeMatch[""SemanticNode Target""]
```
*Figure 2: Natural Language Space to Code Entity Space bridging test authoring surfaces (`agent.act` and `screen.getByRole`) to execution engine components.*

Sources: `skills/e2e/references/writing-tests.md:27-43`, `packages/e2e/src/locator/screen.ts:104-122`, `packages/e2e/src/types.ts:100-110`

---

## 3. Verdicts

Verdicts (`assert`, `waitFor`, `extract`) are model-driven or deterministic evaluations of the application state. An assertion uses a model judge or locator condition to evaluate criteria against observation snapshots and optional masked screenshots (`VisionMode`).

- `assert`: Evaluates a single judgment condition, supporting optional bounded viewport exploration (`AssertOptions`).
- `waitFor`: Polls a condition at a specified `interval` until a `timeout` occurs.
- `extract`: Structured data extraction from the current view.

Sources: `packages/e2e/src/types.ts:111-181`, `skills/e2e/references/writing-tests.md:29-34`

---

## 4. Replay Cache & Traces

To optimize model execution costs and accelerate test suites, completed model steps and non-deterministic agent decisions can be stored in a **Replay Cache**. 
- Recorded actions and verdicts generate trace entries managed by `TraceCacheStore`.
- Subsequent runs attempt to match anchors and relocate target elements using cached deterministic locators or recorded action hashes, bypassing unnecessary model generation rounds when application states match.

Sources: `packages/e2e/src/types.ts:1-40`, `packages/e2e/tests/types/sdk-types.ts:133-136`

---

## 5. Fixtures

Fixtures provide lazy, modular dependency injection for test scopes. Built-in fixtures include `app`, `screen`, `agent`, `platform`, `browser`, and `device`. Custom fixtures are constructed via `test.extend()`, supporting setup and teardown logic separated by `use()`.

```ts
const wsTest = test.extend<{ ws: Ws }>({ 
  ws: async ({ browser }, use) => { 
    await use(await seed()); 
    await drop(); 
  } 
});
```
Sources: `skills/e2e/references/writing-tests.md:78-80, 111-123`

---

## 6. Page Objects

Page objects encapsulate domain-specific component interactions and screen selectors, separating test scripts from UI layout details. They typically accept the `Screen` or `App` fixtures in their constructors or methods to perform scoped queries and actions.

Sources: `skills/e2e/references/writing-tests.md:22-42`, `docs/page-object-model.mdx`

---

# Page: Monorepo & Workspace Topology

# Monorepo & Workspace Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile-benchmark/package.json](apps/mobile-benchmark/package.json)
- [apps/testbed/package.json](apps/testbed/package.json)
- [apps/web-benchmark/package.json](apps/web-benchmark/package.json)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/decision/CHANGELOG.md](packages/decision/CHANGELOG.md)
- [packages/decision/package.json](packages/decision/package.json)
- [packages/e2e/CHANGELOG.md](packages/e2e/CHANGELOG.md)
- [packages/e2e/package.json](packages/e2e/package.json)
- [packages/eas/CHANGELOG.md](packages/eas/CHANGELOG.md)
- [packages/eas/package.json](packages/eas/package.json)
- [packages/github/CHANGELOG.md](packages/github/CHANGELOG.md)
- [packages/github/package.json](packages/github/package.json)
- [packages/kernel/CHANGELOG.md](packages/kernel/CHANGELOG.md)
- [packages/kernel/package.json](packages/kernel/package.json)
- [packages/lightpanda/package.json](packages/lightpanda/package.json)
- [packages/limrun/CHANGELOG.md](packages/limrun/CHANGELOG.md)
- [packages/limrun/package.json](packages/limrun/package.json)
- [packages/mobile/CHANGELOG.md](packages/mobile/CHANGELOG.md)
- [packages/mobile/package.json](packages/mobile/package.json)
- [packages/smol/package.json](packages/smol/package.json)
- [packages/testmu/CHANGELOG.md](packages/testmu/CHANGELOG.md)
- [packages/testmu/package.json](packages/testmu/package.json)
- [packages/web/CHANGELOG.md](packages/web/CHANGELOG.md)
- [packages/web/package.json](packages/web/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This section covers the structural layout, workspace organization, script orchestration, and release management workflows of the `e2e` monorepo. The repository is managed using `pnpm` workspaces [pnpm-lock.yaml:4-10]() and leverages `@changesets/cli` for versioning and publishing packages to the npm registry.

---

## Workspace Layout & Package Topology

The repository houses the core testing framework SDK, CLI, runner, and specialized engine plugins, along with reference applications, benchmarks, and documentation tools. Package interdependencies are declared using `workspace:*` specifiers to ensure seamless local development and atomic updates.

```mermaid
graph TD
    Root["e2e-monorepo (package.json)"] --> Core["packages/e2e"]
    Root --> Web["packages/web (@e2e-dev/web)"]
    Root --> Mobile["packages/mobile (@e2e-dev/mobile)"]
    Root --> Integrations["packages/ (kernel, limrun, github, etc.)"]
    Root --> Apps["apps/ (web-benchmark, mobile-benchmark, testbed)"]
    
    Core -.->|"peer / workspace"| Web
    Core -.->|"peer / workspace"| Mobile
    Apps -->|"depends on"| Core
    Apps -->|"depends on"| Web
    Apps -->|"depends on"| Mobile

    subgraph "Workspace Importers"
        Root
        Core
        Web
        Mobile
        Integrations
        Apps
    end
```

**Sources:** `[package.json:1-60]()`, `[packages/e2e/package.json:1-158]()`, `[packages/web/package.json:1-73]()`, `[packages/mobile/package.json:1-89]()`, `[pnpm-lock.yaml:4-10]()`

---

## Core Packages & Modules

The monorepo separates concerns by dividing code into distinct functional packages under `packages/` and executable/benchmark environments under `apps/`:

| Path | Package Name | Role & Description |
| :--- | :--- | :--- |
| `packages/e2e` | `e2e` | Core SDK, CLI binary (`bin.js`), test runner, agent subsystem, and MCP server [packages/e2e/package.json:1-88](). |
| `packages/web` | `@e2e-dev/web` | Playwright/CDP-based web automation engine [packages/web/package.json:1-73](). |
| `packages/mobile` | `@e2e-dev/mobile` | Mobile engine for iOS and Android built on `agent-device` [packages/mobile/package.json:1-89](). |
| `packages/github` | `@e2e-dev/github` | GitHub Actions reporter for pull request integration [packages/github/package.json:1-65](). |
| `packages/kernel` | `@e2e-dev/kernel` | Hosted browser integration via Kernel SDK [packages/kernel/package.json:1-70](). |
| `packages/limrun` | `@e2e-dev/limrun` | Hosted mobile device provider integration [packages/limrun/package.json:1-69](). |
| `apps/web-benchmark` | `@e2e-dev/web-benchmark` | Next.js-based benchmark web application and test suites [apps/web-benchmark/package.json:1-31](). |
| `apps/mobile-benchmark` | `@e2e-dev/mobile-benchmark` | Expo/React Native benchmark mobile application [apps/mobile-benchmark/package.json:1-47](). |

**Sources:** `[packages/e2e/package.json:1-88]`, `[packages/web/package.json:1-74]`, `[packages/mobile/package.json:1-89]`, `[packages/github/package.json:1-65]`, `[packages/kernel/package.json:1-70]`, `[packages/limrun/package.json:1-69]`, `[apps/web-benchmark/package.json:1-31]`, `[apps/mobile-benchmark/package.json:1-47]()`

---

## Build & Release Scripts

Script orchestration is coordinated through the root `package.json` and individual package scripts [package.json:11-40](). The root configuration provides aggregated commands to build, test, lint, and validate peer dependency ranges across all workspace members.

```mermaid
graph TD
    CommandBuild["pnpm run build"] --> FilterE2E["pnpm --filter e2e run build"]
    CommandBuild --> FilterWeb["pnpm --filter @e2e-dev/web run build"]
    CommandBuild --> FilterMobile["pnpm --filter @e2e-dev/mobile run build"]
    CommandBuild --> FilterOthers["pnpm --filter ... run build"]

    FilterE2E --> ScriptPrepare["scripts/prepare-build.ts"]
    ScriptPrepare --> TSC["tsc --project tsconfig.build.json"]
    TSC --> Stamp["scripts/stamp-dist.ts"]

    CommandCheck["pnpm run check"] --> Lint["pnpm run lint (oxlint)"]
    CommandCheck --> Typecheck["pnpm run typecheck"]
    CommandCheck --> PeerRanges["scripts/check-peer-ranges.ts"]
    CommandCheck --> ChangesetBumps["scripts/check-changeset-bumps.ts"]

    subgraph "Root Orchestration"
        CommandBuild
        CommandCheck
    end
```

**Sources:** `[package.json:11-40]`, `[packages/e2e/package.json:86-93]()`

---

## Changesets & Versioning Workflow

Package releases and version synchronization are managed via `@changesets/cli`. Changesets track changes at the PR level through markdown files generated in `.changeset/`, ensuring accurate semantic version bumps and changelog generation across interdependent packages.

1. **Recording Changes**: When modifying code, contributors run `pnpm changeset` to create a changeset record detailing patch, minor, or major version intents [package.json:27]().
2. **Versioning Packages**: The release pipeline executes `changeset version`, which consumes recorded changesets, updates `package.json` versions, and regenerates changelogs (such as `[packages/e2e/CHANGELOG.md:1-42]()`).
3. **Peer Range Restoration**: The versioning script automatically invokes `scripts/restore-peer-ranges.ts` and updates workspace sync states before committing [package.json:28]().
4. **Publishing**: `changeset publish` builds all packages and pushes artifacts to the npm registry under public access configurations [package.json:29](), [packages/e2e/package.json:36-40]().

**Sources:** `[package.json:27-31]`, `[packages/e2e/CHANGELOG.md:1-42]`, `[packages/e2e/package.json:36-40]()`

---

# Page: Public SDK & Test Authoring API

# Public SDK & Test Authoring API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [docs/reference/test.mdx](docs/reference/test.mdx)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



The Public SDK & Test Authoring API (`e2e`) provides the primary programming model for writing agentic end-to-end tests [skills/e2e/references/writing-tests.md:1-22](). It exposes test registration primitives, fixtures (`screen`, `app`, `agent`), locator queries, and assertion engines that operate uniformly across web and mobile targets [skills/e2e/references/writing-tests.md:111-123](). 

As a PARENT page, this document gives a high-level overview of the public surface exported from `e2e`. Detailed technical breakdowns are maintained in the respective child pages.

---

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Test["User Test Script (.e2e.ts)"]
        NL_Query["Semantic Text & Role Queries"]
        NL_Goal["Agent Natural Language Goals"]
    end
    subgraph "Code_Entity_Space"
        CE_Test["test / describe / test.extend [skills/e2e/references/writing-tests.md:52-80]"]
        CE_Screen["Screen / Locator API [packages/e2e/src/locator/screen.ts:104-123]"]
        CE_Expect["expect() & AsyncExpectation [packages/e2e/tests/types/sdk-types.ts:20-22]"]
    end
    NL_Test --> CE_Test
    NL_Query --> CE_Screen
    NL_Goal --> CE_Expect
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping Test Authoring Concepts to SDK Code Entities*
Sources: [skills/e2e/references/writing-tests.md:52-80](), [packages/e2e/src/locator/screen.ts:104-123](), [packages/e2e/tests/types/sdk-types.ts:20-22]()

---

## 2.1 Test, Fixtures and Configuration Types

The test authoring syntax revolves around `test`, `describe`, setup hooks (`beforeEach`, `afterEach`, `beforeAll`, `afterAll`), and fixture composition via `test.extend` [skills/e2e/references/writing-tests.md:52-80](). Declarations execute synchronously during module import, registering test structures into the runner's registry [skills/e2e/references/writing-tests.md:59-60]().

Built-in fixtures like `app`, `screen`, and `agent` are lazy-loaded per test attempt, while custom fixtures allow modular resource provisioning [skills/e2e/references/writing-tests.md:111-123](). Configuration definitions are validated against the `E2EConfig` interface.

For details, see [Test, Fixtures and Configuration Types](#2.1).

Sources: [skills/e2e/references/writing-tests.md:52-123](), [packages/e2e/src/types.ts:1-33]()

---

## 2.2 Locators & Screen Queries

The `screen` fixture provides lazy query methods (`getByRole`, `getByLabel`, `getByPlaceholder`, `getByText`, `getByDisplayValue`, `getByTestId`) that construct a declarative `Locator` expression tree [docs/reference/screen.mdx:8-35](). Locators evaluate dynamically when actions or assertions execute, supporting role normalization, accessible naming rules, and shadow DOM piercing [docs/reference/screen.mdx:8-11]().

Actions performed on locators (`tap`, `fill`, `click`, etc.) translate high-level UI instructions into engine-level primitive events under the hood.

For details, see [Locators & Screen Queries](#2.2).

Sources: [docs/reference/screen.mdx:8-59](), [packages/e2e/src/locator/screen.ts:104-123]()

---

## 2.3 Assertions and expect()

The `expect()` function wraps values, screen locators, and async expectations to perform retrying assertions, visibility checks, and property validations [packages/e2e/tests/types/sdk-types.ts:20-53](). It manages polling windows, assertion timeouts, and visual snapshot comparison routines.

Expectations distinguish between synchronous value assertions (`ValueExpectation`), document screen states (`ScreenExpectation`), and asynchronous polling flows (`AsyncExpectation`) [packages/e2e/tests/types/sdk-types.ts:20-53]().

For details, see [Assertions and expect()](#2.3).

Sources: [packages/e2e/tests/types/sdk-types.ts:20-53]()

---

## 2.4 Configuration Resolution & Errors

The configuration pipeline (`resolveConfig`) loads TypeScript/JavaScript configurations, computes config digests, resolves project paths, and establishes timeout defaults. Errors encountered during setup, validation, or execution adhere to a strict `AgentError` taxonomy mapped to precise exit codes [packages/e2e/src/types.ts:1-16]().

For details, see [Configuration Resolution & Errors](#2.4).

Sources: [packages/e2e/src/types.ts:1-16]()

---

```mermaid
graph TD
    subgraph "Execution_Pipeline"
        Config["resolveConfig() [packages/e2e/src/types.ts]"] --> Registry["test / describe [skills/e2e/references/writing-tests.md]"]
        Registry --> Locator["screen.getByRole() [docs/reference/screen.mdx]"]
        Locator --> Assert["expect() [packages/e2e/tests/types/sdk-types.ts]"]
    end
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Public API Execution Flow Architecture*
Sources: [packages/e2e/src/types.ts:1-16](), [skills/e2e/references/writing-tests.md:52-80](), [docs/reference/screen.mdx:8-35](), [packages/e2e/tests/types/sdk-types.ts:20-53]()

---

# Page: Test, Fixtures and Configuration Types

# Test, Fixtures and Configuration Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/reference/app.mdx](docs/reference/app.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [docs/reference/test.mdx](docs/reference/test.mdx)
- [packages/e2e/src/agent/act.ts](packages/e2e/src/agent/act.ts)
- [packages/e2e/src/agent/index.ts](packages/e2e/src/agent/index.ts)
- [packages/e2e/src/agent/invocation.ts](packages/e2e/src/agent/invocation.ts)
- [packages/e2e/src/agent/prompts.ts](packages/e2e/src/agent/prompts.ts)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/run/fixtures.ts](packages/e2e/src/run/fixtures.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/integration/agent.test.ts](packages/e2e/tests/integration/agent.test.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [packages/e2e/tests/unit/fixture-runtime.test.ts](packages/e2e/tests/unit/fixture-runtime.test.ts)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



## Purpose and Scope
This page details the public SDK test-authoring primitives, registration patterns, hook lifecycle management, custom fixture extension via `test.extend`, the `TestFixtures` interface, and global configuration definitions anchored around `E2EConfig`. It governs how tests are structured, executed, and configured across web and mobile engines.

Sources: `skills/e2e/references/writing-tests.md:1-128` [skills/e2e/references/writing-tests.md:1-128](), `packages/e2e/src/types.ts:1-181` [packages/e2e/src/types.ts:1-181]()

---

## 1. Test Registration, Scoping, and Lifecycle Hooks

Tests and suites are registered synchronously at import time using `test` and `describe` primitives exported from target packages like `@e2e-dev/web` or `@e2e-dev/mobile`. Asynchronous bodies during test collection trigger a `COLLECTION_ERROR`. 

Lifecycle hooks (`beforeEach`, `afterEach`, `beforeAll`, `afterAll`) control test setup and teardown phases:
- `beforeEach` runs per attempt, receiving active test fixtures.
- `afterEach` runs after test completion (including failures) with a dedicated cleanup budget.
- `beforeAll` runs per suite realm (or serial group), whereas `afterAll` handles cleanup on `config.cleanupTimeout`.

```ts
import { beforeEach, describe, test } from '@e2e-dev/web';
import { expect } from 'e2e';

describe('todos', { tags: ['todos'] }, () => {
  beforeEach(async ({ app }) => {
    await app.open('/todos');
  });

  test('adds and completes a todo', async ({ agent, screen, browser }) => {
    await agent.act('add a todo named {title}', { params: { title: 'Write the release notes' } });
    await expect(screen.getByRole('listitem')).toHaveCount(1);
  });
});
```

Sources: `skills/e2e/references/writing-tests.md:52-110` [skills/e2e/references/writing-tests.md:52-110]()

---

## 2. Fixture Extension and `TestFixtures` Interface

Built-in fixtures are lazily evaluated and destructured per test parameter signature. Custom fixtures are registered via `test.extend()`, which constructs extended fixture graphs mapped across test runs.

### Built-in Fixtures
- `app` (`App`): Controls application navigation, recording, and URL states.
- `screen` (`Screen`): Builds lazy locators via queries like `getByRole`, `getByText`, etc.
- `agent` (`Agent`): Drives agentic flows via `agent.act()`, `agent.assert()`, `agent.waitFor()`, and `agent.extract()`.
- `platform` (`string`): Identifies the executing platform (`web`, `ios`, `android`, etc.).
- `browser` (`Browser`): Browser-specific controls (imported from `@e2e-dev/web`).
- `device` (`Device`): Mobile-specific controls (imported from `@e2e-dev/mobile`).
- `session` (`SetupSession`): Restores state saved via `test.setup`.

```ts
const wsTest = test.extend<{ ws: Ws }>({
  ws: async ({ browser }, use) => {
    const workspace = await seed();
    await use(workspace);
    await drop();
  }
});
wsTest('uses the workspace', async ({ ws }) => {
  // test body using ws fixture
});
```

Sources: `skills/e2e/references/writing-tests.md:111-128` [skills/e2e/references/writing-tests.md:111-128](), `packages/e2e/src/run/fixtures.ts:1-151` [packages/e2e/src/run/fixtures.ts:1-151]()

---

## 3. Configuration Types and `E2EConfig`

Global configurations are defined using the `E2EConfig` type, specifying targets, engine bindings, timeouts, reporters, and execution options. Engines are validated and frozen through `defineEngine`.

```ts
import type { E2EConfig } from 'e2e';
import { kiosk } from './src/index.ts';

export default {
  targets: [{ name: 'kiosk', engine: kiosk({ host: 'kiosk.local' }) }],
} satisfies E2EConfig;
```

`defineEngine` validates engine specs, computing capabilities and enforcing correct SPI signatures (`spiVersion: 1`).

Sources: `docs/reference/engine.mdx:49-57` [docs/reference/engine.mdx:49-57](), `docs/reference/engine.mdx:60-107` [docs/reference/engine.mdx:60-107]()

---

## 4. Execution & Fixture Wiring Architecture

The following diagram bridges the natural language conceptual space to the underlying code entities handling test context initialization and fixture injection.

Title: "Fixture Resolution and Attempt Environment Mapping"
```mermaid
graph TD
  A["TestFileImport"] -->| "registers" | B["describe / test"]
  B -->| "triggers runner" | C["createFixtures(environment: AttemptEnvironment)"]
  C -->| "builds ledger" | D["sessionLedger"]
  C -->| "instantiates" | E["createScreenContext"]
  E -->| "initializes" | F["LocatorEngine"]
  C -->| "instantiates" | G["createAgentFixture"]
  G -->| "manages" | H["Invocation"]
  
  style C fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
```

Sources: `packages/e2e/src/run/fixtures.ts:149-151` [packages/e2e/src/run/fixtures.ts:149-151](), `packages/e2e/src/locator/screen.ts:103-106` [packages/e2e/src/locator/screen.ts:103-106](), `packages/e2e/src/agent/index.ts:74-74` [packages/e2e/src/agent/index.ts:74-74]()

---

Title: "Engine Definition & Target Resolution"
```mermaid
graph TD
  Config["e2e.config.ts (E2EConfig)"] -->| "defines targets" | Target["ResolvedTarget"]
  Target -->| "passes spec" | EngineDef["defineEngine(spec: Engine)"]
  EngineDef -->| "validates & freezes" | Handle["EngineHandle"]
  Handle -->| "exposes capabilities" | Caps["ReadonlySet<EngineCapability>"]
  Handle -->| "drives session" | Session["TargetSession"]

  style EngineDef fill:none,stroke:#000,stroke-width:1px
  style Handle fill:none,stroke:#000,stroke-width:1px
```

Sources: `docs/reference/engine.mdx:60-76` [docs/reference/engine.mdx:60-76](), `docs/reference/engine.mdx:136-166` [docs/reference/engine.mdx:136-166]()

---

# Page: Locators & Screen Queries

# Locators & Screen Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/testbed/tests/check.e2e.ts](apps/testbed/tests/check.e2e.ts)
- [apps/testbed/tests/filechooser.e2e.ts](apps/testbed/tests/filechooser.e2e.ts)
- [apps/testbed/tests/locator-convenience.e2e.ts](apps/testbed/tests/locator-convenience.e2e.ts)
- [docs/reference/expect.mdx](docs/reference/expect.mdx)
- [packages/e2e/src/engine/resolve.ts](packages/e2e/src/engine/resolve.ts)
- [packages/e2e/src/expect/async.ts](packages/e2e/src/expect/async.ts)
- [packages/e2e/src/internal/roles.ts](packages/e2e/src/internal/roles.ts)
- [packages/e2e/src/locator/engine.ts](packages/e2e/src/locator/engine.ts)
- [packages/e2e/src/locator/expression.ts](packages/e2e/src/locator/expression.ts)
- [packages/e2e/tests/helpers/fixture-pages/home.ts](packages/e2e/tests/helpers/fixture-pages/home.ts)
- [packages/e2e/tests/integration/scripted-actions.test.ts](packages/e2e/tests/integration/scripted-actions.test.ts)
- [packages/e2e/tests/integration/scripted-reads.test.ts](packages/e2e/tests/integration/scripted-reads.test.ts)
- [packages/e2e/tests/integration/web-platform.test.ts](packages/e2e/tests/integration/web-platform.test.ts)
- [packages/e2e/tests/unit/expect-async-attributes.test.ts](packages/e2e/tests/unit/expect-async-attributes.test.ts)
- [packages/e2e/tests/unit/expression.test.ts](packages/e2e/tests/unit/expression.test.ts)
- [packages/e2e/tests/unit/locator-action-options.test.ts](packages/e2e/tests/unit/locator-action-options.test.ts)
- [packages/e2e/tests/unit/locator-basics.test.ts](packages/e2e/tests/unit/locator-basics.test.ts)
- [packages/e2e/tests/unit/locator-engine.test.ts](packages/e2e/tests/unit/locator-engine.test.ts)
- [packages/mobile/src/locate.ts](packages/mobile/src/locate.ts)
- [packages/mobile/tests/unit/locate.test.ts](packages/mobile/tests/unit/locate.test.ts)
- [packages/web/tests/integration/upload-actions.test.ts](packages/web/tests/integration/upload-actions.test.ts)

</details>



## Purpose & Scope
This page details the public test-authoring and internal execution architecture for locators, screen queries, and asynchronous assertions in the `e2e` framework. It covers the construction of immutable `LocatorExpression` trees via `screen.getBy*`, the runner-owned polling and strictness rules implemented by `LocatorEngine`, locator action validations (including modifiers and option safety checks), and asynchronous matchers (`expect(locator)`).

Sources: `packages/e2e/src/locator/expression.ts`, `packages/e2e/src/locator/engine.ts`, `packages/e2e/src/expect/async.ts`

---

## 1. Locator Expressions & Query Builders (`screen.getBy*`)

Test authors interact with the screen via `screen` queries which produce immutable `LocatorExpression` objects. These builders are defined in `packages/e2e/src/locator/expression.ts`.

Supported query factories include:
- `getByRole(role, options)`: Maps roles and aliases (such as `img` mapping to `image`) to a semantic query tree [packages/e2e/src/locator/expression.ts:9-38]().
- `getByText()`, `getByLabel()`, `getByPlaceholder()`, `getByDisplayValue()`: Text-family query expressions [packages/e2e/src/locator/expression.ts:45-63]().
- `getByTestId()`: Test ID query expressions [packages/e2e/src/locator/expression.ts:65-82]().
- `.filter()` and `.nth()` / `.first()` / `.last()`: Chains filters and indexing over base queries [packages/e2e/src/locator/expression.ts:93-124]().

```mermaid
graph TD
    NL1[""getByRole('button', { name: 'Save' })""] -->|Calls| RE1["roleQuery()"]
    NL2[""getByLabel('Email')""] -->|Calls| RE2["textQuery('label', ...)"]
    NL3[""getByTestId('items')""] -->|Calls| RE3["testIdQuery(...)"]
    NL4[""locator.filter({ hasText: 'Beta' })""] -->|Calls| RE4["filterExpression()"]
    
    RE1 --> E["LocatorExpression (kind: 'query')"]
    RE2 --> E
    RE3 --> E
    RE4 --> E2["LocatorExpression (kind: 'filter')"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridging Natural Language Space query methods to `LocatorExpression` code entities.*

Sources: `packages/e2e/src/locator/expression.ts`, `packages/e2e/tests/unit/expression.test.ts`

---

## 2. Locator Engine Resolution & Polling (`LocatorEngine`)

When a test performs an action or assertion on a locator, `LocatorEngine` (`packages/e2e/src/locator/engine.ts`) manages query resolution, strictness checking, retries on stale nodes, and timeouts.

### Key Resolution Mechanics
- **Polling Loop**: Retries node resolution until elements match criteria or the operation deadline expires.
- **Node Staleness (`NODE_STALE`)**: If an engine throws an `EngineError` with code `NODE_STALE` and `retryable: true`, the runner re-resolves the expression using the remaining budget [packages/e2e/tests/unit/locator-engine.test.ts:80-94]().
- **Secure Field Protection**: `denySecureRead()` prevents reading values, text, or attributes from secure fields (e.g., password inputs), ensuring withheld values are reported as redacted rather than empty [packages/e2e/src/locator/engine.ts:48-56]().

```mermaid
graph TD
    Start[""LocatorEngine.read() / perform()""] --> CheckBudget["Check AttemptBudget & Deadline"]
    CheckBudget --> CallSession["session.locate(expression, operation)"]
    CallSession --> EngineEval["Engine implementation (e.g. Web/Mobile)"]
    EngineEval -->|Returns NodeRefs| ValidateStrict["Strictness & Match Count Check"]
    EngineEval -->|Throws NODE_STALE| CatchStale{"Retryable?"}
    CatchStale -->|Yes| CheckBudget
    CatchStale -->|No| ThrowErr["Reject with LOCATOR_NOT_FOUND"]
    ValidateStrict -->|1 match| Success["Proceed to Read/Action"]
    ValidateStrict -->|0 matches| PollOrTimeout{"Deadline Expired?"}
    PollOrTimeout -->|No| Sleep["Sleep POLL_INTERVAL_MS"] --> CheckBudget
    PollOrTimeout -->|Yes| ThrowZero["Reject LOCATOR_NOT_FOUND"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: `LocatorEngine` execution and retry control flow.*

Sources: `packages/e2e/src/locator/engine.ts`, `packages/e2e/tests/unit/locator-engine.test.ts`

---

## 3. Locator Actions

Locator actions execute behaviors on resolved nodes. All action options are validated strictly before lookup to prevent silent failures or unintended operations [packages/e2e/tests/unit/locator-action-options.test.ts:1-72]().

### Option & Modifier Safeguards
- **Unknown Options**: Passing unsupported options like `{ trial: true }` or `{ force: true }` throws an `INVALID_ARGUMENT` `TestError` immediately before any node is resolved or steps are recorded [packages/e2e/tests/unit/locator-action-options.test.ts:64-72]().
- **Modifiers**: Action methods such as `tap()`, `click()`, and `doubleTap()` accept `{ modifiers: ['Shift', 'Control', ...] }`. If the underlying engine does not declare `tapModifiers: true`, the runner rejects the call with `UNSUPPORTED_CAPABILITY` [packages/e2e/tests/unit/locator-action-options.test.ts:119-126]().

Sources: `packages/e2e/tests/unit/locator-action-options.test.ts`, `packages/e2e/src/locator/engine.ts`

---

## 4. Async Locator Assertions (`expect(locator)`)

Locator assertions are asynchronous, poll until timeout, and evaluate state or content matchers [docs/reference/expect.mdx:50-76]().

### Matcher Categories
- **State Matchers**: `toBeVisible`, `toBeHidden`, `toBeAttached`, `toBeEnabled`, `toBeDisabled`, `toBeChecked`, `toBeSelected`, `toBeExpanded`, `toBeFocused` [docs/reference/expect.mdx:58-74]().
- **Text & Value Matchers**: `toHaveText`, `toContainText`, `toHaveValue`, `toHaveAccessibleName` [docs/reference/expect.mdx:70-74]().
- **Set Matchers**: `toHaveCount` [docs/reference/expect.mdx:73]().

Implemented inside `AsyncExpectationImpl` (`packages/e2e/src/expect/async.ts`), each assertion records a step (`assert`), tracks sample history (`SampleHistory`), and enforces security restrictions (e.g. preventing reads on secure fields) [packages/e2e/src/expect/async.ts:135-180]().

Sources: `packages/e2e/src/expect/async.ts`, `docs/reference/expect.mdx`, `packages/e2e/tests/integration/web-platform.test.ts`

---

# Page: Assertions and expect()

# Assertions and expect()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/expect.mdx](docs/reference/expect.mdx)
- [packages/e2e/src/expect/async.ts](packages/e2e/src/expect/async.ts)
- [packages/e2e/src/expect/attempt.ts](packages/e2e/src/expect/attempt.ts)
- [packages/e2e/src/expect/index.ts](packages/e2e/src/expect/index.ts)
- [packages/e2e/src/expect/poll.ts](packages/e2e/src/expect/poll.ts)
- [packages/e2e/src/expect/values.ts](packages/e2e/src/expect/values.ts)
- [packages/e2e/src/locator/engine.ts](packages/e2e/src/locator/engine.ts)
- [packages/e2e/tests/helpers/fixture-pages/home.ts](packages/e2e/tests/helpers/fixture-pages/home.ts)
- [packages/e2e/tests/integration/web-platform.test.ts](packages/e2e/tests/integration/web-platform.test.ts)
- [packages/e2e/tests/unit/expect-async-attributes.test.ts](packages/e2e/tests/unit/expect-async-attributes.test.ts)
- [packages/e2e/tests/unit/expect-poll.test.ts](packages/e2e/tests/unit/expect-poll.test.ts)
- [packages/e2e/tests/unit/expect-values.test.ts](packages/e2e/tests/unit/expect-values.test.ts)
- [packages/e2e/tests/unit/locator-engine.test.ts](packages/e2e/tests/unit/locator-engine.test.ts)

</details>



## Purpose and Scope

This page documents the architecture, implementation details, and public SDK interface for the `expect()` assertion subsystem in the `e2e` framework. It covers synchronous value matchers (`ValueExpectation`), asynchronous locator-based polling assertions (`AsyncExpectation`), screenshot and screen matchers (`ScreenExpectation`), polling utilities (`expect.poll`), soft assertions (`expect.soft`), and engine-contributed fixture matchers.

Sources: `docs/reference/expect.mdx:1-48](), [packages/e2e/src/expect/async.ts:1-24](), [packages/e2e/src/expect/values.ts:1-10]()`

---

## Architecture and Dispatch

The `expect()` entry point dynamically routes incoming arguments based on their type to construct the appropriate expectation runner. 

```mermaid
graph TD
    A["expect(arg)"] --> B{"Arg Type?"}
    B -->|"Locator"| C["AsyncExpectationImpl (packages/e2e/src/expect/async.ts)"]
    B -->|"Screen"| D["ScreenExpectation (packages/e2e/src/expect/screen.ts)"]
    B -->|"Expectable Fixture"| E["Engine Matcher Set (Expectable<E>)"]
    B -->|"Value / Promise"| F["ValueExpectationImpl (packages/e2e/src/expect/values.ts)"]
    
    C --> G["LocatorEngine Polling"]
    F --> H["Synchronous Matcher Evaluation"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for `expect()` routing.*

Engine fixtures that implement `Expectable<E>` attach custom matcher sets via `expectable` extensions, returning engine-specific assertions like `expect(browser).toHaveURL()`. Plain values and settled promises are forwarded to `ValueExpectationImpl`.

Sources: `docs/reference/expect.mdx:39-47](), [packages/e2e/src/expect/async.ts:135-144](), [packages/e2e/src/expect/values.ts:43-54]()`

---

## Locator Assertions (`AsyncExpectation`)

`expect(locator)` returns an `AsyncExpectation` instance implemented by `AsyncExpectationImpl`. Each matcher polls the target node(s) until the predicate holds or its timeout expires.

### Implementation of Polling Matchers

Polling is coordinated through `LocatorEngine` and `SampleHistory`. The `MatcherSpec` interface defines how samples are evaluated against DOM state:

```mermaid
graph TD
    subgraph "AsyncExpectation Execution"
        I["AsyncExpectationImpl.poll()"] --> J["StepRecorder.run('assertion', api, label)"]
        J --> K["LocatorEngine.deadline()"]
        K --> L["pollReads() loop"]
        L --> M["SampleHistory.record()"]
        M --> N["MatcherSpec.predicate(sample)"]
        N -->|Pass| O["Return Success"]
        N -->|Fail/Timeout| P["Throw TestError(ASSERTION_FAILED)"]
    end

    style I fill:#fff,stroke:#000,stroke-width:2px
    style J fill:#fff,stroke:#000,stroke-width:2px
    style K fill:#fff,stroke:#000,stroke-width:2px
    style L fill:#fff,stroke:#000,stroke-width:2px
    style M fill:#fff,stroke:#000,stroke-width:2px
    style N fill:#fff,stroke:#000,stroke-width:2px
    style O fill:#fff,stroke:#000,stroke-width:2px
    style P fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram 2: Code entity execution flow for asynchronous locator assertions.*

### Secure Fields and Policy Denials

When reading values, text, or attributes from nodes marked as secure fields (`node.states?.secure === true`), `denySecureRead()` intercepts the operation and throws a `ConfigurationError` with code `POLICY_DENIED`. This prevents sensitive test transcript leakage.

```ts
export function denySecureRead(nodes: readonly SemanticNode[], label: string): void {
  if (nodes.some((node) => node.states?.secure === true)) {
    throw new ConfigurationError('POLICY_DENIED', `reading values from a secure field is denied: ${label}`);
  }
}
```

Sources: `packages/e2e/src/locator/engine.ts:48-56](), [packages/e2e/src/expect/async.ts:32-61](), [packages/e2e/tests/unit/expect-async-attributes.test.ts:26-46]()`

---

## Value Assertions (`ValueExpectation`)

Synchronous assertions on plain values are handled by `ValueExpectationImpl`, which leverages `@vitest/expect` equality primitives (`equals`, `iterableEquality`, `subsetEquality`) for deep structural comparisons.

### Key Matchers
* `toBe(expected)`: Uses `Object.is` for strict identity checking.
* `toEqual(expected)`: Performs recursive structural equality, ignoring `undefined` properties and class constructor differences.
* `toMatchObject(expected)`: Validates that an object contains a subset of properties matching `expected`.
* `toHaveLength(expected)`: Asserts numeric length on strings, arrays, sets, or iterables.
* `toHaveProperty(path, expected?)`: Verifies nested properties via dotted path strings or key arrays.

Failures throw a `TestError` with code `ASSERTION_FAILED`. Custom error messages passed as the second argument to `expect(value, message)` prefix the failure detail.

Sources: `packages/e2e/src/expect/values.ts:43-176](), [packages/e2e/tests/unit/expect-values.test.ts:18-125]()`

---

## Polling with `expect.poll`

`expect.poll(read, options?)` repeatedly executes a synchronous or asynchronous `read` function until its chained value matcher passes or the deadline is reached.

### Polling Execution Mechanics

* **Timeouts & Intervals**: Controlled via `PollOptions` (`timeout` defaulting to `assertionTimeout` or `5000ms`, `interval` defaulting to `POLL_INTERVAL_MS`).
* **Attempt Integration**: Bounded by the active test attempt budget (`AttemptBudget`) published via `publishAttempt()`.
* **Error Suppression**: Assertion failures (`ASSERTION_FAILED`) thrown by the inner matcher during intermediate polls are treated as "not yet" conditions and suppressed until the deadline expires. Other errors (such as unhandled network exceptions) abort the poll immediately.

```ts
async function pollMatcher(
  read: () => unknown,
  options: PollOptions,
  negated: boolean,
  name: ValueMatcherName,
  args: unknown[],
  scopeSignal: AbortSignal | undefined,
): Promise<unknown>
```

Sources: `packages/e2e/src/expect/poll.ts:97-154](), [packages/e2e/src/expect/attempt.ts:10-27](), [packages/e2e/tests/unit/expect-poll.test.ts:57-140]()`

---

## Screenshot and Screen Matchers

`expect(screen)` provides visual regression capabilities via `ScreenExpectation`.
* `toHaveScreenshot(name, options?)`: Captures a screenshot from the active engine surface and compares it against baseline images stored in the project's artifact repository.
* Options control threshold tolerances, max diff pixel counts, and animation masking.

Sources: `docs/reference/expect.mdx:32-35](), [packages/e2e/src/expect/screenshot.ts:1-25]()`

---

## Soft Assertions

`expect.soft(actual)` (and soft variants of locator/value matchers) records test assertion failures without immediately throwing or aborting test execution. 
* Collected failures are stored in the active `SoftFailures` instance linked through `PublishedAttempt`.
* At the end of the test step or body, accumulated soft failures are flushed and turned into test errors if any exist.

Sources: `docs/reference/expect.mdx:11-36](), [packages/e2e/src/expect/attempt.ts:20-21](), [packages/e2e/src/expect/soft.ts:1-40]()`

---

# Page: Configuration Resolution & Errors

# Configuration Resolution & Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [docs/reference/config.mdx](docs/reference/config.mdx)
- [docs/reference/errors.mdx](docs/reference/errors.mdx)
- [packages/e2e/src/agent/public.ts](packages/e2e/src/agent/public.ts)
- [packages/e2e/src/cli/signals.ts](packages/e2e/src/cli/signals.ts)
- [packages/e2e/src/config/compiled-files.ts](packages/e2e/src/config/compiled-files.ts)
- [packages/e2e/src/config/diagnose.ts](packages/e2e/src/config/diagnose.ts)
- [packages/e2e/src/config/esm-hooks.ts](packages/e2e/src/config/esm-hooks.ts)
- [packages/e2e/src/config/load.ts](packages/e2e/src/config/load.ts)
- [packages/e2e/src/config/resolve.ts](packages/e2e/src/config/resolve.ts)
- [packages/e2e/src/config/tsconfig.ts](packages/e2e/src/config/tsconfig.ts)
- [packages/e2e/src/index.ts](packages/e2e/src/index.ts)
- [packages/e2e/src/internal/errors.ts](packages/e2e/src/internal/errors.ts)
- [packages/e2e/tests/integration/typescript-loader.test.ts](packages/e2e/tests/integration/typescript-loader.test.ts)
- [packages/e2e/tests/unit/cli-signals.test.ts](packages/e2e/tests/unit/cli-signals.test.ts)
- [packages/e2e/tests/unit/config.test.ts](packages/e2e/tests/unit/config.test.ts)
- [packages/e2e/tests/unit/diagnose.test.ts](packages/e2e/tests/unit/diagnose.test.ts)
- [packages/e2e/tests/unit/errors.test.ts](packages/e2e/tests/unit/errors.test.ts)
- [packages/e2e/tests/unit/esm-hooks.test.ts](packages/e2e/tests/unit/esm-hooks.test.ts)
- [packages/e2e/tests/unit/project-references.test.ts](packages/e2e/tests/unit/project-references.test.ts)
- [packages/e2e/tests/unit/typescript.test.ts](packages/e2e/tests/unit/typescript.test.ts)
- [plugins/e2e/skills/e2e/references/debugging.md](plugins/e2e/skills/e2e/references/debugging.md)
- [scripts/check-error-codes.test.ts](scripts/check-error-codes.test.ts)
- [scripts/check-error-codes.ts](scripts/check-error-codes.ts)
- [scripts/error-codes.ts](scripts/error-codes.ts)
- [skills/e2e/references/debugging.md](skills/e2e/references/debugging.md)

</details>



## Purpose and Scope

This page covers the configuration discovery, TypeScript/ESM loading pipeline, the `resolveConfig` normalization process, the generation of the `configDigest`, and the runner's error taxonomy (`AgentError` and associated exit codes). 

The configuration subsystem transforms raw user-defined objects (`E2EConfig`) into fully bound, validated internal configurations (`ResolvedConfig`), while the error handling engine enforces deterministic exit code mappings across different failure classes.

Sources:
- `packages/e2e/src/config/resolve.ts:1-107`
- `packages/e2e/src/config/load.ts:1-61`
- `packages/e2e/src/internal/errors.ts:1-10`

---

## Configuration Discovery & Loading Pipeline

The configuration lifecycle begins with discovery, handled by `discoverConfig`, which searches upward from the current working directory (`cwd`) to locate configuration files such as `e2e.config.ts` or `e2e.config.js`.

### Discovery Rules (`discoverConfig`)
- If an explicit configuration path is passed via command-line arguments, it is validated using `node:fs` checks [packages/e2e/src/config/load.ts:35-40]().
- Otherwise, the subsystem searches parent directories up to the repository root (`.git` presence) looking for valid TypeScript (`e2e.config.ts`, `e2e.config.mts`) or JavaScript (`e2e.config.js`, `e2e.config.mjs`) names [packages/e2e/src/config/load.ts:41-60]().
- Ambiguous configurations (e.g., both `.ts` and `.mts` present) throw a `CONFIG_AMBIGUOUS` `ConfigurationError` [packages/e2e/src/config/load.ts:45-50]().

### TypeScript & ESM Loading (`loadConfigModule`)
Once discovered, the configuration file is evaluated using e2e's custom ESM loader hooks (`registerLoader`, `freshModuleURL`) defined in `packages/e2e/src/config/esm-hooks.ts`. This allows configuration modules written in modern TypeScript to run natively across Node.js and Bun runtimes without prior separate compilation steps [packages/e2e/src/config/load.ts:139-148]() and [packages/e2e/src/config/esm-hooks.ts:1-42]().

```mermaid
graph TD
    A["discoverConfig(cwd, explicitPath)"] --> B{"explicitPath provided?"}
    B -- "Yes" --> C["path.resolve(cwd, explicitPath)"]
    B -- "No" --> D["Traverse parents upward to .git"]
    C --> E{"File exists?"}
    E -- "No" --> F["Throw CONFIG_NOT_FOUND"]
    E -- "Yes" --> G["Return DiscoveredConfig"]
    D --> H{"Multiple configs found?"}
    H -- "Yes" --> I["Throw CONFIG_AMBIGUOUS"]
    H -- "No" --> J{"Config found?"}
    J -- "No" --> K["Return undefined configPath"]
    J -- "Yes" --> G
    G --> L["loadConfigModule(configPath)"]
    L --> M["registerLoader() in esm-hooks.ts"]
    M --> N["importFresh(configPath)"]
    N --> O["E2EConfig Object"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Configuration Discovery and Loading Data Flow*

Sources:
- `packages/e2e/src/config/load.ts:35-148`
- `packages/e2e/src/config/esm-hooks.ts:1-55`

---

## Resolution Pipeline (`resolveConfig`)

After loading the raw `E2EConfig` object, the pipeline passes the data into `resolveConfig` (`packages/e2e/src/config/resolve.ts`). This function normalizes options, merges CLI overrides, validates constraints, and computes a unique `configDigest`.

### Key Transformation Steps
1. **Defaults Application**: Fills in missing parameters such as `timeout` (120,000ms), `launchTimeout` (60,000ms), `actionTimeout` (30,000ms), `assertionTimeout` (5,000ms), and `tests` globs (`tests/**/*.e2e.ts`) [packages/e2e/tests/unit/config.test.ts:78-90]().
2. **Target Binding**: Validates engines, binds app URLs or commands, and allocates test targets using `bindTargets` and `resolveTargets` [packages/e2e/src/config/resolve.ts:33-35]().
3. **Secret & Credential Resolution**: Maps `config.secrets` and `config.credentials` into immutable maps (`ResolvedSecret`, `ResolvedCredential`) [packages/e2e/src/config/resolve.ts:98-105]().
4. **Config Digest Computation**: Uses `canonicalDigest` and `sha256Hex` over the normalized configuration fields to produce `configDigest`, ensuring test recordings and cache decisions are bound to configuration parity [packages/e2e/src/config/resolve.ts:8-8, 106]().

```mermaid
graph TD
    A["E2EConfig (Raw Module)"] --> B["resolveConfig(raw, cliOverrides, options)"]
    B --> C["Apply Default Values & Safe Int Validation"]
    C --> D["bindTargets() & resolveTargets()"]
    D --> E["Resolve credentials and secrets maps"]
    E --> F["canonicalDigest() & sha256Hex()"]
    F --> G["ResolvedConfig Output (with configDigest)"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: `resolveConfig` Resolution Pipeline*

Sources:
- `packages/e2e/src/config/resolve.ts:1-107`
- `packages/e2e/tests/unit/config.test.ts:78-90`

---

## AgentError Taxonomy & Exit Codes

The runner classifies agent and infrastructure failures into a closed set of categories and codes. Each error instance carries an `AgentError` classification that dictates the process exit code [docs/reference/errors.mdx:8-80]() and [packages/e2e/src/internal/errors.ts:1-10, 138-143]().

### Error Categories and Exit Codes

| Category | Exit Code | Description |
| --- | ---: | --- |
| `test` | 1 | Failure caused by test assertion or unsupported step action [docs/reference/errors.mdx:33-40]() |
| `configuration` | 2 | Missing secrets, invalid config structures, or unserved models [docs/reference/errors.mdx:33-40]() |
| `infrastructure` | 3 | Environment unreachable, app startup failures, or engine crashes [docs/reference/errors.mdx:33-40]() |
| `internal` | 4 | Reserved for runner invariant violations (never raised by first-party code) [docs/reference/errors.mdx:49-50]() |
| `interrupted` | 130 | Execution interrupted by user signal (`SIGINT`) [docs/reference/errors.mdx:33-40]() |

### Core `AgentError` Structure

The `AgentError` class extends standard JavaScript errors to carry structured diagnostic facts [docs/reference/errors.mdx:66-80]():

- `code`: Closed union of type `AgentErrorCode` (e.g., `AUTH_CREDENTIAL_UNAVAILABLE`, `ENVIRONMENT_UNAVAILABLE`, `APP_UNREACHABLE`) [docs/reference/errors.mdx:67-68]().
- `category`: Maps directly to the exit code table (`test`, `configuration`, `infrastructure`, `internal`, `interrupted`) [docs/reference/errors.mdx:69-70]().
- `retryable`: Boolean flag indicating if the underlying step can be retried safely [docs/reference/errors.mdx:71]().
- `details`: Structured metadata including locator expressions, expected/observed values, and wait times [docs/reference/errors.mdx:72-73]().

```mermaid
graph TD
    A["Thrown Error / Engine Failure"] --> B["AgentError Class"]
    B --> C["category Property"]
    C --> D["test -> Exit 1"]
    C --> E["configuration -> Exit 2"]
    C --> F["infrastructure -> Exit 3"]
    C --> G["internal -> Exit 4"]
    C --> H["interrupted -> Exit 130"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Error Classification & Exit Code Mapping*

Sources:
- `docs/reference/errors.mdx:8-80`
- `packages/e2e/src/internal/errors.ts:138-143`

---

# Page: Agent Subsystem

# Agent Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/executors.mdx](docs/executors.mdx)
- [docs/reference/agent.mdx](docs/reference/agent.mdx)
- [packages/e2e/src/agent/action-names.ts](packages/e2e/src/agent/action-names.ts)
- [packages/e2e/src/agent/primitives.ts](packages/e2e/src/agent/primitives.ts)
- [packages/e2e/tests/integration/agent-policy.test.ts](packages/e2e/tests/integration/agent-policy.test.ts)
- [packages/e2e/tests/unit/agent-grammar-tools.test.ts](packages/e2e/tests/unit/agent-grammar-tools.test.ts)
- [plugins/e2e/skills/e2e/references/agent.md](plugins/e2e/skills/e2e/references/agent.md)
- [skills/e2e/references/agent.md](skills/e2e/references/agent.md)

</details>



This page provides a high-level overview of the model-driven agent subsystem in `e2e`, which powers natural language interaction workflows via `agent.act`, `agent.assert`, `agent.waitFor`, and `agent.extract` [docs/reference/agent.mdx:8-12](). The subsystem translates human goals into deterministic engine operations using structured tool grammars, a model observation feed, a tool-loop execution chassis, and a replay cache.

```mermaid
graph TD
  NLP["Natural Language Space: 'add a todo named Buy milk'"] -->|agent.act| FX["agent fixture api"]
  FX --> TL["createToolLoopExecutor (docs/executors.mdx:14)"]
  TL --> GT["createGrammarTools (packages/e2e/src/agent/primitives.ts:4)"]
  GT --> TN["GRAMMAR_TOOL_NAMES (packages/e2e/src/agent/action-names.ts:77)"]
  TN --> EN["Engine Dispatch & Semantic Nodes"]
```
*Sources: [docs/reference/agent.mdx:8-12](), [docs/executors.mdx:14](), [packages/e2e/src/agent/primitives.ts:4](), [packages/e2e/src/agent/action-names.ts:77]()*

---

## 3.1 Agent Primitives & Grammar Tools

The foundational building blocks of the agent loop consist of AI SDK tool definitions mapped directly to engine action grammars, a verdict evaluation tool (`complete_step`), and action dispatchers [packages/e2e/src/agent/primitives.ts:1-10](). These tools enforce strict closed schemas [packages/e2e/tests/unit/agent-grammar-tools.test.ts:77-84]() where any undeclared field (such as unauthorized custom selectors) fails validation.

For details, see [Agent Primitives & Grammar Tools](#3.1).

*Sources: [packages/e2e/src/agent/primitives.ts:1-10](), [packages/e2e/tests/unit/agent-grammar-tools.test.ts:77-84]() *

---

## 3.2 Observation Pipeline

Before a model evaluates any step, the observation pipeline captures a fresh, redacted state of the application screen. This includes semantic node text trees, bounding metadata, and optional masked visual screenshots depending on vision mode settings and target capabilities [skills/e2e/references/agent.md:4-5]().

For details, see [Observation Pipeline](#3.2).

*Sources: [skills/e2e/references/agent.md:4-5]()*

---

## 3.3 Tool Loop, Models and Executors

The agent execution relies on `createToolLoopExecutor` or custom `StepExecutor` implementations [docs/executors.mdx:14-16](). The tool-loop chassis manages multi-turn conversation histories, prompt rendering, provider error recovery (such as `CONTEXT_OVERFLOW`), tool call guards, and model usage budgeting.

```mermaid
graph TD
  Step["runStep(ctx)"] --> Loop["ToolLoopExecutor (docs/executors.mdx:14)"]
  Loop --> Turns["Model Turns & Tool Call Batch"]
  Turns --> Guard["guard() check"]
  Guard --> Actions["ctx.actions dispatcher"]
```
*Sources: [docs/executors.mdx:14-16]()*

For details, see [Tool Loop, Models and Executors](#3.3).

*Sources: [docs/executors.mdx:14-16]()*

---

## 3.4 Replay Cache & Traces

To optimize performance and ensure test determinism, agent steps record interactions into a replay cache. Subsequent runs match steps against recorded traces using semantic anchors and spatial relocation heuristics, bypassing model inference when views remain stable.

For details, see [Replay Cache & Traces](#3.4).

*Sources: [skills/e2e/references/agent.md:15]() *

---

## 3.5 Explore Mode

The `e2e explore` command implements goal-driven autonomous exploration, combining planning loops, custom finding reporting tools (`report_finding`), and state inspection to systematically discover user journeys and verify application invariants [packages/e2e/src/agent/action-names.ts:69]() .

For details, see [Explore Mode](#3.5).

*Sources: [packages/e2e/src/agent/action-names.ts:69]() *

---

# Page: Agent Primitives & Grammar Tools

# Agent Primitives & Grammar Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/executors.mdx](docs/executors.mdx)
- [docs/reference/agent.mdx](docs/reference/agent.mdx)
- [packages/e2e/src/agent/act-validation.ts](packages/e2e/src/agent/act-validation.ts)
- [packages/e2e/src/agent/action-names.ts](packages/e2e/src/agent/action-names.ts)
- [packages/e2e/src/agent/error.ts](packages/e2e/src/agent/error.ts)
- [packages/e2e/src/agent/interactive-step.ts](packages/e2e/src/agent/interactive-step.ts)
- [packages/e2e/src/agent/phases.ts](packages/e2e/src/agent/phases.ts)
- [packages/e2e/src/agent/primitives.ts](packages/e2e/src/agent/primitives.ts)
- [packages/e2e/tests/integration/agent-fallback-handoff.test.ts](packages/e2e/tests/integration/agent-fallback-handoff.test.ts)
- [packages/e2e/tests/integration/agent-policy.test.ts](packages/e2e/tests/integration/agent-policy.test.ts)
- [packages/e2e/tests/unit/act-validation.test.ts](packages/e2e/tests/unit/act-validation.test.ts)
- [packages/e2e/tests/unit/agent-grammar-tools.test.ts](packages/e2e/tests/unit/agent-grammar-tools.test.ts)
- [packages/e2e/tests/unit/agent-phases.test.ts](packages/e2e/tests/unit/agent-phases.test.ts)
- [plugins/e2e/skills/e2e/references/agent.md](plugins/e2e/skills/e2e/references/agent.md)
- [skills/e2e/references/agent.md](skills/e2e/references/agent.md)

</details>



## Purpose and Scope

Page 3.1 describes the foundational runtime primitives, grammar builders, and validation pipelines that power the e2e model-driven agent subsystem. It details how engine capabilities are translated into strict AI SDK tools via `createGrammarTools`, how step conclusions are governed by `createVerdictTool`, how input instructions and parameters undergo safety and schema validation, and how execution phases are uniformly instrumented using `instrumentPhase`.

Sources: `packages/e2e/src/agent/primitives.ts:1-10]`, `packages/e2e/src/agent/act-validation.ts:1-5]`, `packages/e2e/src/agent/phases.ts:1-6]()`

---

## 1. Action Vocabulary & Grammar Tool Definitions

The e2e agent interacts with applications through an explicit, closed grammar. The function `createGrammarTools` constructs AI SDK tool definitions dynamically based on the target engine's supported verbs [packages/e2e/src/agent/primitives.ts:1-10](), [packages/e2e/tests/unit/agent-grammar-tools.test.ts:77-84](). 

### Schema Enforcement and Closed Boundaries
To prevent the model from injecting arbitrary or unsupported parameters (such as `force` or `selector`), every grammar tool is built using a strict Zod schema wrapper (`schemaTool`) [packages/e2e/src/agent/primitives.ts:88-96](), [packages/e2e/tests/unit/agent-grammar-tools.test.ts:2-5](). Unrecognized keys cause Zod validation issues (`unrecognized_keys`), which are returned directly to the model as a tool execution failure rather than silently stripped [packages/e2e/src/agent/primitives.ts:85-87](), [packages/e2e/tests/unit/agent-grammar-tools.test.ts:68-75]().

### Screen Output Encoding
Actions that modify or read the screen return a `ScreenOutput` (either raw text or structured text combined with base64-encoded pixel buffers) [packages/e2e/src/agent/primitives.ts:112-133](). The helper function `screenModelOutput` formats this into standard AI SDK multimodal content structures, ensuring pixels are never passed raw as unstructured JSON [packages/e2e/src/agent/primitives.ts:112-133]().

Sources: `packages/e2e/src/agent/primitives.ts:1-148]`, `packages/e2e/tests/unit/agent-grammar-tools.test.ts:1-126]()`

---

## 2. The Verdict Tool & Closed Conclusion Policy

Agent steps must terminate with a definitive status. This is governed by `createVerdictTool`, which exposes the `complete_step` tool to the model [packages/e2e/src/agent/primitives.ts:135-143]().

### Verdict Rules and Blocked Codes
- **Passed**: Indicates the application satisfied the step requirements [packages/e2e/src/agent/primitives.ts:76-79]().
- **Failed**: Indicates a product failure (mapped to `ACTION_FAILED` or similar codes) [packages/e2e/src/agent/primitives.ts:29-44]().
- **Blocked**: Indicates an environmental, credential, or test setup obstacle (requires a valid code from `AGENT_CODE_TABLE`) [packages/e2e/src/agent/primitives.ts:76-79](), [packages/e2e/src/agent/error.ts:26-58]().

The first accepted verdict finalized by the model becomes immutable for that step invocation [packages/e2e/src/agent/primitives.ts:140-143]().

Sources: `packages/e2e/src/agent/primitives.ts:135-148]`, `packages/e2e/src/agent/error.ts:1-58]()`

---

## Diagram: Natural Language Space to Code Entity Space — Action & Verdict Dispatch

```mermaid
graph TD
  NL[""NaturalLanguageInstruction('add a todo')"""] --> ValInst[""validateInstruction(instruction)""]
  ValInst --> ActDispatch[""dispatchAgentStep(runtime, spec, agent)""]
  ActDispatch --> Tools[""createGrammarTools(ctx, options)""]
  Tools --> ModelLoop[""ModelLoop(AI SDK Toolset)""]
  ModelLoop --> CompleteStep[""complete_step({status, summary})""]
  CompleteStep --> VerdictTool[""createVerdictTool().verdict()""]
  VerdictTool --> ErrorClass[""toAgentError(cause) / AgentError""]

  sub-sections-sources:
  Sources: packages/e2e/src/agent/act-validation.ts:26-39, packages/e2e/src/agent/primitives.ts:76-143, packages/e2e/src/agent/error.ts:136-147
```

---

## 3. Act Validation & Parameter Sanitization

Before an agent invocation begins, input parameters and instruction strings undergo rigorous validation to secure execution context and preserve cache stability [packages/e2e/src/agent/act-validation.ts:1-15]().

### Key Functions
- `validateInstruction(instruction, api)`: Performs NFC normalization and enforces the 8 KiB maximum byte length restriction [packages/e2e/src/agent/act-validation.ts:26-39]().
- `validateActOptions(options, extraArguments)`: Checks options objects, explicitly blocking unsupported capabilities like `schema` or `vision` inside `agent.act` [packages/e2e/src/agent/act-validation.ts:50-90]().
- `validateParams(params, api)`: Parses parameters, extracts `Secret` instances into secure references, and records `unique()` templates for replay cache parameterization [packages/e2e/src/agent/act-validation.ts:104-130]().
- `redactParams(params, templates, redact, api)`: Applies redaction functions across keys and leaf values while keeping pointer locations synchronized for caching [packages/e2e/src/agent/act-validation.ts:139-145]().

Sources: `packages/e2e/src/agent/act-validation.ts:1-145]`, `packages/e2e/tests/unit/act-validation.test.ts:1-85]()`

---

## 4. Execution Phases & Instrumentation

To maintain observability without code drift across different execution tiers, agent actions run through standardized phase instrumentation [packages/e2e/src/agent/phases.ts:1-6]().

### Core Instrumentation Utilities
- `instrumentPhase(host, spec, body, detail)`: Wraps execution blocks, broadcasts active UI states to the `StepRecorder` via `host.steps.activity()`, handles success/failure event logging, and translates raw errors via `toAgentError` [packages/e2e/src/agent/phases.ts:79-117]().
- `boundedOperation(engine, actionTimeout, deadline)`: Restricts engine operations to individual action timeouts capped by the broader step deadline [packages/e2e/src/agent/phases.ts:23-29]().
- `retryingObserve(options)`: Automatically retries screen captures when transient hydration or navigation document losses occur [packages/e2e/src/agent/phases.ts:166-173]().
- `checkStepClock(options)`: Evaluates abort signals and elapsed step timeouts to throw `STEP_TIMEOUT` or `CANCELLED` errors cleanly [packages/e2e/src/agent/phases.ts:132-150]().

Sources: `packages/e2e/src/agent/phases.ts:1-173]()`

---

## Diagram: Natural Language Space to Code Entity Space — Phase Instrumentation & Error Pipeline

```mermaid
graph TD
  Goal[""UserPrompt('invite {email}')""] --> PhaseHost[""instrumentPhase(host, PhaseSpec, body)""]
  PhaseHost --> Observe[""retryingObserve({ capture })""]
  Observe --> BoundedOp[""boundedOperation(engine, actionTimeout, deadline)""]
  BoundedOp --> EngineExec[""Engine SPI: observe() / perform()""]
  EngineExec -->|Success| RecordPass[""StepRecorder.recordEvent({ status: 'passed' })""]
  EngineExec -->|Failure| ErrorTranslate[""toAgentError(cause)""]
  ErrorTranslate --> AgentErr[""throw new AgentError(code, explanation)""]

  sub-sections-sources:
  Sources: packages/e2e/src/agent/phases.ts:23-173, packages/e2e/src/agent/error.ts:97-120
```

---

# Page: Observation Pipeline

# Observation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/screenshot-late-navigation.md](.changeset/screenshot-late-navigation.md)
- [.changeset/scroll-until-lazy-page.md](.changeset/scroll-until-lazy-page.md)
- [packages/e2e/src/agent/action-dispatcher.ts](packages/e2e/src/agent/action-dispatcher.ts)
- [packages/e2e/src/agent/observation-feed.ts](packages/e2e/src/agent/observation-feed.ts)
- [packages/e2e/src/agent/observation.ts](packages/e2e/src/agent/observation.ts)
- [packages/e2e/src/agent/screen-update.ts](packages/e2e/src/agent/screen-update.ts)
- [packages/e2e/tests/helpers/fixture-app.ts](packages/e2e/tests/helpers/fixture-app.ts)
- [packages/e2e/tests/integration/agent-act-pixel-tools.test.ts](packages/e2e/tests/integration/agent-act-pixel-tools.test.ts)
- [packages/e2e/tests/integration/agent-scroll-pages.test.ts](packages/e2e/tests/integration/agent-scroll-pages.test.ts)
- [packages/e2e/tests/unit/agent-observation.test.ts](packages/e2e/tests/unit/agent-observation.test.ts)
- [packages/e2e/tests/unit/agent-screen-update.test.ts](packages/e2e/tests/unit/agent-screen-update.test.ts)
- [packages/web/tests/integration/screenshot-navigation.test.ts](packages/web/tests/integration/screenshot-navigation.test.ts)

</details>



## Purpose and Scope

The Observation Pipeline is responsible for capturing, redacting, budgeting, and serializing application state from engine surfaces into token-bounded semantic snapshots and pixel evidence for the agent subsystem. It bridges raw engine outputs (`Observation`) with model consumption through `prepareObservation`, manages historical lookup rings via `ObservationFeed`, and calculates minimal textual diffs through `ScreenPresenter`.

Sources: `packages/e2e/src/agent/observation.ts:1-154`, `packages/e2e/src/agent/observation-feed.ts:1-165`, `packages/e2e/src/agent/screen-update.ts:1-111`

---

## 1. Engine Observation Ingestion & Preparation

Engines emit raw observations containing a semantic node tree, viewport metadata, and optional screenshot data (`Observation`). The pipeline transforms these raw payloads into `AgentObservation` via `prepareObservation`.

```mermaid
graph TD
    sub5["RawEngineObservation"] -->|packages/e2e/src/agent/observation.ts:73| sub6["prepareObservation"]
    sub6 -->|redactNode| sub7["RedactedNodeTree"]
    sub6 -->|clearPixels| sub8["PixelSecurityCheck"]
    sub7 -->|indexNodes| sub9["NodeMapAndParents"]
    sub8 -->|MASKING_UNPROVEN| sub10["WithheldOrPassedPixels"]
    sub9 --> sub11["SemanticAgentObservation"]
    sub10 --> sub11
```
*Figure 1: Data flow from raw engine observations to model-ready semantic or pixel observations.*

Sources: `packages/e2e/src/agent/observation.ts:73-154`, `packages/e2e/tests/unit/agent-observation.test.ts:33-84`

The preparation phase enforces strict security and sizing guarantees:
- **Redaction**: Every node string and field is passed through `redactNode`, replacing secret values with their stable secret ledger identifiers [packages/e2e/src/agent/observation.ts:63-72]().
- **Byte Budgeting**: The serialized tree text is clamped against `maxBytes`. If truncation occurs, `TRUNCATION_MARKER` or `ENGINE_TRUNCATION_MARKER` is appended [packages/e2e/src/agent/observation.ts:116-123]().
- **Pixel Withholding**: Pixels are withheld with `MASKING_UNPROVEN` if the engine cannot prove that all secure nodes are covered by masked regions [packages/e2e/src/agent/observation.ts:104-116]().

---

## 2. The Observation Feed (`ObservationFeed`)

Step-level observations are managed by `ObservationFeed`, which maintains the ring of recent semantic observations, tracks visible text for assertion validation, and coordinates settle modes [packages/e2e/src/agent/observation-feed.ts:79-112]().

```mermaid
graph TD
    sub12["StepExecution"] -->|probe/settleNow| sub13["ObservationFeed"]
    sub13 -->|queue.run| sub14["observeNow"]
    sub14 -->|retryingObserve| sub15["EngineSession"]
    sub15 --> sub16["AgentObservation"]
    sub13 -->|MAX_RECENT_OBSERVATIONS| sub17["RecentObservationRing"]
    sub13 -->|MAX_SHOWN_TEXTS| sub18["ShownTextRegistry"]
```
*Figure 2: Component architecture of the ObservationFeed and its integration with step execution queues.*

Sources: `packages/e2e/src/agent/observation-feed.ts:79-165`, `packages/e2e/src/agent/observation.ts:1-60`

Key functions and properties:
- `probe(mode)`: Captures cache evidence in queue order, updating the opening look if no action steps have run [packages/e2e/src/agent/observation-feed.ts:148-154]().
- `settleNow(mode)`: Settles the screen left by the previous action according to the specified settle mode [packages/e2e/src/agent/observation-feed.ts:162-164]().
- `shownText()`: Returns a set of all text strings displayed on screens during the step, used for validating typed values [packages/e2e/src/agent/observation-feed.ts:125-127]().

---

## 3. Differential Screen Updates (`ScreenPresenter`)

To optimize token consumption, `ScreenPresenter` transmits the first screen capture in full and subsequent captures as differential updates (additions, modifications, and removals) using stable node IDs [packages/e2e/src/agent/screen-update.ts:1-19]().

```mermaid
graph TD
    sub19["ExecutorObservation"] -->|ScreenPresenter.update| sub20["indexScreen"]
    sub20 -->|Compare with Previous| sub21["DiffCalculator"]
    sub21 -->|Additions/Changes/Removals| sub22{Exceeds Diff Limits?}
    sub22 -->|Yes| sub23["RenderFullIntersection"]
    sub22 -->|No| sub24["RenderDeltaText"]
```
*Figure 3: Decision flow for generating differential screen updates versus full-screen fallbacks.*

Sources: `packages/e2e/src/agent/screen-update.ts:111-151`, `packages/e2e/tests/unit/agent-screen-update.test.ts:24-89`

Diff generation rules:
- If modifications exceed `MAX_DIFF_LINES` (60) or `MAX_DIFF_SHARE` (0.5), the presenter falls back to rendering the entire screen [packages/e2e/src/agent/screen-update.ts:26-31]().
- When semantic captures are unavailable (`treeUnavailable: true`), the presenter emits an unavailable tree marker fallback and forces screenshot usage [packages/e2e/tests/unit/agent-screen-update.test.ts:25-45]().

---

## 4. Vision Modes & Pixel Fallbacks

When semantic trees are insufficient or explicitly requested alongside visual context, the pipeline handles multimodal inputs:
- **Pixel Mode Activation**: Once a screenshot is sent to the model via `ScreenPresenter`, the step enters pixel mode [packages/e2e/src/agent/screen-update.ts:11-19]().
- **Navigation & Race Handling**: Surface screenshot routines in engines (such as Playwright surface implementations) handle execution context destructions during page navigations by retrying captures under secure masking [packages/web/tests/integration/screenshot-navigation.test.ts:1-120]().

Sources: `packages/web/tests/integration/screenshot-navigation.test.ts:1-137`, `packages/e2e/src/agent/screen-update.ts:111-135`

---

# Page: Tool Loop, Models and Executors

# Tool Loop, Models and Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.mdx](docs/models.mdx)
- [docs/reference/app.mdx](docs/reference/app.mdx)
- [packages/e2e/src/agent/act.ts](packages/e2e/src/agent/act.ts)
- [packages/e2e/src/agent/default-agent.ts](packages/e2e/src/agent/default-agent.ts)
- [packages/e2e/src/agent/executor.ts](packages/e2e/src/agent/executor.ts)
- [packages/e2e/src/agent/index.ts](packages/e2e/src/agent/index.ts)
- [packages/e2e/src/agent/invocation.ts](packages/e2e/src/agent/invocation.ts)
- [packages/e2e/src/agent/message-shape.ts](packages/e2e/src/agent/message-shape.ts)
- [packages/e2e/src/agent/model/provider-hints.ts](packages/e2e/src/agent/model/provider-hints.ts)
- [packages/e2e/src/agent/model/sdk.ts](packages/e2e/src/agent/model/sdk.ts)
- [packages/e2e/src/agent/model/tool-choice.ts](packages/e2e/src/agent/model/tool-choice.ts)
- [packages/e2e/src/agent/prompts.ts](packages/e2e/src/agent/prompts.ts)
- [packages/e2e/src/agent/tool-loop.ts](packages/e2e/src/agent/tool-loop.ts)
- [packages/e2e/src/config/agent.ts](packages/e2e/src/config/agent.ts)
- [packages/e2e/src/run/fixtures.ts](packages/e2e/src/run/fixtures.ts)
- [packages/e2e/tests/helpers/fake-loop-model.ts](packages/e2e/tests/helpers/fake-loop-model.ts)
- [packages/e2e/tests/helpers/scripted-model.ts](packages/e2e/tests/helpers/scripted-model.ts)
- [packages/e2e/tests/integration/agent.test.ts](packages/e2e/tests/integration/agent.test.ts)
- [packages/e2e/tests/unit/agent-config.test.ts](packages/e2e/tests/unit/agent-config.test.ts)
- [packages/e2e/tests/unit/fixture-runtime.test.ts](packages/e2e/tests/unit/fixture-runtime.test.ts)
- [packages/e2e/tests/unit/message-shape.test.ts](packages/e2e/tests/unit/message-shape.test.ts)
- [packages/e2e/tests/unit/no-output-error.test.ts](packages/e2e/tests/unit/no-output-error.test.ts)
- [packages/e2e/tests/unit/openai-second-turn.test.ts](packages/e2e/tests/unit/openai-second-turn.test.ts)
- [packages/e2e/tests/unit/provider-hints.test.ts](packages/e2e/tests/unit/provider-hints.test.ts)
- [packages/e2e/tests/unit/tool-loop-prefix.test.ts](packages/e2e/tests/unit/tool-loop-prefix.test.ts)
- [packages/e2e/tests/unit/tool-loop-tool-choice.test.ts](packages/e2e/tests/unit/tool-loop-tool-choice.test.ts)

</details>



### Purpose and Scope

This page covers the core execution mechanics of the `e2e` agent subsystem: the tool-loop chassis, model SDK bindings, provider hints, tool-choice management, and custom `StepExecutor` integrations [packages/e2e/src/agent/tool-loop.ts:1-152](). While the harness owns test orchestration, budgets, and observation captures, the reasoning loop and model adapter manage iterative action execution and model-driven verifications.

Sources: [packages/e2e/src/agent/tool-loop.ts:1-152](), [packages/e2e/src/agent/executor.ts:1-166]()

---

### 1. The Tool Loop Chassis

The tool-loop chassis (`packages/e2e/src/agent/tool-loop.ts`) provides a provider-independent loop for running AI SDK model turns until a verdict (`complete_step`) is reached or a runtime limit is hit [packages/e2e/src/agent/tool-loop.ts:1-12](). 

Key responsibilities of the chassis include:
- **Verdict & Loop Policy**: Enforcing the `complete_step` tool invocation and managing repeated call detection via loop guards (`packages/e2e/src/agent/loop-guards.ts`) [packages/e2e/src/agent/tool-loop.ts:7-10]().
- **Hard-Stop Handling**: Budget expirations, execution timeouts, and abort signals immediately terminate the loop, bypassing model input [packages/e2e/src/agent/tool-loop.ts:7-10]().
- **Wind-Down & Forced Conclusion**: Triggering warnings or restricting tool access on final turns (`WIND_DOWN_TURNS = 5`, `FORCED_CONCLUSION_TURNS = 2`) [packages/e2e/src/agent/tool-loop.ts:49-65]().
- **Transcript & Accounting**: Tracking model call usage and compiling step transcripts for `--debug` runs [packages/e2e/src/agent/tool-loop.ts:10-12]() and [packages/e2e/src/agent/tool-loop.ts:69-82]().

```mermaid
graph TD
    subgraph "Natural Language & Chassis Space"
        A["Agent Instruction"] --> B["createToolLoopExecutor"]
        B --> C["ToolLoopHelpers.guard"]
        C --> D{"Concluding?"}
        D -- No --> E["Model Turn Generation"]
        E --> F["Tool Execution / Action Dispatch"]
        F --> C
        D -- Yes --> G["Complete Step Verdict"]
    end
    subgraph "Code Entity Space"
        H["packages/e2e/src/agent/tool-loop.ts"] -. implements .-> B
        I["packages/e2e/src/agent/default-agent.ts"] -. builds .-> A
        J["packages/e2e/src/agent/act.ts"] -. invokes .-> H
    end
```
*Diagram 1: Tool Loop Chassis Execution Flow*

Sources: [packages/e2e/src/agent/tool-loop.ts:1-152](), [packages/e2e/src/agent/default-agent.ts:1-72](), [packages/e2e/src/agent/act.ts:1-142]()

---

### 2. Model SDK Bindings and Adapters

The model adapter interface (`packages/e2e/src/agent/model/sdk.ts`) wraps Vercel AI SDK language model instances (`gateway(...)`, `openai(...)`, `openrouter(...)`, or local models) into a uniform execution contract [packages/e2e/src/agent/model/sdk.ts:1-30]().

#### Model Adapter Interface Properties
- **Provenance Tracking**: Records provider name, model ID, and adapter version (`ai-sdk/...`) [packages/e2e/src/agent/model/sdk.ts:55-63]().
- **Input Bounds Validation**: Calculates token upper bounds using `tokenUpperBound()` and `imageTokenUpperBound()` before hitting the network [packages/e2e/src/agent/model/sdk.ts:70-79]().
- **Transport Retries**: Configures robust exponential backoff and rate-limit handling via `TRANSPORT_RETRIES = 5` [packages/e2e/src/agent/model/sdk.ts:43-43]().
- **Stall Guard**: Wraps underlying models with `withStallGuard` to prevent hanging streams or unresponsive provider connections [packages/e2e/src/agent/model/sdk.ts:20-20]() and [packages/e2e/src/agent/model/sdk.ts:67-67]().

```mermaid
graph TD
    subgraph "Model Integration Space"
        A["ResolvedModel"] --> B["createModelAdapter"]
        B --> C["ModelAdapter.generate"]
        C --> D["loadAiSdk"]
        D --> E["withStallGuard"]
        E --> F["AI SDK generateText"]
        F --> G["ModelResult / ModelUsage"]
    end
    subgraph "Code Entity Space"
        H["packages/e2e/src/config/agent.ts"] -. defines .-> A
        I["packages/e2e/src/agent/model/sdk.ts"] -. implements .-> B
        J["packages/e2e/src/agent/ai-sdk.ts"] -. loads .-> D
    end
```
*Diagram 2: Model Adapter Binding and Execution Pipeline*

Sources: [packages/e2e/src/agent/model/sdk.ts:1-143](), [packages/e2e/src/agent/ai-sdk.ts:1-50](), [packages/e2e/src/config/agent.ts:27-36]()

---

### 3. Tool Choice and Provider Hints

Different LLM providers implement tool calling and response schemas with varying levels of strictness. The runner manages compatibility dynamically:
- **Forced Tool Choice Fallback**: Some models (e.g., Claude 5.5 series, DeepSeek V4) reject forced tool choice or think by default [docs/models.mdx:169-175](). The chassis detects HTTP 400 errors or refusals and gracefully downgrades tool choice mode from `'required'` to `'auto'`, injecting prompt-level guidance via `TOOL_CALLS_ONLY_RULE` [packages/e2e/src/agent/tool-loop.ts:95-108]().
- **Provider Hints**: `packages/e2e/src/agent/model/provider-hints.ts` translates model-specific parameters (like reasoning effort or thinking budgets) into correct API shapes for Vercel AI Gateway, OpenAI, Anthropic, and other providers [packages/e2e/src/agent/tool-loop.ts:29-29]().

Sources: [packages/e2e/src/agent/tool-loop.ts:23-29](), [packages/e2e/tests/unit/provider-hints.test.ts:1-50](), [docs/models.mdx:169-175]()

---

### 4. Custom StepExecutors and the Built-In Agent

Execution of agent actions is driven by `StepExecutor` instances (`packages/e2e/src/agent/executor.ts`) [packages/e2e/src/agent/executor.ts:1-60]()]. 

#### Built-in Agent vs. Custom Executors
- **Built-in Agent**: Combines the tool-loop chassis (`packages/e2e/src/agent/tool-loop.ts`) with the standard grammar toolset (`createGrammarTools` in `packages/e2e/src/agent/primitives.ts`), governed by rules defined in `packages/e2e/src/agent/default-agent.ts` [packages/e2e/src/agent/default-agent.ts:1-20]().
- **Custom Executors**: Registered via `agents.<name>.executor` in `e2e.config.ts`, allowing users to supply custom model orchestration, decision graphs (such as Clef or Jev), or specialized actions while relying on the runner for session accounting, secrets redaction, and step recording [packages/e2e/src/agent/executor.ts:1-18]() and [packages/e2e/src/config/agent.ts:43-50]().

| Component | Responsibility | Source Location |
| :--- | :--- | :--- |
| **`StepExecutor`** | Interface defining `act()` and optional assertion handling. | `packages/e2e/src/agent/executor.ts` |
| **`runActStep`** | Validates options and dispatches `agent.act()` steps. | `packages/e2e/src/agent/act.ts` |
| **`runAssertStep`** | Executes single-judgment or exploration assertions. | `packages/e2e/src/agent/act.ts` |
| **`ToolLoopExecutor`** | AI-SDK powered loop chassis implementing step iteration. | `packages/e2e/src/agent/tool-loop.ts` |

Sources: [packages/e2e/src/agent/executor.ts:1-60](), [packages/e2e/src/agent/act.ts:80-142](), [packages/e2e/src/agent/default-agent.ts:1-50](), [packages/e2e/src/config/agent.ts:43-50]()

---

# Page: Replay Cache & Traces

# Replay Cache & Traces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/unify-date-anchor-patterns.md](.changeset/unify-date-anchor-patterns.md)
- [docs/cache.mdx](docs/cache.mdx)
- [packages/e2e/src/agent/actions.ts](packages/e2e/src/agent/actions.ts)
- [packages/e2e/src/agent/derived.ts](packages/e2e/src/agent/derived.ts)
- [packages/e2e/src/agent/replay.ts](packages/e2e/src/agent/replay.ts)
- [packages/e2e/src/agent/step-cache.ts](packages/e2e/src/agent/step-cache.ts)
- [packages/e2e/src/cache/anchors.ts](packages/e2e/src/cache/anchors.ts)
- [packages/e2e/src/cache/context.ts](packages/e2e/src/cache/context.ts)
- [packages/e2e/src/cache/decide.ts](packages/e2e/src/cache/decide.ts)
- [packages/e2e/src/cache/recorder.ts](packages/e2e/src/cache/recorder.ts)
- [packages/e2e/src/cache/relocate.ts](packages/e2e/src/cache/relocate.ts)
- [packages/e2e/src/cache/route.ts](packages/e2e/src/cache/route.ts)
- [packages/e2e/src/cache/template.ts](packages/e2e/src/cache/template.ts)
- [packages/e2e/src/cache/trace.ts](packages/e2e/src/cache/trace.ts)
- [packages/e2e/src/internal/dates.ts](packages/e2e/src/internal/dates.ts)
- [packages/e2e/tests/integration/agent-act.test.ts](packages/e2e/tests/integration/agent-act.test.ts)
- [packages/e2e/tests/integration/agent-trace-cache.test.ts](packages/e2e/tests/integration/agent-trace-cache.test.ts)
- [packages/e2e/tests/unit/agent-derived.test.ts](packages/e2e/tests/unit/agent-derived.test.ts)
- [packages/e2e/tests/unit/step-cache.test.ts](packages/e2e/tests/unit/step-cache.test.ts)
- [packages/e2e/tests/unit/trace-anchors.test.ts](packages/e2e/tests/unit/trace-anchors.test.ts)
- [packages/e2e/tests/unit/trace-cache-config.test.ts](packages/e2e/tests/unit/trace-cache-config.test.ts)
- [packages/e2e/tests/unit/trace-cache.test.ts](packages/e2e/tests/unit/trace-cache.test.ts)
- [packages/e2e/tests/unit/trace-identity.test.ts](packages/e2e/tests/unit/trace-identity.test.ts)
- [packages/e2e/tests/unit/trace-recorder.test.ts](packages/e2e/tests/unit/trace-recorder.test.ts)
- [packages/e2e/tests/unit/trace-replay.test.ts](packages/e2e/tests/unit/trace-replay.test.ts)
- [packages/e2e/tests/unit/trace-route.test.ts](packages/e2e/tests/unit/trace-route.test.ts)
- [packages/e2e/tests/unit/trace-template.test.ts](packages/e2e/tests/unit/trace-template.test.ts)

</details>



## Purpose & Scope
This page details the implementation of the `e2e` replay cache subsystem (`trace-1`), trace recording, zero-turn replay execution, deterministic target relocation, anchor verification, parameter templating via `unique()`, and the attempt-end staging and settlement lifecycle. The replay cache records verified `agent.act()` steps and replays them on subsequent runs without model calls, falling back to live agent execution when application state diverges.

Sources: `docs/cache.mdx:1-12()`, `packages/e2e/src/agent/step-cache.ts:1-13()`, `packages/e2e/src/cache/trace.ts:1-17()`

---

## 1. Trace Schema (`trace-1`) & Session Lifecycle

The replay cache is built around the `trace-1` entry format (`packages/e2e/src/cache/trace.ts:27-27()`). A trace stores an ordered sequence of grammar actions performed during a passing `agent.act()` step, alongside durable target descriptors, verification anchors (`endAnchors`, `goneAnchors`), and step provenance (`packages/e2e/src/cache/trace.ts:1-17,97-108()`).

Each dispatched step instantiates a `StepTraceSession` (`packages/e2e/src/agent/step-cache.ts:150-153()`), which manages key derivation, execution against the replay host, live recording, and the final stage-or-evict decision once the step settles.

### Diagram: Replay Cache Architecture & Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["Agent Action & Verification"]
    end

    subgraph "Code Entity Space"
        Session["StepTraceSession (packages/e2e/src/agent/step-cache.ts)"]
        Context["AgentCacheContext (packages/e2e/src/cache/context.ts)"]
        Replay["replayTrace() (packages/e2e/src/agent/replay.ts)"]
        Recorder["TraceRecorder (packages/e2e/src/cache/recorder.ts)"]
        Store["CacheStore (packages/e2e/src/cache/store.ts)"]
    end

    UserAction --> Session
    Session --> Context
    Context -->|Read Cache Key| Store
    Store -->|Hit / Miss| Session
    Session -->|If Hit| Replay
    Session -->|If Miss / Hand-off| Recorder
    Replay -->|Divergence / Success| Session
    Recorder -->|Staged Write| Context
```
Sources: `packages/e2e/src/agent/step-cache.ts:150-200()`, `packages/e2e/src/cache/context.ts:1-100()`, `packages/e2e/src/agent/replay.ts:1-85()`

---

## 2. Key Derivation, Templating & `unique()`

Cache keys are derived from the attempt's fixed identity, test ID, target ID, normalized instruction digest, agent configuration, and parameter values (`packages/e2e/src/cache/identity.ts`). 

### Parameter Templating with `unique()`
To prevent dynamic values (such as timestamps, random IDs, or freshly generated user emails) from causing cache misses on every run, authors wrap them in `unique()` (`packages/e2e/tests/unit/trace-template.test.ts:1-17()`):

```ts
import { unique } from 'e2e';

const name = `E2E ${Date.now()} Company`;
await agent.act('create a company named {name}', { params: { name: unique(name) } });
```

During validation (`packages/e2e/src/cache/template.ts:1-21()`), parameters containing `unique()` are extracted into JSON Pointers and replaced with placeholder tokens in the recorded trace (e.g., `{{param:/name}}`). At replay time, the current run's values dynamically populate these slots.

Sources: `docs/cache.mdx:109-127()`, `packages/e2e/src/cache/template.ts:1-50()`, `packages/e2e/tests/unit/trace-template.test.ts:1-65()`

---

## 3. Zero-Turn Replay & Relocation Engine

When a valid cache entry is found, the runner executes zero-turn replay via `replayTrace()` (`packages/e2e/src/agent/replay.ts:1-16()`). Replayed actions execute under the same action budget, origin policy, and deadline as live steps, but without invoking an LLM.

### Deterministic Target Relocation (`relocate.ts`)
Replayed actions do not rely on fragile internal observation IDs. Instead, `relocateDescriptor()` (`packages/e2e/src/cache/relocate.ts:1-17()`) re-finds target nodes in a fresh observation using a strict matching hierarchy (`descriptorTiers`):

1. **Strict**: Every captured identity field (`role`, `name`, `testId`, `placeholder`, `inputPurpose`) must match.
2. **Semantic**: If a `testId` churns (common in frameworks that mint IDs per render), but the remaining semantic fields uniquely identify the node, the target is resolved without the test ID.
3. **Shape**: For anonymous nodes identified solely by a minted test ID pattern (e.g., `rf__node-#`), shape matching compares normalized tokens.

```typescript
export function descriptorTiers(descriptor: TraceTargetDescriptor): readonly DescriptorTier[] {
  if (!isRelocatableDescriptor(descriptor)) return [];
  const strict: DescriptorTier = { kind: 'strict', descriptor };
  if (descriptor.testId === undefined) return [strict];
  const semantic = withoutTestId(descriptor);
  if (isRelocatableDescriptor(semantic) && !isAnonymous(semantic)) {
    return [strict, { kind: 'semantic', descriptor: semantic }];
  }
  const shape = testIdShape(descriptor.testId);
  return shape === undefined ? [strict] : [strict, { kind: 'shape', descriptor: { ...descriptor, testId: shape } }];
}
```

### Step Anchors (`anchors.ts`)
A passing trace includes step delta anchors (`endAnchors` and `goneAnchors`) derived via `describeDelta()` (`packages/e2e/src/cache/anchors.ts:1-51,95-108()`):
- **Appeared**: Descriptors of nodes created or rendered during the step.
- **Gone**: Descriptors of nodes that vanished during the step.
- **States & Values**: Interactive controls retain their recorded states (`checked`, `focused`) and redacted values (`value`), ensuring that a no-op action is correctly identified as a divergence.

### Diagram: Relocation and Anchor Verification Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        LiveScreen["Live Screen Observation"]
    end

    subgraph "Code Entity Space"
        Tiers["descriptorTiers() (packages/e2e/src/cache/relocate.ts)"]
        Relocate["relocateDescriptor() (packages/e2e/src/cache/relocate.ts)"]
        Verify["verifyEndState() (packages/e2e/src/agent/replay.ts)"]
        DeltaCheck["deltaMismatch() (packages/e2e/src/cache/anchors.ts)"]
    end

    LiveScreen --> Tiers
    Tiers --> Relocate
    Relocate -->|Match Found| Verify
    Verify --> DeltaCheck
    DeltaCheck -->|Mismatch / Stale| Handoff["Hand off to Model Agent"]
    DeltaCheck -->|Match Confirmed| Success["Replay Step Passes"]
```
Sources: `packages/e2e/src/cache/relocate.ts:1-144()`, `packages/e2e/src/cache/anchors.ts:1-110()`, `packages/e2e/src/agent/replay.ts:1-80()`

---

## 4. Staging, Settlement & Cache Decision Lifecycle

Traces recorded during a test run are not committed immediately. Because an `agent.act()` step requires a subsequent verification step (such as `expect(locator).toHaveText(...)` or `agent.assert()`) to prove correctness, new recordings are held in a per-attempt staging buffer (`AgentCacheContext.staged`, `packages/e2e/src/cache/context.ts:44-53,95-100()`).

### Attempt Settlement (`settleStagedTraces`)
At the end of an attempt, the runner invokes `settleStagedTraces()` to evaluate outcomes:
- **`saved`**: The step passed, was confirmed by a subsequent verification step, and its recording is written to the cache store.
- **`kept`**: An existing replay entry was successfully replayed and verified.
- **`unconfirmed`**: The step passed, but no valid verification check followed it; the recording is discarded.
- **`evicted`**: The replay attempt ended in failure, repair, or divergence; the corresponding cache entry is deleted (`packages/e2e/src/cache/context.ts:102-112()`, `docs/cache.mdx:52-60()`).

| `step.cache.write` | Meaning |
| --- | --- |
| `saved` | Recorded for the next run. |
| `kept` | The entry stays as it is. |
| `unconfirmed` | Not saved: no check passed after the step. |
| `evicted` | The entry was deleted due to replay failure or repair. |
| `no-change` | Nothing recorded: no control state or route changed. |
| `not-written` | Not saved: the store rejected the write (e.g., size limit exceeded). |

Sources: `docs/cache.mdx:26-87()`, `packages/e2e/src/cache/context.ts:1-120()`, `packages/e2e/tests/unit/step-cache.test.ts:1-75()`

---

# Page: Explore Mode

# Explore Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/explore.mdx](docs/explore.mdx)
- [docs/reference/runner.mdx](docs/reference/runner.mdx)
- [packages/e2e/src/explore/body.ts](packages/e2e/src/explore/body.ts)
- [packages/e2e/src/explore/executor.ts](packages/e2e/src/explore/executor.ts)
- [packages/e2e/src/explore/index.ts](packages/e2e/src/explore/index.ts)
- [packages/e2e/src/explore/plan.ts](packages/e2e/src/explore/plan.ts)
- [packages/e2e/src/explore/public-explore.ts](packages/e2e/src/explore/public-explore.ts)
- [packages/e2e/src/explore/state.ts](packages/e2e/src/explore/state.ts)
- [packages/e2e/tests/integration/explore.test.ts](packages/e2e/tests/integration/explore.test.ts)
- [packages/e2e/tests/unit/explore-body.test.ts](packages/e2e/tests/unit/explore-body.test.ts)
- [packages/e2e/tests/unit/explore-plan.test.ts](packages/e2e/tests/unit/explore-plan.test.ts)
- [packages/e2e/tests/unit/explore-state.test.ts](packages/e2e/tests/unit/explore-state.test.ts)
- [packages/e2e/tests/unit/secrets.test.ts](packages/e2e/tests/unit/secrets.test.ts)
- [plugins/e2e/skills/e2e/references/explore.md](plugins/e2e/skills/e2e/references/explore.md)
- [skills/e2e/references/explore.md](skills/e2e/references/explore.md)

</details>



## Purpose and Scope
`e2e explore` provides goal-driven exploration without requiring a predefined test file [docs/explore.mdx:1-13](), [skills/e2e/references/explore.md:1-8](). Instead of asserting scripted expectations, the agent interprets a natural language goal, dynamically plans a sequence of operational charters, exercises the target application, and records structured findings [docs/explore.mdx:10-13](), [skills/e2e/references/explore.md:26-40](). This page details the internal implementation of the explore subsystem, covering the runner integration, planning loop (`plan.ts`), state management (`state.ts`), tool integration (`executor.ts`), and programmatic bindings (`public-explore.ts`).

Sources: `docs/explore.mdx:1-14()`, `skills/e2e/references/explore.md:1-9()`

---

## 1. High-Level Architecture & Execution Flow

When invoked via the CLI (`e2e explore`) or programmatically (`explore()` from `e2e/runner`), the explore subsystem sets up a standard run configuration, injects an in-memory test body, and delegates execution to the core runner (`run()`) [packages/e2e/src/explore/index.ts:1-9](), [packages/e2e/src/explore/public-explore.ts:56-76](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["UserCLI: e2e explore 'goal'"]
        Goal["NaturalLanguageGoal"]
    end
    subgraph "CodeEntitySpace"
        ExploreSPI["packages/e2e/src/explore/index.ts:explore()"]
        ConfigLoad["loadRawConfig() & resolveConfig()"]
        TestReg["createExploreBody()"]
        Runner["packages/e2e/src/run/runner.ts:run()"]
        
        CLI --> ExploreSPI
        Goal --> ExploreSPI
        ExploreSPI --> ConfigLoad
        ConfigLoad --> TestReg
        TestReg --> Runner
    end
```
*Diagram 1: Bridging CLI input and configuration resolution to the core test runner.*

Sources: `packages/e2e/src/explore/index.ts:114-134()`, `packages/e2e/src/explore/public-explore.ts:56-76()`

---

## 2. Planning Subsystem (`plan.ts`, `state.ts`)

Between execution steps, the planner uses a structured model call (`agent.extract()`) guided by `PLAN_SCHEMA` to decide whether to execute another exploratory step or finish the session [packages/e2e/src/explore/plan.ts:1-6](), [packages/e2e/src/explore/plan.ts:91-93]().

### Plan Schema and Repair
The planner schema enforces a flat JSON structure with required fields (`decision`, `title`, `instruction`, `summary`) to satisfy strict schema providers [packages/e2e/src/explore/plan.ts:31-54](). 

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Extract["agent.extract()"]
        Schema["packages/e2e/src/explore/plan.ts:PLAN_SCHEMA"]
        Repair["packages/e2e/src/explore/plan.ts:repairPlan()"]
        Decision["PlanDecision (step | finish)"]

        Extract --> Schema
        Schema -->|Validation & Refine| Repair
        Repair --> Decision
    end
```
*Diagram 2: Plan extraction and validation pipeline.*

`repairPlan()` processes raw model outputs to strip provider padding (such as repeating digit runs) and derive fallback headings when titles are missing [packages/e2e/src/explore/plan.ts:111-120]() [packages/e2e/tests/unit/explore-plan.test.ts:57-66](). `ExploreState` tracks cumulative progress, prior findings, and step revision states [packages/e2e/src/explore/state.ts]().

Sources: `packages/e2e/src/explore/plan.ts:31-120()`, `packages/e2e/tests/unit/explore-plan.test.ts:35-77()`, `packages/e2e/src/explore/state.ts`

---

## 3. Explorer Subsystem & Tool Loop (`body.ts`, `executor.ts`)

The core execution loop is established via `createExploreBody()` in `packages/e2e/src/explore/body.ts` [packages/e2e/src/explore/body.ts:75-94](). It coordinates the sequence of exploration steps under strict time and action budgets [packages/e2e/src/explore/body.ts:80-91]().

### Termination and Failure Policies
* **Step Outcomes**: Failed actions are logged as findings, but do not terminate the exploration early unless consecutive failures exceed `CONSECUTIVE_FAILURE_LIMIT` (set to 3) [packages/e2e/src/explore/body.ts:22](), [packages/e2e/tests/unit/explore-body.test.ts:82-102]().
* **Time and Budget Bounds**: Steps exceeding action or time budgets are marked as `exhausted` rather than failed [packages/e2e/tests/unit/explore-body.test.ts:104-124]().

### Agent and Finding Tools
`explorerAgent()` wraps the project's agent configuration, appending specialized `EXPLORE_RULES` and injecting the `report_finding` tool (`FINDING_TOOL_NAME`) [packages/e2e/src/explore/executor.ts:16](), [packages/e2e/src/explore/executor.ts:49-70](). This allows the agent to report defects dynamically with expected/actual states and automated screenshot evidence [skills/e2e/references/explore.md:34-37]().

Sources: `packages/e2e/src/explore/body.ts:75-146()`, `packages/e2e/src/explore/executor.ts:16-70()`, `packages/e2e/tests/unit/explore-body.test.ts:56-148()`

---

## 4. Public SDK & Runner Integration (`public-explore.ts`, `index.ts`)

Programmatic execution is exposed via `runExploration()` in `packages/e2e/src/explore/public-explore.ts`, acting as the public wrapper mirroring `run()` [packages/e2e/src/explore/public-explore.ts:56-76]().

```typescript
// Programmatic exploration invocation via e2e/runner
import { explore } from 'e2e/runner';
```
*(See `packages/e2e/src/explore/public-explore.ts:56-76()` for options processing and owned run execution)*

Options include session restoration (`--session <name>`) which executes required setup tests prior to exploration, ensuring the agent starts in an authenticated state without spending steps signing in [docs/explore.mdx:88-109](), [skills/e2e/references/explore.md:50-62]().

Sources: `packages/e2e/src/explore/public-explore.ts:15-76()`, `packages/e2e/src/explore/index.ts:49-113()`

---

# Page: Runner & Execution Engine

# Runner & Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/reporters.mdx](docs/reference/reporters.mdx)
- [packages/e2e/src/report/list-model.ts](packages/e2e/src/report/list-model.ts)
- [packages/e2e/src/report/list.ts](packages/e2e/src/report/list.ts)
- [packages/e2e/src/report/running-tree.ts](packages/e2e/src/report/running-tree.ts)
- [packages/e2e/src/run/events.ts](packages/e2e/src/run/events.ts)
- [packages/e2e/src/run/runner.ts](packages/e2e/src/run/runner.ts)
- [packages/e2e/src/run/steps.ts](packages/e2e/src/run/steps.ts)
- [packages/e2e/tests/unit/report-list.test.ts](packages/e2e/tests/unit/report-list.test.ts)
- [packages/e2e/tests/unit/step-progress.test.ts](packages/e2e/tests/unit/step-progress.test.ts)

</details>



## Purpose and Scope

The Runner & Execution Engine subsystem is responsible for orchestrating the complete lifecycle of an `e2e` test run [packages/e2e/src/run/runner.ts:1-12](). It bridges static configuration [packages/e2e/src/config/resolve.ts:10-12](), test collection [packages/e2e/src/collect/collect.ts:13-13](), selection/sharding [packages/e2e/src/collect/select.ts:15-24](), concurrent scheduling [packages/e2e/src/run/scheduler.ts:54-54](), step execution recording [packages/e2e/src/run/steps.ts:1-2](), the structured event spine [packages/e2e/src/run/events.ts:1-19](), artifact management [packages/e2e/src/run/artifacts.ts:63-63](), and output reporting [packages/e2e/src/report/list.ts:1-8](). 

As a parent page, this document provides a high-level architectural overview of the orchestration pipeline. For deep technical specifications, refer to the child sections linked below.

```mermaid
graph TD
    Config["discoverConfig() & resolveConfig()"] --> Collect["collect() & select()"]
    Collect --> Plan["Plan Generation"]
    Plan --> Sched["runUnits() (Scheduler)"]
    Sched --> Worker["childProcessSpawner / Worker Protocol"]
    Worker --> Steps["StepRecorder & Event Spine"]
    Steps --> Report["ListReporter / buildReport()"]

    sub5["packages/e2e/src/run/runner.ts"]
    sub6["packages/e2e/src/run/scheduler.ts"]
    sub7["packages/e2e/src/run/events.ts"]
    sub8["packages/e2e/src/report/list.ts"]
```
*Diagram: High-level runner execution pipeline mapping orchestration stages to core source modules.*

Sources: `packages/e2e/src/run/runner.ts:1-57`, `packages/e2e/src/run/scheduler.ts:54-54`, `packages/e2e/src/run/events.ts:1-19`, `packages/e2e/src/report/list.ts:1-8`.

---

## Sub-Topics and Child Navigation

The execution engine is partitioned into five specialized areas. Each topic handles a distinct phase or cross-cutting concern of run orchestration.

### 4.1 Collection, Selection and Scheduling

The runner begins by discovering test files across the workspace and registering test modules (`collect`) [packages/e2e/src/collect/collect.ts:13-13](). Once collected, tests are refined via filtering flags, tags, grep patterns, and sharding parameters (`select`) [packages/e2e/src/collect/select.ts:15-24](). The resulting units of work are handed to the scheduler (`runUnits`), which groups serial tests, manages worker slot bindings, and enforces parallelism constraints across multiple targets.

For details, see [Collection, Selection and Scheduling](#4.1).

Sources: `packages/e2e/src/run/runner.ts:13-24`, `packages/e2e/src/run/scheduler.ts:54-54`.

### 4.2 Sessions, Artifacts and Processes

Managing external dependencies, browser sessions, and mobile device pools requires robust process lifecycle handling. The session and artifact subsystem provisions managed app processes [packages/e2e/src/run/managed-process.ts:74-75](), allocates ports [packages/e2e/src/run/app-ports.ts:51-51](), maintains session envelopes [packages/e2e/src/run/sessions.ts:58-58](), and cleans up execution directories or handles rerun artifact pruning [packages/e2e/src/run/artifacts.ts:63-63]().

For details, see [Sessions, Artifacts and Processes](#4.2).

Sources: `packages/e2e/src/run/runner.ts:51-64`, `packages/e2e/src/run/managed-process.ts:74-75`.

### 4.3 Events, Steps and Reporting

All runtime actions are captured through a unified event stream called the event spine [packages/e2e/src/run/events.ts:1-19](). `StepRecorder` tracks step timelines, metrics, and semantic actions [packages/e2e/src/run/steps.ts:1-2](). These events are consumed concurrently by real-time output formatters like `ListReporter` [packages/e2e/src/report/list.ts:1-8] and live TTY windows [packages/e2e/src/report/running-tree.ts:1-7], as well as persisted document reporters (JSON, JUnit, Markdown).

For details, see [Events, Steps and Reporting](#4.3).

Sources: `packages/e2e/src/run/events.ts:1-19`, `packages/e2e/src/run/steps.ts:1-2`, `packages/e2e/src/report/list.ts:1-8`, `packages/e2e/src/report/running-tree.ts:1-7`.

### 4.4 Secrets, Redaction and Security Model

Security invariants are enforced centrally via static secret ledgers [packages/e2e/src/run/secrecy.ts:62-62] and secret handles. The execution engine automatically redacts sensitive parameter values, authorization tokens, and private data from process outputs, console logs, model prompts, and transcript traces before they hit disk or network transports.

For details, see [Secrets, Redaction and Security Model](#4.4).

Sources: `packages/e2e/src/run/runner.ts:62-67`, `packages/e2e/src/run/secrecy.ts:62-62`.

### 4.5 Test Filters & Decision Models

To optimize developer velocity and CI resource usage, the runner integrates test filter mechanisms and dynamic decision models [packages/e2e/src/run/test-filters.ts:76-76] (such as `--changed-since` git diff evaluation and specialized decision executors). These components dynamically prune unneeded work prior to scheduling.

For details, see [Test Filters & Decision Models](#4.5).

Sources: `packages/e2e/src/run/runner.ts:76-76`, `packages/e2e/src/run/test-filters.ts:76-76`.

---

## Architectural Interaction

```mermaid
graph TB
    subgraph "Orchestration Layer"
        Runner["runner.ts"]
        Scheduler["scheduler.ts"]
    end

    subgraph "State & Security"
        Secrets["secrecy.ts"]
        Sessions["sessions.ts"]
        Artifacts["artifacts.ts"]
    end

    subgraph "Observation & Reporting"
        Steps["steps.ts (StepRecorder)"]
        Events["events.ts (RunEventSink)"]
        ListRep["list.ts (ListReporter)"]
    end

    Runner --> Scheduler
    Runner --> Sessions
    Scheduler --> Steps
    Steps --> Events
    Events --> ListRep
    Runner --> Secrets
    Runner --> Artifacts
```
*Diagram: Interaction between the runner orchestration layer, state/security managers, and reporting infrastructure using module identifiers.*

Sources: `packages/e2e/src/run/runner.ts:1-64`, `packages/e2e/src/run/scheduler.ts:54-54`, `packages/e2e/src/run/events.ts:1-50`, `packages/e2e/src/report/list.ts:1-10`.

---

# Page: Collection, Selection and Scheduling

# Collection, Selection and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/e2e/src/collect/collect.ts](packages/e2e/src/collect/collect.ts)
- [packages/e2e/src/collect/registry.ts](packages/e2e/src/collect/registry.ts)
- [packages/e2e/src/collect/select.ts](packages/e2e/src/collect/select.ts)
- [packages/e2e/src/run/execute.ts](packages/e2e/src/run/execute.ts)
- [packages/e2e/src/run/realm.ts](packages/e2e/src/run/realm.ts)
- [packages/e2e/src/run/scheduler.ts](packages/e2e/src/run/scheduler.ts)
- [packages/e2e/src/run/serial.ts](packages/e2e/src/run/serial.ts)
- [packages/e2e/src/run/units.ts](packages/e2e/src/run/units.ts)
- [packages/e2e/src/run/worker/entry.ts](packages/e2e/src/run/worker/entry.ts)
- [packages/e2e/src/run/worker/protocol.ts](packages/e2e/src/run/worker/protocol.ts)
- [packages/e2e/src/run/worker/session.ts](packages/e2e/src/run/worker/session.ts)
- [packages/e2e/tests/integration/parallel-workers.test.ts](packages/e2e/tests/integration/parallel-workers.test.ts)
- [packages/e2e/tests/integration/runner-lifecycle.test.ts](packages/e2e/tests/integration/runner-lifecycle.test.ts)
- [packages/e2e/tests/unit/collect.test.ts](packages/e2e/tests/unit/collect.test.ts)
- [packages/e2e/tests/unit/realm.test.ts](packages/e2e/tests/unit/realm.test.ts)
- [packages/e2e/tests/unit/registry.test.ts](packages/e2e/tests/unit/registry.test.ts)
- [packages/e2e/tests/unit/scheduler.test.ts](packages/e2e/tests/unit/scheduler.test.ts)
- [packages/e2e/tests/unit/select.test.ts](packages/e2e/tests/unit/select.test.ts)
- [packages/e2e/tests/unit/units.test.ts](packages/e2e/tests/unit/units.test.ts)

</details>



## Purpose and Scope
This page details the mechanics of how `e2e` discovers, registers, filters, and schedules test execution across isolated workers and parallel targets. It covers the synchronous test registry (`collectModule`), metadata collection (`collectFromRegistration`), option resolution and test target pairing (`select`), work unit generation (`buildWorkPlans`), the concurrency scheduler (`runUnits`), shared-session serial execution (`runSerialUnit`), and the IPC worker protocol (`TargetWorker`, `MainToWorker`, `WorkerToMain`).

Sources:
- `packages/e2e/src/collect/registry.ts:1-190`
- `packages/e2e/src/collect/collect.ts:1-177`
- `packages/e2e/src/run/scheduler.ts:1-160`

---

## 1. Test Registry and Collection
Test files are evaluated synchronously. During evaluation, test cases and hooks are registered via `collectModule` which instantiates a `Collector` object [packages/e2e/src/collect/registry.ts:93-113] to track suites (`test.describe`), tests (`test`), setup tests (`test.setup`), and hooks (`beforeAll`, `afterAll`, `beforeEach`, `afterEach`).

Once files are evaluated, `collectFromRegistration` projects the raw registration into a `Collection` containing `CollectedTest` and `CollectedFile` structures [packages/e2e/src/collect/collect.ts:71-120].

```mermaid
graph TD
  A["importModule"] --> B["collectModule"]
  B --> C["Collector"]
  C --> D["RegisteredTest[]"]
  D --> E["collectFromRegistration"]
  E --> F["Collection"]

  sub-graph Code_Entities
    B
    C
    E
  end
```
Sources:
- `packages/e2e/src/collect/registry.ts:93-190`
- `packages/e2e/src/collect/collect.ts:71-120`

---

## 2. Option Resolution and Selection
The `select` function takes a `Collection` and a `ResolvedConfig`, evaluating environment filters, CLI flags (`--grep`, `--tag`, `--shard`, `--last-failed`), and file positionals to produce a `Selection` containing `TestTargetPair` items [packages/e2e/src/collect/select.ts:68-96].

`resolveOptions` merges test-level, describe-group-level, and global configuration values to establish timeouts, retries, agent pins, and recording modes [packages/e2e/src/collect/select.ts:158-169].

```mermaid
graph TD
  A["Collection"] --> B["select"]
  C["ResolvedConfig"] --> B
  B --> D["Selection"]
  D --> E["TargetSelection[]"]
  E --> F["TestTargetPair[]"]

  sub-graph Code_Entities
    B
    resolveOptions["resolveOptions"]
  end
```
Sources:
- `packages/e2e/src/collect/select.ts:68-96`
- `packages/e2e/src/collect/select.ts:158-169`

---

## 3. Work Units and Plans
The runner groups selected pairs into discrete execution units via `buildWorkPlans`. A work unit represents either an independent test file or a setup test group assigned to a specific target. Setup units are prioritized and must execute to completion before ordinary file units are dispatched to workers [packages/e2e/src/run/units.ts:32-36].

Sources:
- `packages/e2e/src/run/units.ts:32-36`

---

## 4. Scheduler, Concurrency and Parallelism
The core execution engine is orchestrated by the `Scheduler` class inside `runUnits` [packages/e2e/src/run/scheduler.ts:137-139]. It manages worker pools across targets, monitors failure limits (`maxFailures`), handles time limits, and processes events streaming back from `SpawnUnitRunner` instances [packages/e2e/src/run/scheduler.ts:79-111].

```mermaid
graph TD
  A["runUnits"] --> B["Scheduler"]
  B --> C["TargetState[]"]
  B --> D["SpawnUnitRunner"]
  D --> E["TargetWorker"]
  E --> F["SchedulerEvents"]

  sub-graph Code_Entities
    A
    B
    runUnits["runUnits"]
  end
```
Sources:
- `packages/e2e/src/run/scheduler.ts:79-139`

---

## 5. Serial Groups
When tests are declared inside a serial suite (`test.describe(..., { serial: true })`), `runSerialUnit` ensures that members execute sequentially within a single `SharedSerialSession` [packages/e2e/src/run/serial.ts:30-48, 116-120]. State (such as screen location and executor scratch memory) is preserved across members, and a failure in an earlier member can abort subsequent members in the group attempt.

Sources:
- `packages/e2e/src/run/serial.ts:30-48`
- `packages/e2e/src/run/serial.ts:116-120`

---

## 6. Worker Protocol and IPC
Workers run via `TargetWorker` [packages/e2e/src/run/worker/session.ts:74-104] and communicate with the scheduler using a serializable message protocol (`MainToWorker` and `WorkerToMain`) defined in `protocol.ts` [packages/e2e/src/run/worker/protocol.ts:142]. 

Child-process workers bootstrap via `bootstrap` in `entry.ts`, loading configuration files independently and redacting sensitive process output through `captureOutput` before IPC transmission [packages/e2e/src/run/worker/entry.ts:93-162].

```mermaid
graph TD
  A["Scheduler"] -->|"MainToWorker: RunUnitMessage"| B["TargetWorker"]
  B -->|"WorkerToMain: ResultRecord"| A
  B -->|"WorkerToMain: PairStart"| A
  B -->|"WorkerToMain: OutputMessage"| A

  sub-graph Code_Entities
    A["runUnits"]
    B["TargetWorker"]
  end
```
Sources:
- `packages/e2e/src/run/worker/protocol.ts:1-171`
- `packages/e2e/src/run/worker/entry.ts:93-162`
- `packages/e2e/src/run/worker/session.ts:74-104`

---

# Page: Sessions, Artifacts and Processes

# Sessions, Artifacts and Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/run-header-selected-targets.md](.changeset/run-header-selected-targets.md)
- [docs/web.mdx](docs/web.mdx)
- [packages/e2e/schema/fixtures/session-v1.invalid.json](packages/e2e/schema/fixtures/session-v1.invalid.json)
- [packages/e2e/schema/fixtures/session-v1.valid.json](packages/e2e/schema/fixtures/session-v1.valid.json)
- [packages/e2e/schema/session-v1.schema.json](packages/e2e/schema/session-v1.schema.json)
- [packages/e2e/src/config/app.ts](packages/e2e/src/config/app.ts)
- [packages/e2e/src/config/command.ts](packages/e2e/src/config/command.ts)
- [packages/e2e/src/run/artifacts.ts](packages/e2e/src/run/artifacts.ts)
- [packages/e2e/src/run/host-trace.ts](packages/e2e/src/run/host-trace.ts)
- [packages/e2e/src/run/managed-process.ts](packages/e2e/src/run/managed-process.ts)
- [packages/e2e/src/run/open-session.ts](packages/e2e/src/run/open-session.ts)
- [packages/e2e/src/run/records.ts](packages/e2e/src/run/records.ts)
- [packages/e2e/src/run/sessions.ts](packages/e2e/src/run/sessions.ts)
- [packages/e2e/src/run/standalone-attempt.ts](packages/e2e/src/run/standalone-attempt.ts)
- [packages/e2e/tests/helpers/session-schema.ts](packages/e2e/tests/helpers/session-schema.ts)
- [packages/e2e/tests/integration/managed-process.test.ts](packages/e2e/tests/integration/managed-process.test.ts)
- [packages/e2e/tests/integration/open-host-deadline.test.ts](packages/e2e/tests/integration/open-host-deadline.test.ts)
- [packages/e2e/tests/integration/open-host-lifecycle.test.ts](packages/e2e/tests/integration/open-host-lifecycle.test.ts)
- [packages/e2e/tests/integration/open-host-report.test.ts](packages/e2e/tests/integration/open-host-report.test.ts)
- [packages/e2e/tests/integration/session-secrets.test.ts](packages/e2e/tests/integration/session-secrets.test.ts)
- [packages/e2e/tests/integration/skip-after-failure.test.ts](packages/e2e/tests/integration/skip-after-failure.test.ts)
- [packages/e2e/tests/integration/target-processes.test.ts](packages/e2e/tests/integration/target-processes.test.ts)
- [packages/e2e/tests/unit/artifact-segment.test.ts](packages/e2e/tests/unit/artifact-segment.test.ts)
- [packages/e2e/tests/unit/artifact-store.test.ts](packages/e2e/tests/unit/artifact-store.test.ts)
- [packages/e2e/tests/unit/managed-process.test.ts](packages/e2e/tests/unit/managed-process.test.ts)
- [packages/e2e/tests/unit/realm-slot.test.ts](packages/e2e/tests/unit/realm-slot.test.ts)
- [packages/e2e/tests/unit/recording-modes.test.ts](packages/e2e/tests/unit/recording-modes.test.ts)
- [packages/e2e/tests/unit/rerun-artifacts.test.ts](packages/e2e/tests/unit/rerun-artifacts.test.ts)
- [packages/e2e/tests/unit/session-envelope.test.ts](packages/e2e/tests/unit/session-envelope.test.ts)

</details>



## Purpose and Scope

This page documents the subsystem responsible for process provisioning, lifecycle management, per-run encrypted sessions, and artifact collection during test execution. It covers how target applications are spawned and monitored (`ManagedProcess`), how engine states and tokens are securely serialized (`SessionStore` and session envelopes), how test attempt records and artifacts are captured and synchronized (`AttemptArtifacts` and `ArtifactStore`), and how standalone or open-host execution modalities operate.

Sources: `[packages/e2e/src/run/managed-process.ts:1-155](), [packages/e2e/src/run/sessions.ts:1-80](), [packages/e2e/src/run/artifacts.ts:1-51]()`

---

## 1. Managed App Processes and Provisioning

The runner manages test target applications via the `ManagedProcess` class (`[packages/e2e/src/run/managed-process.ts:153]()`). It handles process group spawning, environment sanitization, port injection, adaptive readiness polling, and graceful-to-forceful shutdown escalation.

### Spawning and Environment Isolation
When a target declares an `app.command` (`[docs/web.mdx:39-44]()`), the runner invokes the executable without a shell (`[docs/web.mdx:54-55]()`). The child environment is constructed by `childEnv()` (`[packages/e2e/src/run/managed-process.ts:45-64]()`), merging default inherited variables (`PATH`, `HOME`, `TMPDIR`, etc.), variables matched by `inheritEnv`, and custom values defined in `command.env`.

```mermaid
title "Managed Process Lifecycle and Code Entities"
graph TD
    subgraph "Natural Language Space"
        A["Start Command"] --> B["Build Environment"]
        B --> C["Spawn Process Group"]
        C --> D["Poll Readiness Endpoint"]
        D --> E["Service Ready"]
        E --> F["Teardown & Signal"]
    end
    subgraph "Code Entity Space"
        AC["ManagedProcess.start()"] --> BC["childEnv()"]
        BC --> CC["spawn() / signalProcessGroup()"]
        CC --> DC["answers()"]
        DC --> EC["ManagedProcess.ready hook"]
        EC --> FC["ManagedProcess.stop() / killManagedProcessGroups()"]
    end
    A --- AC
    B --- BC
    C --- CC
    D --- DC
    E --- EC
    F --- FC
```

Sources: `[packages/e2e/src/run/managed-process.ts:13-64](), [docs/web.mdx:54-66]()`

### Readiness Probing and Port Expansion
Readiness polling (`answers()`) uses exponential backoff (`READY_POLL_MIN_MS` to `READY_POLL_MAX_MS`) with a strict per-probe timeout (`READY_PROBE_TIMEOUT_MS`) to ensure stalled servers do not block execution indefinitely (`[packages/e2e/src/run/managed-process.ts:16-132]`). If port `0` is requested, the runner selects a free port and dynamically expands `{port}` placeholders within `command.args` and `command.env` (`[docs/web.mdx:75-86]()`).

Sources: `[packages/e2e/src/run/managed-process.ts:15-132](), [docs/web.mdx:75-86]()`

### Shutdown Escalation
When shutting down, the runner sends `SIGTERM` to the process group (`signalProcessGroup()`). If the process fails to exit within `shutdownTimeout`, it escalates to `SIGKILL`. Global tracker sets (`live` and `stopping`) ensure that unhandled interruptions trigger `killManagedProcessGroups()` synchronously before process exit (`[packages/e2e/src/run/managed-process.ts:66-112]()`).

Sources: `[packages/e2e/src/run/managed-process.ts:66-112](), [packages/e2e/tests/integration/managed-process.test.ts:46-66]()`

---

## 2. Session Envelopes and Cryptographic Storage

Engines often require preserved state (such as cookies, local storage, or authenticated tokens) across tests to avoid repeated logins. The `SessionStore` class manages encrypted session states on disk using `AES-256-GCM` (`[packages/e2e/src/run/sessions.ts:116-147]()`).

### Session Identity & Envelope Structure
Sessions are bound to a strict identity via `targetIdentity()` (`[packages/e2e/src/run/sessions.ts:36-45]()`), which incorporates:
- Target name and platform
- Engine name, version, and SPI version
- App identity digest (derived from URL origin, bundle ID, or build path)

```mermaid
title "Session Encryption & Storage Architecture"
graph TD
    subgraph "Natural Language Space"
        S1["Capture Engine State"] --> S2["Stage in Memory"]
        S2 --> S3["Encrypt via AES-256-GCM"]
        S3 --> S4["Persist JSON Envelope"]
        S4 --> S5["Load & Verify Metadata"]
    end
    subgraph "Code Entity Space"
        C1["SessionStaging.stage()"] --> C2["SessionStore.save()"]
        C2 --> C3["createCipheriv('A256GCM')"]
        C3 --> C4["writeFileAtomic()"]
        C4 --> C5["SessionStore.load()"]
    end
    S1 --- C1
    S2 --- C2
    S3 --- C3
    S4 --- C4
    S5 --- C5
```

Sources: `[packages/e2e/src/run/sessions.ts:18-79](), [packages/e2e/src/run/sessions.ts:116-186]()`

### Envelope Schema & Security Invariants
The saved session envelope enforces the following keys and constraints (`[packages/e2e/src/run/sessions.ts:47-67]()`):
- `schemaVersion`: Must be `"session-1"`.
- `secrecy`: Lists sensitive secret names in the clear while raw token values remain encrypted inside the payload ciphertext (`[packages/e2e/tests/unit/session-envelope.test.ts:49-63]()`).
- Expiry: Validated against `MAX_SESSION_AGE_MS` (24 hours) or the engine state's internal expiry (`[packages/e2e/src/run/sessions.ts:16-180]()`). Mismatched platform, app identity, or tampered ciphertexts trigger `SESSION_MISMATCH` or `SESSION_INVALID` errors (`[packages/e2e/tests/unit/session-envelope.test.ts:97-164]()`).

Sources: `[packages/e2e/src/run/sessions.ts:16-67](), [packages/e2e/tests/unit/session-envelope.test.ts:49-164]()`

---

## 3. Artifact Store and Execution Records

Execution outcomes, step logs, screenshots, and videos are captured via `AttemptArtifacts` and structured into uniform record models (`[packages/e2e/src/run/records.ts:14-94]()`).

### Artifact Ingestion Pipeline
When an artifact is registered (`sink.register()`), it is assigned a unique identifier (`<attemptId>:artifact:<index>`) and staged in the attempt's artifact directory (`[packages/e2e/src/run/artifacts.ts:91-106]()`). 

| Record Field | Type | Description |
| --- | --- | --- |
| `id` | `string` | Unique artifact record identifier. |
| `kind` | `'screenshot' \| 'video' \| 'download' \| 'log'` | Classification of captured media. |
| `redaction` | `'complete' \| 'incomplete'` | Indicates whether sensitive fields were masked (`complete` for screenshots/logs, `incomplete` for raw video/downloads). |
| `sha256` | `string` | Cryptographic hash of the artifact bytes. |
| `ref` | `string` (optional) | Remote reference returned by a configured `ArtifactStore`. |

If an `ArtifactStore` is provided, files are read into memory, hashed, and uploaded immediately via `store.put()`. Failures during store upload are treated as best-effort; local paths are preserved and runs do not fail due to upload errors (`[packages/e2e/src/run/artifacts.ts:125-151]()`).

Sources: `[packages/e2e/src/run/records.ts:14-45](), [packages/e2e/src/run/artifacts.ts:61-152]()`

### Failure Evidence
When an attempt fails, `FailureEvidence` collects diagnostic snapshots while the session remains open (`[packages/e2e/src/run/records.ts:54-66]()`):
- `url`: Current page URL.
- `viewport`: Dimensions of the screen at failure.
- `screen`: Reference to the redacted screen state log artifact.
- `screenshot`: Reference to the masked screenshot artifact.
- `candidates`: Locator nodes on screen closest to any unmatched query.

Sources: `[packages/e2e/src/run/records.ts:54-66]()`

---

## 4. Standalone and Open-Host Sessions

The execution architecture supports running test suites against pre-existing browser or device instances (standalone/open-host mode), bypassing the managed process spawning phase. 

- **Standalone Mode**: The engine connects to an external browser/device endpoint using connection options (such as CDP connection URLs or remote driver parameters) rather than launching a local binary.
- **Open-Host Sessions**: Enables attaching tests directly to a running developer instance (such as an active browser debugger or an MCP session host), allowing interactive inspection, step caching, and concurrent execution without tearing down the host environment.

Sources: `[docs/web.mdx:60-60]()`

---

# Page: Events, Steps and Reporting

# Events, Steps and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/gitlab-junit-screenshot-attachment.md](.changeset/gitlab-junit-screenshot-attachment.md)
- [docs/github.mdx](docs/github.mdx)
- [docs/reference/reporters.mdx](docs/reference/reporters.mdx)
- [packages/e2e/schema/fixtures/report-v1.invalid.json](packages/e2e/schema/fixtures/report-v1.invalid.json)
- [packages/e2e/schema/fixtures/report-v1.valid.json](packages/e2e/schema/fixtures/report-v1.valid.json)
- [packages/e2e/schema/report-v1.schema.json](packages/e2e/schema/report-v1.schema.json)
- [packages/e2e/src/report/build.ts](packages/e2e/src/report/build.ts)
- [packages/e2e/src/report/failure-text.ts](packages/e2e/src/report/failure-text.ts)
- [packages/e2e/src/report/format.ts](packages/e2e/src/report/format.ts)
- [packages/e2e/src/report/junit.ts](packages/e2e/src/report/junit.ts)
- [packages/e2e/src/report/list-explore.ts](packages/e2e/src/report/list-explore.ts)
- [packages/e2e/src/report/list-model.ts](packages/e2e/src/report/list-model.ts)
- [packages/e2e/src/report/list-steps.ts](packages/e2e/src/report/list-steps.ts)
- [packages/e2e/src/report/list.ts](packages/e2e/src/report/list.ts)
- [packages/e2e/src/report/live-window.ts](packages/e2e/src/report/live-window.ts)
- [packages/e2e/src/report/markdown.ts](packages/e2e/src/report/markdown.ts)
- [packages/e2e/src/report/running-tree.ts](packages/e2e/src/report/running-tree.ts)
- [packages/e2e/src/report/traces.ts](packages/e2e/src/report/traces.ts)
- [packages/e2e/src/report/write.ts](packages/e2e/src/report/write.ts)
- [packages/e2e/src/run/events.ts](packages/e2e/src/run/events.ts)
- [packages/e2e/src/run/failure-evidence.ts](packages/e2e/src/run/failure-evidence.ts)
- [packages/e2e/src/run/last-run.ts](packages/e2e/src/run/last-run.ts)
- [packages/e2e/src/run/runner.ts](packages/e2e/src/run/runner.ts)
- [packages/e2e/src/run/steps.ts](packages/e2e/src/run/steps.ts)
- [packages/e2e/tests/integration/failure-evidence.test.ts](packages/e2e/tests/integration/failure-evidence.test.ts)
- [packages/e2e/tests/unit/last-run.test.ts](packages/e2e/tests/unit/last-run.test.ts)
- [packages/e2e/tests/unit/live-window.test.ts](packages/e2e/tests/unit/live-window.test.ts)
- [packages/e2e/tests/unit/report-failure-text.test.ts](packages/e2e/tests/unit/report-failure-text.test.ts)
- [packages/e2e/tests/unit/report-junit.test.ts](packages/e2e/tests/unit/report-junit.test.ts)
- [packages/e2e/tests/unit/report-list.test.ts](packages/e2e/tests/unit/report-list.test.ts)
- [packages/e2e/tests/unit/report-markdown.test.ts](packages/e2e/tests/unit/report-markdown.test.ts)
- [packages/e2e/tests/unit/schema-fixtures.test.ts](packages/e2e/tests/unit/schema-fixtures.test.ts)
- [packages/e2e/tests/unit/step-progress.test.ts](packages/e2e/tests/unit/step-progress.test.ts)

</details>



This page documents section 4.3 of the `e2e` framework codebase. It covers the execution event spine (`RunEventFact`), step recording and telemetry (`packages/e2e/src/run/steps.ts`), human-readable terminal output via `ListReporter` and live windows (`packages/e2e/src/report/list.ts`), persistence engines (JSON, JUnit, Markdown), the `report-1` JSON schema, and failure evidence collection.

---

## 1. The Run Event Spine (`RunEventFact`)

The execution engine uses a single event spine to stream execution progress from workers and internal orchestrators to reporters and storage sinks [packages/e2e/src/run/events.ts:1-20](). Every event is structured as plain JSON data (`RunEventFact`), allowing IPC transport across worker boundaries without serializing live class handles.

The event emitter (`createRunEventEmitter`) acts as a single writer that stamps sequence numbers (`seq`) and timestamps (`at`) onto each event [packages/e2e/src/run/events.ts:1-19](). If a sink or reporter throws an exception or returns a rejected promise, the emitter quarantines that specific sink for the remainder of the run, preventing consumer errors from failing the test run.

```mermaid
graph TD
  subgraph "Worker Space"
    W["Worker IPC"] -->|serialize| E["RunEventFact"]
  end
  subgraph "Orchestration Space"
    R["Runner / Scheduler"] --> E
    E -->|createRunEventEmitter| S["RunEventSink"]
    S -->|quarantine on failure| L["ListReporter"]
    S -->|write| J["JSON / JUnit / Markdown"]
  end
```
*Figure 1: Event Spine Dispatch and Sink Isolation.*

**Sources:** `packages/e2e/src/run/events.ts:1-321`

---

## 2. Step Telemetry & `StepRecorder`

Attempt-scoped step timelines capture fine-grained telemetry for every test execution [packages/e2e/src/run/steps.ts:1-21](). Steps belong to a closed set of categories defined by `STEP_KINDS` [packages/e2e/src/run/steps.ts:22-25]().

### Step Kinds and Schema
- `agent`: Model-driven instructions (`agent.act`, `agent.waitFor`, `agent.assert`, `agent.extract`).
- `locator`: Explicit screen queries and DOM interactions.
- `assertion`: `expect()` assertions and poll loops.
- `screen`: Low-level visual operations and snapshots.
- `app`: Application lifecycle steps (`app.open`, process start).
- `session`: Session boundary markers.
- `resource`: Network and resource intercepts.

Every step records accounting via `StepMetrics`, model provenance via `StepModelInfo`, and cache interaction mode via `StepCacheInfo` (`self-finalized`, `agent-concluded`, or `missed`) [packages/e2e/src/run/steps.ts:72-152]().

```mermaid
graph TD
  SK["StepKind"] -->|agent| SM["StepModelInfo"]
  SK -->|assertion| SD["StepEvent"]
  SK -->|locator| ST["StepCacheInfo"]
  SK -->|app| M["StepMetrics"]
  SM --> SR["StepRecord"]
  SD --> SR
  ST --> SR
  M --> SR
```
*Figure 2: Step Record Composition across Code Entities.*

**Sources:** `packages/e2e/src/run/steps.ts:1-163`

---

## 3. Live Window & `ListReporter`

The human-readable list reporter (`ListReporter`) is styled after Vitest's default reporter, grouping tests by file and target with nested agent steps [packages/e2e/src/report/list.ts:1-8](). 

When running in a TTY environment, `ListReporter` coordinates with `LiveWindow` and `RunningTree` to render a dynamic view of active workers, live execution counters, and stream buffers [packages/e2e/src/report/list.ts:60-70](). Non-TTY environments (such as CI pipelines) fall back to sequential block printing as tests complete.

```mermaid
graph TD
  EV["RunEventFact"] --> LR["ListReporter.handle"]
  LR -->|TTY Mode| LW["LiveWindow"]
  LR -->|Non-TTY| ST["Sequential Print"]
  LW --> RT["RunningTree"]
  LW --> CT["Counters & Tally"]
```
*Figure 3: ListReporter Event Routing to Terminal UI.*

**Sources:** `packages/e2e/src/report/list.ts:1-105`, `packages/e2e/src/report/running-tree.ts`

---

## 4. Reports, Formats & The `report-1` Schema

The runner aggregates execution records into a canonical `report-1` document (`Report1Document`) defined by `packages/e2e/schema/report-v1.schema.json` [packages/e2e/schema/report-v1.schema.json:1-15]().

### Report Output Formats
1. **JSON (`report.json`)**: Emitted via `writeJsonReport` [packages/e2e/src/report/write.ts](), containing full target provenance, attempt history, step timelines, and model usage metrics.
2. **JUnit (`junit.xml`)**: Generated by `packages/e2e/src/report/junit.ts`, mapping test cases to XML test suites and attaching failure artifacts via `<system-out>` tags.
3. **Markdown (`summary.md`)**: Rendered via `renderMarkdownReport` in `packages/e2e/src/report/markdown.ts`, optimized for pull request comments and job summaries [packages/e2e/src/report/markdown.ts:1-20]().

```mermaid
graph TD
  RR["ResultRecord[]"] --> BR["buildReport"]
  SG["SerialGroupRecord[]"] --> BR
  RE["RunError[]"] --> BR
  BR --> DOC["Report1Document"]
  DOC --> JR["writeJsonReport"]
  DOC --> JU["junit.ts"]
  DOC --> MD["markdown.ts"]
```
*Figure 4: Report Building Pipeline.*

**Sources:** `packages/e2e/src/report/build.ts:1-96`, `packages/e2e/schema/report-v1.schema.json:1-12`, `packages/e2e/src/report/markdown.ts:1-49`

---

## 5. Failure Evidence & Artifact Capture

When a test attempt fails, the execution engine invokes failure evidence collectors (`packages/e2e/src/run/failure-evidence.ts`) to capture diagnostics before teardown.

- **Screenshots**: High-resolution PNG captures linked directly to the failed step or attempt record.
- **Videos**: Attempt-scoped session recordings mapped to specific timeline offsets.
- **App Logs**: Filtered standard error/output from managed app processes and services, parsed via `appErrorsOf` [packages/e2e/src/report/failure-text.ts:140-155]().
- **Stack Traces**: Normalized and relocated via source-map integration (`relocateStack`) [packages/e2e/src/run/steps.ts:10-12]().

**Sources:** `packages/e2e/src/run/failure-evidence.ts`, `packages/e2e/src/report/failure-text.ts:1-60`

---

# Page: Secrets, Redaction and Security Model

# Secrets, Redaction and Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/pr-policy-sweep.yml](.github/workflows/pr-policy-sweep.yml)
- [SECURITY.md](SECURITY.md)
- [docs/agents.mdx](docs/agents.mdx)
- [docs/authentication.mdx](docs/authentication.mdx)
- [docs/debugging.mdx](docs/debugging.mdx)
- [docs/reference/environment.mdx](docs/reference/environment.mdx)
- [docs/reference/security.mdx](docs/reference/security.mdx)
- [docs/security.mdx](docs/security.mdx)
- [packages/e2e/src/cli/docs-url.ts](packages/e2e/src/cli/docs-url.ts)
- [packages/e2e/src/internal/redact.ts](packages/e2e/src/internal/redact.ts)
- [packages/e2e/src/oauth/cli.ts](packages/e2e/src/oauth/cli.ts)
- [packages/e2e/src/oauth/models.ts](packages/e2e/src/oauth/models.ts)
- [packages/e2e/src/oauth/opencode-console.ts](packages/e2e/src/oauth/opencode-console.ts)
- [packages/e2e/src/oauth/providers.ts](packages/e2e/src/oauth/providers.ts)
- [packages/e2e/src/oauth/providers/opencode-console.ts](packages/e2e/src/oauth/providers/opencode-console.ts)
- [packages/e2e/src/oauth/types.ts](packages/e2e/src/oauth/types.ts)
- [packages/e2e/src/run/process-output.ts](packages/e2e/src/run/process-output.ts)
- [packages/e2e/src/run/secrecy.ts](packages/e2e/src/run/secrecy.ts)
- [packages/e2e/tests/helpers/fixture-pages/forms.ts](packages/e2e/tests/helpers/fixture-pages/forms.ts)
- [packages/e2e/tests/helpers/trace-cache.ts](packages/e2e/tests/helpers/trace-cache.ts)
- [packages/e2e/tests/integration/run-user-output.test.ts](packages/e2e/tests/integration/run-user-output.test.ts)
- [packages/e2e/tests/integration/transformed-secrets.test.ts](packages/e2e/tests/integration/transformed-secrets.test.ts)
- [packages/e2e/tests/unit/oauth/cli.test.ts](packages/e2e/tests/unit/oauth/cli.test.ts)
- [packages/e2e/tests/unit/oauth/opencode-console.test.ts](packages/e2e/tests/unit/oauth/opencode-console.test.ts)
- [packages/e2e/tests/unit/secret-ledger.test.ts](packages/e2e/tests/unit/secret-ledger.test.ts)
- [packages/e2e/tests/unit/session-secrecy.test.ts](packages/e2e/tests/unit/session-secrecy.test.ts)
- [packages/github/README.md](packages/github/README.md)
- [packages/web/src/protected-app.ts](packages/web/src/protected-app.ts)
- [scripts/pr-policy/rules.test.ts](scripts/pr-policy/rules.test.ts)
- [scripts/pr-policy/rules.ts](scripts/pr-policy/rules.ts)

</details>



## Purpose and Scope

This page documents the security architecture, secret management mechanisms, and redaction pipeline of the `e2e` framework. It details how the codebase isolates sensitive credentials from untrusted model providers, compiles and enforces redaction across various text encodings, and guarantees security invariants across runner processes, tool loops, and artifact storage.

Sources: [docs/security.mdx:1-47](), [SECURITY.md:26-61]()

---

## 1. Secret Handles and Credential Subsystem

The framework treats plaintext secrets as forbidden inside model inputs, traces, logs, and reports. Instead of raw strings, sensitive data is represented by opaque `Secret` handles [docs/authentication.mdx:142-145]().

### Secret Handle Architecture
- **Opaque Structure**: A `Secret` handle does not expose a `.value` accessor [docs/authentication.mdx:144-145](). It holds only a stable name and purpose.
- **Run-time Resolution**: The runner resolves the underlying value strictly at the point of action (e.g., executing a `fill()` command or satisfying an authorized `type_secret` parameter) [docs/security.mdx:20]().
- **Environment Overrides**: Configuration variables such as `credentials.<name>.password` and `secrets.<name>` can be dynamically overridden via environment variables matching `E2E_USER_<NAME>_PASSWORD` or `E2E_SECRET_<NAME>` [docs/reference/environment.mdx:53-60](). Minimum length rules (at least 6 code points) prevent short, highly common strings from accidentally sweeping ordinary text into redaction blocks [docs/reference/environment.mdx:70-74]().

```ts
import { credentials, secrets } from 'e2e';

// credentials.user returns username as string and password as a Secret handle
const admin = credentials.user('admin');
await screen.getByLabel('Password').fill(admin.password);

// Generic secrets also yield handles
await screen.getByLabel('API Key').fill(secrets.get('stripe-key'));
```

Sources: [docs/authentication.mdx:142-156](), [docs/reference/environment.mdx:53-74]()

---

## 2. The Secret Ledger and Redaction Engine

The core redaction mechanism is implemented in `packages/e2e/src/internal/redact.ts` through the `SecretLedger` and `createRedactor` functions [packages/e2e/src/internal/redact.ts:22-26](). It guarantees that any known secret value is systematically rewritten to `<secret:name>` before reaching external surfaces [docs/security.mdx:18-20]().

### Compilation and Matching Rules
1. **Longest-First Ordering**: Values are sorted by length in descending order, ensuring that nested secrets (where a short secret is a substring of a longer one) are rewritten whole rather than partially [packages/e2e/src/internal/redact.ts:66]() [packages/e2e/tests/unit/secret-ledger.test.ts:25-31]().
2. **Multi-Encoding Redaction**: The compiled pattern matches raw strings as well as serialized forms, including:
   - JSON string escapes (`\uXXXX`, escaped slashes) [packages/e2e/tests/unit/secret-ledger.test.ts:75-90]()
   - URL-encoded query components and form bodies (`encodeURIComponent`) [packages/e2e/tests/unit/secret-ledger.test.ts:44-48]()
   - HTML entities and numeric character references (`&#39;`, `&quot;`, `&lt;`) [packages/e2e/tests/unit/secret-ledger.test.ts:49-53](), [packages/e2e/tests/unit/secret-ledger.test.ts:67-74]()
   - CSV quoted fields (doubled quotes) [packages/e2e/tests/unit/secret-ledger.test.ts:82-86]()
   - Case-transformed variants (Unicode case folding, uppercase, lowercase, capitalization) [packages/e2e/tests/unit/secret-ledger.test.ts:99-133]()
   - Whitespace-normalized spans [packages/e2e/tests/unit/secret-ledger.test.ts:135-144]()

### Diagram: Secret Redaction Data Flow
The following diagram connects natural language operations around secret filtering to their concrete code entities in `packages/e2e/src/internal/redact.ts`.

```mermaid
graph TD
    "RawTextStream"["Raw Text Stream / Output"] -->|"createRedactor()"| "CompileEngine["packages/e2e/src/internal/redact.ts:compile()"]"
    "CompileEngine["packages/e2e/src/internal/redact.ts:compile()"]" -->|"Sorts & Escapes"| "SecretLedger["packages/e2e/src/internal/redact.ts:SecretLedger"]"
    "SecretLedger["packages/e2e/src/internal/redact.ts:SecretLedger"]" -->|"Matches encodings/JSON/URLs"| "RedactedOutput["<secret:name> Marker Output"]"

    style "RawTextStream" fill:none,stroke:#000,stroke-width:2px
    style "CompileEngine" fill:none,stroke:#000,stroke-width:2px
    style "SecretLedger" fill:none,stroke:#000,stroke-width:2px
    style "RedactedOutput" fill:none,stroke:#000,stroke-width:2px
```
Sources: [packages/e2e/src/internal/redact.ts:22-139](), [packages/e2e/tests/unit/secret-ledger.test.ts:7-144]()

---

## 3. Redaction of Process Output, Transcripts, and Artifacts

The runner captures multiple channels of execution evidence. Redaction rules apply differently depending on the artifact type.

### Artifact Redaction Matrix

| Artifact Type | Redaction Behavior | Limitations & Leaks |
| :--- | :--- | :--- |
| **Model Prompts & Inputs** | Fully redacted via `SecretLedger`. | Plaintext values only leak if omitted from config secrets [docs/security.mdx:36-37](). |
| **Text Downloads (`.txt`, `.json`, `.csv`, `.html`, `.htm`)** | Rewritten via `SecretLedger` before disk write [docs/security.mdx:18-19](). | Non-text files or custom mime-types are stored raw [docs/security.mdx:29-31](). |
| **Screenshots** | Secure fields (passwords, encrypted inputs) are masked at the engine layer [docs/security.mdx:25-28](). | Generic inputs or secrets displayed outside secure components appear in pixels [docs/security.mdx:25-28](). |
| **Videos & Recordings** | **No redaction.** Captured raw from the viewport/device display [docs/security.mdx:29-31](). | Must be inspected manually before public distribution [docs/security.mdx:29-31](). |
| **`command.log`** | Captures app `stdout` and `stderr` verbatim [docs/security.mdx:32-33](). | Application logs containing tokens or unmasked secrets will leak into traces [docs/security.mdx:32-33](). |

### Diagram: Artifact and Stream Processing Pipeline
This diagram maps the path of application output and logs to code entity processors in the runner.

```mermaid
graph TD
    "AppOutput"["App stdout / stderr / downloads"] -->|"process-output.ts"| "StreamRedactor["packages/e2e/src/internal/redact.ts:StreamRedactor"]"
    "StreamRedactor["packages/e2e/src/internal/redact.ts:StreamRedactor"]" -->|"Applies Ledger"| "TraceMarkdown["trace.md / summary.md"]"
    "Viewports"["Browser / Device Screen"] -->|"Engine Masking"| "ScreenshotArtifact["attempt-<n>/screenshots/"]"

    style "AppOutput" fill:none,stroke:#000,stroke-width:2px
    style "StreamRedactor" fill:none,stroke:#000,stroke-width:2px
    style "TraceMarkdown" fill:none,stroke:#000,stroke-width:2px
    style "Viewports" fill:none,stroke:#000,stroke-width:2px
    style "ScreenshotArtifact" fill:none,stroke:#000,stroke-width:2px
```
Sources: [docs/security.mdx:18-37](), [docs/debugging.mdx:134-156]()

---

## 4. Security Invariants and Policy Enforcement

The framework relies on a strict trust boundary splitting user code execution from untrusted model/page data [SECURITY.md:26-49]().

### Core Security Invariants
1. **Code-Trust vs. Untrusted Model Input**: 
   - Test files, configurations, custom tools, engines, and cache stores execute with full operating system permissions (`Code-trust`) [SECURITY.md:30-38]() [docs/security.mdx:59-64]().
   - Page DOM content, accessibility trees, and model responses are treated as untrusted evidence (`Untrusted model input`) [SECURITY.md:39-48]() [docs/security.mdx:8-10](). Model outputs are never evaluated as executable code, selectors, or shell commands [docs/security.mdx:53-57]().
2. **Closed Schema Validation**: All model tool calls are validated against closed JSON schemas right before dispatch [docs/security.mdx:53-54](). Unknown tools or malformed arguments trigger an immediate rejection; the model reads the refusal and retries [docs/security.mdx:53-55]().
3. **Policy Denials (`POLICY_DENIED`)**: Operations violating security rules fail with the explicit error code `POLICY_DENIED` [docs/security.mdx:53-57](). Trigger conditions include:
   - Attempting navigation to prohibited URL schemes (`file:`, `data:`, `javascript:`, `view-source:`) [docs/reference/security.mdx:70-72]().
   - Serializing a `Secret` handle into a JSON sink [docs/reference/security.mdx:73-74]().
   - Inspecting or asserting plaintext values of secure fields via getters or matchers (`toHaveValue`, `toHaveText`) [docs/reference/security.mdx:74-75]().
   - Filling secrets into disabled or non-editable nodes, or mismatched password fields [docs/reference/security.mdx:76-78]().
4. **Telemetry Isolation**: Telemetry payloads (shipped via PostHog with `$geoip_disable: true`) collect framework execution metrics, error codes, and run durations, but explicitly exclude test titles, file paths, URLs, instruction strings, environment variables, and credentials [SECURITY.md:83-118]().

Sources: [SECURITY.md:26-118](), [docs/reference/security.mdx:32-85]()

---

# Page: Test Filters & Decision Models

# Test Filters & Decision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ci/gitlab.mdx](docs/ci/gitlab.mdx)
- [docs/decision-models.mdx](docs/decision-models.mdx)
- [docs/filters.mdx](docs/filters.mdx)
- [docs/images/integrations/gitlab.svg](docs/images/integrations/gitlab.svg)
- [packages/decision/README.md](packages/decision/README.md)
- [packages/decision/src/decide.ts](packages/decision/src/decide.ts)
- [packages/decision/src/dispatch.ts](packages/decision/src/dispatch.ts)
- [packages/decision/src/elements.ts](packages/decision/src/elements.ts)
- [packages/decision/src/executor.ts](packages/decision/src/executor.ts)
- [packages/decision/src/filter.ts](packages/decision/src/filter.ts)
- [packages/decision/src/locator.ts](packages/decision/src/locator.ts)
- [packages/decision/src/overlay.ts](packages/decision/src/overlay.ts)
- [packages/decision/src/questions.ts](packages/decision/src/questions.ts)
- [packages/decision/src/types.ts](packages/decision/src/types.ts)
- [packages/decision/tests/elements.test.ts](packages/decision/tests/elements.test.ts)
- [packages/decision/tests/executor-vision.test.ts](packages/decision/tests/executor-vision.test.ts)
- [packages/decision/tests/executor.test.ts](packages/decision/tests/executor.test.ts)
- [packages/decision/tests/filter-helpers.ts](packages/decision/tests/filter-helpers.ts)
- [packages/decision/tests/filter.test.ts](packages/decision/tests/filter.test.ts)
- [packages/decision/tests/helpers.ts](packages/decision/tests/helpers.ts)
- [packages/decision/tests/types/options.ts](packages/decision/tests/types/options.ts)
- [packages/e2e/src/run/test-filters.ts](packages/e2e/src/run/test-filters.ts)
- [packages/e2e/tests/integration/test-filters.test.ts](packages/e2e/tests/integration/test-filters.test.ts)
- [packages/e2e/tests/unit/test-filters.test.ts](packages/e2e/tests/unit/test-filters.test.ts)

</details>



This page covers test filtering mechanisms, sharding integrations, and the `@e2e-dev/decision` package which implements bounded agent step execution using AI SDK decision models instead of free-form language model agent loops.

---

## 1. Overview of Test Filters & Decision Subsystem

The e2e framework separates execution planning from test orchestration. Test filters determine which subset of tests run during a given invocation (e.g., via `--changed-since`), while decision models control how `agent.act` and `agent.assert` steps interpret screen observations and pick subsequent operations.

```mermaid
graph TD
    A["CLI Command: npx e2e run --changed-since"] --> B["Test Collection & Filtering"]
    B --> C["decisionFilter() in @e2e-dev/decision"]
    C --> D["Boolean Question to Decision Model"]
    D --> E["Test Execution Subset"]
    E --> F["Step Execution via decisionExecutor()"]
    F --> G["Action / Target / Verdict Loop"]
    
    subgraph "Code Entity Space"
    C -.->|"packages/decision/src/filter.ts"| D
    F -.->|"packages/decision/src/executor.ts"| G
    end
```
*Sources: `docs/decision-models.mdx` [8-13](), `packages/decision/src/executor.ts` [21-46](), `docs/filters.mdx` [8-12]() *

---

## 2. The `@e2e-dev/decision` Executor

The `decisionExecutor` function defined in `packages/decision/src/executor.ts` builds a `StepExecutor` conforming to the engine interface. Rather than running an open-ended LLM control loop, it restricts actions to deterministic structured choices derived from semantic observations.

### Construction and Validation
`decisionExecutor(options)` validates its parameters at initialization time, throwing a `ConfigurationError` with code `INVALID_CONFIG` if given invalid bounds or non-decision models [packages/decision/src/executor.ts:21-34]().

```mermaid
flowchart TD
    Start["decisionExecutor(options)"] --> CheckObj{"typeof options === 'object'?"}
    CheckObj -->|No| ErrConfig["Throw ConfigurationError: INVALID_CONFIG"]
    CheckObj -->|Yes| CheckModel["checkModel(options.model)"]
    CheckModel --> CheckGates["Validate minProbability & minConfidence in [0, 1]"]
    CheckGates --> ReturnExec["Return StepExecutor instance name: 'decision'"]
    
    subgraph "Code Entity Space"
    CheckModel -.->|"packages/decision/src/model.ts"| CheckGates
    ReturnExec -.->|"packages/decision/src/executor.ts"| ReturnExec
    end
```
*Sources: `packages/decision/tests/executor.test.ts` [10-34](), `packages/decision/src/executor.ts` [21-46]() *

### Action Loop and Operation Selection
For every step, the `Step` class evaluates the current viewport and semantic action space (`packages/decision/src/elements.ts`) [packages/decision/src/executor.ts:78-106](). 
1. **Operation Selection**: The model chooses from available operations (`tap`, `type`, `check`, `submit`, etc.) or terminal outcomes (`done`, `failed`, `blocked`) [packages/decision/src/questions.ts:47-69]().
2. **Target Resolution**: For operations targeting elements, a target question is queried with a forced `none` fallback option to prevent model refusals [packages/decision/src/questions.ts:11-12, 108-125]().
3. **Text Generation**: Free-form text fields (e.g., `type`) are never generated directly by the decision model; a separate lightweight `textModel` (or agent model) writes field values based on goal text, parameters, and page context [packages/decision/src/types.ts:13-20](). Passwords bypass text models entirely and use registered secret handles via `typeSecret` [docs/decision-models.mdx:135-137]().

---

## 3. Test Filters and Change Detection

The `decisionFilter` function in `@e2e-dev/decision` evaluates test suites against version control diffs when running with `--changed-since <ref>` [docs/filters.mdx:8-11]().

### Data Flow for Change Filtering
```mermaid
graph TD
    CLI["npx e2e run --changed-since origin/main"] --> Collector["Test Registry Collection"]
    Collector --> Filter["decisionFilter()"]
    Filter --> DiffEngine["Git Diff & Changed Files Analysis"]
    DiffEngine --> Model["Decision Model (boolean questions)"]
    Model --> DecisionResult{Affected < 20%?}
    DecisionResult -->|Yes| Exclude["Exclude Test"]
    DecisionResult -->|No| Keep["Keep Test in Run"]

    subgraph "Code Entity Space"
    Filter -.->|"packages/decision/src/filter.ts"| DiffEngine
    DiffEngine -.->|"packages/e2e/src/run/test-filters.ts"| Model
    end
```
*Sources: `docs/filters.mdx` [8-12, 70-73](), `packages/decision/src/types.ts` [48-61]() *

### Filtering Rules & Exclusions
- **Threshold**: The filter excludes tests and setup files where the decision model rates the impact likelihood below 20% [docs/filters.mdx:70-71]().
- **Automatic Inclusions**: Config files (`e2e.config.ts`), lockfiles (`pnpm-lock.yaml`, `Cargo.lock`), dependency manifests (`libs.versions.toml`), and test files/setup files with direct code changes are never excluded [docs/filters.mdx:115-124]().
- **Fallback behavior**: If the model evaluation fails or times out after 5 minutes, a warning is emitted and all tests are executed [docs/filters.mdx:126-128]().

---

## 4. Sharding Integration

Both test filters and decision executors operate seamlessly within partitioned test environments via `--shard index/total` [docs/filters.mdx:133](). When sharding is active, filters evaluate only the subset of tests scheduled for the executing machine shard, conserving token usage and model execution latency.

Sources:
- `packages/decision/src/executor.ts` [1-427]()
- `packages/decision/src/filter.ts` [1-150]()
- `packages/decision/src/elements.ts` [1-415]()
- `packages/decision/src/questions.ts` [1-353]()
- `docs/decision-models.mdx` [1-190]()
- `docs/filters.mdx` [1-168]()

---

# Page: Engines

# Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/writing-an-engine.mdx](docs/writing-an-engine.mdx)
- [packages/e2e/src/engine/index.ts](packages/e2e/src/engine/index.ts)
- [packages/e2e/src/engine/session.ts](packages/e2e/src/engine/session.ts)
- [packages/e2e/src/engine/surface.ts](packages/e2e/src/engine/surface.ts)
- [packages/e2e/tests/unit/engine.test.ts](packages/e2e/tests/unit/engine.test.ts)

</details>



This page outlines the engine subsystem in `e2e`, which serves as the typed, model-free abstraction layer bridging test assertions and agent decisions to underlying UI platforms. The engine API decouples runner orchestration from platform-specific execution mechanics. For full implementation details, consult the child pages:
- [Engine Contract & Protocol](#5.1)
- [Web Engine (@e2e-dev/web)](#5.2)
- [Mobile Engine (@e2e-dev/mobile)](#5.3)

Sources: [packages/e2e/src/engine/index.ts:1-22](), [docs/writing-an-engine.mdx:8-12]()

---

## 5.1. Engine Contract & Protocol

The engine contract defines the strict boundary between the test runner and the UI platform implementation. Engines do not communicate with AI models directly; instead, they declare capabilities (`observation`, `actions`, `location`, `pointer`, `keyboard`, `state`, `artifacts`) via `defineEngine` [packages/e2e/src/engine/index.ts:4-9](), [docs/writing-an-engine.mdx:31-40](). The runner grades targets based on these capabilities, dynamically exposing grammar verbs to the agent and locator expressions to the test SDK [packages/e2e/src/engine/surface.ts:32-71]().

For detailed information on `defineEngine`, observation/perform/locate pipelines, `SemanticNode` structures, `EngineError` codes, and JSON-RPC transport layers, see [Engine Contract & Protocol](#5.1).

```mermaid
graph TD
  A["RunnerSession"] --> B["createEngineSession"]
  B --> C["EngineHandle"]
  C --> D["defineEngine"]
  D --> E["observe"]
  D --> F["perform"]
  D --> G["locate"]
  
  sub5.1["Engine Contract Space"]
  style sub5.1 fill:none
```
*Figure 1: Engine contract mapping from session orchestration to runtime capabilities.*

Sources: [packages/e2e/src/engine/index.ts:1-22](), [packages/e2e/src/engine/session.ts:1-13](), [docs/writing-an-engine.mdx:31-40]()

---

## 5.2. Web Engine (`@e2e-dev/web`)

The `@e2e-dev/web` package implements the web browsing engine using Playwright and Chrome DevTools Protocol (CDP) primitives. It manages browser lifecycle states, CDP socket connections, multi-origin page sessions, video capture, and robust selector engines capable of parsing closed shadow DOM boundaries.

For detailed architecture, attempt scoping, in-page read semantics, and `axe-core` accessibility crosschecking, see [Web Engine (@e2e-dev/web)](#5.2).

```mermaid
graph TD
  A["WebEngineConfig"] --> B["engine.ts"]
  B --> C["browser.ts"]
  C --> D["CDPConnection"]
  D --> E["PlaywrightBrowserContext"]
  
  sub5.2["Web Engine Space"]
  style sub5.2 fill:none
```
*Figure 2: Web engine component topology connecting configuration to CDP and browser contexts.*

Sources: [docs/writing-an-engine.mdx:10-11]()

---

## 5.3. Mobile Engine (`@e2e-dev/mobile`)

The `@e2e-dev/mobile` package provides device-based instrumentation for iOS and Android platforms. It coordinates device pools, slot bindings, warm-up routines, surface lifecycles, and mobile-specific node projections (`mobileTools`, deep linking, and native coordinate-based actions).

For comprehensive setup guides, slot management, device fixtures, and touch interaction pipelines, see [Mobile Engine (@e2e-dev/mobile)](#5.3).

```mermaid
graph TD
  A["MobileConfig"] --> B["DevicePool"]
  B --> C["SlotBinding"]
  C --> D["iOSDeviceDriver"]
  C --> E["AndroidDeviceDriver"]
  
  sub5.3["Mobile Engine Space"]
  style sub5.3 fill:none
```
*Figure 3: Mobile engine device allocation and driver control flow.*

Sources: [docs/writing-an-engine.mdx:10-11]()

---

# Page: Engine Contract & Protocol

# Engine Contract & Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [docs/writing-an-engine.mdx](docs/writing-an-engine.mdx)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/engine/index.ts](packages/e2e/src/engine/index.ts)
- [packages/e2e/src/engine/session.ts](packages/e2e/src/engine/session.ts)
- [packages/e2e/src/engine/surface.ts](packages/e2e/src/engine/surface.ts)
- [packages/e2e/src/internal/source.ts](packages/e2e/src/internal/source.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/helpers/fake-engine.ts](packages/e2e/tests/helpers/fake-engine.ts)
- [packages/e2e/tests/integration/engine-contract.test.ts](packages/e2e/tests/integration/engine-contract.test.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [packages/e2e/tests/unit/engine.test.ts](packages/e2e/tests/unit/engine.test.ts)
- [packages/e2e/tests/unit/source-location.test.ts](packages/e2e/tests/unit/source-location.test.ts)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



The engine subsystem defines the SPI contract (`e2e/engine`) that decouples test execution, assertions, and model-driven agent decisions from platform-specific UI drivers (such as browsers, mobile simulators, or custom native shells) [docs/reference/engine.mdx:8-15](). An engine is a model-free body that exposes observation snapshots, locators, actions, and lifecycle hooks [docs/reference/engine.mdx:108-134]().

---

## 1. `defineEngine` & Capability Grading

The `defineEngine` function validates an engine specification, freezes it, computes its supported capabilities, and returns a branded `EngineHandle` [docs/reference/engine.mdx:60-76](). Validation occurs synchronously at configuration load time to prevent silent degradation of capabilities [docs/reference/engine.mdx:19-22]().

```ts
import { defineEngine, type EngineHandle } from 'e2e/engine';

export interface EngineHandle extends Engine {
  readonly capabilities: ReadonlySet<EngineCapability>;
}
```
*Sources: [docs/reference/engine.mdx:67-76]()*

### Validation Rules
`defineEngine` throws a `ConfigurationError` (`INVALID_CONFIG`) if any required field is missing or malformed [docs/reference/engine.mdx:81-82]():
- `name` and `version` must be non-empty strings [docs/reference/engine.mdx:87-88]().
- `spiVersion` must be explicitly set to `1` [docs/reference/engine.mdx:89-89]().
- Methods like `observe`, `locate`, `perform`, and lifecycle hooks must be functions when present [docs/reference/engine.mdx:92-92]().
- Action-dispatching methods (`perform`, `locate`, `performAt`, `keyboard`) require `observe` to be declared [docs/reference/engine.mdx:94-94]().

---

## 2. Core SPI Methods: `observe`, `locate`, & `perform`

The runner and agent coordinate with engines through three primary primitives:

```
+-------------------------------------------------------------------------+
|                  Natural Language Space: Agent & Test                   |
|  agent.act("tap submit") / expect(screen.getByRole('button')).toBe...   |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                Code Entity Space: Runner & Engine Subsystem             |
|                                                                         |
|  [packages/e2e/src/locator/screen.ts] (ScreenImpl / LocatorImpl)        |
|                                     |                                   |
|                                     v (LocatorExpression)               |
|  [packages/e2e/src/engine/resolve.ts] (resolveExpression)               |
|                                     |                                   |
|                                     v                                   |
|  [packages/e2e/src/engine/index.ts] (EngineHandle & SPI methods)        |
|         |                           |                      |            |
|         v                           v                      v            |
|   observe(ctx, opt)             locate(expr, ctx)    perform(ref, act)  |
+-------------------------------------------------------------------------+
```
*Sources: [packages/e2e/src/locator/screen.ts:104-122](), [packages/e2e/src/engine/index.ts:1-22](), [packages/e2e/src/engine/contract.ts:92-124]()*

- **`observe(context, options?)`**: Captures a structural snapshot of the current view hierarchy, returning an `EngineSnapshot` containing the root `SemanticNode`, viewport metrics, and optional pixels [docs/reference/engine.mdx:165-165]().
- **`locate(expression, context)`**: Resolves a structured `LocatorExpression` directly against the engine's current node tree [docs/reference/engine.mdx:37-40](). Engines can leverage `resolveExpression` to handle standard query semantics [docs/reference/engine.mdx:36-36]().
- **`perform(ref, action, context)`**: Executes a primitive action (`LocatorAction`) on a specific `NodeRef` [docs/reference/engine.mdx:122-122]().

---

## 3. SemanticNode & Data Representation

The engine observation tree is composed of `SemanticNode` items. Each node contains a stable reference, semantic roles, accessible names, visible text, and values [packages/e2e/src/engine/contract.ts:145-173]().

```ts
export interface SemanticNode {
  readonly ref: NodeRef;
  readonly role?: string;
  readonly name?: string;
  readonly text?: string;
  readonly value?: string;
  readonly selection?: string;
  readonly testId?: string;
  readonly inputPurpose?: 'username' | 'password' | 'one-time-code' | 'generic-secret' | 'none';
  readonly states?: Readonly<Partial<Record<'checked' | 'disabled' | 'selected' | 'expanded' | 'pressed' | 'hidden' | 'secure', boolean>>>;
  readonly children?: readonly SemanticNode[];
}
```
*Sources: [packages/e2e/src/engine/contract.ts:145-173]()*

### Observation Text Limits
To prevent token exhaustion and memory inflation during agent prompts, string values in observation nodes are strictly truncated:
- `OBSERVED_NAME_LIMIT`: `256` characters [packages/e2e/src/engine/contract.ts:141-141]().
- `OBSERVED_TEXT_LIMIT`: `512` characters [packages/e2e/src/engine/contract.ts:142-142]().

---

## 4. EngineError Taxonomy & Codes

Errors thrown across the engine contract are mapped into standard runner error categories: `ConfigurationError`, `InfrastructureError`, and `TestError` [packages/e2e/src/engine/index.ts:32-32](). 

Key error definitions and retryable transport conditions are managed via `ENGINE_ERROR_CODES` and `RETRYABLE_ENGINE_ERROR_CODES` [packages/e2e/src/engine/index.ts:68-77](). Common failure codes include:
- `UNSUPPORTED_CAPABILITY`: Raised when calling an un-declared engine capability.
- `NOT_ACTIONABLE`: Raised when attempting interaction with an obscured or disabled node.
- `ENGINE_FAILURE`: Underlying driver crashed or failed to respond.

*Sources: [packages/e2e/src/engine/index.ts:68-79](), [docs/writing-an-engine.mdx:120-128]()*

---

## 5. JSON-RPC Engine Transport & Lifecycle Hooks

Engines run either in-process or out-of-process via a structured JSON-RPC transport protocol over sockets. Every operation carries an `OperationContext` specifying execution budget and abort signals [packages/e2e/src/engine/contract.ts:29-53]().

```
+-------------------------------------------------------------------------+
|                     Engine Lifecycle Sequence                           |
|                                                                         |
|  [Worker/Runner]                  [EngineHandle / SPI]                  |
|        |                                    |                           |
|        |---- prepare() -------------------->| (One time per target)     |
|        |---- init() ----------------------->| (One time per worker)     |
|        |                                    |                           |
|        |---- startAttempt() --------------->|                           |
|        |     observe() / locate()           |                           |
|        |     perform()                      |                           |
|        |---- settleAttempt() -------------->|                           |
|        |---- endAttempt() ----------------->|                           |
|        |                                    |                           |
|        |---- dispose() -------------------->| (Worker shutdown)         |
|        |---- finish() --------------------->| (Target cleanup)          |
+-------------------------------------------------------------------------+
```
*Sources: [docs/writing-an-engine.mdx:136-144](), [packages/e2e/tests/integration/engine-contract.test.ts:83-123]()*

---

## 6. Conformance Tests

To guarantee out-of-tree engines behave correctly and comply with runner protocols, the e2e codebase provides an integration test suite (`packages/e2e/tests/integration/engine-contract.test.ts`) [packages/e2e/tests/integration/engine-contract.test.ts:1-7](). 

The test suite validates:
- Proper propagation of `OperationContext` (`signal`, `timeoutMs`, `runId`, `attemptId`, `origin`) [packages/e2e/tests/integration/engine-contract.test.ts:149-167]().
- Correct invocation sequence of `init`, `startAttempt`, `endAttempt`, and `dispose` [packages/e2e/tests/integration/engine-contract.test.ts:83-123]().
- Proper classification of engine initialization failures as infrastructure errors [packages/e2e/tests/integration/engine-contract.test.ts:126-146]().

*Sources: [packages/e2e/tests/integration/engine-contract.test.ts:48-146]*

---

# Page: Web Engine (@e2e-dev/web)

# Web Engine (@e2e-dev/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.fallowrc.json](.fallowrc.json)
- [apps/testbed/tests/download.e2e.ts](apps/testbed/tests/download.e2e.ts)
- [apps/testbed/tests/request-continue.e2e.ts](apps/testbed/tests/request-continue.e2e.ts)
- [apps/testbed/tests/request-fulfill.e2e.ts](apps/testbed/tests/request-fulfill.e2e.ts)
- [docs/reference/web.mdx](docs/reference/web.mdx)
- [packages/web/src/browser.ts](packages/web/src/browser.ts)
- [packages/web/src/index.ts](packages/web/src/index.ts)
- [packages/web/src/route-options.ts](packages/web/src/route-options.ts)
- [packages/web/tests/integration/routes.test.ts](packages/web/tests/integration/routes.test.ts)
- [packages/web/tests/types/routes.ts](packages/web/tests/types/routes.ts)
- [packages/web/tests/unit/route-options.test.ts](packages/web/tests/unit/route-options.test.ts)
- [packages/web/tests/unit/surface-guard.test.ts](packages/web/tests/unit/surface-guard.test.ts)

</details>



`@e2e-dev/web` is the official web testing engine for the `e2e` framework [docs/reference/web.mdx:8-10](). It drives Chromium, Firefox, and WebKit browsers using `playwright-core`, mapping engine-agnostic agent actions and assertions onto robust browser surfaces [docs/reference/web.mdx:8-10](). It contributes the `browser` fixture, manages page automation, intercepts network routes, records screencasts, and interfaces with local or remote CDP (Chrome DevTools Protocol) providers [docs/reference/web.mdx:8-10, docs/reference/web.mdx:50-53, packages/web/src/browser.ts:2-6]().

As a parent overview page, this document summarizes the architecture of `@e2e-dev/web`. For deep technical implementations, see the child pages:
- [Browser Lifecycle & Sessions](#5.2.1)
- [Semantics, Observation and Actions](#5.2.2)
- [Accessibility Crosscheck & Conformance](#5.2.3)

---

## 1. Sub-Topics & Architecture Overview

The web engine integrates closely with the `e2e` core runtime by fulfilling the Engine SPI contract (`defineEngine`, observe, perform, locate). It exposes an integrated test and describe surface [packages/web/src/index.ts:48-55]() and encapsulates Playwright page controls within robust attempt execution boundaries.

### Browser Lifecycle & Sessions

The browser lifecycle subsystem manages browser launching, remote CDP connections, worker slots, persistent contexts, and artifact collection (such as screencast videos and downloads) [docs/reference/web.mdx:50-53, docs/reference/web.mdx:140-175](). Targets are configured using the `web()` engine factory function [docs/reference/web.mdx:9-19](), which supports options for viewports, localized user agents, media emulation, and basic auth headers [docs/reference/web.mdx:48-63]().

For detailed information on browser sessions, connection providers, attempt lifecycles, and route interceptors, see [Browser Lifecycle & Sessions](#5.2.1).

Sources: `docs/reference/web.mdx:8-175`, `packages/web/src/browser.ts:1-100`, `packages/web/src/index.ts:1-56`

### Semantics, Observation and Actions

Interacting with web applications requires capturing in-page read semantics, observing DOM state changes, and resolving locators accurately [packages/web/src/browser.ts:2-6](). The web engine handles selector resolution, handles closed shadow DOM structures, evaluates page functions safely, and translates user actions into high-fidelity browser mouse and keyboard events [packages/web/src/browser.ts:15-44]().

For detailed information on locator engines, in-page accessibility trees, observation capture, and evaluation mechanics, see [Semantics, Observation and Actions](#5.2.2).

Sources: `packages/web/src/browser.ts:15-44`, `docs/reference/web.mdx:27-33`

### Accessibility Crosscheck & Conformance

To ensure agent interactions align with user accessibility expectations, the web engine implements an `axe-core` crosscheck harness. This validates that computed roles, names, and semantic snapshots conform to accessibility standards and correctly reflect the state of the document under test.

For detailed information on the conformance test suite and `axe-core` harness integration, see [Accessibility Crosscheck & Conformance](#5.2.3).

Sources: `docs/reference/web.mdx:27-33`

---

## 2. Component Mapping & Code Entity Space

To bridge natural language concepts with codebase entities, the following diagrams associate web engine components with their defining modules and functions.

### Diagram 1: Web Engine Component Topology

```mermaid
graph TD
    Config["E2EConfig e2e.config.ts"] -->|Involves| WebFactory["web() packages/web/src/engine.ts"]
    WebFactory -->|Configures| Surface["PlaywrightSurface packages/web/src/surface.ts"]
    Surface -->|Manages| Browser["Browser Fixture packages/web/src/browser.ts"]
    Browser -->|Interception| Routes["WebRoute packages/web/src/browser.ts"]
    Browser -->|Actions| Actions["Action Dispatcher packages/web/src/actions.ts"]
    Browser -->|Evaluation| Eval["compileEvaluation packages/web/src/evaluation.ts"]

    sub-topic-1["Browser Lifecycle & Sessions"] -.-> Surface
    sub-topic-2["Semantics, Observation and Actions"] -.-> Actions
    sub-topic-3["Accessibility Crosscheck"] -.-> Eval
```
Sources: `docs/reference/web.mdx:8-19`, `packages/web/src/browser.ts:2-45`, `packages/web/src/index.ts:11-16`

### Diagram 2: Execution Flow from Test API to Playwright Core

```mermaid
sequenceDiagram
    participant Test as Test File tests/*.e2e.ts
    participant Index as Web Index packages/web/src/index.ts
    participant Surface as PlaywrightSurface packages/web/src/surface.ts
    participant PwCore as Playwright Core playwright-core

    Test->>Index: "import { test, describe } from '@e2e-dev/web'"
    Test->>Surface: "browser.goto(url), browser.locator()"
    Surface->>PwCore: "page.goto(), page.locator()"
    PwCore-->>Surface: "CDP Event / DOM State"
    Surface-->>Test: "Resolved Action / Assertion Verdict"
```
Sources: `packages/web/src/index.ts:8-56`, `docs/reference/web.mdx:23-33`, `packages/web/src/browser.ts:2-10`

---

# Page: Browser Lifecycle & Sessions

# Browser Lifecycle & Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/app-command-exit.md](.changeset/app-command-exit.md)
- [.fallowrc.json](.fallowrc.json)
- [apps/testbed/tests/download.e2e.ts](apps/testbed/tests/download.e2e.ts)
- [apps/testbed/tests/request-continue.e2e.ts](apps/testbed/tests/request-continue.e2e.ts)
- [apps/testbed/tests/request-fulfill.e2e.ts](apps/testbed/tests/request-fulfill.e2e.ts)
- [docs/browser.mdx](docs/browser.mdx)
- [docs/reference/web.mdx](docs/reference/web.mdx)
- [packages/e2e/src/run/declared-processes.ts](packages/e2e/src/run/declared-processes.ts)
- [packages/e2e/src/run/provision.ts](packages/e2e/src/run/provision.ts)
- [packages/e2e/src/run/standalone.ts](packages/e2e/src/run/standalone.ts)
- [packages/e2e/tests/integration/shared-app-processes.test.ts](packages/e2e/tests/integration/shared-app-processes.test.ts)
- [packages/e2e/tests/unit/declared-processes.test.ts](packages/e2e/tests/unit/declared-processes.test.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/src/attempt-session.ts](packages/web/src/attempt-session.ts)
- [packages/web/src/browser.ts](packages/web/src/browser.ts)
- [packages/web/src/engine.ts](packages/web/src/engine.ts)
- [packages/web/src/index.ts](packages/web/src/index.ts)
- [packages/web/src/observation-capture.ts](packages/web/src/observation-capture.ts)
- [packages/web/src/route-options.ts](packages/web/src/route-options.ts)
- [packages/web/src/video.ts](packages/web/src/video.ts)
- [packages/web/tests/integration/media.test.ts](packages/web/tests/integration/media.test.ts)
- [packages/web/tests/integration/protected-app.test.ts](packages/web/tests/integration/protected-app.test.ts)
- [packages/web/tests/integration/routes.test.ts](packages/web/tests/integration/routes.test.ts)
- [packages/web/tests/integration/wait-for-response.test.ts](packages/web/tests/integration/wait-for-response.test.ts)
- [packages/web/tests/types/connection.ts](packages/web/tests/types/connection.ts)
- [packages/web/tests/types/routes.ts](packages/web/tests/types/routes.ts)
- [packages/web/tests/unit/attempt-session.test.ts](packages/web/tests/unit/attempt-session.test.ts)
- [packages/web/tests/unit/browser-provider.test.ts](packages/web/tests/unit/browser-provider.test.ts)
- [packages/web/tests/unit/cdp-connect.test.ts](packages/web/tests/unit/cdp-connect.test.ts)
- [packages/web/tests/unit/protected-app-options.test.ts](packages/web/tests/unit/protected-app-options.test.ts)
- [packages/web/tests/unit/route-options.test.ts](packages/web/tests/unit/route-options.test.ts)
- [packages/web/tests/unit/surface-guard.test.ts](packages/web/tests/unit/surface-guard.test.ts)
- [packages/web/tests/unit/surface-lifecycle.test.ts](packages/web/tests/unit/surface-lifecycle.test.ts)
- [packages/web/tests/unit/video.test.ts](packages/web/tests/unit/video.test.ts)

</details>



The `@e2e-dev/web` package implements the web engine for e2e, driving Chromium, Firefox, and WebKit through Playwright [docs/reference/web.mdx:8-10](). This page details the internal architecture governing the browser lifecycle, attempt sessions, CDP connections, leased browser providers, request routing, screencast video recording, and protected application boundaries.

---

## 1. Engine Configuration & Initialization

The web engine is configured using the `web()` factory function [packages/web/src/engine.ts:57](), which parses and validates user options against the configuration SPI. It enforces mutual exclusivity rules—such as prohibiting `connect` alongside a hosted `BrowserProvider` [packages/web/src/engine.ts:71]—and initializes the underlying `PlaywrightSurface` [packages/web/src/engine.ts:105] instance.

The lifecycle bridges high-level test declarations to low-level Playwright primitives through explicit SPI hooks: `prepare`, `startAttempt`, `settleAttempt`, `endAttempt`, and `dispose` [packages/web/src/engine.ts:111-118]().

```mermaid
graph TD
    A["ConfigUserSpace"] -->|calls| B["web(options) [packages/web/src/engine.ts:57]"]
    B -->|validates & instantiates| C["PlaywrightSurface [packages/web/src/surface.ts]"]
    C -->|registers via| D["defineEngine [packages/web/src/engine.ts:106]"]
    D -->|invokes| E["prepare(info) [packages/web/src/surface.ts]"]
    D -->|invokes| F["startAttempt(context) [packages/web/src/surface.ts]"]
    D -->|invokes| G["endAttempt(context) [packages/web/src/surface.ts]"]
```
*Sources: [packages/web/src/engine.ts:57-118](), [packages/web/src/surface.ts:1-100]()*

---

## 2. Attempt Sessions & State Isolation

Each test attempt is managed by an `AttemptSession` instance [packages/web/src/attempt-session.ts:49](). It owns the live binding to the browser context, reference registries (`RefRegistry`), generation tracking tokens, and queuing mechanics for asynchronous operations.

### Key Mechanisms
- **Generation Tokens**: `token()` [packages/web/src/attempt-session.ts:75]() returns an immutable generation object. Asynchronous operations validate this token using `check(token)` [packages/web/src/attempt-session.ts:78](), throwing an `EngineError` with code `NODE_STALE` if the CDP transport or browser context shifted during read execution.
- **Sequential Observations**: `observeInTurn()` [packages/web/src/attempt-session.ts:95]() serializes observation requests, preventing overlapping screen captures from racing and invalidating element handles.

```mermaid
graph TD
    A["AttemptStart"] -->|initializes| B["AttemptSession [packages/web/src/attempt-session.ts:49]"]
    B -->|allocates| C["RefRegistry [packages/web/src/attempt-session.ts:50]"]
    B -->|generates| D["GenerationToken [packages/web/src/attempt-session.ts:74]"]
    E["AsyncReadOperation"] -->|calls| F["check(token) [packages/web/src/attempt-session.ts:78]"]
    F -->|matches generation| G["ProceedExecution"]
    F -->|generation mismatch| H["Throw NODE_STALE [packages/web/src/attempt-session.ts:80]"]
```
*Sources: [packages/web/src/attempt-session.ts:49-125]()*

---

## 3. CDP Connection and Hosted Providers

The web engine communicates with browsers either via local Playwright launches, remote CDP endpoints (`connect.cdpEndpoint`) [docs/reference/web.mdx:141-144](), or managed cloud providers (`BrowserProvider`) [packages/reference/web.mdx:80-91]().

### Connection Strategies
1. **Local Launch**: Playwright spawns a local browser binary using context options defined in `PlaywrightSurface`.
2. **CDP Attach**: Connects over WebSocket to an existing browser instance. When `connect.reconnectEndpoint` is supplied [docs/reference/web.mdx:146-153](), the engine opts into a persistent context allowing recovery after a dropped CDP transport.
3. **Leased Providers**: A `BrowserProvider` leases remote instances per worker slot or per attempt [packages/web/src/provider.ts](). The engine manages cleanup and session teardown via provider-specific release hooks.

```mermaid
graph TD
    A["WebOptions [packages/web/src/surface.ts]"] -->|has connect| B["connectCdp [packages/web/src/browser-connection.ts]"]
    A -->|has browser provider| C["BrowserProvider.acquire [packages/web/src/provider.ts]"]
    B -->|returns| D["BrowserBinding [packages/web/src/cdp-recovery.ts]"]
    C -->|returns| D
    D -->|binds to| E["AttemptSession [packages/web/src/attempt-session.ts]"]
```
*Sources: [docs/reference/web.mdx:138-166](), [packages/web/src/attempt-session.ts:128-140](), [packages/web/src/provider.ts:1-50]()*

---

## 4. Request Interception & Routing

Tests can intercept, modify, or mock network traffic using `browser.route()` [docs/browser.mdx:33-40]() and inspect responses using `browser.waitForResponse()` [docs/browser.mdx:52-60]().

### Route Actions
The `WebRoute` interface [packages/web/src/browser.ts:82]() exposes decision functions:
- `fulfill(response)` [packages/web/src/browser.ts:93](): Responds with status, headers, and json/body/path payloads [packages/web/src/browser.ts:57-68]().
- `continue(overrides)` [packages/web/src/browser.ts:95](): Forwards modified request parameters to the network [packages/web/src/browser.ts:71-80]().
- `fallback()` [packages/web/src/browser.ts:96](): Passes the request to the previously registered route handler.
- `abort()` [packages/web/src/browser.ts:99](): Aborts the request connection.

```mermaid
graph TD
    A["NetworkRequest"] -->|intercepted by| B["browser.route [docs/browser.mdx:33]"]
    B -->|invokes handler| C["WebRoute [packages/web/src/browser.ts:82]"]
    C -->|calls fulfill| D["route.fulfill [packages/web/src/browser.ts:93]"]
    C -->|calls continue| E["route.continue [packages/web/src/browser.ts:95]"]
    C -->|calls fallback| F["route.fallback [packages/web/src/browser.ts:96]"]
    C -->|calls abort| G["route.abort [packages/web/src/browser.ts:99]"]
```
*Sources: [docs/browser.mdx:31-62](), [packages/web/src/browser.ts:57-100]()*

---

## 5. Video Recording and Screencast

When video capture is enabled by the configuration mode, recording is managed by either `VideoRecorder` [packages/web/src/video.ts]() or `ProviderVideo` [packages/web/src/provider-video.ts]().

### Recording Lifecycle
- **Arming**: `VideoRecorder.arm(page)` attaches to Playwright's screencast API, configuring frame size and JPEG quality [packages/web/tests/unit/video.test.ts:32-46]().
- **Segment Rotation**: Navigations and page closures trigger segment rotation, producing distinct part files (e.g., `video.webm`, `video-part2.webm`) [packages/web/tests/unit/video.test.ts:90-97]().
- **First-Frame Guard**: The recorder waits for the initial video frame paint before ending segments, preventing blank recordings [packages/web/tests/unit/video.test.ts:68-82]().

```mermaid
graph TD
    A["AttemptStart"] -->|initializes| B["VideoRecorder [packages/web/src/video.ts]"]
    B -->|arms page| C["page.screencast.start [packages/web/tests/unit/video.test.ts:32]"]
    C -->|captures frames| D["SegmentRotation [packages/web/tests/unit/video.test.ts:91]"]
    D -->|writes file| E["ArtifactStore [packages/e2e/src/run/standalone.ts]"]
```
*Sources: [packages/web/src/video.ts](), [packages/web/tests/unit/video.test.ts:68-116]()*

---

## 6. Protected Applications & Security Boundaries

The web engine enforces security constraints around protected apps, credential injections, and cookie manipulation. 

### Security Invariants
- **Basic Auth**: Credentials provided via `basicAuth` are scrubbed and registered with the secret ledger, preventing leakage into execution transcripts.
- **Cookie Validation**: `browser.setCookies()` validates URLs against permitted schemes (`http:`/`https:`) and domain scopes, rejecting invalid contexts with `POLICY_DENIED` [docs/browser.mdx:180-182]().
- **Header Sanitization**: Custom request and response headers undergo normalization and validation via `packages/web/src/protected-app.ts` to ensure compatibility with site security policies.

```mermaid
graph TD
    A["BrowserAction"] -->|sets cookies/headers| B["ProtectedAppValidation [packages/web/src/protected-app.ts]"]
    B -->|validates scheme & domain| C["SecurityBoundaryCheck"]
    C -->|valid| D["ExecutePlaywrightAPI"]
    C -->|invalid| E["Throw POLICY_DENIED [docs/browser.mdx:181]"]
```
*Sources: [docs/browser.mdx:174-183](), [packages/web/src/protected-app.ts]()*

---

# Page: Semantics, Observation and Actions

# Semantics, Observation and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/check-through-label.md](.changeset/check-through-label.md)
- [.changeset/list-label-drawn-checkbox.md](.changeset/list-label-drawn-checkbox.md)
- [apps/testbed/app/pages/controls.mjs](apps/testbed/app/pages/controls.mjs)
- [apps/testbed/tests/controls.e2e.ts](apps/testbed/tests/controls.e2e.ts)
- [apps/testbed/tests/keyboard.e2e.ts](apps/testbed/tests/keyboard.e2e.ts)
- [apps/testbed/tests/locator-misc-2.e2e.ts](apps/testbed/tests/locator-misc-2.e2e.ts)
- [apps/testbed/tests/screenshot.e2e.ts](apps/testbed/tests/screenshot.e2e.ts)
- [packages/web/src/actions.ts](packages/web/src/actions.ts)
- [packages/web/src/browser-connection.ts](packages/web/src/browser-connection.ts)
- [packages/web/src/cdp-selectors.ts](packages/web/src/cdp-selectors.ts)
- [packages/web/src/closed-shadow.ts](packages/web/src/closed-shadow.ts)
- [packages/web/src/evaluation.ts](packages/web/src/evaluation.ts)
- [packages/web/src/frame-document.ts](packages/web/src/frame-document.ts)
- [packages/web/src/in-page/read-semantics.ts](packages/web/src/in-page/read-semantics.ts)
- [packages/web/src/locators.ts](packages/web/src/locators.ts)
- [packages/web/src/observation.ts](packages/web/src/observation.ts)
- [packages/web/src/observe.ts](packages/web/src/observe.ts)
- [packages/web/src/read-node.ts](packages/web/src/read-node.ts)
- [packages/web/src/screenshot-caret.ts](packages/web/src/screenshot-caret.ts)
- [packages/web/src/selector-engines.ts](packages/web/src/selector-engines.ts)
- [packages/web/src/support.ts](packages/web/src/support.ts)
- [packages/web/src/surface.ts](packages/web/src/surface.ts)
- [packages/web/tests/conformance/expected.txt](packages/web/tests/conformance/expected.txt)
- [packages/web/tests/crosscheck/expected.txt](packages/web/tests/crosscheck/expected.txt)
- [packages/web/tests/crosscheck/fixtures.ts](packages/web/tests/crosscheck/fixtures.ts)
- [packages/web/tests/helpers/fixture-app.ts](packages/web/tests/helpers/fixture-app.ts)
- [packages/web/tests/integration/cdp-recovery.test.ts](packages/web/tests/integration/cdp-recovery.test.ts)
- [packages/web/tests/integration/check-actions.test.ts](packages/web/tests/integration/check-actions.test.ts)
- [packages/web/tests/integration/evaluate.test.ts](packages/web/tests/integration/evaluate.test.ts)
- [packages/web/tests/integration/lifecycle.test.ts](packages/web/tests/integration/lifecycle.test.ts)
- [packages/web/tests/integration/read-node-checked.test.ts](packages/web/tests/integration/read-node-checked.test.ts)
- [packages/web/tests/integration/read-node-roles.test.ts](packages/web/tests/integration/read-node-roles.test.ts)
- [packages/web/tests/integration/screenshot-caret.test.ts](packages/web/tests/integration/screenshot-caret.test.ts)
- [packages/web/tests/integration/stalled-frame.test.ts](packages/web/tests/integration/stalled-frame.test.ts)
- [packages/web/tests/integration/visibility.test.ts](packages/web/tests/integration/visibility.test.ts)
- [packages/web/tests/unit/actions.test.ts](packages/web/tests/unit/actions.test.ts)
- [packages/web/tests/unit/cdp-selectors.test.ts](packages/web/tests/unit/cdp-selectors.test.ts)
- [packages/web/tests/unit/closed-shadow.test.ts](packages/web/tests/unit/closed-shadow.test.ts)
- [packages/web/tests/unit/errors.test.ts](packages/web/tests/unit/errors.test.ts)
- [packages/web/tests/unit/evaluation.test.ts](packages/web/tests/unit/evaluation.test.ts)
- [packages/web/tests/unit/locators.test.ts](packages/web/tests/unit/locators.test.ts)
- [packages/web/tests/unit/observation-capture.test.ts](packages/web/tests/unit/observation-capture.test.ts)
- [packages/web/tests/unit/observe.test.ts](packages/web/tests/unit/observe.test.ts)
- [packages/web/tests/unit/semantic-fallback.test.ts](packages/web/tests/unit/semantic-fallback.test.ts)

</details>



## Purpose and Scope
This section details the web engine's core implementation for translating raw DOM trees into structured semantic data, capturing agent observations, resolving locators via custom selector engines, dispatching robust user actions, handling script evaluation, and piercing closed shadow DOM boundaries. 

Sources: `[packages/web/src/surface.ts:1-1312]()`, `[packages/web/src/in-page/read-semantics.ts:1-1657]()`

---

## 1. In-Page Read-Semantics & Observation Capture

The in-page semantic reader is implemented in `[packages/web/src/in-page/read-semantics.ts:1-1658]`. Because Playwright serializes it using `toString()` and executes it directly inside the browser context, it is self-contained with no module-scope references or external imports beyond types.

The reader operates across three modes (`SemanticMode`):
- `node`: Reads a single element for locator-based actions via `[packages/web/src/read-selector.ts]()` and `[packages/web/src/label-selector.ts]().`
- `hidden`: Evaluates the `states.hidden` property for a single element.
- `tree`: Walks the document and shadow subtrees to assemble an agent observation snapshot, returning live element handles aligned with a flattened node list.

Elements matching skip criteria (such as `<script>`, `<style>`, `<noscript>`, or `<next-route-announcer>`) are ignored, while opaque elements (`svg`, `math`, `canvas`, `video`, `audio`) are treated as leaf nodes.

```mermaid
graph TD
    A["NaturalLanguageQuery"] --> B["captureDocument"]
    B --> C["PlaywrightSurfaceObserve"]
    C --> D["readSemanticsFunction"]
    D --> E["SemanticNodeTree"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Observation capture bridging natural language concepts to structured `SemanticNode` trees via `[packages/web/src/observation.ts]()` and `[packages/web/src/in-page/read-semantics.ts]()`.*

Sources: `[packages/web/src/in-page/read-semantics.ts:1-100]`, `[packages/web/src/observation.ts:1-200]()`

---

## 2. Locators and Selector Engines

Locator expressions defined in the public SDK are translated into Playwright locators and custom selector engines within `[packages/web/src/locators.ts:1-441]` and `[packages/web/src/selector-engines.ts:1-200]`.

When resolving queries:
- **Test ID Selectors**: `testIdSelector()` encodes test ID attributes into `internal:testid=[...]` selectors without polluting global Playwright process state (`[packages/web/src/locators.ts:43-50]()`).
- **Glyph-Tolerant Names**: `glyphTolerantName()` maps icon fonts and private-use character points, allowing names like `"Login"` to match browser implementations containing icon glyph prefixes (`[packages/web/src/locators.ts:104-111]()`).
- **Closed Shadow Support**: Root queries traverse open and closed shadow boundaries using custom selector engines registered via `[packages/web/src/closed-shadow.ts:1-150]`.

```mermaid
graph TD
    LE["LocatorExpression"] --> CO["candidatesOf"]
    CO --> SE["selector-engines.ts"]
    CO --> CS["closed-shadow.ts"]
    SE --> PW["PlaywrightLocator"]
    CS --> PW

    style LE fill:#fff,stroke:#333,stroke-width:2px
    style PW fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Locator compilation and candidate resolution pipeline across custom engines and shadow boundaries.*

Sources: `[packages/web/src/locators.ts:1-141]`, `[packages/web/src/selector-engines.ts:1-100]`, `[packages/web/src/closed-shadow.ts:1-100]`

---

## 3. Actions and Dispatch Mechanics

Action dispatch for clicks, typing, fills, and custom gestures is handled by `[packages/web/src/actions.ts:1-507]` and helper routines in `[packages/web/src/support.ts:1-571]`. 

Key behaviors include:
- **Checkbox/Radio State Control**: `setChecked()` polls control states until deadlines are reached, managing labels, native inputs, and component library stand-ins that intercept pointer events (`[packages/web/src/actions.ts:50-92]()`).
- **Action Error Classification**: `classifyActionError()` parses Playwright failure logs and timeout exceptions, categorizing errors into retryable node states or non-actionable failures (`[packages/web/src/actions.ts:60-144]()`).
- **Pointer Drag Management**: `performPointerDrag()` coordinates source-destination bounding box calculations, viewport intersection checks, and mouse event sequences (`[packages/web/src/support.ts:112-170]()`).

Sources: `[packages/web/src/actions.ts:1-144]`, `[packages/web/src/support.ts:112-170]`

---

## 4. Evaluation and Closed Shadow DOM Support

Script evaluation and DOM patching are managed across `[packages/web/src/evaluation.ts:1-150]` and `[packages/web/src/closed-shadow.ts:1-150]`. 

- **Evaluation**: Expressions and functions are evaluated within frame contexts, translating results and handling serialization boundaries.
- **Closed Shadow DOM**: Because browsers restrict access to closed shadow roots via standard DOM APIs, `[packages/web/src/closed-shadow.ts]()` injects runtime initialization scripts that hook native element shadow root creation methods (`Element.prototype.attachShadow`), registering references for observation traversal and selector querying.

Sources: `[packages/web/src/evaluation.ts:1-100]`, `[packages/web/src/closed-shadow.ts:1-100]`

---

# Page: Accessibility Crosscheck & Conformance

# Accessibility Crosscheck & Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/check-through-label.md](.changeset/check-through-label.md)
- [.changeset/list-label-drawn-checkbox.md](.changeset/list-label-drawn-checkbox.md)
- [packages/e2e/tests/unit/trace-store.test.ts](packages/e2e/tests/unit/trace-store.test.ts)
- [packages/web/src/in-page/read-semantics.ts](packages/web/src/in-page/read-semantics.ts)
- [packages/web/tests/conformance/axe-core/LICENSE](packages/web/tests/conformance/axe-core/LICENSE)
- [packages/web/tests/conformance/axe-core/README.md](packages/web/tests/conformance/axe-core/README.md)
- [packages/web/tests/conformance/axe-core/accessible-text.cjs](packages/web/tests/conformance/axe-core/accessible-text.cjs)
- [packages/web/tests/conformance/axe-core/implicit-role.cjs](packages/web/tests/conformance/axe-core/implicit-role.cjs)
- [packages/web/tests/conformance/expected.txt](packages/web/tests/conformance/expected.txt)
- [packages/web/tests/crosscheck/crosscheck.ts](packages/web/tests/crosscheck/crosscheck.ts)
- [packages/web/tests/crosscheck/expectations.ts](packages/web/tests/crosscheck/expectations.ts)
- [packages/web/tests/crosscheck/expected.txt](packages/web/tests/crosscheck/expected.txt)
- [packages/web/tests/crosscheck/fixtures.ts](packages/web/tests/crosscheck/fixtures.ts)
- [packages/web/tests/integration/check-actions.test.ts](packages/web/tests/integration/check-actions.test.ts)
- [packages/web/tests/integration/conformance.test.ts](packages/web/tests/integration/conformance.test.ts)
- [packages/web/tests/integration/crosscheck.test.ts](packages/web/tests/integration/crosscheck.test.ts)
- [packages/web/tests/integration/read-node-checked.test.ts](packages/web/tests/integration/read-node-checked.test.ts)
- [packages/web/tests/integration/read-node-roles.test.ts](packages/web/tests/integration/read-node-roles.test.ts)
- [packages/web/tests/integration/visibility.test.ts](packages/web/tests/integration/visibility.test.ts)
- [packages/web/tests/unit/crosscheck-expectations.test.ts](packages/web/tests/unit/crosscheck-expectations.test.ts)

</details>



The purpose and scope of this subsystem is to maintain strict parity between the `@e2e-dev/web` semantic tree engine and browser-level accessibility oracles (Chrome's CDP accessibility tree, Playwright's `getByRole` resolution, and the axe-core conformance test suites). It provides a differential crosscheck harness and expected divergence management to ensure that semantic node extraction—such as role and name computation, visibility states, and checked statuses—correctly reflects web standards and model expectations.

---

## 1. Crosscheck Architecture & Differential Harness

The crosscheck harness performs differential testing by capturing the engine's semantic node tree of a live page and comparing it side-by-side with Chrome's native accessibility tree via Chrome DevTools Protocol (CDP) and Playwright's high-level `getByRole` queries. 

To ensure deterministic evaluation across readers, the harness opens test contexts with paused clocks and pre-installed initialization scripts for closed shadow roots.

```mermaid
graph TD
    A["Open Check Page" ___ openCheckPage] --> B["Install Clock & Closed Shadow Script" ___ CLOSED_SHADOW_ROOTS_INIT_SCRIPT]
    B --> C["Capture Engine Tree" ___ captureTagged]
    C --> D["Query CDP Oracle (Chrome AXTree)" ___ crossCheck]
    C --> E["Query Playwright getByRole" ___ crossCheck]
    D --> F["Diff & Match Disagreements" ___ diffExpectations]
    E --> F
    F --> G["Compare with expected.txt" ___ readExpectations]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Differential crosscheck execution flow from page initialization to expectation diffing.*

Sources: `packages/web/tests/crosscheck/crosscheck.ts:144-220` [packages/web/tests/crosscheck/crosscheck.ts:144-220](), `packages/web/tests/integration/crosscheck.test.ts:30-45` [packages/web/tests/integration/crosscheck.test.ts:30-45]()

---

## 2. In-Page Semantic Reader & Role/Name Computation

The core extraction logic resides in `readSemanticsFunction`, which is serialized via `toString()` and injected into browser execution frames by Playwright. It operates in distinct modes (`'node'`, `'hidden'`, and `'tree'`) and must remain entirely self-contained without outer module-scope references.

```mermaid
graph TD
    subgraph "Browser Context"
        A["Element Node" ___ readSemanticsFunction] --> B["memoized Role Resolution" ___ explicitRole]
        A --> C["hasOwnName Check" ___ hasOwnName]
        B --> D["Projection Filter" ___ projection]
        C --> D
        D --> E["SemanticNode Result" ___ captureDocument]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: In-page semantic reader processing pipeline for node feature projection.*

### Key Reader Mechanisms
* **Explicit vs. Implicit Roles**: Validates ARIA role tokens against `ARIA_ROLES` and falls back to native HTML semantics if tokens are unrecognized or abstract [packages/web/src/in-page/read-semantics.ts:119-135]().
* **Own Name Calculation**: Evaluates `aria-label`, `aria-labelledby`, and `title` via `hasOwnName` to determine whether sectioning elements act as landmarks [packages/web/src/in-page/read-semantics.ts:137-143]().
* **Memoization**: Uses `memoized` wrapper caches around pure evaluation functions to avoid repeated layout-forcing calls like `innerText` during tree walks [packages/web/src/in-page/read-semantics.ts:108-116]().

Sources: `packages/web/src/in-page/read-semantics.ts:24-116` [packages/web/src/in-page/read-semantics.ts:24-116](), `packages/web/tests/integration/read-node-roles.test.ts:40-80` [packages/web/tests/integration/read-node-roles.test.ts:40-80]()

---

## 3. Fixture Suites & Differential Expectations

The crosscheck suite runs against a broad registry of `FIXTURE_PAGES` designed to isolate tricky semantic groupings (such as shadow section landmarks, inferred table headers, hidden select choices, boolean attribute casing, and shrunk custom checkboxes) [packages/web/tests/crosscheck/fixtures.ts:13-141]().

Disagreements between the engine tree and the oracles are categorized into explicit records. Deliberate, design-driven divergences are documented with explicit justifications rather than treated as test failures:

| Oracle Field | Disagreement Type | Engine Treatment | Oracle Treatment | Justification |
| :--- | :--- | :--- | :--- | :--- |
| `button "Save draft"` | Name resolution | Keeps inert text | Drops inert text (Chrome) / Keeps (Playwright) | Matches Playwright's `getByRole` behavior so name queries find the control [packages/web/tests/crosscheck/expected.txt:13-13]() |
| `group "Shipping"` | Disabled state | Marks fieldset as `true` | Marks controls only (`false`) | Retained so models understand why inner controls are disabled [packages/web/tests/crosscheck/expected.txt:9-9]() |
| `link "Sign out"` | Generated content | Falls back to `title` | Reads glyph / empty | Icon-font private use code points are dropped; title fallback helps model interpretation [packages/web/tests/crosscheck/expected.txt:11-11]() |

Sources: `packages/web/tests/crosscheck/fixtures.ts:1-141` [packages/web/tests/crosscheck/fixtures.ts:1-141](), `packages/web/tests/crosscheck/expected.txt:1-15` [packages/web/tests/crosscheck/expected.txt:1-15]()

---

## 4. Axe-Core Conformance Test Harness

In addition to live-page browser differential checks, `@e2e-dev/web` incorporates standard conformance tests derived from the `axe-core` test suites (such as `accessible-text.cjs` and `implicit-role.cjs`) [packages/web/tests/conformance/axe-core/accessible-text.cjs:1-1]()].

These conformance tests validate:
1. **Accessible Text Computation**: Matching standard accname specifications across nested structures, input types, and label associations.
2. **Implicit Role Assignment**: Ensuring standard HTML tags correctly map to their ARIA role equivalents under diverse container contexts.

Divergences from strict axe-core expectations—such as omitting boxes for non-rendering elements or engine-specific landmark inference rules—are tracked and version-controlled inside `packages/web/tests/conformance/expected.txt` [packages/web/tests/conformance/expected.txt:1-22]().

Sources: `packages/web/tests/conformance/expected.txt:1-23` [packages/web/tests/conformance/expected.txt:1-22](), `packages/web/tests/conformance/axe-core/accessible-text.cjs:1-1` [packages/web/tests/conformance/axe-core/accessible-text.cjs:1-1]()

---

# Page: Mobile Engine (@e2e-dev/mobile)

# Mobile Engine (@e2e-dev/mobile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/boot-newest-shut-down.md](.changeset/boot-newest-shut-down.md)
- [.changeset/dismiss-keyboard-jsdoc.md](.changeset/dismiss-keyboard-jsdoc.md)
- [docs/mobile.mdx](docs/mobile.mdx)
- [docs/reference/mobile.mdx](docs/reference/mobile.mdx)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/src/device.ts](packages/mobile/src/device.ts)
- [packages/mobile/src/options.ts](packages/mobile/src/options.ts)
- [packages/mobile/src/pool.ts](packages/mobile/src/pool.ts)
- [packages/mobile/src/surface.ts](packages/mobile/src/surface.ts)
- [packages/mobile/tests/unit/engine.test.ts](packages/mobile/tests/unit/engine.test.ts)
- [packages/mobile/tests/unit/provider.test.ts](packages/mobile/tests/unit/provider.test.ts)
- [plugins/e2e/skills/e2e/references/setup.md](plugins/e2e/skills/e2e/references/setup.md)
- [skills/e2e/references/setup.md](skills/e2e/references/setup.md)

</details>



## Purpose and Scope

`@e2e-dev/mobile` is the e2e engine responsible for driving iOS simulators, Android emulators, and physical mobile devices [docs/reference/mobile.mdx:8-10](). Built on top of [agent-device](https://github.com/callstack/agent-device), it implements the standard `e2e/engine` contract [packages/mobile/README.md:3-7](). This allows tests written against core APIs—such as `agent`, `screen`, `app`, and `expect`—to execute across mobile targets without modification [docs/reference/mobile.mdx:10-12]().

This is a parent wiki page. For comprehensive technical specifications, configuration options, and deep-dive API usage, please refer to the following child pages:
- **Device Pool, Options and Lifecycle** ([Device Pool, Options and Lifecycle](#5.3.1)) — Detailed breakdown of `mobile()` configuration options, `DevicePool` discovery, worker slot bindings, warm-up phases, surface lifecycle, and error handling.
- **Device Fixture, Nodes and Tools** ([Device Fixture, Nodes and Tools](#5.3.2)) — Comprehensive guide to the `device` fixture APIs, accessibility node projection, `mobileTools`, deep linking, and raw selectors.

---

## Architecture and Big Picture

The mobile engine bridges natural language test instructions and high-level test assertions down to concrete device operations executed through `agent-device`. The runner instantiates the engine via `mobile()`, which orchestrates worker slots, manages device leases or local simulator boots, and projects accessibility trees into unified semantic nodes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[""Test Authoring (Mobile Suite)""`
        NL2[""Device State & Gestures (Tap, Swipe, Fold)""]
    end

    subgraph "Code Entity Space"
        M[""mobile(options) @packages/mobile/src/engine.ts""]
        DP[""DevicePool @packages/mobile/src/pool.ts""]
        S[""AgentDeviceSurface @packages/mobile/src/surface.ts""]
        D[""Device Fixture @packages/mobile/src/device.ts""]
    end

    NL1 --> M
    M --> DP
    DP --> S
    NL2 --> D
    D --> S
```
*Sources: [packages/mobile/src/engine.ts:1-50](), [packages/mobile/src/pool.ts:1-20](), [packages/mobile/src/surface.ts:1-15](), [packages/mobile/src/device.ts:1-15]()*,

---

## 1. Mobile Engine Configuration & Options

The mobile engine is configured via `mobile(options)` inside `e2e.config.ts` [docs/reference/mobile.mdx:14-23](). It accepts `MobileOptions`, which define the target platform (`ios` or `android`), target devices, session naming patterns, snapshot verbosity (`full` or `interactive`), and timing budgets (`settle` and `transition`) [docs/reference/mobile.mdx:77-90]().

```ts
import type { E2EConfig } from 'e2e';
import { mobile } from '@e2e-dev/mobile';

export default {
  targets: [
    { name: 'iphone', engine: mobile({ platform: 'ios' }), app: { bundleId: 'com.apple.Preferences' } },
  ],
} satisfies E2EConfig;
```
*Sources: [docs/reference/mobile.mdx:14-23]*

For deep-dive details on configuration options, validation rules, and error taxonomies, see [Device Pool, Options and Lifecycle](#5.3.1).

Sources: [docs/reference/mobile.mdx:14-90](), [packages/mobile/src/options.ts:1-123]()

---

## 2. Device Pool, Lifecycle, and Warm-up

The mobile engine manages device allocation through `DevicePool` [packages/mobile/src/pool.ts:1-12](). When a test suite runs, the engine resolves devices via:
1. **Explicit Device Names / Lists**: Configured string identifiers, simulator UDIDs, or ADB serial numbers [packages/mobile/src/pool.ts:78-92]().
2. **Booted Device Discovery**: Automatic detection of currently booted simulators or emulators matching the target platform [packages/mobile/src/pool.ts:130-149]().
3. **Hosted Providers**: Integration with `DeviceProvider` instances to lease remote devices [packages/mobile/src/provider.ts:1-47]().

Once devices are selected, worker slots are bound, warm-up hooks execute, and the `AgentDeviceSurface` maintains control for the duration of the test run [packages/mobile/src/surface.ts:1-13]().

```mermaid
graph TD
    Config[""MobileOptions.device @packages/mobile/src/options.ts""] --> Source[""sourceFor() @packages/mobile/src/pool.ts""]
    Source -->|Omitted| Booted[""BootedDevices @packages/mobile/src/pool.ts""]
    Source -->|String/List| Configured[""ConfiguredDevices @packages/mobile/src/pool.ts""]
    Source -->|Provider| Leased[""LeasedDevices @packages/mobile/src/provider.ts""]
    Booted --> Bind[""SlotBinding @packages/mobile/src/bindings.ts""]
    Configured --> Bind
    Leased --> Bind
    Bind --> Surface[""AgentDeviceSurface @packages/mobile/src/surface.ts""]
```
*Sources: [packages/mobile/src/options.ts:53-77](), [packages/mobile/src/pool.ts:78-92](), [packages/mobile/src/bindings.ts:1-30](), [packages/mobile/src/surface.ts:1-13]()*,

For full details on slot binding algorithms, boot handling, surface lifecycles, and error states, see [Device Pool, Options and Lifecycle](#5.3.1).

Sources: [packages/mobile/src/pool.ts:1-149](), [packages/mobile/src/surface.ts:1-50]()

---

## 3. Device Fixture, Nodes and Tools

Tests interact with the mobile environment via the `device` fixture and the standard `screen` query APIs [docs/reference/mobile.mdx:10-12](). The engine projects native accessibility tree elements onto standardized semantic roles (`button`, `textbox`, `switch`, `listitem`) [packages/mobile/README.md:84-90](). 

The `device` fixture offers deterministic hardware and system commands that are recorded as distinct `device.<method>` steps, including:
- Network state toggles (`device.setNetwork()`, `device.setAirplaneMode()`) [packages/mobile/src/device.ts:68-81]()
- App lifecycle and management (`device.installApp()`, `device.openApp()`, `device.openLink()`) [packages/mobile/src/device.ts:115-133]()
- Environmental simulation (`device.setLocation()`, `device.setAppearance()`, `device.setOrientation()`, `device.fold()`) [packages/mobile/src/device.ts:88-108]()

For comprehensive documentation on fixture methods, node projection rules, and `mobileTools` integration, see [Device Fixture, Nodes and Tools](#5.3.2).

Sources: [packages/mobile/README.md:84-120](), [packages/mobile/src/device.ts:50-133]()

---

# Page: Device Pool, Options and Lifecycle

# Device Pool, Options and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/boot-newest-shut-down.md](.changeset/boot-newest-shut-down.md)
- [.changeset/dismiss-keyboard-jsdoc.md](.changeset/dismiss-keyboard-jsdoc.md)
- [.changeset/mobile-prepare-step-times.md](.changeset/mobile-prepare-step-times.md)
- [docs/mobile.mdx](docs/mobile.mdx)
- [docs/reference/mobile.mdx](docs/reference/mobile.mdx)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/src/device.ts](packages/mobile/src/device.ts)
- [packages/mobile/src/errors.ts](packages/mobile/src/errors.ts)
- [packages/mobile/src/options.ts](packages/mobile/src/options.ts)
- [packages/mobile/src/pool.ts](packages/mobile/src/pool.ts)
- [packages/mobile/src/surface.ts](packages/mobile/src/surface.ts)
- [packages/mobile/tests/unit/engine.test.ts](packages/mobile/tests/unit/engine.test.ts)
- [packages/mobile/tests/unit/errors.test.ts](packages/mobile/tests/unit/errors.test.ts)
- [packages/mobile/tests/unit/provider.test.ts](packages/mobile/tests/unit/provider.test.ts)
- [plugins/e2e/skills/e2e/references/setup.md](plugins/e2e/skills/e2e/references/setup.md)
- [skills/e2e/references/setup.md](skills/e2e/references/setup.md)

</details>



The mobile engine (`@e2e-dev/mobile`) bridges the e2e runner to iOS simulators, Android emulators, and physical devices via the `agent-device` client [docs/reference/mobile.mdx:8-10](). This page details the configuration surface provided by `mobile()`, the allocation mechanics of the `DevicePool`, slot bindings across workers, the initialization and execution lifecycle of surfaces, and the error translation pipeline.

---

## 1. `mobile()` Options and Configuration

The `mobile(options)` factory function accepts a `MobileOptions` configuration object [packages/mobile/src/options.ts:53-123](). These options specify platform constraints, device targets, session namespaces, snapshot detail levels, and settling budgets [packages/mobile/src/options.ts:54-123]().

```ts
export interface MobileOptions {
  readonly platform: MobilePlatform;
  readonly device?: string | readonly string[] | DeviceProvider | undefined;
  readonly session?: string | undefined;
  readonly snapshot?: 'full' | 'interactive' | undefined;
  readonly settle?: number | false | undefined;
  readonly transition?: number | undefined;
  readonly videoTouches?: boolean | undefined;
}
```
*Sources: [packages/mobile/src/options.ts:53-123](), [docs/reference/mobile.mdx:77-90]()*

The configuration validator checks option keys at load time. Supplying unknown keys (e.g. `mobile({ app })`) or malformed parameters throws an `INVALID_CONFIG` `EngineError` [packages/mobile/tests/unit/engine.test.ts:107-118]().

```mermaid
graph TD
  UserConfig["UserConfig e2e.config.ts"] -->|Passes| MobileFactory["mobile(options)"]
  MobileFactory -->|Validates| ValidateOpts["Validate MobileOptions schema"]
  ValidateOpts -->|Unknown Key| ThrowInvalidConfig["Throw INVALID_CONFIG EngineError"]
  ValidateOpts -->|Valid| ExportEngine["Export Mobile Engine instance"]

  subCode1["packages/mobile/src/engine.ts"]
  subCode2["packages/mobile/tests/unit/engine.test.ts"]
```
*Sources: [packages/mobile/tests/unit/engine.test.ts:107-118](), [docs/reference/mobile.mdx:95-101]()*

---

## 2. Device Pool and Slot Bindings

When running tests in parallel across multiple worker processes, the engine relies on a `DevicePool` to provision and bind devices to worker slots [packages/mobile/src/surface.ts:3-8]().

### Device Selection Strategy
- **Explicit String/List**: When `device` is a string or array of strings, each entry maps directly to a worker slot [packages/mobile/src/options.ts:58-60]().
- **Omitted Pool**: If `device` is omitted, the engine queries `agent-device` for all booted devices matching the requested `platform` during `prepare` [packages/mobile/src/options.ts:60-66](). If no devices are booted, `agent-device` automatically boots a shut-down device (prioritizing phones/tablets over TVs, newest OS versions, and name order) [packages/mobile/src/options.ts:62-66]().
- **Hosted Devices (`DeviceProvider`)**: A custom `DeviceProvider` leases remote/hosted devices [packages/mobile/src/options.ts:66-75](). The provider's `acquire()` method assigns a `DeviceLease` containing a daemon endpoint URL, auth token, and device identifier per slot [packages/mobile/tests/unit/provider.test.ts:28-40]().

```mermaid
graph TD
  Prepare["Engine prepare() phase"] --> CheckDevice{"device option type?"}
  CheckDevice -->|Omitted| QueryBooted["Query booted platform devices via agent-device"]
  CheckDevice -->|String List| MapSlots["Map worker slots to list indices"]
  CheckDevice -->|DeviceProvider| LeaseCloud["Call DeviceProvider.acquire() per slot"]
  QueryBooted --> BindSlots["Establish SlotBindings"]
  MapSlots --> BindSlots
  LeaseCloud --> BindSlots

  subCode1["packages/mobile/src/pool.ts"]
  subCode2["packages/mobile/src/provider.ts"]
```
*Sources: [packages/mobile/src/options.ts:57-77](), [packages/mobile/tests/unit/provider.test.ts:78-117]()*

---

## 3. Warm-up and Surface Lifecycle

The mobile engine implements the `e2e/engine` contract, managing lifecycle phases from global test suite preparation down to individual test attempt execution.

```mermaid
sequenceDiagram
  participant Runner as E2E Runner
  participant Engine as Mobile Engine
  participant Pool as DevicePool / Provider
  participant Surface as AgentDeviceSurface

  Runner->>Engine: prepare(prepareInfo)
  Engine->>Pool: Acquire leases / detect booted devices
  Pool--returns-->Engine: Slot bindings & daemon connections
  Engine--returns-->Runner: Worker environment variables

  Runner->>Engine: startAttempt(attemptContext)
  Engine->>Surface: Initialize client for worker slot session
  Surface->>Surface: boot device / connect daemon
  Surface->>Surface: session.restart() / open pinned app
  Surface--returns-->Runner: Attempt ready

  Runner->>Surface: observe() / perform() / locate()
  Surface--executes-->AgentDevice: Native command stream

  Runner->>Engine: finish(finishInfo)
  Engine->>Pool: Release device leases / close sessions
```
*Sources: [packages/mobile/src/surface.ts:3-13](), [packages/mobile/tests/unit/provider.test.ts:78-136]()*

### Lifecycle Methods
1. **`prepare()`**: Evaluates environment variables, interacts with `DeviceProvider` or local device discovery, and passes slot bindings to child workers via process environment variables [packages/mobile/tests/unit/provider.test.ts:78-118]().
2. **`startAttempt()`**: Instantiates the `AgentDeviceSurface` for the current worker attempt, boots or wakes the target device, and resets state or restarts the pinned application [packages/mobile/tests/unit/engine.test.ts:52-57]().
3. **`observe()` / `perform()`**: Captures semantic accessibility trees with coordinate maps, executes pointer/keyboard gestures, and handles transition delays (`transition` and `settle` budgets) [packages/mobile/src/options.ts:91-114](), [packages/mobile/src/surface.ts:3-13]().
4. **`finish()`**: Cleans up active sessions and releases provider leases back to the host infrastructure [packages/mobile/tests/unit/provider.test.ts:126-136]().

---

## 4. Error Taxonomy and Translation

Failures originating from `agent-device` or simulator runtimes are intercepted by `translateError` and `staleOr` in `packages/mobile/src/errors.ts` [packages/mobile/src/errors.ts:1-25](). They are mapped onto the standard `e2e/engine` error taxonomy so that agent recovery loops and test reporting correctly categorize faults.

| `agent-device` Failure Condition | Mapped Engine Error Code | Retryable? |
| :--- | :--- | :--- |
| `AbortError` / Cancelled signal | `CANCELLED` | No [packages/mobile/src/errors.ts:7] |
| `SESSION_NOT_FOUND` / missing session | `INVALID_STATE` | No [packages/mobile/src/errors.ts:8] |
| `UNSUPPORTED_OPERATION` / `NOT_IMPLEMENTED` | `UNSUPPORTED_CAPABILITY` | No [packages/mobile/src/errors.ts:9-10] |
| Stale reference (`ref_not_found`, `ref_frame_expired`) | `NODE_STALE` | Yes [packages/mobile/src/errors.ts:11] |
| Target still moving (`target_still_moving`, `dispatched: no`) | `NODE_STALE` | Conditional [packages/mobile/src/errors.ts:12] |
| iOS runner busy / wedged / timeout | `ENGINE_FAILURE` (preserves hint) | No [packages/mobile/src/errors.ts:13-15] |

*Sources: [packages/mobile/src/errors.ts:1-25](), [packages/mobile/tests/unit/errors.test.ts:12-87]()*

```mermaid
graph TD
  RawError["agent-device AppError or Error"] --> CheckClassified{Is already EngineError/TestError?}
  CheckClassified -->|Yes| PassThrough["Return Error untouched"]
  CheckClassified -->|No| CheckCode{Analyze code & details.reason}
  
  CheckCode -->|SESSION_NOT_FOUND| MapState["INVALID_STATE"]
  CheckCode -->|UNSUPPORTED_OPERATION| MapUnsupported["UNSUPPORTED_CAPABILITY"]
  CheckCode -->|ref_frame_expired / stale| MapStale["NODE_STALE (retryable: true)"]
  CheckCode -->|Boot/Runner Timeout| MapEngine["ENGINE_FAILURE (preserve hints)"]

  subCode1["packages/mobile/src/errors.ts"]
  subCode2["packages/mobile/tests/unit/errors.test.ts"]
```
*Sources: [packages/mobile/src/errors.ts:33-124](), [packages/mobile/tests/unit/errors.test.ts:12-124]()*

---

# Page: Device Fixture, Nodes and Tools

# Device Fixture, Nodes and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/bump-deps-2026-11-07.md](.changeset/bump-deps-2026-11-07.md)
- [.changeset/mobile-null-device-provider.md](.changeset/mobile-null-device-provider.md)
- [apps/mobile-benchmark/app.json](apps/mobile-benchmark/app.json)
- [apps/mobile-benchmark/src/Examples/ControlInventory.tsx](apps/mobile-benchmark/src/Examples/ControlInventory.tsx)
- [apps/mobile-benchmark/tests-capture/snapshots.e2e.ts](apps/mobile-benchmark/tests-capture/snapshots.e2e.ts)
- [apps/mobile-benchmark/tests/controls.e2e.ts](apps/mobile-benchmark/tests/controls.e2e.ts)
- [apps/mobile-benchmark/tests/device-fixture.e2e.ts](apps/mobile-benchmark/tests/device-fixture.e2e.ts)
- [apps/mobile-benchmark/tests/flows-lists.e2e.ts](apps/mobile-benchmark/tests/flows-lists.e2e.ts)
- [apps/testbed/tests/fill.e2e.ts](apps/testbed/tests/fill.e2e.ts)
- [packages/e2e/tests/integration/open-session.test.ts](packages/e2e/tests/integration/open-session.test.ts)
- [packages/mobile/src/bindings.ts](packages/mobile/src/bindings.ts)
- [packages/mobile/src/engine.ts](packages/mobile/src/engine.ts)
- [packages/mobile/src/index.ts](packages/mobile/src/index.ts)
- [packages/mobile/src/links.ts](packages/mobile/src/links.ts)
- [packages/mobile/src/nodes.ts](packages/mobile/src/nodes.ts)
- [packages/mobile/src/provider.ts](packages/mobile/src/provider.ts)
- [packages/mobile/src/support.ts](packages/mobile/src/support.ts)
- [packages/mobile/src/tools.ts](packages/mobile/src/tools.ts)
- [packages/mobile/tests/unit/captured-snapshots.test.ts](packages/mobile/tests/unit/captured-snapshots.test.ts)
- [packages/mobile/tests/unit/links.test.ts](packages/mobile/tests/unit/links.test.ts)
- [packages/mobile/tests/unit/nodes.test.ts](packages/mobile/tests/unit/nodes.test.ts)
- [packages/mobile/tests/unit/support.test.ts](packages/mobile/tests/unit/support.test.ts)
- [packages/mobile/tests/unit/tools.test.ts](packages/mobile/tests/unit/tools.test.ts)

</details>



## Purpose and Scope

This document details the internal architecture and implementation of the device fixture, accessibility node projection pipeline, agent-side mobile tools, and deep-link security policies provided by the `@e2e-dev/mobile` package (`packages/mobile/src/engine.ts`). It governs how mobile applications are interacted with via `agent-device`, how raw accessibility trees are converted into standard `SemanticNode` structures, how AI agent tools interact with target devices, and how deep links are validated to enforce security invariants.

Sources: `[packages/mobile/src/engine.ts:1-76]()`, `[packages/mobile/src/nodes.ts:1-40]()`

---

## 1. Device Fixture and Control APIs

The mobile engine injects a `device` fixture into tests via `test.extend<{ device: Device }>()` (`[packages/mobile/src/index.ts:22-26]()`). The `device` fixture exposes control over the hardware and OS environment, including appearance, orientation, clipboard, app lifecycle states, and deep linking.

```
Title: "Device Fixture Method Routing"
graph TD
    subgraph "Test Authoring Space"
        A["device.setAppearance"] --> B["AgentDeviceSurface"]
        C["device.setOrientation"] --> B
        D["device.openLink"] --> B
        E["device.home"] --> B
    end
    subgraph "Code Entity Space"
        B --> F["AgentDeviceSurface.command"]
        F --> G["agent-device Client"]
    end
```
Sources: `[packages/mobile/src/index.ts:22-30]`, `[packages/mobile/src/engine.ts:52-64]`, `[apps/mobile-benchmark/tests/device-fixture.e2e.ts:12-59]`

- **Appearance & Orientation**: `device.setAppearance('dark' | 'light')` and `device.setOrientation('portrait' | 'landscape-left' | ...)` modify device-level presentation traits (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:19-41]()`).
- **Clipboard**: `device.setClipboard(text)` and `device.clipboard()` manage the host/emulator clipboard state (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:47-51]`).
- **App Lifecycle**: `device.home()`, `device.openApp(bundleId)`, `device.closeApp()`, and `device.back()` manage process states and navigation stacks (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:53-105]()`).
- **Unstable Raw Access**: `device.unstable_raw` exposes direct handles to the underlying `agent-device` client, session name, and device identifiers for low-level assertions (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:109-116]()`).

Sources: `[apps/mobile-benchmark/tests/device-fixture.e2e.ts:12-117]()`

---

## 2. Node Projection and Accessibility Tree

The `agent-device` daemon returns a flat list of accessibility snapshot nodes containing tree coordinates (`index`, `parentIndex`, `depth`) and platform-specific element types. The projection module (`packages/mobile/src/nodes.ts`) rebuilds this into a hierarchical `SemanticNode` tree, mapping platform element types to the closed role vocabulary used by `screen.getByRole()` and trace relocation (`[packages/mobile/src/nodes.ts:1-12]()`).

```
Title: "Node Projection Pipeline"
graph TD
    subgraph "Raw Data Space"
        A["RawNode[] from agent-device"] --> B["projectSnapshot"]
    end
    subgraph "Code Entity Space"
        B --> C["ROLE_MAP translation"]
        C --> D["mayTakeText analysis"]
        D --> E["ProjectedSnapshot roots & index"]
    end
```
Sources: `[packages/mobile/src/nodes.ts:1-40]`, `[packages/mobile/src/nodes.ts:43-96]`

### Key Projection Structures and Functions

- **`RawNode`**: A partial accessibility snapshot node type (`[packages/mobile/src/nodes.ts:18-18]()`).
- **`ProjectedNode` & `ProjectedSnapshot`**: Represents fully structured nodes mapped with `id`, platform-agnostic `ref`, semantic `kind`, attributes, and parent links (`[packages/mobile/src/nodes.ts:20-40]()`).
- **`ROLE_MAP`**: Translates platform element types (e.g., `text-field`, `switch`, `cell`) onto standard web-compatible accessibility roles (`textbox`, `switch`, `listitem`) (`[packages/mobile/src/nodes.ts:47-96]()`).
- **`mayTakeText(node)`**: Evaluates whether a node can accept input text, validating input roles and React Native custom-drawn structures (`[packages/mobile/src/nodes.ts:110-117]()`).

Sources: `[packages/mobile/src/nodes.ts:10-117]`, `[packages/mobile/tests/unit/nodes.test.ts:15-66]`

---

## 3. Agent-Side Tools (`mobileTools`)

The `@e2e-dev/mobile/tools` entrypoint exports agent-driven tools (`mobileTools()`) that allow models to execute broader interactions beyond core grammar verbs (`[packages/mobile/src/tools.ts:1-16]()`).

```
Title: "Mobile Tools Dispatch Architecture"
graph TD
    subgraph "Natural Language Space"
        A["Model Tool Call: open_app / swipe / alert"] --> B["mobileTools"]
    end
    subgraph "Code Entity Space"
        B --> C["requireSurface"]
        C --> D["AgentDeviceSurface"]
        D --> E["agent-device interactions & command APIs"]
    end
```
Sources: `[packages/mobile/src/tools.ts:1-80]`, `[packages/mobile/src/tools.ts:88-139]`

### Exported Tool Definitions

- **`open_app`**: Brings an application to the foreground. Supports returning to the app under test or targeting a specific bundle id, package, or display name with optional relaunch semantics (`[packages/mobile/src/tools.ts:88-110]()`).
- **`swipe`**: Executes free-form coordinate-based swiping in logical pixels to trigger row actions or dismiss sheets (`[packages/mobile/src/tools.ts:111-125]()`).
- **`alert`**: Automatically accepts or dismisses system alerts and permission permission prompts (`[packages/mobile/src/tools.ts:126-140]()`).

Each tool is decorated with `ToolAnnotations` specifying mutation states and supported platforms (`[packages/mobile/src/tools.ts:81-84]()`).

Sources: `[packages/mobile/src/tools.ts:62-140]()`

---

## 4. Deep Links and Navigation Security

The `device.openLink()` mechanism relies on URI validation rules defined in `packages/mobile/src/links.ts` (`[packages/mobile/src/links.ts:1-12]()`). It enforces protocol safety constraints to prevent arbitrary local file disclosures and browser-wrapper exploits.

- **`FORBIDDEN_PROTOCOLS`**: Explicitly blocks protocols such as `file:`, `data:`, `javascript:`, `view-source:`, `blob:`, and `filesystem:` (`[packages/mobile/src/links.ts:16-16]()`).
- **`isLink(value)`**: Determines whether a string represents an absolute custom scheme URL rather than a package/bundle name (`[packages/mobile/src/links.ts:27-29]()`).
- **`linkTarget(input)`**: Parses absolute URLs while sanitizing error outputs to prevent echoing sensitive security tokens (e.g., magic links) present in query parameters or user info (`[packages/mobile/src/links.ts:45-57]()`).
- **`assertAppId(app)`**: Validates strings passed to `openApp`, rejecting malformed or forbidden scheme inputs (`[packages/mobile/src/links.ts:67-75]()`).

Sources: `[packages/mobile/src/links.ts:1-84]`, `[packages/mobile/tests/unit/links.test.ts:4-60]`

---

# Page: CLI & Developer Tooling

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

# Page: CLI Commands and Scaffolding

# CLI Commands and Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/skill-doctor-json-flag.md](.changeset/skill-doctor-json-flag.md)
- [docs/reference/cli.mdx](docs/reference/cli.mdx)
- [docs/telemetry.mdx](docs/telemetry.mdx)
- [packages/e2e/src/cli/bin.ts](packages/e2e/src/cli/bin.ts)
- [packages/e2e/src/cli/feedback.ts](packages/e2e/src/cli/feedback.ts)
- [packages/e2e/src/cli/index.ts](packages/e2e/src/cli/index.ts)
- [packages/e2e/src/cli/init.ts](packages/e2e/src/cli/init.ts)
- [packages/e2e/src/cli/init/engines.ts](packages/e2e/src/cli/init/engines.ts)
- [packages/e2e/src/cli/init/scaffold.ts](packages/e2e/src/cli/init/scaffold.ts)
- [packages/e2e/src/cli/run-output.ts](packages/e2e/src/cli/run-output.ts)
- [packages/e2e/src/cli/update-check.ts](packages/e2e/src/cli/update-check.ts)
- [packages/e2e/src/cli/upgrade.ts](packages/e2e/src/cli/upgrade.ts)
- [packages/e2e/src/cli/wordmark.ts](packages/e2e/src/cli/wordmark.ts)
- [packages/e2e/tests/integration/cli-init.test.ts](packages/e2e/tests/integration/cli-init.test.ts)
- [packages/e2e/tests/integration/cli-run.test.ts](packages/e2e/tests/integration/cli-run.test.ts)
- [packages/e2e/tests/unit/cli-init.test.ts](packages/e2e/tests/unit/cli-init.test.ts)
- [packages/e2e/tests/unit/cli-run-output.test.ts](packages/e2e/tests/unit/cli-run-output.test.ts)
- [packages/e2e/tests/unit/cli-upgrade.test.ts](packages/e2e/tests/unit/cli-upgrade.test.ts)
- [packages/e2e/tests/unit/cli.test.ts](packages/e2e/tests/unit/cli.test.ts)
- [packages/e2e/tests/unit/wordmark.test.ts](packages/e2e/tests/unit/wordmark.test.ts)
- [plugins/e2e/skills/e2e/references/running.md](plugins/e2e/skills/e2e/references/running.md)
- [skills/e2e/references/running.md](skills/e2e/references/running.md)

</details>



This page documents the internal architecture, command routing, scaffolding implementation, and developer tooling of the `e2e` CLI subsystem. The CLI acts as the primary user-facing orchestration layer, handling project initialization, command execution (`run`, `list`, `doctor`, `cache`, `upgrade`, `feedback`), model subscriptions, signal management, and terminal UI rendering.

---

## 1. Command Routing and Program Architecture (`createProgram`)

The CLI entry point parses command-line arguments using `commander` [packages/e2e/src/cli/index.ts:10-10] and lazily loads heavy modules only when specific commands are invoked [packages/e2e/src/cli/index.ts:2-6]. For instance, running `e2e run` or `e2e list` avoids loading prompt libraries or schema registries to minimize latency.

Argument parsing utilities validate inputs before passing options to execution layers:
- `parsePositiveInt` and `parseNonNegativeInt` [packages/e2e/src/cli/index.ts:51-64] handle integer bounds for workers, retries, and timeouts.
- `parsePattern` [packages/e2e/src/cli/index.ts:71-80] compiles regular expressions for `--grep` and `--grep-invert`.
- `parseShard` [packages/e2e/src/cli/index.ts:83-91] decodes `index/total` patterns for parallel CI sharding.
- `parseBoundedInt` [packages/e2e/src/cli/index.ts:94-102] enforces range bounds for exploration budgets and timeouts.

### Command-to-Entity Mapping

```mermaid
graph TD
    CLI["CLI Entry Point (bin.ts / index.ts)"] -->|e2e run| RunCmd["run() [packages/e2e/src/run/runner.ts]"]
    CLI -->|e2e list| ListCmd["listSelection() [packages/e2e/src/run/runner.ts]"]
    CLI -->|e2e init| InitCmd["init() [packages/e2e/src/cli/init.ts]"]
    CLI -->|e2e cache| CacheCmd["registerCacheCommand() [packages/e2e/src/cli/cache.ts]"]
    CLI -->|e2e upgrade| UpgradeCmd["upgrade() [packages/e2e/src/cli/upgrade.ts]"]
    CLI -->|e2e feedback| FeedbackCmd["feedback() [packages/e2e/src/cli/feedback.ts]"]
    CLI -->|e2e telemetry| TelemetryCmd["Telemetry [packages/e2e/telemetry/telemetry.ts]"]

    style CLI fill:#none
    style RunCmd fill:#none
    style ListCmd fill:#none
    style InitCmd fill:#none
    style CacheCmd fill:#none
    style UpgradeCmd fill:#none
    style FeedbackCmd fill:#none
    style TelemetryCmd fill:#none
```

Sources: [packages/e2e/src/cli/index.ts:1-50](), [packages/e2e/src/cli/init.ts:1-35]()

---

## 2. Project Initialization and Scaffolding (`e2e init`)

The `init` command performs non-destructive project scaffolding [packages/e2e/src/cli/init.ts:1-112]. It checks existing directory states [packages/e2e/src/cli/init.ts:141-144], handles example downloads (`--example`) [packages/e2e/src/cli/init.ts:146-160], manages interactive prompts via `@clack/prompts` [packages/e2e/src/cli/init.ts:3-3], and writes out configuration templates.

### Scaffolding Data Flow

```mermaid
graph TD
    Start["npx e2e init"] --> CheckDir["isEmptyDirectory() / statSync()"]
    CheckDir --> Wordmark["playWordmark() [packages/e2e/src/cli/wordmark.ts]"]
    Wordmark --> Prompts["Interactive Prompts (engines, gateway, skills, mcp)"]
    Prompts --> ScaffoldGen["createScaffold() [packages/e2e/src/cli/init/scaffold.ts]"]
    ScaffoldGen --> PresetEngine["getEnginePreset() [packages/e2e/src/cli/init/engines.ts]"]
    ScaffoldGen --> PresetGateway["getGatewayPreset() [packages/e2e/src/cli/init/gateways.ts]"]
    PresetEngine --> WriteFiles["Write e2e.config.ts, package.json, tests/"]
    PresetGateway --> WriteFiles
    WriteFiles --> InstallDeps["execCommand() / package-manager.ts"]

    style Start fill:#none
    style CheckDir fill:#none
    style Wordmark fill:#none
    style Prompts fill:#none
    style ScaffoldGen fill:#none
    style PresetEngine fill:#none
    style PresetGateway fill:#none
    style WriteFiles fill:#none
    style InstallDeps fill:#none
```

Sources: [packages/e2e/src/cli/init.ts:112-160](), [packages/e2e/src/cli/init/scaffold.ts:94-124](), [packages/e2e/src/cli/init/engines.ts:30-110]()

---

## 3. Engines and Gateways Configuration

When scaffolding a new configuration, `createScaffold` [packages/e2e/src/cli/init/scaffold.ts:94-124] integrates selected engine presets (`web`, `mobile`) [packages/e2e/src/cli/init/engines.ts:30-110] and model gateways (`vercel`, `openrouter`, `openai-compatible`, etc.). 

- **Web Engine (`@e2e-dev/web`)**: Scaffolds Playwright-based configurations, setting up `browser` fixtures and `APP_URL` defaults [packages/e2e/src/cli/init/engines.ts:30-67].
- **Mobile Engine (`@e2e-dev/mobile`)**: Scaffolds agent-device configurations targeting iOS or Android bundle IDs with worker limits set to 1 [packages/e2e/src/cli/init/engines.ts:69-107].
- **Gateways**: Writes out constructed AI SDK instances from the chosen provider's package rather than hidden defaults, ensuring explicit key bindings and model selectors [packages/e2e/src/cli/init/scaffold.ts:18-27].

Sources: [packages/e2e/src/cli/init/scaffold.ts:1-124](), [packages/e2e/src/cli/init/engines.ts:1-110]()

---

## 4. Wordmark Animation and Terminal Graphics

The CLI features an ANSI wordmark renderer and progressive shading animation (`playWordmark` and `wordmarkBanner`) implemented in `packages/e2e/src/cli/wordmark.ts` [packages/e2e/tests/unit/wordmark.test.ts:1-118]. 

- In interactive terminals wider than 52 columns, `playWordmark` shades the logo progressively from `░` to `█` over approximately half a second [packages/e2e/tests/unit/wordmark.test.ts:80-88].
- In CI environments, non-TTY streams, or when `motion: false` is supplied, it falls back to a static banner without cursor manipulation or clearing sequences [packages/e2e/tests/unit/wordmark.test.ts:68-78].

Sources: [packages/e2e/src/cli/index.ts:48-48](), [packages/e2e/tests/unit/wordmark.test.ts:1-117]()

---

# Page: Authentication & Model Subscriptions

# Authentication & Model Subscriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/environment.mdx](docs/reference/environment.mdx)
- [docs/reference/security.mdx](docs/reference/security.mdx)
- [docs/subscriptions.mdx](docs/subscriptions.mdx)
- [packages/e2e/src/oauth/cli.ts](packages/e2e/src/oauth/cli.ts)
- [packages/e2e/src/oauth/device-code.ts](packages/e2e/src/oauth/device-code.ts)
- [packages/e2e/src/oauth/fetch.ts](packages/e2e/src/oauth/fetch.ts)
- [packages/e2e/src/oauth/models.ts](packages/e2e/src/oauth/models.ts)
- [packages/e2e/src/oauth/opencode-console.ts](packages/e2e/src/oauth/opencode-console.ts)
- [packages/e2e/src/oauth/providers.ts](packages/e2e/src/oauth/providers.ts)
- [packages/e2e/src/oauth/providers/github-copilot.ts](packages/e2e/src/oauth/providers/github-copilot.ts)
- [packages/e2e/src/oauth/providers/openai.ts](packages/e2e/src/oauth/providers/openai.ts)
- [packages/e2e/src/oauth/providers/opencode-console.ts](packages/e2e/src/oauth/providers/opencode-console.ts)
- [packages/e2e/src/oauth/token-endpoint.ts](packages/e2e/src/oauth/token-endpoint.ts)
- [packages/e2e/src/oauth/types.ts](packages/e2e/src/oauth/types.ts)
- [packages/e2e/tests/unit/oauth/cli.test.ts](packages/e2e/tests/unit/oauth/cli.test.ts)
- [packages/e2e/tests/unit/oauth/copilot.test.ts](packages/e2e/tests/unit/oauth/copilot.test.ts)
- [packages/e2e/tests/unit/oauth/device-code.test.ts](packages/e2e/tests/unit/oauth/device-code.test.ts)
- [packages/e2e/tests/unit/oauth/fetch.test.ts](packages/e2e/tests/unit/oauth/fetch.test.ts)
- [packages/e2e/tests/unit/oauth/login-required.test.ts](packages/e2e/tests/unit/oauth/login-required.test.ts)
- [packages/e2e/tests/unit/oauth/openai.test.ts](packages/e2e/tests/unit/oauth/openai.test.ts)
- [packages/e2e/tests/unit/oauth/opencode-console.test.ts](packages/e2e/tests/unit/oauth/opencode-console.test.ts)
- [packages/e2e/tests/unit/oauth/token-endpoint.test.ts](packages/e2e/tests/unit/oauth/token-endpoint.test.ts)
- [packages/e2e/tests/unit/oauth/xai.test.ts](packages/e2e/tests/unit/oauth/xai.test.ts)
- [scripts/oxlint-plugin/index.ts](scripts/oxlint-plugin/index.ts)

</details>



This page documents the internal architecture and implementation of subscription-based model authentication within the `e2e` framework. It covers the OAuth provider subsystem (ChatGPT/Codex, GitHub Copilot, OpenCode Console, and SuperGrok), RFC 8628 device code and PKCE flows, credential persistence, token exchange/refresh middleware, and the `e2e models` command-line tooling.

Sources: `docs/subscriptions.mdx` [docs/subscriptions.mdx:1-215](), `packages/e2e/src/oauth/cli.ts` [packages/e2e/src/oauth/cli.ts:1-154]()

---

## 1. Subsystem Architecture & OAuth Providers

The authentication subsystem abstracts various AI platform subscription mechanisms into a unified `OAuthProvider` interface. Each provider manages its specific authorization flow, token refresh strategies, request headers, and model listing endpoints.

### Provider Contracts and Interfaces
The core types are defined in `packages/e2e/src/oauth/types.ts` and instantiated across provider modules under `packages/e2e/src/oauth/providers/`.

| Provider ID | Module | Protocol / Client | Default Auth Method |
| --- | --- | --- | --- |
| `openai` | `packages/e2e/src/oauth/providers/openai.ts` | Codex Responses API (`app_EMoamEEZ73f0CkXaXp7hrann`) [packages/e2e/src/oauth/providers/openai.ts:20-23]() | PKCE Local Callback (Port 1455) / Device Flow [packages/e2e/src/oauth/providers/openai.ts:1-8]() |
| `github-copilot` | `packages/e2e/src/oauth/providers/github-copilot.ts` | Copilot Chat / OpenAI-Compatible | GitHub CLI Token (`gh auth token`) or Device Flow [packages/e2e/src/oauth/providers/github-copilot.ts:1-6]() |
| `opencode-console` | `packages/e2e/src/oauth/providers/opencode-console.ts` | OpenCode Zen & Go Dynamic Routing | Device Code Flow (`supports_org_scope`) [packages/e2e/tests/unit/oauth/opencode-console.test.ts:86-111]() |
| `spacexai` | `packages/e2e/src/oauth/providers/xai.ts` | SuperGrok / X AI | OAuth / Device Flow |

### Natural Language Space to Code Entity Space: OAuth Routing

The following diagram maps user-facing subscription commands and model factories to their underlying provider implementations and execution functions in the codebase.

```mermaid
graph TD
    sub5["User Commands & Config"]
    sub5 -->| "npx e2e login openai" | fn1["runLogin() packages/e2e/src/oauth/cli.ts"]
    sub5 -->| "chatgpt('gpt-6-luna')" | fn2["createCodexProvider() packages/e2e/src/oauth/providers/openai.ts"]
    sub5 -->| "npx e2e login github-copilot" | fn3["runLogin() packages/e2e/src/oauth/cli.ts"]
    sub5 -->| "copilot('claude-sonnet-5')" | fn4["createCopilotProvider() packages/e2e/src/oauth/providers/github-copilot.ts"]
    sub5 -->| "npx e2e login opencode-console" | fn5["runLogin() packages/e2e/src/oauth/cli.ts"]
    sub5 -->| "opencodeConsole('deepseek')" | fn6["createOpencodeConsoleProvider() packages/e2e/src/oauth/providers/opencode-console.ts"]

    fn1 --> prov1["OAuthProvider<CodexCredentials>"]
    fn2 --> prov1
    fn3 --> prov2["OAuthProvider<CopilotCredentials>"]
    fn4 --> prov2
    fn5 --> prov3["OAuthProvider<OpencodeCredentials>"]
    fn6 --> prov3
```

Sources: `packages/e2e/src/oauth/cli.ts` [packages/e2e/src/oauth/cli.ts:1-154](), `packages/e2e/src/oauth/providers/openai.ts` [packages/e2e/src/oauth/providers/openai.ts:1-92](), `packages/e2e/src/oauth/providers/github-copilot.ts` [packages/e2e/src/oauth/providers/github-copilot.ts:70-110](), `packages/e2e/src/oauth/opencode-console.ts` [packages/e2e/src/oauth/opencode-console.ts:32-73]()

---

## 2. Authorization Flows: PKCE and Device Code

Depending on whether a browser is available, the CLI initiates either a local callback server via PKCE or an RFC 8628 Device Code Flow.

### PKCE Browser Login (`openai`)
The ChatGPT/Codex provider (`packages/e2e/src/oauth/providers/openai.ts`) uses the Codex CLI's public OAuth client (`app_EMoamEEZ73f0CkXaXp7hrann`) [packages/e2e/src/oauth/providers/openai.ts:20-21]().
1. Generates PKCE parameters (`code_challenge_method: 'S256'`) and a random state [packages/e2e/tests/unit/oauth/openai.test.ts:37-63]().
2. Starts a local callback server on port `1455` (falling back to manual code paste if occupied) [packages/e2e/src/oauth/providers/openai.ts:24]().
3. Exchanges the authorization `code` for access, refresh tokens, and decodes JWT payloads to extract `chatgpt_account_id` and compute residency constraints (`chatgpt_compute_residency`) [packages/e2e/src/oauth/providers/openai.ts:95-131]().

### RFC 8628 Device Code Flow
Used by GitHub Copilot, OpenCode Console, and SuperGrok when headless or when `--device` is passed [docs/subscriptions.mdx:211-215]().

```mermaid
sequenceDiagram
    participant CLI as "e2e login"
    participant Prov as "DeviceFlowProvider"
    participant Auth as "AuthServer (OAuth/Device)"
    
    CLI->>Prov: login(callbacks, options)
    Prov->>Auth: POST /login/device/code (client_id, scope)
    Auth-->>Prov: {device_code, user_code, verification_uri, interval}
    Prov->>CLI: callbacks.onAuth({url, userCode})
    Note over CLI,Auth: User enters user_code at verification_uri
    loop Polling until granted or expired
        Prov->>Auth: POST /login/oauth/access_token (device_code)
        Auth-->>Prov: {error: "authorization_pending"} or {access_token, refresh_token}
        Prov->>Prov: sleep(interval * 1000)
    end
    Prov-->>CLI: OAuthCredentials
```

Sources: `packages/e2e/src/oauth/device-code.ts` [packages/e2e/tests/unit/oauth/device-code.test.ts:1-125](), `packages/e2e/src/oauth/providers/openai.ts` [packages/e2e/src/oauth/providers/openai.ts:60-76](), `packages/e2e/src/oauth/providers/github-copilot.ts` [packages/e2e/src/oauth/providers/github-copilot.ts:76-89]()

---

## 3. Token Management & Fetch Middleware (`createOAuthFetch`)

The runner wraps upstream fetch operations using `createOAuthFetch` (`packages/e2e/src/oauth/fetch.ts`), which transparently injects Bearer tokens, monitors token expiration, and serializes token refreshes across concurrent model workers.

### Natural Language Space to Code Entity Space: Token Refresh Pipeline

```mermaid
graph TD
    sub1["Model Request"] -->| "fetch(url, init)" | fnFetch["createOAuthFetch() packages/e2e/src/oauth/fetch.ts"]
    fnFetch -->| "Check expiration & store" | store["CredentialStore (File/Env/Memory) packages/e2e/src/oauth/store.ts"]
    store -->| "Token Expired / Stale" | fnRefresh["provider.refresh(credentials)" ]
    fnRefresh -->| "API Request /oauth/token" | authServer["OAuth Token Endpoint"]
    authServer -->| "New Access & Refresh Tokens" | fnRefresh
    fnRefresh -->| "Persist New Credentials" | store
    fnFetch -->| "Inject Authorization: Bearer <token>" | upstream["Upstream Provider API (ChatGPT/Copilot/Console)"]
```

### Key Functions and Error States
- **Token Refresh Synchronization**: When multiple worker threads concurrently hit an expiring token, `createOAuthFetch` uses a locking promise pool so that exactly one refresh request executes, preventing rotation race conditions (`LOGIN_REQUIRED` errors) [packages/e2e/tests/unit/oauth/fetch.test.ts:104-114]().
- **Credential Stores**: Backed by file storage (`~/.config/e2e/oauth.json`), environment variable overrides (`E2E_OAUTH_CREDENTIALS`), or in-memory fixtures [docs/reference/environment.mdx:31-46]().
- **Error Taxonomy**: Unauthenticated calls yield a `NOT_LOGGED_IN` OAuth error with CLI instructions [packages/e2e/tests/unit/oauth/fetch.test.ts:99-102](); expired or rejected refresh tokens yield `LOGIN_REQUIRED` [packages/e2e/tests/unit/oauth/copilot.test.ts:49-51]().

Sources: `packages/e2e/src/oauth/fetch.ts` [packages/e2e/tests/unit/oauth/fetch.test.ts:38-127](), `docs/reference/environment.mdx` [docs/reference/environment.mdx:31-52]()

---

## 4. CLI Commands and Diagnostic Tooling (`e2e models`)

CLI subscription commands are driven by `packages/e2e/src/oauth/cli.ts`, which integrates Commander parsing with interactive prompts (`@clack/prompts`) and formatted output rendering.

### CLI Operations

| Command | Entry Function | Description |
| --- | --- | --- |
| `e2e login [provider]` | `runLogin()` [packages/e2e/src/oauth/cli.ts:37-55]() | Prompts for or validates subscription provider sign-in, saving tokens securely. |
| `e2e logout [provider]` | `runLogout()` [packages/e2e/src/oauth/cli.ts:58-74]() | Removes stored credentials for specific or all providers. |
| `e2e models [provider]` | `runModels()` [packages/e2e/src/oauth/cli.ts:84-107]() | Queries the provider's capabilities/model catalog using stored logins or API keys (`OPENCODE_API_KEY`) [docs/subscriptions.mdx:174-210](). |

### Model Listing Logic (`runModels`)
The `runModels` function iterates over stored provider logins or active API environment keys, executes `provider.models(fetch)`, and outputs formatted table rows detailing model identifiers, vendor names, and access details (such as Copilot's `not enabled` or `no chat or responses` warnings) [packages/e2e/src/oauth/cli.ts:84-127](), [docs/subscriptions.mdx:198-205]().

Sources: `packages/e2e/src/oauth/cli.ts` [packages/e2e/src/oauth/cli.ts:28-127](), `docs/subscriptions.mdx` [docs/subscriptions.mdx:172-210]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mcp-registry.yml](.github/workflows/mcp-registry.yml)
- [docs/mcp-server.mdx](docs/mcp-server.mdx)
- [docs/reference/mcp.mdx](docs/reference/mcp.mdx)
- [packages/e2e/server.json](packages/e2e/server.json)
- [packages/e2e/src/mcp/catalog.ts](packages/e2e/src/mcp/catalog.ts)
- [packages/e2e/src/mcp/server.ts](packages/e2e/src/mcp/server.ts)
- [packages/e2e/src/mcp/session.ts](packages/e2e/src/mcp/session.ts)
- [packages/e2e/src/mcp/tools.ts](packages/e2e/src/mcp/tools.ts)
- [packages/e2e/tests/integration/mcp-server.test.ts](packages/e2e/tests/integration/mcp-server.test.ts)
- [packages/e2e/tests/integration/mcp-session-host.test.ts](packages/e2e/tests/integration/mcp-session-host.test.ts)
- [packages/e2e/tests/unit/mcp-session.test.ts](packages/e2e/tests/unit/mcp-session.test.ts)
- [packages/e2e/tests/unit/mcp-tools.test.ts](packages/e2e/tests/unit/mcp-tools.test.ts)
- [plugins/e2e/.claude-plugin/plugin.json](plugins/e2e/.claude-plugin/plugin.json)
- [plugins/e2e/.codex-plugin/plugin.json](plugins/e2e/.codex-plugin/plugin.json)
- [plugins/e2e/skills/e2e/references/mcp.md](plugins/e2e/skills/e2e/references/mcp.md)
- [skills/e2e/references/mcp.md](skills/e2e/references/mcp.md)

</details>



## Purpose and Scope

The `e2e mcp` subsystem implements a Model Context Protocol (MCP) server that exposes a project's live application (web, iOS, or Android) to coding agents (such as Claude Code, Cursor, or Codex) over standard input/output (`stdio`) [docs/reference/mcp.mdx:8-10](), [docs/mcp-server.mdx:8-10](). It allows an agent to inspect screens, invoke locators, execute test lines, capture masked screenshots, and execute suite tests live while writing test suites [docs/reference/mcp.mdx:8-10](), [docs/mcp-server.mdx:8-9](). 

This page details the server architecture, session host internals, tool catalog composition, protocol wrappers, and data flow from natural language tool requests down to core execution engines.

Sources: [docs/reference/mcp.mdx:8-10](), [docs/mcp-server.mdx:8-10]()

---

## 1. Server Architecture and Transport Layer

The entry point for the MCP server is defined in `packages/e2e/src/mcp/server.ts` via the `serveMcp` function [packages/e2e/src/mcp/server.ts:63-67](). It initializes an instance of `@modelcontextprotocol/server`'s `McpServer` with server capabilities (`logging`, `tools`, `resources`) and static protocol instructions [packages/e2e/src/mcp/server.ts:64-67]().

### Key Components

- **`ServeOptions`**: Configures the working directory (`cwd`), default configuration path (`configPath`), target name (`target`), headed execution flags (`headed`), maximum parallel sessions (`maxSessions`), and standard streams (`stdin`, `stdout`) [packages/e2e/src/mcp/server.ts:30-53]().
- **Stdio Transport**: Uses `StdioServerTransport` to bind the protocol server to the provided input and output streams without leaking user stdout prints (such as configuration evaluation logs) into the control channel [packages/e2e/src/mcp/server.ts:42-44](), [packages/e2e/src/mcp/server.ts:109]().
- **Logging Spine**: Proxies logging messages back to the client using `server.sendLoggingMessage` while mirroring diagnostics to standard error [packages/e2e/src/mcp/server.ts:69-72]().
- **Resources**: Registers navigation and test writing guides via `registerGuide(server)` using `ResourceTemplate` [packages/e2e/src/mcp/server.ts:107]() (referencing guide topics from `packages/e2e/src/cli/skill.ts`) [packages/e2e/src/mcp/server.ts:14]().

```mermaid
graph TD
  Client["MCP Client (Cursor / Claude Code)"] -->|"stdio transport"| StdioTx["StdioServerTransport"]
  StdioTx --> ServeMcp["serveMcp() in server.ts"]
  ServeMcp --> SessionHost["SessionHost (session.ts)"]
  ServeMcp --> TestRuns["TestRuns (run-tests.ts)"]
  ServeMcp --> Guide["Guide Resources (skill.ts)"]
  SessionHost --> TargetApp["Live App & Engine SPI"]
  
  subCodeSpace["Code Entity Space"]
  SessionHost -->|creates| CreateCat["createSessionCatalog()"]
  CreateCat --> Grammar["grammarTools()"]
```
*Figure 1: High-level architecture mapping MCP server transport to the `SessionHost` and engine execution boundaries.*

Sources: [packages/e2e/src/mcp/server.ts:11-114]()

---

## 2. Session Host and Session Lifecycles

The `SessionHost` class (`packages/e2e/src/mcp/session.ts`) manages active interactive testing sessions [packages/e2e/src/mcp/session.ts:123-124](). It guarantees isolation between parallel testing contexts, ensuring that multiple coding sub-agents can drive separate browsers or device simulators concurrently [packages/e2e/src/mcp/session.ts:9-11]().

### Session Host Configuration and Rules

- **Max Sessions**: Bounded between `1` and `16` sessions (default `4`, restricted to `1` on Bun runtimes) [docs/reference/mcp.mdx:71-74](), [packages/e2e/src/mcp/session.ts:117]().
- **Idle Timeout (`SESSION_IDLE_MS`)**: Sessions inactive for over 30 minutes are automatically torn down to prevent orphaned browser or emulator processes [packages/e2e/src/mcp/session.ts:46-47]().
- **TTL (`SESSION_TTL_MS`)**: Enforces a strict hard limit of 4 hours on any single interactive session [packages/e2e/src/mcp/session.ts:44-45]().
- **Config Sources**: Supports full project configuration files (`e2e.config.ts`) or ad-hoc engine bootstrapping via `{engine, app}` payloads in directories lacking configuration files [packages/e2e/src/mcp/session.ts:90-95]().

### Core Public Methods on `SessionHost`

| Method | Role & Behavior |
| :--- | :--- |
| `open_session` | Resolves target configs, boots the underlying engine via `openStandaloneAttempt`, spins up target application processes, and initializes a `ScreenPresenter` and `SessionCatalog` [packages/e2e/src/mcp/session.ts:71-100](). |
| `tools` | Renders the session-specific tool catalog or retrieves detailed schema metadata for a single tool [docs/reference/mcp.mdx:125-137](). |
| `call` | Validates arguments against schema definitions, executes the requested tool within the active interactive step context, and wraps results [docs/reference/mcp.mdx:138-162](). |
| `close_session` | Finalizes any active video recordings, ends test attempts, disposes engines, and releases shared app processes [packages/e2e/src/mcp/session.ts:163-168](). |

Sources: [docs/reference/mcp.mdx:71-176](), [packages/e2e/src/mcp/session.ts:44-124]()

---

## 3. Tool Catalog and Bridge Layer

The tool catalog bridges the AI SDK tool definitions (used by the internal agent runtime) with the flat MCP `call` tool interface [packages/e2e/src/mcp/catalog.ts:1-15](), [packages/e2e/src/mcp/tools.ts:1-10]().

### Catalog Composition (`createSessionCatalog`)

`createSessionCatalog` compiles a `SessionCatalog` object containing [packages/e2e/src/mcp/catalog.ts:44-55](), [packages/e2e/src/mcp/catalog.ts:86-126]():
1. **`observe`**: A full-screen semantic tree observer returning nodes in the format `#id role "name" ...` [plugins/e2e/skills/e2e/references/mcp.md:95]().
2. **Grammar Verbs**: Action primitives (`tap_at`, `hover_at`, `drag_at`, `type_at`, `press_at`, `select_at`, etc.) derived from `grammarTools` and filtered by target capabilities [packages/e2e/src/mcp/catalog.ts:24-25](), [packages/e2e/src/mcp/catalog.ts:100-104](). Each grammar action returns its corresponding executable test line [docs/mcp-server.mdx:101-107]().
3. **`locate`**: Evaluates semantic locator expressions against the live screen without executing side effects [packages/e2e/src/mcp/catalog.ts:109]().
4. **`run_code`**: Executes test statements (such as assertions or fill steps) on session fixtures, updating draft test bodies on success [docs/mcp-server.mdx:128-140](), [packages/e2e/src/mcp/catalog.ts:110]().
5. **`test_lines`**: Returns accumulated test lines generated by session actions in chronological order [packages/e2e/src/mcp/catalog.ts:111]().
6. **Recording Tools**: `start_recording` and `stop_recording` when video capture is active [packages/e2e/src/mcp/catalog.ts:105]().
7. **Project Tools**: Custom agent tools defined in `agents.<name>.tools` within `e2e.config.ts`, subject to name conflict validation (built-ins take precedence) [packages/e2e/src/mcp/catalog.ts:11-14](), [packages/e2e/src/mcp/catalog.ts:117-124]().

### Validation and Schema Pipeline (`invokeTool`)

When an agent invokes `call`, `invokeTool` in `packages/e2e/src/mcp/tools.ts` performs the following steps:
- Checks the abort signal to ensure cancellation requests are respected during queuing or asynchronous schema parsing [packages/e2e/tests/unit/mcp-tools.test.ts:53-69]().
- Validates parameters against the tool's Zod or Standard Schema definitions [packages/e2e/src/mcp/tools.ts:11-16](), throwing `INVALID_ARGUMENT` if validation fails [packages/e2e/tests/unit/mcp-tools.test.ts:75-90]().
- Redacts sensitive secrets from output strings using `redactResult` while keeping non-text content (such as screenshots) intact [packages/e2e/src/mcp/tools.ts:85-91]().

Sources: [packages/e2e/src/mcp/catalog.ts:1-126](), [packages/e2e/src/mcp/tools.ts:1-143](), [packages/e2e/tests/unit/mcp-tools.test.ts:1-141]()

---

## 4. Execution Data Flows

The following diagrams bridge the natural language operations requested by coding agents with the internal code entities executing them within `packages/e2e/src/mcp/`.

### Natural Language Tool Dispatch Flow

```mermaid
graph TD
  NLRequest["Natural Language Request: Call tool 'tap' on node 'n42'"] --> McpServer["serveMcp() (server.ts)"]
  McpServer --> Invocation["invokeTool() (tools.ts)"]
  
  subgraph CodeValidation ["Schema & Validation Space"]
    Invocation --> SchemaCheck["toolJsonSchema() / Standard Schema Validation"]
    SchemaCheck -->|"Invalid"| Err["errorResult('INVALID_ARGUMENT')"]
    SchemaCheck -->|"Valid"| Exec["Tool Execute Function"]
  end
  
  subgraph EngineSpace ["Session Execution Space"]
    Exec --> Host["SessionHost (session.ts)"]
    Host --> Attempt["StandaloneAttempt (standalone.ts)"]
    Attempt --> Engine["Engine SPI observe/perform/locate"]
  end
  
  Engine --> Result["McpToolResult (text / image / isError)"]
  Result --> McpServer
```
*Figure 2: Data flow from MCP tool invocation down to engine execution and result formatting.*

Sources: [packages/e2e/src/mcp/server.ts:63-107](), [packages/e2e/src/mcp/tools.ts:46-55](), [packages/e2e/src/mcp/session.ts:123-180]()

### Test Line Generation and Verification Flow

```mermaid
graph TD
  AgentAction["Agent executes action via call()"] --> Verbs["grammarTools() (primitives.ts)"]
  Verbs --> StepCtx["InteractiveStep Context (interactive-step.ts)"]
  StepCtx --> TestLines["SessionTestLines (test-lines.ts)"]
  
  subgraph VerificationLoop ["Drafting & Verification"]
  TestLines --> DraftBody["Generated Draft Test Line (await screen.getByRole(...))"]
  DraftBody --> RunCode["run_code tool execution"]
  RunCode --> SettleWin["Settle Window & Assertion Checks"]
  end
  
  SettleWin -->|"Pass"| Appended["Appended to Test Body"]
  SettleWin -->|"Fail"| ErrorReport["errorResult(TestError)"]
```
*Figure 3: Internal pipeline for generating test lines from live interactive steps and verifying them via `run_code`.*

Sources: [packages/e2e/src/mcp/catalog.ts:86-113](), [packages/e2e/src/mcp/test.ts:1-40](), [docs/mcp-server.mdx:100-140]()

---

# Page: Telemetry

# Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/e2e/src/cli/telemetry.ts](packages/e2e/src/cli/telemetry.ts)
- [packages/e2e/src/telemetry/environment.ts](packages/e2e/src/telemetry/environment.ts)
- [packages/e2e/src/telemetry/events.ts](packages/e2e/src/telemetry/events.ts)
- [packages/e2e/src/telemetry/posthog.ts](packages/e2e/src/telemetry/posthog.ts)
- [packages/e2e/src/telemetry/project.ts](packages/e2e/src/telemetry/project.ts)
- [packages/e2e/src/telemetry/store.ts](packages/e2e/src/telemetry/store.ts)
- [packages/e2e/src/telemetry/telemetry.ts](packages/e2e/src/telemetry/telemetry.ts)
- [packages/e2e/tests/unit/telemetry-events.test.ts](packages/e2e/tests/unit/telemetry-events.test.ts)
- [packages/e2e/tests/unit/telemetry-project.test.ts](packages/e2e/tests/unit/telemetry-project.test.ts)
- [packages/e2e/tests/unit/telemetry-store.test.ts](packages/e2e/tests/unit/telemetry-store.test.ts)
- [packages/e2e/tests/unit/telemetry.test.ts](packages/e2e/tests/unit/telemetry.test.ts)

</details>



## Purpose and Scope

The telemetry subsystem provides anonymous usage tracking for the `e2e` CLI and runner framework. Its primary objective is to capture aggregate metrics—such as command durations, feature adoption counts, OS distributions, and runner outcomes—while strictly avoiding the collection of Personally Identifiable Information (PII), test names, application data, credentials, or file paths. Telemetry is designed with a fail-closed philosophy: any unresolvable permission or configuration issue disables tracking entirely rather than risking invalid or untrusted data transmission. Events are batched and dispatched asynchronously to PostHog with strict execution time budgets to ensure that diagnostics never impede developer workflow.

Sources: `packages/e2e/src/telemetry/telemetry.ts:1-27`(), `packages/e2e/src/telemetry/events.ts:1-13`()

---

## Telemetry Architecture & Data Flow

The telemetry lifecycle spans a single CLI command invocation. The `Telemetry` orchestrator coordinates environment collection, anonymous machine and project identification, local store validation, and batched network transmission via PostHog.

```mermaid
graph TD
    CLI["CLI Command Execution"] -->|"instantiates"| TelemetryInst["Telemetry (packages/e2e/src/telemetry/telemetry.ts)"]
    TelemetryInst -->|"checks opt-out"| Store["TelemetryStore (packages/e2e/src/telemetry/store.ts)"]
    TelemetryInst -->|"gathers environment"| Env["collectEnvironment (packages/e2e/src/telemetry/environment.ts)"]
    TelemetryInst -->|"computes project id"| Proj["anonymousProjectId (packages/e2e/src/telemetry/project.ts)"]
    CLI -->|"pushes events"| Events["Events Builders (packages/e2e/src/telemetry/events.ts)"]
    Events -->|"queues"| TelemetryInst
    TelemetryInst -->|"flushes batch"| Transport["postBatch (packages/e2e/src/telemetry/posthog.ts)"]
    Transport -->|"HTTP POST"| PostHog["PostHog EU Cloud (https://eu.i.posthog.com)"]

    subschk["Opt-out & Failure Safety"]
    Store -.->|"fail-closed"| subschk
```
*Figure 1: Telemetry pipeline mapping runtime execution phases to core classes and functions.*

Sources: `packages/e2e/src/telemetry/telemetry.ts:81-140`(), `packages/e2e/src/telemetry/posthog.ts:36-48`(), `packages/e2e/src/telemetry/store.ts:116-133`()

---

## Events Taxonomy & Construction

Events are built exclusively from facts the framework already holds. Event builders strip out arbitrary strings, stack traces, and URLs, ensuring payload properties are limited to counts, durations, version identifiers, or tokens selected from closed lists.

### Key Event Types
- `EVENT_CLI_SESSION` (`e2e_cli_session`): Emitted once per CLI invocation, capturing the command name, flags, exit code, and duration [packages/e2e/src/telemetry/events.ts:35](), [packages/e2e/src/telemetry/events.ts:132-147]().
- `EVENT_RUN_COMPLETED` (`e2e_run_completed`): Emitted at the conclusion of `e2e run`, summarizing test suites, step distributions, retry metrics, and failure kinds.
- `EVENT_INIT_COMPLETED` (`e2e_init_completed`): Emitted after `e2e init`, recording scafold outcomes and configuration options without logging custom project paths [packages/e2e/src/telemetry/events.ts:38](), [packages/e2e/src/telemetry/events.ts:149-157]().
- `EVENT_UPGRADE_COMPLETED` (`e2e_upgrade_completed`): Captures upgrade paths, version migrations, and package manager contexts [packages/e2e/src/telemetry/events.ts:40]().
- `EVENT_MCP_SESSION` (`e2e_mcp_session`): Summarizes lifecycle usage of the Model Context Protocol server [packages/e2e/src/telemetry/events.ts:42]().

```mermaid
graph TD
    RunCmd["e2e run / CLI Command"] -->|"collects metrics"| EventBuilder["cliSessionEvent / runCompletedEvent"]
    EventBuilder -->|"folds vocabulary & tokens"| TelemetryEvent["TelemetryEvent Object"]
    TelemetryEvent -->|"strips PII, file paths, URLs"| SanitizedPayload["Sanitized Properties Record"]
```
*Figure 2: Event construction pipeline illustrating PII stripping and token normalization.*

Sources: `packages/e2e/src/telemetry/events.ts:1-53`(), `packages/e2e/src/telemetry/events.ts:132-157`()

---

## Store & Identity Management

User-level telemetry preferences reside in a local JSON configuration store located at `~/.config/e2e/telemetry.json` (respecting `$XDG_CONFIG_HOME` on Unix systems and `%APPDATA%\e2e` on Windows). 

```mermaid
graph TD
    OpenStore["TelemetryStore.open(directory)"] -->|"reads telemetry.json"| ReadPref["readPreferences(filePath)"]
    ReadPref -->|"has anonymousId & salt?"| Check{Valid?}
    Check -- Yes --> LoadStore["Return TelemetryStore (fresh: false)"]
    Check -- No --> GenNew["Generate randomHex IDs & Timestamp"]
    GenNew --> WriteAtomic["writeFileAtomicSync()"]
    WriteAtomic -->|"success"| FreshStore["Return TelemetryStore (fresh: true)"]
    WriteAtomic -->|"write failure / unwritable"| ReturnUndefined["Return undefined (Opt-out)"]
```
*Figure 3: Fail-closed initialization and identity resolution flow inside `TelemetryStore`.*

### `TelemetryStore` Class Mechanics
- **Fail-Closed Semantics**: If the preferences directory cannot be created or written to, `TelemetryStore.open()` returns `undefined`, which the `Telemetry` subsystem treats as an implicit opt-out rather than risking un-attributed event tracking [packages/e2e/src/telemetry/store.ts:116-133]().
- **Anonymous Machine ID**: A 16-byte random hex string (`anonymousId`) serves as the permanent persistent identifier for the machine without correlating to hostnames or usernames [packages/e2e/src/telemetry/store.ts:90-92](), [packages/e2e/src/telemetry/store.ts:140-143]().
- **Notice Tracking**: The store tracks notice display states per version (`NOTICE_VERSION`), ensuring upgrade notifications appear only when metric collection policies change [packages/e2e/src/telemetry/store.ts:137-143](), [packages/e2e/src/telemetry/telemetry.ts:41]().

Sources: `packages/e2e/src/telemetry/store.ts:1-61`(), `packages/e2e/src/telemetry/store.ts:94-150`()

---

## Environment & Project Attribution

Every telemetry batch encapsulates machine environment characteristics and a hashed project token.

### Environment Collection (`collectEnvironment`)
The `collectEnvironment` function inspects host properties and standard environment variables to categorize execution contexts:
- **OS & Runtime**: Platform name, architecture, core counts, memory size, and JavaScript runtime engine (`node`, `bun`, `deno`) [packages/e2e/src/telemetry/environment.ts:17-41]().
- **CI & Fleet Detection**: Automatically identifies CI providers via standard variables (e.g., `GITHUB_ACTIONS`, `GITLAB_CI`, `CIRCLECI`) and cloud execution fleets via `E2E_TELEMETRY_FLEET` [packages/e2e/src/telemetry/environment.ts:43-65](), [packages/e2e/src/telemetry/environment.ts:134-137]().
- **Coding Agents**: Detects shell-spawning coding agent frameworks (e.g., `Claude Code`, `Cursor`, `Copilot`, `OpenCode`) via environment presence markers [packages/e2e/src/telemetry/environment.ts:72-90]().

### Anonymous Project ID (`anonymousProjectId`)
To distinguish single projects run repeatedly from multiple distinct projects on one machine, `anonymousProjectId()` computes a SHA-256 hash of the lexically first root commit reachable from `HEAD` inside a git repository [packages/e2e/src/telemetry/project.ts:1-38](). Shallow clones or working directories outside git return `undefined`, preventing local filesystem paths from leaking into telemetry [packages/e2e/src/telemetry/project.ts:7-14]().

Sources: `packages/e2e/src/telemetry/environment.ts:1-42`(), `packages/e2e/src/telemetry/project.ts:1-38`()

---

## Transport & Opt-Out Control

### PostHog Transport Integration
Events queued during a CLI execution are flushed prior to process exit using `postBatch` [packages/e2e/src/telemetry/posthog.ts:36-48](). 
- **Endpoint**: Dispatched via `POST` to `https://eu.i.posthog.com/batch/` using the public write-only ingestion key (`POSTHOG_PROJECT_KEY`) [packages/e2e/src/telemetry/posthog.ts:14-17](), [packages/e2e/src/telemetry/posthog.ts:38-43]().
- **Timeout & Resilience**: Transmissions respect command-level abort signals and enforce strict timeout budgets (`DEFAULT_FLUSH_MS = 2_000` ms). Network errors or refused requests are swallowed silently; telemetry failures never cause CLI commands to fail [packages/e2e/src/telemetry/posthog.ts:44-47](), [packages/e2e/src/telemetry/telemetry.ts:43]().

### Opt-Out Mechanisms
Telemetry can be permanently disabled or checked using CLI commands or environment flags:
1. **CLI Management**: `e2e telemetry status`, `e2e telemetry enable`, and `e2e telemetry disable` manage local preferences file states [packages/e2e/src/cli/telemetry.ts:7-46]().
2. **Environment Variables**: Setting `E2E_TELEMETRY_DISABLED=1` or `DO_NOT_TRACK=1` forces telemetry off globally [packages/e2e/src/telemetry/telemetry.ts:12-18](), [packages/e2e/src/telemetry/telemetry.ts:126-129]().
3. **Debug Mode**: Setting `E2E_TELEMETRY_DEBUG=1` redirects all telemetry payloads to `stderr` instead of transmitting them over the network, allowing complete auditing of emitted data [packages/e2e/src/telemetry/telemetry.ts:16-18]().

Sources: `packages/e2e/src/telemetry/posthog.ts:1-48`(), `packages/e2e/src/cli/telemetry.ts:1-46`(), `packages/e2e/src/telemetry/telemetry.ts:12-45`()

---

# Page: Coding Agent Skills & Plugins

# Coding Agent Skills & Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.changeset/github-org-e2e-inc.md](.changeset/github-org-e2e-inc.md)
- [.changeset/skill-bug-bash-repros.md](.changeset/skill-bug-bash-repros.md)
- [.dev/skills/authoring-docs/SKILL.md](.dev/skills/authoring-docs/SKILL.md)
- [.dev/skills/babysit/SKILL.md](.dev/skills/babysit/SKILL.md)
- [.dev/skills/babysit/scripts/pr-status.test.ts](.dev/skills/babysit/scripts/pr-status.test.ts)
- [.dev/skills/ship-pr/SKILL.md](.dev/skills/ship-pr/SKILL.md)
- [.dev/skills/ship-pr/references/review-prompt.md](.dev/skills/ship-pr/references/review-prompt.md)
- [docs/bug-bash.mdx](docs/bug-bash.mdx)
- [docs/coding-agents.mdx](docs/coding-agents.mdx)
- [packages/e2e/tests/unit/skill.test.ts](packages/e2e/tests/unit/skill.test.ts)
- [plugins/e2e/README.md](plugins/e2e/README.md)
- [plugins/e2e/skills/create-verification-skill/SKILL.md](plugins/e2e/skills/create-verification-skill/SKILL.md)
- [plugins/e2e/skills/create-verification-skill/references/example/verify-playground/SKILL.example.md](plugins/e2e/skills/create-verification-skill/references/example/verify-playground/SKILL.example.md)
- [plugins/e2e/skills/e2e/SKILL.md](plugins/e2e/skills/e2e/SKILL.md)
- [plugins/e2e/skills/e2e/references/bug-bash.md](plugins/e2e/skills/e2e/references/bug-bash.md)
- [plugins/e2e/skills/migrate-to-e2e/SKILL.md](plugins/e2e/skills/migrate-to-e2e/SKILL.md)
- [scripts/check-docs-logos.ts](scripts/check-docs-logos.ts)
- [skills/create-verification-skill/SKILL.md](skills/create-verification-skill/SKILL.md)
- [skills/create-verification-skill/references/example/verify-playground/SKILL.example.md](skills/create-verification-skill/references/example/verify-playground/SKILL.example.md)
- [skills/e2e/SKILL.md](skills/e2e/SKILL.md)
- [skills/e2e/references/bug-bash.md](skills/e2e/references/bug-bash.md)
- [skills/migrate-to-e2e/SKILL.md](skills/migrate-to-e2e/SKILL.md)

</details>



## Purpose and Scope

This page documents the coding agent skills and plugins architecture in `e2e`. It covers the public agent skills housed under `skills/`, the IDE plugin packaging under `plugins/e2e`, the bug-bash verification workflow, project-local verification skills (`create-verification-skill`), and internal engineering workflows maintained under `.dev/` and `.claude/`.

---

## 1. Public Agent Skills

The `e2e` framework ships with standalone capabilities designed for LLM coding agents (such as Claude Code, Codex, and Cursor). These skills teach agents how to initialize configuration, write UI test suites, handle errors, and execute advanced testing commands.

### Architecture & Topic Index
The primary skill bundle is defined at `skills/e2e/SKILL.md`, which coordinates several standalone markdown reference files [skills/e2e/SKILL.md:1-43](). Programmatic validation of skill schemas and topic mappings is enforced via unit tests in `packages/e2e/tests/unit/skill.test.ts` [packages/e2e/tests/unit/skill.test.ts:1-28]().

| Topic Identifier | File Path | Scope & Purpose |
| --- | --- | --- |
| `setup` | `skills/e2e/references/setup.md` | Configuration initialization, target definition, and AI model credentials. |
| `mcp` | `skills/e2e/references/mcp.md` | Live session interaction via the `e2e mcp` server. |
| `writing-tests` | `skills/e2e/references/writing-tests.md` | Fixtures, locators, actions, and assertions. |
| `agent` | `skills/e2e/references/agent.md` | Model bindings, budgeting, and replay caching. |
| `running` | `skills/e2e/references/running.md` | CLI flags, runner execution, and reporters. |
| `debugging` | `skills/e2e/references/debugging.md` | Troubleshooting failed tests and inspecting trace outputs. |
| `explore` | `skills/e2e/references/explore.md` | Goal-driven exploration via `e2e explore`. |
| `bug-bash` | `skills/e2e/references/bug-bash.md` | Multi-target bug hunting and repro generation. |

Sources: `skills/e2e/SKILL.md:1-43](), `packages/e2e/tests/unit/skill.test.ts:1-28]()

### Diagram: Skill syndication and CLI resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Agent Prompt"] --> B["e2e Skill Parser"]
    end
    subgraph "Code Entity Space"
      B --> C["readSkillFiles()"]
      C --> D["packages/e2e/src/cli/skill.ts"]
      D --> E["readGuide(topic)"]
      E --> F["skills/e2e/references/*.md"]
    end
```
Sources: `packages/e2e/tests/unit/skill.test.ts:1-53]()

---

## 2. IDE Plugins & Distribution (`plugins/e2e`)

The repository maintains an integrated plugin marketplace package at `plugins/e2e` that aggregates the core `e2e` skill, verification skill generators, and migration tools for Claude Code, Codex, and Cursor [plugins/e2e/README.md:1-26]().

### Synchronization and Sync Scripting
The plugin directories are synchronized from the monorepo root using synchronization scripts [plugins/e2e/README.md:115-130]().

* **Sync Command**: `pnpm plugins:sync` copies shared Markdown files from `skills/` into the plugin layout [plugins/e2e/README.md:115-120]().
* **Drift Detection**: `pnpm plugins:check` (integrated into CI and `pnpm check`) verifies that plugin copies have not drifted from root definitions [plugins/e2e/README.md:115-120]().

### Installation Profiles
Depending on the AI assistant client, the plugin registers specific manifests:
* **Claude Code**: Registered via `claude plugin marketplace add e2e-inc/e2e` [docs/coding-agents.mdx:58-61]()
* **Codex**: Registered via `codex plugin marketplace add e2e-inc/e2e` [docs/coding-agents.mdx:63-66]()
* **Cursor**: Copied locally to `~/.cursor/plugins/local/e2e` [docs/coding-agents.mdx:68-75]()

Sources: `plugins/e2e/README.md:1-68](), `docs/coding-agents.mdx:51-100]()

---

## 3. Bug Bash Automation (`bug-bash`)

A bug bash coordinates multiple concurrent `e2e explore` instances, analyzing distinct app areas via specialized agent personas before generating deterministic regression tests [docs/bug-bash.mdx:11-35]().

### Configuration Strategy
Bug bashes require distinct configuration overrides (`e2e.bugbash.config.ts`) to manage concurrent app targets without port collision or state corruption [skills/e2e/references/bug-bash.md:19-103]().

```ts
// e2e.bugbash.config.ts structural layout
import type { E2EConfig } from 'e2e';
import { web } from '@e2e-dev/web';
import { gateway } from 'ai';
import base from './e2e.config.ts';

const shared: E2EConfig = base;
export default {
  ...shared,
  tests: ['tests/bugbash/**/*.e2e.ts'],
  targets: [{ name: 'web', engine: web(), app: { url: 'http://127.0.0.1:3000' } }],
  retries: 0,
  agents: {
    default: { model: gateway('openai/gpt-6-luna-fast'), maxSteps: 40 },
    skeptic: { model: gateway('openai/gpt-6-luna-fast'), maxSteps: 40, system: 'Distrust every number and claim.' },
    fuzzer: { model: gateway('openai/gpt-6-luna-fast'), maxSteps: 40, system: 'Run input matrix, never take happy path.' }
  }
} satisfies E2EConfig;
```

### Diagram: Bug bash execution and verification data flow
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Bug Bash Prompt"] --> B["Charter Planning"]
    end
    subgraph "Code Entity Space"
      B --> C["e2e explore --agent skeptic"]
      C --> D["Concurrent Explore Instances"]
      D --> E["Finding Aggregation"]
      E --> F["Repro Test Generation"]
      F --> G["e2e run --exclude-tag bugbash"]
    end
```
Sources: `skills/e2e/references/bug-bash.md:1-129](), `docs/bug-bash.mdx:11-120]()

---

## 4. Verification Skills (`create-verification-skill`)

The `create-verification-skill` utility scaffolds project-local verification skills (`verify-<app>`) enabling coding agents to validate changes in alignment with domain-specific app rules [skills/create-verification-skill/SKILL.md:1-22]().

### Scaffolding Components
Generated skills include:
1. **Launch Procedures**: Defining commands and port readiness probes [skills/create-verification-skill/SKILL.md:67-72]()
2. **Doctor Checks**: Running read-only smoke tests (`npx e2e list`) to evaluate app health before test drives [skills/create-verification-skill/SKILL.md:67-72]()
3. **Drive Modes**: Directing agents between live MCP sessions (`open_session`, `observe`) and scripted locator tests (`screen`, `agent.act`) [skills/create-verification-skill/SKILL.md:67-72]()

Sources: `skills/create-verification-skill/SKILL.md:1-72]()

---

## 5. Internal Development Skills (`.dev/` and `.claude/`)

Internal engineering tasks inside the monorepo are governed by specialized developer skills located under `.dev/` and `.claude/`.

### Key Internal Skills
* **`authoring-docs`**: Guides the creation, editing, and concise shortening of documentation pages (`docs/**/*.mdx`) [`.dev/skills/authoring-docs/SKILL.md:1-15]()
* **`ship-pr`**: Orchestrates PR submission workflows, ensuring passing lints (`pnpm check`), test executions (`pnpm test`), and changelog generation via changesets [`.dev/skills/ship-pr/SKILL.md:1-88]()

Sources: `.dev/skills/authoring-docs/SKILL.md:1-15](), `.dev/skills/ship-pr/SKILL.md:1-88]()

---

# Page: Integrations & Cloud Providers

# Integrations & Cloud Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ci/bitrise.mdx](docs/ci/bitrise.mdx)
- [docs/ci/codemagic.mdx](docs/ci/codemagic.mdx)
- [docs/ci/eas-workflows.mdx](docs/ci/eas-workflows.mdx)
- [docs/integrations/eas.mdx](docs/integrations/eas.mdx)
- [docs/integrations/index.mdx](docs/integrations/index.mdx)
- [packages/eas/README.md](packages/eas/README.md)
- [packages/eas/src/client.ts](packages/eas/src/client.ts)
- [packages/eas/src/project.ts](packages/eas/src/project.ts)
- [packages/eas/src/provider.ts](packages/eas/src/provider.ts)
- [packages/eas/tests/unit/client.test.ts](packages/eas/tests/unit/client.test.ts)
- [packages/eas/tests/unit/eas.test.ts](packages/eas/tests/unit/eas.test.ts)

</details>



## Purpose and Scope

The integrations and cloud providers subsystem bridges `e2e` execution targets with external compute environments, hosted hardware infrastructure, and collaborative code-hosting platforms [docs/integrations/index.mdx:9-12](). Rather than requiring local simulators, physical mobile devices, or manual local browser installation, `e2e` supports remote execution via pluggable provider packages that adhere to the engine SPI contracts. 

This page serves as a high-level overview of hosted device/browser services and CI/collaboration reporters. For in-depth technical specifications and configuration options, see the child pages:
- Hosted Device & Browser Providers [Hosted Device & Browser Providers](#7.1)
- GitHub Integration & ACP [GitHub Integration & ACP](#7.2)

```mermaid
graph TD
    subgraph "Core Execution"
        A["e2e.config.ts"] --> B["Mobile/Web Engines"]
    end
    subgraph "Hosted Cloud Providers"
        B --> C["@e2e-dev/eas expoSimulators()"]
        B --> D["@e2e-dev/kernel"]
        B --> E["@e2e-dev/browserstack"]
        B --> F["@e2e-dev/e2b"]
    end
    subgraph "CI and Collaboration"
        G["@e2e-dev/github"] --> H["PR Comment & Merge"]
        I["@e2e-dev/acp"] --> J["Agent Client Protocol"]
    end
    
    classDef default stroke:#000,fill:none;
```

Sources: [docs/integrations/index.mdx:9-38](), [packages/eas/src/provider.ts:95-104]()

---

## Hosted Device & Browser Providers

Hosted providers decouple test execution from local hardware limits. By swapping out provider configurations in `e2e.config.ts`, targets can scale across cloud-native environments without altering test scripts [docs/integrations/index.mdx:9-12](). Official provider packages cover browsers (Chromium microVMs, headless instances) and mobile devices (iOS simulators, Android emulators, and real hardware fleets).

The provider interface exposes standardized lifecycle hooks for leasing, booting, configuring, instrumenting, and releasing remote runtimes. For example, `@e2e-dev/eas` provides `expoSimulators()` which talks directly to the Expo GraphQL API over `fetch` without needing a local mobile SDK [packages/eas/src/provider.ts:1-7], [packages/eas/src/client.ts:1-4].

```mermaid
graph LR
    subgraph "Provider Subsystem"
        K["DeviceProvider / BrowserProvider"] --> L["expoSimulators() @e2e-dev/eas"]
        K --> M["kernel @e2e-dev/kernel"]
        K --> N["browserstack @e2e-dev/browserstack"]
        K --> O["testmu @e2e-dev/testmu"]
    end
    subgraph "Remote Infrastructure"
        L --> P["api.expo.dev/graphql"]
        M --> Q["Hosted Chromium Worker"]
        N --> R["App Automate Fleet"]
        O --> S["Real Device Cloud"]
    end
    
    classDef default stroke:#000,fill:none;
```

For complete implementation details, configuration tables, and usage examples across all provider packages (`limrun`, `kernel`, `lightpanda`, `smol`, `browserstack`, `e2b`, `testmu`, and `eas`), see [Hosted Device & Browser Providers](#7.1).

Sources: [docs/integrations/index.mdx:13-38](), [packages/eas/src/provider.ts:1-6](), [packages/eas/src/client.ts:1-10]()

---

## GitHub Integration & ACP

Beyond raw test execution, `e2e` integrates tightly with pull request workflows, automated reporting, and agentic communication protocols. The `@e2e-dev/github` package handles rich status reporting, inline pull request comments, automated review posting, and conditional merging based on test verdicts. 

Concurrently, the `@e2e-dev/acp` package implements the Agent Client Protocol (ACP), exposing standard control channels for external coding assistants, CI orchestrators, and multi-agent loops to inspect steps, trigger goals, and stream observations.

```mermaid
graph TD
    subgraph "CI Pipeline & GitHub"
        T["e2e run --reporter"] --> U["@e2e-dev/github Reporter"]
        U --> V["GitHub PR Check"]
        U --> W["Comment / Post Merge"]
    end
    subgraph "Agent Client Protocol"
        X["External Agent Client"] --> Y["@e2e-dev/acp Executor"]
        Y --> Z["Agent Subsystem & Tool Loop"]
    end
    
    classDef default stroke:#000,fill:none;
```

For detailed specifications on PR comment structures, step annotation mapping, authentication tokens, and Agent Client Protocol bindings, see [GitHub Integration & ACP](#7.2).

Sources: [docs/integrations/index.mdx:40-47]()

---

# Page: Hosted Device & Browser Providers

# Hosted Device & Browser Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/e2b-provider.md](.changeset/e2b-provider.md)
- [.changeset/limrun-lease-session.md](.changeset/limrun-lease-session.md)
- [docs/ci/bitrise.mdx](docs/ci/bitrise.mdx)
- [docs/ci/codemagic.mdx](docs/ci/codemagic.mdx)
- [docs/ci/eas-workflows.mdx](docs/ci/eas-workflows.mdx)
- [docs/examples/mobile/e2b.config.ts](docs/examples/mobile/e2b.config.ts)
- [docs/examples/web/e2b-browsers.config.ts](docs/examples/web/e2b-browsers.config.ts)
- [docs/examples/web/e2b-template.ts](docs/examples/web/e2b-template.ts)
- [docs/images/integrations/e2b.svg](docs/images/integrations/e2b.svg)
- [docs/images/integrations/limrun.svg](docs/images/integrations/limrun.svg)
- [docs/integrations/browserstack.mdx](docs/integrations/browserstack.mdx)
- [docs/integrations/e2b.mdx](docs/integrations/e2b.mdx)
- [docs/integrations/eas.mdx](docs/integrations/eas.mdx)
- [docs/integrations/index.mdx](docs/integrations/index.mdx)
- [docs/integrations/limrun.mdx](docs/integrations/limrun.mdx)
- [docs/integrations/smol.mdx](docs/integrations/smol.mdx)
- [docs/integrations/testmu.mdx](docs/integrations/testmu.mdx)
- [packages/e2e/src/config/typescript.ts](packages/e2e/src/config/typescript.ts)
- [packages/eas/README.md](packages/eas/README.md)
- [packages/eas/src/client.ts](packages/eas/src/client.ts)
- [packages/eas/src/project.ts](packages/eas/src/project.ts)
- [packages/eas/src/provider.ts](packages/eas/src/provider.ts)
- [packages/eas/tests/unit/client.test.ts](packages/eas/tests/unit/client.test.ts)
- [packages/eas/tests/unit/eas.test.ts](packages/eas/tests/unit/eas.test.ts)
- [packages/limrun/README.md](packages/limrun/README.md)
- [packages/limrun/src/driver.ts](packages/limrun/src/driver.ts)
- [packages/limrun/src/heartbeat.ts](packages/limrun/src/heartbeat.ts)
- [packages/limrun/src/session.ts](packages/limrun/src/session.ts)
- [packages/limrun/tests/unit/driver.test.ts](packages/limrun/tests/unit/driver.test.ts)
- [packages/limrun/tests/unit/heartbeat.test.ts](packages/limrun/tests/unit/heartbeat.test.ts)
- [packages/smol/src/provider.ts](packages/smol/src/provider.ts)
- [packages/smol/tests/unit/smol.test.ts](packages/smol/tests/unit/smol.test.ts)

</details>



The `e2e` framework delegates underlying target environments—such as browser instances, microVMs, mobile emulators, simulators, or real physical hardware—to modular integration packages. These packages implement the `BrowserProvider` interface for web targets or the `DeviceProvider` interface for mobile targets, allowing tests to remain decoupled from infrastructure specifics while abstracting authentication, remote daemon communication, app installation, and session lifecycles.

---

## 1. Provider Ecosystem Overview

The monorepo supplies dedicated packages for each supported remote or localized hosted infrastructure service [docs/integrations/index.mdx:9-38]():

| Service Package | Engine | Target Type | Description |
| --- | --- | --- | --- |
| `@e2e-dev/kernel` [docs/integrations/index.mdx:14-16]() | Web (`web()`) [docs/integrations/index.mdx:15]() | Chromium | Hosted Chromium per worker or per test. |
| `@e2e-dev/lightpanda` [docs/integrations/index.mdx:17-19]() | Web (`web()`) [docs/integrations/index.mdx:18]() | Headless Browser | Open-source headless browser running locally per worker slot. |
| `@e2e-dev/smol` [docs/integrations/index.mdx:23-25]() | Web (`web()`) [docs/integrations/index.mdx:24]() | MicroVM Chromium | Chromium microVMs with copy-on-write test branching [docs/integrations/smol.mdx:9-16](). |
| `@e2e-dev/eas` [docs/integrations/index.mdx:20-22]() | Mobile (`mobile()`) [docs/integrations/eas.mdx:9-14]() | iOS/Android Simulators | Expo Simulators cloud integration via agent-device daemons [docs/integrations/eas.mdx:9-14](). |
| `@e2e-dev/limrun` [docs/integrations/index.mdx:26-28]() | Mobile (`mobile()`) [docs/integrations/limrun.mdx:9-10]() | iOS/Android Cloud | Hosted device instances with automated app installation and cleanup [docs/integrations/limrun.mdx:9-10](). |
| `@e2e-dev/browserstack` [docs/integrations/index.mdx:32-34]() | Mobile (`mobile()`) [docs/integrations/browserstack.mdx:9-13]() | Real Devices | BrowserStack App Automate real Android and iOS devices [docs/integrations/browserstack.mdx:9-13](). |
| `@e2e-dev/testmu` [docs/integrations/index.mdx:29-31]() | Mobile & Web [docs/integrations/testmu.mdx:9-14]() | Emulators, Real Devices, Chrome/Edge | TestMu AI (formerly LambdaTest) infrastructure provider [docs/integrations/testmu.mdx:9-14](). |
| `@e2e-dev/e2b` [docs/integrations/index.mdx:35-37]() | Mobile & Web [docs/integrations/e2b.mdx:7-10]() | Android 16 & Chromium | E2B secure sandboxes [docs/integrations/e2b.mdx:7-10](). |

Sources: [docs/integrations/index.mdx:1-38](), [docs/integrations/eas.mdx:9-14](), [docs/integrations/smol.mdx:9-16](), [docs/integrations/limrun.mdx:9-10](), [docs/integrations/browserstack.mdx:9-13](), [docs/integrations/testmu.mdx:9-14](), [docs/integrations/e2b.mdx:7-10]()

---

## 2. Mobile Device Providers

Mobile providers implement the `DeviceProvider` contract to lease virtual or physical devices, establish connections with background daemon processes (such as `agent-device`), install application builds (`.apk`, `.ipa`, or zipped `.app`), and tear down resources post-run.

### Expo Simulators (`@e2e-dev/eas`)
The `expoSimulators()` provider [packages/eas/src/provider.ts:105-263]() communicates with Expo's GraphQL endpoints (`https://api.expo.dev/graphql`) [packages/eas/tests/unit/eas.test.ts:60-61]() to spin up hosted iOS simulators and Android emulators [docs/integrations/eas.mdx:9-14](). 

- **Authentication**: Reads `EXPO_TOKEN` from environment variables or falls back to credentials stored by `eas login` under `~/.expo/state.json` [docs/integrations/eas.mdx:102-114]().
- **App Configuration & Linking**: Automatically extracts project IDs from `extra.eas.projectId` in `app.json`, `app.config.json`, or dynamically evaluates JavaScript/TypeScript configurations using Expo CLI [docs/integrations/eas.mdx:81-100]().
- **Installation Modes**: Supports pre-built binaries via `buildId` (Expo Build service), remote URLs via `applicationArchiveUrl`, or local APK/app uploads via worker daemon streaming [docs/integrations/eas.mdx:123-130]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["ConfigUserDefinition"] --> B["ExpoSimulatorsProvider"]
    end
    subgraph "CodeEntitySpace"
      B --> C["expoSimulators() in packages/eas/src/provider.ts"]
      C --> D["FetchGraphQL in packages/eas/tests/unit/eas.test.ts"]
      D --> E["appConfigProjectId in packages/eas/src/project.ts"]
    end
```
Sources: [docs/integrations/eas.mdx:9-166](), [packages/eas/src/provider.ts:1-263](), [packages/eas/tests/unit/eas.test.ts:1-565]()

### Limrun (`@e2e-dev/limrun`)
The `@e2e-dev/limrun` integration provisions cloud iOS and Android instances via worker processes [docs/integrations/limrun.mdx:9-10](). 
- It spawns a isolated driver process (`packages/limrun/src/driver.ts`) that invokes `createAgentDeviceClient` from the `agent-device` library [packages/limrun/src/driver.ts:1-32]().
- Leases are allocated with `retainOnClose: true` and mapped to a worker-specific client configuration [packages/limrun/src/driver.ts:33-42]().
- Installs application archives on target runtimes and reports back standard `DriverBinding` handles to the mobile engine runtime [packages/limrun/src/driver.ts:43-52]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["LimrunMobileTarget"] --> B["LimrunDriverClient"]
    end
    subgraph "CodeEntitySpace"
      B --> C["attach() in packages/limrun/src/driver.ts"]
      C --> D["leaseSession() in packages/limrun/src/session.ts"]
      D --> E["createAgentDeviceClient() in agent-device"]
    end
```
Sources: [docs/integrations/limrun.mdx:9-138](), [packages/limrun/src/driver.ts:1-52](), [packages/limrun/tests/unit/driver.test.ts:1-41]()

### BrowserStack, TestMu AI, and E2B Mobile
- **`browserstack()`** (`@e2e-dev/browserstack`): Integrates with App Automate real Android and iOS devices [docs/integrations/browserstack.mdx:9-13](). Requires `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY` [docs/integrations/browserstack.mdx:85-92](). Supports configuring custom Appium versions (`appiumVersion`), network profiles, and localization options [docs/integrations/browserstack.mdx:95-112]().
- **`testmu()`** (`@e2e-dev/testmu`): Connects to TestMu AI emulators, simulators, and real devices using `LT_USERNAME` and `LT_ACCESS_KEY` credentials [docs/integrations/testmu.mdx:9-24]().
- **`e2b()`** (`@e2e-dev/e2b`): Provisions Android 16 sandboxes in the E2B cloud [docs/integrations/e2b.mdx:7-10]() via `E2B_API_KEY` authentication [docs/integrations/e2b.mdx:12-18]().

Sources: [docs/integrations/browserstack.mdx:9-143](), [docs/integrations/testmu.mdx:9-176](), [docs/integrations/e2b.mdx:7-66]()

---

## 3. Hosted Browser Providers

Hosted browser providers attach the web engine directly to remote or microVM-isolated Chromium instances over Chrome DevTools Protocol (CDP) or Playwright transport layers.

### Smol Machines (`@e2e-dev/smol`)
`smol()` runs Chromium inside microVMs (`smolmachines`) locally on macOS (Apple Silicon) or Linux via KVM (`/dev/kvm`) [docs/integrations/smol.mdx:9-24]().
- **Execution Scopes**: Supports `scope: 'attempt'` (default, creating a copy-on-write branch of a warm browser per test attempt for isolation) or `scope: 'worker'` (reusing one machine per worker slot) [docs/integrations/smol.mdx:12-16,158-167]().
- **App Isolation**: Can host the app under test internally inside the microVM via container-like `app` configurations (`setup`, `start`, `port`, `env`), preventing host pollution [docs/integrations/smol.mdx:126-157]().
- **Preparation Hooks**: The `prepare` option accepts a CDP endpoint callback to pre-authenticate sessions or populate local storage before test attempts branch [docs/integrations/smol.mdx:75-124]().

Sources: [docs/integrations/smol.mdx:9-186]()

### TestMu AI Web and E2B Browsers
- **`testmuBrowsers()`** (`@e2e-dev/testmu/web`): Connects the web engine over CDP to hosted Chrome or MicrosoftEdge instances on TestMu AI [docs/integrations/testmu.mdx:115-153]().
- **`e2bBrowsers()`** (`@e2e-dev/e2b/web`): Runs Chromium inside E2B secure cloud sandboxes built from custom Playwright template images (`Template.build`) [docs/integrations/e2b.mdx:67-127]().

Sources: [docs/integrations/testmu.mdx:115-181](), [docs/integrations/e2b.mdx:67-145]()

---

## 4. Lifecycle and Session Provisioning Data Flow

The sequence below illustrates how a hosted device provider coordinates lease allocation, initialization, daemon connection, and tear down across worker threads during a test run execution.

```mermaid
sequenceDiagram
    participant Runner as "TestRunnerEngine"
    participant Provider as "HostedDeviceProvider"
    participant Cloud as "RemoteCloudAPI"
    participant Daemon as "AgentDeviceDaemon"

    Runner->>Provider: allocateLease(requestContext)
    Provider->>Cloud: POST /graphql or REST API (Auth Tokens)
    Cloud-->>Provider: Return SessionId & Remote Endpoint
    Provider->>Daemon: establishDaemonConnection(sessionToken)
    Daemon-->>Provider: Ready Acknowledgement
    Provider-->>Runner: Return DriverBinding / ClientConfig
    Note over Runner,Daemon: Test Execution & Screen Observations
    Runner->>Provider: releaseLease()
    Provider->>Cloud: terminateOrStopSession()
```
Sources: [packages/eas/src/provider.ts:1-263](), [packages/limrun/src/driver.ts:1-52](), [docs/integrations/eas.mdx:149-166]()

---

# Page: GitHub Integration & ACP

# GitHub Integration & ACP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/acp-teardown-eperm.md](.changeset/acp-teardown-eperm.md)
- [.changeset/assert-exploration.md](.changeset/assert-exploration.md)
- [packages/acp/src/executor.ts](packages/acp/src/executor.ts)
- [packages/acp/src/session.ts](packages/acp/src/session.ts)
- [packages/acp/src/tools.ts](packages/acp/src/tools.ts)
- [packages/acp/tests/executor.test.ts](packages/acp/tests/executor.test.ts)
- [packages/acp/tests/fixtures/scripted-agent.ts](packages/acp/tests/fixtures/scripted-agent.ts)
- [packages/acp/tests/live/acp.ts](packages/acp/tests/live/acp.ts)
- [packages/github/src/merge.ts](packages/github/src/merge.ts)
- [packages/github/src/post.ts](packages/github/src/post.ts)
- [packages/github/src/reporter.ts](packages/github/src/reporter.ts)
- [packages/github/tests/unit/fake-github.ts](packages/github/tests/unit/fake-github.ts)
- [packages/github/tests/unit/merge.test.ts](packages/github/tests/unit/merge.test.ts)
- [packages/github/tests/unit/post.test.ts](packages/github/tests/unit/post.test.ts)
- [packages/github/tests/unit/reporter.test.ts](packages/github/tests/unit/reporter.test.ts)

</details>



## Purpose & Scope
This page details two auxiliary packages in the `e2e` monorepo: `@e2e-dev/github` and `@e2e-dev/acp`. The `@e2e-dev/github` package implements CI reporting, job summaries, and pull request comment synchronization alongside test result merging for `--last-failed` reruns. The `@e2e-dev/acp` package implements a `StepExecutor` using the Agent Client Protocol (ACP), allowing model-driven agents (such as Claude Code or Codex) to execute test steps over standard I/O using Model Context Protocol (MCP) tool servers.

Sources: `packages/github/src/reporter.ts:32-59` [packages/github/src/reporter.ts:32-59](), `packages/acp/src/executor.ts:33-64` [packages/acp/src/executor.ts:33-64]()

---

## 1. GitHub Integration (`@e2e-dev/github`)

The GitHub integration package provides a custom test runner `Reporter` that interacts with the GitHub REST API and GitHub Actions environment variables to publish summaries and maintain a single synchronized pull request comment per test job.

### Reporter SPI and Lifecycle
The main entry point is the `github()` function, which conforms to the `Reporter` SPI (`packages/github/src/reporter.ts:47-59` [packages/github/src/reporter.ts:47-59]()). When a test run completes (`onRunFinished`), it invokes `reportRun` to gather metadata, construct markdown reports, write to the GitHub Actions job summary file, and upsert a PR comment.

Sources: `packages/github/src/reporter.ts:47-59` [packages/github/src/reporter.ts:47-59]()

### Comment Management & Upsert Protocol
Comment synchronization is handled by `upsertComment` (`packages/github/src/post.ts:13-25` [packages/github/src/post.ts:13-25]()). It uses a hidden HTML comment marker (`commentMarker` in `packages/github/src/reporter.ts:94-106` [packages/github/src/reporter.ts:94-106]()) containing encoded run fields (project, workflow, job, and matrix key) to identify its own comments.
- **Find**: Lists issue comments via `GET /repos/{owner}/{repo}/issues/{issue_number}/comments` and verifies author identity (`tokenAuthor` in `packages/github/src/post.ts:110-124` [packages/github/src/post.ts:110-124]()) and marker presence (`carriesMarker` in `packages/github/src/post.ts:132-136` [packages/github/src/post.ts:132-136]()).
- **Update/Create**: Edits the matched comment using `PATCH` or creates a new one using `POST`. Handles API rate-limits and missing write permissions for fork PRs (`failure` in `packages/github/src/post.ts:81-93` [packages/github/src/post.ts:81-93]()).

Sources: `packages/github/src/post.ts:13-93` [packages/github/src/post.ts:13-93](), `packages/github/src/reporter.ts:94-106` [packages/github/src/reporter.ts:94-106]()

### Run Merging for `--last-failed` Reruns
When a test suite is rerun with `--last-failed`, only failing tests are executed. The `foldLastRun` function (`packages/github/src/merge.ts:113-115` [packages/github/src/merge.ts:113-115]()) combines the new rerun report with the historical run report. It carries over results for unselected tests, marks recovered tests as `flaky` with combined attempt histories, and aggregates execution metrics so the PR comment reflects the state of the entire suite.

Sources: `packages/github/src/merge.ts:113-177` [packages/github/src/merge.ts:113-176]()

### Diagram: GitHub Integration Architecture

```mermaid
graph TD
    A["reportRun"] --> B["github"]
    B --> C["foldLastRun"]
    B --> D["upsertComment"]
    C --> E["Report"]
    D --> F["commentMarker"]
    D --> G["tokenAuthor"]
    D --> H["GitHubRESTAPI"]

    sub5["packages/github/src/reporter.ts"]
    sub6["packages/github/src/merge.ts"]
    sub7["packages/github/src/post.ts"]
```
Sources: `packages/github/src/reporter.ts:47-59` [packages/github/src/reporter.ts:47-59](), `packages/github/src/merge.ts:113-115` [packages/github/src/merge.ts:113-115](), `packages/github/src/post.ts:13-25` [packages/github/src/post.ts:13-25]()

---

## 2. Agent Client Protocol Executor (`@e2e-dev/acp`)

The `@e2e-dev/acp` package bridges model-driven coding agents to the `e2e` test runner via the Agent Client Protocol (ACP) and Model Context Protocol (MCP).

### Executors & SPI
`e2e` exposes helper functions (`acp`, `claudeCode`, and `codex`) that return a `StepExecutor` (`packages/acp/src/executor.ts:38-64` [packages/acp/src/executor.ts:38-64]()). Each test attempt initializes or reuses an isolated agent session stored in `attempt.memory`.

```ts
export function acp(options: AcpOptions): StepExecutor { ... }
export function claudeCode(options: AcpAgentOptions = {}): StepExecutor { ... }
export function codex(options: AcpAgentOptions = {}): StepExecutor { ... }
```
Sources: `packages/acp/src/executor.ts:38-64` [packages/acp/src/executor.ts:38-64]()

### Session Lifecycle & Stdio Transport
`startSession` (`packages/acp/src/session.ts:101-106` [packages/acp/src/session.ts:101-106]()) spawns the agent CLI process with `stdio: ['pipe', 'pipe', 'pipe']` and connects using `@agentclientprotocol/sdk` over an ndJSON stream. It starts an MCP tool server (`serveTools`) that exposes test actions as tools to the agent, while handling permission requests and session cancellation internally.

Sources: `packages/acp/src/session.ts:101-155` [packages/acp/src/session.ts:101-155]()

### Tool Bridging
The tools available to the ACP agent are created by combining `createGrammarTools` and `createVerdictTool` from `e2e/agent` (`packages/acp/src/tools.ts:12-42` [packages/acp/src/tools.ts:12-42]()). The `stepTools` function wraps these into MCP-compatible `ServedTool` definitions (`packages/acp/src/tools.ts:90-147` [packages/acp/src/tools.ts:90-147]()), routing action calls through `ctx.actions` for logging, tracing, and budget management.

Sources: `packages/acp/src/tools.ts:12-147` [packages/acp/src/tools.ts:12-147]()

### Diagram: ACP Execution Flow

```mermaid
graph TD
    A["acp"] --> B["executor"]
    B --> C["startSession"]
    C --> D["stepTools"]
    D --> E["createGrammarTools"]
    D --> F["createVerdictTool"]
    C --> G["AcpSession"]

    sub8["packages/acp/src/executor.ts"]
    sub9["packages/acp/src/session.ts"]
    sub10["packages/acp/src/tools.ts"]
```
Sources: `packages/acp/src/executor.ts:38-64` [packages/acp/src/executor.ts:38-64](), `packages/acp/src/session.ts:101-106` [packages/acp/src/session.ts:101-106](), `packages/acp/src/tools.ts:90-147` [packages/acp/src/tools.ts:90-147]()

---

# Page: Repository Infrastructure

# Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples-registry.yml](.github/workflows/examples-registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/site.yml](.github/workflows/site.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/icons/angular.svg](examples/icons/angular.svg)

</details>



The repository infrastructure governs the build, test, release, documentation, and validation pipelines for the `e2e` monorepo. It ensures contract consistency across published packages (`packages/`), internal testbed and benchmark suites (`apps/`), documentation (`docs/`), and community integrations.

For details, see the child pages:
- [CI/CD Workflows & Release](#8.1)
- [Documentation Site & Validation](#8.2)
- [Examples Registry & Starter Templates](#8.3)
- [Benchmark & Dogfood Apps](#8.4)
- [Migration Guides](#8.5)

```mermaid
graph TD
    Root["pnpm-workspace.yaml"] --> Pkg["packages/"]
    Root --> Apps["apps/"]
    Root --> Docs["docs/"]
    Root --> Ex["examples/"]

    Pkg --> Core["packages/e2e"]
    Pkg --> Web["packages/web"]
    Pkg --> Mobile["packages/mobile"]
    
    Apps --> Testbed["apps/testbed"]
    Apps --> WebBench["apps/web-benchmark"]
    Apps --> MobBench["apps/mobile-benchmark"]

    style Root fill:none
    style Pkg fill:none
    style Apps fill:none
    style Docs fill:none
    style Ex fill:none
```
*Figure 1: Monorepo Workspace Topology*

Sources: `[CONTRIBUTING.md:86-105]()`

---

## 8.1. CI/CD Workflows & Release

The continuous integration and release pipeline is orchestrated via GitHub Actions workflows defined in `.github/workflows/`. The main workflow (`release.yml`) handles automated versioning using Changesets, peer range enforcement, and npm Trusted Publishing via OIDC `[.github/workflows/release.yml:24-69]`. Nightly snapshots and site deployments are triggered automatically upon successful merge states `[.github/workflows/release.yml:115-181]`.

For details, see [CI/CD Workflows & Release](#8.1).

```mermaid
graph TD
    PushMain["Push to main"] --> ReleaseWorkflow[".github/workflows/release.yml"]
    ReleaseWorkflow --> PeerCheck["pnpm run check:peer-ranges"]
    PeerCheck --> ChangesetsAction["changesets/action"]
    ChangesetsAction --> VersionPackages["pnpm run version-packages"]
    ChangesetsAction --> PublishNpm["pnpm run release (OIDC)"]
    PublishNpm --> SiteDeploy[".github/workflows/site.yml"]

    style PushMain fill:none
    style ReleaseWorkflow fill:none
    style PeerCheck fill:none
    style ChangesetsAction fill:none
    style VersionPackages fill:none
    style PublishNpm fill:none
    style SiteDeploy fill:none
```
*Figure 2: CI/CD Release Execution Pipeline*

Sources: `[.github/workflows/release.yml:24-110]()`, `[.github/workflows/site.yml:1-25]()`

---

## 8.2. Documentation Site & Validation

Documentation resides in the `docs/` directory and is structured around user guides, SDK references, and conceptual walkthroughs. The documentation site navigation and metadata are driven by configuration schemas, while verification scripts ensure link integrity, logo validity, and example synchronization (`pnpm docs:check`) `[CONTRIBUTING.md:135-142]`. 

For details, see [Documentation Site & Validation](#8.2).

Sources: `[CONTRIBUTING.md:135-142]`, `[.github/workflows/site.yml:3-10]()`

---

## 8.3. Examples Registry & Starter Templates

The repository maintains a robust registry of starter templates under `examples/` covering frameworks such as Next.js, Vite, Astro, Angular, Expo, SwiftUI, Jetpack Compose, Kotlin Multiplatform, Flutter, and .NET MAUI `[README.md:46-50]`. These templates are validated against the core SDK using schema constraints defined in `examples/examples.schema.json` and verified via `scripts/check-examples.ts` `[.github/workflows/examples-registry.yml:10-20]`.

For details, see [Examples Registry & Starter Templates](#8.3).

Sources: `[CONTRIBUTING.md:34-37]()`, `[.github/workflows/examples-registry.yml:10-20]()`

---

## 8.4. Benchmark & Dogfood Apps

Performance tracking and regression testing are conducted using isolated dogfood applications located in `apps/`. These include `apps/testbed` for integration verification, `apps/web-benchmark`, and `apps/mobile-benchmark` for measuring agentic execution speeds `[CONTRIBUTING.md:96-98]`. Performance changes are evaluated against `main` using the `bench-ab` benchmarking tool `[CONTRIBUTING.md:144-152]`.

For details, see [Benchmark & Dogfood Apps](#8.4).

Sources: `[CONTRIBUTING.md:96-98]`, `[CONTRIBUTING.md:144-152]()`

---

## 8.5. Migration Guides

Migration infrastructure provides automated and semi-automated translation pathways for suites written in Playwright, Cypress, Selenium, Detox, Maestro, Appium, and TesterArmy. These migration skills are integrated into the CLI tooling and coding agent plugins to port test slices systematically `[CONTRIBUTING.md:101-102]`.

For details, see [Migration Guides](#8.5).

Sources: `[CONTRIBUTING.md:101-102]()`

---

# Page: CI/CD Workflows & Release

# CI/CD Workflows & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/skill-ci-browser-cache.md](.changeset/skill-ci-browser-cache.md)
- [.dev/skills/writing-pr/SKILL.md](.dev/skills/writing-pr/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/chromium/action.yml](.github/actions/chromium/action.yml)
- [.github/actions/expo-app/action.yml](.github/actions/expo-app/action.yml)
- [.github/filters.yml](.github/filters.yml)
- [.github/workflows/agent.yml](.github/workflows/agent.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/examples-registry.yml](.github/workflows/examples-registry.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/mobile.yml](.github/workflows/mobile.yml)
- [.github/workflows/pr-policy.yml](.github/workflows/pr-policy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/site.yml](.github/workflows/site.yml)
- [.github/workflows/spec.yml](.github/workflows/spec.yml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ci/github-actions.mdx](docs/ci/github-actions.mdx)
- [examples/README.md](examples/README.md)
- [examples/icons/angular.svg](examples/icons/angular.svg)
- [packages/e2e/src/cli/init/examples.ts](packages/e2e/src/cli/init/examples.ts)
- [packages/e2e/tests/unit/init-examples.test.ts](packages/e2e/tests/unit/init-examples.test.ts)
- [scripts/pr-policy/check.ts](scripts/pr-policy/check.ts)
- [scripts/pr-policy/github.ts](scripts/pr-policy/github.ts)
- [scripts/pr-policy/sweep.ts](scripts/pr-policy/sweep.ts)

</details>



This leaf page documents the continuous integration, continuous delivery, release automation, and pull request compliance infrastructure for the `e2e` framework. It covers GitHub Actions workflow specifications (`spec`, `benchmark`, `mobile`, `examples`, `release`, `site`), Changesets integration, npm Trusted Publishing via OIDC, and PR policy scripts.

---

## GitHub Actions Core Pipelines (`spec.yml`)

The primary pull request, merge queue, and push integration gate is defined in `.github/workflows/spec.yml`. It runs a set of concurrent validation jobs (`check`, `test`, `bun`, `install`) aggregated into a required status check named `spec gate` [.github/workflows/spec.yml:22-164].

- **`check` Job**: Executes linting, dead-code analysis (`pnpm check:dead-code`), package typechecks (`pnpm typecheck`), error code reference verification, peer range validation on the runner, changeset bump validations, examples registry conformance, install script safety checks, plugin synchronization, and the MCP registry schema verification [.github/workflows/spec.yml:23-67].
- **`test` Job**: Runs unit and integration suites across a version matrix of Node.js runtimes (Node 22, 24, 26, plus patch floors like `22.22.3` and `24.8.0`) [.github/workflows/spec.yml:85-110].
- **`bun` Job**: Validates the built CLI executing under the Bun runtime (`packages/e2e/tests/integration/bun-runtime.test.ts`) [.github/workflows/spec.yml:114-138].
- **`install` Job**: Performs smoke tests on fresh package installations under `pnpm` versions 11 and 12 (`scripts/install-smoke.ts`) [.github/workflows/spec.yml:140-159].
- **`gate` Job**: Evaluates `needs: [check, test, bun, install]` using `always()` to satisfy the repository's ruleset requirement for `spec gate` [.github/workflows/spec.yml:162-172].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["CI Validation Scope"]
      PR["Pull Request / Push"] --> SpecWorkflow["Spec Workflow (.github/workflows/spec.yml)"]
    end

    subgraph CodeEntitySpace["Workflow Jobs"]
      SpecWorkflow --> CheckJob["check job"]
      SpecWorkflow --> TestJob["test job (Node Matrix)"]
      SpecWorkflow --> BunJob["bun job (Bun Runtime)"]
      SpecWorkflow --> InstallJob["install job (pnpm 11/12)"]
    end

    CheckJob --> GateJob["gate job (spec gate)"]
    TestJob --> GateJob
    BunJob --> GateJob
    InstallJob --> GateJob

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: The `spec.yml` workflow graph mapping workflow triggers to concrete verification jobs.*

Sources: [.github/workflows/spec.yml:1-172]

---

## Benchmark & Device Workflows (`benchmark.yml`, `mobile.yml`, `examples.yml`)

Engine-specific performance, integration, and agentic suites execute across dedicated workflows driven by path filtering.

- **Web Benchmark (`benchmark.yml`)**: Evaluates web engine scenarios against hard surfaces in `apps/web-benchmark` [.github/workflows/benchmark.yml:59-118]. It runs both a deterministic web suite and an agentic suite (`web-agent`) with `--strict-cache` enabled [.github/workflows/benchmark.yml:146-148]. It also performs accessibility tree cross-checks (`tests/integration/crosscheck.test.ts`) [.github/workflows/benchmark.yml:84-90].
- **Mobile Benchmark (`mobile.yml`)**: Runs on macOS runners (`blacksmith-6vcpu-macos-26`) to execute iOS simulator and Android emulator test suites [.github/workflows/mobile.yml:125-130]. It relies on `.github/filters.yml` to conditionally plan suites (`deterministic` and `agentic`) based on modified file paths [.github/workflows/mobile.yml:81-121].
- **Nightly Examples (`examples.yml`)**: Runs nightly to build monorepo packages, pack them (`e2e.tgz`, `web.tgz`, `mobile.tgz`), and execute test suites across all standalone templates in `examples/` against main builds [.github/workflows/examples.yml:1-94].

Sources: [.github/workflows/benchmark.yml:1-176], [.github/workflows/mobile.yml:1-121], [.github/workflows/examples.yml:1-94], [.github/filters.yml:1-39]

---

## Path Filtering & Optimization (`.github/filters.yml`)

To prevent unnecessary runs on unrelated changes (such as documentation updates affecting mobile CI), `.github/filters.yml` defines precise path filters consumed by `dorny/paths-filter` [.github/filters.yml:1-6].

- **`runner` Anchor**: Encompasses core runner code under `packages/e2e/**`, workspace manifests, and root configuration scripts [.github/filters.yml:12-21].
- **`web` Filter**: Combines the `runner` anchor with `packages/web/**`, `packages/github/**`, and `apps/web-benchmark/**` [.github/filters.yml:23-30].
- **`mobile` Filter**: Combines the `runner` anchor with `packages/mobile/**`, `packages/limrun/**`, and `apps/mobile-benchmark/**` [.github/filters.yml:31-39].
- **`docs` Filter**: Targets documentation content and validation scripts under `docs/` and `scripts/` [.github/filters.yml:40-52].

Sources: [.github/filters.yml:1-53]

---

## Release & Trusted Publishing (`release.yml`)

Releases are fully automated via Changesets and GitHub Actions, leveraging OpenID Connect (OIDC) for npm Trusted Publishing without long-lived static API tokens [.github/workflows/release.yml:1-115].

- **Release Automation**: Triggered on pushes to `main` or daily schedules (nightly snapshots), the `release` job runs `pnpm run version-packages` via `changesets/action` [.github/workflows/release.yml:1-61]. It opens or updates a version PR, and upon merge, invokes `pnpm run release` [.github/workflows/release.yml:54-61].
- **Trusted Publishing & Provenance**: npm attaches cryptographic provenance automatically using GitHub Actions OIDC tokens (`id-token: write`) [.github/workflows/release.yml:35-68].
- **Downstream Triggers**: Successful releases cascade into downstream workflows:
  - **MCP Registry**: Updates registry listings with the published version (`.github/workflows/mcp-registry.yml`) [.github/workflows/release.yml:78-86].
  - **ClawHub**: Publishes agent skills using `CLAWHUB_TOKEN` (`.github/workflows/clawhub.yml`) [.github/workflows/release.yml:88-98].
  - **Site Redeploy**: Triggers Vercel deployment hooks to publish updated docs matching `e2e@X.Y.Z` (`.github/workflows/site.yml`) [.github/workflows/release.yml:102-108].
  - **Nightly Snapshot**: Publishes `<next version>-nightly-<datetime>` snapshots to the `nightly` dist-tag on scheduled runs [.github/workflows/release.yml:115-171].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Release Trigger"]
      PushMain["Push to main / Schedule"] --> ReleaseJob["release job (.github/workflows/release.yml)"]
    end

    subgraph CodeEntitySpace["Publishing Execution"]
      ReleaseJob --> ChangesetAction["changesets/action@ae32849d5"]
      ChangesetAction --> VersionScript["pnpm run version-packages"]
      ChangesetAction --> PublishScript["pnpm run release"]
      PublishScript --> OIDCAuth["npm Trusted Publishing (OIDC)"]
    end

    OIDCAuth --> MCPReg["mcp-registry.yml"]
    OIDCAuth --> ClawJob["clawhub.yml"]
    OIDCAuth --> SiteJob["site.yml"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Data flow mapping release triggers to changesets execution, OIDC token exchange, and downstream distribution jobs.*

Sources: [.github/workflows/release.yml:1-115]

---

## PR Policy & Compliance Scripts

Pull request compliance is enforced through dedicated policy check scripts and GitHub workflows to maintain monorepo hygiene.

- **Conventional Commits & Issue Links**: Community PRs are validated to ensure titles adhere to conventional commit specifications (`fix`, `chore`, `test`, `perf`, `ci`, `build`, `revert`), requiring explicit issue references (`Fixes #123`) [CONTRIBUTING.md:47-54].
- **PR Policy Scripts**: Automation scripts located in `scripts/pr-policy/` (`check.ts`, `github.ts`, `sweep.ts`) evaluate pull request metadata, enforce compliance labels (`needs:compliance`), and automatically sweep stale community PRs [.github/workflows/pr-policy.yml].

Sources: [CONTRIBUTING.md:46-61], [.github/workflows/pr-policy.yml:1-20], [scripts/pr-policy/check.ts:1-1]

---

# Page: Documentation Site & Validation

# Documentation Site & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context7.json](context7.json)
- [docs/ci.mdx](docs/ci.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [scripts/check-docs-examples.ts](scripts/check-docs-examples.ts)

</details>



## Purpose and Scope
This page covers the technical architecture, navigation layout, validation mechanisms, and agent integration layers of the `e2e` documentation site. It details how documentation pages are organized via `docs/docs.json`, how live code snippets inside documentation and skills are guaranteed not to drift through `scripts/check-docs-examples.ts`, and how external AI coding agents interact with the repository metadata via `context7.json`.

Sources: `docs/docs.json`, `scripts/check-docs-examples.ts`, `context7.json`

---

## 1. Documentation Structure & Navigation (`docs/docs.json`)

The documentation site layout, tab structure, group headings, contextual assistant deep-links, and routing definitions are fully centralized within `docs/docs.json` [docs/docs.json:1-251](). 

The file defines three primary user-facing tabs:
- **Documentation**: Core conceptual guides, getting started steps, platform targets, features, model integration, CI deployment, hosted runners, extension APIs, engines, deep dives, and migration guides.
- **Reference**: API specs for test functions, matchers (`expect`), screen queries (`screen`), app controllers (`app`), agent actions (`agent`), project configuration, CLI commands, test runners, MCP servers, reporters, and environment settings.
- **Examples**: Starter project lists and registry links.

Additionally, `docs.json` configures contextual helper integrations (`contextual.options`) that allow users to instantly open the current documentation page inside Codex, Claude Code, or Cursor via pre-formatted query schemes [docs/docs.json:4-53]().

```mermaid
graph TD
    A["UserDocsNavigation"] --> B["docs/docs.json"]
    B --> C["DocumentationTab"]
    B --> D["ReferenceTab"]
    B --> E["ExamplesTab"]
    B --> F["ContextualShortcuts"]
    
    C --> C1["GetStartedGroup"]
    C --> C2["PlatformsGroup"]
    C --> C3["FeaturesGroup"]
    
    F --> F1["OpenInCodex"]
    F --> F2["OpenInClaudeCode"]
    F --> F3["OpenInCursor"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Documentation Navigation Topology bridging user-facing concepts in `docs/docs.json` to contextual AI IDE shortcuts.*

Sources: `docs/docs.json`

---

## 2. Example Synchronization & Validation Pipeline (`scripts/check-docs-examples.ts`)

To ensure that code snippets presented in markdown documentation (`docs/**/*.mdx`) and consumer skill files (`skills/**/*.md`) remain accurate and do not drift from actual implementations, the repository utilizes a validation script: `scripts/check-docs-examples.ts` [scripts/check-docs-examples.ts:1-109]().

### Verification Data Flow
1. **File Mapping**: The script maintains an `EXAMPLES` dictionary mapping canonical source files under `docs/examples/` directly to their destination documentation files [scripts/check-docs-examples.ts:27-68]().
2. **Filesystem Scan**: Unmapped example detection is executed via `unmappedExamples()` to ensure every code asset inside the examples directory is explicitly documented [scripts/check-docs-examples.ts:89-91]().
3. **Markdown Parsing**: Fenced code blocks are extracted using regex pattern matching (`codeBlocks`), stripping matching indentations to normalize formatting [scripts/check-docs-examples.ts:75-83]().
4. **Assertion**: The script asserts that every referenced example file's trimmed content matches at least one fenced block on the target page [scripts/check-docs-examples.ts:93-97](). If discrepancies occur, the process exits with status code `1` [scripts/check-docs-examples.ts:98-101]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        EX["docs/examples/*"] --> TS["scripts/check-docs-examples.ts"]
    end
    subgraph "Natural Language Space"
        MD["docs/**/*.mdx"] --> TS
    end
    TS -->|readFilesAndParseFences| CB["codeBlocks()"]
    CB -->|compareNormalizedContents| VAL["ValidationAssertion"]
    VAL -->|successExitCode0| OK["Pass"]
    VAL -->|driftOrUnmappedError| ERR["Exit1"]

    style EX fill:#fff,stroke:#333,stroke-width:2px
    style TS fill:#fff,stroke:#333,stroke-width:2px
    style MD fill:#fff,stroke:#333,stroke-width:2px
    style VAL fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Example Synchronization and Validation Pipeline mapping code entity files to natural language documentation blocks.*

### Core Functions

- `codeBlocks(text: string): string[]`: Scans markdown text for triple-backtick code fences, calculates indentation widths, and normalizes block bodies for comparison [scripts/check-docs-examples.ts:75-83]().
- `main(): number`: Iterates through the `EXAMPLES` record, runs unmapped example checks, compares code blocks against file contents, and reports path discrepancies to `process.stderr` [scripts/check-docs-examples.ts:85-107]().

Sources: `scripts/check-docs-examples.ts`

---

## 3. Context7 AI Integration (`context7.json`)

The `context7.json` metadata file at the repository root links the codebase to external AI tools and context resolvers using the Context7 schema specification [context7.json:1-22]().

| Property | Value / Description |
| :--- | :--- |
| `url` | `https://context7.com/e2e-inc/e2e` [context7.json:3]() |
| `public_key` | `pk_200ABkj87UaaQXDXUtAxf` [context7.json:4]() |
| `projectTitle` | `e2e` [context7.json:5]() |
| `folders` | Included documentation and skill paths: `["docs", "skills/e2e"]` [context7.json:7]() |
| `excludeFolders` | Excluded operational folders: `["docs/images", "plugins"]` [context7.json:8]() |
| `rules` | Array of procedural rules instructing coding agents on project initialization (`npx e2e init`), execution commands (`npx e2e run`), model configurations, and test conventions [context7.json:10-21]() |

Sources: `context7.json`

---

## 4. Logos, Assets, and Theme Integration

Visual assets, OpenGraph preview images, and platform icons are organized under `docs/images/` and referenced via frontmatter metadata in `.mdx` files (e.g., `og:image` properties in `docs/ci.mdx`) [docs/ci.mdx:5-6](). Icons corresponding to integrations (such as GitHub Actions, GitLab, Expo, Bitrise, Codemagic, and Norrix) are rendered inside card groups across getting started guides and CI configuration pages [docs/ci.mdx:16-35]().

Sources: `docs/ci.mdx`, `docs/docs.json`

---

# Page: Examples Registry & Starter Templates

# Examples Registry & Starter Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile-benchmark/README.md](apps/mobile-benchmark/README.md)
- [examples/CONTRIBUTING.md](examples/CONTRIBUTING.md)
- [examples/examples.json](examples/examples.json)
- [examples/examples.schema.json](examples/examples.schema.json)
- [examples/icons/README.md](examples/icons/README.md)
- [examples/icons/clerk.svg](examples/icons/clerk.svg)
- [examples/icons/kernel.svg](examples/icons/kernel.svg)
- [examples/icons/limrun.svg](examples/icons/limrun.svg)
- [examples/icons/shopify.svg](examples/icons/shopify.svg)
- [examples/icons/smolmachines.svg](examples/icons/smolmachines.svg)
- [examples/with-angular/package.json](examples/with-angular/package.json)
- [examples/with-astro/README.md](examples/with-astro/README.md)
- [examples/with-astro/package.json](examples/with-astro/package.json)
- [examples/with-compose/README.md](examples/with-compose/README.md)
- [examples/with-compose/e2e/package.json](examples/with-compose/e2e/package.json)
- [examples/with-expo/README.md](examples/with-expo/README.md)
- [examples/with-expo/package.json](examples/with-expo/package.json)
- [examples/with-flutter/README.md](examples/with-flutter/README.md)
- [examples/with-flutter/e2e/package.json](examples/with-flutter/e2e/package.json)
- [examples/with-kotlin-multiplatform/README.md](examples/with-kotlin-multiplatform/README.md)
- [examples/with-kotlin-multiplatform/e2e/package.json](examples/with-kotlin-multiplatform/e2e/package.json)
- [examples/with-maui/e2e/package.json](examples/with-maui/e2e/package.json)
- [examples/with-next/README.md](examples/with-next/README.md)
- [examples/with-next/package.json](examples/with-next/package.json)
- [examples/with-swiftui/README.md](examples/with-swiftui/README.md)
- [examples/with-swiftui/e2e/package.json](examples/with-swiftui/e2e/package.json)
- [examples/with-vite/README.md](examples/with-vite/README.md)
- [examples/with-vite/package.json](examples/with-vite/package.json)
- [scripts/check-examples.ts](scripts/check-examples.ts)
- [scripts/examples-registry.test.ts](scripts/examples-registry.test.ts)
- [scripts/examples-registry.ts](scripts/examples-registry.ts)

</details>



## Purpose and Scope

This page documents the architecture, schema, validation infrastructure, and official starter templates located in the `examples/` directory of the `e2e` monorepo. The examples registry (`examples/examples.json`) powers the public documentation and catalog site (`e2e.com/examples`), while the starter templates provide reference implementations across web, desktop, and mobile frameworks (Next.js, Vite, Astro, Angular, Expo, Flutter, Jetpack Compose, Kotlin Multiplatform, .NET MAUI, and SwiftUI). 

Sources: [examples/examples.json:1-20](), [scripts/examples-registry.ts:1-20](), [examples/CONTRIBUTING.md:1-10]()

---

## 1. Registry Schema & Data Model

The registry is anchored by `examples/examples.json` [examples/examples.json:1-2](), whose shape is constrained by a strict JSON Schema Draft 2020-12 file (`examples/examples.schema.json`) [examples/examples.schema.json:1-5](). 

### Taxonomies and Tags
The registry categorizes examples using three orthogonal tag dimensions defined under `tags` [examples/examples.json:3-81]():
- `framework`: The underlying stack or UI framework (e.g., `vite`, `nextjs`, `astro`, `angular`, `expo`, `flutter`, `swiftui`, `jetpack-compose`).
- `useCase`: Additional functional patterns demonstrated (e.g., `starter`, `authentication`, `ai-chat`, `payments`, `replay-cache`).
- `platform`: Target execution environment (`web`, `ios`, `android`, `desktop`).

### Example Entry Structure
Each entry in the `examples` array contains metadata including a unique `slug`, `title`, `description`, source classification (`official`, `partner`, `community`), `repository` URL, `author` handles, `license`, and associated `tags` [examples/examples.schema.json:79-91]().

```mermaid
graph TD
    sub5["User / PR Submission"] --> sub4["scripts/check-examples.ts"]
    sub4 --> sub1["examples/examples.json"]
    sub1 --> sub2["examples/examples.schema.json"]
    sub1 --> sub3["scripts/examples-registry.ts"]
    
    sub3 -->|"schemaProblems(json)"| fn1["Ajv2020 Validation"]
    sub3 -->|"registryProblems(registry, env)"| fn2["Semantic Checks (Unique Slugs, Tags, Repos)"]
    sub3 -->|"readEnvironment()"| fn3["git ls-files & icons Dir Scan"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style fn1 fill:none,stroke:#000,stroke-width:2px
    style fn2 fill:none,stroke:#000,stroke-width:2px
    style fn3 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for registry validation.*

Sources: [examples/examples.json:1-81](), [examples/examples.schema.json:1-48](), [scripts/examples-registry.ts:1-133]()

---

## 2. Registry Validation & Enforcement Scripting

Because standard JSON schemas cannot validate relational invariants (such as uniqueness across slugs, tag definition consistency, or matching local folder paths), the codebase maintains an assertion suite in `scripts/examples-registry.ts` and `scripts/check-examples.ts`.

### Key Functions and Modules
- `readEnvironment()`: Scans the filesystem using `git ls-files` to gather tracked folders under `examples/`, icons in `examples/icons/`, and presets embedded in CLI initialization code [scripts/examples-registry.ts:117-133]().
- `schemaProblems(json)`: Compiles `examples.schema.json` using `Ajv2020` and returns structural violations as formatted error strings [scripts/examples-registry.ts:140-148]().
- `registryProblems(registry, env)`: Evaluates semantic rules beyond schema enforcement [scripts/examples-registry.ts:151-155]():
  - Verifies that `official` examples reside within the `e2e-inc` or `tester-army` GitHub organizations [scripts/examples-registry.ts:39-46]().
  - Ensures community examples pin their `repository` URL to a full 40-character commit SHA [scripts/examples-registry.ts:78-80]().
  - Validates that every tag ID used in an example is declared in the global `tags` dictionary [scripts/examples-registry.test.ts:99-108]().

Sources: [scripts/examples-registry.ts:22-155](), [scripts/examples-registry.test.ts:1-51]()

---

## 3. Starter Templates Architecture

Official starter templates are organized as standalone projects within `examples/`. They serve two roles: reference implementations for users and automated testbeds executed nightly via GitHub Actions (`.github/workflows/examples.yml`) [examples/CONTRIBUTING.md:90-101]().

### Shipped Starters
- **Web Starters**: `with-vite`, `with-next`, `with-astro`, `with-angular` [examples/examples.json:217-296]()
- **Mobile & Cross-Platform Starters**: `with-expo`, `with-flutter`, `with-compose`, `with-kotlin-multiplatform`, `with-maui`, `with-swiftui` [examples/examples.json:38-65]()

```mermaid
graph TD
    sub["Starter Template Root: examples/with-next"] --> pkg["package.json (@e2e-dev/web, e2e)"]
    sub --> cfg["e2e.config.ts"]
    sub --> tst["tests/ (Locator & Agent tests)"]
    
    pkg -->|"npm run test:e2e"| bin["Node CLI: e2e run"]
    bin --> eng["@e2e-dev/web Engine (CDP / Playwright)"]
    eng --> app["Next.js App Router (http://localhost:3100)"]

    style sub fill:none,stroke:#000,stroke-width:2px
    style pkg fill:none,stroke:#000,stroke-width:2px
    style cfg fill:none,stroke:#000,stroke-width:2px
    style tst fill:none,stroke:#000,stroke-width:2px
    style bin fill:none,stroke:#000,stroke-width:2px
    style eng fill:none,stroke:#000,stroke-width:2px
    style app fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Starter template execution flow mapping project configuration to the web engine runtime.*

### CLI Scaffolding Integration
Starters are exposed via the CLI initialization flow (`npx e2e init --example`). The helper scanner reads preset identifiers from `packages/e2e/src/cli/init/examples.ts` during environment discovery [scripts/examples-registry.ts:33-36]().

Sources: [examples/with-next/package.json:1-27](), [examples/with-next/README.md:1-33](), [scripts/examples-registry.ts:32-36]()

---

## 4. Contributing & CI Workflows

Contributions of new examples must adhere to the contract outlined in `examples/CONTRIBUTING.md` [examples/CONTRIBUTING.md:1-10]().

### Verification and CI Checks
1. **Local Check**: Developers validate entries locally by running `pnpm check:examples`, which executes `schemaProblems()` and `registryProblems()` [examples/CONTRIBUTING.md:33-35]().
2. **Nightly Testing**: Official examples do not run on every PR to avoid excessive resource overhead on model-driven runs; instead, `.github/workflows/examples.yml` executes them nightly against packages built from `main` [examples/CONTRIBUTING.md:99-101]().
3. **Lockfile Policy**: Lockfiles inside official example directories are excluded from version control to prevent dependency skew against the monorepo root [examples/CONTRIBUTING.md:102-103]().

Sources: [examples/CONTRIBUTING.md:11-106]()

---

# Page: Benchmark & Dogfood Apps

# Benchmark & Dogfood Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/bump-deps-2026-11-07.md](.changeset/bump-deps-2026-11-07.md)
- [.changeset/scroll-to-one-read.md](.changeset/scroll-to-one-read.md)
- [.dev/skills/verify/SKILL.md](.dev/skills/verify/SKILL.md)
- [apps/mobile-benchmark/app.json](apps/mobile-benchmark/app.json)
- [apps/mobile-benchmark/src/Examples/ControlInventory.tsx](apps/mobile-benchmark/src/Examples/ControlInventory.tsx)
- [apps/mobile-benchmark/tests/controls.e2e.ts](apps/mobile-benchmark/tests/controls.e2e.ts)
- [apps/mobile-benchmark/tests/device-fixture.e2e.ts](apps/mobile-benchmark/tests/device-fixture.e2e.ts)
- [apps/mobile-benchmark/tests/flows-lists.e2e.ts](apps/mobile-benchmark/tests/flows-lists.e2e.ts)
- [apps/testbed/README.md](apps/testbed/README.md)
- [apps/testbed/e2e.scroll.config.ts](apps/testbed/e2e.scroll.config.ts)
- [apps/testbed/tests-scroll/scroll-to.e2e.ts](apps/testbed/tests-scroll/scroll-to.e2e.ts)
- [apps/testbed/tests/fill.e2e.ts](apps/testbed/tests/fill.e2e.ts)
- [apps/testbed/tsconfig.json](apps/testbed/tsconfig.json)
- [packages/e2e/tests/integration/open-session.test.ts](packages/e2e/tests/integration/open-session.test.ts)
- [scripts/bench-ab.ts](scripts/bench-ab.ts)
- [scripts/bench-ab/compare.test.ts](scripts/bench-ab/compare.test.ts)
- [scripts/bench-ab/compare.ts](scripts/bench-ab/compare.ts)
- [scripts/bench-ab/markdown.ts](scripts/bench-ab/markdown.ts)
- [scripts/bench-ab/sample.ts](scripts/bench-ab/sample.ts)
- [scripts/bench-ab/stats.test.ts](scripts/bench-ab/stats.test.ts)
- [scripts/bench-ab/stats.ts](scripts/bench-ab/stats.ts)
- [scripts/tsconfig.json](scripts/tsconfig.json)

</details>



This section covers the dogfood workspaces and performance regression tooling used to validate the `e2e` framework against real applications and hard UI scenarios. These apps consume the built runner and engines exactly as an end-user would, serving as the primary gate for correctness, device interaction, and performance regression detection.

---

## 1. Testbed Workspace (`apps/testbed`)

The `@e2e-dev/testbed` package is the core dogfood workspace for the `e2e` runner [apps/testbed/README.md:1-3](). It runs tests against controlled playground applications to verify runner features, locator engines, sessions, and reporters.

### Architecture & Layout
* **`app/server.mjs`**: A dependency-free playground web application started and stopped automatically by the web engine's `command` option [apps/testbed/README.md:11-12](). Its routes cover basics, interactions, canvas, downloads, and controls.
* **`app/bug-garden.mjs`**: A bookshop with planted defects used by `e2e explore` [apps/testbed/README.md:23]().
* **`e2e.scroll.config.ts`**: Dedicated configuration using a custom scripted `StepExecutor` (`scrollToRow`) to test `scroll_to` verbs over windowed lists without requiring an LLM model [apps/testbed/e2e.scroll.config.ts:1-31]().
* **Test Suites**: Includes local integration suites (`tests/`), ported Playwright specs, agent-driven flows (`tests-agent/`), and dogfood suites (`tests-dogfood/`) [apps/testbed/README.md:27-69]().

```mermaid
graph TD
  A["e2e CLI Runner"] -->|"spawns web engine command"| B["Testbed Server (app/server.mjs)"]
  A -->|"executes config"| C["e2e.config.ts"]
  C -->|"runs suites"| D["tests/ (Local & Ported Playwright Specs)"]
  C -->|"runs scripted executor"| E["e2e.scroll.config.ts (scrollToRow)"]
  E -->|"drives"| F["tests-scroll/ (scroll-to.e2e.ts)"]
  
  classDef default stroke:#000,fill:none;
```
*Sources: `apps/testbed/README.md` [apps/testbed/README.md:1-51](), `apps/testbed/e2e.scroll.config.ts` [apps/testbed/e2e.scroll.config.ts:1-31](), `apps/testbed/tests-scroll/scroll-to.e2e.ts` [apps/testbed/tests-scroll/scroll-to.e2e.ts:1-12]()*

---

## 2. Web & Mobile Benchmark Apps (`apps/web-benchmark` & `apps/mobile-benchmark`)

While the testbed validates runner logic, the benchmark apps test complex, real-world UI surfaces and platform-specific capabilities.

### Mobile Benchmark (`apps/mobile-benchmark`)
The mobile benchmark targets React Native / Expo applications, verifying device fixture methods, accessibility tree projections, and gesture interactions.
* **`src/Examples/ControlInventory.tsx`**: Exposes plain controls across four sections (`Fields`, `Toggles`, `Gestures`, `Device`) with comprehensive accessibility roles and test IDs [apps/mobile-benchmark/src/Examples/ControlInventory.tsx:20-42]().
* **`tests/device-fixture.e2e.ts`**: Exercises low-level device controls such as appearance switching (`setAppearance`), orientation changes (`setOrientation`), clipboard interactions (`setClipboard`), app lifecycle (`closeApp`, `openApp`, `foregroundApp`), and network state manipulation (`setNetwork`, `setAirplaneMode`) [apps/mobile-benchmark/tests/device-fixture.e2e.ts:13-141]().

```mermaid
graph TD
  A["device-fixture.e2e.ts"] -->|"calls"| B["device.setAppearance()"]
  A -->|"calls"| C["device.setOrientation()"]
  A -->|"calls"| D["device.foregroundApp()"]
  B -->|"updates"| E["ControlInventory.tsx (colorScheme)"]
  C -->|"rotates"| F["ControlInventory.tsx (useWindowDimensions)"]
  D -->|"queries"| G["agent-device session"]

  classDef default stroke:#000,fill:none;
```
*Sources: `apps/mobile-benchmark/tests/device-fixture.e2e.ts` [apps/mobile-benchmark/tests/device-fixture.e2e.ts:1-141](), `apps/mobile-benchmark/src/Examples/ControlInventory.tsx` [apps/mobile-benchmark/src/Examples/ControlInventory.tsx:1-93]*

---

## 3. Bench-AB Performance Harness (`scripts/bench-ab.ts`)

The A/B benchmarking tool (`scripts/bench-ab.ts`) compares execution reports between a base build and a head build to detect performance regressions or unexpected behavioral changes.

### Core Modules & Data Flow
1. **`sample.ts` (`sampleFromReport`)**: Reads a `ReportDocument` report schema into a normalized `Sample` object containing wall-clock time (`wallMs`), stable runtime `counters`, and per-case timings and signatures (`CaseSample`) [scripts/bench-ab/sample.ts:48-141]().
2. **`compare.ts` (`compareSamples`)**: Pairs base and head samples, computes `CaseChange` variants (added, removed, changed, unstable), compares non-moving counters exactly, and aggregates paired timing distributions [scripts/bench-ab/compare.ts:119-151]().
3. **`stats.ts` (`pairedDelta`)**: Calculates statistical medians, interquartile ranges (Q1/Q3), and thresholds to classify timing deltas as `faster`, `slower`, or `same` [scripts/bench-ab/stats.ts:1-97]().
4. **`markdown.ts` (`renderMarkdown`)**: Generates a comprehensive Markdown comparison summary for pull requests and CI pipelines.

```mermaid
graph TD
  A["ReportDocument (report-v1.schema.json)"] -->|"sampleFromReport()"| B["Sample (wallMs, counters, cases)"]
  B -->|"compareSamples(base, head)"| C["Comparison Object"]
  C -->|"pairedDelta()"| D["TimingRow[] (faster / slower / same)"]
  C -->|"caseChanges()"| E["CaseChange[] (added / changed / unstable)"]
  C -->|"renderMarkdown()"| F["Markdown Report Summary"]

  classDef default stroke:#000,fill:none;
```
*Sources: `scripts/bench-ab/sample.ts` [scripts/bench-ab/sample.ts:1-141](), `scripts/bench-ab/compare.ts` [scripts/bench-ab/compare.ts:1-165]()*

---

# Page: Migration Guides

# Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-steps.mdx](docs/agent-steps.mdx)
- [docs/core-concepts.mdx](docs/core-concepts.mdx)
- [docs/examples/appium/e2e.config.ts](docs/examples/appium/e2e.config.ts)
- [docs/examples/appium/tests/login.e2e.ts](docs/examples/appium/tests/login.e2e.ts)
- [docs/examples/appium/tests/order-link.e2e.ts](docs/examples/appium/tests/order-link.e2e.ts)
- [docs/fixtures.mdx](docs/fixtures.mdx)
- [docs/images/integrations/appium.png](docs/images/integrations/appium.png)
- [docs/migrate/appium.mdx](docs/migrate/appium.mdx)
- [docs/migrate/cypress.mdx](docs/migrate/cypress.mdx)
- [docs/migrate/detox.mdx](docs/migrate/detox.mdx)
- [docs/migrate/index.mdx](docs/migrate/index.mdx)
- [docs/migrate/maestro.mdx](docs/migrate/maestro.mdx)
- [docs/migrate/selenium.mdx](docs/migrate/selenium.mdx)
- [docs/migrate/testerarmy.mdx](docs/migrate/testerarmy.mdx)
- [docs/page-object-model.mdx](docs/page-object-model.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)

</details>



## Purpose and Scope
This document outlines the systematic process for migrating existing end-to-end test suites from third-party testing frameworks (Playwright, Cypress, Selenium, Detox, Maestro, Appium, and TesterArmy) to `e2e`. It details the configuration translation rules, API mapping strategies, command translations, and the integration of model-driven agent steps (`agent.act`, `agent.assert`) alongside deterministic locators (`screen.getBy*`) `[docs/migrate/index.mdx:7-10](), [docs/core-concepts.mdx:10-15]()`.

Sources: `[docs/migrate/index.mdx:7-10]`, `[docs/core-concepts.mdx:10-15]()`

---

## 1. Configuration and Project Setup Mapping

Migrating a project begins with translating the legacy test runner configuration file (`cypress.config.ts`, `.detoxrc.js`, Maestro YAML configurations, or Appium capability sets) into the unified `E2EConfig` interface exported in `e2e.config.ts` `[docs/quickstart.mdx:82-90](), [docs/migrate/cypress.mdx:41-51]()`.

### Configuration Target Structure
- **Web Targets**: Base URLs, dev server command hooks, and test ID attribute configurations (`web({ testIdAttribute: 'data-cy' })`) map directly to target definitions `[docs/quickstart.mdx:87-90](), [docs/migrate/cypress.mdx:43-46]()`.
- **Mobile Targets**: Device types, application paths (`appPath`), and bundle identifiers (`bundleId`) map to mobile engine declarations (`mobile({ platform, device })`) `[docs/migrate/detox.mdx:40-50](), [docs/migrate/appium.mdx:63-81]()`.

```ts
import type { E2EConfig } from 'e2e';
import { web } from '@e2e-dev/web';
import { mobile } from '@e2e-dev/mobile';

export default {
  targets: [
    {
      engine: web({ testIdAttribute: 'data-cy' }),
      app: { url: 'http://localhost:3000' },
    },
  ],
} satisfies E2EConfig;
```
`[docs/quickstart.mdx:82-90](), [docs/migrate/cypress.mdx:53-63]()`

Sources: `[docs/quickstart.mdx:82-90]`, `[docs/migrate/cypress.mdx:41-63]`, `[docs/migrate/detox.mdx:40-50]`, `[docs/migrate/appium.mdx:63-81]()`

---

## 2. Migration Architecture & Step Execution Workflow

The following diagram bridges the natural language space of legacy YAML/scripted flows and external runner calls to the internal `e2e` code entity architecture (`E2EConfig`, `MobileEngine`/`WebEngine`, and `AgentExecutor`).

Title: "Migration Workflow to Code Entities"
```mermaid
graph TD
    LegacyFlow["Legacy YAML/Scripted Test"] -->|npx e2e init| InitWizard[ConfigScaffolder]
    InitWizard --> E2EConfig["E2EConfig (e2e.config.ts)"]
    
    E2EConfig --> TargetResolution{Engine Selector}
    TargetResolution -->|Web Target| WebEngine["WebEngine (@e2e-dev/web)"]
    TargetResolution -->|Mobile Target| MobileEngine["MobileEngine (@e2e-dev/mobile)"]
    
    WebEngine --> TestRunner["Test Registry & Runner"]
    MobileEngine --> TestRunner
    
    TestRunner --> AgentLoop["Agent Subsystem (agent.act)"]
    TestRunner --> LocatorEngine["Deterministic Locators (screen.getByTestId)"]
```
`[docs/quickstart.mdx:15-18](), [docs/core-concepts.mdx:10-15](), [docs/migrate/maestro.mdx:14-20]()`

Sources: `[docs/quickstart.mdx:15-18]`, `[docs/core-concepts.mdx:10-15]`, `[docs/migrate/maestro.mdx:14-20]`

---

## 3. Command and Selector Mapping Reference

Legacy framework API calls map to asynchronous TypeScript functions using `screen` queries, locator actions, and expect assertions.

### Selector Strategy Equivalencies
- **Test IDs**: `cy.get('[data-cy=x]')`, `element(by.id('x'))`, and `By.id('x')` translate to `screen.getByTestId('x')` `[docs/migrate/cypress.mdx:102-102](), [docs/migrate/detox.mdx:115-115](), [docs/migrate/selenium.mdx:90-90]()`.
- **Text Queries**: Exact and partial matches map to `screen.getByText('text', { exact: false })` or `screen.getByRole()` `[docs/migrate/cypress.mdx:104-105]`, `[docs/migrate/selenium.mdx:92-92]()`.
- **Chained Elements**: `.find()` and `.within()` map to nested locator queries like `row.getByRole(...)` `[docs/migrate/cypress.mdx:106-106]()`.

### Action and Assertion Mapping
- **Clicks & Taps**: `.click()` and `.tap()` translate to `.tap()` on locators `[docs/migrate/cypress.mdx:108-108]`, `[docs/migrate/selenium.mdx:96-96]()`.
- **Text Input**: `.type()` and `sendKeys()` translate to `.fill()` (which replaces content) or `.press()` for control keys `[docs/migrate/cypress.mdx:109-110]`, `[docs/migrate/selenium.mdx:97-98]()`.
- **Timeouts & Waits**: Implicit waits and custom timeouts translate to retry-capable assertions like `await expect(locator).toBeVisible()` or explicit timeout arguments `[docs/migrate/selenium.mdx:48-48]`, `[docs/migrate/cypress.mdx:130-130]()`.

Sources: `[docs/migrate/cypress.mdx:99-130]`, `[docs/migrate/detox.mdx:113-126]`, `[docs/migrate/selenium.mdx:86-113]`

---

## 4. Incremental Suite Migration Topology

When migrating large test suites, keeping the old runner active alongside `e2e` ensures continuous integration stability. The diagram below illustrates workspace topology and file collection rules.

Title: "Incremental Suite Migration Topology"
```mermaid
graph TD
    Workspace["Repository Root (pnpm-workspace.yaml)"] --> LegacyDir["Legacy Test Suite (Cypress/Detox/Selenium)"]
    Workspace --> E2EDir["e2e Test Root (tests/)"]
    
    E2EDir --> ConfigFile["Config Entity: E2EConfig (e2e.config.ts)"]
    E2EDir --> SpecFiles["Test Collection: tests/**/*.e2e.ts"]
    
    ConfigFile --> WorkerScheduler["Scheduler & Collection Engine"]
    SpecFiles --> WorkerScheduler
    
    WorkerScheduler --> ExecutionEngine["TestRegistry & Execution Engine"]
```
`[docs/migrate/index.mdx:10-11]`, `[docs/migrate/cypress.mdx:19-25]`, `[docs/core-concepts.mdx:168-175]()`

Sources: `[docs/migrate/index.mdx:10-11]`, `[docs/migrate/cypress.mdx:19-25]`, `[docs/core-concepts.mdx:168-175]`

---

## 5. Runner-Specific Migration Summaries

### Playwright / Cypress / Selenium (Web)
- **Playwright**: Direct mapping from `page` to `browser` and `screen` fixtures. Config options map to `E2EConfig` `[docs/migrate/index.mdx:15-23]()`.
- **Cypress**: Command chains are flattened into async/await syntax. `data-cy` attributes integrate via `web({ testIdAttribute: 'data-cy' })` `[docs/migrate/cypress.mdx:24-30]()`.
- **Selenium**: WebDriver object patterns map to TypeScript page objects and fixtures `[docs/migrate/selenium.mdx:25-35]()`.

### Detox / Maestro / Appium (Mobile)
- **Detox**: Binary paths and bundle IDs configure the target, while testIDs (`getByTestId`) operate natively through agent-device `[docs/migrate/detox.mdx:24-27]()`.
- **Maestro**: YAML flows are rewritten into `.e2e.ts` files using `app.open()` and `agent.act` for complex interactions `[docs/migrate/maestro.mdx:25-28]()`.
- **Appium**: Eliminates the Appium server daemon entirely, mapping WebDriverIO/Appium capabilities directly to `@e2e-dev/mobile` targets `[docs/migrate/appium.mdx:23-28]()`.

### TesterArmy
- **TesterArmy**: Saved test suites retrieved via the TesterArmy MCP server are refactored into repository-native TypeScript tests (`agent.act`, `agent.assert`, and setup sessions) `[docs/migrate/testerarmy.mdx:23-28]()`.

Sources: `[docs/migrate/index.mdx:15-36]`, `[docs/migrate/cypress.mdx:24-30]`, `[docs/migrate/detox.mdx:24-27]`, `[docs/migrate/maestro.mdx:25-28]`, `[docs/migrate/appium.mdx:23-28]`, `[docs/migrate/testerarmy.mdx:23-28]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/boot-newest-shut-down.md](.changeset/boot-newest-shut-down.md)
- [.changeset/dismiss-keyboard-jsdoc.md](.changeset/dismiss-keyboard-jsdoc.md)
- [docs/executors.mdx](docs/executors.mdx)
- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/mobile.mdx](docs/mobile.mdx)
- [docs/reference/agent.mdx](docs/reference/agent.mdx)
- [docs/reference/config.mdx](docs/reference/config.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/errors.mdx](docs/reference/errors.mdx)
- [docs/reference/mobile.mdx](docs/reference/mobile.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [packages/e2e/src/agent/action-names.ts](packages/e2e/src/agent/action-names.ts)
- [packages/e2e/src/agent/primitives.ts](packages/e2e/src/agent/primitives.ts)
- [packages/e2e/src/config/resolve.ts](packages/e2e/src/config/resolve.ts)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/integration/agent-policy.test.ts](packages/e2e/tests/integration/agent-policy.test.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [packages/e2e/tests/unit/agent-grammar-tools.test.ts](packages/e2e/tests/unit/agent-grammar-tools.test.ts)
- [packages/e2e/tests/unit/config.test.ts](packages/e2e/tests/unit/config.test.ts)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/src/device.ts](packages/mobile/src/device.ts)
- [packages/mobile/src/options.ts](packages/mobile/src/options.ts)
- [packages/mobile/src/pool.ts](packages/mobile/src/pool.ts)
- [packages/mobile/src/surface.ts](packages/mobile/src/surface.ts)
- [packages/mobile/tests/unit/engine.test.ts](packages/mobile/tests/unit/engine.test.ts)
- [packages/mobile/tests/unit/provider.test.ts](packages/mobile/tests/unit/provider.test.ts)
- [plugins/e2e/skills/e2e/references/agent.md](plugins/e2e/skills/e2e/references/agent.md)
- [plugins/e2e/skills/e2e/references/debugging.md](plugins/e2e/skills/e2e/references/debugging.md)
- [plugins/e2e/skills/e2e/references/setup.md](plugins/e2e/skills/e2e/references/setup.md)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/agent.md](skills/e2e/references/agent.md)
- [skills/e2e/references/debugging.md](skills/e2e/references/debugging.md)
- [skills/e2e/references/setup.md](skills/e2e/references/setup.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



### Purpose and Scope
This wiki page provides formal technical definitions for core terminology, architectural primitives, and subsystem abstractions used across the `e2e` codebase. Each entry details its runtime role, data flow mechanics, and exact code pointers within the repository.

Sources: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-50](), `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-30]()

---

## 1. Architectural Primitives: Target, Engine, and Surface

### Target
A **Target** represents a fully specified testing destination declared in `e2e.config.ts`. It binds a specific test target environment—such as a web URL or native mobile app binary—with a driver engine instance (`Target`, `E2EConfig`).

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-40](), `docs/reference/config.mdx` [docs/reference/config.mdx:30-65]()

### Engine
An **Engine** is a concrete platform adapter module (e.g., `@e2e-dev/web` or `@e2e-dev/mobile`) conforming to the Engine Service Provider Interface (SPI). It translates framework-agnostic actions (`tap`, `fill`, `observe`, `locate`) into platform-specific CDP or agent-device calls via an `EngineHandle` interface.

* **Code Pointers**: `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:1-60](), `packages/mobile/src/engine.ts` [packages/mobile/src/engine.ts:1-50]()

### Surface
A **Surface** is the active runtime session encapsulation created by an engine for a worker execution context. For web, it maps to a browser context/page; for mobile, it represents a specific simulator/emulator session driven via the `agent-device` client, managing observation ID spaces and screenshot counters.

* **Code Pointers**: `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50](), `packages/mobile/tests/unit/engine.test.ts` [packages/mobile/tests/unit/engine.test.ts:1-40]()

Sources: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-40](), `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:1-60](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50]()

---

## 2. Agent & Grammar Subsystem

### Grammar Tools
**Grammar Tools** (`createGrammarTools`) are the generated runtime tool definitions exposed to the AI language model during an `agent.act` step. They restrict model output to valid engine primitives (e.g., `tap`, `type`, `scroll`, `observe`) combined with strict argument schemas.

* **Code Pointers**: `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-50](), `packages/e2e/tests/unit/agent-grammar-tools.test.ts` [packages/e2e/tests/unit/agent-grammar-tools.test.ts:1-45]()

### Verdict
A **Verdict** is the terminal evaluation outcome returned by an agent judgment step (`assert`, `waitFor`, `extract`). It encapsulates success/failure states, reasonings, and blocked diagnostics mapped to specific `AgentError` error codes.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:140-181](), `docs/reference/errors.mdx` [docs/reference/errors.mdx:60-90]()

### Step Kinds
**Step Kinds** categorize high-level or atomic operations executed within test flows. The primary agent step kinds include `act` (goal-driven multi-action loops), `assert` (immediate visual/semantic judgments), `waitFor` (polled condition checks), and `extract` (structured data extraction via schemas).

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:100-150](), `skills/e2e/references/agent.md` [skills/e2e/references/agent.md:1-50]()

### Semantic Node
A **Semantic Node** (`SemanticNode`) is a normalized representation of a UI element tree captured from an engine observation. It abstracts underlying DOM nodes or accessibility elements into a standard schema containing roles, names, bounding boxes, and states.

* **Code Pointers**: `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:100-150](), `packages/mobile/src/nodes.ts` [packages/mobile/src/nodes.ts:1-40]()

Sources: `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-50](), `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:100-150](), `docs/reference/errors.mdx` [docs/reference/errors.mdx:60-90]()

---

## 3. Execution & Storage Primitives

### Replay Cache
The **Replay Cache** persists successful model action sequences and traces (`RecordedAction`, `ActionTrace`). During subsequent test runs, deterministic steps bypass LLM execution by replaying cached tool interactions, speeding up execution and stabilizing test suites.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:5-40](), `skills/e2e/references/agent.md` [skills/e2e/references/agent.md:100-150]()

### Secret Handle
A **Secret Handle** (`Secret`) represents sensitive configuration values (passwords, API tokens) injected at execution time. Secrets are redacted from transcripts, logs, and prompt payloads, reaching actions/judgments strictly by reference name.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-35](), `docs/reference/errors.mdx` [docs/reference/errors.mdx:90-110]()

### Unique (`unique()`)
`unique()` generates deterministic or randomized unique string identifiers used in test parameters. It ensures data isolation across parallel test runs while maintaining compatibility with replay cache lookups.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-15](), `packages/e2e/tests/types/sdk-types.ts` [packages/e2e/tests/types/sdk-types.ts:1-20]()

### Settle Window
The **Settle Window** is a configured time buffer (in milliseconds) or heuristic check executed after an action where the engine pauses to allow animations, network requests, and layout reflows to stabilize prior to capturing a new semantic observation snapshot.

* **Code Pointers**: `docs/reference/mobile.mdx` [docs/reference/mobile.mdx:80-110](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50]()

### Event Spine
The **Event Spine** is the internal run orchestration pipeline (`RunEvent`) that broadcasts lifecycle updates, step telemetry, action invocations, and failures across workers, reporters, and live debugging windows.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:10-25](), `packages/e2e/tests/types/sdk-types.ts` [packages/e2e/tests/types/sdk-types.ts:100-130]()

### Slot Binding
A **Slot Binding** (`SlotBinding`) maps concurrent worker execution slots to specific physical or virtual device instances (e.g., individual iOS simulators or emulator ports) within a `DevicePool`.

* **Code Pointers**: `packages/mobile/src/bindings.ts` [packages/mobile/src/bindings.ts:1-35](), `packages/mobile/src/pool.ts` [packages/mobile/src/pool.ts:1-50]()

Sources: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-40](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50](), `packages/mobile/src/bindings.ts` [packages/mobile/src/bindings.ts:1-35]()

---

## 4. Architecture & Space Bridge Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Agent Act Flow)
This diagram maps high-level human/agent intent strings down to internal grammar generation, engine execution, and semantic tree projection.

```mermaid
graph TD
  NL[""NaturalLanguageGoal: agent.act('add a todo')"" -->|Parses via| GT[""createGrammarTools() in primitives.ts""]
  GT -->|Dispatches Tool| EE[""EngineHandle / Engine SPI in contract.ts""]
  EE -->|Drives Platform| SF[""Surface Session in surface.ts""]
  SF -->|Captures Snapshot| SN[""SemanticNode Tree Structure""]
```
Sources: `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-30](), `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:1-50](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50]()

### Diagram 2: Configuration to Runtime Execution Mapping
This diagram links static configuration entries (`E2EConfig`) to active worker slot allocation and runner scheduling entities.

```mermaid
graph TD
  CFG[""E2EConfig in e2e.config.ts""] -->|Defines Targets| TGT[""Target Definition Array""]
  TGT -->|Spawns Worker| SB[""SlotBinding in bindings.ts""]
  SB -->|Leases Device/Browser| DP[""DevicePool in pool.ts""]
  DP -->|Instantiates| SRF[""Surface & Engine SPI Runtime""]
```
Sources: `docs/reference/config.mdx` [docs/reference/config.mdx:15-40](), `packages/mobile/src/bindings.ts` [packages/mobile/src/bindings.ts:1-30](), `packages/mobile/src/pool.ts` [packages/mobile/src/pool.ts:1-40]()