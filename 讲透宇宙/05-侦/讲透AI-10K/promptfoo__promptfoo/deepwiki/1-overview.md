<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nvmrc](.nvmrc)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [code-scan-action/.github/workflows/test-scan.yml](code-scan-action/.github/workflows/test-scan.yml)
- [code-scan-action/CHANGELOG.md](code-scan-action/CHANGELOG.md)
- [code-scan-action/package-lock.json](code-scan-action/package-lock.json)
- [code-scan-action/package.json](code-scan-action/package.json)
- [code-scan-action/tsconfig.json](code-scan-action/tsconfig.json)
- [examples/getting-started/README.md](examples/getting-started/README.md)
- [examples/getting-started/promptfooconfig.yaml](examples/getting-started/promptfooconfig.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/promptfoo/skills/promptfoo-provider-setup/scripts/openapi-operation-to-config.mjs](plugins/promptfoo/skills/promptfoo-provider-setup/scripts/openapi-operation-to-config.mjs)
- [renovate.json](renovate.json)
- [scripts/generateCitation.ts](scripts/generateCitation.ts)
- [site/docs/configuration/expected-outputs/deterministic.md](site/docs/configuration/expected-outputs/deterministic.md)
- [site/docs/configuration/expected-outputs/index.md](site/docs/configuration/expected-outputs/index.md)
- [site/docs/configuration/reference.md](site/docs/configuration/reference.md)
- [site/docs/getting-started.md](site/docs/getting-started.md)
- [site/docs/installation.md](site/docs/installation.md)
- [site/docs/integrations/github-action.md](site/docs/integrations/github-action.md)
- [site/docs/integrations/looper.md](site/docs/integrations/looper.md)
- [site/docs/integrations/sonarqube.md](site/docs/integrations/sonarqube.md)
- [site/docs/usage/command-line.md](site/docs/usage/command-line.md)
- [site/package.json](site/package.json)
- [site/src/utils/yaml.test.ts](site/src/utils/yaml.test.ts)
- [site/src/utils/yaml.ts](site/src/utils/yaml.ts)
- [site/static/img/cl-provider-override.png](site/static/img/cl-provider-override.png)
- [site/static/img/docs/custom-example-view.png](site/static/img/docs/custom-example-view.png)
- [site/static/img/docs/eval-setup.png](site/static/img/docs/eval-setup.png)
- [site/static/img/docs/github-action-redteam.png](site/static/img/docs/github-action-redteam.png)
- [site/static/img/docs/self-grading.gif](site/static/img/docs/self-grading.gif)
- [src/app/package.json](src/app/package.json)
- [src/app/src/pages/eval-creator/components/AssertsForm.tsx](src/app/src/pages/eval-creator/components/AssertsForm.tsx)
- [src/assertions/index.ts](src/assertions/index.ts)
- [src/commands/eval.ts](src/commands/eval.ts)
- [src/evaluator.ts](src/evaluator.ts)
- [src/index.ts](src/index.ts)
- [src/main.ts](src/main.ts)
- [src/types/index.ts](src/types/index.ts)
- [test/index.test.ts](test/index.test.ts)
- [test/package-manifests.test.ts](test/package-manifests.test.ts)
- [test/smoke/filters-and-flags.test.ts](test/smoke/filters-and-flags.test.ts)
- [test/types/index.test.ts](test/types/index.test.ts)
- [test/util/yamlLoad.test.ts](test/util/yamlLoad.test.ts)

</details>



This page introduces the promptfoo repository as a whole: what it does, how its major subsystems relate, and the entry points available to users. For details on any specific subsystem, follow the links to the relevant child pages throughout this document.

---

## What is promptfoo?

promptfoo is an open-source **LLM evaluation and red-teaming toolkit** (MIT license, version 0.122.2). It provides a CLI, a Node.js library, and a local web UI for:

- Running structured test suites against LLM prompts, agents, and RAG pipelines.
- Comparing responses across multiple providers side-by-side.
- Performing automated red-team scans to find security and safety vulnerabilities.
- Integrating evaluations into CI/CD pipelines.
- Reviewing pull requests for LLM-related security issues via code scanning.

> From `CITATION.cff`: *"LLM evaluation and testing toolkit for prompts, agents, and RAGs. Supports redteaming, pentesting, and vulnerability scanning for LLMs. Compare performance across various models (GPT, Claude, Gemini, Llama, etc.). Features declarative configs, CLI, and CI/CD integration."*

Sources: [README.md:1-97](), [CITATION.cff:1-21](), [package.json:1-5]()

---

## Monorepo Layout

The repository is a Node.js workspace monorepo with primary packages for the core engine, the web application, and documentation.

| Directory | Package name | Purpose |
|-----------|-------------|---------|
| `/` (root) | `promptfoo` | CLI binary, TypeScript library, evaluation engine, provider integrations, red team system |
| `src/app` | `app` | React/Vite web application (results viewer, red team setup wizard, reports) |
| `site` | `promptfoo-docs` | Docusaurus documentation site |

The root package exposes two entry points:

- **CLI binary**: `dist/src/entrypoint.js` (invoked as `promptfoo` or `pf`) [package.json:51-54]()
- **Node.js library**: `dist/src/index.js` / `dist/src/index.cjs` (imported as `promptfoo`) [package.json:12-18]()

For details on the monorepo structure and entry points, see [Monorepo Architecture](#1.1). For information on building from source, see [Dependencies and Build System](#1.2).

Sources: [package.json:29-32](), [src/app/package.json:1-6](), [site/package.json:1-4]()

---

## Major Subsystems

**System interaction diagram:**

```mermaid
flowchart TD
  user["User / CI System"]

  subgraph "EntryPoints"
    cli["CLI (src/main.ts)"]
    lib["Library API (src/index.ts)"]
    webui["Web UI (src/app)"]
  end

  subgraph "CoreEngine"
    eval["Evaluator (src/evaluator.ts)"]
    config["Config Loader (src/util/config/load.ts)"]
    assertions["Assertion Engine (src/assertions/index.ts)"]
    db["Drizzle ORM (src/models/eval.ts)"]
  end

  subgraph "Providers"
    provregistry["providerRegistry (src/providers/providerRegistry.ts)"]
    openai["OpenAiChatCompletionProvider"]
    anthropic["AnthropicChatCompletionProvider"]
    bedrock["AwsBedrockGenericProvider"]
    http["HttpProvider"]
    python["PythonProvider"]
  end

  subgraph "RedTeam"
    rtengine["Red Team Engine (src/redteam)"]
    plugins["RedteamPluginBase"]
    strategies["RedteamStrategy"]
    attackproviders["RedteamIterativeProvider"]
  end

  subgraph "WebAndSharing"
    server["Express Server (src/server/index.ts)"]
    share["Share (src/share.ts)"]
    cloud["CloudConfig (src/globalConfig/cloud.ts)"]
  end

  user --> cli
  user --> lib
  user --> webui

  cli --> eval
  lib --> eval
  webui --> server

  eval --> config
  eval --> assertions
  eval --> provregistry
  eval --> db

  provregistry --> openai
  provregistry --> anthropic
  provregistry --> bedrock
  provregistry --> http
  provregistry --> python

  rtengine --> eval
  rtengine --> plugins
  rtengine --> strategies
  rtengine --> attackproviders

  server --> eval
  server --> db
  server --> share
  share --> cloud
```

Sources: [package.json:12-18](), [src/app/package.json:8-21](), [src/main.ts:1-148]()

---

The table below maps each subsystem to its wiki page and primary source location.

| Subsystem | Description | Key Files | Wiki Page |
|-----------|-------------|-----------|-----------|
| Core Evaluation Engine | Runs test suites: renders prompts, calls providers, executes assertions | `src/evaluator.ts` | [Core Evaluation System](#2) |
| Test Suite & Config | Loads and validates `promptfooconfig.yaml`; merges configs | `src/util/config/`, `src/types/index.ts` | [Test Suite and Configuration](#2.2) |
| Assertions & Grading | Deterministic and model-graded assertion types | `src/assertions/` | [Assertions and Grading](#2.3) |
| Data Persistence | SQLite via Drizzle ORM; `Eval` and `EvalResult` models | `src/models/eval.ts`, `src/migrate.ts` | [Data Models and Persistence](#2.4) |
| Provider System | `ApiProvider` abstraction + integrations for major LLM providers | `src/providers/` | [Provider System](#3) |
| CLI | `Commander.js`-based CLI; `promptfoo` and `pf` commands | `src/main.ts` | [CLI System](#4) |
| Red Team System | Adversarial test generation, plugins, and iterative attack providers | `src/redteam/` | [Red Team System](#5) |
| Web Interface | React frontend + Express 5 + Socket.IO backend | `src/app/`, `src/server/` | [Web Interface](#6) |
| Sharing & Cloud | Chunked upload to cloud, shareable URLs, and authentication | `src/share.ts`, `src/globalConfig/cloud.ts` | [Sharing and Cloud Integration](#7) |

---

## User Interaction Modes

promptfoo can be used in three primary ways:

### 1. CLI

The CLI is the most common interface, providing commands for evaluation, red-teaming, and result management.

```sh
promptfoo eval                  # Run standard evaluation
promptfoo redteam run           # Run adversarial scan
promptfoo view                  # Open the local web results viewer
promptfoo mcp                   # Start Model Context Protocol server
```

The CLI entry point is defined in `package.json` pointing to the built `dist/src/entrypoint.js` [package.json:51-54](). Command registration is handled in `src/main.ts` [src/main.ts:71-137]().

Sources: [package.json:51-54](), [README.md:42-48](), [src/main.ts:71-137]()

### 2. Node.js Library

The package can be imported into TypeScript/JavaScript projects to programmatically run evaluations.

```ts
import { evaluate } from 'promptfoo';

const result = await evaluate({
  prompts: ['Rephrase this: {{text}}'],
  providers: ['openai:gpt-4o'],
  tests: [{ vars: { text: 'Hello world' } }],
});
```

The library entry point is `src/index.ts` (via `dist/src/index.js`) [package.json:12-18]().

Sources: [package.json:12-18](), [src/index.ts:1-10]()

### 3. Web UI

A local React application launched by `promptfoo view`. It connects to an Express server (`src/server/index.ts`) and uses Socket.IO for real-time progress updates during evaluations.

Sources: [src/app/package.json:1-10](), [package.json:87-88](), [src/main.ts:91]()

---

## Core Evaluation Flow

**High-level evaluation lifecycle:**

```mermaid
sequenceDiagram
  participant "CLI/Lib" as caller
  participant "evaluate()" as evaluator
  participant "loadApiProviders()" as providers
  participant "runEval()" as runEval
  participant "runAssertions()" as assertions
  participant "Eval Model" as db

  caller->>evaluator: "evaluate(testSuite, options)"
  evaluator->>providers: "resolve provider strings to ApiProvider instances"
  providers-->>evaluator: "ApiProvider[]"
  evaluator->>db: "initialize Eval record"
  loop "for each (prompt × provider × test)"
    evaluator->>runEval: "runEval()"
    runEval->>providers: "provider.callApi(renderedPrompt)"
    providers-->>runEval: "ProviderResponse"
    runEval->>assertions: "runAssertions(response)"
    assertions-->>runEval: "GradingResult"
    runEval-->>evaluator: "EvaluateResult"
  end
  evaluator->>db: "persist all results"
  evaluator-->>caller: "EvaluateSummary"
```

Sources: [src/evaluator.ts:1-136](), [src/node/doEval.ts:1-50](), [src/assertions/index.ts:1-15]()

---

## Key Code Entities at a Glance

**Core type and class map:**

```mermaid
classDiagram
  class "TestSuite" {
    +providers ApiProvider[]
    +prompts Prompt[]
    +tests TestCase[]
    +defaultTest TestCase
  }
  class "Eval" {
    +id string
    +create(config, prompts)
    +addResult(result)
  }
  class "ApiProvider" {
    <<interface>>
    +id() string
    +callApi(prompt, context) ProviderResponse
  }
  class "Evaluator" {
    +evaluate(testSuite, options)
    +runEval(options)
  }
  class "RedteamPluginBase" {
    <<abstract>>
    +getTests(count)
  }
  class "RedteamGraderBase" {
    <<abstract>>
    +getResult(prompt, output, test)
  }

  Evaluator --> TestSuite : "processes"
  Evaluator --> Eval : "persists to"
  TestSuite "1" --> "*" ApiProvider : "uses"
  RedteamPluginBase ..> "TestCase" : "generates"
```

Sources: [src/types/index.ts:1-209](), [src/evaluator.ts:175-179](), [src/types/providers.ts:1-44]()

---

## Technology Stack Summary

| Layer | Technology |
|-------|-----------|
| Runtime | Node.js `>=22.22.0` [package.json:49-50]() |
| Language | TypeScript 7.x [package.json:153]() |
| Build | `tsdown` + `tsc` [package.json:63]() |
| Database | SQLite via `drizzle-orm` [package.json:53]() |
| CLI framework | `commander` 14 [package.json:45]() |
| Web Server | `express` 5 + `socket.io` [package.json:55, 88]() |
| Frontend | React 19, Vite 8, Zustand 5, Radix UI [src/app/package.json:60, 75, 77, 80-96]() |
| Documentation | Docusaurus 3 [site/package.json:28]() |

Sources: [package.json:1-162](), [src/app/package.json:1-100](), [site/package.json:1-97]()

---

