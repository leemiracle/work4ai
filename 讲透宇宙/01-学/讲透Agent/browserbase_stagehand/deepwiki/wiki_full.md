# Page: Introduction to Stagehand

# Introduction to Stagehand

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [packages/evals/framework/benchHarness.ts](packages/evals/framework/benchHarness.ts)
- [packages/evals/lib/AISdkClientWrapped.ts](packages/evals/lib/AISdkClientWrapped.ts)
- [packages/evals/package.json](packages/evals/package.json)
- [packages/evals/tests/framework/benchHarness.test.ts](packages/evals/tests/framework/benchHarness.test.ts)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This page introduces the Stagehand repository, its purpose as an AI-powered browser automation SDK, and provides a high-level overview of its v4 architecture, multi-language support, and key capabilities [README.md:11-14](). 

Sources: [README.md:11-14]()

## What is Stagehand?

Stagehand is an AI-powered browser automation SDK that enables developers to control web browsers using a combination of natural language and deterministic code [README.md:11-14](). Built and maintained by Browserbase [README.md:11-40](), it bridges the gap between brittle low-level automation tools like Playwright and unpredictable pure AI browser agents [README.md:11-14](). Stagehand v4 introduces a **protocol-first architecture** that provides first-class, feature-parity SDKs across **TypeScript**, **Python**, and **Go** [README.md:11-14]().

Stagehand provides an interface tailored for how browser agents operate. It combines familiar Playwright-style APIs with self-healing AI primitives (`act`, `extract`, `observe`), agent-optimized page context, and native support for complex DOM structures [README.md:54-89](). The framework shifts from pure agent-centric execution to code-centric orchestration, allowing AI capabilities to be used precisely as tools within robust scripts [README.md:54-89]().

| Primitive     | Purpose                                                      | Code Entity / Usage                                     |
|---------------|--------------------------------------------------------------|--------------------------------------------------------|
| `act()`       | Execute actions using natural language instructions          | `stagehand.act()` [README.md:74]() / `client.Act()` [README.md:155-166]()  |
| `extract()`   | Pull structured data validated by schemas (Zod, Pydantic, Go Structs) | `stagehand.extract()` [README.md:78]() / `stagehand.Extract[T]()` [README.md:155-166]() |
| `observe()`   | Discover interactive elements and available actions on a page | `stagehand.observe()` [README.md:68]() / `client.Observe()` [README.md:155-166]() |

These AI primitives complement Playwright-style APIs such as `page.goto()`, `page.click()`, `page.locator()`, and `page.screenshot()`, giving precise control when zero inference is preferred [README.md:64-75]().

Sources: [README.md:11-89,155-166]()

## Architecture Overview

Stagehand v4 employs a **protocol-first design** where a shared JSON schema (`stagehand.v4.json`) defines the API surface and data models across languages [turbo.json:15-18](). This schema drives:

- **Cross-language SDK parity**: TypeScript, Python, and Go SDKs are generated and maintained from the same protocol, ensuring feature completeness and consistency [package.json:28-29]().
- **In-browser runtime**: The Stagehand extension houses the runtime next to the web page, minimizing latency via direct communication over the Chrome DevTools Protocol (CDP) [turbo.json:19-27]().
- **AI model abstraction**: A pluggable model gateway enables integrating various LLM providers with unified configuration [packages/evals/lib/AISdkClientWrapped.ts:41-61]().

This layered design orchestrates natural language input from users or agents, translates intent into structured commands/actions, and drives reliable browser control with self-healing and caching capabilities [README.md:54-89]().

### Diagram: Natural Language Space to Code Entity Space (Runtime Architecture)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd["\"click the stagehand repo\""]
        UserSchema["\"Data_Schema (z.object / Pydantic / Struct)\""]
    end

    subgraph "SDK_Layer"
        Stagehand["\"Stagehand.create()\""]
        ModelGateway["\"ModelConfig / AISdkClient\""]
        BrowserFactory["\"localBrowser.launch() / stagehand.LaunchLocalBrowser()\""]
    end

    subgraph "Code_Entity_Space"
        Protocol["\"stagehand.v4.json\""]
        Extension["\"packages/extension\""]
        Understudy["\"Understudy_Abstraction\""]
        CDP["\"Chrome_DevTools_Protocol\""]
    end

    UserCmd --> Stagehand
    UserSchema --> Stagehand
    Stagehand --> ModelGateway
    Stagehand --> BrowserFactory
    
    Stagehand --> Protocol
    Protocol --> Extension
    Extension --> Understudy
    Understudy --> CDP
```

This diagram illustrates the flow from high-level natural language instructions and schemas into the SDK layer invoking models and browser factories which then interact with lower-level protocol, extension, and CDP layers to enact the browser automation.

Sources: [README.md:54-89](), [turbo.json:15-27](), [packages/evals/lib/AISdkClientWrapped.ts:41-61]()

### Diagram: Natural Language Space to Code Entity Space (Protocol Generation & SDK Parity)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLCommand["\"Natural Language Prompt / Instruction\""]
        DataModel["\"Type Definition (Zod / Pydantic / Go Struct)\""]
    end

    subgraph "Protocol_Space"
        V4Schema["\"stagehand.v4.json Schema Definition\""]
    end

    subgraph "Code_Entity_Space"
        TS_SDK["\"@browserbasehq/stagehand (packages/sdk-ts)\""]
        Py_SDK["\"stagehand Python SDK (packages/sdk-python)\""]
        Go_SDK["\"stagehand Go SDK (packages/sdk-go)\""]
        GenScript["\"Codegen Pipeline\""]
    end

    NLCommand --> TS_SDK
    NLCommand --> Py_SDK
    NLCommand --> Go_SDK
    DataModel --> TS_SDK
    DataModel --> Py_SDK
    DataModel --> Go_SDK

    V4Schema --> GenScript
    GenScript --> Py_SDK
    GenScript --> Go_SDK
```

This diagram captures how the shared protocol schema underpins the code generation pipeline that produces the SDKs in all supported languages, enabling consistent multi-language support driven by the same core definitions.

Sources: [package.json:16-31](), [turbo.json:15-123](), [packages/sdk-python/pyproject.toml:1-14]()

## 1.1 Monorepo Structure and Packages

Stagehand is organized as a workspace monorepo orchestrated via Turbo and pnpm, encompassing packages under `packages/*` and `packages/integrations/*` [pnpm-workspace.yaml:1-4](), [package.json:16-31](). Key components include core SDKs, the browser extension runtime, the shared protocol contract, the CLI utility, evaluation harnesses, and agent integrations [turbo.json:15-101]().

For detailed structure, package roles, and workspace management, see [Monorepo Structure and Packages](#1.1).

Sources: [pnpm-workspace.yaml:1-4](), [package.json:16-31](), [turbo.json:15-101]()

## 1.2 Installation and Quick Start

Stagehand supports installation across TypeScript, Python, and Go SDKs [README.md:54-198](). Initialization involves launching a browser handle via factories like `localBrowser.launch()` or `browserbase.launch()`, followed by instantiating the `Stagehand` client via `Stagehand.create()` [README.md:54-89]().

For installation instructions, environment setup, and quickstart guides, see [Installation and Quick Start](#1.2).

Sources: [README.md:54-198]()

## 1.3 Example Workflows (packages/examples)

Stagehand provides comprehensive example workflows under `packages/examples`, showcasing how to combine AI primitives with deterministic page navigation and data extraction [README.md:54-89]().

For documentation on shared test harnesses, individual example workflows, and execution instructions, see [Example Workflows (packages/examples)](#1.3).

Sources: [README.md:54-89]()

---

This page provides a high-level overview of the Stagehand repository, its purpose as an AI-powered browser automation SDK, the architecture principles behind v4, its multi-language SDK support, and its core capabilities [README.md:11-89](). For further technical details, explore the child pages:

- [Monorepo Structure and Packages](#1.1)
- [Installation and Quick Start](#1.2)
- [Example Workflows (packages/examples)](#1.3)

Sources: [README.md:11-89]()

---

# Page: Monorepo Structure and Packages

# Monorepo Structure and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/evals/framework/benchHarness.ts](packages/evals/framework/benchHarness.ts)
- [packages/evals/lib/AISdkClientWrapped.ts](packages/evals/lib/AISdkClientWrapped.ts)
- [packages/evals/package.json](packages/evals/package.json)
- [packages/evals/tests/framework/benchHarness.test.ts](packages/evals/tests/framework/benchHarness.test.ts)
- [packages/examples/package.json](packages/examples/package.json)
- [packages/extension/package.json](packages/extension/package.json)
- [packages/integrations/claude-agent-sdk/package.json](packages/integrations/claude-agent-sdk/package.json)
- [packages/integrations/claude-code/package.json](packages/integrations/claude-code/package.json)
- [packages/integrations/claude-cua-sdk/package.json](packages/integrations/claude-cua-sdk/package.json)
- [packages/integrations/codex-sdk/package.json](packages/integrations/codex-sdk/package.json)
- [packages/integrations/codex/package.json](packages/integrations/codex/package.json)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/cursor-sdk/package.json](packages/integrations/cursor-sdk/package.json)
- [packages/integrations/cursor/package.json](packages/integrations/cursor/package.json)
- [packages/integrations/deepagents-sdk/package.json](packages/integrations/deepagents-sdk/package.json)
- [packages/integrations/eve-sdk/package.json](packages/integrations/eve-sdk/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/pi/package.json](packages/integrations/pi/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



## Introduction and Scope

This page details the organization of the Stagehand monorepo, explaining the role of each package and the underlying infrastructure that enables cross-language support (TypeScript, Python, Go) and cross-platform browser automation. Stagehand v4 is structured as a `pnpm` monorepo orchestrated by `turbo` [package.json:2-17](). It is built upon a protocol-first architecture where a shared JSON-RPC schema defines all browser automation primitives (`act`, `extract`, `observe`), driving strict API parity across the TypeScript reference SDK (`packages/sdk-ts`), Python SDK (`packages/sdk-python`), Go SDK (`packages/sdk-go`), and the in-browser extension runtime (`packages/extension`) [CHANGELOG.md:50-55](). The workspace leverages `pnpm` workspaces for local package linking and centralized dependency management through `pnpm` Catalogs, ensuring consistent dependency versions across all packages [pnpm-workspace.yaml:1-59]().

Sources: [package.json:2-17](), [pnpm-workspace.yaml:1-59](), [CHANGELOG.md:50-55]()

---

## Monorepo Organization and Package Roles

The repository is divided into core runtime protocols, language-specific SDKs, evaluation frameworks, documentation, and agent framework integrations. Below is a summary of the primary packages and their roles:

| Package Path                 | Package Name                              | Role / Description                                                                                   |
|-----------------------------|------------------------------------------|----------------------------------------------------------------------------------------------------|
| `packages/protocol`          | `@browserbasehq/stagehand-protocol`     | Source of truth for the JSON-RPC protocol schema defining all browser automation messages.         |
| `packages/extension`         | `@browserbasehq/stagehand-extension`    | In-browser runtime, including service worker and content scripts, providing the environment for AI-driven automation. |
| `packages/sdk-ts`            | `@browserbasehq/stagehand`               | Primary TypeScript SDK and reference implementation, exporting main API surface for v4.            |
| `packages/sdk-python`        | `stagehand`                              | Python SDK with asyncio support and Pydantic-based models generated from the protocol schema.      |
| `packages/sdk-go`            | `github.com/browserbase/stagehand/packages/sdk-go` | Go SDK with generic extractors, embedded extension assets, and idiomatic Go bindings.              |
| `packages/cli`               | `browse`                                | CLI tool using oclif for local and cloud-based browser automation commands and session management. |
| `packages/evals`             | `@browserbasehq/stagehand-evals`        | Evaluation and benchmarking framework, TUI/CLI, and QA tooling for Stagehand.                       |
| `packages/integrations`      | `@browserbasehq/stagehand-integrations` | Shared facade and common framework adapters for multiple AI agent frameworks (Claude, Mastra, etc.)|
| `packages/docs`              | `@browserbasehq/stagehand-docs`          | Documentation site built using Mintlify, containing all package docs and examples.                  |
| `packages/examples`          | N/A                                     | Collection of example workflows demonstrating usage of the Stagehand SDK in different scenarios.   |

Each package typically depends on the core `stagehand-protocol` for schema definitions and interfaces with the extension runtime, which is the in-browser layer executing automation via a service worker.

Sources: [package.json:18-29](), [pnpm-workspace.yaml:1-4](), [packages/evals/package.json:2-8](), [packages/sdk-ts/package.json:2-3](), [turbo.json:15-28]()

---

## Build System and Turbo Task Graph

Stagehand employs the Turbo build system to efficiently orchestrate builds and tests across all packages. The Turbo configuration (`turbo.json`) defines package dependencies and the order of operations, enabling incremental builds and caching.

### Turbo Task Dependency DAG

Title: "Turbo Task Dependency DAG for Monorepo Builds"
```mermaid
graph TD
    Protocol["@browserbasehq/stagehand-protocol#build"]
    Extension["@browserbasehq/stagehand-extension#build"]
    SdkTs["@browserbasehq/stagehand#build"]
    GenPython["//#generate:python"]
    GenGo["//#generate:go"]
    Integrations["@browserbasehq/stagehand-integrations#build"]
    Evals["@browserbasehq/stagehand-evals#build"]

    Protocol --> Extension
    Protocol --> SdkTs
    Extension --> SdkTs
    Protocol --> GenPython
    Protocol --> GenGo
    Extension --> GenGo
    SdkTs --> Integrations
    SdkTs --> Evals
    Integrations --> Evals
```

- The protocol package must be built first as it produces the central JSON schema and types.
- The extension package depends on the protocol to build the runtime artifacts.
- The TypeScript SDK (`sdk-ts`) depends on both protocol and extension.
- Code generation (`generate:python`, `generate:go`) for Python and Go happens after protocol build, with Go generation also depending on the extension build (for embedding assets).
- Integrations and evaluations build downstream of SDKs.

This DAG enforces ordering for correctness and speed in CI and local development [turbo.json:14-110]().

### Code Generation Pipeline

- **Python SDK Generation**: Python typing and Pydantic models are auto-generated by running `scripts/generate.py` with `uv` in `packages/sdk-python` [package.json:28]().
- **Go SDK Generation**: `go generate` in `packages/sdk-go` recreates struct definitions and embeds extension assets such as service worker bundles [package.json:29](), [turbo.json:89-110]().

Sources: [package.json:28-29](), [turbo.json:14-110]()

---

## Dependency Management: Workspace and Catalogs

The monorepo uses `pnpm` workspaces with a centralized catalog approach for consistent dependency management and version pinning.

### Workspace Configuration

- The `pnpm-workspace.yaml` declares workspace packages under these globs:
  - `packages/*`
  - `packages/integrations/*`
- This includes all main SDKs, extensions, integrations, CLI, evals, docs, and examples [pnpm-workspace.yaml:1-4]().

### Catalog Dependency Versions

- Common dependencies are pinned and managed via `catalog:` entries in `pnpm-workspace.yaml` and `pnpm-lock.yaml`.
- Examples include:
  - `zod` for schema validation
  - `openai` and other AI SDKs
  - OpenTelemetry APIs and SDKs
- This ensures all packages use compatible versions, avoids duplication, and simplifies rollups [pnpm-workspace.yaml:7-59]().

This model guarantees stability across multiple language SDKs with shared protocol and runtime dependencies.

Sources: [pnpm-workspace.yaml:1-59]()

---

## Protocol-Driven Parity and Code Entities

At the core of Stagehand's multi-language design is the shared protocol, embodied in a single JSON-RPC schema file, `stagehand.v4.json`, residing in `packages/protocol`. This schema defines the commands and data structures for `act`, `extract`, `observe`, and other protocol messages.

### Mapping Natural Language Instructions to Code Entities

Title: "Natural Language Space to Code Entity Space Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NL_Act["User Instruction: 'click submit'"]
        NL_Extract["Extraction Prompt: 'get item price'"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        TS_Act["Stagehand.act()"]
        PY_Act["stagehand.act()"]
        GO_Act["stagehand.Act()"]
        Protocol["stagehand.v4.json"]
        Runtime["ExtensionServiceWorker"]
    end

    NL_Act --> TS_Act
    NL_Act --> PY_Act
    NL_Act --> GO_Act
    
    TS_Act --> Protocol
    PY_Act --> Protocol
    GO_Act --> Protocol
    
    Protocol --> Runtime
```

- User instructions written in natural language are handled by SDK client methods such as `Stagehand.act()` in TypeScript, `stagehand.act()` in Python, and `stagehand.Act()` in Go.
- All these methods serialize requests according to the protocol schema (`stagehand.v4.json`).
- The browser extension runtime (service worker and content script) consumes these requests and executes the corresponding browser automation commands.

Sources: [CHANGELOG.md:50-55](), [turbo.json:14-18]()

### Protocol Schema Data Flow

Title: "Protocol Schema Data Flow and Cross-Language Generation Pipeline"
```mermaid
graph TD
    Schema["packages/protocol/stagehand.v4.json"] -->|AST Grep Linting| ParityRules["rules/ast-grep"]
    Schema -->|TypeScript Types| SDK_TS["packages/sdk-ts"]
    Schema -->|Pydantic Models| SDK_PY["packages/sdk-python"]
    Schema -->|Go Structs| SDK_GO["packages/sdk-go"]
    
    SDK_TS --> ExtensionContentScript["packages/extension/content-script"]
    SDK_PY --> ExtensionContentScript
    SDK_GO --> ExtensionContentScript
```

- The raw JSON schema undergoes linting for structural parity rules.
- Code generation creates type-safe bindings:
  - TypeScript interfaces and Zod schemas for `sdk-ts`.
  - Pydantic models for `sdk-python`.
  - Structs and generics for `sdk-go`.
- These SDKs then communicate with the extension content scripts via the JSON-RPC protocol over CDP.
- This flow ensures precise multi-language parity and tight coupling between protocol, SDKs, and runtime.

Sources: [package.json:23](), [turbo.json:14-110]()

---

## Summary of Package Roles and Interactions

| Package                | Implementation Focus                                    | Key Features / Implementation Details                                |
|------------------------|---------------------------------------------------------|---------------------------------------------------------------------|
| `protocol`             | JSON schema, RPC definitions                            | Single source of truth schema defining all operations               |
| `extension`            | Browser extension service worker & content scripts     | Runtime environment for instruction execution; artifacts built and zipped |
| `sdk-ts`               | TypeScript SDK                                         | Reference API; uses Zod schemas for validation; main developer interface |
| `sdk-python`           | Python SDK                                             | Asyncio-native API, Pydantic models from protocol; package build uses `uv` runtime |
| `sdk-go`               | Go SDK                                                 | Generic extraction, protocol GO structs and embedding assets; idiomatic Go bindings |
| `cli`                  | Command line tooling                                   | oclif CLI for local/cloud interaction, automated session management |
| `evals`                 | Evaluation suite                                       | CLI/TUI interface and benchmark automation with protocol integration |
| `integrations`          | AI agent adapter facades                              | Implements unified facades and adapters for frameworks like Claude, Mastra, Eve |
| `docs`                  | Documentation                                         | Mintlify-based static docs site for API and user guides             |
| `examples`              | Sample workflows                                     | Code workflows demonstrating SDK features and best practices        |

---

## Continuous Integration and Testing

The CI pipeline uses file path filtering to optimize test runs based on changed packages [/.github/workflows/ci.yml:27-87]().

- Changes in `packages/sdk-python` trigger Python tests.
- Changes affecting `packages/protocol` or `packages/extension` trigger broader tests across affected SDKs and integrations.
- Separate Vitest configurations run unit tests for TypeScript and browser-based extension code [vitest.config.ts:6-33]().

This ensures quality gates for the entire monorepo and coordinated multi-language releases.

Sources: [/.github/workflows/ci.yml:27-87](), [vitest.config.ts:6-33]()

---

# Summary

The Stagehand monorepo is carefully structured to support multi-language SDKs and browser automation with a shared protocol-first architecture. The `pnpm` workspace with a centralized catalog enforces consistent dependency versions. The `turbo` build system orchestrates code generation and builds in dependency order. Each package serves a clear role, whether it be protocol definition, extension runtime, language SDK, CLI, evaluation framework, integrations, or documentation. This structure supports the rich cross-language API parity and integrates tightly with the JSON-RPC protocol driving the AI-enhanced browser automation capabilities of Stagehand v4.

---

# References & Sources

- [package.json:2-31]()
- [pnpm-workspace.yaml:1-59]()
- [turbo.json:14-110]()
- [CHANGELOG.md:50-55]()
- [/.github/workflows/ci.yml:27-87]()
- [vitest.config.ts:6-33]()
- [packages/evals/package.json:2-26]()
- [packages/sdk-ts/package.json:2-3]()
- [packages/integrations/core/package.json:2-50]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/docs/v4/best-practices/cost-optimization.mdx](packages/docs/v4/best-practices/cost-optimization.mdx)
- [packages/docs/v4/best-practices/deployments.mdx](packages/docs/v4/best-practices/deployments.mdx)
- [packages/docs/v4/configuration/models.mdx](packages/docs/v4/configuration/models.mdx)
- [packages/docs/v4/first-steps/ai-rules.mdx](packages/docs/v4/first-steps/ai-rules.mdx)
- [packages/docs/v4/first-steps/installation.mdx](packages/docs/v4/first-steps/installation.mdx)
- [packages/docs/v4/first-steps/introduction.mdx](packages/docs/v4/first-steps/introduction.mdx)
- [packages/docs/v4/first-steps/quickstart.mdx](packages/docs/v4/first-steps/quickstart.mdx)
- [packages/docs/v4/migrations/playwright.mdx](packages/docs/v4/migrations/playwright.mdx)

</details>



## Purpose and Scope

Stagehand v4 is a protocol-first browser automation SDK designed specifically for AI-powered browser agents. It offers a direct connection to browsers via the Chrome DevTools Protocol (CDP) without relying on runtime dependencies like Playwright. The SDK supports multiple programming languages (TypeScript, Python, and Go), providing parity in capabilities and APIs across these environments.

This page covers detailed installation instructions for each supported language, demonstrates environment configuration with the Model Gateway, and presents a quick start using the Stagehand v4 API, including key functions such as `Stagehand.create()`, browser factories, and the core AI-powered methods: `act()`, `extract()`, and `observe()`.

Sources: [packages/docs/v4/first-steps/installation.mdx:6-12](), [packages/docs/v4/first-steps/quickstart.mdx:6-7]()

---

## Installation Instructions

Stagehand v4 requires you to have one of the following runtime and language environments installed:

- **Node.js 22.18 or later** (for TypeScript/JavaScript)
- **Python 3.11 or later** (for Python async SDK)
- **Go 1.26 or later** (for Go SDK)

### 1. SDK Package Installation

Use the appropriate package manager to install the Stagehand SDK and its dependencies for your language.

| Language   | Installation Command                                          | Notes                                           |
|------------|--------------------------------------------------------------|-------------------------------------------------|
| **TypeScript** | `pnpm add @browserbasehq/stagehand 'zod@~4.4.3'`          | Keep `zod` pinned to minor release 4.4.x for compatibility |
| **Python** | `pip install stagehand`                                       | Async Python SDK; virtual environment recommended |
| **Go**     | `go get github.com/browserbase/stagehand/packages/sdk-go/v4@v4.0.0` | Version 4 SDK module for Go                      |

Sources: [packages/docs/v4/first-steps/installation.mdx:9-39]()

### 2. Environment Configuration

Stagehand v4 introduces the **Model Gateway**, a server-side service provided by Browserbase that automatically selects and authenticates LLM models for AI-driven steps (`act`/`extract`/`observe`) when no explicit model configuration is passed. For hosted browsers on Browserbase, the only required environment variable is your Browserbase API key:

```bash
export BROWSERBASE_API_KEY="your_browserbase_api_key"
```

**Important notes:**
- Stagehand does not automatically read environment variables or `.env` files. You must explicitly read and pass API keys and other secrets when launching the browser or creating the `Stagehand` instance.
- When using local browsers (e.g., local Chrome launched on your machine), you must provide explicit model configuration (including API keys for your preferred LLM provider) because Model Gateway is only available with Browserbase-hosted sessions.

Sources: [packages/docs/v4/first-steps/installation.mdx:47-71]()

---

## Quick Start with the v4 API

Stagehand v4 strongly separates browser session management and AI orchestration:
- **Browser session**: Obtained via factories like `browserbase.launch()` (hosted cloud browsers) or `localBrowser.launch()` (local browsers).
- **Stagehand instance**: Created with `Stagehand.create()` which takes the browser handle and optional AI model configuration.

The `Stagehand` instance exposes core AI-powered methods:
- `act(instruction, options)`: Execute natural language or atomic user intent as a browser action.
- `extract(instruction, schema, options)`: Pull structured data validated against schemas (Zod for TS, Pydantic for Python, Go struct tags).
- `observe(instruction, options)`: Discover actionable elements or candidates on the current page.

### Diagram: Quick Start Architecture — Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_ACT["\"Click the Evals button\""]
        NL_EXT["\"Extract the value proposition\""]
        NL_OBS["\"What can I click on this page?\""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BB_LAUNCH["browserbase.launch() / localBrowser.launch()"] --> B_INST["StagehandBrowser instance"]
        B_INST --> SH_CREATE["Stagehand.create()"]
        SH_CREATE --> SH_CLIENT["Stagehand Instance"]

        SH_CLIENT -->|act()| NL_ACT
        SH_CLIENT -->|extract()| NL_EXT
        SH_CLIENT -->|observe()| NL_OBS
    end
```

Sources: [packages/docs/v4/first-steps/installation.mdx:67-71](), [packages/docs/v4/first-steps/quickstart.mdx:46-78]()

---

## Data Flow and Execution Pipeline

When you invoke an AI operation like `stagehand.extract()` or `stagehand.act()`, the execution pipeline coordinates between the SDK, the browser runtime over CDP, and the inference engine:

- The instruction and schema definitions pass from the SDK into the browser context.
- `StagehandBrowser` interacts over CDP to gather DOM snapshots and accessibility trees.
- Payloads route to the Model Gateway or explicit LLM clients.
- The model returns structured JSON, which is validated and returned as typed data.

### Diagram: Extraction Execution Pipeline — Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_PROMPT["\"Extract the value proposition\""]
        SCHEMA_DEF["Zod / Pydantic / Go Struct Definition"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EXT_CALL["stagehand.extract()"] --> CDP_ENGINE["StagehandBrowser (CDP)"]
        CDP_ENGINE -->|DOM Snapshot & Accessibility Tree| MODEL_GW["Model Gateway / AISdkClient"]
        NL_PROMPT --> MODEL_GW
        SCHEMA_DEF --> MODEL_GW
        MODEL_GW -->|Structured JSON Payload| EXT_RESULT["ExtractResult Data"]
    end
```

Sources: [packages/docs/v4/first-steps/quickstart.mdx:62-66](), [packages/docs/v4/first-steps/introduction.mdx:180]()

---

## Page and Lifecycle Management

### Accessing Pages and Contexts
The `StagehandBrowser` exposes a `context` object (`BrowserContext`):
- List pages via `browser.context.pages()` (returns an array of `Page` objects).
- Access the active page via `browser.context.activePage()`.
- Create new pages via `browser.context.newPage()`.

### Lifecycle and Cleanup
- Always call `await stagehand.close()` to cleanly terminate the Stagehand runtime and CDP connections.
- Then call `await browser.close()` to close the browser session.

Sources: [packages/docs/v4/first-steps/installation.mdx:118](), [packages/docs/v4/first-steps/quickstart.mdx:73-76](), [packages/docs/v4/migrations/playwright.mdx:159-160]()

---

## Summary Table: Key Classes and Functions in v4 API

| Concept                 | TypeScript SDK Symbol                 | Python SDK Symbol                 | Go SDK Symbol                         | Description                                            |
|-------------------------|-------------------------------------|---------------------------------|-------------------------------------|--------------------------------------------------------|
| Browser factory         | `browserbase.launch()`, `localBrowser.launch()` | `browserbase.launch()`, `local_browser.launch()` | `stagehand.LaunchBrowserbase()`, `stagehand.LaunchLocalBrowser()` | Creates browser sessions (hosted or local)             |
| Stagehand instance      | `Stagehand.create(options)`          | `await Stagehand.create(...)`    | `stagehand.Create(ctx, options)`    | Initializes the AI orchestration layer on top of browser |
| AI-driven action        | `stagehand.act(instruction, options)` | `await stagehand.act(...)`       | `client.Act(ctx, instruction, opts)` | Executes a natural language action on the current page |
| Structured extraction   | `stagehand.extract(instruction, schema, options)` | `await stagehand.extract(...)`   | `stagehand.Extract[T](ctx, client, instruction, opts)` | Extracts typed structured data from the DOM              |
| Observing actions       | `stagehand.observe(instruction, options)` | `await stagehand.observe(...)`   | `client.Observe(ctx, &instruction, opts)` | Finds actionable elements or strategies on the page       |
| Page navigation         | `page.goto(url)`, `page.reload()`   | `await page.goto(url)`            | `page.Goto(ctx, url, opts)`          | Deterministic page control methods                       |
| Page retrieval          | `browser.context.pages()`            | `await browser.context.pages()`  | `browserContext.Pages(ctx)`          | Access all tabs/pages in the current browser context    |
| Close stagehand client  | `stagehand.close()`                  | `await stagehand.close()`        | `client.Close(ctx)`                  | Shutdown Stagehand orchestrator and release resources   |

Sources: [packages/docs/v4/first-steps/quickstart.mdx:46-231](), [packages/sdk-go/README.md:41-145](), [packages/sdk-python/README.md:57-107]()

---

# Page: Example Workflows (packages/examples)

# Example Workflows (packages/examples)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk-go/examples/extract.go](packages/sdk-go/examples/extract.go)
- [packages/sdk-go/examples/webmcp.go](packages/sdk-go/examples/webmcp.go)
- [packages/sdk-python/examples/extract.py](packages/sdk-python/examples/extract.py)
- [packages/sdk-python/examples/webmcp.py](packages/sdk-python/examples/webmcp.py)
- [packages/sdk-ts/examples/extract.ts](packages/sdk-ts/examples/extract.ts)
- [packages/sdk-ts/examples/webmcp.ts](packages/sdk-ts/examples/webmcp.ts)
- [packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts](packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts)

</details>



This page documents the **`packages/examples`** directory in the Stagehand repository, along with language-specific example workflows found in the SDK packages (such as `packages/sdk-ts`, `packages/sdk-python`, and `packages/sdk-go`). It covers both the shared `_harness` infrastructure—common utilities and frameworks used across example workflows—and individual example workflows, plus instructions on how to run them.

Sources: `packages/examples/README.md` [packages/examples/README.md:1-6](), `packages/examples/_harness/agent.ts` [packages/examples/_harness/agent.ts:1-128]()

---

## 1. Overview of the `packages/examples` Directory

The `packages/examples` directory contains real-world automation "cookbooks," each targeting a live website and accomplishing a specific task, such as:
- Solving Wordle puzzles (`wordle-solver`)
- Monitoring SaaS pricing pages (`saas-pricing-monitor`)
- QA checkout flow testing (`qa-checkout-flow`)
- Collecting YC startups by industry (`yc-companies-by-industry`)

Each example follows a common pattern:
- Define a schema describing expected output data.
- Define a task explaining the goal and start URL.
- Implement a workflow as one or more scripted Stagehand calls or an agent loop.

Additionally, a shared `_harness` directory in `packages/examples/_harness` provides utilities including an agent loop runner (`agent.ts`), code mode runner (`codemode.ts`), baseline agent using Playwright MCP (`baseline.ts`), pricing calculator (`pricing.ts`), benchmark results and summarization (`results.ts`), and recording helpers (`recording.ts`).

Sources: `packages/examples/README.md` [packages/examples/README.md:1-6](), `packages/examples/_harness/agent.ts` [packages/examples/_harness/agent.ts:1-128](), `packages/examples/_harness/codemode.ts` [packages/examples/_harness/codemode.ts:1-59](), `packages/examples/_harness/baseline.ts` [packages/examples/_harness/baseline.ts:1-39](), `packages/examples/_harness/results.ts` [packages/examples/_harness/results.ts:1-89](), `packages/examples/_harness/pricing.ts` [packages/examples/_harness/pricing.ts:1-55]()

---

## 2. Shared `_harness` Utilities

The `_harness` folder contains core shared components used by example workflows across supported languages and execution modes.

### 2.1 Agent Harness (`agent.ts`)
- Implements a generic LLM-driven agent loop (`runAgent`) that runs workflows with natural language instructions [packages/examples/_harness/agent.ts:1-128]().
- Integrates with an MCP client that exposes browser tools, parsing JSON response output using Zod schemas (`z.ZodType`).
- Manages execution metrics like token counts, cache hits, cost (USD), duration, and success status.

Sources: `packages/examples/_harness/agent.ts` [packages/examples/_harness/agent.ts:1-128]()

### 2.2 Code Mode Harness (`codemode.ts`)
- Launches a code-mode agent via `runCodeMode()` that writes Stagehand code scripts on the fly [packages/examples/_harness/codemode.ts:1-59]().
- Uses an MCP client connected to Stagehand's code-mode facade server via stdio transport.

Sources: `packages/examples/_harness/codemode.ts` [packages/examples/_harness/codemode.ts:1-59]()

### 2.3 Baseline Harness (`baseline.ts`)
- Runs a baseline LLM agent using the Playwright MCP server over CDP via `baseline.ts` [packages/examples/_harness/baseline.ts:1-39]().
- Used to benchmark Stagehand against standard Playwright MCP agents.

Sources: `packages/examples/_harness/baseline.ts` [packages/examples/_harness/baseline.ts:1-39]()

### 2.4 Pricing Calculation (`pricing.ts`)
- Defines model price rates and the `costUsd()` function to compute financial costs for token consumption [packages/examples/_harness/pricing.ts:1-55]().

Sources: `packages/examples/_harness/pricing.ts` [packages/examples/_harness/pricing.ts:1-55]()

### 2.5 Results Summarization (`results.ts`)
- Defines types related to run metrics, timeline steps, and overall run summaries (`results.ts`) [packages/examples/_harness/results.ts:1-89]().
- Aggregates medians, success rates, and outputs for visualization.

Sources: `packages/examples/_harness/results.ts` [packages/examples/_harness/results.ts:1-89]()

---

## 3. Individual Example Workflows

Each example workflow is located in its own subdirectory within `packages/examples/`, typically containing a workflow implementation (`workflow.ts`), a task definition (`task.ts`), and documentation. In addition, each multi-language SDK provides idiomatic cookbook examples:

### Multi-Language Extraction Examples
- **TypeScript**: `packages/sdk-ts/examples/extract.ts` demonstrates using `stagehand.extract()` with Zod schemas [packages/sdk-ts/examples/extract.ts:1-31]().
- **Python**: `packages/sdk-python/examples/extract.py` illustrates Pydantic model usage with `stagehand.extract()` [packages/sdk-python/examples/extract.py:1-46]().
- **Go**: `packages/sdk-go/examples/extract.go` shows generic extraction using `stagehand.Extract[pageInfo]()` [packages/sdk-go/examples/extract.go:1-84]().

### WebMCP Examples
- **TypeScript**: `packages/sdk-ts/examples/webmcp.ts` [packages/sdk-ts/examples/webmcp.ts:1-58]()
- **Python**: `packages/sdk-python/examples/webmcp.py` [packages/sdk-python/examples/webmcp.py:1-59]()
- **Go**: `packages/sdk-go/examples/webmcp.go` [packages/sdk-go/examples/webmcp.go:1-114]()

Sources: `packages/sdk-ts/examples/extract.ts` [packages/sdk-ts/examples/extract.ts:1-31](), `packages/sdk-python/examples/extract.py` [packages/sdk-python/examples/extract.py:1-46](), `packages/sdk-go/examples/extract.go` [packages/sdk-go/examples/extract.go:1-84](), `packages/sdk-ts/examples/webmcp.ts` [packages/sdk-ts/examples/webmcp.ts:1-58](), `packages/sdk-python/examples/webmcp.py` [packages/sdk-python/examples/webmcp.py:1-59](), `packages/sdk-go/examples/webmcp.go` [packages/sdk-go/examples/webmcp.go:1-114]()

---

## 4. Running the Example Workflows

### Setup and Execution
1. Copy `.env.example` in `packages/examples` to `.env` and set `BROWSERBASE_API_KEY` and LLM provider keys (e.g., `OPENAI_API_KEY`).
2. Execute cookbooks using `just`:
   ```bash
   just cookbook laptop-spec-comparison
   ```
3. Run benchmarks using the showcase runner:
   ```bash
   just showcase laptop-spec-comparison
   ```

Sources: `packages/examples/README.md` [packages/examples/README.md:1-6]()

---

## 5. Data Flow Overview

Data Flow for Example Workflows and Harnesses
```mermaid
flowchart TB
  NLS["Natural Language Task Goal & Instructions"] -->|Defines| WORKFLOW["Workflow Code workflow.ts"]
  WORKFLOW -->|Calls| API["Stagehand API act(), extract(), observe()"]
  API -->|Sends Commands| BROWSER["Browser Browserbase Session"]
  BROWSER -->|Returns Data| API
  API -->|Returns JSON Output| WORKFLOW
  WORKFLOW -->|Validated by| TASK_CHECK["Task Check Function task.ts"]
  WORKFLOW -->|Logs| RESULTS["Run Metrics results.ts"]
  RESULTS --> SHOWCASE["Visualization showcase"]
```
Sources: `packages/examples/_harness/agent.ts` [packages/examples/_harness/agent.ts:1-128](), `packages/examples/_harness/results.ts` [packages/examples/_harness/results.ts:1-89]()

---

## 6. Natural Language to Code Entity Mapping

### 6.1 Code Mode Agent Path
```mermaid
flowchart TB
  NL["NaturalLanguageTaskGoalAndJSONSchema"] -->|Encoded as| PROMPT["Code Mode Prompt codemode.ts"]
  PROMPT -->|Sent to| LLM["LLM Model AISdkClient"]
  LLM -->|Generates| CODE["Stagehand Playwright-Shaped Code"]
  CODE -->|Executed by| FACADE["Stagehand Facade MCP Server"]
  FACADE -->|Controls| BROWSER["StagehandBrowser Session"]
```
Sources: `packages/examples/_harness/codemode.ts` [packages/examples/_harness/codemode.ts:1-59]()

### 6.2 Baseline Playwright MCP Agent Path
```mermaid
flowchart TB
  NL["NaturalLanguageTaskGoalAndJSONSchema"] -->|Encoded as| PROMPT["Standard MCP Agent Prompt baseline.ts"]
  PROMPT -->|Sent to| LLM["LLM Model AISdkClient"]
  LLM -->|Generates| MCP_COMMANDS["Playwright MCP Tool Calls"]
  MCP_COMMANDS -->|Sent to| PLAYWRIGHT_MCP_CLI["Playwright MCP CLI Server"]
  PLAYWRIGHT_MCP_CLI -->|Controls| BROWSER["Browserbase Browser Session"]
```
Sources: `packages/examples/_harness/baseline.ts` [packages/examples/_harness/baseline.ts:1-39]()

---

## 7. Summary Table of Important Files

| File / Directory | Purpose | Notes |
|------------------|---------|-------|
| `_harness/agent.ts` | Generic LLM agent loop | Metrics, token counts [packages/examples/_harness/agent.ts:1-128]() |
| `_harness/codemode.ts` | Code mode agent runner | Runs LLM-generated Stagehand scripts [packages/examples/_harness/codemode.ts:1-59]() |
| `_harness/baseline.ts` | Baseline LLM agent | Comparison lane [packages/examples/_harness/baseline.ts:1-39]() |
| `_harness/pricing.ts` | Token pricing calculator | USD cost calculations [packages/examples/_harness/pricing.ts:1-55]() |
| `_harness/results.ts` | Run metrics & summaries | Output format [packages/examples/_harness/results.ts:1-89]() |
| `packages/sdk-ts/examples/extract.ts` | TypeScript extraction example | Zod schema validation [packages/sdk-ts/examples/extract.ts:1-31]() |
| `packages/sdk-python/examples/extract.py` | Python extraction example | Pydantic model usage [packages/sdk-python/examples/extract.py:1-46]() |
| `packages/sdk-go/examples/extract.go` | Go extraction example | Generic `Extract[T]` [packages/sdk-go/examples/extract.go:1-84]() |

Sources: `packages/examples/README.md` [packages/examples/README.md:1-6](), `packages/sdk-ts/examples/extract.ts` [packages/sdk-ts/examples/extract.ts:1-31](), `packages/sdk-python/examples/extract.py` [packages/sdk-python/examples/extract.py:1-46](), `packages/sdk-go/examples/extract.go` [packages/sdk-go/examples/extract.go:1-84]()

---

## References and Sources

- `packages/examples/README.md` [packages/examples/README.md:1-6]()
- `packages/examples/_harness/agent.ts` [packages/examples/_harness/agent.ts:1-128]()
- `packages/examples/_harness/codemode.ts` [packages/examples/_harness/codemode.ts:1-59]()
- `packages/examples/_harness/baseline.ts` [packages/examples/_harness/baseline.ts:1-39]()
- `packages/examples/_harness/pricing.ts` [packages/examples/_harness/pricing.ts:1-55]()
- `packages/examples/_harness/results.ts` [packages/examples/_harness/results.ts:1-89]()
- `packages/sdk-ts/examples/extract.ts` [packages/sdk-ts/examples/extract.ts:1-31]()
- `packages/sdk-python/examples/extract.py` [packages/sdk-python/examples/extract.py:1-46]()
- `packages/sdk-go/examples/extract.go` [packages/sdk-go/examples/extract.go:1-84]()
- `packages/sdk-ts/examples/webmcp.ts` [packages/sdk-ts/examples/webmcp.ts:1-58]()
- `packages/sdk-python/examples/webmcp.py` [packages/sdk-python/examples/webmcp.py:1-59]()
- `packages/sdk-go/examples/webmcp.go` [packages/sdk-go/examples/webmcp.go:1-114]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)

</details>



**Purpose and Scope**: This document explains the fundamental design philosophy and architectural concepts of Stagehand v4. It covers the transition from agent-centric to code-centric automation, the protocol-first architecture enabling multi-language parity, core AI primitives (`act`, `extract`, `observe`), caching strategies, and execution patterns. For detailed technical deep-dives, refer to the linked child pages.

---

## 2.1 AI-Driven Browser Automation Philosophy

Stagehand v4 embraces a hybrid model combining AI primitives with deterministic Playwright-style APIs to deliver robust and maintainable browser automation [README.md:49-89](). The previous all-in-one agent abstraction was removed, focusing instead on explicit AI-powered primitives and fine-grained code control [README.md:59-83]().

- **AI Primitives:**
  - `act()` — Execute natural language instructions to perform UI actions with AI self-healing [README.md:73-75]().
  - `extract()` — Pull structured, schema-validated data from pages [README.md:77-83]().
  - `observe()` — Discover actionable elements on a page, returning selectors usable deterministically [README.md:67-71]().

- **Deterministic APIs:** Use conventional Playwright-style methods (`page.goto`, `page.locator().fill()`, etc.) when no inference or AI is desired [README.md:65-71]().

This design lets developers mix AI-driven steps with classical, deterministic browser control within the same workflow, balancing reliability and flexibility. For details, see [AI-Driven Browser Automation Philosophy](#2.1).

### Natural Language Space to Code Entity Space: AI Primitives

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Act["\"Click the login button\""]
        NL_Extract["\"Extract product price\""]
        NL_Observe["\"Find submit buttons\""]
    end

    subgraph "CodeEntitySpace"
        FnAct["Stagehand.act()"]
        FnExtract["Stagehand.extract()"]
        FnObserve["Stagehand.observe()"]
        FnLocator["Page.locator()"]
    end

    NL_Act --> FnAct
    NL_Extract --> FnExtract
    NL_Observe --> FnObserve
    FnObserve --> FnLocator
```

Sources:  
- [README.md:49-89]()

---

## 2.2 Protocol-First Architecture and Multi-Language SDKs

Stagehand v4 employs a *protocol-first* design: a shared JSON-RPC protocol defined by configuration and schema specifications drives consistent SDK implementations across TypeScript, Python, and Go [README.md:53-198](). 

- **In-Browser Extension Runtime:** Commands are executed by a Chrome DevTools Protocol (CDP) extension runtime running next to the page, minimizing latency and improving reliability.

- **SDK Factories:**  
  Creation and initialization across languages are parallel, with factory methods such as:
  - TypeScript: `Stagehand.create()` [README.md:59-62]()
  - Python: `Stagehand.create()` [README.md:116-120]()
  - Go: `stagehand.Create()` [README.md:195-199]()

This architecture enables consistent APIs, error handling, and behavior across language bindings without duplication. For details, see [Protocol-First Architecture and Multi-Language SDKs](#2.2).

### Natural Language Space to Code Entity Space: SDK Factories and Protocols

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Task["\"Launch browser and initialize Stagehand\""]
    end

    subgraph "CodeEntitySpace"
        TS_Factory["Stagehand.create()"]
        Py_Factory["Stagehand.create()"]
        Go_Factory["stagehand.Create()"]
        BrowserBase["localBrowser.launch()"]
    end

    NL_Task --> BrowserBase
    BrowserBase --> TS_Factory
    BrowserBase --> Py_Factory
    BrowserBase --> Go_Factory
```

Sources:  
- [README.md:53-198]()

---

## 2.3 Caching and Deterministic Replay

To reduce inference costs and improve stability, Stagehand v4 integrates server-side caching via the Browserbase Cache service. The results of AI primitives (`act()`, `observe()`, `extract()`) are stored keyed by the natural language instruction, page state, and context.

- **Observe+Act Pattern:** Using `observe()` to discover actionable selectors, then passing those selectors deterministically into `act()` reduces redundant inference by reusing cached analysis [README.md:67-74]().

- **Cache Keys:** Constructed from instructions and DOM snapshots to reliably identify identical requests for reuse.

This system enables deterministic replay of automations, eliminating per-run LLM calls and making production usage feasible. For details, see [Caching and Deterministic Replay](#2.3).

Sources:  
- [README.md:49-89]()

---

## 2.4 Code Mode vs. Tool Calling

Stagehand v4's design supports two complementary usage patterns:

1. **Code Mode:**  
   Developers and assistants author Stagehand scripts upfront as code. AI primitives are embedded in code but the workflow runs deterministically. This supports debugging, maintainability, and version control [README.md:53-89]().

2. **Tool Calling:**  
   External LLMs drive live browser sessions by invoking Stagehand primitives remotely as tools (for example, via the MCP protocol). This supports dynamic, interactive agent workflows.

Choosing between these depends on the use case: development and testing favor code mode, while live agent deployments often use tool calling. For details, see [Code Mode vs. Tool Calling](#2.4).

Sources:  
- [README.md:49-89]()

---

# Summary

Stagehand v4’s core concepts unify AI-powered and deterministic browser automation through a protocol-driven architecture enabling multi-language SDK parity. The clear separation of AI primitives (`act`, `extract`, `observe`), combined with server-side caching, underpins its reliable, scalable automation model. The shift from agent-driven to code-centric workflows enables developer control, transparency, and debuggability, while tool calling remains an option for interactive applications.

For detailed technical explanations, implementation specifics, and best practices see the child pages:

- [AI-Driven Browser Automation Philosophy](#2.1)  
- [Protocol-First Architecture and Multi-Language SDKs](#2.2)  
- [Caching and Deterministic Replay](#2.3)  
- [Code Mode vs. Tool Calling](#2.4)  

---

Sources:  
- [README.md:49-198]()

---

# Page: AI-Driven Browser Automation Philosophy

# AI-Driven Browser Automation Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)

</details>



## Purpose and Scope

Stagehand is engineered as an SDK for browser automation that unifies the flexibility of AI inference with the precision, determinism, and observability of traditional Playwright-style code [README.md:43-50](). This document details the foundational design principles of Stagehand v4, including the deprecation of black-box autonomous agents in favor of modular primitives, the architectural dichotomy between Code Mode and Tool Calling, and the execution mechanics of caching, deterministic replay, and self-healing.

Sources: [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:8-13]()

---

## The Core Philosophy: Code-First Automation & Why `agent()` Was Removed

Stagehand v4 shifts away from the monolithic, autonomous `agent()` approach found in earlier versions [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:8-13](). While v3 relied on top-level loop abstractions to execute arbitrary goals, v4 prioritizes a **code-first** architecture where developers retain full control over control flow (using standard language constructs like `if/else`, loops, and custom frameworks) while invoking Stagehand AI primitives for semantic tasks [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:20-25]().

### Removal of the Monolithic `agent()` Method

In v4, the top-level `agent()` method is removed from the core SDK [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:8-13](). This design choice addresses critical production shortcomings of autonomous web agents:

- **Observability**: Developers inspect and debug every execution step explicitly in application code rather than inspecting hidden model reasoning loops [README.md:59-61](), [packages/docs/v4/migrations/browser-use.mdx:20-25]().
- **Latency & Cost**: Eliminating multi-step re-inference loops reduces round-trips and token expenditure [README.md:59-61](), [packages/docs/v4/migrations/browser-use.mdx:20-25]().
- **Deterministic Logic**: Standard control flow integrates seamlessly with AI-powered semantic discovery [README.md:47-49](), [packages/docs/v4/migrations/browser-use.mdx:24-26]().

Sources: [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:8-26]()

---

## The Automation Control Spectrum

Stagehand offers a continuum of abstractions that enable a clear mapping from natural language instructions to precise code entities [packages/docs/v4/migrations/browser-use.mdx:11-14]().

### Diagram: Natural Language Space to Code Entity Space

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Instruction: 'click the login button'"]
        NL2["Instruction: 'extract product pricing'"]
        NL3["Instruction: 'find submit buttons'"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["stagehand.act()"]
        CE2["stagehand.extract()"]
        CE3["stagehand.observe()"]
        CE4["page.locator()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> CE4
```

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-14](), [packages/docs/v4/basics/act.mdx:6-32]()

### Primitives vs. Deterministic APIs

1. **Deterministic APIs** like `page.goto()`, `page.locator()`, and `page.screenshot()` are used when the corresponding selectors or page structures are stable. They execute without any AI inference, ensuring zero latency and no token consumption [packages/docs/v4/migrations/browser-use.mdx:23-24]().
2. **AI Primitives** (`act()`, `extract()`, `observe()`) handle high-level semantic instructions where the page layout is dynamic, complex, or requires human-like judgement for interaction. These primitives provide robust handling for out-of-process iframes and closed Shadow DOMs [README.md:47-49](), [packages/docs/v4/basics/observe.mdx:99-101]().

Sources: [README.md:47-49](), [packages/docs/v4/basics/observe.mdx:99-101](), [packages/docs/v4/migrations/browser-use.mdx:23-24]()

---

## Mixing AI Primitives and Deterministic Steps

Stagehand enables developers to interleave AI-driven semantic steps (`act`, `extract`, `observe`) with deterministic Playwright-style commands (e.g. `page.locator().fill()`) within the same script execution flow [README.md:67-71](), [packages/docs/v4/migrations/browser-use.mdx:11-14]().

### Diagram: Execution Hybrid Flow

```mermaid
flowchart LR
    subgraph NaturalLanguageInput ["Natural Language Input"]
        A["stagehand.observe()"]
    end

    subgraph DeterministicExecution ["Deterministic Execution"]
        B["page.locator()"]
        C["page.fill()"]
        D["page.click()"]
    end

    subgraph AIPrimitive ["AI Primitives"]
        E["stagehand.act()"]
        F["stagehand.extract()"]
    end

    A -->|Discovers Selector| B
    B --> C
    C --> E
    E --> F
```

**Example Usage**: Use `stagehand.observe()` to safely discover selectors for form inputs (such as email or password fields) so sensitive values never travel through the AI model. Then use deterministic commands like `locator.fill()` to input confidential data. Subsequently, use `stagehand.act()` to perform complex UI interactions that benefit from AI understanding (e.g., clicking a dynamically labeled button), followed by `extract()` to retrieve structured data [README.md:67-83](), [packages/docs/v4/migrations/browser-use.mdx:11-14]().

Sources: [README.md:67-83](), [packages/docs/v4/migrations/browser-use.mdx:11-14]()

---

## Intent Translation Flow and Protocol Execution

Stagehand converts natural language instructions into low-level browser operations uniformly across SDK languages via a shared protocol layer detailed in `stagehand.v4.json` [README.md:43-44]().

### Diagram: Intent Translation and Execution Sequence

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant SDK as "Stagehand SDK"
    participant Protocol as "stagehand.v4.json"
    participant Ext as "Extension Runtime"
    participant Browser as "Chromium"

    App->>SDK: "stagehand.act('click login')"
    Note over SDK: "Resolves LLM via Model Gateway"
    SDK->>Protocol: "act(instruction, modelConfig)"
    Protocol->>Ext: "JSON-RPC Request"
    Note over Ext: "DOM Analysis, Action Planning"
    Ext->>Browser: "CDP: Runtime.evaluate()"
    Browser-->>Ext: "Action Result"
    Ext-->>SDK: "ActResult"
    SDK-->>App: "Promise<ActResult>"
```

### Key Code Entities

- **`Stagehand.create()`** — Factory method initializing a Stagehand instance bound to a browser handle with configuration for AI models, caching, and runtime options [README.md:59-62]().
- **`act()`** — Executes a semantic UI action given a natural language instruction or a deterministic `Action` object. Returns `ActResult` with success status and metadata [packages/docs/v4/basics/act.mdx:6-32]().
- **`observe()`** — Observes a page to discover actionable elements or UI affordances matching user instructions, returning `Action` objects that can be replayed deterministically [packages/docs/v4/basics/observe.mdx:30-32]().
- **`extract()`** — Uses AI and schemas (Zod/Pydantic/Go struct tags) to extract structured data from the page, validating the result before returning with strong typing [packages/docs/v4/basics/extract.mdx:48-49]().

Sources: [README.md:59-62](), [packages/docs/v4/basics/act.mdx:6-32](), [packages/docs/v4/basics/observe.mdx:30-32](), [packages/docs/v4/basics/extract.mdx:48-49]()

---

## Code Mode vs. Tool Calling

Stagehand v4 supports two distinct approaches for integrating AI with browser automation [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:26-30]().

### 1. Code Mode (Deterministic AI)

In code mode, the model is an offline assistant that writes a Stagehand automation script upfront. This script explicitly encodes control flow and calls AI primitives only where semantic flexibility is needed. This results in a highly reliable, debuggable, and deterministic run without repeated inference per step [packages/docs/v4/migrations/browser-use.mdx:26-28]().

- **Advantages**: Minimal token & latency cost at runtime, full developer control, and easily testable deterministic code [packages/docs/v4/migrations/browser-use.mdx:93-95]().
- **Use Cases**: Data scraping pipelines, routine form filling, regression testing, business workflows [packages/docs/v4/migrations/browser-use.mdx:93-95]().

### 2. Tool Calling (Agentic AI)

Tool calling keeps an LLM in the runtime loop, letting the model decide the next action dynamically by invoking Stagehand’s narrow primitives (`act`, `extract`, `observe`) as discrete tools with strict input/output contracts [README.md:101-120](), [packages/docs/v4/migrations/browser-use.mdx:28-30]().

- **Advantages**: Flexibility to navigate unknown sites or complex dynamic scenarios [packages/docs/v4/migrations/browser-use.mdx:28-30]().
- **Use Cases**: General autonomous web agents, exploratory tasks [packages/docs/v4/migrations/browser-use.mdx:28-30]().

Sources: [README.md:43-120](), [packages/docs/v4/migrations/browser-use.mdx:26-30](), [packages/docs/v4/migrations/browser-use.mdx:93-95]()

---

## Caching, Deterministic Replay, and Self-Healing

Stagehand unifies AI flexibility with deterministic repeatability through a multi-tiered caching and failover system [packages/docs/v4/best-practices/caching.mdx:6-14]().

1. **Observe + Act Deterministic Pattern**: `observe()` returns explicit `Action` objects (including selectors and methods). Passing these directly into `act()` bypasses the AI entirely for replay, ensuring deterministic execution and zero inference token use [packages/docs/v4/basics/act.mdx:30-33](), [packages/docs/v4/basics/observe.mdx:117-119]().

2. **Server-Side Caching**: The Browserbase service caches `act()`, `observe()`, and `extract()` results keyed by instruction and page DOM snapshot. Repeated calls with identical input return cached responses instantly with no LLM token cost [packages/docs/v4/best-practices/caching.mdx:6-14](), [packages/extension/tests/cache-service.test.ts:20-31]().

3. **Self-Healing**: When replayed or cached actions fail due to DOM changes or selector mismatches, Stagehand triggers fallback AI inference to re-discover appropriate actions, maintaining workflow reliability without manual intervention [README.md:73-74](), [packages/extension/tests/cache-service.test.ts:106-126]().

Sources: [README.md:73-74](), [packages/docs/v4/basics/act.mdx:30-33](), [packages/docs/v4/basics/observe.mdx:117-119](), [packages/docs/v4/best-practices/caching.mdx:6-14](), [packages/extension/tests/cache-service.test.ts:20-31](), [packages/extension/tests/cache-service.test.ts:106-126]()

---

## Reliability Priority

Stagehand’s engineering priorities reflect a strict hierarchy [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:20-25]():

| Priority         | Description                                                                                  |
|------------------|----------------------------------------------------------------------------------------------|
| **Reliability**  | Ensured through strong schema validation and robust self-healing loops in AI primitives.    |
| **Extensibility**| Maintained by a shared protocol spec enabling feature parity across TS, Python, and Go SDKs.|
| **Speed**        | Achieved by running the extension runtime inside the browser context, minimizing latency.    |
| **Cost**         | Managed with the Model Gateway that routes requests to optimal models per task complexity.   |

Sources: [README.md:43-50](), [packages/docs/v4/migrations/browser-use.mdx:20-25]()

---

### Diagram: Natural Language to SDK Code Entities and Runtime Flow

```mermaid
flowchart TD
    direction TB

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Instruction Text"]
        NL2["Instruction Text"]
        NL3["Instruction Text"]
    end

    subgraph SDKMethods ["Stagehand SDK Methods"]
        Act["Stagehand.act(instruction: string | Action)"]
        Extract["Stagehand.extract(instruction: string, schema)"]
        Observe["Stagehand.observe(instruction: string)"]
        PageAPIs["page.locator()/page.goto()/etc."]
    end

    subgraph ProtocolRuntime ["Protocol & Browser Runtime"]
        Protocol["stagehand.v4.json JSON-RPC Protocol"]
        Extension["Extension Runtime (Inside Browser)"]
        Browser["Chromium Browser via CDP"]
        ModelGateway["Model Gateway (LLM selector)"]
        Cache["Browserbase Server-Side Cache"]
    end

    NL1 --> Act
    NL2 --> Extract
    NL3 --> Observe

    Observe --> Act
    Observe --> PageAPIs

    Act --> Protocol
    Extract --> Protocol
    Observe --> Protocol
    PageAPIs --- Browser

    Protocol --> Extension
    Extension --> Browser
    Extension --> Cache
    Protocol --> ModelGateway
    ModelGateway --> Protocol

    Cache --> Protocol
```

Sources: [README.md:43-120](), [packages/docs/v4/basics/act.mdx:6-32](), [packages/docs/v4/basics/observe.mdx:30-32](), [packages/docs/v4/basics/extract.mdx:48-49](), [packages/docs/v4/best-practices/caching.mdx:6-14]()

---

# Page: Protocol-First Architecture and Multi-Language SDKs

# Protocol-First Architecture and Multi-Language SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/protocol/package.json](packages/protocol/package.json)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)

</details>



Stagehand v4 adopts a protocol-first architecture that ensures consistent, type-safe, and feature-parity browser automation SDKs across TypeScript, Python, and Go. This is achieved by defining a comprehensive shared JSON schema (`stagehand.v4.json`) which serves as the single source of truth for the JSON-RPC protocol, driving SDK generation, validation, and consistent runtime behavior within the in-browser extension.

---

## 1. The `stagehand.v4.json` Schema and Code Generation Pipeline

At the heart of Stagehand’s architecture is the fully specified JSON Schema `stagehand.v4.json` [packages/protocol/stagehand.v4.json:1-73](). This schema declares all protocol methods, such as core automation methods (`stagehand.init`, `stagehand.act`, `stagehand.observe`, `stagehand.extract`) and context/page management methods (`context.pages`, `context.new_page`, `context.active_page`) [packages/protocol/stagehand.v4.json:1-151]().

Each method defines a structured `params` and `result` type that rigorously specify allowed inputs and outputs to guarantee client-server contract stability.

### Code Generation Pipeline Overview

To guarantee SDK parity and minimize manual duplication, Stagehand utilizes automated generators to produce idiomatic client bindings directly from this schema:

Code Generation Pipeline Diagram
```mermaid
graph TD
    JSONSchema["stagehand.v4.json\n[packages/protocol/stagehand.v4.json:1-73]"]
    
    subgraph "CodeGenerationPipeline"
        GenPy["datamodel-codegen\n(Python)"]
        GenGo["go-jsonschema\n(Go)"]
    end

    JSONSchema --> GenPy
    JSONSchema --> GenGo
    JSONSchema --> ZodTS["Zod Schema\npackages/protocol/schemas.ts\n[packages/protocol/schemas.ts:1-47]"]

    GenPy --> PyModels["Pydantic Models\npackages/sdk-python/src/stagehand/_generated/models.py\n[packages/sdk-python/src/stagehand/_generated/models.py:1-35]"]
    GenGo --> GoModels["Go structs\npackages/sdk-go/models.gen.go\n[packages/sdk-go/models.gen.go:1-5]"]

    ZodTS -.-> ParityCheck["ast-grep SDK Parity Rules & Tests\n(rules/sdk-parity)"]
    PyModels -.-> ParityCheck
    GoModels -.-> ParityCheck
```
Sources: [packages/protocol/stagehand.v4.json:1-73](), [packages/protocol/schemas.ts:1-47](), [packages/sdk-python/src/stagehand/_generated/models.py:1-35](), [packages/sdk-go/models.gen.go:1-5]()

- **TypeScript SDK**: The `packages/protocol/schemas.ts` file contains the Zod validation schemas providing runtime validation and static inference for the TypeScript SDK [packages/protocol/schemas.ts:1-47]().
- **Python SDK**: Uses `datamodel-codegen` to generate Pydantic models modeling the protocol schema [packages/sdk-python/src/stagehand/_generated/models.py:1-35]().
- **Go SDK**: The Go structures are generated into strongly typed structs (`models.gen.go`) [packages/sdk-go/models.gen.go:1-5](), validated via contract and model tests [packages/sdk-go/models_test.go:1-70]().

Sources: [packages/protocol/stagehand.v4.json:1-73](), [packages/protocol/schemas.ts:1-47](), [packages/sdk-python/src/stagehand/_generated/models.py:1-35](), [packages/sdk-go/models.gen.go:1-5](), [packages/sdk-go/models_test.go:1-70]()

---

## 2. JSON-RPC Protocol and In-Browser Extension Runtime

Stagehand SDKs do not directly manipulate browser internals. Instead, they communicate with a browser extension acting as a persistent in-browser runtime. This runtime executes commands over the Debugging Protocol using a JSON-RPC 2.0 messaging layer defined by `stagehand.v4.json` [packages/protocol/stagehand.v4.json:1-73]() and validated via runtime type schemas [packages/protocol/schemas.ts:1-47]().

### JSON-RPC Execution Flow

JSON-RPC Execution Sequence Diagram
```mermaid
sequenceDiagram
    participant User as "User Code (TS/Python/Go SDK)"
    participant SDK as "Stagehand SDK Client"
    participant RPC as "RPCClient + Schema Registry"
    participant CDP as "CDP Connection Layer"
    participant Ext as "Extension Service Worker\n(packages/extension/runtime.ts)"
    participant DOM as "Browser DOM / Page"

    User->>SDK: stagehand.act("Click login button")
    SDK->>RPC: Validate and serialize params via Zod
    RPC->>CDP: Send JSON-RPC Request ("stagehand.act")
    CDP->>Ext: Deliver Request via chrome.runtime / CDP
    Ext->>DOM: Execute action in UnderstudyRuntimePage
    DOM-->>Ext: Return action execution results
    Ext-->>CDP: JSON-RPC Response with act result
    CDP-->>RPC: Deserialize and validate result
    RPC-->>SDK: Return typed ActResult object
    SDK-->>User: Deliver ActResult
```
Sources: [packages/extension/runtime.ts:1-199](), [packages/sdk-ts/tests/stagehandCreate.test.ts:77-135]()

This layered indirection enables separation of SDKs from browser internals while ensuring a consistent, versioned contract between clients and the runtime.

Sources: [packages/protocol/stagehand.v4.json:35-47](), [packages/extension/runtime.ts:1-199](), [packages/sdk-ts/tests/stagehandCreate.test.ts:77-135]()

---

## 3. Multi-Language Parity and Code Entity Mapping

Strict protocol adherence across TypeScript, Python, and Go clients is enforced through static analysis, runtime assertions, and a shared schema-based generation strategy.

### Bridging Natural Language Automation to Code Entities

Natural Language to Code Entity Bridge Diagram
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        IntentAct["Execute Semantic act()"]
        IntentExtract["Extract Structured Data"]
    end

    subgraph CodeEntitySpace
        TS_SDK["Stagehand Class\n[packages/sdk-ts]"]
        Py_SDK["Stagehand Class\n[packages/sdk-python]"]
        Go_SDK["Stagehand Struct\n[packages/sdk-go]"]
        Registry["StagehandMethods Object\n[packages/protocol/schema-registry.ts:1]"]
        Runtime["UnderstudyRuntimePage\n[packages/extension/runtime.ts:133]"]
    end

    IntentAct --> TS_SDK
    IntentAct --> Py_SDK
    IntentAct --> Go_SDK
    IntentExtract --> TS_SDK
    IntentExtract --> Py_SDK
    IntentExtract --> Go_SDK

    TS_SDK --> Registry
    Py_SDK --> Registry
    Go_SDK --> Registry

    Registry --> Runtime
```
Sources: [packages/protocol/schema-registry.ts:1-120](), [packages/extension/runtime.ts:133-199](), [packages/sdk-go/client_test.go:148-233]()

- SDKs interact with protocol registry method mappings for runtime schema validation and method routing [packages/protocol/schema-registry.ts:1-120]().
- The Go SDK uses thin client wrappers mapped directly to generated boundary types [packages/sdk-go/client_test.go:148-233]().
- The extension runtime realizes the automation semantics [packages/extension/runtime.ts:133-199]().

Sources: [packages/protocol/schema-registry.ts:1-120](), [packages/extension/runtime.ts:133-199](), [packages/sdk-go/client_test.go:148-233]()

---

## 4. Event Subscription and WebMCP Tool Integration Bridge

Observation of browser events such as console logs or WebMCP tool state changes is routed through SDK page classes and mapped to protocol event schemas and runtime listener implementations:

Event Subscription Bridge Diagram
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        SubConsole["Subscribe to Console Logs"]
        TrackTools["Monitor WebMCP Tool Changes"]
    end

    subgraph CodeEntitySpace
        TS_Page["Page Class\n[packages/extension/runtime.ts:184]"]
        Go_Page["Page Struct\n[packages/sdk-go/client_test.go:148]"]
        EventSchema["PageCDPEventSchema\n[packages/protocol/schemas.ts:1]"]
        TestFile["packageContract.test.ts\n[packages/sdk-ts/tests/packageContract.test.ts:47]"]
    end

    SubConsole --> TS_Page
    SubConsole --> Go_Page
    TrackTools --> TS_Page

    TS_Page --> EventSchema
    Go_Page --> EventSchema
    EventSchema --> TestFile
```
Sources: [packages/extension/runtime.ts:184-193](), [packages/sdk-go/client_test.go:148-185](), [packages/protocol/schemas.ts:1-47](), [packages/sdk-ts/tests/packageContract.test.ts:47-90]()

- SDK classes provide strongly typed subscriptions for events and WebMCP tool integrations [packages/sdk-ts/tests/packageContract.test.ts:47-90]().
- The protocol schema defines event payloads and validation contracts [packages/protocol/schemas.ts:1-47]().

Sources: [packages/extension/runtime.ts:184-193](), [packages/sdk-go/client_test.go:148-185](), [packages/protocol/schemas.ts:1-47](), [packages/sdk-ts/tests/packageContract.test.ts:47-90]()

---

## 5. Protocol Versioning and SDK Parity Enforcement

- SDK clients embed the protocol version during initialization to ensure runtime compatibility [packages/sdk-go/client_test.go:221-233]().
- Contract tests verify that published artifacts, exports, and schema constraints remain synchronized across packages [packages/sdk-ts/tests/packageContract.test.ts:11-90](), [packages/sdk-python/tests/test_generated_models.py:1-45]().

Sources: [packages/sdk-go/client_test.go:221-233](), [packages/sdk-ts/tests/packageContract.test.ts:11-90](), [packages/sdk-python/tests/test_generated_models.py:1-45]()

---

## 6. Build System and Runtime Asset Embedding

The entire multi-language SDK ecosystem is built within a monorepo build graph, enforcing strict dependency flow:

- The `packages/protocol` workspace compiles the core JSON schema and runs schema builders [packages/protocol/package.json:1-34]().
- The extension packages bundle protocol assets with extension runtime scripts into distributable archives [packages/sdk-ts/tests/packageContract.test.ts:83-90]().
- The Go and Python SDKs consume generated wire models and boundary schemas to guarantee cross-language interoperability [packages/sdk-python/tests/test_generated_models.py:1-45](), [packages/sdk-go/models_test.go:1-70]().

Sources: [packages/protocol/package.json:1-34](), [packages/sdk-ts/tests/packageContract.test.ts:83-90](), [packages/sdk-python/tests/test_generated_models.py:1-45](), [packages/sdk-go/models_test.go:1-70]()

---

# Summary

Stagehand v4’s protocol-first architecture centers on a unified JSON schema that simultaneously defines the JSON-RPC protocol, its schema validation, and automated generation targets. This central schema guarantees that the TypeScript, Python, and Go SDKs share an identical contract, preventing language drift and enabling safe, robust browser automation from any supported client.

Sources: [packages/protocol/stagehand.v4.json:1-73](), [packages/extension/runtime.ts:1-199]()

---

# Page: Caching and Deterministic Replay

# Caching and Deterministic Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/best-practices/user-data.mdx](packages/docs/v2/best-practices/user-data.mdx)
- [packages/docs/v3/basics/act.mdx](packages/docs/v3/basics/act.mdx)
- [packages/docs/v3/basics/extract.mdx](packages/docs/v3/basics/extract.mdx)
- [packages/docs/v3/basics/observe.mdx](packages/docs/v3/basics/observe.mdx)
- [packages/docs/v3/best-practices/caching.mdx](packages/docs/v3/best-practices/caching.mdx)
- [packages/docs/v3/best-practices/cost-optimization.mdx](packages/docs/v3/best-practices/cost-optimization.mdx)
- [packages/docs/v3/best-practices/deterministic-agent.mdx](packages/docs/v3/best-practices/deterministic-agent.mdx)
- [packages/docs/v3/references/act.mdx](packages/docs/v3/references/act.mdx)
- [packages/docs/v3/references/extract.mdx](packages/docs/v3/references/extract.mdx)
- [packages/docs/v3/references/observe.mdx](packages/docs/v3/references/observe.mdx)
- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

This section details Stagehand's server-side caching and deterministic replay architecture, designed to eliminate redundant LLM inference, lower token costs, and accelerate browser automation execution. We examine how `packages/extension/services/cacheService.ts` and `packages/extension/clients/cacheClient.ts` manage server-side caching for `act()`, `observe()`, and `extract()`, alongside the explicit `observe()+act()` deterministic pattern.

Sources: [packages/extension/services/cacheService.ts:22-35](), [packages/docs/v3/best-practices/caching.mdx:10-18]()

---

## Cache System Architecture & Data Flow

Stagehand implements a robust caching layer in `packages/extension/services/cacheService.ts` that coordinates stateless cache routes on the Browserbase API via `CacheClient`. When an automation operation runs, the runtime gathers accessibility trees and request parameters, shipping them to the server for cache lookup without exposing model configurations.

### Natural Language Space to Code Entity Space: Cache Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Act["Click the submit button"]
        NL_Obs["Find interactive links"]
        NL_Ext["Extract table data"]
    end
    
    subgraph "CodeEntitySpace:Services"
        ActSvc["actService.ts:act()"]
        ObsSvc["observeService.ts:observe()"]
        ExtSvc["extractService.ts:extract()"]
    end
    
    subgraph "CodeEntitySpace:Caching"
        CacheSvc["cacheService.ts:withCache()"]
        CacheClnt["cacheClient.ts:CacheClient"]
    end
    
    NL_Act --> ActSvc
    NL_Obs --> ObsSvc
    NL_Ext --> ExtSvc
    
    ActSvc --> CacheSvc
    ObsSvc --> CacheSvc
    ExtSvc --> CacheSvc
    
    CacheSvc --> CacheClnt
```

Sources: [packages/extension/services/cacheService.ts:62-119](), [packages/extension/services/actService.ts:123-150](), [packages/extension/services/observeService.ts:63-83](), [packages/extension/services/extractService.ts:81-95]()

---

## Browserbase Cache (Server-Side)

Managed server-side caching operates automatically when running with a Browserbase session (`packages/extension/services/cacheService.ts`). 

- **Context Initialization**: `buildCacheContext()` parses `StagehandInitParams` to instantiate a `CacheClient` if an API key and session ID are present [packages/extension/services/cacheService.ts:62-73]().
- **Data Payload Construction**: Separate builders (`buildActCacheData`, `buildObserveCacheData`, `buildExtractCacheData`) extract instructions, variables, and options while intentionally excluding model configurations [packages/extension/services/cacheService.ts:84-119]().
- **Fallback Behavior**: Caching is treated as best-effort; any cache failure gracefully falls back to standard LLM execution without breaking user workflows [packages/extension/services/cacheService.ts:32-35]().

Sources: [packages/extension/services/cacheService.ts:32-119]()

---

## Observe+Act Deterministic Replay Pattern

The `observe()` primitive (`packages/extension/services/observeService.ts`) discovers interactive elements and returns an array of structured `Action` objects containing precise XPaths and methods [packages/extension/services/observeService.ts:114-156](). Passing these `Action` objects directly into `act()` (`packages/extension/services/actService.ts`) executes them deterministically via Playwright understudy handlers (`packages/extension/handlers/handlerUtils/actHandlerUtils.ts`), bypassing LLM inference entirely.

### Natural Language Space to Code Entity Space: Observe and Replay

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Query["Find the email field"]
    end
    
    subgraph "CodeEntitySpace:Services"
        ObsFn["observeService.ts:observe()"]
        ActFn["actService.ts:act()"]
    end
    
    subgraph "CodeEntitySpace:Entities"
        ActionObj["Action Interface selector method arguments"]
        UnderstudyExec["actHandlerUtils.ts:performUnderstudyMethod()"]
    end
    
    NL_Query --> ObsFn
    ObsFn --> ActionObj
    ActionObj --> ActFn
    ActFn --> UnderstudyExec
```

Sources: [packages/extension/services/observeService.ts:36-83](), [packages/extension/services/actService.ts:62-113](), [packages/extension/handlers/handlerUtils/actHandlerUtils.ts:47-56]()

---

## Cache Key Generation and Variables

Cache keys are computed server-side using accessibility tree snapshots, normalized URLs, instruction strings, and sorted variable keys [packages/extension/services/cacheService.ts:84-119](). 

- **Variable Generalization**: Utilizing variables (e.g., `%email%`) ensures that differing runtime values map to the same cache entry, as keys are derived from variable names rather than specific values [packages/docs/v3/best-practices/caching.mdx:98-102]().
- **Locator Scoping**: Scoping requests with `selector` or `locator` options isolates cache keys to specific DOM containers, preventing unrelated page shifts from causing cache misses [packages/docs/v3/best-practices/caching.mdx:79-81]().

Sources: [packages/extension/services/cacheService.ts:84-119](), [packages/docs/v3/best-practices/caching.mdx:79-102]()

---

## Self-Healing and Cache Invalidation

When DOM structures shift, accessibility trees change, producing a cache miss and triggering fresh LLM inference [packages/docs/v3/best-practices/caching.mdx:73-74](). If cached or replayed actions fail, `selfHeal` mechanisms in `actService.ts` can re-infer targets using AI models [packages/extension/services/actService.ts:41](). Developers can maximize cache efficiency by stabilizing viewports, blocking noisy third-party resources, and keeping instructions concise [packages/docs/v3/best-practices/caching.mdx:120-136]().

Sources: [packages/extension/services/actService.ts:41](), [packages/docs/v3/best-practices/caching.mdx:73-74,120-136]()

---

# Page: Code Mode vs. Tool Calling

# Code Mode vs. Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evals/core/tools/stagehandFacadeBridge.ts](packages/evals/core/tools/stagehandFacadeBridge.ts)
- [packages/evals/framework/cuaToolAdapter.ts](packages/evals/framework/cuaToolAdapter.ts)
- [packages/evals/tests/core/stagehand-facade-bridge.test.ts](packages/evals/tests/core/stagehand-facade-bridge.test.ts)
- [packages/evals/tests/framework/cuaToolAdapter.test.ts](packages/evals/tests/framework/cuaToolAdapter.test.ts)
- [packages/integrations/README.md](packages/integrations/README.md)
- [packages/integrations/claude-code/README.md](packages/integrations/claude-code/README.md)
- [packages/integrations/codex/README.md](packages/integrations/codex/README.md)
- [packages/integrations/core/src/facade/config.ts](packages/integrations/core/src/facade/config.ts)
- [packages/integrations/core/src/facade/runtime.ts](packages/integrations/core/src/facade/runtime.ts)
- [packages/integrations/core/tests/facade-tools.test.ts](packages/integrations/core/tests/facade-tools.test.ts)
- [packages/integrations/crewai/README.md](packages/integrations/crewai/README.md)
- [packages/integrations/eve/README.md](packages/integrations/eve/README.md)
- [packages/integrations/mastra/README.md](packages/integrations/mastra/README.md)
- [packages/integrations/pi/README.md](packages/integrations/pi/README.md)
- [packages/integrations/vercel-ai/README.md](packages/integrations/vercel-ai/README.md)

</details>



## Purpose and Scope

This page provides a technical comparison of the two primary automation paradigms supported in Stagehand v4: **Code Mode** (where a coding assistant or developer writes a deterministic Stagehand script once) and **Tool Calling** (where an LLM drives the browser live at runtime through the Stagehand API using managed tools). Stagehand v4 replaces opaque autonomous agent loops with explicit AI primitives (`act`, `extract`, `observe`) combined with deterministic browser controls.

Sources: [packages/docs/v4/integrations/overview.mdx:7-11]()

---

## Core Philosophy & Paradigm Comparison

Stagehand v4 decouples browser control from active runtime inference. Instead of forcing every step through an expensive LLM loop, developers choose between static, reproducible code and dynamic agentic control.

| Feature               | Code Mode                                          | Tool Calling                                          |
| --------------------- | ------------------------------------------------- | ---------------------------------------------------- |
| **Primary Actor**      | Developer or Coding Assistant (e.g., Claude Code, Cursor) | LLM Agent with Tool Access (e.g., MCP, CrewAI)       |
| **Execution Flow**     | Linear, top-to-bottom script execution             | Dynamic observe-plan-act loop                         |
| **Determinism**        | High (static script once authored)                  | Lower (agent evaluates step decisions live)          |
| **Maintenance**        | Low (primitives like `act` absorb minor UI shifts) | Moderate (demands careful system prompt tuning)      |
| **Runtime Latency**    | Low (minimal inference overhead during execution)  | High (per-step LLM roundtrips)                        |
| **Best For**           | Repeated, structured workflows and CI/CD jobs      | Exploratory tasks, chat assistants, unstructured discovery |

Sources: [packages/docs/v4/integrations/overview.mdx:13-44](), [packages/docs/v4/integrations/overview.mdx:66]()

---

## Code Mode: Script-First Automation

In Code Mode, a coding assistant writes a standalone Stagehand script (`.ts`, `.py`, or `.go`) that is subsequently executed deterministically. Instead of requiring per-step inference on every run, the script embeds AI primitives only where judgment is required, while leveraging deterministic selectors (`page.locator()`) elsewhere.

### Diagram: Natural Language Space to Code Entity Space (Code Mode)

```mermaid
graph TD
    User["User: \"Write a script to check top comments\""]
    Assistant["Coding Assistant LLM"]
    Script["Stagehand Script (.ts / .py / .go)"]
    StagehandInstance["Stagehand.create()"]
    Locator["page.locator()"]
    Act["stagehand.act()"]
    Extract["stagehand.extract()"]

    User --> Assistant
    Assistant -->|Generates Code| Script
    Script -->|Initializes Instance| StagehandInstance
    Script -->|Queries DOM| Locator
    Script -->|Executes Judgment Step| Act
    Script -->|Gathers Structured Data| Extract
```

Sources: [packages/docs/v4/integrations/overview.mdx:7-11]()

### Implementation Details

Code Mode maximizes stability by combining native Playwright-style APIs with semantic AI primitives. Developers initialize the session using `Stagehand.create()` which returns a session-bound `Stagehand` object representing the browser automation instance. The script then runs deterministically in a single process, interacting with the page DOM via familiar `page.locator()` selectors and invoking semantic steps with `stagehand.act()` to execute natural language instructions or `stagehand.extract()` to gather structured data as defined by schema validators (e.g., `Zod`, `Pydantic`).

This approach avoids runtime LLM inference overhead, as the script contains the AI-driven logic encoded at authoring time, rather than at each execution.

Sources: [packages/integrations/core/src/facade/runtime.ts:163-176](), [packages/integrations/core/tests/facade-tools.test.ts:163-186]()

---

## Tool Calling: Agentic Automation & Facade Architecture

Tool Calling provides a live tool interface to an autonomous agent loop. Instead of executing a pre-written script, an LLM observes the current browser state via tools exposed by the persistent Stagehand instance and dynamically issues commands or extraction requests. This dynamic approach allows the LLM to steer the browser session interactively.

### Diagram: Natural Language Space to Tool Surface Space (Tool Calling)

```mermaid
sequenceDiagram
    participant Agent as "LLM Agent (Claude/Codex/Eve)"
    participant Server as "StagehandFacadeBridge (stagehandFacadeBridge.ts)"
    participant Tools as "StagehandFacadeTools (tools.ts)"
    participant Browser as "BatchStagehandRuntime (runtime.ts)"

    Agent->>Server: "Call tool 'run' / 'snapshot' / 'screenshot'"
    Server->>Tools: "Dispatch call via bridgeCuaFacadeTools()"
    Tools->>Browser: "Execute batch or PlaywrightCompatRuntime"
    Browser-->>Tools: "DOM snapshot / action result"
    Tools-->>Server: "Formatted tool response"
    Server-->>Agent: "JSON-RPC Tool response"
```

Sources: [packages/evals/core/tools/stagehandFacadeBridge.ts:68-79](), [packages/evals/framework/cuaToolAdapter.ts:28-50]()

### Implementation Details

The shared integration packages (such as `packages/evals/core/tools/stagehandFacadeBridge.ts` and `packages/evals/framework/cuaToolAdapter.ts`) export standard facade tools that bridge agent tool calls to the underlying runtime:

- **`run`**: Executes arbitrary JavaScript code with Playwright-style `page`, `context`, and `browser` objects in scope, or a batch of semantic actions referenced by snapshot IDs [packages/integrations/core/tests/facade-tools.test.ts:169-186](), [packages/evals/framework/cuaToolAdapter.ts:51-66]().

- **`snapshot`**: Captures a compact accessibility tree snapshot augmented with bracketed IDs for interactive elements, supporting robust element reference for subsequent semantic actions [packages/evals/framework/cuaToolAdapter.ts:80-84]().

- **`screenshot`**: Captures the visual state of the active page, optionally compressed and resized to meet transport limits [packages/evals/framework/cuaToolAdapter.ts:85-100]().

These tools are exposed via a persistent JSON-RPC protocol bridge (`StagehandFacadeBridge`) running over stdio or loopback transports [packages/evals/core/tools/stagehandFacadeBridge.ts:52-79](). The runner dispatches calls to `StagehandFacadeTools` which executes operations against `PlaywrightCompatRuntime` [packages/integrations/core/src/facade/runtime.ts:144-176]().

Sources: [packages/evals/core/tools/stagehandFacadeBridge.ts:52-79](), [packages/evals/framework/cuaToolAdapter.ts:28-100](), [packages/integrations/core/src/facade/runtime.ts:144-176]()

---

## Choosing the Right Pattern

| Criterion                   | Code Mode                         | Tool Calling                       |
|-----------------------------|----------------------------------|----------------------------------|
| **Use Case**                | Validated workflow, low runtime cost | Interactive exploration, dynamic branching |
| **Complexity**              | Single script, minimal orchestration | Requires integration with agent tool contracts |
| **Latency**                 | Low latency after initial run    | Higher latency per LLM call       |
| **Reliability**             | More deterministic and robust    | Potentially brittle, requires error handling and tuning |
| **Schema Enforcement**      | Strong validation (Zod/Pydantic) | Supported but more dynamic        |
| **Integration Examples**    | CLI scripts, SDK usage            | CrewAI, MCP, Eve, Vercel AI SDK  |

### When to Use Code Mode

1. **Production Reliability**: You require predictable, reproducible runs for CI/CD pipelines, regression testing, or scheduled data extraction.
2. **Cost & Performance Optimization**: You want to minimize runtime costs by avoiding repeated per-step inference.
3. **Structured Schemas**: You need rigorous type safety and validation schemas.

Sources: [packages/docs/v4/integrations/overview.mdx:7-11]()

### When to Use Tool Calling

1. **Dynamic Decision Making**: The navigation and interactions depend on real-time browser state and exploratory branching.
2. **Framework Interoperability**: Integrations with agent runtimes like CrewAI or Eve that expect native tool protocols.
3. **Interactive Coding Assistants**: Environments where models have direct live browser control, such as MCP servers with agents like Claude Code or Codex.

Sources: [packages/docs/v4/integrations/overview.mdx:13-43]()

---

## Session Persistence, Lifecycle & Security Isolation

### Session Management

In Tool Calling mode, tool calls share a single persistent browser session throughout the client connection lifecycle. Sessions launched through Browserbase retain state and support configuration options like `keepAlive` to maintain session continuity between calls.

### Security Isolation

JavaScript executed via Tool Calling (`run` tool) runs inside the isolated browser extension or runner environment, ensuring separation from host server processes. For untrusted workloads, Stagehand recommends leveraging Browserbase cloud isolation to sandbox execution [packages/docs/v4/integrations/overview.mdx:66]().

Sources: [packages/docs/v4/integrations/overview.mdx:66]()

---

## Summary Diagram Linking NL Perspective to Implementation

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserAgent["User or LLM Agent"]
        CodingAssistant["Coding Assistant (Code Mode)"]
        AutonomyAgent["Autonomous Agent (Tool Calling)"]
    end

    subgraph "CodeEntitySpace"
        ScriptFile["Stagehand Script (.ts / .py / .go)"]
        StagehandInstance["Stagehand.create()"]
        FacadeTools["StagehandFacadeTools"]
        Bridge["StagehandFacadeBridge"]
        BrowserInstance["PlaywrightCompatRuntime"]
    end

    UserAgent -->|Write script| CodingAssistant --> ScriptFile
    ScriptFile --> StagehandInstance
    StagehandInstance -->|Invoke act()/extract()| BrowserInstance

    UserAgent -->|Call tools| AutonomyAgent --> Bridge --> FacadeTools --> BrowserInstance
```

Sources: [packages/evals/core/tools/stagehandFacadeBridge.ts:52-79](), [packages/integrations/core/src/facade/runtime.ts:144-176]()

---

## References

- `packages/integrations/core/src/facade/runtime.ts` [144-176]()
- `packages/integrations/core/tests/facade-tools.test.ts` [163-186]()
- `packages/evals/core/tools/stagehandFacadeBridge.ts` [52-79]()
- `packages/evals/framework/cuaToolAdapter.ts` [28-100]()
- `packages/docs/v4/integrations/overview.mdx` [7-66]()

Sources: [packages/evals/core/tools/stagehandFacadeBridge.ts:52-79](), [packages/evals/framework/cuaToolAdapter.ts:28-100](), [packages/integrations/core/src/facade/runtime.ts:144-176](), [packages/docs/v4/integrations/overview.mdx:7-66]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/controllers/pageController.ts](packages/extension/controllers/pageController.ts)
- [packages/extension/runtime.ts](packages/extension/runtime.ts)
- [packages/extension/tests/stagehand-clients.test.ts](packages/extension/tests/stagehand-clients.test.ts)
- [packages/extension/understudy/frame.ts](packages/extension/understudy/frame.ts)
- [packages/extension/understudy/page.ts](packages/extension/understudy/page.ts)
- [packages/extension/understudy/pdf.test.ts](packages/extension/understudy/pdf.test.ts)
- [packages/extension/understudy/screenshotUtils.test.ts](packages/extension/understudy/screenshotUtils.test.ts)
- [packages/extension/understudy/screenshotUtils.ts](packages/extension/understudy/screenshotUtils.ts)
- [packages/protocol/json-rpc/wire-casing.ts](packages/protocol/json-rpc/wire-casing.ts)
- [packages/protocol/tests/protocol/page-command-schemas.test.ts](packages/protocol/tests/protocol/page-command-schemas.test.ts)
- [packages/protocol/tests/protocol/schema-registry.test-d.ts](packages/protocol/tests/protocol/schema-registry.test-d.ts)
- [packages/sdk-go/internal/extensionassets/stagehand-extension.zip](packages/sdk-go/internal/extensionassets/stagehand-extension.zip)
- [packages/sdk-go/models.gen.go](packages/sdk-go/models.gen.go)
- [packages/sdk-go/page_test.go](packages/sdk-go/page_test.go)
- [packages/sdk-python/src/stagehand/_generated/input_types.py](packages/sdk-python/src/stagehand/_generated/input_types.py)
- [packages/sdk-ts/tests/objectWrapper.test.ts](packages/sdk-ts/tests/objectWrapper.test.ts)
- [rules/ast-grep/sdk-field-pipeline.test.ts](rules/ast-grep/sdk-field-pipeline.test.ts)
- [scripts/test-integration.ts](scripts/test-integration.ts)

</details>



This page documents the internal architecture of the Stagehand v4 SDK: the extension runtime, protocol layer, and key SDK classes. Stagehand v4 is designed as a protocol-first monorepo that facilitates multi-language SDK parity (TypeScript, Python, and Go) through a unified browser runtime and a JSON-RPC based communication protocol.

For user-facing API guidance, see [Introduction to Stagehand](#1). For detailed explanations of specific automation operations like `act()` and `extract()`, see [Browser Automation Operations](#4).

---

## System Overview

Stagehand v4’s core architecture centers around a shared browser extension that acts as the in-browser runtime [packages/extension/runtime.ts:139-196](). The SDKs communicate with this runtime over the Chrome DevTools Protocol (CDP) using a JSON-RPC 2.0 protocol defined by the protocol schema file `[packages/protocol/stagehand.v4.json]()`.

### System Architecture Overview
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TS["packages/sdk-ts"]
        PY["packages/sdk-python"]
        GO["packages/sdk-go"]
    end
    
    subgraph "ProtocolLayer"
        Schema["stagehand.v4.json"]
        RPC["rpcRouter.ts"]
    end
    
    subgraph "BrowserRuntimeExtension"
        SW["service-worker.ts"]
        CS["Content Script"]
        Runtime["runtime.ts"]
    end

    subgraph "BrowserInfrastructure"
        CDP["CdpConnection"]
        BB["Browserbase Cloud Infrastructure"]
        Local["Local Chromium Browser"]
    end

    TS -- "JSON-RPC calls" --> Schema
    PY -- "JSON-RPC calls" --> Schema
    GO -- "JSON-RPC calls" --> Schema
    
    TS -- "CDP binding" --> SW
    PY -- "CDP binding" --> SW
    GO -- "CDP binding" --> SW
    
    SW -- "Dispatch RPC requests" --> RPC
    RPC -- "Execute methods" --> Runtime
    Runtime --> CS
    
    SW -- "Control browser via CDP" --> CDP
    CDP --> BB
    CDP --> Local
```

Sources:  
[packages/protocol/stagehand.v4.json:1-22](),  
[packages/extension/runtime.ts:139-186](),  
[packages/extension/tests/stagehand-clients.test.ts:40-140]()  

---

## Core Components & Child Pages

The architecture is organized into several key subsystems, each detailed in its own child wiki page.

### 3.1 Stagehand Class and Initialization (v4)

The `Stagehand` class is the main entry point for automation. v4 uses a static factory `Stagehand.create()` to initialize, returning a fully constructed Stagehand instance with an attached `StagehandBrowser` handle representing the connected browser session [packages/sdk-ts/tests/objectWrapper.test.ts:116-130](). Lifecycle management is handled through the browser handle, including closing and experimental batch operations.

For full details, see [Stagehand Class and Initialization (v4)](#3.1).

Sources:  
[packages/sdk-ts/tests/objectWrapper.test.ts:116-130](),  
[packages/extension/runtime.ts:139-196]()  

---

### 3.2 Browser Connection Layer (CDP and Understudy)

This layer manages the low-level Chrome DevTools Protocol connection and introduces the `Understudy` abstraction [packages/extension/understudy/page.ts:1-187](). The extension’s service worker functions as an RPC router, dispatching incoming JSON-RPC messages over CDP to appropriate handlers for pages, frames, and contexts. It also manages event subscriptions and lifecycle tracking.

For deep explanation, see [Browser Connection Layer (CDP and Understudy)](#3.2).

Sources:  
[packages/extension/runtime.ts:139-196](),  
[packages/extension/understudy/page.ts:1-187](),  
[packages/extension/tests/stagehand-clients.test.ts:40-140]()  

---

### 3.3 Browser Factories and Session Management

Stagehand supports launching and connecting to browsers either locally or remotely via Browserbase cloud infrastructure. The browser factory functions `browserbase.launch()` / `connect()` and `localBrowser.launch()` / `connect()` handle session lifecycle, including keep-alive, reconnection strategies, and context management tailored for multi-region and persistent sessions.

See [Browser Factories and Session Management](#3.3) for architecture and usage.

Sources:  
[packages/sdk-go/models.gen.go:70-130]()  

---

### 3.4 Page, Frame, and Context Management

Within a connected browser session, Stagehand models the environment using `Page`, `Frame`, and `BrowserContext` abstractions [packages/extension/understudy/page.ts:181-187](), [packages/extension/understudy/frame.ts:32-44](). These classes handle multi-page workflows, out-of-process iframes (OOPIF), domain policy enforcement, clipboard APIs, and provide the management of the "active page." Frames are managed with full topology tracking, bridging CDP sessions to DOM frames for evaluation and interaction.

For detailed component explanations, see [Page, Frame, and Context Management](#3.4).

Sources:  
[packages/extension/understudy/page.ts:181-187](),  
[packages/extension/understudy/frame.ts:32-44](),  
[packages/extension/runtime.ts:139-196]()  

---

### 3.5 Protocol Layer and Extension Runtime

The protocol layer is formally specified in the JSON schema file `[packages/protocol/stagehand.v4.json]()`. It defines all supported RPC methods and message structures for Stagehand’s browser automation features. Using this schema, code generation pipelines produce client models and serializers in TypeScript, Python, and Go to ensure parity between SDKs. The extension runtime, implemented primarily in TypeScript, hosts the service worker, content scripts, and handlers that realize protocol method implementations inside the browser [packages/extension/runtime.ts:139-196]().

See [Protocol Layer and Extension Runtime](#3.5) for a comprehensive description.

Sources:  
[packages/protocol/stagehand.v4.json:1-150](),  
[packages/extension/runtime.ts:139-196]()  

---

### 3.6 LLM Provider System

Stagehand abstracts LLM providers through a unified provider system. The Model Gateway automatically selects appropriate models, while explicit model configuration allows users to specify providers or override defaults. The system supports API key management, multi-provider routing, and per-operation overrides via the `ModelConfig` and integration client `AISdkClient` [packages/sdk-go/models.gen.go:9-30]().

See [LLM Provider System](#3.6) for architecture and usage details.

Sources:  
[packages/sdk-go/models.gen.go:9-30](),  
[packages/extension/runtime.ts:120-135]()  

---

### 3.7 Schema System and Type Safety

Stagehand enforces strict type safety across the protocol boundary with Zod schemas in TypeScript, Pydantic models in Python, and Go struct tags [packages/sdk-go/models.gen.go:9-30](). These correspond directly to the protocol definitions to ensure all data structures are validated consistently at runtime, enable strong typing, and simplify SDK maintenance.

For an in-depth explanation, see [Schema System and Type Safety](#3.7).

Sources:  
[packages/protocol/stagehand.v4.json:1-80](),  
[packages/sdk-go/models.gen.go:9-30]()  

---

### 3.8 Error Handling and SDK Errors

A robust error hierarchy rooted in `StagehandError` is implemented to standardize error handling across the protocol boundary. SDKs propagate structured exceptions with meaningful error codes and messages, enabling consistent debugging and recovery patterns in all supported languages [packages/extension/tests/stagehand-clients.test.ts:27-27]().

See [Error Handling and SDK Errors](#3.8) for the error classification and handling model.

Sources:  
[packages/extension/tests/stagehand-clients.test.ts:27-27]()  

---

## Code Entity Mapping

This diagram maps user-level concepts such as natural language instructions and automation calls to their corresponding protocol methods, runtime implementations, and code modules in the repository.

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Instruction["\"Click the login button\" (User instruction)"]
        PageAccess["Active Page Access"]
    end

    subgraph "ProtocolMethods"
        Init["stagehand.init"]
        Act["stagehand.act"]
        Observe["stagehand.observe"]
        Extract["stagehand.extract"]
        ActivePage["context.active_page"]
    end

    subgraph "ExtensionRuntime"
        SW["service-worker.ts"]
        RPCRouter["rpcRouter.ts"]
        RuntimeImpl["runtime.ts"]
        PageImpl["Page"]
    end

    Instruction --> Act
    Act --> SW
    SW --> RPCRouter
    RPCRouter --> RuntimeImpl
    RuntimeImpl --> PageImpl
    Init --> SW
    PageAccess --> ActivePage
    ActivePage --> PageImpl
```

Sources:  
[packages/protocol/stagehand.v4.json:7-160](),  
[packages/extension/runtime.ts:139-196](),  
[packages/extension/understudy/page.ts:181-187]()  

---

## Child Pages

- [Stagehand Class and Initialization (v4)](#3.1) — Covers `Stagehand` object lifecycle and factory pattern.  
- [Browser Connection Layer (CDP and Understudy)](#3.2) — Details CDP management and the `Understudy` abstraction.  
- [Browser Factories and Session Management](#3.3) — Documents browser launch/connect sequences and session lifecycles.  
- [Page, Frame, and Context Management](#3.4) — Explores page/frame/context classes and multi-page workflows.  
- [Protocol Layer and Extension Runtime](#3.5) — Describes JSON-RPC protocol, extension runtime architecture, and code generation.  
- [LLM Provider System](#3.6) — Explains the LLM provider abstraction and model selection system.  
- [Schema System and Type Safety](#3.7) — Discusses schema systems that enforce protocol and SDK typing.  
- [Error Handling and SDK Errors](#3.8) — Covers error types and cross-language error propagation strategies.

---

# Page: Stagehand Class and Initialization (v4)

# Stagehand Class and Initialization (v4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/webmcp.mdx](packages/docs/v4/basics/webmcp.mdx)
- [packages/docs/v4/reference/clipboard.mdx](packages/docs/v4/reference/clipboard.mdx)
- [packages/docs/v4/reference/context.mdx](packages/docs/v4/reference/context.mdx)
- [packages/docs/v4/reference/locator.mdx](packages/docs/v4/reference/locator.mdx)
- [packages/docs/v4/reference/response.mdx](packages/docs/v4/reference/response.mdx)
- [packages/docs/v4/reference/stagehand.mdx](packages/docs/v4/reference/stagehand.mdx)
- [packages/protocol/tests/protocol/object-model-protocol.test.ts](packages/protocol/tests/protocol/object-model-protocol.test.ts)
- [packages/protocol/tests/protocol/wire-casing.test.ts](packages/protocol/tests/protocol/wire-casing.test.ts)
- [packages/sdk-go/stagehand.go](packages/sdk-go/stagehand.go)
- [packages/sdk-python/tests/test_stagehand.py](packages/sdk-python/tests/test_stagehand.py)
- [packages/sdk-ts/src/locator.ts](packages/sdk-ts/src/locator.ts)
- [rules/ast-grep/sdk-parity.test.ts](rules/ast-grep/sdk-parity.test.ts)
- [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts](rules/oxlint/no-loose-json-schema-in-protocol-operations.ts)

</details>



## Purpose and Scope

This page documents the internal architecture and usage of the v4 `Stagehand` class, its initialization via the static `Stagehand.create()` factory method, the browser handle ownership pattern, the `close()` lifecycle, the `experimentalBatch()` API for executing batched JavaScript inside the extension service worker, and the `StagehandBrowser` abstraction. It covers details across the TypeScript, Python, and Go SDKs, emphasizing design, implementation, data flow, and protocol interactions.

Sources: `[packages/docs/v4/reference/stagehand.mdx:1-108]`, `[packages/sdk-go/stagehand.go:21-36]`

---

## Architecture and Static Factory Pattern (`Stagehand.create()`)

In Stagehand v4, initialization uses a factory-based model rather than public constructors. This ensures that any created `Stagehand` instance is fully initialized and bound to a valid browser handle before execution.

- **Static Factory Initialization:** `Stagehand.create()` (TypeScript/Python) and `stagehand.Create()` (Go) replace direct constructor calls [packages/docs/v4/reference/stagehand.mdx:31-38](), `[packages/sdk-go/stagehand.go:33-36]()`.
- **Private Constructors:** Direct instantiation is disabled via token validations or private visibility modifiers to guarantee proper session bootstrap.
- **Initialization Handshake:** The factory initiates an RPC client, sends initialization parameters (`stagehand.init`), and negotiates protocol versions.

### Diagram: Natural Language Space to Code Entity Space - Initialization

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigLaunch["Launch local browser or connect remote session"]
        ConfigAuth["Configure Model Gateway and API credentials"]
    end

    subgraph "CodeEntitySpace"
        BrowserHandle["StagehandBrowser ([packages/docs/v4/reference/stagehand.mdx:40-42])"]
        Factory["Stagehand.create() ([packages/docs/v4/reference/stagehand.mdx:31-38])"]
        GoCreate["stagehand.Create() ([packages/sdk-go/stagehand.go:33-36])"]
        InitMethod["stagehand.init RPC Method ([packages/sdk-go/stagehand.go:93-96])"]
    end

    ConfigLaunch -->|Provides handle| BrowserHandle
    ConfigAuth -->|Passes options| Factory
    BrowserHandle -->|Argument| Factory
    Factory -->|Invokes Go equivalent| GoCreate
    Factory -->|Executes wire call| InitMethod
```
Sources: `[packages/docs/v4/reference/stagehand.mdx:31-42]`, `[packages/sdk-go/stagehand.go:33-96]`

### Sequence Diagram: Initialization Handshake Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Factory as "Stagehand.create()"
    participant RPC as "protocolClient / RPCClient"
    participant Worker as "Extension Service Worker"

    Caller->>Factory: Create({ browser, apiKey, model })
    Factory->>RPC: Connect claimed browser
    Factory->>Worker: stagehand.init (protocolVersion, clientInfo, model)
    Worker-->>Factory: StagehandInitResult (initialized: true)
    Factory-->>Caller: Initialized Stagehand Instance
```
Sources: `[packages/sdk-go/stagehand.go:34-135]`, `[packages/docs/v4/reference/stagehand.mdx:31-82]`

---

## Browser Handle Ownership Pattern (`StagehandBrowser`)

The `StagehandBrowser` class represents the underlying browser session handle, encapsulating CDP connection properties, session metadata, and transport close hooks [packages/sdk-python/tests/test_stagehand.py:87-107]().

- **Caller Ownership:** The browser handle is provided by the caller via `localBrowser.launch()`, `browserbase.launch()`, or their connection equivalents [packages/docs/v4/reference/stagehand.mdx:40-42]().
- **Single Runtime Binding:** Each `StagehandBrowser` instance backs at most one `Stagehand` runtime [packages/docs/v4/reference/stagehand.mdx:40-42]().
- **Independent Lifecycle:** Closing `Stagehand` via `stagehand.close()` stops the runtime agent loop, but the browser handle remains open until explicitly closed by the caller [packages/docs/v4/reference/stagehand.mdx:100-107]().

Sources: `[packages/docs/v4/reference/stagehand.mdx:40-42]`, `[packages/sdk-python/tests/test_stagehand.py:87-107]`

---

## Lifecycle Management and `close()`

The `close()` method terminates the RPC session and releases protocol listeners associated with the `Stagehand` instance.

```typescript
await stagehand.close();
await browser.close();
```
`[packages/docs/v4/reference/stagehand.mdx:104-106]()`

- **Resource Cleanup:** In Go and TypeScript, `close()` tears down notification listeners, removes custom LLM route handlers, and closes the active RPC transport [packages/sdk-go/stagehand.go:94-98]().
- **Browser Persistence:** The browser session itself stays alive unless the caller explicitly calls `browser.close()` [packages/docs/v4/reference/stagehand.mdx:100-102]().

Sources: `[packages/docs/v4/reference/stagehand.mdx:100-107]`, `[packages/sdk-go/stagehand.go:94-98]`

---

## Advanced Execution via `experimentalBatch()`

`experimentalBatch()` allows executing self-contained asynchronous JavaScript callbacks directly inside the Stagehand extension service worker [packages/docs/v4/reference/stagehand.mdx:113-118]().

- **Reduced Round-Trips:** Commands executed within the batch callback route directly through the worker-local protocol context, bypassing individual SDK-to-browser round-trips [packages/docs/v4/reference/stagehand.mdx:115-117]().
- **Timeout and Isolation:** Batches enforce strict execution timeouts and run in isolated worker contexts where lexical closures cannot be captured [packages/sdk-python/tests/test_stagehand.py:145-204](), `[packages/sdk-go/stagehand.go:163-191]()`.

### Diagram: Natural Language Space to Code Entity Space - Batch Execution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Intent["Execute local batch actions inside service worker to reduce latency"]
    end

    subgraph "CodeEntitySpace"
        BatchTS["Stagehand.experimentalBatch() ([packages/docs/v4/reference/stagehand.mdx:127])"]
        BatchGo["Stagehand.ExperimentalBatch() ([packages/sdk-go/stagehand.go:163])"]
        BatchWire["stagehand.callback_batch RPC Method ([packages/sdk-python/tests/test_stagehand.py:186])"]
    end

    Intent -->|Invokes TS SDK| BatchTS
    Intent -->|Invokes Go SDK| BatchGo
    BatchTS -->|Dispatches wire call| BatchWire
    BatchGo -->|Dispatches wire call| BatchWire
```
Sources: `[packages/docs/v4/reference/stagehand.mdx:127-139]`, `[packages/sdk-go/stagehand.go:163-191]`, `[packages/sdk-python/tests/test_stagehand.py:186-201]`

Sources: `[packages/docs/v4/reference/stagehand.mdx:113-139]`, `[packages/sdk-go/stagehand.go:163-191]`, `[packages/sdk-python/tests/test_stagehand.py:145-204]`

---

## Cross-Language Parity and Protocol Initialization

All v4 SDKs maintain strict parity via the shared `stagehand.v4.json` protocol schema. The initialization payload sends structured versioning and client metadata to guarantee compatibility across TypeScript, Python, and Go implementations [rules/ast-grep/sdk-parity.test.ts:104-156]().

Sources: `[rules/ast-grep/sdk-parity.test.ts:104-156]`, `[packages/protocol/tests/protocol/object-model-protocol.test.ts:48-71]`

---

# Page: Browser Connection Layer (CDP and Understudy)

# Browser Connection Layer (CDP and Understudy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/clients/rpcClient.ts](packages/extension/clients/rpcClient.ts)
- [packages/extension/controllers/stagehandController.ts](packages/extension/controllers/stagehandController.ts)
- [packages/extension/metrics.ts](packages/extension/metrics.ts)
- [packages/extension/runtimeState.ts](packages/extension/runtimeState.ts)
- [packages/extension/tests/metrics.test.ts](packages/extension/tests/metrics.test.ts)
- [packages/extension/tests/rpc-client.test.ts](packages/extension/tests/rpc-client.test.ts)
- [packages/extension/tests/rpc-router.test.ts](packages/extension/tests/rpc-router.test.ts)
- [packages/extension/tests/runtime-state.test.ts](packages/extension/tests/runtime-state.test.ts)
- [packages/extension/tests/stagehand-tracing.test.ts](packages/extension/tests/stagehand-tracing.test.ts)
- [packages/extension/tracing.ts](packages/extension/tracing.ts)
- [packages/sdk-go/cdp_client.go](packages/sdk-go/cdp_client.go)
- [packages/sdk-go/cdp_client_test.go](packages/sdk-go/cdp_client_test.go)
- [packages/sdk-go/runtime_compatibility.go](packages/sdk-go/runtime_compatibility.go)
- [packages/sdk-go/runtime_compatibility_test.go](packages/sdk-go/runtime_compatibility_test.go)
- [packages/sdk-python/src/stagehand/__init__.py](packages/sdk-python/src/stagehand/__init__.py)
- [packages/sdk-python/src/stagehand/cdp_client.py](packages/sdk-python/src/stagehand/cdp_client.py)
- [packages/sdk-python/tests/test_cdp_client.py](packages/sdk-python/tests/test_cdp_client.py)
- [packages/sdk-ts/src/cdpClient.ts](packages/sdk-ts/src/cdpClient.ts)
- [packages/sdk-ts/src/index.ts](packages/sdk-ts/src/index.ts)
- [packages/sdk-ts/src/runtimeCompatibility.ts](packages/sdk-ts/src/runtimeCompatibility.ts)
- [packages/sdk-ts/tests/cdpClient.test.ts](packages/sdk-ts/tests/cdpClient.test.ts)
- [packages/sdk-ts/tests/cdpClientLifecycle.test.ts](packages/sdk-ts/tests/cdpClientLifecycle.test.ts)

</details>



This page details the browser connection layer in Stagehand v4, focusing on Chrome DevTools Protocol (CDP) connection management and the abstraction named *Understudy*—the embedded browser extension runtime. It covers the extension service worker, the RPC routing mechanism inside the extension, and how the SDK interacts with the runtime via RPC transported over CDP. 

This connection layer is foundational for Stagehand's multi-language parity, remote browser control, and AI-driven automation capabilities.

---

## Architecture Overview and Connection Hierarchy

The browser connection layer spans three main components:

1. **SDK Client Layer**  
   This is the public-facing SDK interface consuming Stagehand services. The primary classes involved:
   - `Stagehand` (`[packages/sdk-ts/src/stagehand.ts:1-250]()`)  
   - `RPCClient` (`[packages/extension/clients/rpcClient.ts:1-100]()`)  
   - `CDPClient` (`[packages/sdk-ts/src/cdpClient.ts:1-200]()`)

2. **CDP Transport Layer**  
   The transport layer is responsible for raw communication over the Chrome DevTools Protocol. It uses WebSocket or similar transport to send/receive messages to/from the browser (`[packages/sdk-ts/src/cdpClient.ts:127-142]()`, `[packages/sdk-go/cdp_client.go:52-57]()`).

3. **Extension Runtime Layer (Understudy)**  
   This is the in-browser environment realized as a service worker running the unpacked Stagehand extension code. It hosts the `RPCRouter` that dispatches incoming RPC requests to domain-specific controllers (e.g., `StagehandController`). The runtime maintains the persistent browser session state and orchestrates automation commands (`[packages/extension/rpcRouter.ts:1-70]()`, `[packages/extension/runtime.ts:1-100]()`).

```mermaid
graph TB
  subgraph SDK_Space ["SDK Space"]
    StagehandClient["Stagehand [packages/sdk-ts/src/stagehand.ts]"]
    RPCClient["RPCClient [packages/extension/clients/rpcClient.ts]"]
    CDPClient["CDPClient [packages/sdk-ts/src/cdpClient.ts]"]
  end

  subgraph Browser_CDP_Protocol ["Browser CDP Protocol"]
    WebSocket["WebSocketTransport [WebSocket]"]
  end

  subgraph Extension_Runtime_Space ["Extension Runtime Space"]
    ServiceWorker["ServiceWorker [service-worker.js]"]
    RPCRouter["RPCRouter [packages/extension/rpcRouter.ts]"]
    StagehandRuntime["StagehandRuntime [packages/extension/runtime.ts]"]
  end

  StagehandClient -->|calls RPC| RPCClient
  RPCClient -->|invokes CDP commands| CDPClient
  CDPClient -->|sends CDP messages| WebSocket
  WebSocket -->|delivers to| ServiceWorker
  ServiceWorker -->|dispatches RPC| RPCRouter
  RPCRouter -->|executes commands| StagehandRuntime
```
*Browser connection hierarchy bridging natural language concepts to code entities*

Sources:  
`[packages/sdk-ts/src/stagehand.ts:1-250]`, `[packages/sdk-ts/src/cdpClient.ts:1-200]`, `[packages/extension/rpcRouter.ts:1-70]`, `[packages/extension/runtime.ts:1-100]`

---

## CDP and JSON-RPC Transport

Stagehand uses a **custom JSON-RPC protocol encapsulated in CDP runtime bindings** to communicate between the SDK and extension runtime. Instead of calling automation APIs directly over CDP, RPC messages are tunneled via:

- An **SDK-initiated binding call** to `__stagehandReceiveFromHost` inside the browser extension runtime (`[packages/sdk-ts/src/cdpClient.ts:105-110]()`, `[packages/sdk-python/src/stagehand/cdp_client.py:25-29]()`).
- The extension worker processes the message via `RPCRouter` (`[packages/extension/rpcRouter.ts:1-70]()`).
- Responses and events return via a corresponding binding call `__stagehandSendToHost` (`[packages/sdk-ts/src/cdpClient.ts:4-7]()`, `[packages/sdk-go/cdp_client.go:22-25]()`).

### SDK Client Classes

All SDK languages implement two primary client classes:

- `CDPClient` manages the underlying WebSocket connection and CDP command multiplexing (`[packages/sdk-ts/src/cdpClient.ts:35-46]()`, `[packages/sdk-go/cdp_client.go:76-96]()`).
- `RPCClient` wraps JSON-RPC request/response management and sends RPC commands via `CDPClient` (`[packages/extension/clients/rpcClient.ts:1-50]()`).

These classes ensure minimal latency and consistent concurrency management. Implementations exist across languages:

| Language   | Package / File                                        |
|------------|------------------------------------------------------|
| TypeScript | `[packages/sdk-ts/src/cdpClient.ts:1-200]()`         |
| Python     | `[packages/sdk-python/src/stagehand/cdp_client.py:1-150]()` |
| Go         | `[packages/sdk-go/cdp_client.go:76-96]()`            |

Sources:  
`[packages/sdk-ts/src/cdpClient.ts:35-46]`, `[packages/sdk-python/src/stagehand/cdp_client.py:1-20]`, `[packages/sdk-go/cdp_client.go:76-96]`

### Bi-Directional Binding Message Flow

The JSON-RPC flow exchanged between the SDK and the extension service worker over CDP bindings:

```mermaid
sequenceDiagram
    participant SDK as "RPCClient [rpcClient.ts]"
    participant CDP as "CDPClient [cdpClient.ts]"
    participant WS as "WebSocketTransport"
    participant Worker as "ServiceWorker [service-worker.js]"
    participant Router as "RPCRouter [rpcRouter.ts]"

    Note over SDK,Worker: "JSON-RPC Request Flow"
    SDK->>CDP: "send(method, params)"
    CDP->>WS: "Runtime.evaluate(__stagehandReceiveFromHost(...))"
    WS->>Worker: "bindingCalled event"
    Worker->>Router: "RPCRouter.handle(request)"

    Note over SDK,Worker: "JSON-RPC Response Flow"
    Router->>Worker: "executes command and returns response"
    Worker->>WS: "Runtime.evaluate(__stagehandSendToHost(...))"
    WS->>CDP: "bindingCalled event"
    CDP->>SDK: "resolve RPC response promise"
```
*Sequence diagram of JSON-RPC requests and responses transported over CDP runtime bindings*

Sources:  
`[packages/sdk-ts/src/cdpClient.ts:102-107]`, `[packages/sdk-python/src/stagehand/cdp_client.py:18-28]`, `[packages/sdk-go/cdp_client.go:21-25]`, `[packages/extension/tests/rpc-client.test.ts:32-51]`

---

## Extension Runtime and RPC Router

The Stagehand extension running inside the browser is implemented as a **service worker** that acts as a persistent RPC server (`[packages/extension/runtime.ts:1-100]()`). 

### RPCRouter

The `RPCRouter` (`[packages/extension/rpcRouter.ts:1-70]()`) receives incoming JSON-RPC requests, dispatches them to the appropriate domain controller, and returns responses:

- **Stagehand Controller:** Entry point for core actions like `stagehand.act`, `stagehand.extract`, and lifecycle management (`[packages/extension/controllers/stagehandController.ts:1-50]()`).
- **Page Controller:** Manages page navigation commands and DOM interaction requests.
- **Context Controller:** Maintains browser context state and storage.
- **CallbackBatch Controller:** Executes experimental callback batch APIs for JS code injection batches.

This dispatch mechanism isolates concerns and provides the extension a modular architecture.

### StagehandRuntime (Understudy)

The `StagehandRuntime` class (`[packages/extension/runtime.ts:1-100]()`) maintains persistent state inside the service worker, including:

- The current browser session and pages.
- Active logging and diagnostics contexts.
- Config and environment flags controlling runtime behavior (`[packages/extension/runtimeState.ts:1-12]()`).

Together, the RPC router and runtime enable Stagehand to handle AI-driven automation commands directly inside the browser.

Sources:  
`[packages/extension/rpcRouter.ts:1-70]`, `[packages/extension/runtime.ts:1-100]`, `[packages/extension/controllers/stagehandController.ts:1-50]`, `[packages/extension/runtimeState.ts:1-40]`

---

## Experimental Batch and Callback Execution

Stagehand provides an **experimental batch execution API** that lets SDK users send JavaScript callback functions from client code directly into the extension runtime with minimal serialization overhead (`[packages/sdk-ts/src/batch.js:56-64]()`).

### Pipeline

- The user defines callbacks on the SDK side.
- The SDK serializes the callback using `Function.prototype.toString()`.
- The serialized function is embedded inside a batch RPC method call.
- The `CDPClient` constructs an evaluation expression embedding the callback and a helper for function naming (`__name`) (`[packages/sdk-ts/src/cdpClient.ts:82-88]()`, `[packages/sdk-python/src/stagehand/cdp_client.py:31-47]()`).
- The runtime executes this callback inside the extension context.

This approach reduces latency and allows faster execution of composite workflows in-browser.

Sources:  
`[packages/sdk-ts/src/cdpClient.ts:79-107]`, `[packages/sdk-python/src/stagehand/cdp_client.py:31-47]`, `[packages/extension/tests/rpc-router.test.ts:170-195]`

---

## Connection Lifecycle, Version Negotiation, and Error Handling

### Initialization Sequence

When `Stagehand.create()` is called, the SDK undertakes a multi-step asynchronous lifecycle to establish a CDP connection and initialize the extension runtime:

1. **Resolve the browser CDP WebSocket URL** via `resolveBrowserWebSocketUrl` (`[packages/sdk-ts/src/cdpClient.ts:75-80]()`).
2. **Load or detect the unpacked Stagehand extension** via `loadUnpackedExtension` and `waitForServiceWorker` (`[packages/sdk-ts/src/cdpClient.ts:35-46]()`).
3. **Attach to the extension service worker target** (`[packages/sdk-python/tests/test_cdp_client.py:93-108]()`).
4. **Wait for the runtime readiness marker** to ensure the extension is ready (`[packages/sdk-ts/tests/cdpClientLifecycle.test.ts:200-210]()`).
5. **Negotiate runtime protocol compatibility** via `negotiateRuntimeCompatibility` (`[packages/sdk-ts/src/runtimeCompatibility.ts:10-16]()`, `[packages/sdk-go/runtime_compatibility_test.go:11-171]()`) to confirm SDK and runtime versions match.

```mermaid
graph TB
  subgraph Init_Workflow ["Initialization Workflow"]
    ResolveURL["resolveBrowserWebSocketUrl [cdpClient.ts]"]
    LoadExtension["loadUnpackedExtension [cdpClient.ts]"]
    WaitWorker["waitForServiceWorker [cdpClient.ts]"]
    Negotiate["negotiateRuntimeCompatibility [runtimeCompatibility.ts]"]
  end

  ResolveURL --> LoadExtension
  LoadExtension --> WaitWorker
  WaitWorker --> Negotiate
```
*Initialization workflow connecting CDP resolution to protocol compatibility negotiation*

Sources:  
`[packages/sdk-ts/src/cdpClient.ts:65-77]`, `[packages/sdk-ts/src/runtimeCompatibility.ts:60-115]`, `[packages/sdk-go/cdp_client.go:170-178]`, `[packages/sdk-go/runtime_compatibility_test.go:99-156]`

### Error Mapping and Recovery

The `CDPClient` converts low-level protocol errors into domain-specific exceptions:

- `StagehandRuntimeIncompatibleError` signals runtime version mismatches (`[packages/sdk-ts/src/cdpClient.ts:121-155]()`, `[packages/sdk-python/src/stagehand/cdp_client.py:89-111]()`).
- Network or connection errors propagate as specialized connection errors such as `CDPConnectionClosedError` (`[packages/sdk-ts/src/cdpClient.ts:205-208]()`, `[packages/sdk-go/cdp_client.go:33-37]()`).
- This error mapping is implemented consistently across TypeScript, Python, and Go SDKs to enable unified error handling.

Sources:  
`[packages/sdk-ts/src/cdpClient.ts:118-208]`, `[packages/sdk-python/src/stagehand/cdp_client.py:89-111]`, `[packages/sdk-go/cdp_client.go:33-37]`, `[packages/sdk-go/runtime_compatibility_test.go:11-171]`

---

## Understudy: Frame and Locator Coordination

The connection layer integrates closely with the **Understudy locator system** inside the extension to resolve elements and frames reliably.

### FrameLocator and Locator Classes

- The **FrameLocator** abstraction (`[packages/extension/understudy/frameLocator.ts:1-50]()`) resolves chained iframe selectors into concrete frame references, with retry and readiness budgets for locator world initialization.
- The **Locator** class (`[packages/extension/understudy/locator.ts:1-50]()`) represents a CDP-scoped element locator that performs element interaction commands directly through CDP isolated worlds.
- The **DeepLocatorDelegate** (`[packages/extension/understudy/deepLocator.ts:1-50]()`) supports complex deep XPath selectors crossing iframe boundaries and chained locator syntax (`>>`).

These abstractions ensure element interactions are safe, correct, and efficient across cross-origin iframes and shadow DOMs.

```mermaid
graph TB
  subgraph Understudy_Locator_Layer ["Understudy Locator Layer"]
    FrameLocator["FrameLocator [frameLocator.ts]"]
    Locator["Locator [locator.ts]"]
    DeepLocator["DeepLocatorDelegate [deepLocator.ts]"]
    ExecutionContexts["executionContexts [executionContextRegistry.ts]"]
  end

  FrameLocator -->|resolves to frame| Locator
  DeepLocator -->|resolves using| FrameLocator
  Locator --> ExecutionContexts
```
*Understudy locator coordination hierarchy*

Sources:  
`[packages/extension/understudy/frameLocator.ts:1-185]`, `[packages/extension/understudy/locator.ts:1-181]`, `[packages/extension/understudy/deepLocator.ts:1-199]`, `[packages/extension/understudy/executionContextRegistry.ts:1-100]`

---

## Summary

The Browser Connection Layer in Stagehand v4 establishes a robust, extensible, and multi-language-compatible foundation for remote browser automation:

- The SDK connects over the Chrome DevTools Protocol using `CDPClient`.
- JSON-RPC commands traverse from the SDK through the CDP transport to the extension service worker.
- The service worker runs the *Understudy* runtime (`StagehandRuntime`) and dispatches commands via `RPCRouter`.
- The runtime hosts frame locators and isolated execution contexts, enabling rich element querying and interaction.
- Powerful lifecycle management includes extension loading, runtime readiness detection, protocol version negotiation, and error handling.
- Experimental features support in-browser callback batch execution to improve performance for complex scripted automations.

Sources:  
`[packages/sdk-ts/src/stagehand.ts:1-250]`, `[packages/sdk-ts/src/cdpClient.ts:1-208]`, `[packages/sdk-python/src/stagehand/cdp_client.py:1-150]`, `[packages/sdk-go/cdp_client.go:1-178]`, `[packages/extension/rpcRouter.ts:1-70]`, `[packages/extension/runtime.ts:1-100]`

---

# Page: Browser Factories and Session Management

# Browser Factories and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk-go/browserbase_client_test.go](packages/sdk-go/browserbase_client_test.go)
- [packages/sdk-go/browserbase_session.go](packages/sdk-go/browserbase_session.go)
- [packages/sdk-go/browserbase_session_test.go](packages/sdk-go/browserbase_session_test.go)
- [packages/sdk-go/chrome_launcher.go](packages/sdk-go/chrome_launcher.go)
- [packages/sdk-go/chrome_launcher_test.go](packages/sdk-go/chrome_launcher_test.go)
- [packages/sdk-python/src/stagehand/_sdk_identity.py](packages/sdk-python/src/stagehand/_sdk_identity.py)
- [packages/sdk-python/src/stagehand/browser.py](packages/sdk-python/src/stagehand/browser.py)
- [packages/sdk-python/src/stagehand/browserbase_session.py](packages/sdk-python/src/stagehand/browserbase_session.py)
- [packages/sdk-python/src/stagehand/client_models.py](packages/sdk-python/src/stagehand/client_models.py)
- [packages/sdk-python/src/stagehand/client_types.py](packages/sdk-python/src/stagehand/client_types.py)
- [packages/sdk-python/src/stagehand/stagehand.py](packages/sdk-python/src/stagehand/stagehand.py)
- [packages/sdk-python/tests/test_browser.py](packages/sdk-python/tests/test_browser.py)
- [packages/sdk-python/tests/test_browserbase_session.py](packages/sdk-python/tests/test_browserbase_session.py)
- [packages/sdk-python/tests/test_sdk_identity.py](packages/sdk-python/tests/test_sdk_identity.py)
- [packages/sdk-ts/src/browser/browserbaseSession.ts](packages/sdk-ts/src/browser/browserbaseSession.ts)
- [packages/sdk-ts/src/browser/factories.ts](packages/sdk-ts/src/browser/factories.ts)
- [packages/sdk-ts/src/browser/localBrowser.ts](packages/sdk-ts/src/browser/localBrowser.ts)
- [packages/sdk-ts/src/clientSchemas.ts](packages/sdk-ts/src/clientSchemas.ts)
- [packages/sdk-ts/src/sdkIdentity.ts](packages/sdk-ts/src/sdkIdentity.ts)
- [packages/sdk-ts/tests/browser/browserbaseSession.test.ts](packages/sdk-ts/tests/browser/browserbaseSession.test.ts)
- [packages/sdk-ts/tests/browser/factories.test.ts](packages/sdk-ts/tests/browser/factories.test.ts)
- [packages/sdk-ts/tests/browser/localBrowser.test.ts](packages/sdk-ts/tests/browser/localBrowser.test.ts)
- [tests/fixtures/local-browser-default-flags.json](tests/fixtures/local-browser-default-flags.json)

</details>



This page documents the Stagehand v4 browser factory functions, session lifecycle management, and Browserbase-specific features. Stagehand abstracts browser connection and session creation through two primary factory modules: `localBrowser` and `browserbase`.

---

## Purpose and Scope

The browser factories and session management layer bridges environment provisioning (local processes or cloud-hosted infrastructure) with the Stagehand runtime. It handles process spawning, Chrome flag customization, extension injection, session metadata tagging, keep-alive behaviors, and deterministic cleanup.

Sources:
[packages/sdk-ts/src/browser/factories.ts:59-170](),
[packages/sdk-python/src/stagehand/stagehand.py:117-183](),
[packages/sdk-python/src/stagehand/browser.py:94-188]()

---

## Browser Factories Architecture

Stagehand exposes two primary browser factories: `localBrowser` for managing local Chrome instances running on the host machine, and `browserbase` for managing cloud-hosted Browserbase sessions. Both provide `launch()` and `connect()` methods producing a `StagehandBrowser` handle.

Title: "Browser Factory and Session Flow"
```mermaid
graph TD
    subgraph "Environment Factories"
        LB_L["localBrowser.launch()"] -- "Spawns Chrome process" --> SB["StagehandBrowser"]
        LB_C["localBrowser.connect()"] -- "Connect to running CDP" --> SB
        BB_L["browserbase.launch()"] -- "Create cloud session" --> SB
        BB_C["browserbase.connect()"] -- "Reattach to session" --> SB
    end

    SB --> S_CREATE["Stagehand.create()"]

    subgraph "Initialization Layer"
        S_CREATE --> S_INIT["Stagehand._initialize()"]
        S_INIT --> CDP["CDPClient.connect()"]
        S_INIT --> EXT["Extension Injection & Init"]
    end

    subgraph "Session Lifecycle"
        S_CLOSE["Stagehand.close()"] --> B_CLOSE["StagehandBrowser.close()"]
        B_CLOSE --> REL["Release resources (Browser.close, Session.release)"]
        B_CLOSE --> CLN["Cleanup profile/extension"]
    end
```
Sources:
[packages/sdk-ts/src/browser/factories.ts:59-170](),
[packages/sdk-python/src/stagehand/browser.py:94-188](),
[packages/sdk-ts/src/browser/localBrowser.ts:104-143]()

### Local Browser Factory (`localBrowser`)

The `localBrowser` factory parses options through `LocalBrowserLaunchOptionsSchema` and `LocalBrowserConnectOptionsSchema` [packages/sdk-ts/src/clientSchemas.ts:28-63](), applying Stagehand-specific default flags (`_DEFAULT_CHROME_FLAGS`) to ensure clean automation without disabling extensions [packages/sdk-ts/src/browser/localBrowser.ts:14-43](), [packages/sdk-go/chrome_launcher.go:29-58]().

| Method      | Description                                                                                                                               | Key Options                                            |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------|
| `launch()`  | Spawns a new Chrome process with Stagehand default flags and manages temporary profiles.                                                  | `headless`, `executablePath`, `userDataDir`, `args`, `keepAlive` |
| `connect()` | Connects via an existing Chrome DevTools Protocol (CDP) URL.                                                                              | `cdpUrl`                                               |

Sources:
[packages/sdk-ts/src/browser/factories.ts:71-140](),
[packages/sdk-ts/src/browser/localBrowser.ts:104-168](),
[packages/sdk-python/src/stagehand/browser.py:119-190]()

### Browserbase Factory (`browserbase`)

The `browserbase` factory manages sessions hosted on the Browserbase cloud platform using `BrowserbaseLaunchOptionsSchema` and `BrowserbaseConnectOptionsSchema` [packages/sdk-ts/src/clientSchemas.ts:108-129]().

| Method      | Description                                                                                                               | Key Options                          |
|-------------|---------------------------------------------------------------------------------------------------------------------------|------------------------------------|
| `launch()`  | Creates a new Browserbase session, uploads the bundled Stagehand extension if needed, and returns a connected browser handle. | `region`, `proxies`, `keepAlive`, `browserSettings`, `apiKey` |
| `connect()` | Reconnects to an existing Browserbase session by ID using the Browserbase API to retrieve session metadata.                  | `sessionId`, `apiKey`               |

Sources:
[packages/sdk-ts/src/browser/factories.ts:142-177](),
[packages/sdk-python/src/stagehand/browserbase_session.py:87-157]()

---

## Session Lifecycle and Claiming

`StagehandBrowser` handles track whether they are already claimed (attached) to a Stagehand instance via `_claim_browser()`, enforcing exclusive access and preventing multiple `Stagehand` instances from binding to the same browser session [packages/sdk-python/src/stagehand/browser.py:192-204](), [packages/sdk-ts/src/browser/factories.ts:11-15]().

Title: "Session Claiming and Lifecycle State"
```mermaid
graph TD
    subgraph "Code Entity Space"
        LF["localBrowser.launch()"] --> SB["StagehandBrowser"]
        BF["browserbase.launch()"] --> SB
        SB --> CLM["_claim_browser()"]
        CLM --> S_CREATE["Stagehand.create()"]
        S_CREATE --> INI["Stagehand._initialize()"]
        SB --> CLS["StagehandBrowser.close()"]
        CLS --> REL["_run_browser_terminal_callback()"]
    end
```
Sources:
[packages/sdk-ts/src/browser/factories.ts:63-176](),
[packages/sdk-python/src/stagehand/browser.py:119-204]()

---

## KeepAlive and Cleanup Semantics

The `keepAlive` option controls whether the underlying browser process or cloud session stays active when the SDK handle is closed:

| KeepAlive Value | Behavior                                                                                                         |
|-----------------|------------------------------------------------------------------------------------------------------------------|
| `false` (default) | `browser.close()` terminates the local Chrome process or releases the Browserbase session.                       |
| `true`           | Local browser CDP connection is closed without terminating the Chrome process. Browserbase session remains active. |

Failed launches trigger automatic cleanup routines, releasing partially initialized sessions or removing temporary Chrome profiles [packages/sdk-ts/tests/browser/factories.test.ts:80-188](), [packages/sdk-python/src/stagehand/browser.py:82-111](), [packages/sdk-go/browserbase_session.go:107-117]().

Sources:
[packages/sdk-ts/src/browser/factories.ts:83-165](),
[packages/sdk-ts/tests/browser/factories.test.ts:84-189](),
[packages/sdk-python/src/stagehand/browser.py:97-113]()

---

## Browserbase Features and Reconnection

### Multi-Region Support

Browserbase sessions can be routed to different geographic regions through the `region` option using `BrowserbaseRegion`:
- `us-west-2` (US West - Oregon)
- `us-east-1` (US East - N. Virginia)
- `eu-central-1` (Europe - Frankfurt)
- `ap-southeast-1` (Asia Pacific - Singapore)

Sources:
[packages/sdk-python/src/stagehand/browser.py:20-25](),
[packages/sdk-go/browserbase_session.go:25-30](),
[packages/sdk-ts/tests/browser/browserbaseSession.test.ts:17-21]()

### Session Metadata and Observability

Stagehand injects SDK identity metadata into cloud sessions upon creation, tagging sessions with language and version information for observability.

Title: "Session Observability Entity Map"
```mermaid
graph LR
    subgraph "Code Entities"
        SB["StagehandBrowser"] -- "has" --> PID["provider"]
        SB -- "has" --> ORG["origin"]
        SB -- "holds" --> SID["session_id"]
    end

    subgraph "Internal Metadata"
        SB -- "contains" --> WIM["_WorkerInitMetadata"]
        WIM -- "identifies" --> AK["apiKey"]
        WIM -- "identifies" --> BSM["BrowserSessionMetadata"]
    end
```
Sources:
[packages/sdk-python/src/stagehand/browser.py:121-190](),
[packages/sdk-ts/src/browser/index.ts:1-50]()

---

## Error Handling and Session Management

Stagehand defines explicit error classes for session and connection failures:
- `BrowserbaseSessionError`: Raised on Browserbase API failures (e.g., invalid keys or missing sessions) [packages/sdk-python/src/stagehand/browserbase_session.py:19-20]().
- `CDPConnectionClosedError`: Raised when the WebSocket connection closes unexpectedly [packages/sdk-python/src/stagehand/browser.py:31](), [packages/sdk-ts/tests/browser/factories.test.ts:116-120]().
- `StagehandInitDeadlineError`: Raised when initialization times out [packages/sdk-ts/src/browser/factories.ts:34]().

Sources:
[packages/sdk-python/src/stagehand/browserbase_session.py:19-20](),
[packages/sdk-python/src/stagehand/browser.py:31](),
[packages/sdk-ts/src/browser/factories.ts:34](),
[packages/sdk-ts/tests/browser/factories.test.ts:57-60]()

---

# Page: Page, Frame, and Context Management

# Page, Frame, and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/best-practices/deployments.mdx](packages/docs/v3/best-practices/deployments.mdx)
- [packages/docs/v3/first-steps/ai-rules.mdx](packages/docs/v3/first-steps/ai-rules.mdx)
- [packages/docs/v3/first-steps/installation.mdx](packages/docs/v3/first-steps/installation.mdx)
- [packages/docs/v3/integrations/playwright.mdx](packages/docs/v3/integrations/playwright.mdx)
- [packages/docs/v3/integrations/puppeteer.mdx](packages/docs/v3/integrations/puppeteer.mdx)
- [packages/docs/v3/integrations/vercel/configuration.mdx](packages/docs/v3/integrations/vercel/configuration.mdx)
- [packages/docs/v3/migrations/v2.mdx](packages/docs/v3/migrations/v2.mdx)
- [packages/docs/v3/references/clipboard.mdx](packages/docs/v3/references/clipboard.mdx)
- [packages/docs/v3/references/context.mdx](packages/docs/v3/references/context.mdx)
- [packages/extension/controllers/pageController.ts](packages/extension/controllers/pageController.ts)
- [packages/extension/understudy/frame.ts](packages/extension/understudy/frame.ts)
- [packages/extension/understudy/page.ts](packages/extension/understudy/page.ts)
- [packages/extension/understudy/pdf.test.ts](packages/extension/understudy/pdf.test.ts)
- [packages/extension/understudy/screenshotUtils.test.ts](packages/extension/understudy/screenshotUtils.test.ts)
- [packages/extension/understudy/screenshotUtils.ts](packages/extension/understudy/screenshotUtils.ts)
- [packages/protocol/json-rpc/wire-casing.ts](packages/protocol/json-rpc/wire-casing.ts)
- [packages/sdk-go/internal/extensionassets/stagehand-extension.zip](packages/sdk-go/internal/extensionassets/stagehand-extension.zip)
- [scripts/test-integration.ts](scripts/test-integration.ts)

</details>



## Purpose and Scope

This page documents how Stagehand manages `BrowserContext`, `Page`, and `Frame` abstractions to enable robust multi-page workflows, iframe/OOPIF management, domain policies enforcement, clipboard interaction, and active page tracking. It details the internal design and data flow of underlying CDP session mapping, frame registries, WebMCP tool discovery/invocation, navigation response tracking, and screenshot coordination across frames.

Sources: `[packages/docs/v3/references/context.mdx:20-30]()`, `[packages/extension/understudy/page.ts:65-77]()`

---

## Core Abstractions and Ownership Hierarchy

Stagehand structures browser automation around a strict ownership hierarchy rooted in the browser session container and descending into contexts, pages, and frames.

Each `Page` maps to a top-level browser target corresponding to a main tab or window (`[packages/extension/understudy/page.ts:65-77]()`). It owns one or more CDP sessions: the main session plus adopted out-of-process iframes (`Target.attachToTarget` with `flatten: true`). The page instance contains a `FrameRegistry` responsible for tracking the full frame tree topology and mapping each frame to the correct CDP session (`[packages/extension/understudy/page.ts:181-187]()`).

The `BrowserContext` manages multiple pages (tabs) as a container with shared policies, headers, and injected scripts (`[packages/docs/v3/references/context.mdx:20-23]()`).

Title: "Browser Automation Hierarchy Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BrowserWindow["Browser Tab or Window"]
        SessionContainer["Browser Context or Session"]
        Subframe["Nested IFrame or OOPIF"]
    end

    subgraph "CodeEntitySpace"
        PageClass["Page (packages/extension/understudy/page.ts)"]
        ContextClass["BrowserContext (packages/docs/v3/references/context.mdx)"]
        FrameRegistryClass["Frame & FrameRegistry (packages/extension/understudy/frame.ts)"]
    end

    BrowserWindow -->|managed by| PageClass
    SessionContainer -->|managed by| ContextClass
    Subframe -->|tracked via| FrameRegistryClass
```

Sources: `[packages/docs/v3/references/context.mdx:20-30]()`, `[packages/extension/understudy/page.ts:65-187]`, `[packages/extension/understudy/frame.ts:32-44]()`

---

## BrowserContext Session Management

The `BrowserContext` abstraction encapsulates an isolated browser environment, hosting multiple open pages (tabs). It shares cookies, extra HTTP headers, domain policies, clipboard state, and JavaScript initialization scripts among all its pages (`[packages/docs/v3/references/context.mdx:20-23]()`).

### Key APIs and Behaviors

- `newPage(url?: string): Promise<Page>`  
  Creates a new page/tab optionally navigated to `url`. The new page becomes the active page of the context (`[packages/docs/v3/references/context.mdx:34-51]()`).

- `pages(): Page[]`  
  Returns an array of all open pages in the context, ordered from oldest to newest (`[packages/docs/v3/references/context.mdx:52-61]()`).

- `activePage(): Page | undefined`  
  Returns the most recently active page or `undefined` if none exist (`[packages/docs/v3/references/context.mdx:62-76]()`).

- `setActivePage(page: Page): void`  
  Marks the specified `page` as active. In headed mode, this brings the page to the foreground and sets it as default for operations (`[packages/docs/v3/references/context.mdx:77-93]()`).

- `addInitScript(script, arg?): Promise<void>`  
  Injects JavaScript that runs before any other scripts on all pages in the context, including those created after the call (`[packages/docs/v3/references/context.mdx:94-126]()`).

- `setExtraHTTPHeaders(headers): Promise<void>`  
  Configures HTTP headers sent with every request made by pages in the context (`[packages/docs/v3/references/context.mdx:142-162]()`).

- `setDomainPolicy(policy): Promise<void>`  
  Installs a domain-level allow/block policy enforced on HTTP(S) requests for all pages in the context (`[packages/docs/v3/references/context.mdx:183-208]()`).

Sources: `[packages/docs/v3/references/context.mdx:20-208]()`

---

## Clipboard API Integration

Browser clipboard functionality is accessed via a clipboard interface attached to the browser context and coordinated with active page focus states (`[packages/docs/v3/references/context.mdx:15-18]()`).

### Clipboard Methods Overview

- `readText()` / `writeText(text)`  
  Read and write plain text to the system clipboard.
- `clear()`  
  Clears clipboard contents.
- `copy()` / `cut()` / `paste()`  
  Dispatches simulated clipboard operations targeting the active page or an optionally specified page.

Sources: `[packages/docs/v3/references/context.mdx:15-18]()`

---

## Frame and OOPIF Handling

Stagehand supports native handling of complex page structures involving cross-site iframes, including out-of-process iframes (OOPIFs).

### FrameRegistry as the Truth

Each `Page` instance owns a `FrameRegistry` (`[packages/extension/understudy/page.ts:185-187]()`) which:

- Tracks the entire frame tree topology with parent/child relationships (`[packages/extension/understudy/page.ts:65-77]()`).
- Maps each frame identifier (`frameId`) to the owning CDP session (`[packages/extension/understudy/page.ts:65-77]()`).
- Handles frame lifecycle events like attachment, detachment, and frame swaps (`[packages/extension/understudy/page.ts:65-77]()`).

### Frame Evaluation and Locators

The `Frame` class provides session-bound primitives such as `evaluate()` (`[packages/extension/understudy/frame.ts:132-188]()`), `getNodeAtLocation()` (`[packages/extension/understudy/frame.ts:52-68]()`), and `getAccessibilityTree()` (`[packages/extension/understudy/frame.ts:95-123]()`).

Title: "Frame Topology and Tool Integration Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FrameTraversal["Cross-Iframe Selector Hop"]
        WebMCPDiscovery["Page-Provided Tools"]
    end

    subgraph "CodeEntitySpace"
        DeepLocator["deepLocatorFromPage (packages/extension/understudy/page.ts)"]
        FrameReg["FrameRegistry (packages/extension/understudy/page.ts)"]
        PageTools["Page.sessions (packages/extension/understudy/page.ts)"]
    end

    FrameTraversal -->|resolved by| DeepLocator
    FrameTraversal -->|tracked by| FrameReg
    WebMCPDiscovery -->|enumerated via| PageTools
```

Sources: `[packages/extension/understudy/page.ts:65-187]`, `[packages/extension/understudy/frame.ts:32-188]()`

---

## WebMCP - Web Model Context Protocol

WebMCP is a protocol allowing web pages to expose programmatic tools directly to the automation layer.

### Page-Level Tools & Sessions

- `Page` manages multiple CDP sessions (`[packages/extension/understudy/page.ts:183-183]()`) and aggregates tools exposed across main and OOPIF sessions.
- Tool descriptors include metadata such as `name`, `description`, `inputSchema`, `annotations`, and `frameId` (`[packages/extension/understudy/page.ts:158-169]()`).
- Invocations are tracked with asynchronous handles returning terminal statuses (`Completed`, `Canceled`, `Error`) (`[packages/extension/understudy/page.ts:106-112]()`).

Sources: `[packages/extension/understudy/page.ts:13-187]()`

---

## Navigation Responses

Page operations return a `Response` object representing the final main document response (`[packages/extension/understudy/page.ts:46-46]()`).

### Response Characteristics

- Properties like URL, status code, and headers are available immediately as metadata without extra IPC overhead.
- Payload methods fetch body bytes asynchronously via CDP on demand.

Sources: `[packages/extension/understudy/page.ts:43-46]()`

---

## Summary of Key Interfaces

| Abstraction | Role / Responsibility | Key Code Files |
|-------------|-----------------------|----------------|
| **BrowserContext** | Manages multiple pages (tabs), cookies, headers, domain policies, and JS init scripts. | `[packages/docs/v3/references/context.mdx:20-208]()` |
| **Page** | Represents a top-level target tab, owning main and OOPIF sessions, navigation, screenshot, and WebMCP APIs. | `[packages/extension/understudy/page.ts:181-187]()` |
| **Frame** | Session-bound handle to a specific DOM frame (`frameId`), executing evaluations and node lookups. | `[packages/extension/understudy/frame.ts:32-44]()` |
| **Response** | Encapsulates network response metadata and lazy body retrieval. | `[packages/extension/understudy/page.ts:43-46]()` |

Sources: `[packages/docs/v3/references/context.mdx:20-208]`, `[packages/extension/understudy/page.ts:43-187]`, `[packages/extension/understudy/frame.ts:32-44]`

---

# Page: Protocol Layer and Extension Runtime

# Protocol Layer and Extension Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/runtime.ts](packages/extension/runtime.ts)
- [packages/extension/tests/stagehand-clients.test.ts](packages/extension/tests/stagehand-clients.test.ts)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/protocol/tests/protocol/page-command-schemas.test.ts](packages/protocol/tests/protocol/page-command-schemas.test.ts)
- [packages/protocol/tests/protocol/schema-registry.test-d.ts](packages/protocol/tests/protocol/schema-registry.test-d.ts)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models.gen.go](packages/sdk-go/models.gen.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-go/page_test.go](packages/sdk-go/page_test.go)
- [packages/sdk-python/src/stagehand/_generated/input_types.py](packages/sdk-python/src/stagehand/_generated/input_types.py)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/objectWrapper.test.ts](packages/sdk-ts/tests/objectWrapper.test.ts)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)
- [rules/ast-grep/sdk-field-pipeline.test.ts](rules/ast-grep/sdk-field-pipeline.test.ts)

</details>



## Purpose and Scope

This page provides an in-depth technical discussion of the Stagehand v4 protocol layer and the browser extension runtime. It focuses on the central protocol schema (`stagehand.v4.json`), which defines the JSON-RPC API surface used between SDKs (TypeScript, Python, and Go) and the browser runtime [packages/protocol/stagehand.v4.json:1-10](). It also elaborates the extension architecture: the service worker, content script, and runtime handler implementation [packages/extension/runtime.ts:130-193](). A key theme is how the protocol-driven design enables strict SDK parity through automated code generation across supported languages [packages/sdk-python/tests/test_generated_models.py:15-32](), [packages/sdk-go/models_test.go:12-70]().

Sources: [packages/protocol/stagehand.v4.json:1-10](), [packages/extension/runtime.ts:130-193](), [packages/sdk-python/tests/test_generated_models.py:15-32](), [packages/sdk-go/models_test.go:12-70]()

---

## Protocol-First Architecture and `stagehand.v4.json`

Stagehand v4 is architected around a **protocol-first** design, where all RPC methods, parameters, and result types are formally defined in a single JSON schema file: `stagehand.v4.json` [packages/protocol/stagehand.v4.json:1-10](). This schema is the source of truth for the entire v4 API set, encompassing broad namespaces such as:

- `stagehand.*` — core AI-driven operations (e.g., `act`, `extract`, `observe`) [packages/protocol/stagehand.v4.json:35-73]()
- `context.*` — browser context management (e.g., pages, cookies, domain policies) [packages/protocol/stagehand.v4.json:113-223]()
- `page.*` — page-level interactions (e.g., `goto`, `click`, `screenshot`)
- `locator.*` — element locator actions (e.g., `click`, `fill`, `hover`)
- `llm.*` — language model generation requests [packages/protocol/stagehand.v4.json:100-112]()

The schema defines each method as an object with strict `params` and `result` sub-schemas, ensuring consistency and enabling typed code generation [packages/protocol/stagehand.v4.json:35-73]().

### Mapping Natural Language Concepts to Protocol Entities

Below is a diagram bridging the conceptual "natural language" operations to internal protocol method names and further to concrete generated code entities in different SDKs:

```mermaid
graph TD
    subgraph NL ["Natural Language Space"]
        NL_Act["Semantic Action Execution (act)"]
        NL_Nav["Page Navigation"]
        NL_Extract["Structured Data Extraction (extract)"]
        NL_Loc["Element Interaction (locator.click)"]
    end

    subgraph Protocol ["Protocol Schema Space (stagehand.v4.json)"]
        P_Act["stagehand.act"]
        P_Goto["page.goto"]
        P_Extract["stagehand.extract"]
        P_Click["locator.click"]
    end

    subgraph Code ["Code Entity Space"]
        TS_Act["TS SDK: Stagehand.act()\nrpcClient.send(StagehandMethods.stagehandAct)"]
        PY_Goto["Python SDK: Page.goto()\nmodels.PageNavigationResult"]
        GO_Extract["Go SDK: Stagehand.Extract[T]()\nmodels.ActResult"]
        TS_Loc["TS SDK: Locator.click()\nruntime.ts LocatorClickParams"]
    end

    NL_Act --> P_Act --> TS_Act
    NL_Nav --> P_Goto --> PY_Goto
    NL_Extract --> P_Extract --> GO_Extract
    NL_Loc --> P_Click --> TS_Loc
```

Sources: [packages/protocol/stagehand.v4.json:35-73](), [packages/sdk-go/models.gen.go:9-26](), [packages/sdk-python/src/stagehand/_generated/models.py:26-140]()  

---

## JSON-RPC Communication Layer

### Overview

The Stagehand SDK ↔ extension communication uses JSON-RPC 2.0 sent over Chrome DevTools Protocol (CDP) `Runtime` bindings. The extension exposes a special binding constant (`STAGEHAND_SEND_TO_HOST_BINDING`) to receive JSON-RPC messages from the extension content scripts or SDK clients [packages/extension/tests/stagehand-clients.test.ts:7-13]().

### Request-Response Flow

1. **SDK Client (TS/Py/Go)**: Calls an SDK method (e.g., `stagehand.act`) which serializes strongly typed parameters per the JSON schema to a JSON-RPC request [packages/sdk-go/client_test.go:148-233]().
2. **Transmission**: The request payload is sent over CDP using `Runtime.evaluate` or extension bindings.
3. **Service Worker**: The central service worker intercepts the request, parses, validates, and dispatches it to the runtime handler [packages/extension/tests/stagehand-clients.test.ts:14-14]().
4. **Runtime (`runtime.ts`)**: Processes the message by invoking content scripts or page abstractions (`Page`, `Locator`), executing the requested automation or AI-integration work [packages/extension/runtime.ts:1-35]().
5. **Content Script**: Acts within the page's DOM, retrieving page state or executing interactions.
6. **Response**: Returned result wrapped in a JSON-RPC response object returned back along the same chain to the SDK client, with error propagation as needed [packages/extension/tests/stagehand-clients.test.ts:3-7]().

### JSON-RPC Sequence Diagram

```mermaid
sequenceDiagram
    participant SDK as "SDK Client (TS/Py/Go)"
    participant SW as "Service Worker"
    participant RT as "Stagehand Runtime (runtime.ts)"
    participant CS as "Content Script"

    SDK->>SW: "JSON-RPC Request" ("stagehand.act", params)
    SW->>RT: "Route RPC to Handler"
    RT->>CS: "DOM Query / Control Dispatch"
    CS-->>RT: "Return DOM Snapshot / Action Result"
    RT-->>SW: "JSON-RPC Response" (ActResult)
    SW-->>SDK: "Return Result to SDK"
```

Sources: [packages/extension/tests/stagehand-clients.test.ts:1-22](), [packages/extension/runtime.ts:1-35]()

---

## Extension Architecture

The Stagehand browser extension provides the in-browser runtime for executing automation commands and managing browser state. The key components are:

| Component       | File / Location                               | Role & Responsibilities                                             |
| --------------- | -------------------------------------------- | ------------------------------------------------------------------- |
| **Service Worker** | `packages/extension/service-worker.ts`    | Central JSON-RPC router, CDP session management, lifecycle control  |
| **Runtime Engine** | `packages/extension/runtime.ts`            | Implements core automation primitives, page/frame management, LLM gateway integration [packages/extension/runtime.ts:130-193]() |
| **Content Script** | Injected script in target pages             | Executes DOM queries, accessibility tree extraction, WebMCP tool registration |

The runtime layer integrates with the "Understudy" abstractions for page, frame, response, and locator [packages/extension/runtime.ts:139-190]().

### Extension Runtime Architecture

```mermaid
graph TD
    subgraph BrowserExtension ["Browser Extension Runtime"]
        SW["Service Worker<br/>(service-worker.ts)"]
        RT["Stagehand Runtime<br/>(runtime.ts)"]
        CS["Content Script<br/>(injected into pages)"]
    end

    subgraph UnderstudyLayer ["Understudy Browser Abstractions"]
        Page["Page Class<br/>(understudy/page.ts)"]
        Frame["FrameRegistry<br/>(understudy/frameRegistry.ts)"]
        CDP["CDPSession Interface<br/>(understudy/cdp.ts)"]
    end

    SW -->|Dispatch JSON-RPC calls| RT
    RT -->|Controls targets| Page
    Page --> Frame
    Page -->|Communicates| CDP
    RT -->|Injects| CS
```

Sources: [packages/extension/runtime.ts:130-193](), [packages/extension/tests/stagehand-clients.test.ts:14-14]()

---

## Protocol-Driven SDK Parity and Code Generation

Stagehand's design guarantees consistent API contracts across TypeScript, Python, and Go SDKs by generating all client-facing models and RPC method bindings from the authoritative JSON schema `stagehand.v4.json` [packages/sdk-python/tests/test_generated_models.py:15-32](), [packages/sdk-go/models_test.go:12-70]().

### Generation Process

- **TypeScript (`sdk-ts`)**: Utilizes Zod schema definitions from the protocol to enable static typing and runtime validation [packages/protocol/schemas.ts:1-233]().
- **Python (`sdk-python`)**: Uses `datamodel-codegen` to convert the JSON schema into Pydantic models for input validation and result parsing [packages/sdk-python/src/stagehand/_generated/models.py:1-38](). The generated models live under `packages/sdk-python/src/stagehand/_generated/models.py` and tightly correspond to schema entities [packages/sdk-python/src/stagehand/_generated/models.py:26-140]() and `packages/sdk-python/src/stagehand/_generated/input_types.py`.
- **Go (`sdk-go`)**: Generates Go structs and types with `go-jsonschema` to strongly type request/response payloads, embedded in `packages/sdk-go/models.gen.go` for compile-time safety [packages/sdk-go/models.gen.go:1-70]().

Additionally, the Go SDK embeds the browser extension binary inside the Go binary distribution, enabling seamless local or cloud deployment.

### SDK Parity Build Pipeline Diagram

```mermaid
graph LR
    ProtocolJSON["stagehand.v4.json"] -->|Zod Schema Registry| SDK_TS["sdk-ts (TypeScript SDK)"]
    ProtocolJSON -->|datamodel-codegen| SDK_PY["sdk-python (Python SDK)"]
    ProtocolJSON -->|go-jsonschema| SDK_GO["sdk-go (Go SDK)"]
    ExtensionZip["stagehand-extension.zip"] -->|Embedded asset| SDK_GO
```

Sources: [packages/protocol/stagehand.v4.json:1-10](), [packages/sdk-python/src/stagehand/_generated/models.py:26-140](), [packages/sdk-go/models.gen.go:1-70](), [packages/protocol/schemas.ts:1-233]()

---

# Page: LLM Provider System

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/basics/agent.mdx](packages/docs/v3/basics/agent.mdx)
- [packages/docs/v3/best-practices/computer-use.mdx](packages/docs/v3/best-practices/computer-use.mdx)
- [packages/docs/v3/configuration/models.mdx](packages/docs/v3/configuration/models.mdx)
- [packages/docs/v3/references/agent.mdx](packages/docs/v3/references/agent.mdx)
- [packages/extension/llm/aiSdkClient.ts](packages/extension/llm/aiSdkClient.ts)
- [packages/extension/llm/boundFetch.ts](packages/extension/llm/boundFetch.ts)
- [packages/extension/llm/gatewayClient.ts](packages/extension/llm/gatewayClient.ts)
- [packages/extension/tests/ai-sdk-client.test.ts](packages/extension/tests/ai-sdk-client.test.ts)
- [packages/extension/tests/gateway-client.test.ts](packages/extension/tests/gateway-client.test.ts)
- [packages/extension/tests/model-resolution.test.ts](packages/extension/tests/model-resolution.test.ts)

</details>



## Purpose and Scope

The LLM Provider System in Stagehand serves as the unified abstraction layer interfacing with multiple Large Language Model (LLM) providers within the browser extension runtime (`packages/extension/llm/`). It handles model initialization, explicit model configuration, API key management, message formatting for the Vercel AI SDK, and routing either directly to providers or through the managed Browserbase Model Gateway.

Sources: [packages/extension/llm/aiSdkClient.ts:1-174](), [packages/extension/llm/gatewayClient.ts:1-65]()

---

## Model Gateway and Automatic Model Selection

### Model Gateway

The Model Gateway enables interaction with frontier LLM providers (OpenAI, Anthropic, Google, etc.) through a single Browserbase API key (`apiKey`) and session identifier (`sessionId`). When requests lack provider-specific credentials or are configured for managed inference, `buildGatewayContext` constructs the connection context pointing to the regional API endpoint [packages/extension/llm/gatewayClient.ts:7-22]().

The `createGatewayLanguageModel` function sets up an OpenAI Responses API client routed through the gateway (`${gateway.apiUrl}/llm`), injecting authentication headers (`x-bb-api-key`, `x-bb-session-id`) while stripping the explicit model identifier when requesting `"auto"` routing [packages/extension/llm/gatewayClient.ts:46-65]().

### Model Routing and Gateway System Flow

Title: Model Routing and Gateway System Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AutoModel[""ModelRouter auto"" (modelName: "auto")]
        ExplicitConfig[""Explicit Model Config"" (modelName: "openai/gpt-5")]
    end

    subgraph "CodeEntitySpace"
        GatewayClient[""packages/extension/llm/gatewayClient.ts\ncreateGatewayLanguageModel()""]
        AISdkClient[""packages/extension/llm/aiSdkClient.ts\ncreateAiSdkLanguageModel()""]
        BoundFetch[""packages/extension/llm/boundFetch.ts\nboundFetch""]
        VercelAI[""Vercel AI SDK\ngenerateText()""]
    end

    AutoModel -->|gateway routing| GatewayClient
    ExplicitConfig -->|direct auth| AISdkClient
    GatewayClient --> BoundFetch
    AISdkClient --> BoundFetch
    BoundFetch --> VercelAI
```

Sources: [packages/extension/llm/gatewayClient.ts:13-65](), [packages/extension/llm/aiSdkClient.ts:132-174]()

---

## Explicit Model Configuration and Validation

Stagehand validates model strings and configurations using Zod schemas from `@browserbasehq/stagehand-protocol/schemas`. Model names follow the `"provider/model-id"` format [packages/extension/tests/model-resolution.test.ts:53-115]().

### Supported Providers and Model ID Parsing

The extension supports five primary model providers via the Vercel AI SDK:
- `openai` (mapped to `openai.responses` or `openai.chat` for stop sequences) [packages/extension/llm/aiSdkClient.ts:146-153]()
- `anthropic` (mapped to `anthropic.messages`, automatically injecting `"anthropic-dangerous-direct-browser-access": "true"`) [packages/extension/llm/aiSdkClient.ts:154-166]()
- `google` (mapped to `google.generative-ai`) [packages/extension/llm/aiSdkClient.ts:167-168]()
- `groq` (mapped to `groq.chat`) [packages/extension/llm/aiSdkClient.ts:169-170]()
- `cerebras` (mapped to `cerebras.chat`) [packages/extension/llm/aiSdkClient.ts:171-172]()

Sources: [packages/extension/llm/aiSdkClient.ts:132-174](), [packages/extension/tests/model-resolution.test.ts:53-115]()

---

## AISdkClient and Provider Implementations

The core AI interaction logic is implemented across `aiSdkClient.ts` and related modules. 

### `createAiSdkLanguageModel` and `generateWithAiSdk`

`createAiSdkLanguageModel` parses the model configuration, extracts the provider and model ID, and instantiates the appropriate Vercel AI SDK provider factory [packages/extension/llm/aiSdkClient.ts:132-174](). 

`generateWithAiSdk` translates incoming Stagehand LLM generation parameters and tool definitions into Vercel AI SDK compatible structures using `jsonSchema` and `generateText` [packages/extension/llm/aiSdkClient.ts:177-198]().

### LLM Provider Execution Pipeline

Title: LLM Provider Execution Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SemanticPrompt[""Semantic Prompt Extraction"" (act/extract/observe instruction)]
    end

    subgraph "CodeEntitySpace"
        AIClient[""packages/extension/llm/aiSdkClient.ts\ngenerateWithAiSdk()""]
        LanguageModelCreator[""packages/extension/llm/aiSdkClient.ts\ncreateAiSdkLanguageModel()""]
        VercelAI[""Vercel AI SDK\ngenerateText()""]
    end

    SemanticPrompt --> LanguageModelCreator
    LanguageModelCreator --> AIClient
    AIClient --> VercelAI
```

Sources: [packages/extension/llm/aiSdkClient.ts:132-198](), [packages/extension/tests/ai-sdk-client.test.ts:92-123]()

---

## Fetch Security and Credential Isolation

To prevent credential leaks or header spoofing when requests pass through browser extension contexts, credentialed HTTP calls use `boundFetch` (`packages/extension/llm/boundFetch.ts`), which captures `globalThis.fetch` at module load time rather than relying on mutable ambient globals [packages/extension/llm/boundFetch.ts:1-6](). Additionally, `fetchWithoutModel` strips the `model` parameter when making gateway calls without an explicit model configuration [packages/extension/llm/gatewayClient.ts:25-44]().

Sources: [packages/extension/llm/boundFetch.ts:1-6](), [packages/extension/llm/gatewayClient.ts:25-44]()

---

# Page: Schema System and Type Safety

# Schema System and Type Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/configuration/browser.mdx](packages/docs/v4/configuration/browser.mdx)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/browser_factories.go](packages/sdk-go/browser_factories.go)
- [packages/sdk-go/browser_test.go](packages/sdk-go/browser_test.go)
- [packages/sdk-go/browserbase_client.go](packages/sdk-go/browserbase_client.go)
- [packages/sdk-go/browserbase_client_options_test.go](packages/sdk-go/browserbase_client_options_test.go)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)
- [rules/ast-grep/sdk-client-schema-parity.test.ts](rules/ast-grep/sdk-client-schema-parity.test.ts)

</details>



This page explains the Stagehand v4 schema system, which enforces type safety across TypeScript, Python, and Go SDKs. It details how the shared JSON-RPC protocol schema drives SDK parity, structured data extraction, and cross-language validation using Zod, Pydantic, and Go struct tags.

Sources: [packages/protocol/schemas.ts:1-212](), [packages/protocol/stagehand.v4.json:1-125]()

---

## Purpose and Scope

Stagehand v4 replaces ad-hoc data handling with a strictly protocol-first type architecture. The schema system ensures that:

- Every RPC method, parameter, and response payload is validated at runtime and typed at compile-time [packages/protocol/schemas.ts:1-150]().
- Multi-language SDKs maintain complete parity via automated schema generation scripts and code generation pipelines [packages/sdk-python/tests/test_generated_models.py:1-45](), [rules/ast-grep/sdk-client-schema-parity.test.ts:1-123]().
- Structured extraction (`extract()`) reliably maps unstructured web elements to user-defined TypeScript Zod schemas, Python Pydantic models [packages/sdk-python/src/stagehand/_generated/models.py:1-75](), or Go structs [packages/sdk-go/models.gen.go:9-38]().

Sources: [packages/protocol/schemas.ts:1-150](), [packages/sdk-python/tests/test_generated_models.py:1-45](), [rules/ast-grep/sdk-client-schema-parity.test.ts:1-123](), [packages/sdk-python/src/stagehand/_generated/models.py:1-75](), [packages/sdk-go/models.gen.go:9-38]()

---

## Protocol-First Type Safety

In Stagehand v4, type safety is managed via a single schema definition that acts as the canonical source of truth for all SDKs and the browser extension runtime.

### The Source of Truth

The protocol is defined centrally in `packages/protocol/stagehand.v4.json` and mirrored in TypeScript via `packages/protocol/schemas.ts`, which maps methods like `stagehand.act`, `stagehand.observe`, and `stagehand.extract` to their respective request and response schemas [packages/protocol/stagehand.v4.json:35-73](), [packages/protocol/schemas.ts:1-75]().

Python and Go models are automatically generated from these schema definitions using tools like `datamodel-code-generator` and `go-jsonschema`, targeting Pydantic v2 models and typed Go structs [packages/sdk-python/tests/test_generated_models.py:7-31](), [packages/sdk-go/models.gen.go:1-30]().

### Language-Specific Implementations

Stagehand maps this central protocol schema to idiomatic type systems across its supported languages:

| Language | Type System | Implementation Detail |
| --- | --- | --- |
| **TypeScript** | **Zod** | Uses `zod/v4` for runtime validation and compile-time type inference [packages/protocol/schemas.ts:1-7](). |
| **Python** | **Pydantic** | Data validation uses generated Pydantic models extending `WireModel` for wire-format compatibility [packages/sdk-python/src/stagehand/_generated/models.py:26-30](). |
| **Go** | **Struct Tags** | JSON unmarshaling maps to Go structs augmented with struct tags (`json:"..."`) for field matching and strict decoding [packages/sdk-go/models.gen.go:9-30](). |

Sources: [packages/protocol/schemas.ts:1-7](), [packages/protocol/stagehand.v4.json:35-73](), [packages/sdk-python/src/stagehand/_generated/models.py:26-30](), [packages/sdk-go/models.gen.go:9-30]()

---

## Structured Extraction Flow

The `extract()` method is the primary consumer of the schema system. It bridges natural language instructions with structured code entities over the JSON-RPC transport layer (`stagehand.extract`).

### Data Flow Architecture

The following diagram bridges **Natural Language Space** to **Code Entity Space**, detailing how extraction prompts and user-defined schemas flow through client models and wire protocols.

**Diagram: Structured Extraction Data Flow**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrompt["UserInstructionPrompt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PY_Model["models.py:ActOptions"]
        ProtocolSchema["stagehand.v4.json:stagehand.extract"]
        GoModel["models.gen.go:ActOptions"]
        TS_Schema["schemas.ts:CookieParamSchema"]

        UserPrompt --> PY_Model
        UserPrompt --> TS_Schema
        PY_Model --> ProtocolSchema
        TS_Schema --> ProtocolSchema
        ProtocolSchema --> GoModel
    end
```
Sources: [packages/protocol/schemas.ts:61-150](), [packages/protocol/stagehand.v4.json:61-73](), [packages/sdk-python/src/stagehand/_generated/models.py:26-30](), [packages/sdk-go/models.gen.go:9-30]()

- **UserInstructionPrompt (Natural Language Space):** The user provides a natural language instruction or data extraction target.
- **models.py:ActOptions (Python):** Validates options and parameters using generated Pydantic models [packages/sdk-python/src/stagehand/_generated/models.py:26-30]().
- **schemas.ts:CookieParamSchema (TypeScript):** Enforces strict Zod validations and business rules on parameters [packages/protocol/schemas.ts:61-150]().
- **stagehand.v4.json:stagehand.extract (Protocol Definition):** Defines the JSON-RPC request and response contract for data extraction [packages/protocol/stagehand.v4.json:61-73]().
- **models.gen.go:ActOptions (Go):** Unmarshals protocol payloads into strongly-typed Go structs with explicit JSON tags [packages/sdk-go/models.gen.go:9-30]().

Sources: [packages/protocol/schemas.ts:61-150](), [packages/protocol/stagehand.v4.json:61-73](), [packages/sdk-python/src/stagehand/_generated/models.py:26-30](), [packages/sdk-go/models.gen.go:9-30]()

---

## Type-Safe SDK Surface and Protocol Generation

Stagehand uses rigorous cross-language parity testing and generation scripts to ensure SDKs never drift from protocol specifications [rules/ast-grep/sdk-client-schema-parity.test.ts:1-123]().

### Protocol Generation Pipeline

The following diagram maps the generation flow from core protocol definitions to language-specific SDK models, bridging abstract schema definitions to concrete code entities.

**Diagram: Protocol Generation Pipeline**
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ProtocolSpecDesc["ProtocolSpecificationDescription"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SchemaRegistry["packages/protocol/stagehand.v4.json"]
        PyTest["packages/sdk-python/tests/test_generated_models.py"]
        GenModels["packages/sdk-python/src/stagehand/_generated/models.py"]
        AstGrepTest["rules/ast-grep/sdk-client-schema-parity.test.ts"]

        ProtocolSpecDesc --> SchemaRegistry
        SchemaRegistry --> PyTest
        PyTest --> GenModels
        SchemaRegistry --> AstGrepTest
    end
```
Sources: [packages/protocol/stagehand.v4.json:1-125](), [packages/sdk-python/tests/test_generated_models.py:15-65](), [packages/sdk-python/src/stagehand/_generated/models.py:1-50](), [rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()

- **ProtocolSpecificationDescription:** The JSON schema source file describing methods, parameters, and results [packages/protocol/stagehand.v4.json:1-73]().
- **SchemaRegistry (stagehand.v4.json):** The canonical reference consumed across client SDK builds [packages/protocol/stagehand.v4.json:1-125]().
- **PyTest (test_generated_models.py):** Validates that every registered protocol method has corresponding Pydantic models and correct round-trip serialization [packages/sdk-python/tests/test_generated_models.py:15-65]().
- **GenModels (_generated/models.py):** Runtime Pydantic model definitions for Python [packages/sdk-python/src/stagehand/_generated/models.py:1-50]().
- **AstGrepTest (sdk-client-schema-parity.test.ts):** Enforces cross-language field parity between TypeScript, Python, and Go SDK definitions [rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]().

Sources: [packages/protocol/stagehand.v4.json:1-125](), [packages/sdk-python/tests/test_generated_models.py:15-65](), [packages/sdk-python/src/stagehand/_generated/models.py:1-50](), [rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()

---

## Advanced Extraction Patterns

### Python Pydantic Integration

- The Python SDK utilizes generated Pydantic models extending `WireModel` for type-safe data validation [packages/sdk-python/src/stagehand/_generated/models.py:26-30]().
- Validation logic catches non-finite timeouts, invalid URL formats, and malformed telemetry configurations [packages/sdk-python/tests/test_generated_models.py:76-120]().

Sources: [packages/sdk-python/src/stagehand/_generated/models.py:26-30](), [packages/sdk-python/tests/test_generated_models.py:76-120]()

### Go Struct Decoders

- The Go SDK maps JSON-RPC messages directly to generated structs with specific JSON tags [packages/sdk-go/models.gen.go:9-30]().
- Tests verify that client initialization and protocol methods correctly forward custom model identifiers and payload parameters without dropping type information [packages/sdk-go/client_test.go:113-146]().

Sources: [packages/sdk-go/models.gen.go:9-30](), [packages/sdk-go/client_test.go:113-146]()

---

## Summary

Stagehand v4 enforces strong type safety through a unified JSON-RPC protocol schema, serving as a single source of truth consumed across multiple languages:

- **TypeScript SDK:** Uses `zod/v4` schemas for runtime validation and compile-time checks [packages/protocol/schemas.ts:1-7]().
- **Python SDK:** Uses generated Pydantic models (`_generated/models.py`) with strict validation rules [packages/sdk-python/tests/test_generated_models.py:15-50]().
- **Go SDK:** Uses generated structs with precise JSON tags and strict decoders [packages/sdk-go/models.gen.go:9-30]().

This architecture guarantees robust, cross-platform browser automation and data extraction with end-to-end type safety.

Sources: [packages/protocol/schemas.ts:1-7](), [packages/sdk-python/tests/test_generated_models.py:15-50](), [packages/sdk-go/models.gen.go:9-30]()

---

# Page: Error Handling and SDK Errors

# Error Handling and SDK Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/callbackBatch.ts](packages/extension/callbackBatch.ts)
- [packages/extension/errors.ts](packages/extension/errors.ts)
- [packages/extension/runtime.ts](packages/extension/runtime.ts)
- [packages/extension/tests/shadow-root-evaluation.test.ts](packages/extension/tests/shadow-root-evaluation.test.ts)
- [packages/extension/tests/stagehand-clients.test.ts](packages/extension/tests/stagehand-clients.test.ts)
- [packages/extension/understudy/shadowRootEvaluation.ts](packages/extension/understudy/shadowRootEvaluation.ts)
- [packages/integrations/core/integration/facade-dom.test.ts](packages/integrations/core/integration/facade-dom.test.ts)
- [packages/integrations/core/tests/facade-locator-actions.test.ts](packages/integrations/core/tests/facade-locator-actions.test.ts)
- [packages/protocol/tests/protocol/page-command-schemas.test.ts](packages/protocol/tests/protocol/page-command-schemas.test.ts)
- [packages/protocol/tests/protocol/schema-registry.test-d.ts](packages/protocol/tests/protocol/schema-registry.test-d.ts)
- [packages/sdk-go/models.gen.go](packages/sdk-go/models.gen.go)
- [packages/sdk-go/page_test.go](packages/sdk-go/page_test.go)
- [packages/sdk-python/src/stagehand/_generated/input_types.py](packages/sdk-python/src/stagehand/_generated/input_types.py)
- [packages/sdk-ts/tests/objectWrapper.test.ts](packages/sdk-ts/tests/objectWrapper.test.ts)
- [rules/ast-grep/sdk-field-pipeline.test.ts](rules/ast-grep/sdk-field-pipeline.test.ts)

</details>



This page details Stagehand's error hierarchy, `StagehandError` subclasses, runtime compatibility negotiation, error propagation across the protocol boundary, and per-language error handling patterns in Stagehand v4. Stagehand's protocol-first architecture serializes errors originating in the browser extension runtime, Understudy evaluation layers, or remote environments into JSON-RPC error payloads, which are then re-thrown as idiomatic exceptions across TypeScript, Python, and Go SDKs.

---

## Error Type Hierarchy and Core Classes

Stagehand defines a structured hierarchy of error classes rooted in common base exceptions. These error types reflect failures spanning initialization, environment setup, browser operations, element interactions, runtime compatibility verification, and shadow-root evaluation boundaries.

### Core Error Class Structure

```mermaid
graph TB
    subgraph "ErrorHierarchySpace"
        Base["StagehandError"]
        NotInit["StagehandNotInitializedError"]
        InvalidArg["StagehandInvalidArgumentError"]
        RuntimeIncompat["StagehandRuntimeIncompatibleError"]
        CDPClosed["CDPConnectionClosedError"]

        ExtErrors["ExtensionRuntimeErrors"]
        TimeoutErr["TimeoutError"]
        ProtoCompat["StagehandProtocolCompatibilityError"]
        DupSub["DuplicatePageEventSubscriptionError"]
        ShadowEval["ShadowRootEvaluationError"]
        ShadowAvail["ShadowRootEvaluationUnavailableError"]

        EnvErrors["EnvironmentErrors"]
        MissingEnv["MissingEnvironmentVariableError"]
        UnsuppModel["UnsupportedModelError"]
        UnsuppProv["UnsupportedModelProviderError"]

        OpErrors["OperationErrors"]
        ElemNotFound["StagehandElementNotFoundError"]
        DomProc["StagehandDomProcessError"]
        FacadeAction["StagehandFacadeActionError"]

        Base --> NotInit
        Base --> InvalidArg
        Base --> RuntimeIncompat
        Base --> CDPClosed
        
        Base --> ExtErrors
        ExtErrors --> TimeoutErr
        ExtErrors --> ProtoCompat
        ExtErrors --> DupSub
        ExtErrors --> ShadowEval
        ExtErrors --> ShadowAvail
        
        Base --> EnvErrors
        EnvErrors --> MissingEnv
        EnvErrors --> UnsuppModel
        EnvErrors --> UnsuppProv
        
        Base --> OpErrors
        OpErrors --> ElemNotFound
        OpErrors --> DomProc
        OpErrors --> FacadeAction
    end
```

**Explanation:**

- The root `StagehandError` type groups all SDK-specific error variants.
- Initialization errors like `StagehandNotInitializedError` prevent usage before connection setup.
- `StagehandInvalidArgumentError` flags invalid user inputs or SDK misuse.
- `StagehandRuntimeIncompatibleError` indicates protocol version mismatch or foreign runtime.
- `CDPConnectionClosedError` signals unexpected closure of the Chrome DevTools Protocol session.
- Extension runtime errors include timeouts, protocol incompatibilities, duplicate event subscriptions, and shadow-root evaluation failures.
- Environment errors denote missing keys or unsupported LLM model/provider references.
- Operation-related errors handle element absence, DOM processing faults, or facade action failures.

Sources:  
`packages/extension/errors.ts:3-36`  
`packages/sdk-ts/src/cdpClient.ts:118-208`  
`packages/sdk-python/src/stagehand/cdp_client.py:89-110`  
`packages/sdk-go/runtime_compatibility.go:28-43`  

---

## Protocol-Level Error Propagation and CDP Boundaries

Stagehand operations execute over JSON-RPC as specified in the `stagehand.v4.json` protocol. When runtime errors occur inside the browser extension worker or Understudy evaluation layer, they are caught and serialized into JSON-RPC error structures. These propagate through the Chrome DevTools Protocol (CDP) connection, then deserialize in the SDK client as language-native exceptions.

### Cross-Runtime Error Flow (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserOp["UserOperation: act() / goto() / evaluateWithShadowRoots()"]
    end
    subgraph "CodeEntitySpace"
        ShadowEval["evaluateWithShadowRoots\n(packages/extension/understudy/shadowRootEvaluation.ts)"]
        Worker["ExtensionServiceWorker\n(packages/extension/service-worker.ts)"]
        CDP["CDPClient: negotiateRuntimeCompatibility()\n(packages/sdk-ts/src/cdpClient.ts)"]
        RPC["RPCClient\n(packages/sdk-ts/src/rpcClient.ts)"]
        ErrSub["TimeoutError / ShadowRootEvaluationError / RuntimeIncompatibleError"]
    end

    UserOp --> ShadowEval
    ShadowEval --> Worker
    Worker --> CDP
    CDP --> RPC
    RPC --> ErrSub
```

**Explanation:**

- User SDK calls, such as `act()`, or internal calls like `evaluateWithShadowRoots` start in the Natural Language Space.
- These invoke code in the Understudy shadow-root evaluation module or extension service worker.
- The extension worker sends commands and responses over the CDP client.
- The JSON-RPC client (`RPCClient`) relays protocol messages.
- Errors serialize as JSON-RPC error responses and rehydrate into SDK exceptions (`TimeoutError`, `ShadowRootEvaluationError`, etc.).

Sources:  
`packages/extension/errors.ts:3-36`  
`packages/extension/understudy/shadowRootEvaluation.ts:6-53`  
`packages/sdk-ts/src/cdpClient.ts:1-208`  
`packages/sdk-go/cdp_client.go:33-51`  

---

## Runtime Compatibility Negotiation & Version Mismatches

On SDK initialization, Stagehand verifies that the connected extension’s protocol version satisfies client requirements. This is done in `negotiateRuntimeCompatibility` by evaluating a readiness expression in the extension and comparing protocol versions. If incompatible, an error is thrown immediately without timeouts or retries.

### Compatibility Negotiation Flow (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RuntimeConnect["ConnectBrowserSessionAndVerifyRuntime"]
    end
    subgraph "CodeEntitySpace"
        Eval["Runtime.evaluate: _RUNTIME_READINESS_EXPRESSION"]
        Negotiate["negotiateRuntimeCompatibility()\n(packages/sdk-ts/src/runtimeCompatibility.ts)"]
        Check["checkProtocolCompatibility()\n(packages/sdk-protocol/protocol-version.ts)"]
        Incompat["StagehandRuntimeIncompatibleError\n(packages/sdk-ts/src/cdpClient.ts)"]
    end

    RuntimeConnect --> Eval
    Eval --> Negotiate
    Negotiate --> Check
    Check --> Incompat
```

**Explanation:**

- When attaching to a browser session, the SDK evaluates a predefined runtime readiness expression.
- Then it calls `negotiateRuntimeCompatibility` to compare the extension's protocol version with client expectations.
- The compatibility check utilizes semantic versioning and exact matching for pre-release tags.
- If incompatible, a `StagehandRuntimeIncompatibleError` with a reason is thrown, aborting further initialization.

### Runtime Incompatibility Reasons

`StagehandRuntimeIncompatibleError` includes specific cause codes to aid diagnostics:

| Reason Code                 | Description                                                                                       |
|-----------------------------|-------------------------------------------------------------------------------------------------|
| `protocol-invalid-version`   | Reported or client version string is malformed or non-SemVer compliant.                          |
| `protocol-major-mismatch`    | Major protocol versions differ between client and extension; incompatible breaking changes.      |
| `protocol-server-too-old`    | Extension protocol version is older than the client’s minimum supported version.                 |
| `protocol-prerelease-mismatch` | Pre-release tags between versions do not match exactly, disallowing usage of prereleases.      |
| `runtime-name-mismatch`      | Connected runtime reports an unknown or unexpected server name instead of `stagehand`.          |

Sources:  
`packages/sdk-ts/src/runtimeCompatibility.ts:23-28`  
`packages/sdk-python/src/stagehand/cdp_client.py:134-154`  
`packages/sdk-go/runtime_compatibility.go:136-153`  

---

## Extension and Understudy Error Classes

The extension runtime (`packages/extension`) defines a number of specialized errors that manage low-level browser automation details like shadow DOM complexity, timeouts, and protocol checks:

- **TimeoutError**  
  Raised when an extension operation or script evaluation exceeds a configured timeout.  
  Defined in `packages/extension/errors.ts:3-8`.

- **StagehandProtocolCompatibilityError**  
  Raised when the wire protocol compatibility check fails within the extension runtime.  
  Defined in `packages/extension/errors.ts:10-15`.

- **DuplicatePageEventSubscriptionError**  
  Raised when duplicate page event subscriptions are registered for the same identifier.  
  Defined in `packages/extension/errors.ts:17-22`.

- **ShadowRootEvaluationError** and **ShadowRootEvaluationUnavailableError**  
  Raised during evaluation involving closed shadow DOM roots if node resolution or evaluation fails due to detachment, context destruction, or other runtime issues.  
  Defined in `packages/extension/errors.ts:24-36` and `packages/extension/understudy/shadowRootEvaluation.ts:34-47`.

These errors allow the extension runtime and Understudy evaluation to clearly signal issues that occur within browser-internal contexts.

Sources:  
`packages/extension/errors.ts:1-36`  
`packages/extension/understudy/shadowRootEvaluation.ts:1-53`  

---

## SDK Error Categories

### Initialization and Lifecycle Errors

| Error Class / Type                     | When Thrown                                                                 | Impact on SDK Behavior                                            |
|--------------------------------------|-----------------------------------------------------------------------------|------------------------------------------------------------------|
| `StagehandRuntimeIncompatibleError`  | Loaded extension has incompatible or unknown protocol version or runtime.    | Initialization fails fast without retrying or extended timeout.  |
| `CDPConnectionClosedError`            | Underlying CDP session closes unexpectedly during operation.                 | Session shutdown; active commands terminate with error.          |
| `StagehandInvalidArgumentError`       | SDK method receives invalid or misplaced parameters (e.g., wrong page locator). | Immediate synchronous throw in SDK prior to any protocol call.   |

These errors enforce strict operational correctness and prevent invalid states during usage.

Sources:  
`packages/sdk-ts/src/cdpClient.ts:118-208`  
`packages/sdk-go/cdp_client.go:33-36`  
`packages/sdk-python/src/stagehand/cdp_client.py:89-110`  

### LLM and Model Errors

Model-related errors arise from configuration validation and runtime inference issues reported by the Model Gateway or LLM provider layers:

| Error Type               | When Thrown                                                                                           |
|--------------------------|-----------------------------------------------------------------------------------------------------|
| `TypeError` (Model Options) | When model connection overrides are applied without proper model naming or valid config per schema.  |
| `UnsupportedModelError`    | When a requested model is not in the allowlist of supported providers/models.                        |
| `LLMResponseError`         | When providers return malformed JSON, API errors, or inference failures.                            |

These errors help ensure correct model usage and configuration across SDK clients.

Sources:  
`packages/sdk-ts/src/clientSchemas.ts:100-135`  
`packages/sdk-python/src/stagehand/client_models.py:1-40`  

### Facade and Action Errors

The compatibility facade used in integrations wraps native playwright or DOM runtime methods, sanitizing raw errors to preserve security and clarity:

| Error Class                   | When Thrown                                                                                   |
|------------------------------|----------------------------------------------------------------------------------------------|
| `StagehandFacadeActionError` | When facade actions (click/check/uncheck) time out, or the element is rendered invalidly (e.g., no layout box), with sensitive details redacted. |

This wrapping is crucial when triggering complex user interactions through AI-driven locators, as it harmonizes error reporting and masks sensitive information like API keys.

Sources:  
`packages/integrations/core/tests/facade-locator-actions.test.ts:75-98`  

---

## Per-Language Error Patterns

Stagehand maintains functional parity across TypeScript, Python, and Go by generating data models from the canonical protocol `stagehand.v4.json` while adopting idiomatic error handling for each runtime language.

| Language  | Error Handling Style                                                                                   | Key Notes                                                                                          |
|-----------|------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| TypeScript | Standard `Error` subclasses, e.g. `StagehandRuntimeIncompatibleError`, `CDPConnectionClosedError`, with validation powered by `zod` schemas. Errors propagate as exceptions. | Runtime errors generally processed and thrown immediately; protocol-level errors are wrapped.     |
| Python    | Pydantic-generated models and typed exceptions. SDK exceptions subclass `RuntimeError` or `Exception`. Runtime incompatibility uses a specific error class. | Exceptions are raised on errors and can carry rich diagnostic details embedded.                   |
| Go        | Idiomatic `(result, error)` return values with errors wrapping specific sentinel types like `ErrCDPClientClosed`. Runtime compatibility is detectable via error types and `errors.Is` or `errors.As`. | Go idiomatic error handling demands explicit checks and propagation by the caller.                |

The protocol-first stack ensures all languages receive consistent error information even if the implementation styles naturally diverge.

Sources:  
`packages/extension/errors.ts:1-36`  
`packages/sdk-ts/src/cdpClient.ts:118-208`  
`packages/sdk-python/src/stagehand/cdp_client.py:89-110`  
`packages/sdk-go/runtime_compatibility.go:28-43`  

---

## Timeout Management

Timeouts are integrated thoroughly across Stagehand’s multi-layer architecture:

- **Initialization Timeouts:**  
  When calling `Stagehand.create()`, startup deadlines guard extension injection and browser attachment phases. Failures throw `TimeoutError`.

- **Operation-Specific Timeouts:**  
  SDK operations like `act()` accept timeout options which manage both the probing phase and the action execution phase, sharing a remaining time budget across steps. This pattern is validated in facade tests where forwarding and bounding timeouts are verified carefully [packages/integrations/core/tests/facade-locator-actions.test.ts:60-84]().

- **Callback Batch Timeouts:**  
  Experimental batch handlers enforce strict maximum execution times using `AbortController` and timeout scheduling, ensuring callback batches do not exceed specified limits [packages/extension/callbackBatch.ts:102-106]().

This explicit timeout architecture improves error detection, assists in self-healing recovery, and avoids infinite waits.

Sources:  
`packages/extension/callbackBatch.ts:102-106`  
`packages/integrations/core/tests/facade-locator-actions.test.ts:60-84`  
`packages/sdk-go/cdp_client.go:1-50`  
`packages/sdk-ts/src/cdpClient.ts:34-43`  

---

# References and Sources

- `packages/extension/errors.ts` (lines 1-36)  
- `packages/extension/understudy/shadowRootEvaluation.ts` (lines 1-53)  
- `packages/sdk-ts/src/cdpClient.ts` (lines 118-208)  
- `packages/sdk-ts/src/runtimeCompatibility.ts` (lines 23-115)  
- `packages/sdk-ts/src/rpcClient.ts` (lines 1-231)  
- `packages/sdk-python/src/stagehand/cdp_client.py` (lines 89-162)  
- `packages/sdk-python/src/stagehand/client_models.py` (lines 1-40)  
- `packages/sdk-go/runtime_compatibility.go` (lines 28-156)  
- `packages/integrations/core/tests/facade-locator-actions.test.ts` (lines 1-98)  
- `packages/extension/callbackBatch.ts` (lines 102-106)

---

# Page: Browser Automation Operations

# Browser Automation Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

This page documents the fundamental browser automation primitives in the Stagehand v4 SDK. These primitives provide the means to interact with web pages, navigate, extract structured data, and discover actionable elements by combining natural language instructions with robust deterministic controls [packages/docs/v4/migrations/browser-use.mdx:11-13]().

Stagehand v4 introduces a protocol-first architecture that achieves parity across TypeScript, Python, and Go while enabling high-performance client-server interactions tightly integrated with browser runtimes. The core automation operations serve as the foundation for building reliable, cost-effective AI-driven browser automation workflows [packages/docs/v4/migrations/browser-use.mdx:11-13]().

The primary categories of browser automation operations are:

- **Semantic Actions (`act()`)**
- **Structured Data Extraction (`extract()`)**
- **Element Discovery (`observe()`)**
- **Page Operations and Navigation**
- **Locator and Element Interaction**
- **WebMCP: Web Model Context Protocol**

Each category is detailed in dedicated child pages linked below.

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-13]()

---

## Core Operations Overview

The primary interfaces for automation reside in the `Stagehand` [packages/docs/v4/basics/act.mdx:21-27]() and `Page` classes [packages/extension/services/actService.ts:36-36](). These classes provide access to AI primitives `act()`, `extract()`, and `observe()`, along with deterministic APIs for navigation, element interaction, and protocol-level tools.

| Operation               | Method / Interface                      | Purpose                                                      | Returns                  | Detailed Coverage                                   |
|-------------------------|---------------------------------------|--------------------------------------------------------------|--------------------------|----------------------------------------------------|
| **Semantic Actions**    | `stagehand.act(instruction \| action)` | Perform natural language or deterministic web page actions    | `Promise<ActResult>`      | [act() - Semantic Action Execution](#4.1)   |
| **Structured Extraction** | `stagehand.extract(instruction, schema)` | Extract strongly-typed data from page content using schemas   | `Promise<T>`              | [extract() - Structured Data Extraction](#4.2) |
| **Element Discovery**    | `stagehand.observe(instruction)`      | Discover actionable elements and generate `Action`s           | `Promise<Action[]>`       | [observe() - Element Discovery](#4.3)       |
| **Page Navigation**      | `page.goto(url, options)`, `reload()`, etc. | Navigate pages and manage page lifecycle                      | `Promise<Response \| null>` | [Page Operations and Navigation](#4.4)         |
| **Locator and Interaction** | `page.locator(selector)`, coordinate clicks, key presses | Target elements (incl. Shadow DOM, iframes), interact precisely | `Locator` and others       | [Locator and Element Interaction](#4.5)       |
| **WebMCP tools**         | `page.tools()`, `tool.invoke()`       | Access and invoke WebMCP-registered page tools                 | `Promise<WebMCPTool[]>`   | [WebMCP - Web Model Context Protocol](#4.6)   |

### Diagram: Mapping Natural Language and Code Entities

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Instruction["\"Natural language instruction\""]
        Schema["\"Extraction Schema (Zod/Pydantic/Go struct)\""]
    end

    subgraph "Code_Entity_Space"
        Stagehand["Stagehand"]
        ActFn["act(instruction|action)"]
        ExtractFn["extract(instruction, schema)"]
        ObserveFn["observe(instruction)"]
        Page["Page"]
        Locator["Locator"]
    end

    Instruction --> Stagehand
    Schema --> Stagehand

    Stagehand --> ActFn
    Stagehand --> ExtractFn
    Stagehand --> ObserveFn

    ActFn --> Page
    ExtractFn --> Page
    ObserveFn --> Page
    Page --> Locator
```

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-32](), [packages/docs/v4/basics/act.mdx:30-33](), [packages/docs/v4/basics/extract.mdx:48-48](), [packages/docs/v4/basics/observe.mdx:31-31]()

---

## Operation Execution Flow

The interaction flow between your code, Stagehand primitives, browser runtime, and model providers can be depicted as follows:

### Diagram: Execution Flow of Key Operations

```mermaid
sequenceDiagram
    participant ClientCode as User Code
    participant SHPage as Page
    participant LLM as Model Gateway / LLM
    participant Browser as Browser Runtime

    ClientCode->>SHPage: page.goto("https://example.com")
    activate SHPage
    SHPage->>Browser: CDP Navigate URL
    Browser-->>SHPage: Network response
    SHPage-->>ClientCode: Response or null
    deactivate SHPage

    ClientCode->>SHPage: stagehand.act("click submit")
    activate SHPage
    SHPage->>LLM: Run inference (snapshot + instruction)
    LLM-->>SHPage: Action object
    SHPage->>Browser: execute action on page
    Browser-->>SHPage: success/failure
    SHPage-->>ClientCode: ActResult
    deactivate SHPage

    ClientCode->>SHPage: stagehand.extract("extract data", schema)
    activate SHPage
    SHPage->>LLM: Run inference (snapshot + instruction)
    LLM-->>SHPage: Parsed data payload
    SHPage-->>ClientCode: structured data result
    deactivate SHPage
```

Sources: [packages/docs/v4/basics/act.mdx:30-33](), [packages/docs/v4/basics/extract.mdx:48-48](), [packages/docs/v4/basics/observe.mdx:31-31]()

---

## Sub-Topics and Child Pages Overview

### 4.1 `act()` - Semantic Action Execution

`act()` allows executing precise, single-step actions described in natural language or replayed deterministically via `Action` objects from `observe()`. It supports options such as `selfHeal` for selector correction and `cache` to control server-side caching [packages/docs/v4/basics/act.mdx:6-218]().

The return value, `ActResult`, contains execution success, messages, performed actions, and caching metadata. Use `act()` to build robust, understandable automations, breaking flows into small discrete steps for best reliability.

For in-depth usage, options, best practices, and differences from deterministic page APIs, see [act() - Semantic Action Execution](#4.1).

Sources: [packages/docs/v4/basics/act.mdx:6-218]()

### 4.2 `extract()` - Structured Data Extraction

`extract()` extracts structured data guided by a schema specification (Zod in TS, Pydantic in Python, Go structs). It validates extracted data against the schema, returning fully typed results [packages/docs/v4/basics/extract.mdx:6-332]().

`extract()` is ideal for scraping data in the expected shape and handling schema variants such as arrays, primitives, nested objects.

For schema definitions, cross-language compatibility, options, and reliability tips, see [extract() - Structured Data Extraction](#4.2).

Sources: [packages/docs/v4/basics/extract.mdx:6-332]()

### 4.3 `observe()` - Element Discovery

`observe()` discovers actionable elements on a web page matching your instruction. Returns a list of `Action` objects with selectors, descriptions, and methods [packages/docs/v4/basics/observe.mdx:6-256]().

The common pattern is to use `observe()` followed by `act()` with cached `Action`s for deterministic replay and cost reduction. Use `observe()` to validate elements before executing critical steps or to build action maps dynamically.

For detailed usage scenarios, return types, and recommended practices, see [observe() - Element Discovery](#4.3).

Sources: [packages/docs/v4/basics/observe.mdx:6-256]()

### 4.4 Page Operations and Navigation

The `Page` class offers deterministic navigation and context operations complementing AI-powered primitives:

- `goto(url, options)`, `reload()`, `goBack()`, `goForward()`
- `waitForLoadState(state)`
- `evaluate()`, `addInitScript()`
- `screenshot()`
- Navigation state and response handling returning main-document `Response`

These methods integrate seamlessly with AI-driven steps for controlled browsing sessions.

For a comprehensive reference of signatures, options, and behaviors, see [Page Operations and Navigation](#4.4).

Sources: [packages/extension/services/actService.ts:36-36]()

### 4.5 Locator and Element Interaction

Stagehand’s locator system supports deep traversal into Shadow DOMs and cross-iframe (OOPIF) contexts using `deepLocator()` or `>>` selector chains. Methods enable click, hover, drag-and-drop by coordinates or locators, text input (`type()`), key presses (`keyPress()`), and accessibility tree snapshots [packages/extension/handlers/handlerUtils/actHandlerUtils.js:6-6]().

This allows precise and low-level control of complex page elements where natural language is insufficient or inefficient.

For details on locator syntax, element interaction primitives, and useful snapshot structures, see [Locator and Element Interaction](#4.5).

Sources: [packages/extension/handlers/handlerUtils/actHandlerUtils.js:6-6]()

### 4.6 WebMCP - Web Model Context Protocol

WebMCP exposes first-party, page-registered tools accessible via page tools and tool invocation helpers. These tools offer standardized interaction surfaces for extended functionality on pages, often requiring special Chrome flags for enhanced capabilities [packages/docs/v4/migrations/browser-use.mdx:28-30]().

WebMCP supports listing available tools, invoking them with options, and handling invocation results asynchronously.

For in-depth protocol details, tool types, and experimental flags, see [WebMCP - Web Model Context Protocol](#4.6).

Sources: [packages/docs/v4/migrations/browser-use.mdx:28-30]()

---

## Summary Diagram: Natural Language Instructions to Browser Actions

```mermaid
graph TD
    NaturalLang["\"User Instruction\""]
    Schema["\"Extraction Schema\""]
    StagehandAPI["Stagehand SDK"]
    Runtime["Extension Runtime"]
    Browser["Chromium Browser"]

    NaturalLang -->|act()/observe()/extract()| StagehandAPI
    Schema -->|validation| StagehandAPI
    StagehandAPI --> Runtime
    Runtime --> Browser
    Runtime -->|snapshots| StagehandAPI
    StagehandAPI -->|actions| Runtime
```

Sources: [packages/docs/v4/migrations/browser-use.mdx:11-32]()

---

For detailed usage, examples, and best practices, explore the child pages:

- [act() - Semantic Action Execution](#4.1)
- [extract() - Structured Data Extraction](#4.2)
- [observe() - Element Discovery](#4.3)
- [Page Operations and Navigation](#4.4)
- [Locator and Element Interaction](#4.5)
- [WebMCP - Web Model Context Protocol](#4.6)

---

# Page: act() - Semantic Action Execution

# act() - Semantic Action Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/best-practices/user-data.mdx](packages/docs/v2/best-practices/user-data.mdx)
- [packages/docs/v3/basics/act.mdx](packages/docs/v3/basics/act.mdx)
- [packages/docs/v3/basics/extract.mdx](packages/docs/v3/basics/extract.mdx)
- [packages/docs/v3/basics/observe.mdx](packages/docs/v3/basics/observe.mdx)
- [packages/docs/v3/best-practices/caching.mdx](packages/docs/v3/best-practices/caching.mdx)
- [packages/docs/v3/best-practices/cost-optimization.mdx](packages/docs/v3/best-practices/cost-optimization.mdx)
- [packages/docs/v3/best-practices/deterministic-agent.mdx](packages/docs/v3/best-practices/deterministic-agent.mdx)
- [packages/docs/v3/references/act.mdx](packages/docs/v3/references/act.mdx)
- [packages/docs/v3/references/extract.mdx](packages/docs/v3/references/extract.mdx)
- [packages/docs/v3/references/observe.mdx](packages/docs/v3/references/observe.mdx)
- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

The `act()` method in Stagehand provides semantic action execution on web pages through either natural language instructions or deterministic `Action` objects. It leverages AI-powered inference via `[packages/extension/services/actService.ts:62-67]()` to translate high-level user intent into precise browser actions by analyzing the page's accessibility tree and DOM structure.

This leaf page documents:

- Supported method signatures: natural language strings, configuration options (`cache`, `selfHeal`, `variables`), and pre-computed `Action` objects.
- The structure and fields of `ActResult` and internal data types as defined in `[packages/extension/services/actService.ts:1-10]()`.
- Integration with Browserbase server-side caching (`[packages/extension/services/cacheService.ts:84-94]()`) and deterministic replay (`[packages/extension/services/actService.ts:104-113]()`).
- Best practices for writing effective instructions, including variable substitution for sensitive data.
- Key differences from deterministic Playwright-style page methods.

Sources: [packages/extension/services/actService.ts:62-67]()

---

## Method Signatures and Data Structures

The `act()` method accepts two forms of input: a natural language instruction or a deterministic `Action` object (`[packages/extension/services/actService.ts:104-113]()`) to replay an action without model inference.

### Supported Invocation Patterns

- **Natural Language Instruction**

  Execute an action described in plain English. The method handles inference to find the right UI element and interaction `[packages/extension/services/actService.ts:115-150]()`.

  ```typescript
  await stagehand.act("click the add to cart button");
  ```

- **Action Object Replay**

  Executes a previously observed and returned `Action` deterministically by replaying stored selectors and methods via `takeDeterministicAction`, avoiding inference `[packages/extension/services/actService.ts:104-113]()`.

  ```typescript
  const actions = await stagehand.observe("find the submit button");
  await stagehand.act(actions[0]);
  ```

- **Options Configuration**

  Optional parameters control caching, execution timeouts, self-healing behavior, and variable substitution `[packages/extension/services/actService.ts:48-60]()`.

  Example in TypeScript:

  ```typescript
  await stagehand.act("click the login button", {
    cache: false,         // Disable server cache for this call
    selfHeal: true,       // Enable self-healing for selector recovery
    variables: {          // Substitute variables in the instruction
      username: "alice"
    },
    timeout: 15000        // Timeout override in milliseconds
  });
  ```

### Core Data Interfaces

| Interface / Type | Description |
|------------------|-------------|
| **`Action`** | Represents a precise interaction target with fields: <br> - `selector`: XPath/CSS selector locating the element <br> - `description`: human-readable label <br> - `method`: the interaction method (e.g., `"click"`, `"fill"`) <br> - `arguments`: method parameters (e.g., fill text) `[packages/extension/services/cacheService.ts:136-153]()`|
| **`ActServiceOptions`** | Optional configuration: <br> - `cache`: enable/disable Browserbase server-side cache <br> - `selfHeal`: enable retry on selector failure <br> - `variables`: key-value pairs for variable substitution in instructions<br> - `timeout`: maximum execution timeout <br> `[packages/extension/services/actService.ts:48-60]()`, `[packages/extension/services/cacheService.ts:84-94]()`|
| **`ActResult`** | Returned after execution: <br> - `success`: boolean indicating action success <br> - `message`: human-readable status message <br> - `actionDescription`: description of the action <br> - `actions`: executed `Action` array <br> `[packages/extension/services/actService.ts:1-10]()` |

Sources: [packages/extension/services/actService.ts:48-60](), [packages/extension/services/cacheService.ts:84-94]()

---

## System Architecture: Natural Language to Code Execution

This diagram illustrates the flow from a user's natural language instruction down to deterministic browser execution, bridging natural language input space to internal extension service entities.

### Title: Natural Language to Code Entity Execution Flow for act()
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent[""click the add to cart button""]
        Variables[""variables: { username: ... }""]
    end

    subgraph "CodeEntitySpace"
        StagehandClient["Stagehand.act()"]
        ActService["actService.ts: act()"]
        CacheService["cacheService.ts: withCache()"]
        CacheClient["CacheClient"]
        Inference["inference.ts: act()"]
        CdpConnection["CdpConnection / Understudy"]
    end

    UserIntent --> StagehandClient
    Variables --> StagehandClient
    StagehandClient --> ActService
    ActService --> CacheService
    CacheService --> CacheClient
    CacheClient -- "MISS" --> Inference
    CacheClient -- "HIT" --> CdpConnection
    Inference --> CdpConnection
```

Sources: [packages/extension/services/actService.ts:62-67](), [packages/extension/services/cacheService.ts:55-72](), [packages/extension/inference.ts:36-42]()

---

## Caching, Self-Healing, and Deterministic Replay

Stagehand integrates Browserbase server-side caching via `[packages/extension/services/cacheService.ts:22-31]()` to reduce inference calls and speed up workflows.

### Title: Semantic Action Caching and Replay Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InstructionInput[""Instruction and Optional Variables""]
    end

    subgraph "CodeEntitySpace"
        ActCall["actService.ts: act()"]
        BuildData["cacheService.ts: buildActCacheData()"]
        ServerCache["CacheClient / Server Cache"]
        RunPipeline["actService.ts: runActPipeline()"]
        Deterministic["takeDeterministicAction()"]
    end

    InstructionInput --> ActCall
    ActCall --> BuildData
    BuildData --> ServerCache
    ServerCache -- "HIT" --> Deterministic
    ServerCache -- "MISS" --> RunPipeline
    RunPipeline --> Deterministic
```

**Details:**

- `act()` calls are serialized via `[packages/extension/services/cacheService.ts:84-94]()` into a cache payload including instruction and options.
- The Browserbase cache returns cached responses for repeated identical calls.
- On cache `MISS`, `[packages/extension/services/actService.ts:152-213]()` (`runActPipeline`) captures snapshots and invokes LLM generation.
- The resulting `Action` is passed to `takeDeterministicAction()`, executing the interaction via Understudy handlers `[packages/extension/handlers/handlerUtils/actHandlerUtils.ts:16-19]()`.

Sources: [packages/extension/services/cacheService.ts:84-94](), [packages/extension/services/actService.ts:152-213]()

---

## Instruction Best Practices and Security

Writing clear instructions and utilizing variable substitution ensures high cache hit rates and secure credential handling.

### Prompting Best Practices

- **Single-step granularity:** Break complex workflows into small, single `act()` steps rather than combining instructions.
- **Anchor on element types and labels:** Use specific descriptions like `"click the Sign In button"`.

### Variable Substitution and Security

- Use `%variables%` placeholders in instructions and pass sensitive values inside the `variables` options map (`[packages/extension/services/actService.ts:108-125]()`).
- Real values remain client-side, avoiding exposure to logs or external telemetry.

Example:

```typescript
await stagehand.act("type %username% into the login field", {
  variables: {
    username: "alice@example.com",
  },
});
```

Sources: [packages/extension/services/actService.ts:108-125]()

---

## Differences from Deterministic Page Methods

Stagehand exposes deterministic Playwright-style APIs alongside `act()`.

| Dimension                   | `page.locator().click()`                     | `stagehand.act()`                                                  |
|----------------------------|----------------------------------------------|--------------------------------------------------------------------|
| **Selection Mechanism**     | Developer-supplied precise selectors         | AI inference analyzes accessibility tree and DOM `[packages/extension/services/actService.ts:153-170]()` |
| **Resilience to DOM Changes** | Breaks immediately if selectors fail         | Self-heals by re-inferring selectors if actions fail               |
| **Performance & Cost**      | Zero LLM cost, instant execution             | Incurs LLM cost unless served from cache                           |

Sources: [packages/extension/services/actService.ts:153-170]()

---

Sources for entire page:
- [packages/extension/services/actService.ts:48-213]()
- [packages/extension/services/cacheService.ts:22-94]()
- [packages/extension/inference.ts:36-42]()

---

# Page: extract() - Structured Data Extraction

# extract() - Structured Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)
- [packages/sdk-go/examples/extract.go](packages/sdk-go/examples/extract.go)
- [packages/sdk-python/examples/extract.py](packages/sdk-python/examples/extract.py)
- [packages/sdk-ts/examples/extract.ts](packages/sdk-ts/examples/extract.ts)
- [packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts](packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts)

</details>



## Purpose and Scope

This page provides full technical details on the `extract()` primitive in Stagehand v4, which extracts structured data from web pages using large language models. It covers cross-language schema usage (TypeScript, Python, and Go), configuration options, return value shapes (`data` and `metadata`), server-side caching behavior, and reliability patterns.

Sources: [packages/docs/v4/basics/extract.mdx:1-49](), [packages/sdk-ts/examples/extract.ts:1-31]()

---

## Schema Usage Across Languages

The `extract()` primitive takes a natural language instruction and an output shape. Stagehand validates the resulting data against this schema before returning it, ensuring strongly typed objects across all supported SDK languages.

### TypeScript (`zod`)
In TypeScript, schemas are defined using `zod/v4`. The return type is inferred directly from the schema via `z.infer<T>`.

```typescript
const result = await stagehand.extract(
  "Extract the page heading and description",
  z.object({
    heading: z.string(),
    description: z.string(),
  }),
);
```

Sources: [packages/docs/v4/basics/extract.mdx:10-16](), [packages/sdk-ts/examples/extract.ts:20-26]()

### Python (`pydantic`)
In Python, schemas are expressed as `BaseModel` classes, leveraging Pydantic for validation and serialization.

```python
class PageInfo(BaseModel):
    heading: str
    description: str

result = await stagehand.extract(
    "Extract the page heading and description",
    PageInfo,
)
```

Sources: [packages/docs/v4/basics/extract.mdx:18-29](), [packages/sdk-python/examples/extract.py:14-36]()

### Go (Generics & Struct Tags)
In the Go SDK, `Extract[T]()` utilizes Go generics where `T` is a struct type annotated with JSON struct tags. Stagehand derives the JSON Schema automatically.

```go
type pageInfo struct {
	Heading     string `json:"heading"`
	Description string `json:"description"`
}

result, err := stagehand.Extract[pageInfo](
	ctx,
	client,
	"Extract the page heading and description",
	nil,
)
```

Sources: [packages/docs/v4/basics/extract.mdx:31-45](), [packages/sdk-go/examples/extract.go:14-63]()

Sources: [packages/docs/v4/basics/extract.mdx:10-48](), [packages/sdk-ts/examples/extract.ts:20-26](), [packages/sdk-python/examples/extract.py:14-36](), [packages/sdk-go/examples/extract.go:14-63]()

---

## Return Values and Metadata Structure

Every `extract()` call returns a composite result object containing two primary fields:
- `data`: The extracted payload matching the supplied schema or type definition.
- `metadata`: Operational details, including `actionId` and server-side cache status (`HIT`, `MISS`, or `DISABLED`).

```typescript
{
  data: {
    heading: "Example Domain",
    description: "This domain is for use in illustrative examples..."
  },
  metadata: {
    actionId: "act_01HZY...",
    cache: { status: "MISS", missReason: "not_found" }
  }
}
```

Sources: [packages/docs/v4/basics/extract.mdx:61-64](), [packages/docs/v3/references/extract.mdx:143-163](), [packages/extension/tests/cache-service.test.ts:20-69]()

---

## Execution Flow and Cache Integration

When `extract()` is invoked, the request flows through the SDK layer into the extension runtime, where accessibility trees and optional viewport snapshots are captured, sent to the Model Gateway, and validated.

### Diagram: extract() Execution and Caching Pipeline
```mermaid
flowchart TD
    subgraph SDKLayer ["SDK Layer"]
        A["stagehand.extract()"]
        B["SchemaValidation"]
    end
    subgraph ProtocolLayer ["Protocol Layer"]
        C["JsonRpcRequest"]
        D["ExtensionRuntimeServiceWorker"]
    end
    subgraph CacheLayer ["Browserbase Cache Layer"]
        E["cacheService.withCache()"]
        F{"CacheHit?"}
    end
    subgraph LLMLayer ["LLM Inference Layer"]
        G["ModelGatewayPayloadDelivery"]
        H["StructuredExtraction"]
    end

    A --> C
    C --> D
    D --> E
    E --> F
    F -->|"HIT"| B
    F -->|"MISS"| G
    G --> H
    H --> B
```

Sources: [packages/extension/tests/cache-service.test.ts:20-138](), [packages/docs/v4/best-practices/caching.mdx:10-18]()

---

## Bridging Natural Language Space to Code Entity Space

To understand how natural language inputs translate into code execution within Stagehand v4, the following diagrams associate high-level natural language instructions and options with concrete SDK and protocol code entities.

### Diagram: Instruction-to-Method Entity Mapping
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["\"Extract the page heading\""]
        NL2["\"Extract product list array\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["Stagehand.extract()"]
        CE2["z.object() / Pydantic BaseModel / Extract[T]()"]
        CE3["CacheMetadata"]
    end

    NL1 --> CE1
    NL2 --> CE1
    CE1 --> CE2
    CE1 --> CE3
```

Sources: [packages/docs/v4/basics/extract.mdx:10-48](), [packages/extension/tests/cache-service.test.ts:20-56]()

### Diagram: Configuration Option Mapping
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLOpt1["\"Skip server cache for credentials\""]
        NLOpt2["\"Capture visual screenshot\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CEOpt1["ExtractOptions.cache / StagehandClientExtractOptions"]
        CEOpt2["ExtractOptions.screenshot"]
        CEOpt3["cacheService.buildCacheContext()"]
    end

    NLOpt1 --> CEOpt1
    NLOpt2 --> CEOpt2
    CEOpt1 --> CEOpt3
```

Sources: [packages/docs/v4/best-practices/caching.mdx:109-194](), [packages/extension/tests/cache-service.test.ts:10-18]()

---

# Page: observe() - Element Discovery

# observe() - Element Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/best-practices/user-data.mdx](packages/docs/v2/best-practices/user-data.mdx)
- [packages/docs/v3/basics/act.mdx](packages/docs/v3/basics/act.mdx)
- [packages/docs/v3/basics/extract.mdx](packages/docs/v3/basics/extract.mdx)
- [packages/docs/v3/basics/observe.mdx](packages/docs/v3/basics/observe.mdx)
- [packages/docs/v3/best-practices/caching.mdx](packages/docs/v3/best-practices/caching.mdx)
- [packages/docs/v3/best-practices/cost-optimization.mdx](packages/docs/v3/best-practices/cost-optimization.mdx)
- [packages/docs/v3/best-practices/deterministic-agent.mdx](packages/docs/v3/best-practices/deterministic-agent.mdx)
- [packages/docs/v3/references/act.mdx](packages/docs/v3/references/act.mdx)
- [packages/docs/v3/references/extract.mdx](packages/docs/v3/references/extract.mdx)
- [packages/docs/v3/references/observe.mdx](packages/docs/v3/references/observe.mdx)
- [packages/evals/tasks/bench/observe/observe_vantechjournal.ts](packages/evals/tasks/bench/observe/observe_vantechjournal.ts)
- [packages/extension/understudy/a11y/snapshot/capture.test.ts](packages/extension/understudy/a11y/snapshot/capture.test.ts)
- [packages/extension/understudy/a11y/snapshot/capture.ts](packages/extension/understudy/a11y/snapshot/capture.ts)
- [packages/extension/understudy/a11y/snapshot/domTree.test.ts](packages/extension/understudy/a11y/snapshot/domTree.test.ts)
- [packages/extension/understudy/a11y/snapshot/domTree.ts](packages/extension/understudy/a11y/snapshot/domTree.ts)

</details>



## Purpose and Scope
The `observe()` method is a core AI primitive in Stagehand v4, designed to discover actionable elements on a web page based on natural language instructions. Rather than performing state changes, it inspects current page layers—primarily via accessibility trees, element maps, and DOM snapshots—and returns structured `Action` objects with precise selectors and interaction methods. This facilitates planning, validation, caching, and deterministic replay of browser automation workflows.

Sources: [packages/docs/v3/basics/observe.mdx:11-34]()

---

## Core Concepts & Element Discovery vs. Action Execution
`observe()` differs from `act()` in that it performs zero state mutations on the browser. It scans page layers (working through accessibility trees and frame hierarchies via Understudy) to identify elements matching the developer’s natural language query. The resulting `Action` objects provide executable commands with concrete selectors that can be reused or passed directly into `act()` for deterministic execution.

Sources: [packages/docs/v3/basics/observe.mdx:17-48]()

---

## Architecture and Data Flow

The conversion from a natural language instruction to executable code entities spans the SDK runtime, Understudy DOM indexers, and caching services.

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"]
    SDKRuntime["SDKRuntime"]
    CodeEntitySpace["CodeEntitySpace"]

    NaturalLanguageSpace -->|instruct| SDKRuntime
    SDKRuntime -->|captureHybridSnapshot| CaptureTs["packages/extension/understudy/a11y/snapshot/capture.ts:60-147"]
    CaptureTs -->|getDomTreeWithFallback| DomTreeTs["packages/extension/understudy/a11y/snapshot/domTree.ts:121-152"]
    DomTreeTs -->|ActionObject| CodeEntitySpace
```
*Title: observe() Data Flow from Natural Language to Code Entity Space*

- Natural language queries are processed by `stagehand.observe()` in the SDK runtime.
- The runtime delegates to `captureHybridSnapshot()` to build frame contexts and inspect DOM trees [packages/extension/understudy/a11y/snapshot/capture.ts:60-147]().
- Adaptive CDP strategies (`getDomTreeWithFallback()`) resolve deep DOM structures without blowing CBOR encoder limits [packages/extension/understudy/a11y/snapshot/domTree.ts:121-152]().
- Discovered entities are returned as strongly-typed `Action` records residing in Code Entity Space.

Sources: [packages/extension/understudy/a11y/snapshot/capture.ts:60-147](), [packages/extension/understudy/a11y/snapshot/domTree.ts:121-152]()

---

## Snapshot Capture and DOM Tree Discovery

When `observe()` executes, Understudy captures a hybrid DOM and accessibility snapshot to feed the LLM inference engine. This involves robust fallback mechanisms for complex pages:

1. **Adaptive Depth Retries**: `getDomTreeWithFallback()` invokes `DOM.getDocument` with decreasing depth budgets if CBOR stack limit errors occur [packages/extension/understudy/a11y/snapshot/domTree.ts:121-152]().
2. **Hybrid Snapshot Merging**: `captureHybridSnapshot()` coordinates frame contexts, scoping, and exclusion intervals across multiple CDP sessions before building global XPath maps [packages/extension/understudy/a11y/snapshot/capture.ts:60-147]().

Sources: [packages/extension/understudy/a11y/snapshot/capture.ts:60-147](), [packages/extension/understudy/a11y/snapshot/domTree.ts:121-152]()

---

## Multi-Language Usage

Stagehand maintains strict interface parity for `observe()` across its TypeScript, Python, and Go SDKs.

### TypeScript
```typescript
const [page] = await browser.context.pages();
if (!page) throw new Error("Stagehand initialized without an active page");
await page.goto("https://example.com");
const actions = await stagehand.observe("find the learn more button");
if (actions.length > 0) {
  await stagehand.act(actions[0]);
}
```
Sources: [packages/docs/v3/basics/observe.mdx:40-44]()

### Python
```python
page = (await browser.context.pages())[0]
if page is None:
    raise RuntimeError("Stagehand initialized without an active page")
await page.goto("https://example.com")
result = await stagehand.observe("find the learn more button")
if result:
    await stagehand.act(result[0])
```
Sources: [packages/docs/v3/basics/observe.mdx:182-203]()

### Go
```go
page, err := browserContext.ActivePage(ctx)
if err != nil {
    return err
}
if page == nil {
    return errors.New("Stagehand initialized without an active page")
}
if _, err := page.Goto(ctx, "https://example.com", nil); err != nil {
    return err
}

actions, err := stagehand.Observe(ctx, "find the learn more button", nil)
if err == nil && len(actions) > 0 {
    _, _ = stagehand.Act(ctx, actions[0], nil)
}
```
Sources: [packages/docs/v3/basics/observe.mdx:182-203]()

Sources: [packages/docs/v3/basics/observe.mdx:182-203]()

---

## Action Object Structure and Benchmark Validation

`observe()` yields structured arrays of action entries containing `selector`, `description`, `method`, and `arguments`. In benchmark validation suites, observed selectors are verified by resolving them in-page and matching against expected selectors.

```typescript
const observations = await stagehand.observe("Find the 'load more' link");
const foundMatch = await matchingSelector(page, observations[0].selector, expectedLocators);
```

Sources: [packages/docs/v3/references/observe.mdx:147-155]()

---

## Observe + Act: Deterministic Replay Pattern

The `observe+act` pattern executes `observe()` to pre-calculate actions, bypassing subsequent LLM inference during execution.

```mermaid
sequenceDiagram
    participant NaturalLanguageSpace as "NaturalLanguageSpace"
    participant stagehandObserve as "stagehand.observe()"
    participant cacheService as "cacheService.ts"
    participant stagehandAct as "stagehand.act()"

    NaturalLanguageSpace->>stagehandObserve: "Find 'load more' link"
    stagehandObserve->>cacheService: lookupWithCache()
    cacheService-->>stagehandObserve: Discovered Action[]
    stagehandObserve-->>NaturalLanguageSpace: Action Dispatched
    NaturalLanguageSpace->>stagehandAct: pass Action object
    Note over stagehandAct: "Deterministic replay without LLM inference"
    stagehandAct->>CodeEntitySpace: Execute selector action
```
*Title: Observe + Act Deterministic Replay Sequence Bridging Spaces*

Sources: [packages/docs/v3/basics/observe.mdx:131-155](), [packages/docs/v3/basics/act.mdx:190-200]()

---

# Page: Page Operations and Navigation

# Page Operations and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/tests/sdk-reference.test.ts](packages/docs/tests/sdk-reference.test.ts)
- [packages/docs/v2/best-practices/using-multiple-tabs.mdx](packages/docs/v2/best-practices/using-multiple-tabs.mdx)
- [packages/docs/v3/basics/webmcp.mdx](packages/docs/v3/basics/webmcp.mdx)
- [packages/docs/v3/references/page.mdx](packages/docs/v3/references/page.mdx)
- [packages/docs/v4/reference/page.mdx](packages/docs/v4/reference/page.mdx)
- [packages/docs/v4/reference/webmcp.mdx](packages/docs/v4/reference/webmcp.mdx)
- [packages/evals/core/tasks/page-info/get_url.ts](packages/evals/core/tasks/page-info/get_url.ts)
- [packages/evals/tasks/bench/act/amazon_add_to_cart.ts](packages/evals/tasks/bench/act/amazon_add_to_cart.ts)
- [packages/evals/tasks/bench/act/checkboxes.ts](packages/evals/tasks/bench/act/checkboxes.ts)
- [packages/evals/tasks/bench/act/csr_in_oopif.ts](packages/evals/tasks/bench/act/csr_in_oopif.ts)
- [packages/evals/tasks/bench/act/csr_in_spif.ts](packages/evals/tasks/bench/act/csr_in_spif.ts)
- [packages/evals/tasks/bench/act/custom_dropdown.ts](packages/evals/tasks/bench/act/custom_dropdown.ts)
- [packages/evals/tasks/bench/act/dropdown.ts](packages/evals/tasks/bench/act/dropdown.ts)
- [packages/evals/tasks/bench/act/google_flights.ts](packages/evals/tasks/bench/act/google_flights.ts)
- [packages/sdk-go/rpc_client.go](packages/sdk-go/rpc_client.go)
- [packages/sdk-go/rpc_client_test.go](packages/sdk-go/rpc_client_test.go)
- [packages/sdk-python/src/stagehand/rpc_client.py](packages/sdk-python/src/stagehand/rpc_client.py)
- [packages/sdk-python/tests/test_rpc_client.py](packages/sdk-python/tests/test_rpc_client.py)
- [packages/sdk-ts/src/page.ts](packages/sdk-ts/src/page.ts)
- [packages/sdk-ts/src/rpcClient.ts](packages/sdk-ts/src/rpcClient.ts)
- [packages/sdk-ts/tests/rpcClient.test.ts](packages/sdk-ts/tests/rpcClient.test.ts)

</details>



This wiki page documents the `Page` class API, which serves as the primary interface for browser navigation, page inspection, JavaScript evaluation, screenshot capture, and WebMCP tool interaction [packages/docs/v4/reference/page.mdx:3-7](). While [Locator and Element Interaction](4.5) handles fine-grained element-specific actions, the `Page` class manages the lifecycle, network interactions, and state of a top-level browser target [packages/docs/v4/reference/page.mdx:7-7]().

Sources: [packages/docs/v4/reference/page.mdx:3-7]()

---

## Overview and Page Architecture

The `Page` class represents a single top-level browser target (typically a browser tab). It combines deterministic browser controls with Stagehand's natural-language `act`, `observe`, and `extract` methods [packages/docs/v4/reference/page.mdx:7-7](). In the v4 architecture, the `Page` object is accessed via the browser context or created via `BrowserContext.newPage()` [packages/docs/v4/reference/context.mdx:13-17]().

### Key Components & Code Entities

- `Stagehand`: Root entry point coordinating initialization and cleanup (`packages/sdk-ts/src/stagehand.ts`()).
- `StagehandBrowser`: Encapsulates the underlying browser session (`packages/sdk-ts/src/browser.ts`()).
- `BrowserContext`: Manages pages, cookies, headers, policies, and clipboard access [packages/docs/v4/reference/context.mdx:3-7]().
- `Page`: Represents an individual tab/page exposing navigation (`goto`, `reload`, `goBack`, `goForward`), inspection (`url`, `title`), evaluation (`evaluate`), and WebMCP tool discovery (`tools()`) [packages/docs/v4/reference/page.mdx:7-8]().
- `Response`: Represents the main-document network response resulting from navigation methods [packages/docs/v4/reference/response.mdx:3-7]().

Title: "Stagehand Page Class and Core Entities"
```mermaid
classDiagram
    class Stagehand {
        +browser: StagehandBrowser
        +close() Promise~void~
    }
    class StagehandBrowser {
        +context: BrowserContext
    }
    class BrowserContext {
        +clipboard: BrowserClipboard
        +pages() Promise~Page[]~
        +newPage(url) Promise~Page~
        +activePage() Promise~Page~
        +addInitScript(script, arg)
    }
    class Page {
        +goto(url, options) Promise~Response|null~
        +reload(options) Promise~Response|null~
        +goBack(options) Promise~Response|null~
        +goForward(options) Promise~Response|null~
        +url() string
        +title() Promise~string~
        +screenshot(options) Promise~Buffer~
        +evaluate(fn, arg) Promise~R~
        +tools(options) Promise~WebMCPTool[]~
    }
    class Response {
        +status() number
        +ok() boolean
        +text() Promise~string~
        +json() Promise~T~
        +finished() Promise~Error|null~
    }

    Stagehand --> StagehandBrowser : "owns"
    StagehandBrowser --> BrowserContext : "exposes"
    BrowserContext --> Page : "manages"
    Page ..> Response : "returns on navigation"
```

Sources: [packages/docs/v4/reference/context.mdx:7-58](), [packages/docs/v4/reference/page.mdx:7-126](), [packages/docs/v4/reference/response.mdx:7-82]()

---

## Navigation Methods and Navigation States

Navigation primitives in Stagehand return the final main-document `Response` when the navigation produces a network request [packages/docs/v4/reference/response.mdx:7-8](). Redirects return the final response in the chain [packages/docs/v4/reference/response.mdx:7-8]().

### LoadState Definitions

Stagehand supports three target load states for navigation and waiting [packages/docs/v4/reference/page.mdx:38-41]():

| `LoadState`         | Description                                             |
|---------------------|---------------------------------------------------------|
| `load`              | Wait for the standard window `load` event [packages/docs/v4/reference/page.mdx:38-41]()  |
| `domcontentloaded`  | Wait for the `DOMContentLoaded` event (default) [packages/docs/v4/reference/page.mdx:38-41]()        |
| `networkidle`       | Wait for the network to be idle (no active requests) [packages/docs/v4/reference/page.mdx:38-41]()    |

Sources: [packages/docs/v4/reference/page.mdx:38-41](), [packages/docs/v3/references/page.mdx:47-52]()

### `goto(url, options?)`

Navigates the page to a destination URL and returns a `Promise<Response | null>` [packages/docs/v4/reference/page.mdx:19-46](). Accepts options including:

- `timeout`: Maximum wait time in milliseconds [packages/docs/v4/reference/page.mdx:34-36]().
- `waitUntil`: Target load state, one of `"load"`, `"domcontentloaded"` (default), or `"networkidle"` [packages/docs/v4/reference/page.mdx:38-41]().

When no network response is produced by the navigation (e.g., same-document navigations, `data:` URLs), it returns `null` [packages/docs/v4/reference/page.mdx:44-46]().

```typescript
const response = await page.goto("https://example.com", { waitUntil: "networkidle" });
```

Sources: [packages/docs/v4/reference/page.mdx:19-46]()

### `reload(options?)`

Reloads the current page and returns a `Promise<Response | null>` upon completion [packages/docs/v4/reference/page.mdx:48-54](). Options include:

- `ignoreCache`: Whether to bypass the browser cache [packages/docs/v4/reference/page.mdx:59-61]().
- `timeout`: Maximum wait time in milliseconds [packages/docs/v4/reference/page.mdx:63-65]().
- `waitUntil`: Target load state (same as `goto`) [packages/docs/v4/reference/page.mdx:67-70]().

```typescript
const response = await page.reload({ ignoreCache: true });
```

Sources: [packages/docs/v4/reference/page.mdx:48-75]()

### `goBack()` / `goForward()`

Navigate backward or forward in browser history. Returns `Promise<Response | null>` [packages/docs/v4/reference/page.mdx:77-125](). The return will be `null` if no history navigation occurs or no network response is produced [packages/docs/v4/reference/page.mdx:98-100](). Options include `timeout` and `waitUntil` [packages/docs/v4/reference/page.mdx:85-96]().

```typescript
const backResponse = await page.goBack();
const forwardResponse = await page.goForward({ waitUntil: "load" });
```

Sources: [packages/docs/v4/reference/page.mdx:77-125]()

### `waitForLoadState(state: LoadState, options?)`

Waits for the page to reach a specific load state after navigation or during any other state transition. Respects timeout settings [packages/sdk-ts/src/rpcClient.ts:67-72]().

Sources: [packages/sdk-ts/src/rpcClient.ts:67-72]()

### Navigation and Evaluation Data Flow (Code Entity Space)

Title: "Navigation and Evaluation Data Flow"
```mermaid
sequenceDiagram
    participant SDK as "RPCClient (packages/sdk-ts/src/rpcClient.ts)"
    participant Page as "Page (packages/sdk-ts/src/page.ts)"
    participant Context as "BrowserContext (packages/sdk-ts/src/browserContext.ts)"
    participant Browser as "ChromiumBrowser"

    SDK->>Page: goto("https://example.com", options)
    Page->>Context: dispatchNavigationCommand(url)
    Context->>Browser: CDP: Page.navigate
    Browser-->>Context: Navigation Lifecycle Event
    Context-->>Page: Main-Document Response Metadata
    Page-->>SDK: Response | null
    
    rect secondary
    Note over SDK, Browser: Lazy Body Access
    SDK->>Response: response.text()
    Response->>Browser: CDP: IO.read
    Browser-->>SDK: UTF-8 String Body
    end
```

Sources: [packages/docs/v4/reference/page.mdx:19-125](), [packages/docs/v4/reference/response.mdx:7-81]()

---

## The Response Object

The `Response` object, returned from navigation methods (`goto`, `reload`, `goBack`, and `goForward`), represents the network response from the main document navigation [packages/docs/v4/reference/response.mdx:7-8](). It exposes HTTP metadata, response body retrieval methods, and completion state tracking.

### Key Methods and Properties

- `url()`: Returns the final URL of the response [packages/docs/v4/reference/response.mdx:10-15]().
- `status()`: HTTP status code [packages/docs/v4/reference/response.mdx:16-20]().
- `statusText()`: HTTP status text [packages/docs/v4/reference/response.mdx:21-25]().
- `ok()`: `true` for 2xx status codes [packages/docs/v4/reference/response.mdx:26-30]().
- `headers()`: Returns a lowercase map of response headers [packages/docs/v4/reference/response.mdx:31-35]().
- `body()`: Returns raw response body bytes as a buffer [packages/docs/v4/reference/response.mdx:60-65]().
- `text()`: Returns response body decoded as UTF-8 string [packages/docs/v4/reference/response.mdx:66-70]().
- `json<T>()`: Parses response body as JSON [packages/docs/v4/reference/response.mdx:71-75]().
- `finished()`: Resolves to `null` if the navigation request succeeded or an `Error` if it failed [packages/docs/v4/reference/response.mdx:76-81]().

<Note>
Response bodies and full metadata are retrieved lazily. Users should access response methods while the Stagehand session remains alive for completeness [packages/docs/v4/reference/response.mdx:11-13]().
</Note>

### Example Usage

```typescript
const response = await page.goto("https://example.com");
if (response) {
  console.log(response.status(), response.statusText());
  const text = await response.text();
  // Process the response body
}
```

Sources: [packages/docs/v4/reference/response.mdx:7-151]()

---

## WebMCP Operations

Stagehand v4 supports **WebMCP** (Web Model Context Protocol), which allows web pages to register typed, first-party tools that the SDK can discover and invoke directly. This reduces the need for brittle DOM inference by providing structured tool invocation [packages/docs/v4/basics/webmcp.mdx:7-208]().

### Requirements

WebMCP requires Chromium-based browsers launched with the flags `--enable-features=WebMCPTesting,DevToolsWebMCPSupport`. Stagehand sets these flags by default [packages/docs/v4/basics/webmcp.mdx:20-21]().

### Listing WebMCP Tools

Use `page.tools()` to list all WebMCP tools registered on the page and its iframes [packages/docs/v4/basics/webmcp.mdx:24-39](). Each tool has properties like:

- `name`: Tool name [packages/docs/v4/basics/webmcp.mdx:44-44]().
- `description`: Optional description [packages/docs/v4/basics/webmcp.mdx:44-44]().
- `inputSchema`: Optional JSON schema describing input [packages/docs/v4/basics/webmcp.mdx:44-44]().
- `annotations`: Optional metadata [packages/docs/v4/basics/webmcp.mdx:44-44]().
- `frameId`: Frame identifier where the tool was registered [packages/docs/v4/basics/webmcp.mdx:44-44]().

```typescript
const tools = await page.tools();
console.log(tools);
```

### Invoking WebMCP Tools

Invoke a tool by name with input data and optional call options. The invocation returns immediately with a handle exposing a `result()` promise that resolves to the tool's response [packages/docs/v4/basics/webmcp.mdx:50-52]().

```typescript
const invocation = await page.invoke("searchFlights", {
  origin: "SFO",
  destination: "JFK",
});
const result = await invocation.result();
```

Invocations can be cancelled early with `invocation.cancel()` [packages/docs/v4/basics/webmcp.mdx:110-112]().

### Invocation Result Statuses

- `"Completed"`: Tool finished successfully [packages/docs/v4/basics/webmcp.mdx:89-90]().
- `"Canceled"`: Invocation was cancelled [packages/docs/v4/basics/webmcp.mdx:89-90]().
- `"Error"`: Tool execution failed with errors [packages/docs/v4/basics/webmcp.mdx:89-90]().

Sources: [packages/docs/v4/basics/webmcp.mdx:7-130](), [packages/docs/v4/reference/webmcp.mdx:7-139]()

---

## Page State, Evaluation, and Scripts

### `url()` and `title()`

- `url()` returns the current page URL synchronously from cache [packages/docs/v4/reference/page.mdx:129-135]().
- `title()` fetches the page's title asynchronously over the protocol [packages/docs/v4/reference/page.mdx:139-145]().

### `evaluate(pageFunctionOrExpression, arg?)`

Execute JavaScript in the context of the page [packages/sdk-ts/src/rpcClient.ts:99-99]():

- Accepts either a string expression or a function.
- An optional argument can be passed to the function.
- Returns the evaluated result, with JSON serialization support for complex values.

### `addInitScript(source, arg?)`

Scripts added here are evaluated in all newly created documents before any other script runs [packages/sdk-ts/src/rpcClient.ts:85-85](). Registration is typically done on the `BrowserContext` but accessible at the page level to proxy commands [packages/docs/v4/reference/context.mdx:87-95]().

### `screenshot(options?)`

Capture an image of the page viewport or a clipped region [packages/sdk-ts/src/rpcClient.ts:100-100](). The operation runs under a concurrency-safe lock mechanism [packages/extension/understudy/screenshotUtils.ts:1-210]().

Sources: [packages/docs/v4/reference/page.mdx:7-246](), [packages/sdk-ts/src/rpcClient.ts:85-100](), [packages/extension/understudy/screenshotUtils.ts:1-70]()

---

## Summary Table of Core Page Methods

| Method             | Description                                                       | Returns                     |
|--------------------|-----------------------------------------------------------------|-----------------------------|
| `goto(url, options)`| Navigate to URL, await load state [packages/docs/v4/reference/page.mdx:19-46]() | `Promise<Response|null>` [packages/docs/v4/reference/page.mdx:44-46]() |
| `reload(options)`   | Reload current page, optionally ignore cache [packages/docs/v4/reference/page.mdx:48-75]() | `Promise<Response|null>` [packages/docs/v4/reference/page.mdx:73-75]() |
| `goBack(options)`   | Navigate back in history [packages/docs/v4/reference/page.mdx:77-100]() | `Promise<Response|null>` [packages/docs/v4/reference/page.mdx:98-100]() |
| `goForward(options)`| Navigate forward in history [packages/docs/v4/reference/page.mdx:102-125]() | `Promise<Response|null>` [packages/docs/v4/reference/page.mdx:123-125]() |
| `waitForLoadState()`| Wait for page to reach load state [packages/sdk-ts/src/rpcClient.ts:72-72]() | `Promise<void>`              |
| `evaluate(fn, arg)` | Evaluate JS/script in page context [packages/sdk-ts/src/rpcClient.ts:99-99]() | `Promise<any>`               |
| `addInitScript()`   | Inject initialization script for new pages [packages/sdk-ts/src/rpcClient.ts:85-85]() | `Promise<void>`              |
| `screenshot(opts)`  | Capture screenshot of page or region [packages/sdk-ts/src/rpcClient.ts:100-100]() | `Promise<Buffer>`            |
| `tools()`          | List WebMCP tools registered by page [packages/docs/v4/basics/webmcp.mdx:24-39]() | `Promise<WebMCPTool[]>`      |
| `invoke()`          | Invoke a WebMCP tool with structured input [packages/docs/v4/basics/webmcp.mdx:50-52]() | `Promise<WebMCPInvocation>` |

Sources: [packages/docs/v4/reference/page.mdx:19-125](), [packages/sdk-ts/src/rpcClient.ts:67-102](), [packages/docs/v4/basics/webmcp.mdx:24-75]()

---

## Code Entity Space Mapping for Page Operations

Title: "Code Entity Space for Page Operations"
```mermaid
graph TD
  SDKClient["RPCClient (packages/sdk-ts/src/rpcClient.ts)"]
  PageAPI["PageClass (packages/extension/understudy/page.ts)"]
  Runtime["StagehandRuntime (packages/extension/controllers/pageController.ts)"]
  BrowserContext["BrowserContext (packages/sdk-ts/src/browserContext.ts)"]
  CDP["ChromeDevToolsProtocol"]
  ResponseEntity["Response (packages/extension/understudy/response.ts)"]
  WebMCP["WebMCPToolSystem"]
  ScreenshotUtil["ScreenshotUtils (packages/extension/understudy/screenshotUtils.ts)"]

  SDKClient -->|Calls navigation, evaluate, screenshot methods| PageAPI
  PageAPI -->|Forwards commands| Runtime
  Runtime -->|Sends CDP commands| CDP
  CDP -->|Returns results, lifecycle events| Runtime
  Runtime -->|Emits Response instances| ResponseEntity
  PageAPI --> ResponseEntity
  PageAPI --> WebMCP
  PageAPI --> ScreenshotUtil
```

Sources: [packages/extension/understudy/page.ts:181-275](), [packages/extension/controllers/pageController.ts:33-218](), [packages/extension/understudy/response.ts:1-240](), [packages/extension/understudy/screenshotUtils.ts:1-208]()

---

## Detailed Notes

- The `Page` class owns and manages multiple CDP sessions (top-level page and OOPIF iframe sessions). It tracks frames and their associated sessions via a `FrameRegistry` [packages/extension/understudy/page.ts:181-186]().
- Navigation commands (`goto`, `reload`, `goBack`, `goForward`) return `Response | null` where `Response` corresponds to the network request triggered by the main document navigation [packages/docs/v4/reference/response.mdx:7-81]().
- Evaluation of JavaScript supports a fallback retry if the execution context id becomes invalid (e.g., page navigation timing) [packages/extension/understudy/frame.ts:120-180]().
- Screenshots use a locking mechanism to serialize concurrent requests on a page or browser to avoid race conditions and ensure accurate captures [packages/extension/understudy/screenshotUtils.ts:10-70]().

Sources: [packages/extension/understudy/page.ts:181-186](), [packages/docs/v4/reference/response.mdx:7-81](), [packages/extension/understudy/frame.ts:120-180](), [packages/extension/understudy/screenshotUtils.ts:10-70]()

---

# Page: Locator and Element Interaction

# Locator and Element Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/dom/locatorScripts/registry.ts](packages/extension/dom/locatorScripts/registry.ts)
- [packages/extension/dom/locatorScripts/waitForSelector.ts](packages/extension/dom/locatorScripts/waitForSelector.ts)
- [packages/extension/dom/locatorScripts/xpathParser.ts](packages/extension/dom/locatorScripts/xpathParser.ts)
- [packages/extension/tests/frame-locator.test.ts](packages/extension/tests/frame-locator.test.ts)
- [packages/extension/tests/wait-for-selector.test.ts](packages/extension/tests/wait-for-selector.test.ts)
- [packages/extension/tests/xpath-text-predicates.test.ts](packages/extension/tests/xpath-text-predicates.test.ts)
- [packages/extension/understudy/cdp.ts](packages/extension/understudy/cdp.ts)
- [packages/extension/understudy/deepLocator.test.ts](packages/extension/understudy/deepLocator.test.ts)
- [packages/extension/understudy/deepLocator.ts](packages/extension/understudy/deepLocator.ts)
- [packages/extension/understudy/executionContextRegistry.ts](packages/extension/understudy/executionContextRegistry.ts)
- [packages/extension/understudy/frameLocator.ts](packages/extension/understudy/frameLocator.ts)
- [packages/extension/understudy/locator.ts](packages/extension/understudy/locator.ts)
- [packages/extension/understudy/locatorActions.test.ts](packages/extension/understudy/locatorActions.test.ts)
- [packages/extension/understudy/locatorResolution.test.ts](packages/extension/understudy/locatorResolution.test.ts)
- [packages/extension/understudy/progress.test.ts](packages/extension/understudy/progress.test.ts)
- [packages/extension/understudy/progress.ts](packages/extension/understudy/progress.ts)
- [packages/extension/understudy/selectorResolver.ts](packages/extension/understudy/selectorResolver.ts)
- [packages/extension/understudy/waitForSelector.test.ts](packages/extension/understudy/waitForSelector.test.ts)
- [packages/sdk-ts/tests/integration/locatorXPathTextPredicates.test.ts](packages/sdk-ts/tests/integration/locatorXPathTextPredicates.test.ts)

</details>



This page documents the element resolution and interaction layer in Stagehand v4: how raw selector strings are parsed, how elements are located inside frames (including across iframes and shadow DOM boundaries via `deepLocator`), coordinate-based interactions (click, hover, drag), keyboard inputs (type, keyPress), and how accessibility tree snapshots are generated via `snapshot()` (`xpathMap`, `formattedTree`). This layer provides the deterministic foundation that translates high-level AI intents into precise browser actions.

---

## Core Class Relationships and Architecture

The element interaction system is centered around the `Locator` class, which serves as a handle for specific DOM elements, and the underlying `Frame` and snapshot capture engine. It communicates with the browser runtime via the protocol layer.

### Architecture: Natural Language Intent to Code Entities

This diagram bridges high-level semantic intent and natural language operations to the concrete code entities within the SDK and extension runtime:

```mermaid
classDiagram
    direction TB
    class Page {
        +locator(selector) Locator
        +deepLocator(selector) DeepLocatorDelegate
        +click(x, y, options)
        +hover(x, y)
        +dragAndDrop(startX, startY, endX, endY)
        +type(text, options)
        +keyPress(key)
        +snapshot()
    }

    class Locator {
        -session CDPSessionLike
        -selector string
        +click(options)
        +hover()
        +fill(value)
        +type(text, options)
        +selectOption(values)
        +scrollTo(percent)
        +setInputFiles(files)
        +isVisible()
        +isChecked()
        +inputValue()
        +textContent()
        +innerHtml()
        +innerText()
        +backendNodeId()
        +count()
        +centroid()
        +nth(index) Locator
        +first() Locator
    }

    class DeepLocatorDelegate {
        -page Page
        -root Frame
        -selector string
        +click()
        +hover()
        +fill()
        +type()
        +selectOption()
        +scrollTo()
        +setInputFiles()
        +isVisible()
        +isChecked()
        +inputValue()
        +textContent()
        +innerHtml()
        +innerText()
        +backendNodeId()
        +count()
        +centroid()
        +nth()
        +first()
    }

    class FrameLocator {
        -page Page
        -selector string
        +resolveFrame()
        +locator(selector) LocatorDelegate
    }

    class LocatorDelegate {
        -FrameLocator fl
        -string sel
        -int nthIndex
        +click()
        +hover()
        ...
    }

    class Frame {
        +locator(selector) Locator
        +getNodeAtLocation(x, y)
        +getLocationForSelector(selector)
        +getAccessibilityTree(withFrames)
        +evaluate(...)
    }

    Page --> DeepLocatorDelegate : "page.deepLocator(selector)"
    Page --> Locator : "page.locator(selector)"
    Page --> FrameLocator : "frameLocatorFromFrame(page, root, selector)"
    FrameLocator --> LocatorDelegate : "locator(selector)"
    LocatorDelegate --> Locator : "resolve frame and delegate"
    Locator --> Frame : "element scoped to frame"
    Page --> Frame : "delegate frame operations"
```

Sources: [packages/extension/understudy/deepLocator.ts:1-199](), [packages/extension/understudy/frameLocator.ts:1-185](), [packages/extension/understudy/locator.ts:1-181]()

---

## Selector Parsing and Deep Traversal (`deepLocator`)

Stagehand v4 has a robust unified selector system that simplifies interacting with nested frames and shadow DOM.

### `deepLocator` and Iframe Traversal

- **Selector Hops (`>>`):** Selectors containing `>>` separate frame hops. For example, `"iframe#payment >> button.submit"` traverses into the iframe first, then selects the submit button inside it. The `resolveLocatorTarget` function identifies these hops, builds a `FrameLocator` chain for the intermediate frames, and finally resolves the selector within the target frame [packages/extension/understudy/deepLocator.ts:68-97]().
- **Deep XPath Support:** Selectors starting with `/` or prefixed with `xpath=` are parsed stepwise keeping `/` and `//` axes intact to navigate complex DOM trees crossing frame boundaries. The function `deepLocatorThroughIframes` recursively resolves the correct frame and selector from a deep XPath expression [packages/extension/understudy/deepLocator.ts:19-62]().
- **Lazy Resolution:** The `DeepLocatorDelegate` class acts as a lightweight proxy that resolves the actual `Locator` on each use, enabling chaining without explicit awaiting [packages/extension/understudy/deepLocator.ts:116-199]().

### `FrameLocator` for iframe Scoping

A `FrameLocator` represents a chain of iframe selectors that resolve to a single child `Frame`. It supports building chains with `frameLocator()` and resolves asynchronously via `resolveFrame()`, which looks up the underlying CDP session and waits for locator readiness [packages/extension/understudy/frameLocator.ts:21-102]().

### Example: Locator Resolution Flow

- Input Selector: `"iframe#outer >> iframe#inner >> button.submit"`
- `resolveLocatorTarget` splits into parts: `["iframe#outer", "iframe#inner", "button.submit"]`.
- Constructs nested `FrameLocator` chain for `"iframe#outer"` and `"iframe#inner"`.
- Calls `resolveFrame()` on the last `FrameLocator` to get the target frame.
- Returns a `Locator` scoped to `button.submit` inside the resolved inner frame.

Sources: [packages/extension/understudy/deepLocator.ts:1-199](), [packages/extension/understudy/frameLocator.ts:1-100]()

---

## The `Locator` Class Interaction Methods

The `Locator` class serves as a CDP-aware low-level helper for interacting with elements in a frame’s isolated execution world.

### Element Resolution

- Uses the `FrameSelectorResolver` to parse CSS, text, or XPath selectors and locate elements.
- Element resolution is lazy and occurs before each action to cope with dynamic pages.
- Returns `objectId` references to the element remote object, used in subsequent CDP calls [packages/extension/understudy/locator.ts:49-67](), [packages/extension/understudy/selectorResolver.ts:22-127]().

### Interaction Methods

- **`click(options?, progress?)`:** Dispatches mouse click events. Supports button type and click count [packages/extension/understudy/locator.ts:126-131]().
- **`hover(progress?)`:** Performs mouse hover over the element [packages/extension/understudy/locator.ts:132-134]().
- **`fill(value, progress?)`:** Sets the value of input elements, including triggering element focus and preparation [packages/extension/understudy/locator.ts:135-138]().
- **`type(text, options?, progress?)`:** Simulates typing text as a series of keypress events, accepts optional delay between keystrokes [packages/extension/understudy/locator.ts:139-141]().
- **`selectOption(values, progress?)`:** Selects one or more options in a `<select>` element [packages/extension/understudy/locator.ts:142-144]().
- **`scrollTo(percent, progress?)`:** Scrolls element’s scroll box [packages/extension/understudy/locator.ts:145-147]().
- **`setInputFiles(files, progress?)`:** Supports file upload inputs with full in-memory file payload injection; checks for element suitability beforehand [packages/extension/understudy/locator.ts:81-111]().
- **`sendClickEvent(options, progress?)`:** Dispatches controlled synthetic click events [packages/extension/understudy/locator.ts:187-197]().

### State Query Methods

- **`isVisible()`**: Returns if the element is visible in the viewport [packages/extension/understudy/locator.ts:1-181]().
- **`isChecked()`**: Returns boolean state for checkboxes or radios [packages/extension/understudy/locator.ts:1-181]().
- **`count()`**: Returns number of elements matching selector [packages/extension/understudy/selectorResolver.ts:90-102]().
- **`inputValue()`**: Returns the input's current value [packages/extension/understudy/locator.ts:1-181]().
- **`textContent()` / `innerHtml()` / `innerText()`**: Retrieve textual or HTML content snapshots [packages/extension/understudy/locator.ts:1-181]().
- **`backendNodeId()`**: Returns DOM backend node id for comparisons without an element handle [packages/extension/understudy/locator.ts:164-180]().
- **`centroid()`**: Returns x,y coordinates measurement for clicking or positioning [packages/extension/understudy/locator.ts:1-181]().

All public methods accept an optional `progress` parameter for deadline and cancellation propagation [packages/extension/understudy/progress.ts:13-164]().

Sources: [packages/extension/understudy/locator.ts:49-181](), [packages/extension/understudy/selectorResolver.ts:22-127](), [packages/extension/understudy/progress.ts:13-164]()

---

## Coordinate-Based and Keyboard Interaction

Stagehand supports direct interaction with the page via absolute coordinates and keyboard inputs.

- **Coordinate Operations:**
  - `frame.getNodeAtLocation(x, y)` resolves the DOM node at screen coordinates by calling `DOM.getNodeForLocation` and `DOM.describeNode`.
  - `frame.getLocationForSelector(selector)` computes bounding boxes for elements to return coordinates for click/hover operations.
  These support precise mouse event dispatching and gesture emulation [packages/extension/understudy/frame.ts:32-92]().

- **Keyboard Operations:**
  - `page.type(text, options)` and `page.keyPress(key)` send keyboard input events into the active frame.
  - These use CDP Input domain commands and runtime evaluation for key event dispatch.

Sources: [packages/extension/understudy/frame.ts:32-92]()

---

## Accessibility Tree and Snapshots (`snapshot()`)

Stagehand provides a hybrid accessibility tree snapshot capturing both structured semantic information and element mappings for AI processing.

### Snapshot Capture Pipeline

```mermaid
sequenceDiagram
    participant NaturalLanguage as "AI Intent Space"
    participant PageHandle as "Page (packages/extension/understudy/page.ts)"
    participant SnapshotCapture as "captureHybridSnapshot() (capture.ts)"
    participant DomTree as "getDomTreeWithFallback() (domTree.ts)"
    participant ExtensionRuntime as "Browser Extension Runtime (CDP)"

    NaturalLanguage->>PageHandle: "snapshot()"
    PageHandle->>SnapshotCapture: "captureHybridSnapshot(page, options)"
    SnapshotCapture->>DomTree: "Retrieve DOM tree with fallback"
    DomTree->>ExtensionRuntime: "DOM.getDocument via CDP"
    ExtensionRuntime-->>DomTree: "Raw Protocol.DOM.Node tree"
    DomTree-->>SnapshotCapture: "SessionDomIndex with xpathMap"
    SnapshotCapture-->>PageHandle: "HybridSnapshot (formattedTree, xpathMap)"
    PageHandle-->>NaturalLanguage: "Accessibility snapshot result"
```

Sources: [packages/extension/understudy/a11y/snapshot/capture.ts:59-137](), [packages/extension/understudy/a11y/snapshot/domTree.ts:47-148]()

- The snapshot includes overview and detailed accessibility data.
- The CDP DOM tree is fetched for multiple frames, processed with fallbacks to prevent stack overflow or encoder limits.
- The resulting hybrid snapshot includes a human-readable formatted tree with element numeric labels and an `xpathMap` for reliable element re-identification.

Sources: [packages/extension/understudy/a11y/snapshot/capture.ts:59-137](), [packages/extension/understudy/a11y/snapshot/domTree.ts:47-148]()

### Snapshot Output Structure

| Field          | Description                                                       |
| -------------- | ----------------------------------------------------------------- |
| `formattedTree`| String representation of the page, elements labeled with numbers. |
| `xpathMap`     | Map of numeric labels to unique XPaths for element resolution.    |

This provides a stable mapping of UI elements to specific selectors, enabling deterministic references in automations.

Sources: [packages/extension/understudy/a11y/snapshot/capture.ts:59-137](), [packages/extension/understudy/a11y/snapshot/domTree.ts:154-187]()

---

## Summary

- The **locator system** is built around `Locator`, `DeepLocatorDelegate`, and `FrameLocator` to enable shadow DOM and iframe piercing with complex selectors.
- **Selectors with hops (`>>`)** dynamically resolve nested frames and target elements.
- `Locator` provides comprehensive interaction methods covering mouse, keyboard, input, scroll, file uploads, and state queries in a CDP-driven context.
- The **progress system** coordinates timeouts and cancellation for all element interactions.
- **Coordinate-based operations** provide direct low-level control over mouse events.
- `snapshot()` exposes a hybrid accessibility snapshot composed of formatted text and an XPath map for reliable AI-driven element referencing.

Sources: [packages/extension/understudy/locator.ts:1-181](), [packages/extension/understudy/deepLocator.ts:1-199](), [packages/extension/understudy/frameLocator.ts:1-185](), [packages/extension/understudy/selectorResolver.ts:1-127](), [packages/extension/understudy/progress.ts:1-164](), [packages/extension/understudy/frame.ts:32-92](), [packages/extension/understudy/a11y/snapshot/capture.ts:59-137](), [packages/extension/understudy/a11y/snapshot/domTree.ts:47-148]()

---

## References to Key Files

- Locator core & actions: `packages/extension/understudy/locator.ts:1-181`
- DeepLocator & XPath resolution: `packages/extension/understudy/deepLocator.ts:1-199`
- FrameLocator & iframe chain resolution: `packages/extension/understudy/frameLocator.ts:1-185`
- Selector parsing and querying: `packages/extension/understudy/selectorResolver.ts:1-127`
- Progress deadline & cancellation: `packages/extension/understudy/progress.ts:1-164`
- Coordinate operations and frame APIs: `packages/extension/understudy/frame.ts:32-92`
- Accessibility snapshot capture: `packages/extension/understudy/a11y/snapshot/capture.ts:59-137`, `packages/extension/understudy/a11y/snapshot/domTree.ts:47-148`

Sources: [packages/extension/understudy/locator.ts:1-181](), [packages/extension/understudy/deepLocator.ts:1-199](), [packages/extension/understudy/frameLocator.ts:1-185](), [packages/extension/understudy/selectorResolver.ts:1-127](), [packages/extension/understudy/progress.ts:1-164](), [packages/extension/understudy/frame.ts:32-92](), [packages/extension/understudy/a11y/snapshot/capture.ts:59-137](), [packages/extension/understudy/a11y/snapshot/domTree.ts:47-148]()

---

# Page: WebMCP - Web Model Context Protocol

# WebMCP - Web Model Context Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/service-worker.ts](packages/extension/service-worker.ts)
- [packages/extension/tests/page-cdp-events.test.ts](packages/extension/tests/page-cdp-events.test.ts)
- [packages/extension/tests/page-webmcp-invocations.test.ts](packages/extension/tests/page-webmcp-invocations.test.ts)
- [packages/extension/tests/page-webmcp-tools.test.ts](packages/extension/tests/page-webmcp-tools.test.ts)
- [packages/protocol/json-rpc/build-json-rpc-schema.ts](packages/protocol/json-rpc/build-json-rpc-schema.ts)
- [packages/sdk-go/examples/webmcp.go](packages/sdk-go/examples/webmcp.go)
- [packages/sdk-python/examples/webmcp.py](packages/sdk-python/examples/webmcp.py)
- [packages/sdk-ts/examples/webmcp.ts](packages/sdk-ts/examples/webmcp.ts)
- [packages/sdk-ts/tests/integration/webmcpIframes.test.ts](packages/sdk-ts/tests/integration/webmcpIframes.test.ts)

</details>



## Purpose and Scope
This page documents the Web Model Context Protocol (WebMCP) integration in Stagehand. WebMCP enables web pages to expose typed, first-party tools directly to Stagehand. Instead of relying solely on DOM inference via commands like `act()`, agents can discover page-registered tools and invoke them using structured JSON input. This page details page-registered first-party tools, the APIs `listWebMCPTools()` and `invokeWebMCPTool()`, the involved data types, and required Chrome flags.

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:1-6]()`, `[packages/extension/tests/page-webmcp-invocations.test.ts:1-8]()`

---

## Protocol Overview and Browser Requirements

WebMCP acts as a discovery and invocation protocol bridging the Stagehand SDK to the browser’s DevTools. Tools registered on the current web page and its iframes are discoverable through the Stagehand `Page` object.

The protocol requires Chromium-based browsers version 149 or later with experimental features enabled. Stagehand automatically launches browsers with the appropriate flags:
- `--enable-features=WebMCPTesting,DevToolsWebMCPSupport`

If WebMCP support is missing, Stagehand detects this during feature negotiation and throws a `StagehandUnsupportedBrowserFeatureError` with instructions for enabling the necessary flags.

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:75-92]()`, `[packages/extension/tests/page-webmcp-invocations.test.ts:83-129]()`

---

## Data Flow and Discovery

The WebMCP workflow contains two phases: **Tool Discovery** and **Tool Invocation**.

- **Tool Discovery**: The SDK requests a fresh snapshot of all WebMCP tools registered on the page, including iframes, by calling `listWebMCPTools()` `[packages/extension/tests/page-webmcp-tools.test.ts:88-90]()`. This triggers the browser extension to send the `WebMCP.enable` CDP command `[packages/extension/tests/page-webmcp-tools.test.ts:75]()`, to which the browser responds by emitting `WebMCP.toolsAdded` and `WebMCP.toolsRemoved` events reflecting live changes `[packages/extension/tests/page-webmcp-tools.test.ts:78-80]()`.

- **Tool Invocation**: The SDK invokes a tool by name (optionally specifying the frame where the tool was registered) using `invokeWebMCPTool()` `[packages/extension/tests/page-webmcp-invocations.test.ts:91-94]()`. This sends a `WebMCP.invokeTool` command over CDP `[packages/extension/tests/page-webmcp-invocations.test.ts:86]()`. The SDK then awaits a `WebMCP.toolResponded` event for the invocation result `[packages/extension/tests/page-webmcp-invocations.test.ts:167-171]()`. Cancellation of in-flight invocations is supported via `WebMCP.cancelInvocation` `[packages/extension/tests/page-webmcp-invocations.test.ts:178-185]()`.

### WebMCP Tool Discovery and Invocation Flow

```mermaid
sequenceDiagram
    participant SDK as "StagehandSDK"
    participant EXT as "BrowserExtension"
    participant CDP as "ChromeDevToolsProtocol"
    participant PAGE as "WebPage & Iframes"

    SDK->>EXT: "listWebMCPTools(options)"
    EXT->>CDP: "WebMCP.enable"
    CDP-->>EXT: "WebMCP.toolsAdded / WebMCP.toolsRemoved events"
    EXT-->>SDK: "WebMCPToolDescriptor[] (fresh snapshot)"

    Note over SDK,PAGE: "Tool Invocation Phase"
    SDK->>EXT: "invokeWebMCPTool(frameId, toolName, input)"
    EXT->>CDP: "WebMCP.invokeTool"
    CDP-->>EXT: "invocationId"
    EXT-->>SDK: "WebMCPInvocation handle"

    SDK->>EXT: "waitForWebMCPInvocationResult(invocationId)"
    PAGE->>CDP: "Tool Execution completes"
    CDP-->>EXT: "WebMCP.toolResponded (with status, output or error)"
    EXT-->>SDK: "Tool result (Completed, Canceled, or Error)"
```

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:72-92]()`, `[packages/extension/tests/page-webmcp-invocations.test.ts:83-129]()`

---

## Key Primitives, Functions, and Types

### Discovery: `listWebMCPTools()`

- Returns a fresh snapshot of all tools currently registered on the page and nested iframes `[packages/extension/tests/page-webmcp-tools.test.ts:88-90]()`.
- Each call triggers a `WebMCP.enable` CDP command if not already active `[packages/extension/tests/page-webmcp-tools.test.ts:75-87]()`.
- Tracks tool additions/removals via `WebMCP.toolsAdded` and `WebMCP.toolsRemoved` events `[packages/extension/tests/page-webmcp-tools.test.ts:161-184]()`.
- Registration debug data such as `stackTrace` and `backendNodeId` is stripped from the returned objects for clarity `[packages/extension/tests/page-webmcp-tools.test.ts:113-146]()`.

**`WebMCPToolDescriptor` properties:**

| Property      | Type    | Description                                  |
|---------------|---------|----------------------------------------------|
| `name`        | string  | Unique tool identifier for invocation.       |
| `description` | string? | Optional human-readable description.         |
| `inputSchema` | object? | Optional JSON Schema specifying input format.|
| `annotations` | object? | Optional metadata: `readOnly`, `untrustedContent`, `autosubmit`.|
| `frameId`     | string  | The frame identifier where the tool was registered.|

### Invocation and Lifecycle Functions

- `invokeWebMCPTool(frameId, name, options)`: Invokes a named WebMCP tool on the specified frame with JSON-serializable input `[packages/extension/tests/page-webmcp-invocations.test.ts:91-94]()`. Returns immediately with an invocation handle `[packages/extension/tests/page-webmcp-invocations.test.ts:95-100]()`.

- `waitForWebMCPInvocationResult(invocationId)`: Await the terminal result of the tool invocation (final status and optional output) `[packages/extension/tests/page-webmcp-invocations.test.ts:166-176]()`.

- `cancelWebMCPInvocation(invocationId)`: Cancel an in-flight invocation by sending a cancellation command to the browser `[packages/extension/tests/page-webmcp-invocations.test.ts:178-185]()`.

### WebMCP Tool Invocation Result Status

```typescript
type WebMCPToolInvocationStatus = "Completed" | "Canceled" | "Error";
```

- **Completed**: The tool succeeded and may include an `output` object `[packages/sdk-ts/tests/integration/webmcpIframes.test.ts:30-38]()`.
- **Canceled**: The invocation was canceled successfully.
- **Error**: An error occurred; may include `errorText` or raw `exception` data.

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:72-147]()`, `[packages/extension/tests/page-webmcp-invocations.test.ts:83-185]()`

---

## Natural Language Space to Code Entity Space Mapping

This section provides two diagrams bridging high-level agent intents to the underlying Stagehand code entities and classes involved in WebMCP discovery and invocation.

### WebMCP Discovery: Natural Language Intent to Code Entities

```mermaid
classDiagram
    class AgentDiscoveryIntent {
        +"Discover_tools_on_page()"
        +"Track_tool_updates_in_iframes()"
    }

    class Page {
        +"listWebMCPTools(options)"
        +"onFrameAttached(frameId, parentId, session)"
        +"adoptOopifSession(session, frameId)"
    }

    class WebMCPToolDescriptor {
        +"string name"
        +"string description"
        +"object inputSchema"
        +"object annotations"
        +"string frameId"
    }

    AgentDiscoveryIntent --> Page : "calls listWebMCPTools()"
    Page --> WebMCPToolDescriptor : "resolves fresh snapshot via CDP"
```

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:72-126]()`, `[packages/extension/tests/page-webmcp-invocations.test.ts:83-185]()`

---

### WebMCP Invocation: Natural Language Intent to Code Entities

```mermaid
classDiagram
    class AgentInvocationIntent {
        +"Invoke_named_tool()"
        +"Cancel_running_tool_invocation()"
    }

    class Page {
        +"invokeWebMCPTool(frameId, toolName, options)"
        +"waitForWebMCPInvocationResult(invocationId)"
        +"cancelWebMCPInvocation(invocationId)"
    }

    class WebMCPTool {
        +"invoke(options)"
        +"string frameId"
        +"string name"
    }

    class WebMCPInvocation {
        +"string invocationId"
        +"Promise<WebMCPToolResponse> result(options)"
        +"cancel()"
    }

    AgentInvocationIntent --> WebMCPTool : "calls invoke()"
    WebMCPTool --> Page : "delegates invokeWebMCPTool()"
    Page --> WebMCPInvocation : "returns invocation handle"
```

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:72-126]()`, `[packages/extension/tests/page-webmcp-invocations.test.ts:83-185]()`, `[packages/sdk-ts/tests/integration/webmcpIframes.test.ts:24-40]()`

---

## Multi-Language Implementation

The WebMCP protocol is defined and enforced via shared JSON schema and protocol specifications ensuring consistent cross-language support:

- **TypeScript SDK**: Implements classes such as `WebMCPTool` and `WebMCPInvocation` wrapping protocol calls and providing high-level APIs including invocation and result handling. It supports discovery of tools even in out-of-process iframes (OOPIFs) `[packages/sdk-ts/tests/integration/webmcpIframes.test.ts:24-40]()`.

- **Python and Go SDKs**: Provide generated bindings using the same protocol specifications, enabling discovery and invocation of WebMCP tools across SDKs `[packages/sdk-go/examples/webmcp.go:47-113]()`, `[packages/sdk-python/examples/webmcp.py:30-45]()`, with parity ensured by shared schema-registry configuration and test coverage.

This system achieves cross-language parity and reliable operation with incremental updates reflected in event handling.

Sources: `[packages/sdk-ts/tests/integration/webmcpIframes.test.ts:24-40]()`, `[packages/sdk-go/examples/webmcp.go:47-113]()`, `[packages/sdk-python/examples/webmcp.py:30-45]()`

---

## Required Chrome Flags

WebMCP requires launching Chrome/Chromium with the following feature flags enabled:

```
--enable-features=WebMCPTesting,DevToolsWebMCPSupport
```

Stagehand automatically launches browsers with these flags enabled by default.

If missing, invoking WebMCP methods throws a `StagehandUnsupportedBrowserFeatureError` with guidance on enabling required flags.

Sources: `[packages/extension/tests/page-webmcp-tools.test.ts:75-87]()`

---

# Summary

WebMCP enhances Stagehand by exposing web page-registered, typed automation tools directly to the SDK through structured discovery and invocation. This approach complements Stagehand’s normal DOM inference methods by providing robust, first-party automation points. The protocol is seamlessly integrated with the Stagehand JSON-RPC layer over Chrome DevTools, fully supporting multi-frame and OOPIF scenarios. Standardized tooling interfaces and invocation lifecycle management provide granular control and feedback during automation workflows.

Sources:
- `[packages/extension/tests/page-webmcp-tools.test.ts:1-187]()`
- `[packages/extension/tests/page-webmcp-invocations.test.ts:1-191]()`
- `[packages/sdk-ts/tests/integration/webmcpIframes.test.ts:1-56]()`
- `[packages/sdk-go/examples/webmcp.go:1-114]()`
- `[packages/sdk-python/examples/webmcp.py:1-59]()`

---

# Page: Multi-Language SDKs

# Multi-Language SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/cdp_client.go](packages/sdk-go/cdp_client.go)
- [packages/sdk-go/cdp_client_test.go](packages/sdk-go/cdp_client_test.go)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/runtime_compatibility.go](packages/sdk-go/runtime_compatibility.go)
- [packages/sdk-go/runtime_compatibility_test.go](packages/sdk-go/runtime_compatibility_test.go)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/src/stagehand/__init__.py](packages/sdk-python/src/stagehand/__init__.py)
- [packages/sdk-python/src/stagehand/cdp_client.py](packages/sdk-python/src/stagehand/cdp_client.py)
- [packages/sdk-python/tests/test_cdp_client.py](packages/sdk-python/tests/test_cdp_client.py)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)
- [packages/sdk-ts/src/cdpClient.ts](packages/sdk-ts/src/cdpClient.ts)
- [packages/sdk-ts/src/index.ts](packages/sdk-ts/src/index.ts)
- [packages/sdk-ts/src/runtimeCompatibility.ts](packages/sdk-ts/src/runtimeCompatibility.ts)
- [packages/sdk-ts/tests/cdpClient.test.ts](packages/sdk-ts/tests/cdpClient.test.ts)
- [packages/sdk-ts/tests/cdpClientLifecycle.test.ts](packages/sdk-ts/tests/cdpClientLifecycle.test.ts)

</details>



## Purpose and Scope

Stagehand v4 is a protocol-first browser automation framework that provides native SDKs for **TypeScript**, **Python**, and **Go** [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5](). While each SDK adopts idiomatic patterns suited to its host language—such as `asyncio` concurrency patterns in Python or generics and structs in Go—they maintain rigorous functional parity by interacting with the browser extension runtime through a shared JSON-RPC protocol layer [CHANGELOG.md:18-20]().

This page provides a high-level overview of the multi-language SDK architecture and parity strategy. Detailed language-specific documentation and parity tooling are available in dedicated child pages:
- [TypeScript SDK](#5.1) — Reference implementation: exports, browser factories, `Stagehand.create()`, Zod schemas, `experimentalBatch()`, and `AISdkClient` [packages/sdk-ts/package.json:2-3]().
- [Python SDK](#5.2) — Asyncio API, Pydantic models, browser factories, installation, configuration, and examples [packages/sdk-python/pyproject.toml:2-3]().
- [Go SDK](#5.3) — Generic `Extract[T]()`, idiomatic Go patterns, browser factories, embedded extension assets, examples, and generation pipeline [packages/sdk-go/sdk_version.gen.go:3-5]().
- [SDK Parity and Protocol Generation](#5.4) — Protocol-driven parity, `generate:python`/`generate:go` commands, `ast-grep` parity rules (`sdk-parity`, `rpc-parity`, `example-parity`), `oxlint` rules, and schema-registry tests [CHANGELOG.md:18-20]().

Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Multi-Language Architecture & Code Mapping

Stagehand’s design cleanly separates AI-driven browser automation primitives (`act`, `extract`, `observe`, `experimentalBatch`) from the low-level browser driver and runtime. Each SDK acts as a thin wrapper that sends commands over the unified protocol layer to the extension runtime in the browser [CHANGELOG.md:18-20]().

### Natural Language Space to Code Entity Space: Core Actions

This diagram bridges natural language inputs and semantic intents with their corresponding code entities in each SDK, illustrating the symmetry of command APIs across TypeScript, Python, and Go.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Act["\"click the login button\""]
        NL_Extract["\"extract the product price\""]
    end

    subgraph "TypeScript_SDK"
        TS_SH["\"Stagehand.create()\""]
        TS_Act["\"stagehand.act()\""]
        TS_Ext["\"stagehand.extract()\""]
    end

    subgraph "Python_SDK"
        PY_SH["\"Stagehand.create()\""]
        PY_Act["\"stagehand.act()\""]
        PY_Ext["\"stagehand.extract()\""]
    end

    subgraph "Go_SDK"
        GO_SH["\"stagehand.Create()\""]
        GO_Act["\"client.Act()\""]
        GO_Ext["\"stagehand.Extract[T]()\""]
    end

    NL_Act --> TS_Act
    NL_Act --> PY_Act
    NL_Act --> GO_Act

    NL_Extract --> TS_Ext
    NL_Extract --> PY_Ext
    NL_Extract --> GO_Ext
```
Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

### Natural Language Space to Code Entity Space: Observation and Batch Operations

Here we show how natural language intents for element discovery and batch execution map to specific SDK methods that implement observation and batch routines.

```mermaid
graph TD
    subgraph "Natural_Language_Space_2"
        NL_Obs["\"discover actionable elements\""]
        NL_Batch["\"execute multiple steps in batch\""]
    end

    subgraph "TypeScript_SDK_2"
        TS_Obs["\"stagehand.observe()\""]
        TS_Batch["\"experimentalBatch()\""]
    end

    subgraph "Python_SDK_2"
        PY_Obs["\"stagehand.observe()\""]
        PY_Batch["\"stagehand.batch()\""]
    end

    subgraph "Go_SDK_2"
        GO_Obs["\"client.Observe()\""]
        GO_Batch["\"client.Batch()\""]
    end

    NL_Obs --> TS_Obs
    NL_Obs --> PY_Obs
    NL_Obs --> GO_Obs

    NL_Batch --> TS_Batch
    NL_Batch --> PY_Batch
    NL_Batch --> GO_Batch
```
Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Language-Specific Paradigms

While the Stagehand SDKs faithfully replicate the same browser automation features, they each leverage the conventions, concurrency models, and type systems native to their language ecosystem [packages/sdk-ts/package.json:45-50](), [packages/sdk-python/pyproject.toml:7-12]().

| Feature                | TypeScript SDK                     | Python SDK                        | Go SDK                                  |
|------------------------|----------------------------------|---------------------------------|----------------------------------------|
| **Concurrency Model**   | `async/await` (Promises)          | `async/await` (`asyncio`)        | `context.Context` with goroutines      |
| **Schema Validation**   | `Zod` schemas                    | `Pydantic` models               | `JSON struct tags` and Go generics     |
| **Entry Point Creation**| `Stagehand.create()`              | `Stagehand.create()`             | `stagehand.Create()`                    |
| **Version Tracking**    | `package.json`                   | `pyproject.toml`                 | `sdk_version.gen.go`                    |

These language-tailored idioms allow seamless integration into existing projects with idiomatic error handling, type safety, and asynchronous control flow.

Sources: [packages/sdk-ts/package.json:45-50](), [packages/sdk-python/pyproject.toml:7-12](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Protocol-Driven Parity

The multi-language parity is enforced by generating code from a single canonical protocol schema file (`stagehand.v4.json`). This JSON schema defines all commands, types, and protocols that the SDKs implement.

An automated build step (`just generate`) produces language-specific client code in each SDK package. Static analysis with `ast-grep` checks parity rules such as `sdk-parity`, `rpc-parity`, and `example-parity`. Additionally, custom linting rules in `rules/` (`oxlint`) and schema-registry tests verify alignment across implementations.

```mermaid
graph LR
    Schema["\"stagehand.v4.json\""]
    Generator["\"just generate\""]

    subgraph "SDK_Implementations"
        TS_Impl["\"packages/sdk-ts\""]
        PY_Impl["\"packages/sdk-python\""]
        GO_Impl["\"packages/sdk-go\""]
    end

    Schema --> Generator
    Generator --> TS_Impl
    Generator --> PY_Impl
    Generator --> GO_Impl

    TS_Impl <-->|"ast-grep parity check"| PY_Impl
    TS_Impl <-->|"ast-grep parity check"| GO_Impl
```
Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

This protocol-first approach guarantees that new features and protocol changes propagate automatically with consistent behavior and interfaces across all three major programming languages.

Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:6-10](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## Summary and Child Page Links

Stagehand v4’s multi-language SDKs provide a standardized automation experience with idiomatic bindings for TypeScript, Python, and Go. Their strict parity is maintained through protocol-driven code generation and rigorous static analysis tooling.

For detailed guidance on using each SDK and their unique features, consult the dedicated sections:
- [TypeScript SDK](#5.1) — Explore the primary SDK implementation (`@browserbasehq/stagehand`), including browser factories, `Stagehand.create()`, Zod validation, batch API, and AI client [packages/sdk-ts/package.json:2-3]().
- [Python SDK](#5.2) — Learn about the asynchronous `asyncio` API, Pydantic models, installation process, configuration, and use cases [packages/sdk-python/pyproject.toml:2-3]().
- [Go SDK](#5.3) — Discover Go idiomatic patterns using generics, embedded extension assets, browser factories, and example workflows [packages/sdk-go/sdk_version.gen.go:3-5]().
- [SDK Parity and Protocol Generation](#5.4) — Understand the code generation pipeline, parity enforcement tools, and schema registry tests that ensure uniform behavior [CHANGELOG.md:18-20]().

Sources: [CHANGELOG.md:18-20](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk-go/cdp_client.go](packages/sdk-go/cdp_client.go)
- [packages/sdk-go/cdp_client_test.go](packages/sdk-go/cdp_client_test.go)
- [packages/sdk-go/chrome_launcher.go](packages/sdk-go/chrome_launcher.go)
- [packages/sdk-go/chrome_launcher_test.go](packages/sdk-go/chrome_launcher_test.go)
- [packages/sdk-go/runtime_compatibility.go](packages/sdk-go/runtime_compatibility.go)
- [packages/sdk-go/runtime_compatibility_test.go](packages/sdk-go/runtime_compatibility_test.go)
- [packages/sdk-python/src/stagehand/__init__.py](packages/sdk-python/src/stagehand/__init__.py)
- [packages/sdk-python/src/stagehand/browser.py](packages/sdk-python/src/stagehand/browser.py)
- [packages/sdk-python/src/stagehand/cdp_client.py](packages/sdk-python/src/stagehand/cdp_client.py)
- [packages/sdk-python/src/stagehand/client_models.py](packages/sdk-python/src/stagehand/client_models.py)
- [packages/sdk-python/src/stagehand/client_types.py](packages/sdk-python/src/stagehand/client_types.py)
- [packages/sdk-python/tests/test_browser.py](packages/sdk-python/tests/test_browser.py)
- [packages/sdk-python/tests/test_cdp_client.py](packages/sdk-python/tests/test_cdp_client.py)
- [packages/sdk-ts/src/browser/factories.ts](packages/sdk-ts/src/browser/factories.ts)
- [packages/sdk-ts/src/browser/localBrowser.ts](packages/sdk-ts/src/browser/localBrowser.ts)
- [packages/sdk-ts/src/cdpClient.ts](packages/sdk-ts/src/cdpClient.ts)
- [packages/sdk-ts/src/clientSchemas.ts](packages/sdk-ts/src/clientSchemas.ts)
- [packages/sdk-ts/src/index.ts](packages/sdk-ts/src/index.ts)
- [packages/sdk-ts/src/runtimeCompatibility.ts](packages/sdk-ts/src/runtimeCompatibility.ts)
- [packages/sdk-ts/tests/browser/factories.test.ts](packages/sdk-ts/tests/browser/factories.test.ts)
- [packages/sdk-ts/tests/browser/localBrowser.test.ts](packages/sdk-ts/tests/browser/localBrowser.test.ts)
- [packages/sdk-ts/tests/cdpClient.test.ts](packages/sdk-ts/tests/cdpClient.test.ts)
- [packages/sdk-ts/tests/cdpClientLifecycle.test.ts](packages/sdk-ts/tests/cdpClientLifecycle.test.ts)
- [tests/fixtures/local-browser-default-flags.json](tests/fixtures/local-browser-default-flags.json)

</details>



The TypeScript SDK (`@browserbasehq/stagehand`) serves as the primary interface for developing AI-powered browser automation scripts in TypeScript [packages/sdk-ts/src/index.ts:1-147](). It leverages Stagehand's protocol-first, multi-language architecture to provide a type-safe, extensible automation platform. This page details the SDK's exports, browser factories, the `Stagehand.create()` factory method, its schema system, batch operations via `experimentalBatch()`, and client integrations.

---

## Core Exports and Initialization

`@browserbasehq/stagehand` exports a comprehensive set of types, classes, and factories for browser automation [packages/sdk-ts/src/index.ts:1-147](). The top-level module re-exports core automation classes, WebMCP tools, browser factories, Zod validation schemas, experimental batch utilities, and error classes.

### Key Exported Classes and Types

| Class / Type | Role | File Citation |
|--------------|------|---------------|
| `Stagehand` | Core client class representing an automation session | [packages/sdk-ts/src/index.ts:48]() |
| `Page` | Represents a browser page with automation methods | [packages/sdk-ts/src/index.ts:24-37]() |
| `Locator` | Declarative element query and interaction abstraction | [packages/sdk-ts/src/index.ts:14-20]() |
| `BrowserContext` | Represents browser context/session and security policies | [packages/sdk-ts/src/index.ts:2-7]() |
| `BrowserClipboard` | Clipboard interaction utility | [packages/sdk-ts/src/index.ts:9-12]() |
| `Response` | HTTP response metadata wrapper | [packages/sdk-ts/src/index.ts:39-43]() |
| `localBrowser` / `browserbase` | Factories for launching or connecting to local or remote browsers | [packages/sdk-ts/src/index.ts:65]() |
| `StagehandRuntimeIncompatibleError` | Error for protocol version mismatches between SDK and extension | [packages/sdk-ts/src/index.ts:49]() |

Sources: [packages/sdk-ts/src/index.ts:1-147]()

---

## Browser Factories and Session Management

The SDK cleanly separates browser provisioning via two factory namespaces:

- `localBrowser`: Provides `.launch()` and `.connect()` methods to spin up or attach to local Chromium instances with the Stagehand extension automatically injected [packages/sdk-ts/src/index.ts:65](), [packages/sdk-ts/src/browser/factories.ts:71-140]().
- `browserbase`: Provides `.launch()` and `.connect()` methods to manage cloud-hosted remote sessions on Browserbase [packages/sdk-ts/src/index.ts:65](), [packages/sdk-ts/src/browser/factories.ts:142-177]().

Both factories return a `StagehandBrowser` handle—a branded opaque token that prevents raw CDP WebSocket connections without explicit factory involvement [packages/sdk-ts/src/index.ts:75-81](), [packages/sdk-ts/src/browser/factories.ts:11-21]().

Sources: [packages/sdk-ts/src/index.ts:65-81](), [packages/sdk-ts/src/browser/factories.ts:59-177]()

---

## Stagehand.create() and Initialization

`Stagehand.create()` serves as the primary factory function to instantiate a fully configured Stagehand client. It accepts typed options validated against `StagehandCreateOptionsSchema`, establishes the browser connection, loads or negotiates the extension runtime via `CDPClient`, and returns a ready `Stagehand` instance [packages/sdk-ts/src/cdpClient.ts:35-46](), [packages/sdk-ts/src/clientSchemas.ts:131]().

Sources: [packages/sdk-ts/src/index.ts:48](), [packages/sdk-ts/src/cdpClient.ts:35-46](), [packages/sdk-ts/src/clientSchemas.ts:131]()

---

## Schema System and Type Safety

The SDK heavily utilizes Zod schemas to strictly validate runtime configurations, options, and JSON-RPC payloads crossing the protocol boundary [packages/sdk-ts/src/index.ts:116-147](). 

Notable exported schemas include:
- `StagehandClientCreateConfigSchema`: Validates `Stagehand.create()` configurations [packages/sdk-ts/src/index.ts:129]()
- `LocalBrowserLaunchOptionsSchema` / `LocalBrowserConnectOptionsSchema`: Local browser control parameters [packages/sdk-ts/src/index.ts:124-125]()
- `BrowserbaseLaunchOptionsSchema` / `BrowserbaseConnectOptionsSchema`: Remote cloud session options [packages/sdk-ts/src/index.ts:117-120]()
- `ClientLLMSchema`: Custom LLM client overrides [packages/sdk-ts/src/index.ts:123]()

Sources: [packages/sdk-ts/src/index.ts:116-147]()

---

## Advanced SDK Features

### experimentalBatch()

The `experimentalBatch()` API enables grouping multiple operations (such as extractions or checks) into a single atomic execution cycle to minimize roundtrips through the extension service worker [packages/sdk-ts/src/index.ts:56-64]().

- Accepts JavaScript callback source code (`ExperimentalBatchCallback`) representing queued operations [packages/sdk-ts/src/index.ts:59]()
- Marshals payloads through the JSON-RPC callback batch channel [packages/sdk-ts/src/cdpClient.ts:82-103]()
- Enforces strict timeout bounds via `StagehandBatchTimeoutError` [packages/sdk-ts/src/index.ts:58]()

### AISdkClient Integration

The SDK provides integration primitives (such as `AISdkClient` and client LLM wrappers) that expose Stagehand's automation capabilities directly to external AI agent frameworks and LLM systems [packages/sdk-ts/src/index.ts:123]().

Sources: [packages/sdk-ts/src/index.ts:56-64](), [packages/sdk-ts/src/cdpClient.ts:82-103]()

---

## Architecture and Data Flow

### Natural Language Space to Code Entity Space: Browser Provisioning

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL1["Launch Local Browser Session"]
        NL2["Connect to Browserbase Cloud Session"]
    end

    subgraph "CodeEntitySpace"
        BF1["localBrowser.launch()\n(packages/sdk-ts/src/browser/factories.ts)"]
        BF2["browserbase.launch()\n(packages/sdk-ts/src/browser/factories.ts)"]
        BH["StagehandBrowser Handle\n(StagehandBrowser)"]
        CDP["CDPClient.connect()\n(packages/sdk-ts/src/cdpClient.ts)"]
    end

    NL1 --> BF1
    NL2 --> BF2
    BF1 --> BH
    BF2 --> BH
    BH --> CDP
```
Sources: [packages/sdk-ts/src/browser/factories.ts:59-177](), [packages/sdk-ts/src/cdpClient.ts:35-46]()

### Natural Language Space to Code Entity Space: Execution & Runtime

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL3["Execute Semantic Action or Extraction"]
        NL4["Batch Multiple Operations"]
    end

    subgraph "CodeEntitySpace"
        SH["Stagehand Instance\n(Stagehand)"]
        EX["experimentalBatch()\n(packages/sdk-ts/src/batch.ts)"]
        RPC["JSON-RPC Dispatcher\n(CDPClient)"]
        SW["Extension Service Worker\n(__stagehandReceiveFromHost)"]
    end

    NL3 --> SH
    NL4 --> EX
    SH --> RPC
    EX --> RPC
    RPC --> SW
```
Sources: [packages/sdk-ts/src/index.ts:48-64](), [packages/sdk-ts/src/cdpClient.ts:82-110]()

### Interaction Lifecycle Data Flow

```mermaid
sequenceDiagram
    participant UserApp as "TypeScript App"
    participant StagehandSDK as "Stagehand Instance"
    participant CDPClient as "CDPClient"
    participant ExtensionSW as "Extension Service Worker"

    UserApp->>StagehandSDK: "Call act() or extract()"
    StagehandSDK->>CDPClient: "Dispatch JSON-RPC command"
    CDPClient->>ExtensionSW: "Evaluate via CDP over WebSocket"
    ExtensionSW-->>CDPClient: "Return JSON-RPC result"
    CDPClient-->>StagehandSDK: "Resolve typed response"
    StagehandSDK-->>UserApp: "Return final result"
```
Sources: [packages/sdk-ts/src/cdpClient.ts:35-110]()

---

## Summary Table of Key Functions and Classes

| Symbol | Description | File Citation |
|--------|-------------|---------------|
| `Stagehand` | Core client instance managing automation state | [packages/sdk-ts/src/index.ts:48]() |
| `localBrowser` | Factory for local Chromium sessions | [packages/sdk-ts/src/index.ts:65]() |
| `browserbase` | Factory for remote Browserbase cloud sessions | [packages/sdk-ts/src/index.ts:65]() |
| `CDPClient` | Manages the WebSocket connection and protocol messaging | [packages/sdk-ts/src/cdpClient.ts:35-46]() |
| `StagehandRuntimeIncompatibleError` | Protocol version incompatibility exception | [packages/sdk-ts/src/cdpClient.ts:121-155]() |
| `experimentalBatch()` | Atomic operation batching utility | [packages/sdk-ts/src/index.ts:56-64]() |

Sources: [packages/sdk-ts/src/index.ts:48-81](), [packages/sdk-ts/src/cdpClient.ts:35-155]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [justfile](justfile)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/protocol/tests/protocol/object-model-protocol.test.ts](packages/protocol/tests/protocol/object-model-protocol.test.ts)
- [packages/protocol/tests/protocol/wire-casing.test.ts](packages/protocol/tests/protocol/wire-casing.test.ts)
- [packages/sdk-go/stagehand.go](packages/sdk-go/stagehand.go)
- [packages/sdk-python/scripts/generate.py](packages/sdk-python/scripts/generate.py)
- [packages/sdk-python/scripts/smoke.py](packages/sdk-python/scripts/smoke.py)
- [packages/sdk-python/src/stagehand/_validation.py](packages/sdk-python/src/stagehand/_validation.py)
- [packages/sdk-python/tests/test_generate.py](packages/sdk-python/tests/test_generate.py)
- [packages/sdk-python/tests/test_page.py](packages/sdk-python/tests/test_page.py)
- [packages/sdk-python/tests/test_stagehand.py](packages/sdk-python/tests/test_stagehand.py)

</details>



## Purpose and Scope

The **Stagehand Python SDK** (`stagehand`) provides an asynchronous (`asyncio`) Python interface to the Stagehand v4 browser automation system. It delivers idiomatic Python constructs, including `async/await` coroutines, Pydantic models for type-safe data validation and extraction, and explicit browser control handles. The Python SDK maintains architectural and API parity with the TypeScript and Go SDKs through a shared JSON-RPC protocol and schema-driven code generation.

Key capabilities include:
- Asynchronous browser control via the `Stagehand` class `[packages/sdk-python/src/stagehand/stagehand.py:95-183]()`.
- Browser handle representation through `StagehandBrowser` `[packages/sdk-python/src/stagehand/browser.py:46-75]()`.
- Protocol-driven data validation and wire model serialization using Pydantic `[packages/sdk-python/src/stagehand/_validation.py:19-30]()`.
- Core automation primitives (`act()`, `extract()`, and `observe()`) mapped to Python native types and coroutines.
- Integration with Browserbase cloud sessions and local Chrome/Chromium browser instances.

Sources: `[packages/sdk-python/src/stagehand/stagehand.py:1-67]()`, `[packages/sdk-python/src/stagehand/_validation.py:1-44]()`

---

## Installation and Configuration

### Requirements

- **Python 3.11 or newer** `[packages/sdk-python/scripts/generate.py:73]()`.
- Package management via `uv` or standard pip `[justfile:7]()`.

### Installation

```bash
uv pip install stagehand
```

### Environment Variables

Configure the required credentials for Browserbase and LLM execution:

```bash
export BROWSERBASE_API_KEY="your-browserbase-api-key"
export OPENAI_API_KEY="sk-..."
```

Sources: `[justfile:5-10]()`

---

## Core Architecture and Data Flow

The Python SDK acts as an asynchronous client communicating with the in-browser `StagehandExtension` runtime via JSON-RPC over the Chrome DevTools Protocol (CDP).

### Diagram: Python SDK Request Lifecycle

```mermaid
graph TD
    subgraph "Python_Application"
        UserCode["UserScript"]
        SH_create["Stagehand.create()"]
    end

    subgraph "SDK_Internal [packages/sdk-python/src/stagehand/]"
        SHClass["Stagehand"]
        RPC["RPCClient"]
        CDP["CDPClient"]
    end

    subgraph "Browser_Runtime"
        Ext["StagehandExtension"]
        Page["WebPage"]
    end

    UserCode --> SH_create
    SH_create --> SHClass
    SHClass --> RPC
    RPC --> CDP
    CDP -- "JSON-RPC over CDP" --> Ext
    Ext -- "DOM Interaction & AI Agents" --> Page
```

Sources: `[packages/sdk-python/src/stagehand/stagehand.py:95-183]()`

---

## Browser Factories and Session Management

To instantiate a `Stagehand` instance, you must supply a `StagehandBrowser` handle acquired via factory functions `[packages/sdk-python/src/stagehand/stagehand.py:116-134]()`.

### Browserbase Remote Sessions

Connects to managed remote Chrome instances on Browserbase, automatically uploading the extension and configuring session metadata `[packages/sdk-go/browserbase_session.go:51-166]()`.

```python
from stagehand import Stagehand, browserbase

async def main():
    browser = await browserbase.launch(region="us-west-2", keep_alive=False)
    stagehand = await Stagehand.create(browser=browser)
```

### Local Browser Launch

Launches local Chrome or Chromium instances with specialized flags for extension loading and stability `[packages/sdk-python/scripts/smoke.py:118-123]()`.

```python
from stagehand import Stagehand, local_browser

async def main():
    browser = await local_browser.launch(headless=True)
    stagehand = await Stagehand.create(browser=browser)
```

### Diagram: Local Browser Launch Lifecycle

```mermaid
graph TD
    UserCall["local_browser.launch(options)"] --> ValidateOptions["validateLocalBrowserOptions()"]
    ValidateOptions --> FindChromePath["findChromePath()"]
    FindChromePath --> ResolvePort["resolveChromePort()"]
    ResolvePort --> ResolveProfile["resolveChromeProfile()"]
    ResolveProfile --> BuildArgs["buildChromeArgs()"]
    BuildArgs --> SpawnChrome["spawnChrome()"]
    SpawnChrome --> MonitorProcess["monitorChromeProcess()"]
    MonitorProcess --> WaitForChrome["waitForChrome()"]
    WaitForChrome --> ReturnCDPUrl["Return { cdpUrl, close }"]

    subgraph "Chrome_Flags_Generation"
        BuildArgs --> DefaultFlags["_DEFAULT_CHROME_FLAGS"]
        BuildArgs --> OptionsFlags["LocalBrowserLaunchOptions.args"]
        BuildArgs --> IgnoreFlags["LocalBrowserLaunchOptions.ignoreDefaultArgs"]
    end
```

Sources: `[packages/sdk-python/src/stagehand/stagehand.py:116-183]()`, `[packages/sdk-python/scripts/smoke.py:117-124]()`

---

## Core Operations (`act`, `extract`, `observe`)

The active page exposes asynchronous semantic primitives `[packages/sdk-python/tests/test_page.py:64-101]()`:

- **`act()`**: Executes a natural language instruction or structured `Action` object `[packages/sdk-python/src/stagehand/stagehand.py:19-21]()`.
- **`extract()`**: Extracts structured data using Pydantic models `[packages/sdk-python/src/stagehand/stagehand.py:27-28]()`.
- **`observe()`**: Discovers actionable elements in the DOM `[packages/sdk-python/src/stagehand/stagehand.py:31-32]()`.

### Diagram: Semantic Action Execution (`act`)

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL["Click the 'Sign Up' button"]
    end

    subgraph "Code_Entity_Space [packages/sdk-python/src/stagehand/]"
        ActCall["Page.act(instruction)"]
        Params["StagehandActParams"]
        RPC["RPCClient"]
        Wire["StagehandActResult"]
    end

    NL --> ActCall
    ActCall --> Params
    Params --> RPC
    RPC -- "JSON-RPC call.act" --> Wire
```

Sources: `[packages/sdk-python/src/stagehand/stagehand.py:19-41]()`, `[packages/sdk-python/tests/test_page.py:64-101]()`

---

## Pydantic Integration and Schema Propagation

Pydantic models define and validate payloads crossing the wire. `WireModel` ensures that protocol defaults survive `model_dump(exclude_unset=True)` `[packages/sdk-python/src/stagehand/_validation.py:19-30]()`.

### Diagram: Pydantic Schema Propagation

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL["Extract product pricing info"]
    end

    subgraph "Code_Entity_Space [packages/sdk-python/src/stagehand/]"
        Model["BaseModel"]
        ExtractCall["Page.extract(schema=Model)"]
        JSONSchema["model_json_schema()"]
        RPCParams["StagehandExtractParams"]
        WireResult["_ExtractWireResult"]
        ValidatedObj["BaseModel.model_validate()"]
    end

    NL --> ExtractCall
    Model --> ExtractCall
    ExtractCall --> JSONSchema
    JSONSchema --> RPCParams
    RPCParams -- "JSON-RPC" --> WireResult
    WireResult --> ValidatedObj
```

Sources: `[packages/sdk-python/src/stagehand/_validation.py:19-30]`, `[packages/sdk-python/tests/test_page.py:56-101]()`

---

## SDK Identity and Metadata

The Python SDK transmits client and session identification metadata for telemetry and tracing `[packages/sdk-python/src/stagehand/_sdk_identity.py]()`.

- **SDK Name:** `stagehand-sdk-python`
- **Language:** `python`

Sources: `[packages/sdk-python/src/stagehand/_sdk_identity.py:1-24]`, `[packages/sdk-go/browserbase_session.go:74-76]()`

---

## Example Workflow

```python
import asyncio
from pydantic import BaseModel
from stagehand import Stagehand, browserbase

class Article(BaseModel):
    title: str
    points: int

async def main():
    browser = await browserbase.launch()
    stagehand = await Stagehand.create(
        browser=browser,
        model="gpt-4o",
        cache=True
    )

    try:
        await stagehand.page.goto("https://news.ycombinator.com")
        
        await stagehand.page.act("Click the top stories link")

        articles = await stagehand.page.extract(
            instruction="Extract top 5 articles",
            schema=Article
        )
        print(articles)
    finally:
        await stagehand.close()

if __name__ == "__main__":
    asyncio.run(main())
```

Sources: `[packages/sdk-python/src/stagehand/stagehand.py:116-183]()`, `[packages/sdk-python/scripts/smoke.py:117-152]()`

---

# Page: Go SDK

# Go SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/configuration/browser.mdx](packages/docs/v4/configuration/browser.mdx)
- [packages/extension/controllers/pageController.ts](packages/extension/controllers/pageController.ts)
- [packages/extension/understudy/frame.ts](packages/extension/understudy/frame.ts)
- [packages/extension/understudy/page.ts](packages/extension/understudy/page.ts)
- [packages/extension/understudy/pdf.test.ts](packages/extension/understudy/pdf.test.ts)
- [packages/extension/understudy/screenshotUtils.test.ts](packages/extension/understudy/screenshotUtils.test.ts)
- [packages/extension/understudy/screenshotUtils.ts](packages/extension/understudy/screenshotUtils.ts)
- [packages/protocol/json-rpc/wire-casing.ts](packages/protocol/json-rpc/wire-casing.ts)
- [packages/sdk-go/browser_factories.go](packages/sdk-go/browser_factories.go)
- [packages/sdk-go/browser_test.go](packages/sdk-go/browser_test.go)
- [packages/sdk-go/browserbase_client.go](packages/sdk-go/browserbase_client.go)
- [packages/sdk-go/browserbase_client_options_test.go](packages/sdk-go/browserbase_client_options_test.go)
- [packages/sdk-go/internal/extensionassets/stagehand-extension.zip](packages/sdk-go/internal/extensionassets/stagehand-extension.zip)
- [rules/ast-grep/sdk-client-schema-parity.test.ts](rules/ast-grep/sdk-client-schema-parity.test.ts)
- [scripts/test-integration.ts](scripts/test-integration.ts)

</details>



The Go SDK encapsulates Stagehand's browser automation capabilities in a native, idiomatic Go library. Its purpose is to provide a strongly typed, generic-friendly API (`Extract[T]()`) that leverages Go's type system and generics to enable seamless, safe, and straightforward integration with AI-driven browser automation workflows.

This page documents the architecture, key data flows, embedded extension mechanisms, idiomatic usage patterns including generic extraction, browser factory abstractions, example usage scenarios, and the generation pipeline that ensures multi-language API parity.

---

## SDK Initialization and Architecture

The Go SDK is built around a protocol-first architecture, with function calls and data types derived from shared client schema definitions (`[rules/ast-grep/sdk-client-schema-parity.test.ts:30-98]()`). This protocol governs communication between the Go SDK client and the in-browser runtime extension.

The Go SDK communicates with the browser extension runtime via JSON-RPC, serializing options and results using Go structs generated from client schemas and configuration bindings (`[packages/sdk-go/browser_factories.go:1-75]()`).

### Natural Language Concepts to Code Entities

To bridge the conceptual model of Stagehand (natural language-driven browser interaction) to Go code entities and protocol artifacts, the following diagram illustrates major mappings:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Act["ExecuteSemanticAction"]
        NL_Extract["ExtractStructuredData"]
        NL_Init["InitializeBrowserSession"]
    end

    subgraph "Code Entity Space"
        ActOpt["LocalBrowserLaunchOptionsStruct"]
        ExtractGen["BrowserbaseLaunchOptionsStruct"]
        ModelCfg["BrowserbaseClientOptionsStruct"]
        ProtocolJSON["ClientSchemasContract"]
        RuntimeExt["MaterializeStagehandExtension"]
    end

    NL_Act -->|Configured with| ActOpt
    NL_Extract -->|Invokes| ExtractGen
    NL_Init -->|Uses Config| ModelCfg
    ActOpt -->|Marshals to| ProtocolJSON
    ExtractGen -->|Validates and Unmarshals from| ProtocolJSON
    RuntimeExt -->|Extends| NL_Init
```

**Sources:** [rules/ast-grep/sdk-client-schema-parity.test.ts:30-98](), [packages/sdk-go/browser_factories.go:16-75]()

---

## Browser Factories and Session Management

The Go SDK provides idiomatic factories that create and manage browser sessions (`[packages/sdk-go/browser_factories.go:132-185]()`), which encompass connection handling, lifecycle control, and configuration via strongly typed structs.

### Key Configuration Structures

| Go Type | Description | Source |
| :--- | :--- | :--- |
| `LocalBrowserLaunchOptions` | Configures a Chromium process launched by the SDK (`Args`, `ExecutablePath`, `Port`, `Headless`, `KeepAlive`, etc.). | [packages/sdk-go/browser_factories.go:16-37]() |
| `LocalBrowserConnectOptions` | Configures a connection to an existing local browser via `CDPURL`. | [packages/sdk-go/browser_factories.go:39-44]() |
| `BrowserbaseClientOptions` | Configures the HTTP client for Browserbase session and extension requests (`Timeout`, `MaxRetries`, `DefaultHeaders`, `HTTPClient`). | [packages/sdk-go/browser_factories.go:46-61]() |
| `BrowserbaseLaunchOptions` | Configures a newly launched Browserbase session (`APIKey`, `BaseURL`, `ClientOptions`, `BrowserSettings`, `Region`, `KeepAlive`). | [packages/sdk-go/browser_factories.go:63-75]() |

These structs facilitate tight integration with the underlying Stagehand protocol, ensuring correct marshaling and configuration of sessions with the Browserbase service or local browsers (`[packages/docs/v4/configuration/browser.mdx:36-50]()`).

**Sources:** [packages/sdk-go/browser_factories.go:16-86](), [packages/docs/v4/configuration/browser.mdx:36-50]()

---

## Embedded Extension Architecture

A distinctive feature of the Go SDK is the embedded browser extension bundle, packaged as a ZIP archive containing extension HTML, scripts, and assets (`[packages/sdk-go/internal/extensionassets/stagehand-extension.zip:1-2]()`, `[packages/sdk-go/browser_factories.go:12-13]()`). This ZIP archive is embedded within the Go module using Go's `embed` directive, removing the need for separate extension deployment steps.

### Extension Embedding Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Load["BrowserExtensionLoading"]
        NL_Sync["ProtocolArtifactSynchronization"]
    end

    subgraph "Code Entity Space"
        ZipAsset["StagehandExtensionZipAsset"]
        EmbedDirective["GoEmbedDirective"]
        RuntimeLoad["MaterializeStagehandExtensionFunc"]
    end

    NL_Sync -->|Packages Protocol Assets| ZipAsset
    ZipAsset -->|Embedded via| EmbedDirective
    EmbedDirective -->|Injected at Runtime| RuntimeLoad
    RuntimeLoad -->|Provisions Runtime| NL_Load
```

**Sources:** [packages/sdk-go/internal/extensionassets/stagehand-extension.zip:1-2](), [packages/sdk-go/browser_factories.go:12-13](), [packages/sdk-go/browser_factories.go:151-154]()

---

## Idiomatic Go Patterns and Generic Extraction

The Go SDK emphasizes idiomatic Go conventions and modern language features to provide a robust developer experience.

- **Generic Extraction (`Extract[T]()`):** Extraction operations return strongly typed data via generic method patterns, allowing users to pass their own Go structs corresponding to target JSON schemas (`[packages/docs/v3/sdk/go.mdx:133-157]()`).
- **Context Propagation:** Every public API includes `context.Context` as the initial argument to allow cancellation and deadlines (`[packages/sdk-go/browser_factories.go:4-135]()`).
- **Error Handling:** Standard Go error returns are used, with specialized errors wrapping non-successful responses (`[packages/sdk-go/browserbase_client.go:1-40]()`).

**Sources:** [packages/sdk-go/browser_factories.go:4-135](), [packages/sdk-go/browserbase_client.go:1-40](), [packages/docs/v3/sdk/go.mdx:133-157]()

---

## Examples and Usage Patterns

### Simplified Go Example

```go
// Example usage pattern reflecting Browserbase launch and session operations
apiKey := os.Getenv("BROWSERBASE_API_KEY")
browser, err := stagehand.LaunchBrowserbase(ctx, stagehand.BrowserbaseLaunchOptions{
    APIKey: apiKey,
})
```

Clients can execute workflows combining browser factories, navigation, observation, action execution, and structured data extraction (`[packages/docs/v3/sdk/go.mdx:46-197]()`).

**Sources:** [packages/docs/v4/configuration/browser.mdx:36-50](), [packages/docs/v3/sdk/go.mdx:46-197]()

---

## Generation Pipeline and SDK Parity

The Go SDK codebase follows a code generation workflow to maintain parity with the shared Stagehand protocol:
- **Single Source of Truth:** Schema definitions centrally govern all RPC methods, parameters, and data structures (`[rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()`).
- **Cross-Language Parity:** Automated test suites validate that schema fields remain synchronized across TypeScript, Python, and Go implementations (`[rules/ast-grep/sdk-client-schema-parity.test.ts:100-168]()`).

**Sources:** [rules/ast-grep/sdk-client-schema-parity.test.ts:100-168]()

---

# Page: SDK Parity and Protocol Generation

# SDK Parity and Protocol Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/webmcp.mdx](packages/docs/v4/basics/webmcp.mdx)
- [packages/docs/v4/configuration/browser.mdx](packages/docs/v4/configuration/browser.mdx)
- [packages/docs/v4/reference/clipboard.mdx](packages/docs/v4/reference/clipboard.mdx)
- [packages/docs/v4/reference/context.mdx](packages/docs/v4/reference/context.mdx)
- [packages/docs/v4/reference/locator.mdx](packages/docs/v4/reference/locator.mdx)
- [packages/docs/v4/reference/response.mdx](packages/docs/v4/reference/response.mdx)
- [packages/docs/v4/reference/stagehand.mdx](packages/docs/v4/reference/stagehand.mdx)
- [packages/extension/runtime.ts](packages/extension/runtime.ts)
- [packages/extension/tests/stagehand-clients.test.ts](packages/extension/tests/stagehand-clients.test.ts)
- [packages/protocol/tests/protocol/page-command-schemas.test.ts](packages/protocol/tests/protocol/page-command-schemas.test.ts)
- [packages/protocol/tests/protocol/schema-registry.test-d.ts](packages/protocol/tests/protocol/schema-registry.test-d.ts)
- [packages/sdk-go/browser_factories.go](packages/sdk-go/browser_factories.go)
- [packages/sdk-go/browser_test.go](packages/sdk-go/browser_test.go)
- [packages/sdk-go/browserbase_client.go](packages/sdk-go/browserbase_client.go)
- [packages/sdk-go/browserbase_client_options_test.go](packages/sdk-go/browserbase_client_options_test.go)
- [packages/sdk-go/models.gen.go](packages/sdk-go/models.gen.go)
- [packages/sdk-go/page_test.go](packages/sdk-go/page_test.go)
- [packages/sdk-python/src/stagehand/_generated/input_types.py](packages/sdk-python/src/stagehand/_generated/input_types.py)
- [packages/sdk-ts/src/locator.ts](packages/sdk-ts/src/locator.ts)
- [packages/sdk-ts/tests/objectWrapper.test.ts](packages/sdk-ts/tests/objectWrapper.test.ts)
- [rules/ast-grep/sdk-client-schema-parity.test.ts](rules/ast-grep/sdk-client-schema-parity.test.ts)
- [rules/ast-grep/sdk-field-pipeline.test.ts](rules/ast-grep/sdk-field-pipeline.test.ts)
- [rules/ast-grep/sdk-parity.test.ts](rules/ast-grep/sdk-parity.test.ts)
- [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts](rules/oxlint/no-loose-json-schema-in-protocol-operations.ts)

</details>



## Purpose and Scope

Stagehand v4 employs a protocol-first, multi-language monorepo architecture to guarantee exact functional parity across its TypeScript, Python, and Go SDKs. This parity is anchored in a shared JSON-RPC schema definition (`stagehand.v4.json`), enforced by automated code generation tasks (`generate:python` and `generate:go`), static structural validation via `ast-grep` parity rules (`sdk-parity`, `sdk-field-pipeline`, `sdk-client-schema-parity`), runtime schema registry tests, and custom linting rules (`oxlint`) to preserve schema integrity. This page provides a detailed technical overview of these mechanisms.

Sources: [packages/protocol/schema-registry.ts:1-176](), [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts:36-74](), [rules/ast-grep/sdk-parity.test.ts:1-192](), [rules/ast-grep/sdk-field-pipeline.test.ts:1-181](), [rules/ast-grep/sdk-client-schema-parity.test.ts:1-151]()

---

## Protocol-First Architecture and Schema Registry

Central to Stagehand's cross-language parity is the canonical protocol definition located in the `stagehand.v4.json` schema, which defines all RPC methods, notifications, parameter schemas, and result schemas. This single source of truth powers both runtime validation and SDK generation.

### Schema Registry Implementation

The schema registry, implemented in `packages/protocol/schema-registry.ts`, exports:

- `StagehandMethods`: a mapping of all RPC method names to typed schemas for their parameters and results.
- `StagehandNotifications`: a similar mapping for JSON-RPC notifications.

These definitions bind the extension runtime with all SDK implementations, ensuring type-safe communication across language boundaries. The registry enforces constraints such as parameter and result shapes, utilizing Zod schemas for TypeScript, Pydantic models for Python, and struct tags for Go.

Title: "ProtocolGenerationAndParityArchitecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CanonicalProtocolSchema["CanonicalProtocolSchema"]
        ProtocolRegistry["ProtocolRegistry"]
        CodeGenTrigger["CodeGenTrigger"]
        LintValidation["LintValidation"]
    end

    subgraph "CodeEntitySpace"
        GeneratePython["generate:python"]
        GenerateGo["generate:go"]
        AstGrepTests["AstGrepTests"]
        OxlintRules["OxlintRules"]
        SchemaRegistry["schema-registry.ts"]
    end

    CanonicalProtocolSchema --> ProtocolRegistry
    ProtocolRegistry -.-> GeneratePython
    ProtocolRegistry -.-> GenerateGo
    GeneratePython --> AstGrepTests
    GenerateGo --> AstGrepTests
    AstGrepTests --> OxlintRules
    OxlintRules --> SchemaRegistry
```

Sources: [packages/protocol/schema-registry.ts:126-176](), [rules/ast-grep/sdk-parity.test.ts:9-35](), [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts:36-74]()

---

## Cross-Language Code Generation Pipelines

The parity is heavily supported by automated code generation pipelines for Python and Go that transform the JSON protocol schema into language-specific SDK models, ensuring consistent runtime and compile-time typing.

### Python Generation (`generate:python`)

Located in `packages/sdk-python/scripts/generate.py`, this script:

- Uses `datamodel-code-generator` to convert the `stagehand.v4.json` schema into Pydantic V2 models for all messages, parameter types, and results [packages/sdk-python/scripts/generate.py:36-88]().
- Generates TypedDicts separately to improve type checking and IDE support.
- Uses a custom base class `WireModel` that extends Pydantic's `BaseModel` to guarantee protocol-conformance and handle deserialization explicitly [packages/sdk-python/src/stagehand/_validation.py:19-30]().
- Implements cross-field validations (e.g., disallowing incompatible page screenshot options) and URL normalization [packages/sdk-python/src/stagehand/_validation.py:11-57]().
- Injects default factories for nested models to preserve protocol defaults when using `model_dump(exclude_unset=True)` in wire communication [packages/sdk-python/scripts/generate.py:104-161]().
- The full Python generation is invoked via the `just generate` recipe which runs this generation script [justfile:11-16]().

An example detail is the internal extraction response `_ExtractWireResult` which preserves arbitrary JSON data untouched for downstream processing [rules/ast-grep/sdk-parity.test.ts:38-41](). This pattern ensures flexible and safe data passing.

### Go Generation (`generate:go`)

The Go SDK uses Go's native code generation facilities:

- The `just generate` recipe triggers the Go generator via `go -C packages/sdk-go generate ./...` [justfile:16]().
- Go SDK models utilize struct tags for JSON schema binding, and generation handles the mapping of protocol-defined fields to idiomatic Go types.
- Additional static validation with `ast-grep` inspects that Go struct fields and generated code align with TypeScript Zod schemas and Python Pydantic models to guarantee equivalent surface APIs [rules/ast-grep/sdk-client-schema-parity.test.ts:30-98]().

This pipeline tightly couples protocol evolution with SDK API surface evolution in three languages via codegen and rigorous testing.

Sources: [justfile:11-16](), [packages/sdk-python/scripts/generate.py:36-88](), [packages/sdk-python/scripts/generate.py:104-161](), [packages/sdk-python/src/stagehand/_validation.py:19-30](), [rules/ast-grep/sdk-parity.test.ts:38-41](), [rules/ast-grep/sdk-client-schema-parity.test.ts:30-98]()

---

## ast-grep Parity Rules (`rules/ast-grep/`)

Static analysis rules leverage `ast-grep` to ensure structural parity of:

- SDK classes/interfaces
- RPC method bindings and usage
- Schema field construction and consumption
- Client configuration shape consistency

These are executed as part of CI to prevent accidental drift.

### SDK Parity Suite (`sdk-parity.test.ts`)

This test file verifies that core SDK classes (`Stagehand`, `BrowserContext`, `BrowserClipboard`, `Page`, `Locator`) exist and have matching method sets across TypeScript, Python, and Go [rules/ast-grep/sdk-parity.test.ts:9-27]().

Key checks include:

- Initialization calls across SDKs populate `protocolVersion` and `clientInfo` fields consistently [rules/ast-grep/sdk-parity.test.ts:104-156]().
- Every RPC operation defined in the protocol is called in each SDK [rules/ast-grep/sdk-parity.test.ts:158-192]().
- Ensures operations are correctly routed singularly (e.g., no operation handled by both extension and SDK layers).

### Field Pipeline Parity (`sdk-field-pipeline.test.ts`)

This verifies that all declared protocol request and response fields:

- Are explicitly constructed or consumed in SDK routines.
- Nested fields in complex protocol objects are also handled or forwarded explicitly.
- Protects against fields being silently discarded in adapters or wrappers [rules/ast-grep/sdk-field-pipeline.test.ts:56-111]().

Additionally, it validates that every RPC-backed public TypeScript object maps to a corresponding documentation reference page [rules/ast-grep/sdk-field-pipeline.test.ts:151-174]().

### Client Schema Parity (`sdk-client-schema-parity.test.ts`)

This rule verifies that client configuration schemas are identical across TypeScript, Python, and Go. For example:

- `LocalBrowserLaunchOptions`, `BrowserbaseConnectOptions`, and `StagehandClientActOptions` expose the same fields.
- Python's public input TypedDicts and runtime Pydantic models mirror each other for consistency and type safety [rules/ast-grep/sdk-client-schema-parity.test.ts:30-151]().

Together, these tests form a gate against multi-language API divergence.

Sources: [rules/ast-grep/sdk-parity.test.ts:9-192](), [rules/ast-grep/sdk-field-pipeline.test.ts:56-181](), [rules/ast-grep/sdk-client-schema-parity.test.ts:30-151]()

---

## Runtime Version Negotiation and Compatibility

Stagehand clients perform runtime compatibility negotiation with the extension service worker to ensure they operate with a matching protocol version.

### Negotiation Flow

- The client sends a `RuntimeRequirement` structure indicating minimal protocol version support.
- The extension service returns reported capabilities/versions.
- The client function `negotiateRuntimeCompatibility` checks:
  - Protocol major versions must match exactly.
  - Server minor version must be >= client minor version.
  - Patch and prerelease versions follow semver rules: newer minor or incompatible major means rejection.
  - Invalid or malformed version strings return compatibility failure without throwing [packages/sdk-ts/tests/runtimeCompatibility.test.ts:3-137]().

Title: "RuntimeCompatibilityNegotiationFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VersionRequest["VersionRequest"]
        VersionResponse["VersionResponse"]
        CompatibilityLogic["CompatibilityLogic"]
        CompatibilityOutcome["CompatibilityOutcome"]
    end

    subgraph "CodeEntitySpace"
        TestSuite["runtimeCompatibility.test.ts"]
        RuntimeReqType["StagehandInitParamsSchema"]
        RuntimeStatusFn["negotiateRuntimeCompatibility"]
    end

    VersionRequest --> CompatibilityLogic
    VersionResponse --> CompatibilityLogic
    RuntimeReqType --> CompatibilityLogic
    TestSuite --> CompatibilityLogic
    CompatibilityLogic --> CompatibilityOutcome
```

Sources: [packages/sdk-ts/tests/runtimeCompatibility.test.ts:3-137]()

---

## Oxlint Rules and Protocol Linting

Custom `oxlint` lint rules in the repository ensure protocol schema integrity and enforce best practices in schema declaration, to prevent code generation issues.

### No Loose JSON Schema in Protocol Operations

- Implemented in `rules/oxlint/no-loose-json-schema-in-protocol-operations.ts`.
- Ensures every `params` and `result` property in any protocol method or notification references a named schema explicitly imported from `./schemas.ts`.
- Disallows inline object literals directly in methods to ensure reliable code generation and cross-language compatibility [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts:36-74]().

This rule preserves maintainability and integration stability.

Sources: [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts:36-74]()

---

## Summary Table: Components Involved in SDK Parity and Protocol Generation

| Component                      | Description                                                       | Key Location/File                              |
|-------------------------------|-------------------------------------------------------------------|------------------------------------------------|
| Canonical protocol schema      | JSON-RPC schema defining all operations and types                 | `packages/protocol/stagehand.v4.json`          |
| Schema Registry                | Provides SDK language-agnostic Zod/Pydantic/struct schemas       | `packages/protocol/schema-registry.ts`         |
| Python code generation script  | Generates Pydantic models and TypedDicts from JSON schema        | `packages/sdk-python/scripts/generate.py`      |
| Go code generation             | Go generate command to create Go SDK from protocols               | `packages/sdk-go/internal/generator/`          |
| Static parity tests            | AST-based tests checking method, class, field parity              | `rules/ast-grep/sdk-parity.test.ts`, etc.      |
| oxlint schema linting          | Enforces rules on protocol schema declarations                     | `rules/oxlint/no-loose-json-schema-in-protocol-operations.ts` |
| Runtime compatibility testing  | Tests semver-based runtime negotiation logic                      | `packages/sdk-ts/tests/runtimeCompatibility.test.ts` |

Sources: 
- [packages/protocol/schema-registry.ts:1-176]()
- [rules/ast-grep/sdk-parity.test.ts:1-192]()
- [rules/ast-grep/sdk-field-pipeline.test.ts:1-181]()
- [rules/ast-grep/sdk-client-schema-parity.test.ts:1-151]()
- [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts:36-74]()
- [packages/sdk-python/scripts/generate.py:36-88]()
- [packages/sdk-python/scripts/generate.py:104-161]()
- [packages/sdk-python/src/stagehand/_validation.py:11-57]()
- [rules/ast-grep/sdk-parity.test.ts:38-41]()
- [packages/sdk-ts/tests/runtimeCompatibility.test.ts:3-137]()
- [justfile:11-16]()

---

# Page: Caching

# Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

Stagehand v4 features a caching architecture designed to provide deterministic replay and cost reduction. By storing LLM inference results and action sequences, Stagehand enables instant execution on subsequent identical requests, significantly reducing token consumption and improving execution performance.

The caching system operates across three primary layers:
1. **Browserbase Server-Side Cache:** Managed server-side caching for `act()`, `observe()`, and `extract()` [packages/extension/services/cacheService.ts:22-31]().
2. **Observe+Act Deterministic Pattern:** Passing `observe()` Action objects directly into `act()` to skip re-inference [packages/extension/services/observeService.ts:36-84]().
3. **Self-Healing and Cache Invalidation:** Automated recovery when cached actions fail, along with cache invalidation strategies [packages/extension/services/actService.ts:41]().

For details on individual systems, see:
- [Browserbase Server-Side Cache](#6.1) — Managed server-side caching for act/observe/extract: enabling, cache key construction, hit behavior.
- [Observe+Act Deterministic Pattern](#6.2) — Passing observe() Action objects into act() to skip re-inference and when to use it.
- [Self-Healing and Cache Invalidation](#6.3) — selfHeal behavior when cached actions fail, cache invalidation, resilient automation best practices.

---

## Caching Architecture Overview

Stagehand's caching strategy bridges the gap between natural language instructions and deterministic browser execution via configuration options and runtime data structures defined in `cacheService.ts` [packages/extension/services/cacheService.ts:1-196]().

### Caching System Components

| Component | Role | Reference |
| :--- | :--- | :--- |
| `CacheContext` | Holds session ID, cache client, and default caching preferences [packages/extension/services/cacheService.ts:44-54](). | [packages/extension/services/cacheService.ts:44-54]() |
| `buildCacheContext()` | Initializes the cache context from session initialization parameters [packages/extension/services/cacheService.ts:62-73](). | [packages/extension/services/cacheService.ts:62-73]() |
| `buildActCacheData()` | Constructs cache payload data for `act()` requests [packages/extension/services/cacheService.ts:84-94](). | [packages/extension/services/cacheService.ts:84-94]() |
| `buildObserveCacheData()` | Constructs cache payload data for `observe()` requests [packages/extension/services/cacheService.ts:96-106]() | [packages/extension/services/cacheService.ts:96-106]() |
| `buildExtractCacheData()` | Constructs cache payload data for `extract()` requests [packages/extension/services/cacheService.ts:108-119]() | [packages/extension/services/cacheService.ts:108-119]() |
| `normalizeCachedActions()` | Rebuilds well-formed `Action` arrays from Redis round-tripped data [packages/extension/services/cacheService.ts:136-153](). | [packages/extension/services/cacheService.ts:136-153]() |

**Sources:**
* [packages/extension/services/cacheService.ts:44-119, 136-153]()

### Natural Language to Code Entity Mapping

This diagram illustrates how user-provided natural language instructions are processed through the caching subsystem and mapped to code entities.

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Instruction["Natural Language Instruction (e.g. 'click submit')"]
        NL_Variables["Variables ({ accountEmail })"]
    end

    subgraph "Code_Entity_Space"
        SDK_Act["actService.act()"]
        SDK_Observe["observeService.observe()"]
        SDK_Extract["extractService.extract()"]
        CacheSvc["cacheService.withCache()"]
        BuildData["buildActCacheData / buildObserveCacheData / buildExtractCacheData"]
        CacheClient["CacheClient (clients/cacheClient.ts)"]
    end

    subgraph "Storage_And_Execution"
        RedisCache["Redis Server-Side Cache"]
        LLMInf["inference.act / observe / extract"]
    end

    NL_Instruction --> SDK_Act
    NL_Instruction --> SDK_Observe
    NL_Instruction --> SDK_Extract
    NL_Variables --> SDK_Act

    SDK_Act --> CacheSvc
    SDK_Observe --> CacheSvc
    SDK_Extract --> CacheSvc

    CacheSvc --> BuildData
    BuildData --> CacheClient
    CacheClient --> RedisCache

    RedisCache -- "Cache HIT" --> CacheSvc
    RedisCache -- "Cache MISS" --> LLMInf
    LLMInf --> CacheSvc
```
Sources:
* [packages/extension/services/actService.ts:123-150]()
* [packages/extension/services/cacheService.ts:22-31, 84-119]()
* [packages/extension/services/extractService.ts:81-95]()
* [packages/extension/services/observeService.ts:63-83]()

### Observe and Act Deterministic Pipeline

This second diagram details how observe actions bypass LLM inference during execution.

Title: Observe and Act Deterministic Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Observe["Observe Instruction"]
        NL_Act["Act Instruction / Action Object"]
    end

    subgraph "Code_Entity_Space"
        ObserveSvc["observeService.observe()"]
        Normalize["cacheService.normalizeCachedActions()"]
        ActSvc["actService.act()"]
        DeterministicAct["takeDeterministicAction()"]
    end

    NL_Observe --> ObserveSvc
    ObserveSvc --> Normalize
    Normalize --> NL_Act
    NL_Act --> ActSvc
    ActSvc --> DeterministicAct
```
Sources:
* [packages/extension/services/observeService.ts:36-84]()
* [packages/extension/services/cacheService.ts:136-153]()
* [packages/extension/services/actService.ts:104-113]()

---

## Detailed Subsystems

### 6.1 Browserbase Server-Side Cache
Managed server-side caching for `act()`, `observe()`, and `extract()`. The runtime owns the CDP connection and ships raw accessibility trees alongside request parameters to the Stagehand API server, which computes cache keys and manages Redis storage [packages/extension/services/cacheService.ts:22-31]().

For details, see [Browserbase Server-Side Cache](#6.1).

Sources:
* [packages/extension/services/cacheService.ts:22-31]()

### 6.2 Observe+Act Deterministic Pattern
Passing `observe()` Action objects directly into `act()` to skip re-inference. This pattern allows developers to inspect or hardcode action sequences (selectors, methods, arguments) so that execution bypasses LLM inference entirely [packages/extension/services/observeService.ts:36-84]().

For details, see [Observe+Act Deterministic Pattern](#6.2).

Sources:
* [packages/extension/services/observeService.ts:36-84]()

### 6.3 Self-Healing and Cache Invalidation
The `selfHeal` mechanism handles situations where cached actions fail during execution by re-running inference on the updated DOM state [packages/extension/services/actService.ts:41](). Cache invalidation ensures stale entries do not break automated workflows.

For details, see [Self-Healing and Cache Invalidation](#6.3).

Sources:
* [packages/extension/services/actService.ts:41]()

---

# Summary

Stagehand’s caching architecture combines server-side managed caching, observe+act deterministic replay patterns, and automated self-healing to achieve cost reduction and high reliability.

---

# See Also

- [Browserbase Server-Side Cache](#6.1)
- [Observe+Act Deterministic Pattern](#6.2)
- [Self-Healing and Cache Invalidation](#6.3)

---

# Page: Browserbase Server-Side Cache

# Browserbase Server-Side Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

The Browserbase Server-Side Cache is a managed caching layer integrated within the Stagehand framework to optimize usage of the AI-powered browser automation operations: `act()`, `observe()`, and `extract()`. It eliminates redundant LLM inference calls, reducing costs and improving execution latency by caching results keyed on input instructions and page state. Unlike local filesystem caches, this server-side cache is active only when running Stagehand against a Browserbase browser session.

This document details the cache's implementation, configuration, data flow, and best practices to maximize deterministic replay and cache hit rates.

Sources: [packages/extension/services/cacheService.ts:22-35]()

---

## System Architecture

The server-side cache functions at the protocol and API gateway layers within the Browserbase infrastructure. When an `act()`, `observe()`, or `extract()` request originates from the SDK, the cache service inspects if a cached response exists before routing the request to the LLM inference backend. Cache queries and updates are conducted by the extension runtime components within Browserbase.

### Browserbase Cache Data Flow and Code Entity Mapping

Diagram: "Browserbase Cache Data Flow Architecture"
```mermaid
graph TD
    subgraph "SDK Client"
        StagehandClient["Stagehand.create()"]
        ActCall["actService.ts"]
        ExtractCall["extractService.ts"]
        ObserveCall["observeService.ts"]
    end

    subgraph "Extension Runtime"
        CacheService["cacheService.ts"]
        CacheClient["cacheClient.ts"]
        BuildCacheContext["buildCacheContext()"]
        WithCache["withCache()"]
        BuildActCacheData["buildActCacheData()"]
        BuildObserveCacheData["buildObserveCacheData()"]
        BuildExtractCacheData["buildExtractCacheData()"]
    end

    subgraph "Browserbase API"
        CacheAPI["CacheClient.get()"]
        CacheAPISet["CacheClient.set()"]
        LLMInference["llmService.generate()"]
    end

    StagehandClient --> BuildCacheContext
    ActCall --> WithCache
    ExtractCall --> WithCache
    ObserveCall --> WithCache

    WithCache -- "CacheContext" --> CacheService
    CacheService -- "buildActCacheData(), buildObserveCacheData(), buildExtractCacheData()" --> CacheClient
    CacheClient -- "HTTP GET" --> CacheAPI

    CacheAPI -- "CacheGetResponse" --> CacheClient
    CacheClient -- "CacheGetResponse" --> WithCache

    WithCache -- "HIT" --> ActCall & ExtractCall & ObserveCall
    WithCache -- "MISS" --> LLMInference
    LLMInference -- "Result" --> WithCache
    WithCache -- "Store" --> CacheAPISet
    CacheAPISet -- "CacheSetResponse" --> CacheClient
    CacheClient -- "CacheSetResponse" --> WithCache
    WithCache -- "Result" --> ActCall & ExtractCall & ObserveCall
```

This diagram outlines the data flow and involved entities:

- The **Stagehand SDK** invokes `act()`, `observe()`, or `extract()` handled via respective service wrappers.
- The **Extension Runtime** uses `withCache()` in `cacheService.ts` to coordinate caching decisions.
- Cache keys and payloads are constructed by functions like `buildActCacheData()`, `buildObserveCacheData()`, and `buildExtractCacheData()` [packages/extension/services/cacheService.ts:84-119]().
- `CacheClient` sends cache get/set requests to Browserbase API endpoints [packages/extension/services/cacheService.ts:67-70]().
- On cache hit, cached results skip LLM inference and return immediately [packages/extension/services/observeService.ts:72-81]().
- On miss, the original inference is performed, results are cached asynchronously, and returned to the caller [packages/extension/services/actService.ts:133-150]().

Sources: [packages/extension/services/cacheService.ts:62-119](), [packages/extension/services/observeService.ts:63-83](), [packages/extension/services/actService.ts:123-150]()

---

## Cache Key Construction

Cache keys are generated on the server side ensuring identical requests from any SDK client share cache entries. The caching payloads sent by the SDK encapsulate all relevant information influencing output consistency.

| Input Component | Role in Cache Key | Source Function |
|-----------------|-------------------|-----------------|
| **Instruction** | The natural language instruction provided to the operation. | `buildActCacheData()`, `buildObserveCacheData()`, `buildExtractCacheData()` [packages/extension/services/cacheService.ts:84-119]() |
| **Page Content** | Snapshot of the Accessibility Tree representing the DOM structure at the time of the call. | Captured and handled inside Browserbase infrastructure via `CachePage` bindings [packages/extension/services/cacheService.ts:38-42]() |
| **Page URL** | Current URL of the page where the operation is executed. | Managed internally by Browserbase servers [packages/extension/services/cacheService.ts:23-31]() |
| **Schema** | JSON schema defining the expected output structure (for `extract()` only). | `buildExtractCacheData()` [packages/extension/services/cacheService.ts:108-119]() |
| **Options** | Variables, timeouts, screenshot flags, and other options that may affect the operation. | Included in cache payload builders for all operations [packages/extension/services/cacheService.ts:87-92,99-104,112-117]() |

### Variable Generalization

For calls that use variable interpolation (e.g., `act()` and `observe()`), the cache key construction uses *only the variable keys*, not the actual runtime values. This allows different values for the same variable keys to hit the same cache entry, making caches reusable across different inputs.

Sources: [packages/extension/services/cacheService.ts:84-106](), [packages/extension/services/observeService.ts:109]()

---

## Enabling and Disabling Cache

### Global Configuration

Server-side caching is **enabled by default** when using Stagehand with a Browserbase browser. It can be disabled entirely by specifying `cache: false` or configuring `defaultCaching` via `CacheContext` initialization [packages/extension/services/cacheService.ts:53-73]().

Sources: [packages/extension/services/cacheService.ts:62-73]()

### Per-Call Overrides

Per call, caching can be overridden by passing `caching` parameters through operation options (`options.cache`) which are evaluated in `cacheService.ts` [packages/extension/services/cacheService.ts:48-53]().

Sources: [packages/extension/services/cacheService.ts:47-54]()

### Locator Scope Bypassing

Certain scoping parameters such as element locators or ignore lists bypass cache lookup to ensure spatial precision when targeting subtrees [packages/extension/services/cacheService.ts:121-128]().

```typescript
export function shouldBypassCacheForLocatorScope(
  options:
    | StagehandActParams["options"]
    | StagehandObserveParams["options"]
    | StagehandExtractParams["options"],
): boolean {
  return Boolean(options?.locator || options?.ignoreLocators?.length);
}
```

Sources: [packages/extension/services/cacheService.ts:121-128]()

---

## Cache Hit Behavior, Normalization, and Metadata Inspection

When a cached response is returned, the metadata object on the result includes detailed cache status information handled by `hitMetadata()` and `missMetadata()` [packages/extension/services/cacheService.ts:167-195]().

### Action Normalization

Cached act or observe values return `Action` arrays that round-trip through Redis. `normalizeCachedActions()` cleans and validates these entries to prevent malformed serialization from breaking replay execution [packages/extension/services/cacheService.ts:136-153]().

```typescript
export function normalizeCachedActions(value: unknown): Action[] {
  if (!Array.isArray(value)) return [];
  const actions: Action[] = [];
  for (const entry of value) {
    if (entry === null || typeof entry !== "object") continue;
    const candidate = entry as Record<string, unknown>;
    if (typeof candidate.selector !== "string" || candidate.selector.length === 0) continue;
    actions.push({
      selector: candidate.selector,
      description: typeof candidate.description === "string" ? candidate.description : "",
      method: typeof candidate.method === "string" ? candidate.method : undefined,
      arguments: Array.isArray(candidate.arguments)
        ? candidate.arguments.filter((arg): arg is string => typeof arg === "string")
        : [],
    });
  }
  return actions;
}
```

Sources: [packages/extension/services/cacheService.ts:136-153]()

---

## Implementation Details

### Core Functions and Classes in `packages/extension/services/cacheService.ts`

- `buildCacheContext(initParams: StagehandInitParams)`: Initializes the caching context using API key, session ID, and cache options [packages/extension/services/cacheService.ts:62-73]().
- `CacheClient` class: Handles HTTP interaction with cache API endpoints [packages/extension/services/cacheService.ts:10-16]().
- `shouldBypassCacheForLocatorScope()`: Determines if targeted locators require bypassing the server cache [packages/extension/services/cacheService.ts:121-128]().
- `normalizeCachedActions(value: unknown)`: Sanitizes cached `Action[]` data recovering from potential JSON serialization mangling [packages/extension/services/cacheService.ts:136-153]().

### Cache Service Execution Sequence

Diagram: "Cache Service Execution Sequence"
```mermaid
sequenceDiagram
    participant SDK as "SDK Service"
    participant CS as "cacheService.ts"
    participant CC as "cacheClient.ts"
    participant API as "Browserbase API"

    SDK->>CS: "withCache(args)"
    CS->>CC: "client.get()"
    CC->>API: "POST /v1/cache/get"
    API-->>CC: "CacheGetResponse"
    CC-->>CS: "CacheGetResponse"
    alt Cache HIT
        CS->>CS: "hitMetadata(response)"
        CS-->>SDK: "Return cached result (HIT)"
    else Cache MISS
        CS->>CS: "Execute fallback / inference"
        CS->>CC: "client.set()"
        CC->>API: "POST /v1/cache/set"
        API-->>CC: "CacheSetResponse"
        CC-->>CS: "CacheSetResponse"
        CS-->>SDK: "Return fresh result (MISS)"
    end
```

Sources: [packages/extension/services/cacheService.ts:62-195](), [packages/extension/services/observeService.ts:63-83](), [packages/extension/services/actService.ts:123-150]()

---

# Page: Observe+Act Deterministic Pattern

# Observe+Act Deterministic Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/best-practices/user-data.mdx](packages/docs/v2/best-practices/user-data.mdx)
- [packages/docs/v3/basics/act.mdx](packages/docs/v3/basics/act.mdx)
- [packages/docs/v3/basics/extract.mdx](packages/docs/v3/basics/extract.mdx)
- [packages/docs/v3/basics/observe.mdx](packages/docs/v3/basics/observe.mdx)
- [packages/docs/v3/best-practices/caching.mdx](packages/docs/v3/best-practices/caching.mdx)
- [packages/docs/v3/best-practices/cost-optimization.mdx](packages/docs/v3/best-practices/cost-optimization.mdx)
- [packages/docs/v3/best-practices/deterministic-agent.mdx](packages/docs/v3/best-practices/deterministic-agent.mdx)
- [packages/docs/v3/references/act.mdx](packages/docs/v3/references/act.mdx)
- [packages/docs/v3/references/extract.mdx](packages/docs/v3/references/extract.mdx)
- [packages/docs/v3/references/observe.mdx](packages/docs/v3/references/observe.mdx)

</details>



The purpose of this page is to document the **Observe+Act** deterministic pattern in Stagehand v4. This pattern enables building highly reliable, fast, and observable browser automations by combining element discovery with direct execution of structured actions. Instead of always performing free-form natural language inference in `act()`, you can run `observe()` once to generate `Action` objects representing UI elements and pass those deterministic `Action` objects directly into `act()` calls. This skips the LLM re-inference step in `act()`, achieving deterministic replay of automation flows.

---

## Pattern Overview

The Observe+Act pattern divides an automation step into two phases:

1. **Observe Phase**: Call `observe()` with a natural language prompt to analyze the page and return an array of `Action` objects describing elements and possible interactions [packages/docs/v3/references/observe.mdx:23-27]().

2. **Act Phase**: Pass an individual `Action` object from the observed results directly into `act()`. The SDK uses the contained element selector and method to perform the action deterministically without invoking LLM inference again [packages/docs/v3/references/act.mdx:26-28]().

---

### Code Entity Space Mapping

The following diagram bridges the natural language instructions to the relevant code entities and data structures involved in the Observe+Act pattern.

**Diagram: Observe+Act Data Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Goal[""Find the login button""]
    end

    subgraph "CodeEntitySpace"
        ObserveCall["Stagehand.observe(instruction: string)"]
        ActionResult["Promise<Action[]>"]
        ActCall["Stagehand.act(action: Action)"]
        
        subgraph "DataStructures"
            ActionObj["Action Interface<br/>{ selector, method, arguments, description }"]
        end
    end

    NL_Goal --> ObserveCall
    ObserveCall -->|"returns"| ActionResult
    ActionResult -->|"contains"| ActionObj
    ActionObj -->|"passed to"| ActCall
```

This shows how a natural language goal results in an `observe()` call, which returns an array of structured `Action` objects that are consumed by `act()` for deterministic execution.

Sources: [packages/docs/v3/references/observe.mdx:148-155](), [packages/docs/v3/references/act.mdx:35-41]()

---

## Implementation Details

### The `Action` Object

The key data structure enabling this pattern is the `Action` interface. When `observe()` completes, it returns an array of `Action` objects that describe actionable UI elements [packages/docs/v3/references/observe.mdx:127-129]().

An `Action` object includes:

- **`selector`**: A precise XPath or other selector locating the element on the page [packages/docs/v3/references/observe.mdx:149]().
- **`method`**: The interaction method to perform (e.g., `"click"`, `"fill"`, `"type"`) [packages/docs/v3/references/observe.mdx:151]().
- **`arguments`**: Optional array of string arguments, such as text to type or values to select [packages/docs/v3/references/observe.mdx:152]().
- **`description`**: A human-readable label describing the element and its purpose, useful for logging and validation [packages/docs/v3/references/observe.mdx:150]().

```typescript
interface Action {
  selector: string      // XPath or CSS selector identifying the element
  description: string   // Human-readable description
  method?: string       // e.g., "click", "fill", "type"
  arguments?: string[]  // Optional method arguments
}
```

### Deterministic Execution in `act()`

When `act()` receives an `Action` object instead of a free-form string instruction, it bypasses LLM inference and directly executes the deterministic action using the supplied selector and method [packages/docs/v3/references/act.mdx:26-28]().

```typescript
// Example of Observe+Act deterministic pattern:

// 1. Observe phase: discover the login button action
const actions = await stagehand.observe("find the login button");
const loginAction = actions[0];

// 2. Act phase: perform the discovered action deterministically
if (loginAction) {
  await stagehand.act(loginAction);  // No LLM call here
}
```

This immediate use of the known selector and method means no further reasoning is required on the `act()` step, making execution faster, more reliable, and replayable.

Sources: [packages/docs/v3/references/act.mdx:26-28](), [packages/docs/v3/references/observe.mdx:148-155](), [packages/docs/v3/basics/act.mdx:193-198]()

---

## Observe+Act vs. Server-Side Caching

Stagehand supports two main determinism/caching strategies that reduce LLM usage and speed up workflows:

| Feature                     | Observe+Act Pattern                        | Server-Side Caching (`serverCache: true`)           |
|-----------------------------|-------------------------------------------|------------------------------------------------------|
| **Mechanism**               | Manual passing of `Action` objects        | Automatic caching of instruction and page content    |
| **LLM Usage**               | 1 LLM call (`observe()`) for N actions    | 0 LLM calls on cache hit for repeated `act()`        |
| **Execution Speed**         | Instant for `act()` using cached actions  | Instant on cache hit                                  |
| **Best Use Cases**          | Safety-sensitive flows, manual validation | Repeated runs of identical instructions              |
| **Status Visibility**       | Developer inspects `Action` contents      | `cacheStatus` Response field ("HIT"/"MISS")          |
| **Flexibility**             | Validate and manipulate actions pre-act   | Transparent to user, full automation caching          |

### When to Prefer Observe+Act

- **Validation & Safety**: When you need to inspect the discovered actions before execution to avoid mistakes, such as destructive deletes or critical form fills, use `observe()` to manually select and validate `Action` objects before `act()` [packages/docs/v3/basics/act.mdx:193-198]().

- **Sensitive Data**: Pass `variables` to `observe()` to bind placeholders like `%password%` in observed actions, allowing verification before calling `act()` with real secret values. This improves security by never sending secrets to the LLM in free text [packages/docs/v3/references/observe.mdx:87-91]().

- **Efficiency in Related Actions**: If a single `observe()` gathers multiple related elements (e.g., all login form fields), passing those `Action`s directly to `act()` skips repeated inference calls and speeds up multi-step flows [packages/docs/v3/basics/observe.mdx:136-154]().

### When to Prefer Server-Side Caching

- **Stable, Repeated Instructions**: For repeated executions of identical natural language instructions, server-side caching transparently returns cached results with zero LLM cost automatically [packages/docs/v3/best-practices/caching.mdx:14-18]().

- **Ease of Use**: Caching requires little developer intervention and works best for simple, fully automated workflows without manual validation.

Sources: [packages/docs/v3/best-practices/caching.mdx:14-18](), [packages/docs/v3/references/observe.mdx:87-91](), [packages/docs/v3/basics/observe.mdx:136-154](), [packages/docs/v3/basics/act.mdx:193-198]()

---

## Data Flow Diagram

The following sequence diagram illustrates the interaction among the Stagehand SDK, extension runtime, and LLM provider during an Observe+Act workflow passing observed `Action` objects to `act()` for deterministic execution.

**Diagram: Observe+Act Sequence**

```mermaid
sequenceDiagram
    participant SDK as StagehandSDK
    participant Ext as ExtensionRuntime
    participant LLM as LLMProvider

    SDK->>Ext: observe("find login button")
    Ext->>SDK: accessibility tree snapshot
    SDK->>LLM: analyze snapshot, identify actionable elements
    LLM->>SDK: return Action{selector: "/xpath/...", method: "click"}
    Note over SDK: Developer validates Action object
    SDK->>Ext: act(Action{selector: "/xpath/...", method: "click"})
    Note over SDK,Ext: act() bypasses LLM inference, executes deterministically
    Ext->>Ext: perform Playwright interaction(selector)
    Ext->>SDK: ActResult{success: true}
```

This shows how `observe()` requires LLM inference once, but subsequent `act()` calls use deterministic selectors to skip inference, improving speed and reliability.

Sources: [packages/docs/v3/references/observe.mdx:148-155](), [packages/docs/v3/references/act.mdx:26-28]()

---

## Best Practices

1. **Scope Observations with Selectors**  
   Use the `selector` parameter in `observe()` to limit the observable DOM subtree, making generated selectors more stable and reducing token usage for inference [packages/docs/v3/best-practices/caching.mdx:79-96]().

2. **Use Observe+Act for Safety-Critical Actions**  
   Observe elements first, inspect the `Action` objects, then act. This helps avoid targeting wrong or stale elements in destructive or sensitive workflows [packages/docs/v3/basics/act.mdx:193-198]().

3. **Combine with Local and Server Caches**  
   Specify a `cacheDir` on the Stagehand instance to enable local caching of agent workflows and actions. This combines well with Observe+Act for zero-token, fast, and deterministic automation [packages/docs/v3/best-practices/caching.mdx:158-167]().

4. **Use Variables to Generalize Actions**  
   Use the `variables` feature with `observe()` and `act()` to parameterize inputs, allowing one cached action to serve many inputs and improve reuse across similar flows [packages/docs/v3/best-practices/caching.mdx:98-117]().

---

This Observe+Act deterministic pattern empowers developers to build fast, reliable, and cost-efficient Stagehand automations. By explicitly observing candidate actions before acting, you avoid unnecessary LLM calls, gain fine-grained control over workflows, and improve reproducibility across runs.

---

Sources:  
- [packages/docs/v3/references/observe.mdx:17-18,148-155,87-91,136-154]()  
- [packages/docs/v3/references/act.mdx:26-28,35-41,193-198]()  
- [packages/docs/v3/basics/observe.mdx:17-18,136-154]()  
- [packages/docs/v3/basics/act.mdx:193-198]()  
- [packages/docs/v3/best-practices/caching.mdx:14-18,79-117,158-167]()

---

# Page: Self-Healing and Cache Invalidation

# Self-Healing and Cache Invalidation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/extension/handlers/handlerUtils/actHandlerUtils.ts](packages/extension/handlers/handlerUtils/actHandlerUtils.ts)
- [packages/extension/services/actService.ts](packages/extension/services/actService.ts)
- [packages/extension/services/cacheService.ts](packages/extension/services/cacheService.ts)
- [packages/extension/services/extractService.ts](packages/extension/services/extractService.ts)
- [packages/extension/services/observeService.ts](packages/extension/services/observeService.ts)
- [packages/extension/tests/act.test.ts](packages/extension/tests/act.test.ts)
- [packages/extension/tests/extract.test.ts](packages/extension/tests/extract.test.ts)
- [packages/extension/tests/observe.test.ts](packages/extension/tests/observe.test.ts)
- [packages/extension/tests/service-progress.test.ts](packages/extension/tests/service-progress.test.ts)
- [packages/extension/tests/stagehand-legacy-logging.test.ts](packages/extension/tests/stagehand-legacy-logging.test.ts)

</details>



## Purpose and Scope

This page details the self-healing mechanics and server-side cache invalidation subsystems in Stagehand. Caching is employed across `act()`, `observe()`, and `extract()` operations to serve repeated requests deterministically and reduce LLM token usage. When cached actions fail due to DOM modifications or element drift, Stagehand's self-healing layer detects the error during replay, falls back to live model inference via the Model Gateway, discovers corrected selectors, and persists the updated actions to the managed server-side cache.

The scope covers the execution paths within `cacheService.ts`, `actService.ts`, and `observeService.ts`, automated cache key construction and invalidation triggers, and patterns for building robust automated workflows.

Sources: [packages/docs/v4/best-practices/caching.mdx:6-8](), [packages/extension/services/cacheService.ts:1-73](), [packages/extension/services/actService.ts:123-150]()

---

## System Overview

DOM structures change frequently due to dynamic content, client-side rendering, or layout refactors. Stagehand's caching strategy associates natural language instructions and page accessibility states with stored action arrays (`Action[]`). When executing cached routines, stale selectors can trigger execution errors. The self-healing architecture handles these scenarios through a multi-tier fallback mechanism managed in `cacheService.ts` and `actService.ts`.

### Diagram: Natural Language Space to Code Entity Space - Execution & Healing Flow

```mermaid
graph TD
    NLInput["Natural Language Instruction: act()"] --> SDKApi["StagehandClient.Act()"]
    SDKApi --> CacheSrvModule["cacheService.ts: withCache()"]
    CacheSrvModule --> CacheClientCode["CacheClient.get()"]
    CacheClientCode -- "Cache Hit" --> ReplayAction["Replay Cached Action via cacheService.ts: normalizeCachedActions()"]
    CacheClientCode -- "Cache Miss" --> LLMInference["Run LLM Inference via llmService.ts: generate()"]
    ReplayAction -- "Replay Failure" --> SelfHealCheck{"selfHeal Enabled?"}
    SelfHealCheck -- "Yes" --> LLMInference
    LLMInference --> NewAction["New Action Discovered in actService.ts: runActPipeline()"]
    NewAction --> CacheUpdate["CacheClient.set()"]
    CacheUpdate --> BrowserbaseCache["Browserbase Server-Side Cache"]
```

Sources: [packages/extension/services/cacheService.ts:75-153](), [packages/extension/services/actService.ts:123-150](), [packages/extension/services/observeService.ts:63-83]()

---

## Self-Healing Implementation

Self-healing is integrated into `actService.ts` through `cacheService.withCache()`. When `selfHeal` is active, errors encountered during cached action replay trigger a fallback cycle instead of terminating the execution thread.

### Detection and Recovery

- **Replay Execution:** Cached actions retrieved from Redis via `CacheClient` are normalized using `normalizeCachedActions()` in `cacheService.ts` to ensure well-formed `Action` structures [packages/extension/services/cacheService.ts:136-153]().
- **Failure Catching:** If `performUnderstudyMethod()` encounters a missing or unclickable element during replay, the exception is caught.
- **Fallback Snapshot Capture:** Stagehand captures a fresh DOM accessibility snapshot using `page.captureSnapshot()` [packages/extension/services/actService.ts:153-156]().
- **Re-Inference:** The prompt, combined accessibility tree, and xpath map are sent to the LLM via `inference.act()` [packages/extension/services/actService.ts:158-170]().
- **Cache Persistence:** The newly resolved action overrides the stale entry in the server-side cache via `CacheClient.set()`.

### Sequence Diagram: Natural Language Space to Code Entity Space - Self-Healing Data Flow

```mermaid
sequenceDiagram
    participant SDK as "Stagehand SDK (Client)"
    participant CacheService as "cacheService.ts: withCache()"
    participant CacheClient as "CacheClient.ts"
    participant BrowserRuntime as "Browser Runtime Extension"
    participant StagehandAPI as "Browserbase Stagehand API"
    participant LLM as "AISdkClient / Model Gateway"

    SDK->>CacheService: withCache(params, execute: runActPipeline, onHit: replayCachedActions)
    CacheService->>CacheClient: get(cacheKey)
    CacheClient->>StagehandAPI: GET /v1/cache/get
    StagehandAPI-->>CacheClient: CacheGetResponse { hit: true, value: Action[] }
    CacheClient-->>CacheService: CacheGetResponse
    CacheService->>SDK: onHit(cachedActions)
    SDK->>BrowserRuntime: performUnderstudyMethod()
    BrowserRuntime-->>SDK: Error: Element not found

    Note over SDK: Self-healing triggered on replay failure

    SDK->>BrowserRuntime: page.captureSnapshot()
    BrowserRuntime-->>SDK: combinedTree, combinedXpathMap
    SDK->>StagehandAPI: POST /v1/act (instruction + snapshot)
    StagehandAPI->>LLM: inference.act()
    LLM-->>StagehandAPI: Updated Action
    StagehandAPI-->>SDK: ActResult (new action)
    SDK->>CacheClient: set(cacheKey, newAction)
    CacheClient->>StagehandAPI: POST /v1/cache/set
    StagehandAPI-->>CacheClient: CacheSetResponse
    SDK->>BrowserRuntime: performUnderstudyMethod(newAction)
    BrowserRuntime-->>SDK: Success
```

Sources: [packages/extension/services/cacheService.ts:75-196](), [packages/extension/services/actService.ts:123-170](), [packages/extension/handlers/handlerUtils/actHandlerUtils.ts:47-116]()

---

## Cache Invalidation Logic

### Server-Side Cache Invalidation

The Browserbase caching layer computes cache keys based on:
- The exact natural language instruction string (`input` or `instruction` payload parameters) [packages/extension/services/cacheService.ts:84-118]().
- The structured page accessibility snapshot tree.
- Operation options (variables, timeout parameters).

Significant layout or content updates alter the accessibility tree, producing a cache key mismatch that leads to an automatic cache miss.

### Manual and Conditional Bypass

- **Locator Scope Bypassing:** When explicit locators or ignored subtrees (`shouldBypassCacheForLocatorScope`) are passed in options, cache lookup is bypassed to ensure localized execution [packages/extension/services/cacheService.ts:121-128]().
- **Per-Call Opt-Out:** Setting `cache: false` in operation parameters disables both read and write hooks for that specific call.

### Cache Invalidation Table Summary

| Invalidation Trigger | Cache Behavior | Code Mechanism / Source |
|----------------------|----------------|--------------------------|
| DOM / Accessibility Tree Changes | Cache key mismatch → MISS | Server-side key hashing via `cacheClient.ts` |
| Instruction or Option Mutation | Cache key mismatch → MISS | `buildActCacheData()` / `buildObserveCacheData()` [packages/extension/services/cacheService.ts:84-118]() |
| Locator Scope Provided | Cache bypassed | `shouldBypassCacheForLocatorScope()` [packages/extension/services/cacheService.ts:121-128]() |
| Explicit `cache: false` Option | Cache bypassed | `cacheService.withCache()` configuration parameter |

Sources: [packages/extension/services/cacheService.ts:75-128](), [packages/extension/services/actService.ts:123-130]()

---

## Best Practices for Reliable Automations

| Practice | Description | Benefit |
|----------|-------------|---------|
| **Use Variables for Sensitive Data** | Pass parameters using `%variable%` syntax rather than hardcoding secrets in prompts. | Enables safe cache sharing across user inputs without exposing credentials in prompts. |
| **Specific Instructions** | Write clear, precise instructions (e.g., `"click the primary submit button"`). | Reduces selector ambiguities and improves inference precision. |
| **Observe+Act Pattern** | Retrieve `Action` objects via `observe()` and pass them directly to `act()`. | Bypasses inference entirely, ensuring maximum speed and deterministic execution. |
| **Atomic Actions** | Keep instructions small and task-specific. | Minimizes failure radius and simplifies self-healing scopes. |
| **Disable Cache for Dynamic Flows** | Set `cache: false` on highly volatile states. | Prevents stale persistence of short-lived session elements. |

Sources: [packages/docs/v4/best-practices/caching.mdx:109-110](), [packages/extension/services/actService.ts:123-150](), [packages/extension/services/observeService.ts:63-83]()

---

## Summary Diagram: Cache and Self-Healing in the Stagehand Stack

```mermaid
graph LR
    NaturalLang["Natural Language Instruction"] --> StagehandApi["Stagehand SDK API: act(), observe(), extract()"]
    StagehandApi --> CacheSrv["cacheService.ts: withCache()"]
    CacheSrv --> CacheClnt["CacheClient.ts"]
    CacheClnt --> BrowserbaseAPI["Browserbase Stagehand API Endpoint"]
    BrowserbaseAPI --> RedisStore["Redis Cache Storage"]
    StagehandApi --> BrowserExt["Browser Runtime Extension Service Worker"]
    BrowserExt --> DOMSnapshot["Accessibility Tree DOM Snapshot"]
    StagehandApi --> LLMProvider["AISdkClient / Model Gateway"]
    LLMProvider --> BrowserbaseAPI
    RedisStore --> CacheClnt
    CacheClnt --> CacheSrv
    CacheSrv --> StagehandApi
    StagehandApi --> BrowserExt
    BrowserExt --> DOMSnapshot
```

Sources: [packages/extension/services/cacheService.ts:1-197](), [packages/extension/services/actService.ts:123-150]()

---

# References

- [Stagehand `act()` Service Implementation](packages/extension/services/actService.ts)
- [Cache Service Implementation](packages/extension/services/cacheService.ts)
- [Observe Service Implementation](packages/extension/services/observeService.ts)
- [Browserbase Server-Side Caching Guide](packages/docs/v4/best-practices/caching.mdx)

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/llm/aiSdkClient.ts](packages/extension/llm/aiSdkClient.ts)
- [packages/extension/llm/boundFetch.ts](packages/extension/llm/boundFetch.ts)
- [packages/extension/llm/gatewayClient.ts](packages/extension/llm/gatewayClient.ts)
- [packages/extension/tests/ai-sdk-client.test.ts](packages/extension/tests/ai-sdk-client.test.ts)
- [packages/extension/tests/gateway-client.test.ts](packages/extension/tests/gateway-client.test.ts)
- [packages/extension/tests/model-resolution.test.ts](packages/extension/tests/model-resolution.test.ts)

</details>



This page describes Stagehand's LLM (Large Language Model) integration layer, which serves as the core intelligence engine for translating natural language instructions into structured browser operations across `act()`, `extract()`, and `observe()` primitives. 

**Scope:**  
This parent page provides a high-level architectural overview of the LLM integration subsystem in Stagehand v4, covering the `LLMProvider` abstraction, direct provider connections via the Vercel AI SDK, and managed routing through the Browserbase Model Gateway. For granular technical details, API usage, and configuration parameters, please consult the child pages linked below.

---

## Overview

Stagehand provides a modular LLM integration layer that abstracts model interactions behind `LLMProvider` and `AISdkClient` [packages/extension/llm/aiSdkClient.ts:132-174](). This allows developers to either connect directly to upstream model providers using explicit API keys or leverage the Browserbase Model Gateway for centralized credentials and automatic model routing.

- **Unified Client Abstraction:** All language model generation calls flow through standard parameter schemas (`LLMGenerateParams`) and result handlers handled by `AISdkClient` and helper utilities in `aiSdkClient.ts` [packages/extension/llm/aiSdkClient.ts:132-198]().
- **Browserbase Model Gateway:** When initialized with a Browserbase session and API key, Stagehand can route requests through `buildGatewayContext()` and `createGatewayLanguageModel()` to the managed gateway endpoint (`/llm`) [packages/extension/llm/gatewayClient.ts:13-65](). Setting the model name to `"auto"` triggers automatic model selection [packages/extension/tests/gateway-client.test.ts:89-100]().
- **Multi-Provider Support:** Stagehand natively supports OpenAI, Anthropic, Google, Groq, and Cerebras through the underlying Vercel AI SDK wrappers, handling special provider requirements such as browser-origin headers (`anthropic-dangerous-direct-browser-access`) automatically [packages/extension/llm/aiSdkClient.ts:1-174]().

---

## Architecture

The following diagram illustrates how natural language prompts and structured schemas flow from the Natural Language Space into the LLM integration code entities (`AISdkClient`, `createGatewayLanguageModel`) and outward to providers or the Browserbase Model Gateway.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Prompt["Natural Language Prompt / Instruction"]
        Zod_Schema["Zod Schema / Structured Extraction"]
    end

    subgraph "CodeEntitySpace: LLM Integration"
        AI_SDK_Client["createAiSdkLanguageModel (packages/extension/llm/aiSdkClient.ts)"]
        Gateway_Client["createGatewayLanguageModel (packages/extension/llm/gatewayClient.ts)"]
    end

    subgraph "ModelProviders"
        Browserbase_Gateway["Browserbase Model Gateway Endpoint"]
        Upstream_Providers["Upstream Providers (OpenAI, Anthropic, Google, Groq, Cerebras)"]
    end

    NL_Prompt --> AI_SDK_Client
    NL_Prompt --> Gateway_Client
    Zod_Schema --> AI_SDK_Client
    Gateway_Client --> Browserbase_Gateway
    AI_SDK_Client --> Upstream_Providers
```

Sources: [packages/extension/llm/aiSdkClient.ts:132-174](), [packages/extension/llm/gatewayClient.ts:13-65]()

### LLM Request and Transport Flow

LLM requests are processed through parameter validation, bound fetch interception (`boundFetch`), and execution via `generateWithAiSdk` or gateway routing wrappers.

```mermaid
graph LR
    subgraph "LLMPipeline"
        Input_Params["LLMGenerateParams (packages/extension/llm/aiSdkClient.ts)"]
        Bound_Fetch["boundFetch (packages/extension/llm/boundFetch.ts)"]
        AI_SDK_Gen["generateWithAiSdk (ai)"]
        Gateway_Route["fetchWithoutModel (packages/extension/llm/gatewayClient.ts)"]
    end

    Input_Params --> Bound_Fetch
    Bound_Fetch --> AI_SDK_Gen
    AI_SDK_Gen --> Gateway_Route
```

Sources: [packages/extension/llm/aiSdkClient.ts:177-198](), [packages/extension/llm/boundFetch.ts:1-6](), [packages/extension/llm/gatewayClient.ts:25-44]()

---

## Child Pages

For detailed information on specific sub-topics, refer to the following child pages:

- <a id="7.1"></a>**Model Gateway and Automatic Selection** — Covers Browserbase Model Gateway automatic model selection, credential context building via `buildGatewayContext()`, and `"auto"` routing behavior.
- <a id="7.2"></a>**Supported Providers and Models** — Details supported providers and models, provider/model-name string formatting rules, API key requirements, and `AISdkClient` usage.
- <a id="7.3"></a>**Model Configuration and Selection** — Explains model config validation (`ModelConfigSchema`), key management, `baseURL` overrides, per-operation overrides, and custom LLM clients.

---

Sources:
[packages/extension/tests/gateway-client.test.ts:1-198](),
[packages/extension/llm/aiSdkClient.ts:1-198](),
[packages/extension/tests/model-resolution.test.ts:1-188](),
[packages/extension/llm/boundFetch.ts:1-6](),
[packages/extension/llm/gatewayClient.ts:1-65]()

---

# Page: Model Gateway and Automatic Selection

# Model Gateway and Automatic Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/basics/agent.mdx](packages/docs/v3/basics/agent.mdx)
- [packages/docs/v3/best-practices/computer-use.mdx](packages/docs/v3/best-practices/computer-use.mdx)
- [packages/docs/v3/configuration/models.mdx](packages/docs/v3/configuration/models.mdx)
- [packages/docs/v3/references/agent.mdx](packages/docs/v3/references/agent.mdx)
- [packages/extension/llm/aiSdkClient.ts](packages/extension/llm/aiSdkClient.ts)
- [packages/extension/llm/boundFetch.ts](packages/extension/llm/boundFetch.ts)
- [packages/extension/llm/gatewayClient.ts](packages/extension/llm/gatewayClient.ts)
- [packages/extension/tests/ai-sdk-client.test.ts](packages/extension/tests/ai-sdk-client.test.ts)
- [packages/extension/tests/gateway-client.test.ts](packages/extension/tests/gateway-client.test.ts)
- [packages/extension/tests/model-resolution.test.ts](packages/extension/tests/model-resolution.test.ts)

</details>



## Purpose and Scope
This page details the Browserbase Model Gateway and its automatic model selection behavior (`model: "auto"`). It explains how Stagehand's `act()`, `extract()`, and `observe()` operations route inference requests through Browserbase's centralized model gateway infrastructure, abstracting provider API keys and dynamically optimizing model selection.

Sources:
- [packages/docs/v3/configuration/models.mdx:12-13]()

---

## Overview of Model Gateway

The Model Gateway acts as a proxy routing Stagehand SDK inference requests to upstream LLM providers (OpenAI, Anthropic, Google). It centralizes billing, rate limiting, and provider abstraction behind a Browserbase API key.

**Key capabilities:**
- **One Key, One Bill:** All LLM inference and browser automation APIs share a single Browserbase API key at market pricing.
- **Automatic Model Selection (`model: "auto"`):** Dynamically selects the optimal model per operation, reducing inference costs by 30–40% without code changes.
- **Server-Side Evolution:** Applications using `"auto"` automatically pick up new models as they become available.

Sources:
- [packages/docs/v3/configuration/models.mdx:146-149]()
- [packages/docs/v3/configuration/models.mdx:58-59]()

---

## Setup and Configuration

Model Gateway is enabled when `env: "BROWSERBASE"` is configured and no explicit provider API keys or custom `llmClient` instances are provided.

```typescript
import { Stagehand } from "@browserbasehq/stagehand";

const stagehand = new Stagehand({
  env: "BROWSERBASE",
  model: "auto",
});

await stagehand.init();
```

### Model Routing Configuration Matrix

| Configuration | Routing Behavior |
| --- | --- |
| `model: "auto"` | Dynamically selects the optimal provider/model server-side on each call. |
| `model: "provider/model"` | Pins the session to a specific model routed via Model Gateway. |
| `model: { modelName: "provider/model", apiKey }` | Direct connection to the provider, bypassing Model Gateway. |
| Custom `llmClient` | Completely bypasses Model Gateway routing. |

Sources:
- [packages/docs/v3/configuration/models.mdx:36-56]()
- [packages/docs/v3/configuration/models.mdx:28-30]()

---

## Technical Implementation and Internal Classes

The gateway layer is implemented via internal utility modules (`gatewayClient.ts` and `boundFetch.ts`).

- **`buildGatewayContext`**: Defined in [packages/extension/llm/gatewayClient.ts:7-22](). Extracts regional API URL, API key, and session ID from `StagehandInitParams`.
- **`createGatewayLanguageModel`**: Defined in [packages/extension/llm/gatewayClient.ts:47-65](). Creates an OpenAI Responses language model (`provider: "openai.responses"`) pointing to `${gateway.apiUrl}/llm`, attaching `x-bb-api-key` and `x-bb-session-id` headers.
- **`fetchWithoutModel`**: Defined in [packages/extension/llm/gatewayClient.ts:25-44](). Intercepts outgoing requests when model selection is deferred (`auto`), parsing the JSON body and stripping the `model` property.
- **`boundFetch`**: Defined in [packages/extension/llm/boundFetch.ts:1-6](). Captures `globalThis.fetch` at module load time to prevent ambient global monkey-patching from altering credentialed requests.

Sources:
- [packages/extension/llm/gatewayClient.ts:7-65]()
- [packages/extension/llm/boundFetch.ts:1-6]()

---

## System Component Mapping: Natural Language to Code Entity Space

Title: "Natural_Language_To_Code_Gateway_Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Act["\"Click the login button\""]
        NL_Extract["\"Get page headline\""]
    end

    subgraph "Code_Entity_Space"
        InitParams["StagehandInitParams"]
        BuildCtx["buildGatewayContext"]
        CreateModel["createGatewayLanguageModel"]
        FetchNoModel["fetchWithoutModel"]
        BoundFetch["boundFetch"]
    end

    subgraph "Infrastructure_Gateway_Space"
        GatewayEndpoint["BrowserbaseGatewayEndpoint"]
        UpstreamProxy["ModelRouterServer"]
    end

    NL_Act --> InitParams
    NL_Extract --> InitParams
    InitParams --> BuildCtx
    BuildCtx --> CreateModel
    CreateModel --> FetchNoModel
    FetchNoModel --> BoundFetch
    BoundFetch --> GatewayEndpoint
    GatewayEndpoint --> UpstreamProxy
```

Sources:
- [packages/extension/llm/gatewayClient.ts:7-65]()
- [packages/extension/tests/gateway-client.test.ts:35-52]()

---

## Data Flow Sequence: Execution and Routing of `act()` / `extract()`

Title: "Model_Gateway_Execution_Sequence"
```mermaid
sequenceDiagram
    participant SDK as "StagehandSDK"
    participant LLMService as "llmService.generate"
    participant GWClient as "createGatewayLanguageModel"
    participant Fetcher as "fetchWithoutModel"
    participant Gateway as "BrowserbaseGateway"

    SDK->>LLMService: generate(modelConfig, input, logger, gateway)
    LLMService->>GWClient: createGatewayLanguageModel(config, gateway)
    Note over GWClient: Configures modelId = "auto" or slug
    GWClient->>Fetcher: Dispatches via boundFetch (stripping model if auto)
    Fetcher->>Gateway: POST /v1/llm (with x-bb-api-key, x-bb-session-id)
    Gateway-->>LLMService: Normalized LLMGenerateResult
    LLMService-->>SDK: ActionResult
```

Sources:
- [packages/extension/llm/gatewayClient.ts:25-65]()
- [packages/extension/tests/gateway-client.test.ts:116-167]()

---

## Model Selection Logic

Browserbase evaluates task parameters on every call to `act()`, `extract()`, or `observe()` when using `"auto"`. Users can override the session model per call:

```typescript
const stagehand = new Stagehand({
  env: "BROWSERBASE",
  model: "openai/gpt-5",
});

const { extraction } = await stagehand.extract("get the page headline", {
  model: "auto",
});
```

Sources:
- [packages/docs/v3/configuration/models.mdx:81-94]()
- [packages/docs/v3/configuration/models.mdx:150-151]()

---

## Supported Providers and Model Strings

| Provider | Model String Format | Example Model String |
| --- | --- | --- |
| **OpenAI** | `openai/[model-name]` | `openai/gpt-5` |
| **Anthropic** | `anthropic/[model-name]` | `anthropic/claude-sonnet-4-6` |
| **Google** | `google/[model-name]` | `google/gemini-2.5-flash` |

Sources:
- [packages/docs/v3/configuration/models.mdx:21-22]()
- [packages/docs/v3/configuration/models.mdx:153-158]()

---

# References

- Stagehand Model Gateway and Model Router Setup [packages/docs/v3/configuration/models.mdx:10-112]()
- Gateway Client Implementation and `fetchWithoutModel` [packages/extension/llm/gatewayClient.ts:1-65]()
- Gateway Unit Tests and Routing Logic [packages/extension/tests/gateway-client.test.ts:44-167]()

---

# Page: Supported Providers and Models

# Supported Providers and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/llm/aiSdkClient.ts](packages/extension/llm/aiSdkClient.ts)
- [packages/extension/llm/boundFetch.ts](packages/extension/llm/boundFetch.ts)
- [packages/extension/llm/gatewayClient.ts](packages/extension/llm/gatewayClient.ts)
- [packages/extension/tests/ai-sdk-client.test.ts](packages/extension/tests/ai-sdk-client.test.ts)
- [packages/extension/tests/gateway-client.test.ts](packages/extension/tests/gateway-client.test.ts)
- [packages/extension/tests/model-resolution.test.ts](packages/extension/tests/model-resolution.test.ts)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)

</details>



This page documents the supported LLM providers and model configuration formats in Stagehand v4. It details the `provider/model-name` validation schema, direct provider integration via `createAiSdkLanguageModel()` in `packages/extension/llm/aiSdkClient.ts`, Browserbase Managed Inference via `createGatewayLanguageModel()` in `packages/extension/llm/gatewayClient.ts`, and the automatic model selection routing (`"auto"`).

---

## Model String Format and Validation

Stagehand identifies models using a standardized `provider/model-name` string format. This string is validated at the protocol boundary by `ModelNameSchema` and its provider-specific sub-schemas (`OpenAIModelNameSchema`, `AnthropicModelNameSchema`, `GoogleModelNameSchema`, `GroqModelNameSchema`, and `CerebrasModelNameSchema`) in `packages/protocol/schemas.ts`.

```text
anthropic/claude-sonnet-4-6
│          │
│          └─ modelId: Passed directly to AI SDK provider implementation
└─ provider: Validated against ModelProviderSchema ("openai", "anthropic", "google", "groq", "cerebras")
```

The string is parsed by splitting at the first slash (`/`) to separate the provider prefix from the downstream model identifier `[packages/extension/llm/aiSdkClient.ts:136-138]`.

### Validation Rules
- Supported provider prefixes are restricted to `openai`, `anthropic`, `google`, `groq`, and `cerebras` `[packages/protocol/schemas.ts:15-17]`.
- Model IDs must be non-empty strings matching `^\S+$` `[packages/protocol/schemas.ts:7]`. Unknown model IDs are permitted and forwarded directly to the provider interface, allowing users to adopt newly released model versions without upgrading Stagehand `[packages/extension/tests/model-resolution.test.ts:55-82]`.

Sources: [packages/protocol/schemas.ts:7-46](), [packages/extension/llm/aiSdkClient.ts:136-138](), [packages/extension/tests/model-resolution.test.ts:55-82]()

---

## Provider Resolution Architecture

Stagehand delegates language model execution to the Vercel AI SDK (`ai`), wrapping provider-specific packages (`@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`, `@ai-sdk/groq`, and `@ai-sdk/cerebras`). The resolution pipeline inspects the `ModelConfig` object during initialization or operation requests to determine whether to execute via **Direct Inference** using user-provided API keys or **Browserbase Managed Inference** via the Model Gateway.

### Natural Language Space to Code Entity Space: Provider Resolution Pipeline

```mermaid
graph TD
    UserConfig["UserModelConfiguration"] --> ParseModel["ModelNameSchema.parse()"]
    ParseModel --> CheckAuth{"Has Provider API Key?"}
    
    CheckAuth -- Yes --> DirectClient["createAiSdkLanguageModel() in aiSdkClient.ts"]
    CheckAuth -- No --> GatewayClient["createGatewayLanguageModel() in gatewayClient.ts"]
    
    DirectClient --> AISdkGen["generateWithAiSdk()"]
    GatewayClient --> GatewayGen["llmService.generate() via Gateway"]
    
    AISdkGen --> OutputResult["Structured/Text Output"]
    GatewayGen --> OutputResult
```
*Figure 1: Bridging model configuration input to `createAiSdkLanguageModel()` and `createGatewayLanguageModel()` code entities.*

Sources: [packages/protocol/schemas.ts:7-46](), [packages/extension/llm/aiSdkClient.ts:132-174](), [packages/extension/llm/gatewayClient.ts:65]()

---

## Supported Providers and AI SDK Integration

Stagehand maps validated provider prefixes to their corresponding AI SDK factory functions within `createAiSdkLanguageModel()` (`[packages/extension/llm/aiSdkClient.ts:132-174]()`):

| Provider Key | AI SDK Package          | Factory Function          | Default Model Endpoint / Behavior |
|--------------|------------------------|---------------------------|-----------------------------------|
| `openai`     | `@ai-sdk/openai`       | `createOpenAI()`          | Uses `.responses()` or `.chat()` if stop sequences are present `[packages/extension/llm/aiSdkClient.ts:147-153]` |
| `anthropic`  | `@ai-sdk/anthropic`    | `createAnthropic()`       | Injects `anthropic-dangerous-direct-browser-access` header for browser-origin execution `[packages/extension/llm/aiSdkClient.ts:154-166]` |
| `google`     | `@ai-sdk/google`       | `createGoogleGenerativeAI()` | Standard generative AI client `[packages/extension/llm/aiSdkClient.ts:167-168]` |
| `groq`       | `@ai-sdk/groq`         | `createGroq()`            | High-speed chat inference `[packages/extension/llm/aiSdkClient.ts:169-170]` |
| `cerebras`   | `@ai-sdk/cerebras`     | `createCerebras()`        | Ultra-low latency chat inference `[packages/extension/llm/aiSdkClient.ts:171-172]` |

### Special Client Adaptations
- **Anthropic Header Injection**: Because Stagehand's runtime executes inside the extension/browser service context, requests to Anthropic originate from browser contexts. `createAiSdkLanguageModel()` automatically sets the `"anthropic-dangerous-direct-browser-access": "true"` header `[packages/extension/llm/aiSdkClient.ts:154-166]`.
- **OpenAI Stop Sequences**: When `stopSequences` are specified for OpenAI models, the client switches from `.responses()` to `.chat()` completions to support native stopping behavior `[packages/extension/llm/aiSdkClient.ts:150-153]`.

Sources: [packages/extension/llm/aiSdkClient.ts:1-174](), [packages/extension/tests/ai-sdk-client.test.ts:18-90]()

---

## Browserbase Model Gateway and Automatic Selection (`"auto"`)

When users do not provide explicit provider API keys or configure an LLM model, Stagehand routes requests through the **Browserbase Model Gateway** [packages/extension/llm/gatewayClient.ts:74-101].

### Gateway Context and Routing Flow

```mermaid
graph TD
    InitParams["StagehandInitParams with sessionId/apiKey"] --> BuildContext["buildGatewayContext() in gatewayClient.ts"]
    BuildContext --> CheckContext{"Valid Gateway Context?"}
    
    CheckContext -- Yes --> GatewayModel["createGatewayLanguageModel(modelConfig, gatewayContext)"]
    CheckContext -- No --> RejectInit["Throw 'requires a provider API key or a Browserbase session'"]
    
    GatewayModel --> ModelIdCheck{"Model configured?"}
    ModelIdCheck -- Yes --> UseExplicit["Set provider: 'openai.responses', modelId: modelName"]
    ModelIdCheck -- No --> UseAuto["Set provider: 'openai.responses', modelId: 'auto'"]
    
    UseAuto --> GatewayAPI["Proxy request via boundFetch to Browserbase API v1"]
    UseExplicit --> GatewayAPI
```
*Figure 2: Data flow for `buildGatewayContext()` and `createGatewayLanguageModel()` routing traffic through the Model Gateway.*

### Key Features of Model Gateway
- **Automatic Model Selection (`"auto"`)**: Omitting the model or specifying `modelName: "auto"` configures the gateway model ID as `"auto"`, allowing Browserbase to dynamically select the optimal model per task (`act`, `extract`, `observe`) based on speed, cost, and accuracy `[packages/extension/llm/gatewayClient.ts:89-100]`.
- **Credential-less Operation**: Eliminates the need for users to manage OpenAI, Anthropic, or Google API keys when running inside Browserbase sessions `[packages/extension/tests/gateway-client.test.ts:121-143]`.
- **Custom Base URLs**: Supports overriding regional endpoints via explicit `apiUrl` settings in `StagehandInitParams` `[packages/extension/llm/gatewayClient.ts:58-69]`.

Sources: [packages/extension/llm/gatewayClient.ts:1-65](), [packages/extension/tests/gateway-client.test.ts:35-101]()

---

## AISdkClient and Structured Output Integration

LLM generation requests are processed by `generateWithAiSdk()` in `packages/extension/llm/aiSdkClient.ts`, which bridges standard Stagehand request schemas (`LLMGenerateParams`) with Vercel AI SDK's `generateText()` function (`[packages/extension/llm/aiSdkClient.ts:177-272]()`).

### Message Normalization and Tool Mapping
- **Message Transformation**: `AiSdkMessagesSchema` transforms Stagehand message blocks (`LLMMessageSchema`) into AI SDK `ModelMessage` structures, handling user text/images, assistant responses, and tool calls (`tool-call` / `tool-result`) `[packages/extension/llm/aiSdkClient.ts:28-103]`.
- **Structured Outputs and Tools**: Tool definitions and json schemas are wrapped using `jsonSchema()` from the AI SDK, enabling robust typed extraction across all supported providers `[packages/extension/llm/aiSdkClient.ts:187-197]`.

Sources: [packages/extension/llm/aiSdkClient.ts:28-197](), [packages/extension/tests/ai-sdk-client.test.ts:171-231]()

---

# Page: Model Configuration and Selection

# Model Configuration and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/basics/agent.mdx](packages/docs/v3/basics/agent.mdx)
- [packages/docs/v3/best-practices/computer-use.mdx](packages/docs/v3/best-practices/computer-use.mdx)
- [packages/docs/v3/configuration/models.mdx](packages/docs/v3/configuration/models.mdx)
- [packages/docs/v3/references/agent.mdx](packages/docs/v3/references/agent.mdx)
- [packages/docs/v4/best-practices/cost-optimization.mdx](packages/docs/v4/best-practices/cost-optimization.mdx)
- [packages/docs/v4/best-practices/deployments.mdx](packages/docs/v4/best-practices/deployments.mdx)
- [packages/docs/v4/configuration/models.mdx](packages/docs/v4/configuration/models.mdx)
- [packages/docs/v4/first-steps/ai-rules.mdx](packages/docs/v4/first-steps/ai-rules.mdx)
- [packages/docs/v4/first-steps/installation.mdx](packages/docs/v4/first-steps/installation.mdx)
- [packages/docs/v4/first-steps/introduction.mdx](packages/docs/v4/first-steps/introduction.mdx)
- [packages/docs/v4/first-steps/quickstart.mdx](packages/docs/v4/first-steps/quickstart.mdx)
- [packages/docs/v4/migrations/playwright.mdx](packages/docs/v4/migrations/playwright.mdx)

</details>



This section covers the technical architecture of model configuration and selection within Stagehand v4, including model config syntax, environment variable key management, baseURL overrides, per-operation model overrides, and custom LLM client integrations such as `AISdkClient` and custom generation functions.

Sources: [packages/docs/v4/first-steps/quickstart.mdx:57-63](), [packages/evals/lib/AISdkClientWrapped.ts:41-61]()

---

## Model Gateway and Automatic Selection

Stagehand integrates with the Browserbase Model Gateway to enable automatic server-side selection and routing of language models. 

### Resolution Rules

- **Omitted Model**: When no model configuration is supplied to `Stagehand.create()`, model selection is delegated dynamically to the server-side Model Gateway per operation (`act`, `extract`, `observe`).
- **Pinned Model without Key**: Providing a model name (e.g., `"openai/gpt-5.6-sol"`) without an explicit API key routes traffic through the Model Gateway while pinning execution to the specified model identifier.
- **Direct Provider Routing**: Supplying both a model name and an explicit `apiKey` bypasses the Model Gateway, routing requests directly to the target provider.
- **Custom Client**: Supplying a custom LLM client (such as `AISdkClient`) entirely bypasses the Model Gateway and default provider infrastructure.

Sources: [packages/docs/v4/first-steps/quickstart.mdx:57-63](), [packages/docs/v4/best-practices/deployments.mdx:61-68]()

### Diagram: Natural Language Space to Code Entity Space - Gateway vs Direct Routing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AutomaticRouting["Automatic Model Selection ('auto')"]
        PinnedGatewayRouting["Pinned Model via Gateway"]
        DirectAPIKeyRouting["Direct Provider API Routing"]
    end

    subgraph "CodeEntitySpace"
        StagehandCreate["Stagehand.create()"]
        ModelConfigObj["ModelConfig Object"]
        BrowserbaseConnect["browserbase.connect()"]
    end

    subgraph "InferenceExecutionSpace"
        ModelGateway["Browserbase Model Gateway"]
        ProviderAPI["Direct Provider API Endpoint"]
    end

    AutomaticRouting --> StagehandCreate
    PinnedGatewayRouting --> StagehandCreate
    DirectAPIKeyRouting --> StagehandCreate
    StagehandCreate --> ModelConfigObj
    ModelConfigObj -->|No API Key Provided| ModelGateway
    ModelConfigObj -->|Explicit API Key Present| ProviderAPI
    BrowserbaseConnect --> ModelGateway
```

Sources: [packages/docs/v4/best-practices/deployments.mdx:61-68](), [packages/docs/v4/first-steps/quickstart.mdx:57-63]()

---

## API Key and BaseURL Management

Stagehand automatically maps provider identifiers to standard environment variables when resolving credentials.

### Environment Variable Mapping

| Provider Identifier | Default Environment Variable |
| ------------------- | ---------------------------- |
| `openai`            | `OPENAI_API_KEY`             |
| `anthropic`         | `ANTHROPIC_API_KEY`          |
| `google`            | `GOOGLE_API_KEY`             |
| `xai`               | `XAI_API_KEY`                |

### Custom BaseURL Overrides

You can explicitly configure custom endpoints and base URLs via the `ModelConfig` definition when routing through enterprise proxies or custom gateways:

```typescript
const modelConfig = {
  modelName: "openai/gpt-4o",
  apiKey: process.env.OPENAI_API_KEY,
  baseURL: "https://gateway.internal.net/v1",
};
```

Sources: [packages/docs/v4/first-steps/quickstart.mdx:167-171]()

---

## Per-Operation Model Overrides

Stagehand supports overriding model configurations on a per-invocation basis for primitives such as `extract()` and `act()`. This allows executing lightweight operations with cost-effective models while routing complex reasoning or extraction steps to frontier models.

- Per-call options accept a `model` parameter that overrides the global session configuration.
- Additional execution parameters like `temperature` or `reasoningEffort` are passed downstream to the underlying provider client.

Sources: [packages/evals/lib/AISdkClientWrapped.ts:157-185]()

---

## Custom LLM Clients and `AISdkClient`

For advanced testing, evaluation, or integration with proprietary runtimes, Stagehand allows injecting custom LLM clients.

### TypeScript: `AISdkClientWrapped` and `AISdkClient`

In the TypeScript architecture, custom clients implement the `LLMClient` contract, wrapping Vercel AI SDK language models (`LanguageModelV2`). The `AISdkClientWrapped` class manages message serialization, prompt construction, and schema validation (`toJsonSchema`) before invoking generation functions.

```typescript
export class AISdkClientWrapped extends LLMClient {
  public type = "aisdk" as const;
  private model: LanguageModelV2;
  private logger?: (message: LogLine) => void;

  constructor({
    model,
    logger,
    clientOptions,
  }: {
    model: LanguageModelV2;
    logger?: (message: LogLine) => void;
    clientOptions?: ClientOptions;
  }) {
    super(model.modelId as AvailableModel);
    this.model = model;
    this.logger = logger;
    if (clientOptions) {
      this.clientOptions = clientOptions;
    }
  }
}
```

Sources: [packages/evals/lib/AISdkClientWrapped.ts:41-61]()

### Diagram: Natural Language Space to Code Entity Space - Client Injection Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CustomPromptExecution["Custom Prompt Execution Request"]
        StructuredExtractionRequest["Structured Extraction Request"]
    end

    subgraph "CodeEntitySpace"
        AISdkClientWrappedClass["AISdkClientWrapped Class"]
        LanguageModelV2Interface["LanguageModelV2 Interface"]
        CreateChatCompletionMethod["createChatCompletion() Method"]
    end

    subgraph "InferenceExecutionSpace"
        GenerateObjectAPI["ai.generateObject()"]
        GenerateTextAPI["ai.generateText()"]
        BraintrustWrapper["Braintrust wrapAISDK()"]
    end

    CustomPromptExecution --> AISdkClientWrappedClass
    StructuredExtractionRequest --> AISdkClientWrappedClass
    AISdkClientWrappedClass --> LanguageModelV2Interface
    AISdkClientWrappedClass --> CreateChatCompletionMethod
    CreateChatCompletionMethod --> GenerateObjectAPI
    CreateChatCompletionMethod --> GenerateTextAPI
    GenerateObjectAPI --> BraintrustWrapper
    GenerateTextAPI --> BraintrustWrapper
```

Sources: [packages/evals/lib/AISdkClientWrapped.ts:41-65](), [packages/evals/lib/AISdkClientWrapped.ts:148-186]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/README.md](packages/docs/README.md)
- [packages/docs/docs.json](packages/docs/docs.json)
- [packages/docs/tests/v3-openapi.test.ts](packages/docs/tests/v3-openapi.test.ts)
- [packages/docs/v3/openapi.json](packages/docs/v3/openapi.json)
- [packages/docs/v4/add-ons/fetch.mdx](packages/docs/v4/add-ons/fetch.mdx)
- [packages/docs/v4/add-ons/search.mdx](packages/docs/v4/add-ons/search.mdx)
- [packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx](packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx)
- [packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx](packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx)
- [packages/docs/v4/integrations/agent-frameworks/overview.mdx](packages/docs/v4/integrations/agent-frameworks/overview.mdx)
- [packages/docs/v4/integrations/applications/stripe.mdx](packages/docs/v4/integrations/applications/stripe.mdx)
- [packages/docs/v4/integrations/overview.mdx](packages/docs/v4/integrations/overview.mdx)
- [packages/integrations/README.md](packages/integrations/README.md)
- [packages/integrations/claude-code/README.md](packages/integrations/claude-code/README.md)
- [packages/integrations/codex/README.md](packages/integrations/codex/README.md)
- [packages/integrations/core/src/facade/config.ts](packages/integrations/core/src/facade/config.ts)
- [packages/integrations/crewai/README.md](packages/integrations/crewai/README.md)
- [packages/integrations/eve/README.md](packages/integrations/eve/README.md)
- [packages/integrations/mastra/README.md](packages/integrations/mastra/README.md)
- [packages/integrations/pi/README.md](packages/integrations/pi/README.md)
- [packages/integrations/vercel-ai/README.md](packages/integrations/vercel-ai/README.md)

</details>



The Stagehand Integrations layer provides adapters that expose a persistent, AI-powered browser to popular agent frameworks and coding assistants. Unlike standalone SDKs, these integrations typically follow a facade pattern, exposing a consistent high-level tool contract—namely, the tools `run`, `snapshot`, and `screenshot`. This allows agents or applications to interact with the browser via natural language instructions or structured actions while Stagehand handles the underlying browser session management and lifecycle [packages/integrations/README.md:1-8]().

---

## Integration Architecture and Tool Contract

Most Stagehand integrations build on a shared core located in `packages/integrations/core`. This core implements the facade pattern and manages an MCP (Model Context Protocol) server transport over stdio, offering a consistent bridge between agents and the persistent Stagehand browser runtime. All integrations support the same tool contract (`run`, `snapshot`, and `screenshot`), ensuring uniform capabilities regardless of the underlying agent framework or communication layer [packages/integrations/README.md:1-8]().

This high-level architecture bridges the "Natural Language Space" of agent models with code entities in the Stagehand codebase, and finally the browser execution environment:

```mermaid
%% Title: Integration Tool Execution Flow
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentModel"] -- "Natural Language Instruction" --> IntegrationAdapter["IntegrationAdapter"]
    end

    subgraph "CodeEntitySpace"
        IntegrationAdapter -- "JSON-RPC / MCP" --> StagehandFacadeTools["StagehandFacadeTools (packages/integrations/core/src/facade)"]
        StagehandFacadeTools -- "Stagehand.create()" --> StagehandInstance["StagehandInstance (Stagehand class)"]
        StagehandInstance -- "browserbase.launch()" --> BrowserbaseSession["BrowserbaseSession"]
        StagehandFacadeTools -- "run(code/actions)" --> ExtensionRuntime["ExtensionRuntime (Browser Extension Service Worker)"]
    end

    subgraph "BrowserExecutionSpace"
        ExtensionRuntime -- "executeScript" --> WebPage["WebPage (Page, Frame abstractions)"]
        WebPage -- "Accessibility Tree" --> ExtensionRuntime
    end
```
Sources: [packages/integrations/README.md:1-8]()

For in-depth details on the shared facade tools, stdio-server MCP transport, event logs, and browser-based facade tests, see [Integration Architecture and Tool Contract](#8.1).

---

## MCP Server Integration (Browserbase MCP)

The Browserbase MCP Server is a standalone process that implements the Model Context Protocol, exposing browser automation tools such as `navigate`, `act`, `observe`, `extract`, `start`, and `end` to MCP-compliant clients. This server supports transports over STDIO and Streamable HTTP, enabling flexible integration with agent frameworks that support MCP.

See [MCP Server Integration (Browserbase MCP)](#8.2) for more information.

Sources: [packages/integrations/README.md:1-24]()

---

## Claude Code and Codex Integrations

The Claude Code and Codex integrations (`packages/integrations/claude-code` and `packages/integrations/codex`) target developer-focused coding assistants. They embed the respective agents and expose the Stagehand facade tools over stdio MCP servers, typically configured through `.mcp.json` or `config.toml` files [packages/integrations/README.md:14-15]().

These integrations support the "code mode" workflow: the AI actively writes and executes Stagehand scripts in a persistent browser session. They allow fine-grained environment setup and model selection, with security boundaries ensuring agent credentials never reach the browser execution environment [packages/integrations/claude-code/README.md:57-63](), [packages/integrations/codex/README.md:61-68]().

See [Claude Code and Codex Integrations](#8.3) for entry point details (`agent.ts`), environment setup, and usage.

Sources: [packages/integrations/claude-code/README.md:1-63](), [packages/integrations/codex/README.md:1-68](), [packages/integrations/README.md:14-15]()

---

## Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)

Stagehand supports a variety of AI agent frameworks with tailored adapters:

- **CrewAI (Python):** Connects a Python CrewAI agent over MCP/stdin-stdout [packages/integrations/crewai/README.md:1-5]().
- **Mastra and Vercel AI SDK:** TypeScript-native integrations that invoke Stagehand facade tools over stdio MCP without per-framework tool code [packages/integrations/mastra/README.md:1-10](), [packages/integrations/vercel-ai/README.md:1-10]().
- **Eve:** A native in-process integration hosted inside the Eve framework process. It shares a durable Stagehand session directly without an MCP bridge, improving latency and isolation [packages/integrations/eve/README.md:1-6]().
- **Deep Agents:** Supports local MCP execution and managed deployment with native Python tools [packages/integrations/README.md:18]().
- **fx:** Provides MCP/stdio connections for coding agent usage [packages/integrations/README.md:20]().
- **Cursor:** Uses the MCP server integration underneath for browser control [packages/integrations/README.md:17]().

These integrations wrap the shared facade with lightweight framework-specific bindings, preserving tool contract parity while respecting each framework's runtime model.

See [Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)](#8.4) for setup and examples.

Sources: [packages/integrations/README.md:11-23](), [packages/integrations/eve/README.md:1-6](), [packages/integrations/crewai/README.md:1-5]()

---

## Pi Integration

Pi is a framework designed without built-in MCP support; instead, it registers tools directly as extension exports. The Pi integration package (`packages/integrations/pi`) exposes the Stagehand facade tools (`run`, `snapshot`, `screenshot`) natively in the Pi extension model with descriptions, validation, and agent guidance imported from the shared facade [packages/integrations/pi/README.md:1-6]().

Key points:
- No bridge process or MCP required [packages/integrations/pi/README.md:3]().
- Tools run isolated in the Stagehand browser extension’s service worker [packages/integrations/pi/README.md:42-45]().
- Browser session management is implicit and persistent [packages/integrations/pi/README.md:46-49]().

For detailed setup, usage, and extension registration, see [Pi Integration](#8.5).

Sources: [packages/integrations/pi/README.md:1-49]()

---

## Unified Configuration and Security Boundary

All Stagehand integrations share a unified environment-driven configuration schema to determine browser backend selection, session lifetime, and AI model parameters. The key environment variables controlling this setup include:

| Variable                     | Purpose                                                                                                          |
|------------------------------|------------------------------------------------------------------------------------------------------------------|
| `STAGEHAND_BROWSER`           | Selects browser backend: `"local"` for local Chrome or `"browserbase"` for managed cloud sessions [packages/integrations/core/src/facade/config.ts:18-20](). |
| `BROWSERBASE_API_KEY`         | Browserbase API key (required for `browserbase` sessions) [packages/integrations/core/src/facade/config.ts:27]().   |
| `BROWSERBASE_PROJECT_ID`      | Optional Browserbase project identifier [packages/integrations/core/src/facade/config.ts:28]().                    |
| `STAGEHAND_MODEL_NAME`        | Optional model used internally by methods within the facade server [packages/integrations/core/src/facade/config.ts:59](). |
| `STAGEHAND_MODEL_API_KEY`     | API key corresponding to `STAGEHAND_MODEL_NAME` [packages/integrations/core/src/facade/config.ts:60]().            |

This configuration is implemented in the shared facade core's config resolver (`packages/integrations/core/src/facade/config.ts`), which validates and derives correct launch and model parameters from the environment [packages/integrations/core/src/facade/config.ts:24-120]().

**Security Boundary:**

Since the `run` tool executes arbitrary model-authored JavaScript inside the Stagehand browser extension's service worker, the browser extension enforces sandboxing and isolation [packages/integrations/claude-code/README.md:57-63](). This design prevents execution in the host process and confines privileged browser capabilities to the disposable Browserbase cloud environment or the local Chrome instance [packages/integrations/codex/README.md:61-68]().

```mermaid
%% Title: Security Boundary Mapping
classDiagram
    class AgentHostProcess {
        +ANTHROPIC_API_KEY
        +OPENAI_API_KEY
        +OrchestrationLogic
    }
    class IntegrationFacade {
        +STAGEHAND_BROWSER
        +BROWSERBASE_API_KEY
    }
    class BrowserExtensionRuntime {
        <<Service Worker>>
        +run(code)
        +ExtensionPrivileges
    }

    AgentHostProcess --|> IntegrationFacade : "ForwardsConfig"
    IntegrationFacade --|> BrowserExtensionRuntime : "ExecutesSandboxedCode"
    BrowserExtensionRuntime ..> Browserbase : "IsolationBoundary"
```
Sources: [packages/integrations/core/src/facade/config.ts:24-120](), [packages/integrations/claude-code/README.md:57-63](), [packages/integrations/codex/README.md:61-68]()

Agent credentials (e.g. `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) remain in the host process or framework environment and are never forwarded into the browser runtime [packages/integrations/claude-code/README.md:57-63](). Only `STAGEHAND_*` and `BROWSERBASE_*` variables are shared with the child facade process, limiting attack surface and credential exposure [packages/integrations/codex/README.md:61-68]().

Sources: [packages/integrations/core/src/facade/config.ts:24-120](), [packages/integrations/claude-code/README.md:57-63](), [packages/integrations/codex/README.md:61-68]()

---

This page serves as the high-level hub for the Stagehand integrations ecosystem. Detailed implementation, examples, setup instructions, and API contract specifications are covered in dedicated child pages linked below:

- [Integration Architecture and Tool Contract](#8.1)
- [MCP Server Integration (Browserbase MCP)](#8.2)
- [Claude Code and Codex Integrations](#8.3)
- [Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)](#8.4)
- [Pi Integration](#8.5)

---

# Page: Integration Architecture and Tool Contract

# Integration Architecture and Tool Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/images/integrations/fx.png](packages/docs/images/integrations/fx.png)
- [packages/evals/core/tools/stagehandFacadeBridge.ts](packages/evals/core/tools/stagehandFacadeBridge.ts)
- [packages/evals/framework/cuaToolAdapter.ts](packages/evals/framework/cuaToolAdapter.ts)
- [packages/evals/tests/core/stagehand-facade-bridge.test.ts](packages/evals/tests/core/stagehand-facade-bridge.test.ts)
- [packages/evals/tests/framework/cuaToolAdapter.test.ts](packages/evals/tests/framework/cuaToolAdapter.test.ts)
- [packages/integrations/core/README.md](packages/integrations/core/README.md)
- [packages/integrations/core/integration/facade-frames.test.ts](packages/integrations/core/integration/facade-frames.test.ts)
- [packages/integrations/core/src/facade/contract.ts](packages/integrations/core/src/facade/contract.ts)
- [packages/integrations/core/src/facade/runtime.ts](packages/integrations/core/src/facade/runtime.ts)
- [packages/integrations/core/src/facade/screenshot-transport.ts](packages/integrations/core/src/facade/screenshot-transport.ts)
- [packages/integrations/core/src/facade/stdio-server.ts](packages/integrations/core/src/facade/stdio-server.ts)
- [packages/integrations/core/tests/facade-contract.test.ts](packages/integrations/core/tests/facade-contract.test.ts)
- [packages/integrations/core/tests/facade-screenshot-transport.test.ts](packages/integrations/core/tests/facade-screenshot-transport.test.ts)
- [packages/integrations/core/tests/facade-server.test.ts](packages/integrations/core/tests/facade-server.test.ts)
- [packages/integrations/core/tests/facade-tools.test.ts](packages/integrations/core/tests/facade-tools.test.ts)
- [packages/integrations/core/tests/fx-integration.test.ts](packages/integrations/core/tests/fx-integration.test.ts)
- [packages/integrations/core/tsconfig.json](packages/integrations/core/tsconfig.json)
- [packages/integrations/fx/AGENTS.md](packages/integrations/fx/AGENTS.md)
- [packages/sdk-ts/tests/cdpHeartbeat.test.ts](packages/sdk-ts/tests/cdpHeartbeat.test.ts)

</details>



## Purpose and Scope

Stagehand provides a shared integration architecture designed to expose a persistent browser instance to AI agent frameworks (e.g., CrewAI, Mastra, Vercel AI SDK, Claude Code, fx) [packages/integrations/core/README.md:1-6](). This architecture centers on a **Facade Pattern** implemented in `packages/integrations/core`, which abstracts complex Stagehand workflows into a simplified three-tool contract: `run`, `snapshot`, and `screenshot` [packages/integrations/core/src/facade/contract.ts:120-132]().

The integration architecture supports two primary communication pathways:
1. **Model Context Protocol (MCP) via STDIO**: Executed through the `stdio-server.ts` process, serving external frameworks with a MCP-compliant JSON-RPC interface [packages/integrations/core/src/facade/stdio-server.ts:1-11]().
2. **In-Process Facade Bindings (`StagehandFacadeTools`)**: Direct instantiation for TypeScript hosts needing local, synchronous interaction without the overhead of an MCP bridge [packages/integrations/core/src/facade/tools.ts]().

This page documents these components in full technical detail, explaining their implementation, key data flow, and the system's contract with consumers.

Sources:
- [packages/integrations/core/README.md:1-6]()
- [packages/integrations/core/src/facade/contract.ts:120-132]()
- [packages/integrations/core/src/facade/stdio-server.ts:1-11]()
- [packages/integrations/core/src/facade/tools.ts]()

---

## The Tool Contract and Schema Architecture

At its core, the integration exposes a triad of **tools** to the AI agent: `run`, `snapshot`, and `screenshot`. These form the minimal surface for all browser automation operations.

### Tools and Their Responsibilities

| Tool Name | Purpose | Key Behavior & Input Constraints |
|---|---|---|
| `snapshot` | Discovery | Captures the current page's compact accessibility tree, generating stable, hydrated element IDs (`xpathMap`) used for subsequent precise element referencing [packages/integrations/core/src/facade/contract.ts:51-52](). |
| `run` | Interaction | Accepts either:<br/>- a JavaScript `code` string to execute inside an async function with Playwright-shaped API bindings (`page`, `context`, `browser`) in scope, or<br/>- a list of structural `actions` referencing elements by hydrated snapshot IDs. Exactly one of these must be provided. Runtime validation enforces exclusivity [packages/integrations/core/src/facade/contract.ts:41-42, 64-102](). |
| `screenshot` | Inspection | Captures a screenshot of the active page, supporting options for `type` (png/jpeg), `quality`, and `fullPage`. Automatically compresses or downscales to respect transport size limits when necessary [packages/integrations/core/src/facade/contract.ts:61-62, 110-118](). |

### Wire Schema and Runtime Validation

The integration dual-writes its schema contract:

- The **wire contract** is hand-written JSON Schema literals used in MCP tool listing (`tools/list`) and agent prompting to ensure precise, stable interface expectations [packages/integrations/core/src/facade/contract.ts:3-14]().
- The **runtime contract** uses Zod schemas (`CodeModeRunInputSchema`, `SnapshotInputSchema`, `ScreenshotInputSchema`) to validate and parse incoming tool parameters strictly [packages/integrations/core/src/facade/contract.ts:15-18]().

This avoids drift between the wire interface provided to agents and the internal validation.

### Element ID Lifecycle and Errors

- Element IDs returned from `snapshot` are **ephemeral** and tied to the browser DOM state at capture time [packages/integrations/core/src/facade/contract.ts:51-52]().
- If the page navigates or DOM changes invalidate these IDs, attempts to act on stale IDs cause specific validation errors or bridge rejections [packages/evals/tests/framework/cuaToolAdapter.test.ts:25-52]().

Sources:
- [packages/integrations/core/src/facade/contract.ts:3-118]()
- [packages/evals/tests/framework/cuaToolAdapter.test.ts:25-52]()

---

## Facade Pattern and Code Execution

### Overview

The integration’s core logic is encapsulated in the `StagehandFacadeTools` class [packages/integrations/core/src/facade/tools.ts](), which wraps an active `Stagehand` instance, managing snapshots, runtime code execution, and reference hydration.

- For the `run` tool, if a `code` string is provided:
  - The code executes inside a **Playwright-compatible facade runtime** created by `createPlaywrightCompatRuntime` [packages/integrations/core/src/facade/runtime.ts:153-177]() within the extension service worker environment.
  - This ensures the agent's JavaScript interacts with ambient `page`, `context`, and `browser` objects with Playwright-shaped APIs [packages/integrations/core/src/facade/runtime.ts:139-151]().
- If `actions` are provided using snapshot element IDs, the commands are hydrated and executed in batch via `experimentalBatch` on the embedded Stagehand instance [packages/integrations/core/src/facade/tools.ts]().

The integration also supports configuring surface variants (such as `--surface=playwright` versus `--surface=legacy`) via command line arguments [packages/integrations/core/src/facade/contract.ts:140-153]().

### Execution Flow Diagram: Natural Language to Code Entity

Title: "ExecutionFlowFromNaturalLanguageToCodeEntities"

```mermaid
graph TD
    NaturalLanguageSpace["AgentPromptOrNaturalLanguage"] -->|calls JSON-RPC| MCPStdioServer["packages/integrations/core/src/facade/stdio-server.ts"]
    MCPStdioServer -->|validates input with| ContractSchema["packages/integrations/core/src/facade/contract.ts"]
    MCPStdioServer -->|dispatches to| StagehandFacadeTools["packages/integrations/core/src/facade/tools.ts"]
    StagehandFacadeTools -->|executes batch with| StagehandInstance["Stagehand.experimentalBatch()"]
    StagehandInstance -->|runs code in| RuntimeCreator["createPlaywrightCompatRuntime() (packages/integrations/core/src/facade/runtime.ts)"]
```

### Key Classes and Functions

- `StagehandFacadeTools` — Manages snapshots, scripting, screenshot, error handling, and telemetry reporting [packages/integrations/core/src/facade/tools.ts]().
- `createPlaywrightCompatRuntime` — Sets up a runtime in the extension service worker that exposes a Playwright-compatible API surface to agent script execution [packages/integrations/core/src/facade/runtime.ts:153-170]().
- `experimentalBatch` — Stagehand SDK mechanism enabling deterministic, batched JavaScript execution with full context isolation [packages/integrations/core/tests/facade-tools.test.ts:126-153]().

Sources:
- [packages/integrations/core/src/facade/contract.ts:140-153]()
- [packages/integrations/core/src/facade/runtime.ts:139-177]()
- [packages/integrations/core/src/facade/tools.ts]()
- [packages/integrations/core/tests/facade-tools.test.ts:126-153]()

---

## Stdio-Server MCP Transport

### Purpose

The executable `stdio-server.ts` implements a Model Context Protocol (MCP) server over STDIO streams, enabling external agent frameworks to invoke browser automation tools seamlessly [packages/integrations/core/src/facade/stdio-server.ts:1-11]().

### Lifecycle and Resource Management

- **Lazy Resource Allocation**: On startup, no browser or Stagehand session is created. Resources spawn only upon the first `tools/call` invocation, triggered inside the `ensureResources()` async function [packages/integrations/core/src/facade/stdio-server.ts:136-142]().
- **Flexible Browser Providers**: Based on environment configuration parsed via `stagehandFacadeConfigFromEnv()`, launches either local Chromium (`localBrowser.launch()`) or cloud-managed Browserbase sessions (`browserbase.launch()`) [packages/integrations/core/src/facade/stdio-server.ts:144-150]().
- **FacadeTools Binding**: Instantiates `StagehandFacadeTools` with event hooks for run report telemetry and session loss telemetry [packages/integrations/core/src/facade/stdio-server.ts:151-174]().

### Tool Handlers and Routing

- **`run`**: Parses validated input, delegates to facade tools `run` or `runActions` [packages/integrations/core/src/facade/stdio-server.ts:73-81]().
- **`snapshot`**: Executes facade snapshot capture [packages/integrations/core/src/facade/stdio-server.ts:82-86]().
- **`screenshot`**: Captures page screenshots with optional base64 size budget compression via `captureScreenshotWithinBase64Budget` [packages/integrations/core/src/facade/stdio-server.ts:87-113]().
- **`session_info`**: Internal tool for runner-side usage, reporting browser provider and session ID [packages/integrations/core/src/facade/stdio-server.ts:114-125]().

### MCP Request Flow Diagram

Title: "MCPRequestFlowToFacadeTools"

```mermaid
sequenceDiagram
    participant Agent as "AI Agent Framework"
    participant MCPServer as "packages/integrations/core/src/facade/stdio-server.ts"
    participant Config as "packages/integrations/core/src/facade/config.ts"
    participant Tools as "packages/integrations/core/src/facade/tools.ts"
    participant Browser as "StagehandBrowser Instance"

    Agent->>MCPServer: tools/call {name: "run|snapshot|screenshot", params}
    MCPServer->>Config: stagehandFacadeConfigFromEnv()
    MCPServer->>Browser: Launch & create Stagehand (if not ready)
    MCPServer->>Tools: run() / runActions() / snapshot() / screenshot()
    Tools-->>MCPServer: Tool execution results
    MCPServer-->>Agent: JSON-RPC response payload
```

Sources:
- [packages/integrations/core/src/facade/stdio-server.ts:1-196]()
- [packages/integrations/core/README.md:1-71]()

---

## Harness and Event-Log Contract

### Telemetry Reporting and Heartbeats

The facade emits detailed telemetry around each `run` batch and monitors connection health:

- **Run Reports**: `StagehandFacadeTools` streams reports via an `onRunReport` callback, logging execution stats prefixed with `stagehand_playwright_compat` to `stderr` [packages/integrations/core/src/facade/stdio-server.ts:153-155]().
- **Session Loss Telemetry**: Unhandled disconnections are reported via `onSessionLost` with `SESSION_LOST_TELEMETRY_PREFIX` containing sanitized metadata, session age, and timeout attributes [packages/integrations/core/src/facade/stdio-server.ts:161-174]().
- **CDP Heartbeats**: The underlying connection maintains health checks using `Browser.getVersion` requests governed by `STAGEHAND_CDP_HEARTBEAT_MS` [packages/sdk-ts/tests/cdpHeartbeat.test.ts:38-68]().

### Pi Integration Event Log Contract

The Pi integration harness and CUA tool adapters consume the facade's event streams and error types (such as `CuaFacadeSessionLostError` and `StagehandFacadeTimeoutError`) to maintain consistent evaluation state across agent frameworks [packages/evals/framework/cuaToolAdapter.ts:21-102]().

Sources:
- [packages/integrations/core/src/facade/stdio-server.ts:153-174]()
- [packages/sdk-ts/tests/cdpHeartbeat.test.ts:38-68]()
- [packages/evals/framework/cuaToolAdapter.ts:21-102]()

---

## Browser-Based Facade Tests

### Test Execution and Regression Checks

- Core facade tests are executed against a real Chrome instance with controlled static fixtures, verifying locator fidelity, shadow DOM traversal, and frame navigation [packages/integrations/core/integration/facade-frames.test.ts:18-146]().
- Local regression test commands for unit and browser suites are run via workspace filtering:

```sh
pnpm --filter @browserbasehq/stagehand-integrations test:unit
pnpm --filter @browserbasehq/stagehand-integrations test:browser
```

Sources:
- [packages/integrations/core/README.md:72-88]()
- [packages/integrations/core/integration/facade-frames.test.ts:18-146]()

---

## Configuration and Security Boundary

### Environment Variables and Configuration

The integration’s behavior is governed primarily by environment-driven configuration:

| Variable | Description | Default / Notes |
|---|---|---|
| `STAGEHAND_BROWSER` | Browser runtime type: `'browserbase'` or `'local'` | Auto-selected `'browserbase'` if `BROWSERBASE_API_KEY` present, else `'local'` [packages/integrations/core/README.md:17-19]() |
| `BROWSERBASE_API_KEY` | API key for Browserbase cloud sessions | Required if `STAGEHAND_BROWSER=browserbase` [packages/integrations/core/README.md:20]() |
| `STAGEHAND_BROWSERBASE_SESSION_TIMEOUT_SECONDS` | Session lifespan in seconds | Default `3600`, integer from `1` to `21600` [packages/integrations/core/README.md:21]() |
| `STAGEHAND_CDP_HEARTBEAT_MS` | CDP heartbeat interval in milliseconds | Default `20000` [packages/integrations/core/README.md:55-57]() |

### Security and Error Redaction

Errors returned to agent hosts are sanitized via `sanitizeErrorMessage()`, stripping private tokens and credentials before sending error strings back to standard error or logs [packages/integrations/core/src/facade/stdio-server.ts:13]().

Sources:
- [packages/integrations/core/README.md:17-70]()
- [packages/integrations/core/src/facade/stdio-server.ts:13]()

---

## References Summary Diagram: System Names to Code Entities

Title: "SystemNamesToCodeEntitiesArchitecture"

```mermaid
graph TD
    FacadeAgentSurface["FacadePatternSurface"] --> StagehandFacadeToolsClass["StagehandFacadeTools (packages/integrations/core/src/facade/tools.ts)"]
    StagehandFacadeToolsClass --> StagehandCoreInstance["Stagehand Instance (sdk-ts)"]
    StagehandCoreInstance --> RuntimeBuilder["createPlaywrightCompatRuntime (packages/integrations/core/src/facade/runtime.ts)"]

    MCPStdioService["MCPStdioServer (packages/integrations/core/src/facade/stdio-server.ts)"] --> StagehandFacadeToolsClass
    MCPStdioService --> ConfigLoaderEnv["stagehandFacadeConfigFromEnv (packages/integrations/core/src/facade/config.ts)"]

    StagehandFacadeToolsClass -.-> StderrTelemetryWriter["Telemetry Stream (onRunReport)"]
    StderrTelemetryWriter -.-> PiTrajectoryAdapter["PiTrajectoryAdapter (packages/evals/framework/cuaToolAdapter.ts)"]

    ExternalAgentClient["AIModelClient"] --> MCPStdioService
    ExternalAgentClient -->|In-Process| StagehandFacadeToolsClass
```

Sources:
- [packages/integrations/core/src/facade/tools.ts]()
- [packages/integrations/core/src/facade/runtime.ts:139-177]()
- [packages/integrations/core/src/facade/stdio-server.ts:1-196]()
- [packages/integrations/core/src/facade/config.ts]()
- [packages/evals/framework/cuaToolAdapter.ts:21-102]()

---

# Page: MCP Server Integration (Browserbase MCP)

# MCP Server Integration (Browserbase MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/README.md](packages/docs/README.md)
- [packages/docs/docs.json](packages/docs/docs.json)
- [packages/docs/tests/v3-openapi.test.ts](packages/docs/tests/v3-openapi.test.ts)
- [packages/docs/v2/configuration/browser.mdx](packages/docs/v2/configuration/browser.mdx)
- [packages/docs/v2/integrations/mcp/configuration.mdx](packages/docs/v2/integrations/mcp/configuration.mdx)
- [packages/docs/v2/integrations/mcp/introduction.mdx](packages/docs/v2/integrations/mcp/introduction.mdx)
- [packages/docs/v2/integrations/mcp/setup.mdx](packages/docs/v2/integrations/mcp/setup.mdx)
- [packages/docs/v2/integrations/mcp/tools.mdx](packages/docs/v2/integrations/mcp/tools.mdx)
- [packages/docs/v3/best-practices/agent-fallbacks.mdx](packages/docs/v3/best-practices/agent-fallbacks.mdx)
- [packages/docs/v3/best-practices/mcp-integrations.mdx](packages/docs/v3/best-practices/mcp-integrations.mdx)
- [packages/docs/v3/integrations/crew-ai/configuration.mdx](packages/docs/v3/integrations/crew-ai/configuration.mdx)
- [packages/docs/v3/integrations/langchain/configuration.mdx](packages/docs/v3/integrations/langchain/configuration.mdx)
- [packages/docs/v3/integrations/mcp/configuration.mdx](packages/docs/v3/integrations/mcp/configuration.mdx)
- [packages/docs/v3/integrations/mcp/introduction.mdx](packages/docs/v3/integrations/mcp/introduction.mdx)
- [packages/docs/v3/integrations/mcp/setup.mdx](packages/docs/v3/integrations/mcp/setup.mdx)
- [packages/docs/v3/integrations/mcp/tools.mdx](packages/docs/v3/integrations/mcp/tools.mdx)
- [packages/docs/v3/openapi.json](packages/docs/v3/openapi.json)
- [packages/docs/v4/add-ons/fetch.mdx](packages/docs/v4/add-ons/fetch.mdx)
- [packages/docs/v4/add-ons/search.mdx](packages/docs/v4/add-ons/search.mdx)
- [packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx](packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx)
- [packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx](packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx)
- [packages/docs/v4/integrations/agent-frameworks/overview.mdx](packages/docs/v4/integrations/agent-frameworks/overview.mdx)
- [packages/docs/v4/integrations/applications/stripe.mdx](packages/docs/v4/integrations/applications/stripe.mdx)
- [packages/docs/v4/integrations/overview.mdx](packages/docs/v4/integrations/overview.mdx)

</details>



## Purpose and Scope

The Browserbase MCP Server exposes Stagehand's AI-powered browser automation primitives (`act`, `extract`, `observe`, `navigate`) to any client supporting the **Model Context Protocol (MCP)**. This integration enables code assistants and AI agents (such as Cursor and Claude Desktop) to drive persistent Browserbase browser automation sessions using natural language commands and structured tool calls.

This page details the server architecture, available tools, transport methods, CLI configuration flags, and authentication mechanisms of the Browserbase MCP Server.

Sources: [packages/docs/v3/integrations/mcp/introduction.mdx:11-20](), [packages/docs/v3/integrations/mcp/setup.mdx:1-30]()

---

## Architecture and Data Flow

At its core, the MCP server wraps an instance of the Stagehand SDK configured to use the Browserbase browser environment. It manages an **active session state per transport connection**, allowing clients to perform browser automation in a persistent context across multiple tool invocations.

### Request Handling Flow

1. An MCP client sends a JSON-RPC request over either STDIO or HTTP.
2. The server transport layer receives the message and routes it to the tool dispatcher.
3. The tool dispatcher invokes the corresponding Stagehand SDK method for the requested tool.
4. The Stagehand instance performs the required browser operations in the active Browserbase session.
5. Results are serialized and returned as JSON-RPC responses.

### Natural Language to Code Entity Mapping

The following diagram illustrates the pathway from user natural language commands through the MCP client and server layers to the corresponding Stagehand SDK code entities and browser factory interactions, bridging Natural Language Space to Code Entity Space.

Title: Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd["UserPrompt: 'Click the login button'"]
        MCPClient["MCPClient (Cursor / Claude Desktop)"]
    end

    subgraph "Browserbase_MCP_Server"
        TransportLayer["TransportLayer (STDIO / SHTTP)"]
        ToolDispatcher["ToolDispatcher"]
        ActiveSession["TransportScopedActiveStagehandSession"]
    end

    subgraph "Code_Entity_Space"
        StagehandClass["Stagehand"]
        BrowserbaseFactory["browserbase.launch() / connect()"]
        ActCmd["stagehand.act()"]
        ObserveCmd["stagehand.observe()"]
        ExtractCmd["stagehand.extract()"]
        NavigateCmd["stagehand.goto()"]
    end

    UserCmd --> MCPClient
    MCPClient -->|JSON-RPC Request| TransportLayer
    TransportLayer --> ToolDispatcher
    ToolDispatcher --> ActiveSession
    ActiveSession --> StagehandClass
    StagehandClass --> BrowserbaseFactory
    ToolDispatcher -->|start| BrowserbaseFactory
    ToolDispatcher -->|navigate| NavigateCmd
    ToolDispatcher -->|act| ActCmd
    ToolDispatcher -->|observe| ObserveCmd
    ToolDispatcher -->|extract| ExtractCmd
```

Sources: [packages/docs/v3/integrations/mcp/introduction.mdx:11-20](), [packages/docs/v3/integrations/mcp/tools.mdx:11-15]()

---

## Available Tools

The Browserbase MCP Server exposes specialized MCP tools that map directly to the Stagehand browser automation primitives and session lifecycle operations. These tools maintain a transport-scoped active session, allowing commands from MCP clients to interact with the correct Browserbase session.

| Tool Name | Description | Key Parameters / Response |
|-----------|-------------|---------------------------|
| `start` | Creates a new Browserbase session or attaches to an existing one, setting it as active for the transport connection. Manages session lifecycle. | Input: `sessionId` (optional, string) to attach; Output: `sessionId` (string) active session ID |
| `end` | Closes the active Browserbase session for the transport connection, freeing resources. | No parameters |
| `navigate` | Navigates the active browser to a specified URL. | Input: `url` (required, string) |
| `act` | Performs a natural language web action (such as clicking, typing) on the active page. | Input: `action` (required, string describing user intent) |
| `observe` | Finds actionable elements or page features matching instructions, useful for planning actions. | Input: `instruction` (required, string) |
| `extract` | Extracts structured data based on optional instructions or schema-aware queries from the page. | Input: `instruction` (optional, string) |

Each tool call routes through the Stagehand SDK method that performs the automation. For example, `act` calls `stagehand.act()` with the specified natural language action.

Sources: [packages/docs/v3/integrations/mcp/tools.mdx:11-71](), [packages/docs/v3/integrations/mcp/setup.mdx:76-127]()

---

## Configuration and CLI Flags

When running the Browserbase MCP Server locally (e.g., via `npx @browserbasehq/mcp`), various command-line flags customize session parameters. For hosted Streamable HTTP deployments, configuration options correspond to HTTP query parameters.

### Supported CLI Flags

| Flag | Description | Default Value |
|-------|-------------|---------------|
| `--proxies` | Enable Browserbase residential proxies for IP rotation and geographic testing. | `false` |
| `--verified` | Enable Browserbase Verified Identity for sessions (Scale Plan feature). | `false` |
| `--keepAlive` | Enable Browserbase session persistence beyond default expiration. | `false` |
| `--contextId <contextId>` | Use specific Browserbase persistent browser context ID for session reuse. | N/A |
| `--persist [boolean]` | Whether to persist changes back to Browserbase context (e.g., cookies). Default is `true`. | `true` |
| `--port <port>` | Network port to bind server for HTTP/SHTTP transport. | N/A |
| `--host <host>` | Hostname or IP address to bind the server. Default is `localhost`. | `localhost` |
| `--browserWidth <width>` | Viewport width of the headless browser. | `1024` |
| `--browserHeight <height>` | Viewport height of the headless browser. | `768` |
| `--modelName <model>` | The LLM model identifier used for semantic operations in Stagehand. Default is `google/gemini-2.5-flash-lite`. | `google/gemini-2.5-flash-lite` |
| `--modelApiKey <key>` | API key for custom LLM providers (required when `modelName` is non-default). | N/A |
| `--experimental` | Enables experimental features and API behaviors. | `false` |

Sources: [packages/docs/v3/integrations/mcp/configuration.mdx:27-45](), [packages/docs/v3/integrations/mcp/setup.mdx:128-148]()

---

## Authentication

### Authentication for Hosted Streamable HTTP

When using the remote hosted MCP endpoint (`https://mcp.browserbase.com/mcp`), authentication requires clients to include a valid Browserbase API key in one of the following ways:

- **Preferred**: HTTP `Authorization` header with value `Authorization: Bearer YOUR_BROWSERBASE_API_KEY` [packages/docs/v3/integrations/mcp/setup.mdx:46-53]()
- **Alternative**: Custom HTTP header `x-bb-api-key: YOUR_BROWSERBASE_API_KEY` [packages/docs/v3/integrations/mcp/setup.mdx:54-57]()
- **Legacy Query Parameter** (deprecated): `?browserbaseApiKey=YOUR_BROWSERBASE_API_KEY` [packages/docs/v3/integrations/mcp/setup.mdx:58-60]()

### Authentication for Local STDIO

For local execution started as a subprocess (e.g., `npx @browserbasehq/mcp`), authentication is handled by setting environment variables `BROWSERBASE_API_KEY` and optional `GEMINI_API_KEY`, which are read by the server process on startup [packages/docs/v3/integrations/mcp/configuration.mdx:19-25]().

### Authentication Data Flow

Title: Authentication Data Flow

```mermaid
graph LR
    subgraph "Hosted_Streamable_HTTP"
        HeaderAuth1["Authorization: Bearer BROWSERBASE_API_KEY"]
        HeaderAuth2["x-bb-api-key: BROWSERBASE_API_KEY"]
        QueryFallback["?browserbaseApiKey=API_KEY"]
        HostedServer["https://mcp.browserbase.com/mcp"]
    end

    subgraph "Local_STDIO"
        EnvVars["Env: BROWSERBASE_API_KEY, GEMINI_API_KEY"]
        LocalProc["LocalMCPServerProcess"]
    end

    HeaderAuth1 --> HostedServer
    HeaderAuth2 --> HostedServer
    QueryFallback -->|LegacyFallback| HostedServer
    EnvVars --> LocalProc
```

Sources: [packages/docs/v3/integrations/mcp/setup.mdx:46-60](), [packages/docs/v3/integrations/mcp/configuration.mdx:19-25]()

---

## Connection Transport Methods

The Browserbase MCP Server supports two primary transport mechanisms:

1. **Streamable HTTP (SHTTP)**: Hosted on Browserbase infrastructure at `https://mcp.browserbase.com/mcp`, implementing the official MCP Streamable HTTP spec [packages/docs/v3/integrations/mcp/setup.mdx:16-30]().
2. **STDIO (Local Process)**: Runs locally as a subprocess via `npx @browserbasehq/mcp` using standard input/output JSON-RPC communication [packages/docs/v3/integrations/mcp/setup.mdx:181-188]().

### End-to-End Pipeline Diagram

Title: End-to-End Pipeline From MCP Client to Stagehand SDK

```mermaid
flowchart LR
    MCPClient["MCPClient"]
    stdioTransport["StdioServerTransport"]
    httpTransport["StreamableHttpTransport"]
    mcpServer["BrowserbaseMCPServer"]
    stagehand["Stagehand"]
    browserbase["BrowserbaseCloudSession"]

    MCPClient -->|JSON-RPC| stdioTransport
    MCPClient -->|HTTP/JSON| httpTransport

    stdioTransport --> mcpServer
    httpTransport --> mcpServer

    mcpServer --> stagehand
    stagehand --> browserbase
```

Sources: [packages/docs/v3/integrations/mcp/introduction.mdx:11-20](), [packages/docs/v3/integrations/mcp/tools.mdx:11-15](), [packages/docs/v3/integrations/mcp/setup.mdx:16-30]()

---

# References

- Browserbase MCP Server Introduction: [packages/docs/v3/integrations/mcp/introduction.mdx]()  
- Browserbase MCP Server Setup & Authentication: [packages/docs/v3/integrations/mcp/setup.mdx]()  
- Browserbase MCP Server Tools: [packages/docs/v3/integrations/mcp/tools.mdx]()  
- Browserbase MCP Server Configuration & CLI Flags: [packages/docs/v3/integrations/mcp/configuration.mdx]()

---

# Page: Claude Code and Codex Integrations

# Claude Code and Codex Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/integrations/claude-agent-sdk/src/session.ts](packages/integrations/claude-agent-sdk/src/session.ts)
- [packages/integrations/claude-agent-sdk/tests/session.test.ts](packages/integrations/claude-agent-sdk/tests/session.test.ts)
- [packages/integrations/claude-code/.mcp.json](packages/integrations/claude-code/.mcp.json)
- [packages/integrations/claude-code/tests/agent.test.ts](packages/integrations/claude-code/tests/agent.test.ts)
- [packages/integrations/claude-code/tsconfig.json](packages/integrations/claude-code/tsconfig.json)
- [packages/integrations/claude-code/vitest.config.ts](packages/integrations/claude-code/vitest.config.ts)
- [packages/integrations/codex/config.toml](packages/integrations/codex/config.toml)
- [packages/integrations/codex/tests/agent.test.ts](packages/integrations/codex/tests/agent.test.ts)
- [packages/integrations/codex/tsconfig.json](packages/integrations/codex/tsconfig.json)
- [packages/integrations/codex/vitest.config.ts](packages/integrations/codex/vitest.config.ts)
- [packages/integrations/deepagents-sdk/tests/session.test.ts](packages/integrations/deepagents-sdk/tests/session.test.ts)
- [packages/integrations/mastra-sdk/tests/session.test.ts](packages/integrations/mastra-sdk/tests/session.test.ts)

</details>



## Purpose and Scope

This page details the integration packages for **Claude Code** (`@browserbasehq/stagehand-integrations-claude-agent-sdk` and `@browserbasehq/stagehand-integrations-example-claude-code-facade`) and **OpenAI Codex** (`@browserbasehq/stagehand-integrations-codex-sdk` and `@browserbasehq/stagehand-integrations-example-codex-facade`). These packages empower advanced language agents to author, manage, and execute browser automation scripts via Model Context Protocol (MCP) servers using stdio transports, leveraging Stagehand's multi-language SDK primitives and facade tools.

---

## Integration Architecture and Components

Stagehand separates the interface and environment integration layers from core browser automation by supplying specialized wrapper SDKs and facade entry points. These layers standardize session management, token usage tracking, tool permission policies, and secure MCP server spawning.

| Component | Path | Description |
| :--- | :--- | :--- |
| **Claude Agent Session** | `packages/integrations/claude-agent-sdk/src/session.ts` [1-190]() | Manages queries to `@anthropic-ai/claude-agent-sdk`, enforcing allowed tools, system prompts, and token usage. |
| **Claude Facade Entry** | `packages/integrations/claude-code/src/agent.ts` [1-70]() | Initializes Claude agent session with tool control and MCP server environment via `stdio-server`. |
| **Codex Facade Entry** | `packages/integrations/codex/src/agent.ts` [1-117]() | Configures Codex thread execution with sandbox and approval policies, spawning MCP `stdio-server`. |
| **Codex SDK Package.json** | `packages/integrations/codex-sdk/package.json` [1-35]() | Defines workspace dependencies and entry exports for the Codex SDK harness adapter. |
| **Claude SDK Package.json** | `packages/integrations/claude-agent-sdk/package.json` [1-36]() | Defines workspace dependencies and export boundaries for the Claude Agent SDK harness adapter. |

Sources:
[packages/integrations/claude-agent-sdk/src/session.ts:1-190](),
[packages/integrations/claude-code/src/agent.ts:1-70](),
[packages/integrations/codex/src/agent.ts:1-116](),
[packages/integrations/codex-sdk/package.json:1-35](),
[packages/integrations/claude-agent-sdk/package.json:1-36]()

---

## Data Flow and Execution Pipeline

The following diagram bridges the **Natural Language Space** to the **Code Entity Space**, mapping high-level instructions to concrete functions and modules (`runClaudeAgentSession`, `buildCodexConfig`, `stdio-server`, and Stagehand facade tools).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInstruction["User Instruction\n(e.g., CLI argument string)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ClaudeAgentEntry["packages/integrations/claude-code/src/agent.ts"]
        CodexAgentEntry["packages/integrations/codex/src/agent.ts"]
        ClaudeSession["runClaudeAgentSession()\npackages/integrations/claude-agent-sdk/src/session.ts"]
        CodexSession["runCodexSession()\npackages/integrations/codex-sdk/src/session.ts"]
        StdioServer["packages/integrations/facade/stdio-server\n(MCP Stdio Transport)"]
        FacadeTools["StagehandFacadeTools\n(Browser Automation Facade)"]
    end

    UserInstruction -->|CLI arguments| ClaudeAgentEntry
    UserInstruction -->|CLI arguments| CodexAgentEntry
    ClaudeAgentEntry -->|Invokes| ClaudeSession
    CodexAgentEntry -->|Spawns via config| CodexSession
    ClaudeSession -->|MCP query stdio| StdioServer
    CodexSession -->|MCP query stdio| StdioServer
    StdioServer -->|Executes tools| FacadeTools
```

Sources:
[packages/integrations/claude-agent-sdk/src/session.ts:74-167](),
[packages/integrations/codex/src/agent.ts:1-116](),
[packages/integrations/claude-code/src/agent.ts:1-70]()

---

## Claude Code Integration

The Claude Code integration package orchestrates running Claude’s coding assistant with tightly controlled tool access and MCP environment injection.

### Agent Entry Point (`agent.ts`)

The Claude facade entry point processes CLI arguments into a prompt, validates the environment, and calls `runClaudeAgentSession()` [packages/integrations/claude-agent-sdk/src/session.ts:74-167](). It restricts tool execution to approved Stagehand MCP tools and logs structured diagnostics for any abnormal terminations.

### Session Implementation (`session.ts`)

`runClaudeAgentSession()` handles asynchronous iteration over queries returned by `@anthropic-ai/claude-agent-sdk`:
- Enforces explicit `allowedTools` policies to prevent unauthorized web access [packages/integrations/claude-agent-sdk/src/session.ts:104-118]().
- Normalizes model name prefixes using `normalizeClaudeModel()` [packages/integrations/claude-agent-sdk/src/session.ts:70-72]().
- Tracks token usage via `extractClaudeCodeTokenUsage()` [packages/integrations/claude-agent-sdk/src/session.ts:164]() and classifies failure subtypes such as `error_max_turns` [packages/integrations/claude-agent-sdk/tests/session.test.ts:46-61]().

Sources:
[packages/integrations/claude-agent-sdk/src/session.ts:1-190](),
[packages/integrations/claude-code/package.json:1-24](),
[packages/integrations/claude-agent-sdk/tests/session.test.ts:1-214]()

---

## OpenAI Codex Integration

The OpenAI Codex integration package manages Codex thread lifecycles, sandboxing, and approval policies for executing browser automation tasks.

### Agent Entry Point (`agent.ts`)

The Codex facade entry point (`packages/integrations/codex/src/agent.ts` [1-117]()) performs the following steps:
1. Parses instructions from `process.argv` [packages/integrations/codex/src/agent.ts:48-51]().
2. Establishes a temporary workspace directory using `fs.mkdtemp()` [packages/integrations/codex/src/agent.ts:53]().
3. Configures MCP servers via `buildCodexConfig()` with explicit tool timeouts (`startup_timeout_sec: 60`, `tool_timeout_sec: 300`) to accommodate browser launch durations [packages/integrations/codex/src/agent.ts:17-40]().
4. Executes the session with `runCodexSession()` under a `read-only` sandbox mode and `on-failure` approval policy [packages/integrations/codex/src/agent.ts:67-87]().

Sources:
[packages/integrations/codex/src/agent.ts:1-116](),
[packages/integrations/codex/package.json:1-24]()

---

## Environment Security and Allowlisted Provisioning

To prevent secret leakage across subprocess boundaries, both Claude Code and Codex harnesses filter host environment variables through `buildAllowlistedEnv()` before passing them to MCP server processes.

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        HostEnv["process.env\n(Host Environment)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AllowlistFn["buildAllowlistedEnv()\npackages/integrations/harness"]
        CleanEnv["Allowlisted Environment Variables"]
        StdioServer["stdio-server.ts\n(MCP Transport Server)"]
        FacadeTools["StagehandFacadeTools"]
    end

    HostEnv --> AllowlistFn
    AllowlistFn --> CleanEnv
    CleanEnv --> StdioServer
    StdioServer -->|RPC Tool Calls| FacadeTools
```

Sources:
[packages/integrations/codex/src/agent.ts:32](),
[packages/integrations/claude-code/src/agent.ts:1-70]()

---

# Page: Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)

# Framework Integrations (CrewAI, Mastra, Vercel AI SDK, Eve, Deep Agents, fx, Cursor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/integrations/codex-sdk/src/session.ts](packages/integrations/codex-sdk/src/session.ts)
- [packages/integrations/codex-sdk/tests/session.test.ts](packages/integrations/codex-sdk/tests/session.test.ts)
- [packages/integrations/crewai/pyproject.toml](packages/integrations/crewai/pyproject.toml)
- [packages/integrations/crewai/uv.lock](packages/integrations/crewai/uv.lock)
- [packages/integrations/deepagents-sdk/src/session.ts](packages/integrations/deepagents-sdk/src/session.ts)
- [packages/integrations/deepagents/examples/local/pyproject.toml](packages/integrations/deepagents/examples/local/pyproject.toml)
- [packages/integrations/deepagents/examples/local/uv.lock](packages/integrations/deepagents/examples/local/uv.lock)
- [packages/integrations/deepagents/examples/managed/pyproject.toml](packages/integrations/deepagents/examples/managed/pyproject.toml)
- [packages/integrations/deepagents/examples/managed/uv.lock](packages/integrations/deepagents/examples/managed/uv.lock)
- [packages/integrations/deepagents/runner/pyproject.toml](packages/integrations/deepagents/runner/pyproject.toml)
- [packages/integrations/deepagents/runner/run_eval.py](packages/integrations/deepagents/runner/run_eval.py)
- [packages/integrations/deepagents/runner/tests/test_run_eval.py](packages/integrations/deepagents/runner/tests/test_run_eval.py)
- [packages/integrations/deepagents/runner/tests/test_watchdogs.py](packages/integrations/deepagents/runner/tests/test_watchdogs.py)
- [packages/integrations/deepagents/runner/uv.lock](packages/integrations/deepagents/runner/uv.lock)
- [packages/integrations/eve-sdk/src/session.ts](packages/integrations/eve-sdk/src/session.ts)
- [packages/integrations/eve-sdk/tests/session.test.ts](packages/integrations/eve-sdk/tests/session.test.ts)
- [packages/integrations/fx-sdk/src/session.ts](packages/integrations/fx-sdk/src/session.ts)
- [packages/integrations/fx-sdk/tests/session.test.ts](packages/integrations/fx-sdk/tests/session.test.ts)
- [packages/integrations/fx/README.md](packages/integrations/fx/README.md)
- [packages/integrations/fx/mcp.json](packages/integrations/fx/mcp.json)
- [packages/integrations/fx/skills/stagehand-facade/SKILL.md](packages/integrations/fx/skills/stagehand-facade/SKILL.md)
- [packages/integrations/mastra-sdk/src/session.ts](packages/integrations/mastra-sdk/src/session.ts)
- [packages/integrations/mastra/src/agent.ts](packages/integrations/mastra/src/agent.ts)
- [packages/integrations/mastra/src/client.ts](packages/integrations/mastra/src/client.ts)
- [packages/integrations/mastra/tests/client.test.ts](packages/integrations/mastra/tests/client.test.ts)
- [packages/integrations/mastra/tsconfig.json](packages/integrations/mastra/tsconfig.json)
- [packages/integrations/mastra/vitest.config.ts](packages/integrations/mastra/vitest.config.ts)
- [packages/integrations/pi-sdk/src/session.ts](packages/integrations/pi-sdk/src/session.ts)
- [packages/integrations/pi-sdk/tests/session.test.ts](packages/integrations/pi-sdk/tests/session.test.ts)
- [packages/integrations/vercel-ai/src/agent.ts](packages/integrations/vercel-ai/src/agent.ts)
- [packages/integrations/vercel-ai/src/client.ts](packages/integrations/vercel-ai/src/client.ts)
- [packages/integrations/vercel-ai/tests/client.test.ts](packages/integrations/vercel-ai/tests/client.test.ts)
- [packages/integrations/vercel-ai/tsconfig.json](packages/integrations/vercel-ai/tsconfig.json)
- [packages/integrations/vercel-ai/vitest.config.ts](packages/integrations/vercel-ai/vitest.config.ts)

</details>



This page details the framework-specific integration packages that expose a persistent Stagehand browser session to various AI agent frameworks. These integrations enable external agents to control Stagehand-powered browser automation using a consistent set of AI-driven tools (`act`, `extract`, `observe`), typically surfaced as a standard set of facade tools via the Model Context Protocol (MCP) or native bindings.

---

## Integration Architecture

Stagehand integrations are built around a **Facade Pattern** where a shared core facade implements a canonical tool interface to Stagehand's AI-augmented browser automation. This facade usually runs as a persistent MCP server, accessible over STDIO or other stream transports. This design ensures that the browser state (cookies, session, tabs, DOM) persists across multiple agent turns, which is crucial for coherent multi-step agent workflows.

### Common Tool Contract

All integrations expose primary tools wrapping Stagehand's AI primitives:

| Tool Name  | Purpose                                              |
|------------|-----------------------------------------------------|
| `run`      | Execute model-author code or Stagehand instructions for browser automation. [packages/integrations/codex-sdk/tests/session.test.ts:42-81]() |
| `snapshot` | Extract structured accessibility trees or simplified DOM to discover actionable elements. [packages/integrations/codex-sdk/tests/session.test.ts:83-110]() |
| `screenshot` | Capture rendered page view for visual confirmation or analysis. [packages/integrations/mastra-sdk/src/session.ts:1-60]() |

These tools adhere to a canonical input/output contract, governed by JSON schemas and shared instructions to maintain integration parity across language boundaries.

### System Data Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AGENT["AI_Agent_CrewAI_Mastra_Vercel_fx_DeepAgents_Eve"]
        GOAL["Natural_Language_Task_Open_Example_And_Report"]
    end

    subgraph "CodeEntitySpace"
        FACADE_TOOLS["StagehandFacadeTools_packages_integrations_core"]
        STDIO_SERVER["stdio_server_mjs_Facade_MCP_Server"]
        SDK["BrowserbasehqStagehand_SDK_Layer"]
        BROWSER["StagehandBrowser_Playwright_Page"]
    end

    AGENT -- "1. Calls Tool (run/snapshot/screenshot)" --> FACADE_TOOLS
    FACADE_TOOLS -- "2. JSON-RPC Requests" --> STDIO_SERVER
    STDIO_SERVER -- "3. Invokes SDK APIs" --> SDK
    SDK -- "4. Controls Browser (Act, Extract, Observe)" --> BROWSER
    BROWSER -- "5. Returns Results" --> AGENT
```

Sources: [packages/integrations/eve-sdk/src/session.ts:76-202](), [packages/integrations/codex-sdk/tests/session.test.ts:42-110]()

---

## Framework Specifics

### CrewAI (Python)

The CrewAI integration wraps the Stagehand facade MCP server for Python-based AI agents using `uv` for process management and a text-based tool loop.

- **Connection:** MCP over STDIO with a single persistent session during the run lifecycle. [packages/integrations/crewai/pyproject.toml:1-13]()
- **Screenshot Handling:** Screenshots are saved to temporary files; paths are returned for agent consumption. [packages/integrations/crewai/pyproject.toml:5-12]()
- **Setup:** Requires Node.js 24+, pnpm ^11.10.0, Python 3.11-3.13, and `uv`. The example agent defaults to OpenAI models and reads from `OPENAI_API_KEY`. [packages/integrations/crewai/pyproject.toml:1-13](), [packages/integrations/crewai/uv.lock:1-15]()
- **Configuration:** Controlled via environment variables such as `STAGEHAND_BROWSER`, `BROWSERBASE_API_KEY`, `STAGEHAND_MODEL_NAME`, and `STAGEHAND_MODEL_API_KEY`. [packages/integrations/crewai/pyproject.toml:1-16]()

Sources: [packages/integrations/crewai/pyproject.toml:1-16](), [packages/integrations/crewai/uv.lock:1-15]()

---

### Mastra

Mastra uses MCP-over-STDIO to maintain a persistent session with the Stagehand facade server during the agent's operation [packages/integrations/mastra-sdk/src/session.ts:18-73]().

- **Client Initialization:** Functions `createAgent` and `createMcpClient` in `packages/integrations/mastra-sdk/src/session.ts` configure agents and attach MCP tools [packages/integrations/mastra-sdk/src/session.ts:46-60]().
- **Model Resolution:** `normalizeMastraModel()` and `resolveMastraModel()` route first-party models through native `@ai-sdk` providers rather than the Mastra gateway when API keys are present [packages/integrations/mastra-sdk/src/session.ts:134-180]().
- **Environment Setup:** Uses allowlisted environment configuration to propagate safe variables, avoiding credential leaks. [packages/integrations/mastra-sdk/src/session.ts:18-25]()

Sources: [packages/integrations/mastra-sdk/src/session.ts:18-180]()

---

### Vercel AI SDK

The Vercel AI SDK integration connects to the Stagehand facade via an MCP client over STDIO, ensuring a persistent browser session [packages/integrations/mastra-sdk/src/session.ts:38-45]().

- **Client Initialization:** Spawns the facade server as a subprocess and establishes the MCP connection. [packages/integrations/mastra-sdk/src/session.ts:46-59]()
- **Environment Handling:** Passes only safe variables (`STAGEHAND_*`, `BROWSERBASE_*`) to the child process. [packages/integrations/mastra-sdk/src/session.ts:18-25]()

Sources: [packages/integrations/mastra-sdk/src/session.ts:38-60]()

---

### Eve

Eve integration is a native in-process binding that avoids external processes by employing a shared session manager to handle the persistent browser [packages/integrations/eve-sdk/src/session.ts:180-202]().

- **Implementation:** Implements `run`, `snapshot`, and `screenshot` as native tools directly invoking Stagehand APIs without requiring an external MCP server for local runs [packages/integrations/eve-sdk/src/session.ts:76-88]().
- **Dev Server Startup:** `startEveDevServer()` spawns the Eve development binary with configurable timeouts and output line buffering [packages/integrations/eve-sdk/src/session.ts:101-178]().

Sources: [packages/integrations/eve-sdk/src/session.ts:76-202]()

---

### Deep Agents

Deep Agents integrates by running either locally or in managed environments with shared tool contracts, using Python [packages/integrations/deepagents/runner/run_eval.py:76-111]().

- **Local Pattern:** Uses MCP-over-STDIO to connect a Python client to the Node.js facade. The runner script `run_eval.py` orchestrates sessions, event streaming, watchdog timeouts, and usage aggregation via `RunnerConfig` [packages/integrations/deepagents/runner/run_eval.py:46-179]().
- **Watchdogs:** `INACTIVITY_TIMEOUT_S` and `WALL_TIMEOUT_S` prevent stalled model or MCP calls from hanging execution indefinitely [packages/integrations/deepagents/runner/run_eval.py:34-56]().

Sources: [packages/integrations/deepagents/runner/run_eval.py:34-179]()

---

### fx

fx integrates Stagehand by consuming the shared facade MCP server with zero additional integration code, using `resolveFxBin()` and `normalizeFxModel()` helpers [packages/integrations/fx-sdk/src/session.ts:140-157]().

- **MCP Configuration:** Specified via JSON configurations mapping the facade server start command and parameters.
- **Tools:** Named to interact cleanly with `FxSessionResult` event streams and tool execution logs [packages/integrations/fx-sdk/src/session.ts:83-93]().

Sources: [packages/integrations/fx-sdk/src/session.ts:83-157]()

---

### Cursor

Cursor integration follows similar patterns to fx and other MCP-based integrations with framework-specific SDK clients for service interaction.

Sources: [packages/integrations/mastra-sdk/src/session.ts:46-60]()

---

### Claude Code and Codex

Claude Code and Codex AI integrations exist as separate SDK session packages that manage model-specific session lifecycles, error classification, and usage reporting [packages/integrations/codex-sdk/src/session.ts:141-170]().

- **Model Normalization:** `normalizeCodexModel()` handles prefix mapping (e.g., `codex/default` to `gpt-5.4-mini`) [packages/integrations/codex-sdk/src/session.ts:112-115]().
- **Session Control:** `runCodexSession()` streams thread events, manages token usage tracking, and enforces tool-step budgets [packages/integrations/codex-sdk/src/session.ts:141-200]().
- **Sandbox Modes:** Validates sandbox modes (`read-only`, `workspace-write`, `danger-full-access`) and approval policies [packages/integrations/codex-sdk/src/session.ts:117-139]().

Sources: [packages/integrations/codex-sdk/src/session.ts:1-200]()

---

### Pi SDK

The Pi SDK integration manages agent sessions via `@earendil-works/pi-coding-agent` [packages/integrations/pi-sdk/src/session.ts:89-102]().

- **Session Creation:** `loadPiSdk()` initializes runtimes, resolves CLI models via `normalizePiModel()`, configures resource loaders, and creates agent sessions [packages/integrations/pi-sdk/src/session.ts:91-167]().
- **Session Execution:** `runPiSession()` subscribes to event streams, tracks turns and token usage, and handles tool execution results [packages/integrations/pi-sdk/src/session.ts:174-192]().

Sources: [packages/integrations/pi-sdk/src/session.ts:1-192]()

### Framework Bridge: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["User_Prompt_Complete_Checkout_Workflow"]
        MODEL_PLAN["AI_Model_Reasoning_Plan"]
    end

    subgraph "CodeEntitySpace"
        DEEP_RUN["run_eval_py_run"]
        CODEX_SESSION["session_ts_runCodexSession"]
        MASTRA_CLIENT["session_ts_resolveMastraModel"]
        EVE_SERVER["session_ts_startEveDevServer"]
    end

    PROMPT -- "Executed by" --> MODEL_PLAN
    MODEL_PLAN -- "Python Deep Agents" --> DEEP_RUN
    MODEL_PLAN -- "Codex SDK" --> CODEX_SESSION
    MODEL_PLAN -- "Mastra AI SDK" --> MASTRA_CLIENT
    MODEL_PLAN -- "Eve Dev Server" --> EVE_SERVER
```

Sources: [packages/integrations/deepagents/runner/run_eval.py:76-111](), [packages/integrations/codex-sdk/src/session.ts:141-170](), [packages/integrations/mastra-sdk/src/session.ts:148-180](), [packages/integrations/eve-sdk/src/session.ts:101-178]()

---

## Configuration Reference

Integrations commonly leverage these environment variables to configure browser and model behavior:

| Variable                     | Purpose                                                      |
|------------------------------|--------------------------------------------------------------|
| `STAGEHAND_BROWSER`           | Selects browser backend (`local` or `browserbase`) [packages/integrations/crewai/pyproject.toml:1-16]() |
| `BROWSERBASE_API_KEY`         | API key for Browserbase remote browser sessions [packages/integrations/crewai/pyproject.toml:1-16]() |
| `OPENAI_API_KEY`              | Credential for OpenAI model usage by various example agents [packages/integrations/mastra-sdk/src/session.ts:162-165]() |
| `DEEPAGENTS_INACTIVITY_TIMEOUT_S` | Timeout for detecting inactivity in Deep Agents runner [packages/integrations/deepagents/runner/run_eval.py:52-53]() |
| `DEEPAGENTS_WALL_TIMEOUT_S`   | Maximum wall-clock timeout in Deep Agents runner [packages/integrations/deepagents/runner/run_eval.py:53-53]() |

Sources: [packages/integrations/crewai/pyproject.toml:1-16](), [packages/integrations/deepagents/runner/run_eval.py:52-53](), [packages/integrations/mastra-sdk/src/session.ts:162-165]()

---

# Page: Pi Integration

# Pi Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/integrations/agent-frameworks/crewai.mdx](packages/docs/v4/integrations/agent-frameworks/crewai.mdx)
- [packages/docs/v4/integrations/agent-frameworks/eve.mdx](packages/docs/v4/integrations/agent-frameworks/eve.mdx)
- [packages/docs/v4/integrations/agent-frameworks/mastra.mdx](packages/docs/v4/integrations/agent-frameworks/mastra.mdx)
- [packages/docs/v4/integrations/agent-frameworks/vercel-ai-sdk.mdx](packages/docs/v4/integrations/agent-frameworks/vercel-ai-sdk.mdx)
- [packages/docs/v4/integrations/cli-agents/claude-code.mdx](packages/docs/v4/integrations/cli-agents/claude-code.mdx)
- [packages/docs/v4/integrations/cli-agents/codex.mdx](packages/docs/v4/integrations/cli-agents/codex.mdx)
- [packages/docs/v4/integrations/cli-agents/fx.mdx](packages/docs/v4/integrations/cli-agents/fx.mdx)
- [packages/docs/v4/integrations/cli-agents/overview.mdx](packages/docs/v4/integrations/cli-agents/overview.mdx)
- [packages/docs/v4/integrations/cli-agents/pi.mdx](packages/docs/v4/integrations/cli-agents/pi.mdx)
- [packages/integrations/codex-sdk/src/session.ts](packages/integrations/codex-sdk/src/session.ts)
- [packages/integrations/codex-sdk/tests/session.test.ts](packages/integrations/codex-sdk/tests/session.test.ts)
- [packages/integrations/deepagents-sdk/src/session.ts](packages/integrations/deepagents-sdk/src/session.ts)
- [packages/integrations/deepagents/runner/run_eval.py](packages/integrations/deepagents/runner/run_eval.py)
- [packages/integrations/deepagents/runner/tests/test_run_eval.py](packages/integrations/deepagents/runner/tests/test_run_eval.py)
- [packages/integrations/deepagents/runner/tests/test_watchdogs.py](packages/integrations/deepagents/runner/tests/test_watchdogs.py)
- [packages/integrations/eve-sdk/src/session.ts](packages/integrations/eve-sdk/src/session.ts)
- [packages/integrations/eve-sdk/tests/session.test.ts](packages/integrations/eve-sdk/tests/session.test.ts)
- [packages/integrations/fx-sdk/src/session.ts](packages/integrations/fx-sdk/src/session.ts)
- [packages/integrations/fx-sdk/tests/session.test.ts](packages/integrations/fx-sdk/tests/session.test.ts)
- [packages/integrations/mastra-sdk/src/session.ts](packages/integrations/mastra-sdk/src/session.ts)
- [packages/integrations/pi-sdk/src/session.ts](packages/integrations/pi-sdk/src/session.ts)
- [packages/integrations/pi-sdk/tests/session.test.ts](packages/integrations/pi-sdk/tests/session.test.ts)

</details>



The purpose and scope of this page is to detail the Pi integration package and the `@browserbasehq/stagehand-integrations/pi-sdk` session package [packages/integrations/pi-sdk/src/session.ts:1-168](), which extend Stagehand by exposing core browser automation primitives as native tools for the `pi` coding agent framework [packages/integrations/pi-sdk/src/session.ts:1-13]().

---

## Integration Architecture

This integration uses a **facade pattern**, importing standardized tool descriptions, runtime validators, and system instructions from the shared `@browserbasehq/stagehand-integrations/facade` package. This design ensures consistency across all Stagehand integrations and avoids duplication.

### Tool Registration and Execution

Primary tools are registered through the pi extension API using `pi.registerTool`:

1. **`run` Tool**
   - Executes either a JavaScript workflow (Code Mode scenario) or a series of snapshot-based browser actions.
   - Validated by `CodeModeRunInputSchema`.
   - Supports running Playwright-shaped page workflows or declarative snapshot actions.

2. **`snapshot` Tool**
   - Captures the accessibility tree and hydrates bracketed element IDs.
   - Validated by `SnapshotInputSchema`.
   - Provides detailed page structure inspection to the agent.

3. **`screenshot` Tool**
   - Captures an image representation of the rendered page.
   - Validated by `ScreenshotInputSchema`.
   - Returns multimodal tool results with actual image data since pi supports this natively.

The pi extension delays browser launch until the first tool call, optimizing startup time and resource usage. The tools leverage a `facadeTools()` helper that abstracts browser and Stagehand instance initialization, maintaining a singleton resource pool for the session lifetime.

### Pi Extension Data Flow Diagram

```mermaid
graph TD
    "UserPrompt"["User Prompt: \"Click the login button\""] --> "PiAgent"["pi-coding-agent"]
    "PiAgent" -->|"invoke tool"| "stagehandExtension"["pi Extension (stagehand.ts)"]
    "stagehandExtension" --> "facadeTools"["facadeTools()"]
    "facadeTools" --> "StagehandFacadeTools"["StagehandFacadeTools Class"]
    "StagehandFacadeTools" --> "StagehandClass"["Stagehand Class"]
    "StagehandClass" --> "StagehandBrowser"["StagehandBrowser Abstraction"]
    "StagehandBrowser" -->|"CDP Connection"| "ChromeInstance"["Chrome (Local or Browserbase)"]
```

Sources: [packages/integrations/pi-sdk/src/session.ts:1-168]()

---

## Lifecycle and Resource Management

### Lazy Browser Launch

The Pi extension defers browser startup until the first tool call to improve efficiency and support commands which do not require browser access (e.g., `pi --list-models`). This is managed via a lazy singleton pattern inside `facadeTools()`, which controls a promise to serialize initializations and prevent concurrent launches.

### Resource Initialization

- Configuration is loaded from environment variables determining whether to launch a `browserbase` or `localBrowser` instance.
- A Stagehand instance is created with the launched browser, and a `StagehandFacadeTools` instance is created to expose the run, snapshot, and screenshot primitives.
- The returned resources are cached and reused until explicitly shut down.

### Shutdown and Cleanup

The extension subscribes to the pi `"session_shutdown"` event, triggering a graceful cleanup routine that closes both the Stagehand instance and the browser connection in sequence [packages/integrations/pi-sdk/src/session.ts:180-192](). This prevents leakage of cloud sessions or local browser processes.

### Resource Lifecycle Diagram

```mermaid
graph LR
    "FirstToolCall"["First Tool Call (execute())"] --> "facadeTools"["facadeTools()"]
    "SessionEnd"["session_shutdown Event"] --> "closeResources"["closeResources()"]
    "facadeTools" --> "browserbaseLaunch"["browserbase.launch()"]
    "facadeTools" --> "StagehandCreate"["Stagehand.create()"]
    "closeResources" --> "stagehandClose"["stagehand.close()"]
    "closeResources" --> "browserClose"["browser.close()"]
```

Sources: [packages/integrations/pi-sdk/src/session.ts:180-192]()

---

## Pi-SDK Session Package

The `pi-sdk` session package (`packages/integrations/pi-sdk`) provides a dedicated abstraction for interacting with the Pi coding agent SDK. It manages SDK loading, session lifecycle, event handling, and result aggregation [packages/integrations/pi-sdk/src/session.ts:1-168]().

### `loadPiSdk` Function

- Dynamically imports the `@earendil-works/pi-coding-agent` package to enable deferred loading [packages/integrations/pi-sdk/src/session.ts:91-103]().
- Exposes a `createSession` method that initializes a session with model resolution, resource loading, settings management, and custom tools registration [packages/integrations/pi-sdk/src/session.ts:104-167]().
- Handles error detection such as missing SDK installations or failures during initialization [packages/integrations/pi-sdk/src/session.ts:97-102]().

### `runPiSession` Function

Orchestrates the Pi agent session lifecycle by:

- Loading or adopting an injected Pi SDK [packages/integrations/pi-sdk/src/session.ts:183]().
- Connecting to any MCP servers defined in session config via `connectPiMcpServers` (enables tool extensions) [packages/integrations/pi-sdk/src/session.ts:15]().
- Creating a Pi agent session supplying model, system prompt, thinking level, and tools [packages/integrations/pi-sdk/src/session.ts:145-157]().
- Subscribing to agent events to collect telemetry, log messages, handle tool result notifications, and track token usage [packages/integrations/pi-sdk/src/session.ts:184-192]().
- Managing session lifetime respecting abort signals and a turn budget (`maxTurns`) [packages/integrations/pi-sdk/src/session.ts:189-209]().
- Returning a comprehensive `PiSessionResult` with final message, turn count, status, stop reason, and token usage [packages/integrations/pi-sdk/src/session.ts:79-87]().

### Token Usage and Event Processing Utilities

- Token extraction sums input/output/cache tokens, reasoning tokens, total tokens, and cost estimation (USD) [packages/integrations/pi-sdk/src/session.ts:400-420]().
- Transcript builders generate redacted, text-based transcripts from Pi events, scrubbing sensitive data [packages/integrations/pi-sdk/src/session.ts:422-479]().
- Model normalization maps `pi/default` to `openai/gpt-5.4-mini` for compatibility [packages/integrations/pi-sdk/src/session.ts:170-172]().

### Pi-SDK Session Flow Diagram

```mermaid
graph TD
    "UserCall"["runPiSession(prompt, model, config)"] --> "LoadSDK"["loadPiSdk()"]
    "LoadSDK" --> "CreateSession"["sdk.createSession()"]
    "CreateSession" --> "ConnectMCP"["connectPiMcpServers()"]
    "ConnectMCP" --> "SubscribeEvents"["session.subscribe(listener)"]
    "SubscribeEvents" --> "PromptAgent"["session.prompt(prompt)"]
    "PromptAgent" -- "Event Stream" --> "ProcessEvents"["Process Pi Events"]
    "ProcessEvents" --> "LogEvents"["Log Events (harnessEventLogLevel)"]
    "ProcessEvents" --> "NotifyToolResults"["onToolResult Callback"]
    "ProcessEvents" --> "AggregateUsage"["extractPiTokenUsage()"]
    "ProcessEvents" --> "CheckTurnLimit"["maxTurns Check"]
    "CheckTurnLimit" -- "Limit Reached" --> "AbortSession"["session.abort()"]
    "PromptAgent" -- "Session Ends" --> "DisposeSession"["session.dispose()"]
    "DisposeSession" --> "ReturnResult"["PiSessionResult"]
```

Sources: [packages/integrations/pi-sdk/src/session.ts:91-168](), [packages/integrations/pi-sdk/src/session.ts:174-210]()

---

## Evaluation and Trajectory Adaptation

To support integration testing and evaluation inside Stagehand's evaluation framework, adapter tooling converts raw Pi `AgentSession` events into normalized `Trajectory` objects for consumption by verifiers, capturing reasoning text, tool calls, and multimodal responses while compacting memory usage.

Sources: [packages/integrations/pi-sdk/src/session.ts:1-192]()

---

## Setup and Usage

### Requirements

- Node.js 24 or later is required for running the Pi integration [packages/integrations/pi-sdk/src/session.ts:1-20]().

### Installation and Running

- **Temporary use:** Run the Pi CLI with the Stagehand extension directly for quick tests:

```shell
cd packages/integrations/pi
pnpm start "Open https://example.com and report the page title." </dev/null
```

- **Permanent installation** of the extension:

```shell
pi install ./packages/integrations/pi
```

### Configuration Environment Variables

Stagehand facade configuration is controlled by environment variables processed by `stagehandFacadeConfigFromEnv()`:

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | API key for Pi's language model |
| `ANTHROPIC_API_KEY` | Alternate key for Pi's model |
| `STAGEHAND_BROWSER` | Choose `local` or `browserbase` backend |
| `BROWSERBASE_API_KEY` | Required API key for Browserbase backend |
| `BROWSERBASE_PROJECT_ID` | Optional Browserbase project identifier |
| `STAGEHAND_MODEL_NAME` | Override Stagehand’s default AI model |
| `STAGEHAND_MODEL_API_KEY` | API key for the model override |

Sources: [packages/integrations/pi-sdk/src/session.ts:1-168]()

---

## Security and Isolation Considerations

The Pi integration enforces strict security and isolation boundaries:

1. **Code Isolation:** The `run` tool executes JavaScript workflows authored by the Pi model inside the browser environment. Using the Browserbase backend offers cloud sandboxing and disposable sessions.
2. **Credential Separation:** The Pi agent's AI model credentials are never forwarded or injected into the browser automation session or remote Browserbase environment.
3. **Disposable Environments:** Using Browserbase as the backend ensures a disposable, cloud-isolated environment that mitigates risks of persistent compromise or state leakage.

Sources: [packages/integrations/pi-sdk/src/session.ts:1-168]()

---

## Summary

The Pi integration:
- Extends Stagehand via a native pi extension pattern, exposing browser automation primitives as pi-native tools.
- Uses a lazy initialization pattern for browser and Stagehand resource management, cleanly shutting down on session end.
- Provides a `pi-sdk` session package for launching and driving Pi coding agent sessions from Stagehand.
- Supports event streaming, tool result reporting, token usage aggregation, and abort/timeout handling.

---

## References

- Core pi-sdk session implementation: `packages/integrations/pi-sdk/src/session.ts` [1-575]()
- pi-sdk session tests: `packages/integrations/pi-sdk/tests/session.test.ts` [1-493]()

---

## Appendix: Natural Language to Code Entity Mappings

### User Intent to Pi Code Entities

```mermaid
graph TD
    "UserIntent"["Natural Language Intent"] --> "PiAgentInvoke"["Pi Agent Runtime (pi-coding-agent)"]
    "PiAgentInvoke" --> "PiExtension"["pi Extension (stagehand.ts)"]
    "PiExtension" --> "facadeTools"["StagehandFacadeTools (facade package)"]
    "facadeTools" --> "StagehandClass"["Stagehand Class (packages/stagehand)"]
    "StagehandClass" --> "StagehandBrowser"["StagehandBrowser abstraction"]
```

### Pi Agent Tool Execution

```mermaid
graph TD
    "PiAgentSession"["Pi Agent Session (PiSdk.createSession)"]
    "PiAgentSession" -->|"tool call"| "runTool"["run Tool"]
    "PiAgentSession" -->|"tool call"| "snapshotTool"["snapshot Tool"]
    "PiAgentSession" -->|"tool call"| "screenshotTool"["screenshot Tool"]
    "runTool" --> "StagehandRun"["StagehandFacadeTools.run()"]
    "snapshotTool" --> "StagehandSnapshot"["StagehandFacadeTools.snapshot()"]
    "screenshotTool" --> "StagehandScreenshot"["StagehandFacadeTools.screenshot()"]
    "StagehandRun" --> "StagehandCore"["Stagehand core"]
    "StagehandSnapshot" --> "StagehandCore"
    "StagehandScreenshot" --> "StagehandCore"
```

Sources: [packages/integrations/pi-sdk/src/session.ts:1-168](), [packages/integrations/pi-sdk/tests/session.test.ts:1-222]()

---

# Page: Browse CLI (packages/cli)

# Browse CLI (packages/cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/bin/run.js](packages/cli/bin/run.js)
- [packages/cli/skills/browse/SKILL.md](packages/cli/skills/browse/SKILL.md)
- [packages/cli/src/commands/cloud/search.ts](packages/cli/src/commands/cloud/search.ts)
- [packages/cli/src/commands/screenshot.ts](packages/cli/src/commands/screenshot.ts)
- [packages/cli/src/commands/snapshot.ts](packages/cli/src/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/snapshot.ts](packages/cli/src/lib/driver/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/types.ts](packages/cli/src/lib/driver/commands/types.ts)
- [packages/cli/tests/cli-cloud-contract.test.ts](packages/cli/tests/cli-cloud-contract.test.ts)

</details>



This page provides an overview of the `browse` CLI (`packages/cli`), an `oclif`-based, agent-friendly command-line tool designed for browser automation, Browserbase cloud resource management, skill discovery, and template scaffolding [packages/cli/skills/browse/SKILL.md:1-17](), [packages/cli/README.md:5-29]().

As a PARENT page, this document outlines the high-level architecture and subsystem organization of the CLI. For deep technical details, refer to the child pages:
- [CLI Architecture and Daemon](#9.1) — Oclif bootstrap via `bin/run.js`, local driver daemon, session manager, and mode resolution [packages/cli/bin/run.js:1-36](), [packages/cli/README.md:44-74]().
- [CLI Commands and Ref System](#9.2) — Browser interaction commands, driver command handlers, cursor overlay, and element reference / XPath maps [packages/cli/src/lib/driver/commands/snapshot.ts:1-36](), [packages/cli/README.md:89-136]().
- [Cloud Resource Management Commands](#9.3) — `browse cloud` commands for sessions, projects, named contexts, extensions, fetch, and search APIs [packages/cli/src/commands/cloud/search.ts:32-72](), [packages/cli/README.md:28-28]().
- [Skills, Functions, and Templates](#9.4) — Browse.sh catalog integration (`browse skills`), Browserbase Functions development/invocation, and template scaffolding [packages/cli/skills/browse/SKILL.md:21-34]().
- [CLI Telemetry, Diagnostics, and Self-Healing](#9.5) — Anonymous install-id tracking, PostHog telemetry, structured errors, `browse doctor`, and daemon recovery [packages/cli/bin/run.js:23-27](), [packages/cli/README.md:74-74]().

Sources: [packages/cli/bin/run.js:1-36](), [packages/cli/README.md:5-74](), [packages/cli/skills/browse/SKILL.md:1-34](), [packages/cli/src/commands/cloud/search.ts:32-72](), [packages/cli/src/lib/driver/commands/snapshot.ts:1-36]()

---

## Overview of the Browse CLI

The `browse` CLI serves as a unified interface for developers and AI agents to drive browser sessions and interact with Browserbase cloud APIs [packages/cli/skills/browse/SKILL.md:1-17](), [packages/cli/README.md:5-29](). Built using `@oclif/core` [packages/cli/bin/run.js:35-36](), the CLI handles command routing, flag parsing, and help generation through an executable entry point (`bin/run.js`) [packages/cli/bin/run.js:1-36]().

It operates in two major modes: 
- **Local mode**, launching or attaching to a managed Chrome/Chromium browser instance on the user’s machine [packages/cli/README.md:54-62]().
- **Remote mode**, connecting to Browserbase’s managed cloud browser sessions via API key authentication (`BROWSERBASE_API_KEY`) [packages/cli/skills/browse/SKILL.md:4-68]().

To maintain state and enable persistent browser sessions, `browse` runs a lightweight per-session daemon process that handles cookies, local storage, open tabs, and snapshot references across multiple CLI invocations [packages/cli/README.md:44-47]().

Common browser automation commands include navigation, clicking, typing, selecting, mouse coordination, network capture, session management, and telemetry [packages/cli/README.md:25-28](). Support for raw coordinates and accessibility-tree references (`@0-12`) enables flexible interaction models [packages/cli/README.md:89-121]().

Sources: [packages/cli/bin/run.js:1-36](), [packages/cli/README.md:5-121](), [packages/cli/skills/browse/SKILL.md:1-34]()

---

## Architecture and Command Organization

The CLI architecture centers around an `oclif` command structure executed via `bin/run.js` [packages/cli/bin/run.js:1-36](). Commands are categorized into core topics such as browser driver operations (`browse open`, `browse snapshot`), cloud management (`browse cloud fetch`, `browse cloud search`) [packages/cli/src/commands/cloud/search.ts:32-72](), skill discovery (`browse skills`) [packages/cli/skills/browse/SKILL.md:32-33](), and media capture (`browse screenshot`) [packages/cli/src/commands/screenshot.ts:13-24]().

The system uses a layered design with a daemon/service manager at its core to maintain persistent browser sessions and state across commands, routing communication via a JSON-RPC protocol to a session manager responsible for handling page and browser interactions [packages/cli/README.md:44-47]().

### Diagram: CLI Command and Subsystem Architecture

```mermaid
graph TB
    subgraph OclifBootstrap["Oclif Bootstrap & Runtime"]
        BinRun["bin/run.js<br/>packages/cli/bin/run.js:1-37"]
        DotenvLoad["loadDotenvConfig()<br/>packages/cli/bin/run.js:18-18"]
        OclifExecute["execute()<br/>packages/cli/bin/run.js:35-36"]
    end

    subgraph CommandModules["Command Modules"]
        DriverCmds["Driver Commands<br/>packages/cli/src/commands/snapshot.ts:9-57"]
        CloudCmds["Cloud Commands<br/>packages/cli/src/commands/cloud/search.ts:32-120"]
        ScreenshotCmd["Screenshot Command<br/>packages/cli/src/commands/screenshot.ts:13-86"]
    end

    subgraph DaemonLayer["Daemon & Session Layer"]
        DriverHandlers["snapshotHandlers<br/>packages/cli/src/lib/driver/commands/snapshot.ts:6-36"]
        CommandNames["DriverCommandNameSchema<br/>packages/cli/src/lib/driver/commands/types.ts:38-40"]
    end

    BinRun --> DotenvLoad
    BinRun --> OclifExecute
    OclifExecute --> DriverCmds
    OclifExecute --> CloudCmds
    OclifExecute --> ScreenshotCmd

    DriverCmds --> DriverHandlers
    ScreenshotCmd --> DriverHandlers
    CloudCmds --> CommandNames
```

Sources: [packages/cli/bin/run.js:1-36](), [packages/cli/src/commands/cloud/search.ts:32-120](), [packages/cli/src/commands/screenshot.ts:13-86](), [packages/cli/src/commands/snapshot.ts:9-57](), [packages/cli/src/lib/driver/commands/snapshot.ts:6-36](), [packages/cli/src/lib/driver/commands/types.ts:38-40]()

---

## Natural Language Space to Code Entity Space

The `browse` CLI bridges natural language or terminal command inputs with internal TypeScript classes and command handlers. The mapping process routes user intents through `oclif` commands and driver abstractions to execute concrete browser operations.

User-level commands (e.g., `browse snapshot --full` or `browse cloud search`) map to dedicated `oclif` command classes in `src/commands/`, which then invoke runtime driver commands that call handlers implementing interactions in `src/lib/driver/commands/`.

### Diagram: Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        PromptUser["Agent Instruction:<br/>'Take an accessibility snapshot'"]
        CliInvoke["Terminal Command:<br/>'browse snapshot --full'"]
    end

    subgraph OclifRouting["Oclif Routing & Parsers"]
        SnapshotCmd["Snapshot Command Class<br/>packages/cli/src/commands/snapshot.ts:9-57"]
        SearchCmd["Search Command Class<br/>packages/cli/src/commands/cloud/search.ts:32-120"]
        ScreenshotCmd["Screenshot Command Class<br/>packages/cli/src/commands/screenshot.ts:13-86"]
    end

    subgraph CodeEntities["Code Entity Space"]
        RunDriverCommand["runDriverCommandFromFlags()<br/>packages/cli/src/commands/snapshot.ts:47-55"]
        SnapshotHandlers["snapshotHandlers<br/>packages/cli/src/lib/driver/commands/snapshot.ts:6-36"]
        SearchApi["requestBrowserbaseJson()<br/>packages/cli/src/commands/cloud/search.ts:78-91"]
    end

    PromptUser --> CliInvoke
    CliInvoke --> SnapshotCmd
    CliInvoke --> SearchCmd
    CliInvoke --> ScreenshotCmd

    SnapshotCmd --> RunDriverCommand
    RunDriverCommand --> SnapshotHandlers
    SearchCmd --> SearchApi
```

Sources: [packages/cli/src/commands/cloud/search.ts:32-120](), [packages/cli/src/commands/screenshot.ts:13-86](), [packages/cli/src/commands/snapshot.ts:9-57](), [packages/cli/src/lib/driver/commands/snapshot.ts:6-36]()

---

## Subsystem Overviews and Child Page Links

### 1. CLI Architecture and Daemon
The CLI utilizes a background driver daemon to maintain session persistence, allowing cookies, local storage, and snapshot reference maps (`xpathMap`, `urlMap`) to endure across distinct command invocations. This daemon handles local versus remote browser target resolution based on command flags, manages connection reuse, and supports direct CDP endpoints or auto-discovery of running browsers [packages/cli/README.md:44-72](). For a comprehensive technical breakdown, see [CLI Architecture and Daemon](#9.1).

Sources: [packages/cli/README.md:44-72]()

---

### 2. CLI Commands and Ref System
The core browser interaction commands allow users and agents to perform actions like click, fill, type, tab-switching, and navigation, using either accessibility snapshot refs (e.g., `@0-12`) or standard CSS/XPath selectors. The system supports raw coordinate mouse input commands and screenshot generation [packages/cli/src/commands/screenshot.ts:13-86](). These commands delegate to well-typed command handlers that parse and validate inputs rigorously using Zod schemas [packages/cli/src/lib/driver/commands/snapshot.ts:8-14](). For detailed command and ref system documentation, consult [CLI Commands and Ref System](#9.2).

Sources: [packages/cli/README.md:89-136](), [packages/cli/src/commands/screenshot.ts:13-86](), [packages/cli/src/lib/driver/commands/snapshot.ts:8-14]()

---

### 3. Cloud Resource Management Commands
The `browse cloud` namespace exposes commands to manage Browserbase cloud resources such as browser sessions, projects, context aliases, Chrome extensions, and fetch/search APIs [packages/cli/README.md:28-28](). For example, the `browse cloud search` command queries the Browserbase Search API with configurable providers (`parallel`, `exa`) and output formats [packages/cli/src/commands/cloud/search.ts:32-120](). Full technical details appear in [Cloud Resource Management Commands](#9.3).

Sources: [packages/cli/README.md:28-28](), [packages/cli/src/commands/cloud/search.ts:32-120]()

---

### 4. Skills, Functions, and Templates
The CLI integrates with Browse.sh, the open web skills catalog, enabling discovery, addition, and display of skills that codify interactions with popular websites [packages/cli/skills/browse/SKILL.md:2-33](). It supports Browserbase Functions command lines for local development, publishing, and invocation, alongside template scaffolding commands that help bootstrap new projects or functions aligned with Stagehand’s architecture [packages/cli/skills/browse/SKILL.md:21-34](). See [Skills, Functions, and Templates](#9.4) for a detailed guide.

Sources: [packages/cli/skills/browse/SKILL.md:1-34]()

---

### 5. CLI Telemetry, Diagnostics, and Self-Healing
To improve reliability and observability, the CLI implements install-id-based anonymous telemetry, environment loading checks (`bin/run.js`), structured error hints, and diagnostics via `browse doctor` [packages/cli/bin/run.js:11-28](), [packages/cli/README.md:74-74](). Self-healing capabilities attempt to recover from common daemon or browser failures with automatic retries and backoff. Detailed explanations and mechanisms are available in [CLI Telemetry, Diagnostics, and Self-Healing](#9.5).

Sources: [packages/cli/bin/run.js:11-28](), [packages/cli/README.md:74-74]()

---

This page serves as a top-level overview for the Browse CLI package. Navigate to the linked child pages for deeper technical details on specific subsystems and command groups.

---

# Page: CLI Architecture and Daemon

# CLI Architecture and Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/open.ts](packages/cli/src/commands/open.ts)
- [packages/cli/src/lib/driver/command-cli.ts](packages/cli/src/lib/driver/command-cli.ts)
- [packages/cli/src/lib/driver/daemon/client.ts](packages/cli/src/lib/driver/daemon/client.ts)
- [packages/cli/src/lib/driver/daemon/forwarded-env.ts](packages/cli/src/lib/driver/daemon/forwarded-env.ts)
- [packages/cli/src/lib/driver/daemon/protocol.ts](packages/cli/src/lib/driver/daemon/protocol.ts)
- [packages/cli/src/lib/driver/daemon/server.ts](packages/cli/src/lib/driver/daemon/server.ts)
- [packages/cli/src/lib/driver/doctor.ts](packages/cli/src/lib/driver/doctor.ts)
- [packages/cli/src/lib/driver/flags.ts](packages/cli/src/lib/driver/flags.ts)
- [packages/cli/src/lib/driver/local-cdp-discovery.ts](packages/cli/src/lib/driver/local-cdp-discovery.ts)
- [packages/cli/src/lib/driver/mode.ts](packages/cli/src/lib/driver/mode.ts)
- [packages/cli/src/lib/driver/remote-types.ts](packages/cli/src/lib/driver/remote-types.ts)
- [packages/cli/src/lib/driver/remote.disabled.ts](packages/cli/src/lib/driver/remote.disabled.ts)
- [packages/cli/src/lib/driver/remote.ts](packages/cli/src/lib/driver/remote.ts)
- [packages/cli/src/lib/driver/session-manager.ts](packages/cli/src/lib/driver/session-manager.ts)
- [packages/cli/src/lib/driver/types.ts](packages/cli/src/lib/driver/types.ts)
- [packages/cli/tests/daemon-forwarded-env-drift.test.ts](packages/cli/tests/daemon-forwarded-env-drift.test.ts)
- [packages/cli/tests/doctor.test.ts](packages/cli/tests/doctor.test.ts)
- [packages/cli/tests/driver-errors.test.ts](packages/cli/tests/driver-errors.test.ts)
- [packages/cli/tests/driver-foundation.test.ts](packages/cli/tests/driver-foundation.test.ts)
- [packages/cli/tests/identity-attribution.test.ts](packages/cli/tests/identity-attribution.test.ts)
- [packages/cli/tests/local-cdp-discovery.test.ts](packages/cli/tests/local-cdp-discovery.test.ts)
- [packages/cli/tests/remote-disabled.test.ts](packages/cli/tests/remote-disabled.test.ts)
- [packages/cli/tests/remote-options.test.ts](packages/cli/tests/remote-options.test.ts)

</details>



## Purpose and Scope

This page covers the technical architecture of the `browse` CLI within the Stagehand repository (`packages/cli`). It details the `oclif` bootstrap workflow, the persistent Unix socket-based local driver daemon, the JSON-RPC message protocol, environment variable forwarding for dynamic credential injection, execution mode resolution (local managed browsers, remote Browserbase cloud sessions, and local CDP attachments), and local Chrome DevTools Protocol (CDP) discovery.

---

## Oclif Bootstrap and Command Lifecycle

The `browse` CLI is structured using the `oclif` framework, handling command-line parsing, lifecycle hooks, and extensible command implementations. 

- **`bin/run.js`**: Initializes the execution context and transfers control to the `oclif` runner.
- **Base Command (`base.ts`)**: Establishes common infrastructure across CLI commands, such as parsing global flags (`[packages/cli/src/lib/driver/flags.ts:3-70]()`), initializing telemetry attribution, handling errors with structured result codes, and injecting metadata.
- **Flags & Option Resolution**: Commands like `browse open` parse configuration via reusable flag helpers defined in `[packages/cli/src/lib/driver/flags.ts:3-70]()`.

Sources: [packages/cli/src/lib/driver/flags.ts:3-70]()

---

## Local vs. Remote Modes and Flag Resolution

Execution modes determine the target connection environment for the driver daemon. The resolver evaluates command flags and environment variables using `resolveConnectionTarget()` (`[packages/cli/tests/driver-foundation.test.ts:73-138]()`).

### Mode Resolution Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        UserFlags["CLI Flags (--local, --remote, --cdp, --auto-connect)"]
    end

    subgraph CodeEntitySpace
        ResolveTarget["resolveConnectionTarget(mode.ts)"]
        ManagedLocal["ManagedLocalFactory(local.ts)"]
        RemoteBrowser["launchRemoteBrowser(remote.ts)"]
        CdpAttach["resolveWsTarget(resolve-ws.ts)"]
        AutoConnect["AutoConnectTarget"]
    end

    UserFlags --> ResolveTarget
    ResolveTarget -->|"--local / --headed / --headless"| ManagedLocal
    ResolveTarget -->|"--remote or BROWSERBASE_API_KEY"| RemoteBrowser
    ResolveTarget -->|"--cdp <url|port>"| CdpAttach
    ResolveTarget -->|"--auto-connect"| AutoConnect

    style ResolveTarget stroke-dasharray: 5 5
    style ManagedLocal stroke-dasharray: 5 5
    style RemoteBrowser stroke-dasharray: 5 5
```

- **Managed Local Mode**: Launches a local Chrome/Chromium instance via Stagehand’s `localBrowser` factory, respecting headless/headed flags (`[packages/cli/tests/driver-foundation.test.ts:73-125]`).
- **Remote Mode**: Connects to the Browserbase cloud infrastructure when `BROWSERBASE_API_KEY` is present or `--remote` is passed (`[packages/cli/src/lib/driver/remote.ts:38-50]()`). The cloud capability `launchRemoteBrowser()` provisions sessions and attaches public identity metadata (`[packages/cli/src/lib/driver/remote.ts:103-123]()`).
- **CDP Attachment Mode**: Connects directly to an existing local or remote browser CDP endpoint (`[packages/cli/tests/driver-foundation.test.ts:132-138]()`).
- **Auto-Connect Mode**: Automatically discovers and attaches to running local browser instances (`[packages/cli/tests/driver-foundation.test.ts:127-130]()`).

Conflicting flag combinations (such as combining `--remote` with `--local`, or `--cdp` with `--chrome-arg`) are rejected during resolution (`[packages/cli/tests/driver-foundation.test.ts:141-202]()`). Local-only builds substitute `remote.ts` with `remote.disabled.ts`, which throws explicit errors when cloud operations are requested (`[packages/cli/src/lib/driver/remote.disabled.ts:16-70]()`).

Sources: [packages/cli/src/lib/driver/remote.ts:38-50](), [packages/cli/src/lib/driver/remote.ts:103-123](), [packages/cli/src/lib/driver/remote.disabled.ts:16-70](), [packages/cli/tests/driver-foundation.test.ts:73-202]()

---

## Local Driver Daemon Architecture

The CLI uses a persistent background daemon per session name over Unix domain sockets (`[packages/cli/src/lib/driver/daemon/server.ts:27-80]()`). This avoids repetitive browser startup overhead across successive command executions.

| Path Utility | Code Function | Purpose |
| --- | --- | --- |
| Runtime Directory | `ensureRuntimeDir()` | Creates and secures the runtime base directory |
| PID File | `getPidPath(session)` | Records the active daemon process ID |
| Lock File | `getLockPath(session)` | Manages multi-process concurrency locks |
| Socket File | `getSocketPath(session)` | Unix domain socket path for IPC communication |

Sources: [packages/cli/src/lib/driver/daemon/server.ts:27-80](), [packages/cli/src/lib/driver/daemon/paths.ts:1-35]()

---

## Protocol Layer and Message Validation

Communication between the CLI client and the background daemon occurs over newline-delimited JSON messages validated with strict Zod schemas (`[packages/cli/src/lib/driver/daemon/protocol.ts:1-68]()`).

- **`open` Request**: Navigates to a URL with configurable load-state and timeout options (`[packages/cli/src/lib/driver/daemon/protocol.ts:12-17]()`).
- **`command` Request**: Dispatches specific driver commands (e.g., `snapshot`, `screenshot`) (`[packages/cli/src/lib/driver/daemon/protocol.ts:19-23]()`).
- **`status` Request**: Inspects daemon liveness and active browser metadata (`[packages/cli/src/lib/driver/daemon/protocol.ts:25-27]()`).
- **`stop` Request**: Instructs the daemon to close server sockets and clean up browser instances (`[packages/cli/src/lib/driver/daemon/protocol.ts:29-31]()`).

Sources: [packages/cli/src/lib/driver/daemon/protocol.ts:1-68]()

---

## DriverSessionManager: Lifecycle and Command Dispatch

The daemon delegates browser session orchestration to the `DriverSessionManager` class (`[packages/cli/src/lib/driver/session-manager.ts:76-136]()`).

### Session Manager Components

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        ClientCommand["Client Command Request"]
    end

    subgraph CodeEntitySpace
        DaemonServer["runDriverDaemon(server.ts)"]
        SessionMgr["DriverSessionManager(session-manager.ts)"]
        NetCapture["NetworkCapture(network-capture.ts)"]
        CommandRegistry["executeDriverCommand(registry.ts)"]
        StagehandInst["Stagehand Instance"]
    end

    ClientCommand --> DaemonServer
    DaemonServer --> SessionMgr
    SessionMgr --> NetCapture
    SessionMgr --> CommandRegistry
    SessionMgr --> StagehandInst

    style SessionMgr stroke-dasharray: 5 5
    style CommandRegistry stroke-dasharray: 5 5
    style NetCapture stroke-dasharray: 5 5
```

`DriverSessionManager` maintains state for active Stagehand browser handles, active browser contexts, network capture hooks (`[packages/cli/src/lib/driver/session-manager.ts:77-96]()`), and initialization retry backoffs (`[packages/cli/src/lib/driver/session-manager.ts:56-62]()`).

Sources: [packages/cli/src/lib/driver/session-manager.ts:56-136]()

---

## Forwarded Environment and Lazy Initialization

To allow dynamic credential injection (such as adding an API key after daemon startup), the CLI forwards relevant environment variables with each client request (`[packages/cli/src/lib/driver/daemon/client.ts:87-87]()`).

- **`applyForwardedEnv()`**: Stash incoming forwarded variables (e.g., `BROWSERBASE_API_KEY`) without altering global `process.env` (`[packages/cli/src/lib/driver/session-manager.ts:125-136]()`).
- **Exponential Backoff**: If initialization fails (e.g., missing Chrome), failures are cached with an exponential backoff strategy (`5s`, `10s`, `20s`, capped at `1 minute`) (`[packages/cli/src/lib/driver/session-manager.ts:56-62]()`). Supplying a new environment signature clears this backoff state immediately (`[packages/cli/src/lib/driver/session-manager.ts:134-135]()`).
- **Chrome Detection**: Missing browser dependencies are identified via `isChromeNotFoundError()` (`[packages/cli/src/lib/driver/session-manager.ts:64-74]()`).

Sources: [packages/cli/src/lib/driver/session-manager.ts:56-74](), [packages/cli/src/lib/driver/session-manager.ts:125-136](), [packages/cli/src/lib/driver/daemon/client.ts:87-87]()

---

## Local CDP Discovery

When attaching to local instances (`--auto-connect` or direct CDP), the CLI executes local CDP discovery (`[packages/cli/src/lib/driver/local-cdp-discovery.ts:6-266]`).

1. **User Data Directory Scanning**: Enumerates standard OS-specific paths via `getChromeUserDataDirs()` (`[packages/cli/src/lib/driver/local-cdp-discovery.ts:32-70]()`).
2. **`DevToolsActivePort` Parsing**: Reads debugging ports and paths from active profile markers (`[packages/cli/src/lib/driver/local-cdp-discovery.ts:77-92]()`).
3. **Freshness Validation**: Queries the live HTTP `/json/version` endpoint to ensure the candidate port points to an active target (`[packages/cli/src/lib/driver/local-cdp-discovery.ts:94-160]()`). Stale files left by terminated browser processes are ignored (`[packages/cli/tests/local-cdp-discovery.test.ts:77-104]()`).
4. **Fallback Probing & Verification**: Probes default fallback ports (`9222`, `9229`) and verifies WebSocket readiness (`[packages/cli/src/lib/driver/local-cdp-discovery.ts:30-30]`, `[packages/cli/src/lib/driver/local-cdp-discovery.ts:162-203]()`).

Sources: [packages/cli/src/lib/driver/local-cdp-discovery.ts:6-266](), [packages/cli/tests/local-cdp-discovery.test.ts:77-104]()

---

# References and Sources

- [packages/cli/src/lib/driver/daemon/client.ts:38-106]()
- [packages/cli/src/lib/driver/daemon/server.ts:27-80]()
- [packages/cli/src/lib/driver/daemon/protocol.ts:1-68]()
- [packages/cli/src/lib/driver/session-manager.ts:56-136]()
- [packages/cli/src/lib/driver/mode.ts:60-136]()
- [packages/cli/src/lib/driver/remote.ts:38-123]()
- [packages/cli/src/lib/driver/remote.disabled.ts:16-70]()
- [packages/cli/src/lib/driver/local-cdp-discovery.ts:6-266]()
- [packages/cli/tests/driver-foundation.test.ts:60-202]()
- [packages/cli/tests/local-cdp-discovery.test.ts:77-104]()

---

# Page: CLI Commands and Ref System

# CLI Commands and Ref System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/bin/run.js](packages/cli/bin/run.js)
- [packages/cli/skills/browse/SKILL.md](packages/cli/skills/browse/SKILL.md)
- [packages/cli/src/commands/cloud/search.ts](packages/cli/src/commands/cloud/search.ts)
- [packages/cli/src/commands/mouse/click.ts](packages/cli/src/commands/mouse/click.ts)
- [packages/cli/src/commands/mouse/drag.ts](packages/cli/src/commands/mouse/drag.ts)
- [packages/cli/src/commands/mouse/hover.ts](packages/cli/src/commands/mouse/hover.ts)
- [packages/cli/src/commands/mouse/scroll.ts](packages/cli/src/commands/mouse/scroll.ts)
- [packages/cli/src/commands/screenshot.ts](packages/cli/src/commands/screenshot.ts)
- [packages/cli/src/commands/snapshot.ts](packages/cli/src/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/mouse.ts](packages/cli/src/lib/driver/commands/mouse.ts)
- [packages/cli/src/lib/driver/commands/runtime.ts](packages/cli/src/lib/driver/commands/runtime.ts)
- [packages/cli/src/lib/driver/commands/snapshot.ts](packages/cli/src/lib/driver/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/types.ts](packages/cli/src/lib/driver/commands/types.ts)
- [packages/cli/src/lib/driver/cursor-overlay.ts](packages/cli/src/lib/driver/cursor-overlay.ts)
- [packages/cli/tests/cli-cloud-contract.test.ts](packages/cli/tests/cli-cloud-contract.test.ts)
- [packages/cli/tests/cursor-overlay.test.ts](packages/cli/tests/cursor-overlay.test.ts)
- [packages/cli/tests/driver-commands.test.ts](packages/cli/tests/driver-commands.test.ts)

</details>



## Purpose and Scope
This page documents the browser interaction command suite implemented in the Browse CLI package (`packages/cli`). It covers the driver command handlers and key browser runtime operations such as `snapshot`, `screenshot`, `click`, `fill`, `type`, `press`, `tab`, `mouse`, `network`, `cdp`, `wait`, and `viewport`. Further, it details the in-browser visual cursor overlay system and the `@ref` element reference/XPath map system, which bridges natural language expressions and accessibility trees to stable, deterministic CDP-based automation.

Sources: [packages/cli/README.md:23-28](), [packages/cli/src/lib/driver/commands/types.ts](), [packages/cli/tests/driver-commands.test.ts:25-45]()

---

## Driver Command Handlers and Dispatch Architecture

The Browse CLI routes browser interaction commands through a modular, extendable handler architecture. Each command is validated using Zod schemas and executed asynchronously on an active page instance managed by the driver session manager. The core command names (e.g., `click`, `mouse.click`, `snapshot`) are statically registered and map natural operations from CLI input to specific TypeScript handler modules.

This design pattern cleanly separates the CLI's natural language command interface from the CDP automation layer.

### Dispatch Flow Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLClick["User command: 'click @0-12'"]
        NLSnap["User command: 'snapshot'"]
        NLMouse["User command: 'mouse scroll 400 500'"]
    end

    subgraph "Code_Entity_Space"
        CLIEntry["browse click @0-12 [packages/cli/README.md:103]()"]
        SnapHandler["snapshotHandlers.snapshot [packages/cli/src/lib/driver/commands/snapshot.ts]()"]
        MouseHandler["mouseHandlers['mouse.scroll'] [packages/cli/src/lib/driver/commands/mouse.ts:43-57]()"]
        RuntimeHandler["runtimeHandlers.wait [packages/cli/src/lib/driver/commands/runtime.ts:62-90]()"]
        Manager["DriverSessionManager.activePage() [packages/cli/src/lib/driver/session-manager.ts]()"]
    end

    NLClick --> CLIEntry
    NLSnap --> SnapHandler
    NLMouse --> MouseHandler

    CLIEntry --> Manager
    SnapHandler --> Manager
    MouseHandler --> Manager
    RuntimeHandler --> Manager
```

Sources: [packages/cli/README.md:100-145](), [packages/cli/src/lib/driver/commands/snapshot.ts](), [packages/cli/src/lib/driver/commands/mouse.ts:10-57](), [packages/cli/src/lib/driver/commands/runtime.ts:62-90](), [packages/cli/tests/driver-commands.test.ts:25-45]()

---

## The `@ref` Element Reference and XPath Map System

Reliable browser automation requires stable identification of DOM elements. Hardcoded selectors often break due to dynamic web page changes. To address this, Browse CLI employs an accessibility snapshot system that generates a stable reference map with element refs like `@0-12` or `[0-12]` that abstract underlying XPaths.

### Ref Resolution Flow

When a command argument targets an element via a `@ref`, the CLI resolves this ref to an XPath using cached maps from the latest accessibility snapshot. This allows commands (`click`, `fill`, `select`, etc.) to work with stable references rather than fragile selectors.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RefInput["Element ref input: '@0-1'"]
        SelectorInput["CSS/XPath selector input: 'button[type=submit]'"]
    end

    subgraph "Code_Entity_Space"
        ResolveSelector["resolveSelector(selector, maps) [packages/cli/tests/driver-commands.test.ts:47-59]()"]
        XPathMap["maps.xpathMap['0-1'] → '/html/body/button' [packages/cli/tests/driver-commands.test.ts:48-51]()"]
        SnapshotHandler["snapshotHandlers.snapshot [packages/cli/src/lib/driver/commands/snapshot.ts]()"]
        CDPInteraction["CDP Page Command"]
    end

    RefInput --> ResolveSelector
    SelectorInput --> ResolveSelector
    ResolveSelector --> XPathMap
    XPathMap --> CDPInteraction
    SnapshotHandler --> XPathMap
```

Sources: [packages/cli/src/lib/driver/commands/snapshot.ts](), [packages/cli/tests/driver-commands.test.ts:47-59]()

---

## Browser Interaction Commands Reference

Browse CLI provides a rich set of driver command handlers for interacting with the browser and manipulating page state.

### Navigation and Page Control Commands

- **`open <url>`**: Navigate the active page to a given URL, with options for waiting until a specific load state (`load`, `domcontentloaded`, `networkidle`) and configurable timeouts [packages/cli/README.md:81]()  
- **`reload`**: Reload the current page [packages/cli/README.md:82]()  
- **`back`**, **`forward`**: Navigate backward or forward in page history [packages/cli/README.md:83-84]()  
- **`wait`**: Wait by load state, selector visibility/attachment state, or fixed timeout. Supports states: `attached`, `detached`, `visible`, `hidden` [packages/cli/src/lib/driver/commands/runtime.ts:62-90]()

Sources: [packages/cli/README.md:78-86](), [packages/cli/src/lib/driver/commands/runtime.ts:62-90]()

### Snapshot and Element Inspection

- **`snapshot`**: Captures an accessibility tree snapshot, producing a formatted structured output of element refs. Supports flags like `--full` to include internal maps, `--filter` for text/regex filtering, and `--max-depth` to limit output depth for readability [packages/cli/README.md:92-96]()  
- **`screenshot`**: Produces a PNG/JPEG image of the page viewport, supporting options like disabling animations, clipping regions, caret visibility, full-page capture, image quality, and save path [packages/cli/src/lib/driver/commands/runtime.ts:9-45]()  
- **`viewport`**: Sets the page viewport size with width, height, and device pixel ratio scaling [packages/cli/src/lib/driver/commands/runtime.ts:47-60]()

Sources: [packages/cli/README.md:91-96](), [packages/cli/src/lib/driver/commands/runtime.ts:9-60]()

### Element Interaction Commands

Element commands accept a snapshot ref string, XPath, or CSS selector:

- **`click`**: Clicks an element, e.g., `browse click @0-12`. Accepts options such as mouse `button` (`left`, `right`, `middle`) and click count [packages/cli/README.md:103](), [packages/cli/src/lib/driver/commands/mouse.ts:10-28](), [packages/cli/src/commands/mouse/click.ts:11-48]()  
- **`fill`**: Fills an input field identified by a ref or selector with text, optionally pressing Enter afterward [packages/cli/README.md:104]()  
- **`select`**: Selects choices in dropdowns by visible text or `<option>` value [packages/cli/README.md:105]()  
- **`type`**: Simulates typing at the focused element with optional delay and typing mistakes [packages/cli/README.md:106]()  
- **`press`**: Sends keyboard keys or combinations (e.g., `Meta+K`, `Enter`) [packages/cli/README.md:107]()  
- **`upload`**: Uploads one or more files to an input element [packages/cli/README.md:108]()  
- **`highlight`**: Temporarily highlights an element on the page UI [packages/cli/README.md:109]()

Sources: [packages/cli/README.md:98-110](), [packages/cli/src/lib/driver/commands/mouse.ts:10-28](), [packages/cli/src/commands/mouse/click.ts:11-48]()

### Page Info and Element State

- **`get url`**, **`get title`**, **`get text <selector/ref>`**, **`get html`**, **`get value`**, **`get box`**, **`get markdown`**: Retrieves various page or element states [packages/cli/README.md:126-129]()  
- **`is visible`**, **`is checked`**: Checks element visibility or selection/toggle state [packages/cli/README.md:131]()  
- **`eval`**: Executes arbitrary JavaScript in page context and returns results [packages/cli/README.md:132]()

Sources: [packages/cli/README.md:125-136]()

### Mouse and Pointer Commands

Mouse commands operate at raw viewport coordinate granularity and update a visual cursor tracker overlay in the browser UI for easier debugging:

- **`mouse.click`**: Clicks raw `(x, y)` coordinates with button and click count options. The handler calls `positionCursorOverlay()` to move Genome/visual cursor before clicking [packages/cli/src/lib/driver/commands/mouse.ts:10-28](), [packages/cli/src/commands/mouse/click.ts:11-48]()  
- **`mouse.hover`**: Moves the mouse pointer to the specified coordinates and updates cursor overlay [packages/cli/src/lib/driver/commands/mouse.ts:29-41](), [packages/cli/src/commands/mouse/hover.ts:10-38]()  
- **`mouse.scroll`**: Scrolls viewport from `(x, y)` by `(deltaX, deltaY)` pixels [packages/cli/src/lib/driver/commands/mouse.ts:43-57](), [packages/cli/src/commands/mouse/scroll.ts:10-47]()  
- **`mouse.drag`**: Drags the mouse from `(fromX, fromY)` to `(toX, toY)` with optional intermediate `steps` and `delay` [packages/cli/src/lib/driver/commands/mouse.ts:59-81](), [packages/cli/src/commands/mouse/drag.ts:11-70]()

Sources: [packages/cli/src/lib/driver/commands/mouse.ts:10-81](), [packages/cli/src/commands/mouse/click.ts:11-48](), [packages/cli/src/commands/mouse/hover.ts:10-38](), [packages/cli/src/commands/mouse/scroll.ts:10-47](), [packages/cli/src/commands/mouse/drag.ts:11-70]()

### Network Capture Commands

- **`network.on`**: Starts network capture on the active page, saving events and requests to a session-specific directory [packages/cli/src/lib/driver/commands/network.ts:4-8]()  
- **`network.off`**: Stops network capture [packages/cli/src/lib/driver/commands/network.ts:10-12]()  
- **`network.path`**: Shows the directory path of network capture data [packages/cli/src/lib/driver/commands/network.ts:14-16]()  
- **`network.clear`**: Clears all network captured data for the current session [packages/cli/src/lib/driver/commands/network.ts:18-20]()

Sources: [packages/cli/src/lib/driver/commands/network.ts:4-20]()

### Tab Management Commands

- **`tab list`**: Lists open tabs with stable `targetId`s [packages/cli/README.md:150]()  
- **`tab new [url]`**: Opens a new tab optionally at a provided URL, making it active [packages/cli/README.md:151]()  
- **`tab switch <target-id>`**: Switches the active tab by index or explicit `targetId` [packages/cli/README.md:152]()

Sources: [packages/cli/README.md:147-152]()

---

## Cursor Overlay System

The Browse CLI supports an in-browser visual cursor overlay to visually track automated mouse movements and clicks during sessions. This feature aids debugging and demonstration by showing a pointer in the page UI moving in real-time with mouse commands.

### Implementation and Lifecycle

- The overlay installs a transparent fixed-position `<div>` element with ID `__browse_cursor_overlay__` in the top-level document (`globalThis.top`) only once per page frame [packages/cli/src/lib/driver/cursor-overlay.ts:1-32]()  
- The overlay's CSS ensures it is `pointer-events: none`, fixed to viewport top-left, and stacked at the highest possible z-index (`2147483647`) so it never blocks interactions [packages/cli/src/lib/driver/cursor-overlay.ts:33-57]()  
- It attaches a capturing `mousemove` event listener on top-level frames to update the cursor's position according to native mouse events [packages/cli/src/lib/driver/cursor-overlay.ts:58-67]()  
- Mouse-related driver command handlers (`mouse.click`, `mouse.hover`, `mouse.scroll`, `mouse.drag`) call `positionCursorOverlay()` before issuing real mouse commands to move overlay to the target coordinate as a best-effort enhancement without blocking the real CDP interaction [packages/cli/src/lib/driver/commands/mouse.ts:84-98]()  
- The `cursor` CLI command explicitly enables the overlay by adding it as an init script (persisting on future loads) and then immediately evaluating it to insert the overlay DIV [packages/cli/src/lib/driver/commands/runtime.ts:92-98]()

Sources: [packages/cli/src/lib/driver/cursor-overlay.ts:1-80](), [packages/cli/src/lib/driver/commands/mouse.ts:84-98](), [packages/cli/src/lib/driver/commands/runtime.ts:92-98](), [packages/cli/tests/cursor-overlay.test.ts]()

---

## Summary Diagrams Linking Natural Language and Code Entities

### Driver Command Dispatch Mapping

```mermaid
graph TD
  NL["User natural language command"]
  CLI["Command line invocation (browse click @ref)"]
  Dispatcher["Driver dispatcher (resolve command name)"]
  Handler["Command handler module (mouseHandlers or snapshotHandlers)"]
  Validator["Zod schema parameter validation"]
  Manager["DriverSessionManager.activePage()"]
  CDP["Playwright/CDP invocation"]

  NL --> CLI
  CLI --> Dispatcher
  Dispatcher --> Validator
  Validator --> Handler
  Handler --> Manager
  Manager --> CDP
```

### Ref Resolution Mapping

```mermaid
graph TD
  RefInput["User ref input @0-12 or [0-12]"]
  CssSelector["CSS selector input"]
  ResolveSelectorFn["resolveSelector() helper"]
  XPathMapCache["Cached xpathMap for session"]
  SnapshotHandler["snapshotHandlers.snapshot() updates maps"]
  CDPUsage["CDP page command with resolved selector"]

  RefInput --> ResolveSelectorFn
  CssSelector --> ResolveSelectorFn
  ResolveSelectorFn --> XPathMapCache
  XPathMapCache --> CDPUsage
  SnapshotHandler --> XPathMapCache
```

Sources: All sections above.

---

# Page: Cloud Resource Management Commands

# Cloud Resource Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/base.ts](packages/cli/src/base.ts)
- [packages/cli/src/commands/cloud/contexts/add.ts](packages/cli/src/commands/cloud/contexts/add.ts)
- [packages/cli/src/commands/cloud/contexts/create.ts](packages/cli/src/commands/cloud/contexts/create.ts)
- [packages/cli/src/commands/cloud/contexts/delete.ts](packages/cli/src/commands/cloud/contexts/delete.ts)
- [packages/cli/src/commands/cloud/contexts/get.ts](packages/cli/src/commands/cloud/contexts/get.ts)
- [packages/cli/src/commands/cloud/contexts/list.ts](packages/cli/src/commands/cloud/contexts/list.ts)
- [packages/cli/src/commands/cloud/contexts/update.ts](packages/cli/src/commands/cloud/contexts/update.ts)
- [packages/cli/src/commands/cloud/sessions/create.ts](packages/cli/src/commands/cloud/sessions/create.ts)
- [packages/cli/src/commands/cloud/sessions/logs.ts](packages/cli/src/commands/cloud/sessions/logs.ts)
- [packages/cli/src/lib/cloud/api.ts](packages/cli/src/lib/cloud/api.ts)
- [packages/cli/src/lib/cloud/contexts-resolve.ts](packages/cli/src/lib/cloud/contexts-resolve.ts)
- [packages/cli/src/lib/cloud/contexts-store.ts](packages/cli/src/lib/cloud/contexts-store.ts)
- [packages/cli/src/lib/cloud/reduce-logs.ts](packages/cli/src/lib/cloud/reduce-logs.ts)
- [packages/cli/src/lib/identity.ts](packages/cli/src/lib/identity.ts)
- [packages/cli/src/lib/telemetry.ts](packages/cli/src/lib/telemetry.ts)
- [packages/cli/tests/reduce-logs.test.ts](packages/cli/tests/reduce-logs.test.ts)

</details>



This page documents the implementation, data flow, and architecture of the `browse cloud` command suite within the Stagehand CLI (`packages/cli`). The cloud command group bridges local developer workflows with the Browserbase cloud infrastructure, enabling remote session operations, project administration, persistent browser context management (including local named context aliases), extension configuration, secret management with HPKE encryption, and deterministic log reduction.

---

## 1. Cloud API Client and Authentication Layer

The cloud commands interact with the Browserbase cloud via a centralized API client built on the official Browserbase TypeScript SDK (`@browserbasehq/sdk`) [packages/cli/src/lib/cloud/api.ts:1-5](). This client is augmented by CLI-specific layers for configuration resolution, error handling, and attribution telemetry.

### Key Functions and Client Initialization

Located in `packages/cli/src/lib/cloud/api.ts`, these form the core of all `browse cloud` remote operations:

- **`resolveApiKey(args)`**: Resolves the Browserbase API key from explicit CLI flags or the `BROWSERBASE_API_KEY` environment variable. If missing, it throws a user-facing error instructing configuration [packages/cli/src/lib/cloud/api.ts:51-70]().
- **`attributionHeaders()`**: Returns HTTP headers attaching the CLI version and an anonymous per-installation UUID (`x-bb-install-id`) to attribute commands anonymously for telemetry and usage tracking. The install ID is resolved asynchronously on module load and injected when available [packages/cli/src/lib/cloud/api.ts:30-39]().
- **`createBrowserbaseClient(args)`**: Instantiates the Browserbase SDK client with the resolved API key, optional base URL override, and attribution headers. This client abstracts the remote API surfaces for sessions, contexts, projects, extensions, secrets, and more [packages/cli/src/lib/cloud/api.ts:80-89]().
- **`requestBrowserbase()`** / **`requestBrowserbaseJson()`**: Low-level HTTP request wrappers that handle network errors and parse JSON responses or raw data, enriching errors and telemetry accordingly [packages/cli/src/lib/cloud/api.ts:170-218]().

```mermaid
graph TD
    UserCmd["User CLI Command ('browse cloud ...')"] --> ResolveAPI["resolveApiKey() [packages/cli/src/lib/cloud/api.ts:51]"]
    ResolveAPI --> Attrib["attributionHeaders() [packages/cli/src/lib/cloud/api.ts:30]"]
    Attrib --> ClientInit["createBrowserbaseClient() [packages/cli/src/lib/cloud/api.ts:80]"]
    ClientInit --> ReqBB["requestBrowserbase() [packages/cli/src/lib/cloud/api.ts:170]"]
    ReqBB --> RemoteAPI["Browserbase Cloud REST API"]

    style UserCmd fill:#fff,stroke:#000,stroke-width:2px
    style ResolveAPI fill:#fff,stroke:#000,stroke-width:2px
    style Attrib fill:#fff,stroke:#000,stroke-width:2px
    style ClientInit fill:#fff,stroke:#000,stroke-width:2px
    style ReqBB fill:#fff,stroke:#000,stroke-width:2px
    style RemoteAPI fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Cloud Request Data Flow and Client Initialization.*

Sources:  
- [packages/cli/src/lib/cloud/api.ts:30-89,170-218]()  

---

## 2. Context Management and Local Named Context Aliases

Browserbase contexts are identified by opaque UUIDs with no server-side listing API. To provide human-friendly persistent aliases (e.g., `github`, `work-email`), the CLI maintains a local JSON store with contexts metadata and name-to-ID mappings.

### Context Store and Validation

Stored at a fixed path `(XDG_CONFIG_HOME||~/.config)/browserbase/contexts.json`, the context store manages a JSON object mapping names to context metadata:

- **Validation rules**: Context names must be 1–64 characters, start alphanumeric, allow letters, digits, dashes, underscores, and dots, and cannot look like a UUID to avoid conflicts with raw IDs [packages/cli/src/lib/cloud/contexts-store.ts:46-54]().
- **Atomic persistence**: Writes are done atomically by writing to a `.tmp` file with strict `0600` permissions before a rename to ensure consistency and privacy [packages/cli/src/lib/cloud/contexts-store.ts:138-156]().
- **Store path resolution**: The helper `contextsStorePath()` computes the path inside the config directory [packages/cli/src/lib/cloud/contexts-store.ts:60-64]().

### Reference Resolution and Typo Correction

Commands referencing contexts by `--context-id` or name employ a multi-step resolution:

1. **`resolveContextRefOrFail(ref)`** checks if the reference matches a saved name.
2. If not found, it determines if the string looks like a raw Browserbase UUID (passes through if yes).
3. Otherwise, it attempts to find close matches using Levenshtein distance (via `fastest-levenshtein`) and suggests alternatives if near matches exist.
4. If no matches, it proceeds with the raw string.
5. The function fails with a user-friendly error and "Did you mean?" hint if close names exist and the user input differs from any context [packages/cli/src/lib/cloud/contexts-resolve.ts:11-26]().

```mermaid
graph TD
    Input["Context Reference Input (ID or Name)"] --> CheckStore["resolveContextRefDetailed() [packages/cli/src/lib/cloud/contexts-store.ts]"]
    CheckStore --> FoundID{"Found in local store?"}
    FoundID -- Yes --> ReturnID["Return Browserbase UUID"]
    FoundID -- No --> UUIDShape{"Matches UUID format?"}
    UUIDShape -- Yes --> PassThrough["Pass raw ID to API [packages/cli/src/lib/cloud/contexts-resolve.ts:19]"]
    UUIDShape -- No --> Levenshtein["Compute Levenshtein Suggestions"]
    Levenshtein --> HasSuggestions{"Suggestions > 0?"}
    HasSuggestions -- Yes --> FailHint["Fail with 'Did you mean?' hint [packages/cli/src/lib/cloud/contexts-resolve.ts:21]"]
    HasSuggestions -- No --> PassThrough

    style Input fill:#fff,stroke:#000,stroke-width:2px
    style CheckStore fill:#fff,stroke:#000,stroke-width:2px
    style FoundID fill:#fff,stroke:#000,stroke-width:2px
    style ReturnID fill:#fff,stroke:#000,stroke-width:2px
    style UUIDShape fill:#fff,stroke:#000,stroke-width:2px
    style PassThrough fill:#fff,stroke:#000,stroke-width:2px
    style Levenshtein fill:#fff,stroke:#000,stroke-width:2px
    style HasSuggestions fill:#fff,stroke:#000,stroke-width:2px
    style FailHint fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Context Reference Resolution and Typo Correction Pipeline.*

### Commands Using Context Aliases

- **`browse cloud contexts create --name <name>`**: Creates a new context remotely, saves the returned UUID and creation timestamp locally [packages/cli/src/commands/cloud/contexts/create.ts:45-77]().
- **`browse cloud contexts list`**: Lists all locally saved context aliases with metadata in human-readable table or JSON format [packages/cli/src/commands/cloud/contexts/list.ts:27-47]().
- **`browse cloud contexts delete <ref>`**: Deletes a remote context by resolved ID and removes matching local aliases atomically [packages/cli/src/commands/cloud/contexts/delete.ts:26-50]().
- **`browse cloud contexts update <ref>`**: Updates remote context uploads or metadata, refreshing upload URLs [packages/cli/src/commands/cloud/contexts/update.ts:25-34]().

Sources:  
- [packages/cli/src/lib/cloud/contexts-store.ts]()  
- [packages/cli/src/lib/cloud/contexts-resolve.ts:11-26]()  
- [packages/cli/src/commands/cloud/contexts/create.ts:45-77]()  
- [packages/cli/src/commands/cloud/contexts/list.ts:27-47]()  
- [packages/cli/src/commands/cloud/contexts/delete.ts:26-50]()  
- [packages/cli/src/commands/cloud/contexts/update.ts:25-34]()  

---

## 3. Session Management and Log Reduction

Remote browser sessions provide persistent browsing environments on Browserbase infrastructure. The CLI supports lifecycle commands to create and manage sessions, as well as to retrieve and analyze their detailed logs.

### Session Creation Command

The **`browse cloud sessions create`** command enables creation of new remote browser sessions with fine-tuned options [packages/cli/src/commands/cloud/sessions/create.ts:138-204]():

- Flags support setting proxies, verified mode, advanced stealth, CAPTCHA solving, ad blocking, region selection, keep-alive, timeouts, context persistence, viewport size, session recording, session logging, and extension attachments.
- The `buildSessionCreateBody` function constructs the JSON request body consolidating all flags into the API's schema [packages/cli/src/commands/cloud/sessions/create.ts:44-93]().
- `applyCliAttribution` attaches anonymous CLI usage metadata—`browse_cli`, `cli_version`, and a stable `install_id` resolved via `resolveInstallId` from the identity module—to the `userMetadata` field, ensuring traceability without exposing user identity [packages/cli/src/commands/cloud/sessions/create.ts:107-136]().

### Sessions Logs Command and Log Reduction

The **`browse cloud sessions logs <session-id>`** command fetches the raw Chrome DevTools Protocol (CDP) event stream for a session. It supports flags:

- `--only-errors`: returns a filtered error-focused subset of logs.
- `--failed-requests`: further narrows errors to failed HTTP 4xx/5xx network requests.

This command uses the cloud client and calls `client.sessions.logs.list(sessionId)` [packages/cli/src/commands/cloud/sessions/logs.ts:43-43]().

### Log Reduction Algorithm (`reduceLogs`)

`reduceLogs` is a deterministic and allowlist-based reducer implemented in `packages/cli/src/lib/cloud/reduce-logs.ts` [packages/cli/src/lib/cloud/reduce-logs.ts:57-150](). It distills the raw CDP event firehose extending hundreds of events per session into high-signal logs for diagnostics without invoking any AI processing. It filters by event type, severity, and status, trims stacks, and deduplicates entries.

```mermaid
graph TD
    RawCDPLogs["Raw CDP Logs (Firehose)"] --> ReduceLogs["reduceLogs(raw, opts)"]
    ReduceLogs --> ConsoleAPICalled{"Runtime.consoleAPICalled"}
    ConsoleAPICalled -- Yes --> FilterConsole["Filter: error, warning, assert"]
    ReduceLogs --> ExceptionThrown{"Runtime.exceptionThrown"}
    ExceptionThrown -- Yes --> ExtractException["Extract exception details"]
    ReduceLogs --> LogEntryAdded{"Log.entryAdded"}
    LogEntryAdded -- Yes --> FilterLogEntry["Filter: error, warning"]
    ReduceLogs --> NetworkResponse{"Network.responseReceived"}
    NetworkResponse -- Yes --> FilterNetworkResponse["Filter: status >= 400"]
    ReduceLogs --> NetworkFailed{"Network.loadingFailed"}
    NetworkFailed -- Yes --> FilterNetworkFailed["Filter: !ERR_ABORTED"]

    FilterConsole --> TrimStack1["trimStack()"]
    ExtractException --> TrimStack2["trimStack()"]

    TrimStack1 --> Deduplicate["Deduplicate Records"]
    TrimStack2 --> Deduplicate
    FilterLogEntry --> Deduplicate
    FilterNetworkResponse --> Deduplicate
    FilterNetworkFailed --> Deduplicate

    Deduplicate --> ReducedLogs["Reduced High-Signal Logs"]

    style RawCDPLogs fill:#fff,stroke:#000,stroke-width:2px
    style ReduceLogs fill:#fff,stroke:#000,stroke-width:2px
    style ConsoleAPICalled fill:#fff,stroke:#000,stroke-width:2px
    style FilterConsole fill:#fff,stroke:#000,stroke-width:2px
    style ExceptionThrown fill:#fff,stroke:#000,stroke-width:2px
    style ExtractException fill:#fff,stroke:#000,stroke-width:2px
    style LogEntryAdded fill:#fff,stroke:#000,stroke-width:2px
    style FilterLogEntry fill:#fff,stroke:#000,stroke-width:2px
    style NetworkResponse fill:#fff,stroke:#000,stroke-width:2px
    style FilterNetworkResponse fill:#fff,stroke:#000,stroke-width:2px
    style NetworkFailed fill:#fff,stroke:#000,stroke-width:2px
    style FilterNetworkFailed fill:#fff,stroke:#000,stroke-width:2px
    style TrimStack1 fill:#fff,stroke:#000,stroke-width:2px
    style TrimStack2 fill:#fff,stroke:#000,stroke-width:2px
    style Deduplicate fill:#fff,stroke:#000,stroke-width:2px
    style ReducedLogs fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 3: Log Reduction Data Flow.*

Sources:  
- [packages/cli/src/commands/cloud/sessions/create.ts:44-136,138-204]()  
- [packages/cli/src/commands/cloud/sessions/logs.ts:40-57]()  
- [packages/cli/src/lib/cloud/reduce-logs.ts:57-150]()  
- [packages/cli/src/lib/identity.ts:35-49]()  

---

## 4. Projects and Extensions Commands

In addition to sessions and contexts, the CLI exposes management commands for Browserbase projects and browser extensions.

### Projects

`browse cloud projects` commands enable users to inspect and modify project metadata, access controls, and configurations via the Browserbase API. These commands use the same authenticated cloud API client instance generated by `createBrowserbaseClient()` [packages/cli/src/lib/cloud/api.ts:80-89]().

### Extensions

`browse cloud extensions` commands allow uploading, updating, and listing Chrome extensions deployed remotely, including support for unpacked or packed extensions to be attached to remote sessions.

Sources:  
- [packages/cli/src/lib/cloud/api.ts:80-89]()  

---

## 5. Secrets Management with HPKE Encryption

Project secrets are sensitive credentials managed within Browserbase projects. The `browse cloud secrets` commands provide secure local encryption and cloud upload capabilities.

### Secrets Commands

- **Create secret (`browse cloud secrets create <key>`)**: Encrypts the secret value using HPKE and uploads it to the cloud.
  - The secret value can be read from an environment variable (`--env`) or standard input (`--stdin`) with input handling utilities.
  - The secret is encrypted locally before sending the encrypted bytes to the Browserbase API.
  - The plaintext secret buffer is zeroed out in memory immediately after encryption, mitigating memory disclosure risks.
- **Delete secret**: Removes a project secret by ID using the cloud API.
- **Get secret**: Retrieves secret metadata without revealing secret values.

### Encryption Process

Local HPKE (Hybrid Public Key Encryption) encryption ensures the secret value is never transmitted or stored unencrypted on the server. The public key is fetched via the API, and the secret is encrypted before upload, guaranteeing confidentiality.

Sources:  
- [packages/cli/src/lib/cloud/api.ts:1-89]()  

---

# Summary Diagram: Natural Language "browse cloud" Commands to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Commands"
        sessions[Sessions Commands]
        contexts[Contexts Commands]
        projects[Projects Commands]
        extensions[Extensions Commands]
        secrets[Secrets Commands]
        logReduce[Log Reduction]
    end

    subgraph "Code Entities and Modules"
        cloudApi["packages/cli/src/lib/cloud/api.ts"]
        sessionsCreate["packages/cli/src/commands/cloud/sessions/create.ts"]
        contextsStore["packages/cli/src/lib/cloud/contexts-store.ts"]
        contextsResolve["packages/cli/src/lib/cloud/contexts-resolve.ts"]
        contextsCreate["packages/cli/src/commands/cloud/contexts/create.ts"]
        contextsList["packages/cli/src/commands/cloud/contexts/list.ts"]
        contextsDelete["packages/cli/src/commands/cloud/contexts/delete.ts"]
        contextsUpdate["packages/cli/src/commands/cloud/contexts/update.ts"]
        reduceLogs["packages/cli/src/lib/cloud/reduce-logs.ts"]
    end

    sessions --> sessionsCreate
    logReduce --> reduceLogs
    contexts --> contextsStore
    contexts --> contextsResolve
    contexts --> contextsCreate
    contexts --> contextsList
    contexts --> contextsDelete
    contexts --> contextsUpdate
    projects --> cloudApi
    extensions --> cloudApi
    secrets --> cloudApi
    sessionsCreate --> cloudApi
    contextsCreate --> cloudApi
    contextsList --> cloudApi
    contextsDelete --> cloudApi
    contextsUpdate --> cloudApi

    cloudApi -->|Creates| "Browserbase SDK Client"

    style sessions fill:#fff,stroke:#000,stroke-width:2px
    style contexts fill:#fff,stroke:#000,stroke-width:2px
    style projects fill:#fff,stroke:#000,stroke-width:2px
    style extensions fill:#fff,stroke:#000,stroke-width:2px
    style secrets fill:#fff,stroke:#000,stroke-width:2px
    style logReduce fill:#fff,stroke:#000,stroke-width:2px

    style cloudApi fill:#eee,stroke:#000,stroke-width:2px
    style sessionsCreate fill:#eee,stroke:#000,stroke-width:2px
    style contextsStore fill:#eee,stroke:#000,stroke-width:2px
    style contextsResolve fill:#eee,stroke:#000,stroke-width:2px
    style contextsCreate fill:#eee,stroke:#000,stroke-width:2px
    style contextsList fill:#eee,stroke:#000,stroke-width:2px
    style contextsDelete fill:#eee,stroke:#000,stroke-width:2px
    style contextsUpdate fill:#eee,stroke:#000,stroke-width:2px
    style reduceLogs fill:#eee,stroke:#000,stroke-width:2px
```

*Figure 4: Mapping Browse CLI Natural Language Commands to Code Modules and Key Functions.*

---

# Detailed Command and Module Relationships

```mermaid
graph TD
    browseCloud["`browse cloud` CLI commands"] --> createSession
    browseCloud --> sessionLogs
    browseCloud --> contextsCommands
    browseCloud --> projectsCommands
    browseCloud --> extensionsCommands
    browseCloud --> secretsCommands

    createSession["sessions create"] --> sessionsCreateTS["`packages/cli/src/commands/cloud/sessions/create.ts`"]
    sessionsCreateTS --> cloudApiClient["`packages/cli/src/lib/cloud/api.ts`"]

    sessionLogs["sessions logs"] --> reduceLogsFn["`packages/cli/src/lib/cloud/reduce-logs.ts`"]
    sessionLogs --> cloudApiClient

    contextsCommands --> contextsStoreTS["`packages/cli/src/lib/cloud/contexts-store.ts`"]
    contextsCommands --> contextsResolveTS["`packages/cli/src/lib/cloud/contexts-resolve.ts`"]
    contextsCommands --> contextsCreateTS["`packages/cli/src/commands/cloud/contexts/create.ts`"]
    contextsCommands --> contextsListTS["`packages/cli/src/commands/cloud/contexts/list.ts`"]
    contextsCommands --> contextsDeleteTS["`packages/cli/src/commands/cloud/contexts/delete.ts`"]
    contextsCommands --> contextsUpdateTS["`packages/cli/src/commands/cloud/contexts/update.ts`"]
    contextsCreateTS --> cloudApiClient
    contextsListTS --> cloudApiClient
    contextsDeleteTS --> cloudApiClient
    contextsUpdateTS --> cloudApiClient

    projectsCommands --> cloudApiClient
    extensionsCommands --> cloudApiClient
    secretsCommands --> cloudApiClient
```

*Figure 5: Detailed Relationships Between CLI Commands and Implementation Modules.*

Sources:  
- [packages/cli/src/lib/cloud/api.ts:1-236]()
- [packages/cli/src/lib/cloud/reduce-logs.ts:1-150]()
- [packages/cli/src/commands/cloud/sessions/create.ts:1-204]()
- [packages/cli/src/commands/cloud/sessions/logs.ts:1-58]()
- [packages/cli/src/lib/cloud/contexts-store.ts:1-198]()
- [packages/cli/src/lib/cloud/contexts-resolve.ts:1-26]()
- [packages/cli/src/commands/cloud/contexts/create.ts:1-77]()
- [packages/cli/src/commands/cloud/contexts/list.ts:1-47]()
- [packages/cli/src/commands/cloud/contexts/get.ts:1-37]()

---

# Page: Skills, Functions, and Templates

# Skills, Functions, and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/skills/show.ts](packages/cli/src/commands/skills/show.ts)
- [packages/cli/src/help.ts](packages/cli/src/help.ts)
- [packages/cli/src/lib/functions/dev.ts](packages/cli/src/lib/functions/dev.ts)
- [packages/cli/src/lib/functions/init.ts](packages/cli/src/lib/functions/init.ts)
- [packages/cli/src/lib/functions/publish.ts](packages/cli/src/lib/functions/publish.ts)
- [packages/cli/src/lib/skills/install.ts](packages/cli/src/lib/skills/install.ts)
- [packages/cli/src/lib/templates/api.ts](packages/cli/src/lib/templates/api.ts)
- [packages/cli/src/lib/templates/scaffold.ts](packages/cli/src/lib/templates/scaffold.ts)
- [packages/cli/tests/cli-functions-contract.test.ts](packages/cli/tests/cli-functions-contract.test.ts)
- [packages/cli/tests/cli-surface.test.ts](packages/cli/tests/cli-surface.test.ts)
- [packages/cli/tests/cli-templates.test.ts](packages/cli/tests/cli-templates.test.ts)
- [packages/cli/tests/helpers/platform.ts](packages/cli/tests/helpers/platform.ts)
- [packages/cli/tests/package-manifest.test.ts](packages/cli/tests/package-manifest.test.ts)
- [packages/cli/tests/skills-install.test.ts](packages/cli/tests/skills-install.test.ts)
- [packages/cli/tests/skills-show.test.ts](packages/cli/tests/skills-show.test.ts)
- [packages/cli/tests/skills.test.ts](packages/cli/tests/skills.test.ts)

</details>



This page documents the internal architecture, implementation, data flows, and command surfaces for the Browse CLI (`packages/cli`) components dedicated to the Browse.sh skills catalog, Browserbase Functions commands, and template scaffolding. These capabilities enable AI agents and developers to discover modular skills, package and deploy serverless browser functions, and scaffold new automation projects from the remote template registry.

---

## 1. Browse.sh Skills Catalog and Install Pipeline

The Browse.sh skills catalog provides modular, domain-specific instructions and scripts that AI agents can install and execute. The CLI exposes these capabilities through the `browse skills` command group (`add`, `find`, `install`, `list`, `show`).

### Catalog Discovery and Validation

Skills are identified in the format `<domain>/<task>`, e.g., `yelp.com/extract-reviews` [packages/cli/src/lib/skills/install.ts:88-94](). The parser enforces strict validation using regex patterns (`domainPattern` and `taskPattern`) that prevent directory traversal or malformed IDs [packages/cli/src/lib/skills/install.ts:22-23, 103-115](). This ensures only valid skill IDs reach the downstream installation stages.

The bundled CLI skill documentation is stored in `packages/cli/skills/browse/SKILL.md` and exposed via the `browse skills show` command, which safely reads and prints this Markdown file to stdout irrespective of the user's current working directory [packages/cli/src/commands/skills/show.ts:14-29](). This provides usage patterns, workflows, and troubleshooting tips essential for AI agents to invoke Browse CLI effectively.

### Installation Pipeline and Fallback Strategy

When a user or agent runs `browse skills add <skill>`, the install pipeline proceeds as follows:

1. **Skill ID Parsing**: `parseSkillId(rawSkillId)` verifies the skill identifier format and attaches the canonical skill ID to telemetry for attribution [packages/cli/src/lib/skills/install.ts:88-133]().

2. **Environment Prerequisite**: The pipeline ensures `npx` is installed by searching for the executable. If missing, it fails with a diagnostic message instructing installation of Node.js [packages/cli/src/lib/skills/install.ts:134-141]().

3. **Skill Files Fetch**: The pipeline queries the skills catalog API to fetch metadata about available skill files within a configurable fetch timeout (`BROWSE_SKILLS_FETCH_TIMEOUT_MS`, default 10 seconds) [packages/cli/src/lib/skills/install.ts:68, 82-86](). 

4. **Blob-based Skill Download**: If the catalog records a skill as found, the system downloads the skill's files from a blob storage backend (Vercel public blob storage) and installs the skill in a temporary directory [packages/cli/src/lib/skills/install.ts:19-20, 144-148](). The downloaded files are installed via running `npx skills add <path>` with live process feedback.

5. **Fallback Installation**: If the skill is not found or the catalog is temporarily unavailable — or if the skill ID is "generated"/suffix-shaped — the pipeline falls back to cloning the skill from the upstream GitHub project `browserbase/browse.sh` using `npx skills add browserbase/browse.sh --skill <id>` as a fallback [packages/cli/src/lib/skills/install.ts:61-64, 166-175]().

6. **Timeout and Failure Handling**: The child `npx skills add` installation step is executed with a hard timeout (`BROWSE_SKILLS_INSTALL_TIMEOUT_MS`, default 3 minutes). Failure cases (timeout or non-zero exit) fail with error messages that include the tail of captured output to aid debugging. This approach ensures robust telemetry and user feedback [packages/cli/src/lib/skills/install.ts:67, 75-80, 204-229]().

```mermaid
%% Diagram: Browse.sh Skills Install Pipeline
graph TD
    UserCmd["User/Agent: browse skills add <skill>"] --> Parse["parseSkillId(rawSkillId)"]
    Parse --> CheckNpx["findExecutable('npx')"]
    CheckNpx --> Fetch["fetchSkillFiles(skill)"]
    Fetch -->|status = found| BlobDL["downloadBlobSkill()"]
    Fetch -->|status = fallback/unavailable| GitFallback["npx skills add browserbase/browse.sh --skill <id>"]
    BlobDL --> RunInstall["runSkillsInstall(npxPath, args)"]
    GitFallback --> RunInstall
    RunInstall --> TimeoutCheck{"Timed out or Exit != 0?"}
    TimeoutCheck -->|Yes| Fail["fail(skill_install_failed)"]
    TimeoutCheck -->|No| Success["Telemetry: completion recorded"]

    style UserCmd fill:#f9f,stroke:#333,stroke-width:2px
    style Parse fill:#fcf,stroke:#333,stroke-width:1px
    style RunInstall fill:#fcf,stroke:#333,stroke-width:1px
```

Sources: [packages/cli/src/lib/skills/install.ts:19-175](), [packages/cli/src/lib/skills/install.ts:204-229](), [packages/cli/src/commands/skills/show.ts:14-29]()

---

## 2. Browserbase Functions Commands

Browserbase Functions allow packaging and deploying serverless browser automation functions. The CLI offers comprehensive commands within the `browse functions` group for project scaffolding, development, publishing, and invocation.

### Command Overview and Workflows

- **`functions init`**: Bootstraps a local function project with scaffolding files including `package.json`, `.env`, TypeScript starter code, `.gitignore`, and configuration [packages/cli/src/lib/functions/init.ts:87-180](). This initializes the development environment with dependencies such as `@browserbasehq/sdk-functions`, `@browserbasehq/stagehand`, and `zod` for schema validation.

- **`functions dev`**: Starts a local dev server that allows live testing and debugging of functions before deployment [packages/cli/src/lib/functions/dev.ts:1-244]().

- **`functions publish <entrypoint>`**: Packages the function code directory into a compressed tarball archive excluding typical ignored files (`node_modules/`, `.git/`, logs, build directories, `.browserbase/`), uploads it via multi-part form data to the Browserbase Functions API, and polls the build status [packages/cli/src/lib/functions/publish.ts:70-250](). It supports a `--dry-run` mode to inspect packaged files without actual upload or publish.

- **`functions invoke <functionId>`**: Invokes a deployed function by sending invocation parameters and then polls for invocation results, allowing remote dynamic execution of browser automation tasks as functions.

### Build and Invocation Data Flow

The function publishing process involves:

1. **File Enumeration & Ignoring**: The directory tree is scanned applying ignore patterns to exclude unwanted paths (e.g., `node_modules/`, `.git/`) to create a minimal deployment archive [packages/cli/src/lib/functions/publish.ts:53-68, 200-203]().

2. **Package-lock Generation**: If a `package-lock.json` is missing but `package.json` is present, a temporary directory is created and an `npm install --package-lock-only --omit-lockfile-registry-resolved` command is run to generate a sanitized lockfile for reproducibility inside the builder environment [packages/cli/src/lib/functions/publish.ts:205-248]().

3. **Archive Creation**: A `.tar.gz` archive is created using `archiver` with gzip compression, including files determined previously. If a generated lockfile exists, it is injected instead of the local one [packages/cli/src/lib/functions/publish.ts:147-198]().

4. **Build Upload & Polling**: The multi-part form data with metadata and archive is posted to `/v1/functions/builds`. The CLI then polls `/v1/functions/builds/:id` every 2 seconds, up to a timeout, querying until the build `status` changes from `PENDING`/`RUNNING` to a terminal state (`COMPLETED` or `FAILED`) [packages/cli/src/lib/functions/publish.ts:70-145](). On failure, telemetry is updated and process exit is non-zero.

5. **Invocation**: Invocations follow a similar async request/response polling pattern to execute deployed code remotely.

```mermaid
%% Diagram: Browserbase Functions Publish and Invoke Flow
graph TD
    CliPub["browse functions publish index.ts"] --> FileEnum["List files with ignore patterns"]
    FileEnum --> LockGen["Optional: generate package-lock.json"]
    LockGen --> Archive["Create tar.gz archive"]
    Archive --> PostBuild["POST /v1/functions/builds - upload archive"]
    PostBuild --> PollBuild["Poll /v1/functions/builds/:id for status"]
    PollBuild --> StatusCheck{"Status COMPLETED?"}
    StatusCheck -->|No (PENDING/RUNNING)| PollBuild
    StatusCheck -->|Yes| BuildComplete["Return build details"]
    BuildComplete --> CliInvoke["browse functions invoke <fn_id>"]
    CliInvoke --> PostInvoke["POST /v1/functions/:id/invoke"]
    PostInvoke --> PollInvoke["Poll invocation status"]
    PollInvoke --> InvokeComplete["Return invocation results"]

    style CliPub fill:#f9f,stroke:#333,stroke-width:2px
    style PostBuild fill:#fcf,stroke:#333,stroke-width:1px
    style PostInvoke fill:#fcf,stroke:#333,stroke-width:1px
```

Sources: [packages/cli/src/lib/functions/publish.ts:70-250](), [packages/cli/src/lib/functions/init.ts:87-180](), [packages/cli/src/lib/functions/dev.ts:1-244]()

---

## 3. Template Scaffolding and Discovery

The Browse CLI supports scaffolding new automation projects using templates sourced from the Browserbase template registry. The commands `browse templates list`, `browse templates find`, and `browse templates clone` allow searching and bootstrapping projects.

### Template API Integration

The `listTemplates()` and `getTemplate()` API client functions reside in `packages/cli/src/lib/templates/api.ts`. They perform HTTP requests to the templates catalog, by default querying `https://www.browserbase.com/api/templates`, with override support from the environment variable `BROWSERBASE_TEMPLATES_API` [packages/cli/src/lib/templates/api.ts:3, 60-62]().

Notably, the CLI requests with the query parameter `scope=all` to override the default templates API behavior that otherwise restricts to playground templates, ensuring the CLI gets the full available template catalog [packages/cli/src/lib/templates/api.ts:30-40]().

The API returns a list of templates including metadata such as slug, title, description, categories, commands, tags, and scaffolding steps.

### Template Operations Summary

| Command                     | Implementation Function             | API Endpoint / Parameters                 | Output Format            |
|-----------------------------|-----------------------------------|------------------------------------------|--------------------------|
| `browse templates list`      | `listTemplates()` [packages/cli/src/lib/templates/api.ts]()         | `GET /?scope=all&category=...&tag=...`  | Table or JSON            |
| `browse templates find <slug>` | `getTemplate()` [packages/cli/src/lib/templates/api.ts]()          | `GET /:slug`                             | Detail view or JSON      |
| `browse templates clone <slug>`| `cloneTemplate()` [packages/cli/src/lib/templates/scaffold.ts]()   | Template source clone + scaffolding      | Creates local project dir |

### Scaffolding Implementation

The `cloneTemplate()` function in `packages/cli/src/lib/templates/scaffold.ts` supports bootstrapping a project directory from a specified remote template manifest. It first resolves the appropriate language—`typescript` or `python`—depending on template tags and user overrides [packages/cli/src/lib/templates/scaffold.ts:33-55]().

It then runs the corresponding scaffolder command (e.g., `npx create-browser-app@latest` for TypeScript or `uvx create-browser-app` for Python) under the hood, passing arguments for project name and template slug [packages/cli/src/lib/templates/scaffold.ts:160-198](). Post scaffolding, it finds the created directory (renaming if necessary) and generates human-friendly next steps instructions for the user, such as `npm install` or `uv venv && uv pip install -r requirements.txt` depending on the detected package manager [packages/cli/src/lib/templates/scaffold.ts:57-127, 251-352]().

### Example Templates

Some example templates include:
- `amazon-product-scraping`: Scrapes Amazon product search results.
- `dynamic-form-filling`: AI-powered form automation.
- `google-trends-keywords`: Extracts trending keywords from Google Trends.

These templates contain metadata like categories, commands, tags, and step descriptions to assist discovery by agents and users [packages/cli/tests/cli-templates.test.ts:29-70]().

```mermaid
%% Diagram: Template Catalog and Scaffolding Pipeline
graph TD
    UserList["User/Agent: browse templates list --tag Python"] --> ListApi["listTemplates()"]
    ListApi --> ReqTemplates["requestTemplatesJson with scope=all"]
    ReqTemplates --> ParseResp["parseTemplatesResponse()"]
    ParseResp --> FormatOut["Output Table or JSON"]

    UserClone["User/Agent: browse templates clone <slug>"] --> ResolveLang["resolveTemplateLanguage()"]
    ResolveLang --> GetScaffolder["getScaffolder()"]
    GetScaffolder --> RunScaffolder["runCommand('create-browser-app')"]
    RunScaffolder --> FindProjectDir["findCreatedProjectDir()"]
    FindProjectDir --> RenameIfNeeded["rename() if directory name differs"]
    RenameIfNeeded --> BuildNextSteps["buildNextSteps()"]
    BuildNextSteps --> DisplayNextSteps["Return CloneTemplateResult with nextSteps"]

    style UserList fill:#f9f,stroke:#333,stroke-width:2px
    style UserClone fill:#f9f,stroke:#333,stroke-width:2px
    style ListApi fill:#fcf,stroke:#333,stroke-width:1px
    style ReqTemplates fill:#fcf,stroke:#333,stroke-width:1px
    style ResolveLang fill:#fcf,stroke:#333,stroke-width:1px
    style GetScaffolder fill:#fcf,stroke:#333,stroke-width:1px
    style RunScaffolder fill:#fcf,stroke:#333,stroke-width:1px
    style BuildNextSteps fill:#fcf,stroke:#333,stroke-width:1px
```

Sources: [packages/cli/src/lib/templates/api.ts:30-147](), [packages/cli/tests/cli-templates.test.ts:29-137](), [packages/cli/src/lib/templates/scaffold.ts:33-198]()

---

## Sources
- [packages/cli/src/lib/skills/install.ts]()
- [packages/cli/src/commands/skills/show.ts]()
- [packages/cli/src/lib/functions/publish.ts]()
- [packages/cli/src/lib/functions/init.ts]()
- [packages/cli/src/lib/functions/dev.ts]()
- [packages/cli/tests/cli-functions-contract.test.ts]()
- [packages/cli/tests/cli-templates.test.ts]()
- [packages/cli/src/lib/templates/api.ts]()
- [packages/cli/src/lib/templates/scaffold.ts]()

---

# Page: CLI Telemetry, Diagnostics, and Self-Healing

# CLI Telemetry, Diagnostics, and Self-Healing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/.prettierignore](packages/cli/.prettierignore)
- [packages/cli/.prettierrc](packages/cli/.prettierrc)
- [packages/cli/eslint.config.mjs](packages/cli/eslint.config.mjs)
- [packages/cli/src/base.ts](packages/cli/src/base.ts)
- [packages/cli/src/lib/cloud/api.ts](packages/cli/src/lib/cloud/api.ts)
- [packages/cli/src/lib/driver/commands/network.ts](packages/cli/src/lib/driver/commands/network.ts)
- [packages/cli/src/lib/driver/network-capture.ts](packages/cli/src/lib/driver/network-capture.ts)
- [packages/cli/src/lib/driver/network-cdp-sidecar.ts](packages/cli/src/lib/driver/network-cdp-sidecar.ts)
- [packages/cli/src/lib/telemetry.ts](packages/cli/src/lib/telemetry.ts)
- [packages/cli/tests/network-capture.test.ts](packages/cli/tests/network-capture.test.ts)
- [packages/cli/tests/network-cdp-sidecar.test.ts](packages/cli/tests/network-cdp-sidecar.test.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)

</details>



This page documents the production operational systems within the `packages/cli` module of Stagehand. It covers anonymous installation tracking and attribution, PostHog telemetry reporting, structured error classification and remediation hints, programmatic diagnostics via `browse doctor`, exponential backoff retry logic, daemon recovery mechanisms, and network capture workflows.

## Purpose and Scope

The CLI runtime incorporates robust telemetry, diagnostic tooling, and self-healing daemon architectures to ensure reliable execution in both local environments and remote cloud configurations (Browserbase). The core subsystems detailed here operate autonomously to recover from failures, report structured metrics, and provide developers with actionable troubleshooting insights.

Sources: [packages/cli/src/lib/telemetry.ts:1-201](), [packages/cli/src/lib/cloud/api.ts:20-22]()

---

## Install-ID Identity and Attribution

To track usage metrics while maintaining strict user anonymity, the CLI manages a persistent installation identifier (`install-id`). This identity is resolved asynchronously during startup and stamped onto remote cloud requests and telemetry payloads.

### Attribution Data Flow

```mermaid
graph TD
    CLIInvocation["CLI Invocation"] --> ResolveID["resolveInstallId()<br/>packages/cli/src/lib/cloud/api.ts:20-22"]
    ResolveID -->|"Read/Create Disk ID"| InstallIDCache["Install ID Cache"]
    InstallIDCache -->|"Cloud Session userMetadata with install_id"| RemoteSession["Remote Session Options<br/>packages/cli/src/lib/cloud/api.ts:20-22"]
    InstallIDCache -->|"API Requests Attribution Headers"| AttribHeaders["attributionHeaders()<br/>packages/cli/src/lib/cloud/api.ts:30-38"]
    AttribHeaders --> BrowserbaseAPI["Browserbase Cloud API"]
    RemoteSession --> BrowserbaseAPI
```

- **`resolveInstallId()`**: Reads or creates a local persistent UUID representing the CLI install from disk asynchronously, cached for efficiency [packages/cli/src/lib/cloud/api.ts:20-22]().

- **Attribution Headers**: When the CLI issues HTTP API requests to Browserbase cloud services, it includes the `x-bb-install-id` header with the cached install ID and `x-bb-client` identifying this as `browse-cli` with version [packages/cli/src/lib/cloud/api.ts:30-38]().

- **Remote Session Metadata**: For remote cloud browsing sessions, metadata includes `install_id` and CLI version flags to attribute usage remotely [packages/cli/src/lib/cloud/api.ts:20-22]().

This tracking enables the Browserbase backend and telemetry systems to measure installation counts and usage patterns without compromising user privacy or requiring personally identifiable information.

Sources: [packages/cli/src/lib/cloud/api.ts:12-38]()

---

## PostHog Telemetry and Result Codes

Stagehand’s CLI integrates with PostHog for telemetry capturing lifecycles of commands, including invocation, completion, and failure, without sending sensitive user data such as raw CLI arguments, URLs, or selectors.

### Telemetry Event Architecture

| Event Name           | Trigger & Source                                      | Captured Properties                                                                                  |
|----------------------|------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| `cli.command_invoked`  | On command class resolution/start [packages/cli/src/lib/telemetry.ts:79-92]() | `commandPath`, `topLevelCommand`, `leafCommand`, platform, node version, CLI version                  |
| `cli.command_completed`| On command exit [packages/cli/src/lib/telemetry.ts:103-133]()          | `exitCode`, `success`, error classification, duration, recordedError                                  |
| `cli.command_not_found`| On unknown command token [packages/cli/src/lib/telemetry.ts:140-157]() | Sanitized attempted command and suggestion (no raw argv or secrets)                                  |

- **Transport and Privacy**: Telemetry events are posted to `https://us.i.posthog.com` with a timeout of 400ms to avoid delaying CLI operations. Telemetry disables itself via environment variables to respect user opt-out [packages/cli/src/lib/telemetry.ts:8-12,188-198]().

- **Error Recording**: CLI records runtime or oclif framework error metadata for richer analytic signals with structured codes [packages/cli/src/lib/telemetry.ts:94-101]().

- **Installation Identity**: Telemetry includes the distinct install ID resolved via `resolveInstallId`, linking anonymous user data over time [packages/cli/src/lib/telemetry.ts:160-166]().

### Telemetry Event Flow

```mermaid
flowchart LR
    CLIInvocation["browse CLI command start"]
    CLIInvocation --> RecordInvoked["captureCommandInvoked()"]
    RecordInvoked --> AwaitTelemetry["async send to PostHog"]
    CLIExecution["command running..."]
    CLIExecution --> CommandEnd["browse CLI command end"]
    CommandEnd --> CaptureComplete["captureCommandCompleted()"]
    CaptureComplete --> AwaitTelemetry
    ErrorRecord["recordCommandError()"] --> CaptureComplete
```

Sources: [packages/cli/src/lib/telemetry.ts:1-201]()

---

## Structured Error Hints and Error Classification

The CLI maps underlying error classes and HTTP status codes to actionable error categories with remediation guidance.

### Remote Initialization Error Classification

The function `classifyBrowserbaseHttpFailure()` or related error-handling helpers inspect SDK errors and HTTP status codes to categorize failure reasons:

| Result Code              | HTTP Status | Description                                                   | CLI Behavior & Remedy                                                  |
|-------------------------|-------------|---------------------------------------------------------------|------------------------------------------------------------------------|
| `remote_auth_401`         | 401         | API key rejected by Browserbase.                             | Prompt user to check/set `BROWSERBASE_API_KEY` or switch to `--local`. |
| `remote_auth_403`         | 403         | Access denied due to project access, plan limits, or evals. | Notify insufficient API access or plan; recommend project/plan setup. |
| `remote_session_create_failed` | Other       | Generic cloud session creation failure.                     | Suggest running `browse doctor` and checking network/key setup.        |

This classification helps automate user feedback and telemetry tagging for cloud usage issues.

Sources: [packages/cli/src/lib/cloud/api.ts:200-209]()

---

## Programmatic Diagnostics (`browse doctor`)

The CLI’s `browse doctor` command introspects the local environment, driver daemon state, and cloud API to provide a structured health report.

### Diagnostic Architecture

```mermaid
graph LR
    Doctor["browse doctor command"]
    Doctor --> DaemonCheck["Daemon Liveness & Status"]
    Doctor --> TargetCheck["Driver Target Compatibility"]
    Doctor --> BrowserCheck["Local Chrome Discovery & CDP Probe"]
    Doctor --> CloudCheck["Browserbase Cloud API Connectivity"]

    DaemonCheck -->|Unresponsive PID| FixDaemon["Fix: 'browse stop --session <id> --force'"]
    TargetCheck -->|Conflicting flags| FixTarget["Error: Mismatched target flags"]
    CloudCheck -->|Missing API key| FixCloud["Error: BROWSERBASE_API_KEY required"]
```

- **Daemon Inspection**: Reads PID, socket, and lock files. Checks if process is alive and the IPC socket responds before declaring daemon status [packages/cli/src/lib/cloud/api.ts:1-10]() (daemon diagnostics and driver layers).

- **Target & Mode Resolution**: Validates target flags compatibility and driver target status with fallback suggestions. Detects stale targets and mismatches.

- **Local Chrome & CDP Tests**: Attempts discovery of local Chrome executables and probes CDP endpoints for liveliness.

- **Cloud API Access**: Tests Browserbase API connectivity, API key presence, and authentication.

Sources: [packages/cli/src/lib/cloud/api.ts:1-10]()

---

## Retry/Backoff and Daemon Recovery

To avoid rapid failure loops during browser launch or daemon startup, the CLI implements exponential backoff and connection checks.

### Daemon Stale State Detection

The client-side daemon tooling performs liveness checks for the daemon:
1. Test socket connectability with a quick timeout.
2. Send a protocol-level status ping on the socket connection.

If either step fails, stale daemon lock files, PID files, and sockets are cleaned up automatically to enable a fresh daemon spawn.

Sources: [packages/cli/src/lib/cloud/api.ts:1-10]()

---

## Network Capture

The CLI supports network traffic capture leveraged primarily for debugging and inspection.

### Architecture Overview

- Each driver session creates a `NetworkCapture` instance uniquely associated with the session ID [packages/cli/src/lib/driver/network-capture.ts:42-57]().

- Internally, `NetworkCapture` manages a persistent browser-level CDP WebSocket connection via the `NetworkCdpSidecar` class which is shared across page targets, maintaining the connection open across multiple `network off` / `network on` cycles [packages/cli/src/lib/driver/network-capture.ts:42-161](), [packages/cli/src/lib/driver/network-cdp-sidecar.ts:42-220]().

- Network events such as `Network.requestWillBeSent`, `Network.responseReceived`, `Network.loadingFinished`, and `Network.loadingFailed` are subscribed to and serialized into JSON files on disk, preserving request/response headers, payloads, and timing information for postmortem analysis [packages/cli/src/lib/driver/network-capture.ts:105-116]().

### Network Capture Command Integration

- The CLI exposes commands `network.on`, `network.off`, `network.path`, and `network.clear` which respectively start capture, stop capture, print capture directory path, and clear captured data [packages/cli/src/lib/driver/commands/network.ts:3-21]().

- These commands interact with the underlying `NetworkCapture` and its sidecar to perform the necessary operations [packages/cli/src/lib/driver/commands/network.ts:3-21]().

### Network Capture Lifecycle Diagram

```mermaid
flowchart TD
    Start["DriverSessionManager.startNetworkCapture()"]
    Start --> CreateCap["new NetworkCapture(session, sidecar)"]
    CreateCap --> EnableCap["NetworkCapture.enable(page, websocketUrl)<br/>packages/cli/src/lib/driver/network-capture.ts:59-65"]
    EnableCap --> AttachSidecar["NetworkCdpSidecar.attach(websocketUrl, targetId)<br/>packages/cli/src/lib/driver/network-cdp-sidecar.ts:58-69"]
    AttachSidecar --> CDPSocket["Persistent Browser CDP WebSocket"]
    CDPSocket --> SubscribeEvents["Subscribe Network Events<br/>packages/cli/src/lib/driver/network-capture.ts:105-116"]
    SubscribeEvents --> WriteFiles["Serialize requests/responses to disk"]
    CaptureActive["Network capture ongoing"]
    EnableCap --> CaptureActive
    DisableCap["NetworkCapture.disable()<br/>packages/cli/src/lib/driver/network-capture.ts:68-74"] --> DetachSidecar["NetworkCdpSidecar.detach()<br/>packages/cli/src/lib/driver/network-cdp-sidecar.ts:122-128"]
    DetachSidecar --> CloseCap["NetworkCapture.close()<br/>packages/cli/src/lib/driver/network-capture.ts:158-161"]
```

Sources:  
[packages/cli/src/lib/driver/network-capture.ts:42-161](),  
[packages/cli/src/lib/driver/network-cdp-sidecar.ts:42-220](),  
[packages/cli/src/lib/driver/commands/network.ts:3-21]()

---

## Summary Diagram: Natural Language Features to Code Entities

```mermaid
graph TD
    NL_InstallID["Install-ID Identity in CLI"] --> resolveInstallId["resolveInstallId() <packages/cli/src/lib/cloud/api.ts:20-22>"]
    NL_InstallID --> attributionHeaders["attributionHeaders() <packages/cli/src/lib/cloud/api.ts:30-38>"]

    NL_Telemetry["PostHog Telemetry Events"] --> captureInvoked["captureCommandInvoked() <packages/cli/src/lib/telemetry.ts:79-92>"]
    NL_Telemetry --> captureCompleted["captureCommandCompleted() <packages/cli/src/lib/telemetry.ts:103-133>"]
    NL_Telemetry --> recordError["recordCommandError() <packages/cli/src/lib/telemetry.ts:94-101>"]

    NL_NetworkCapture["Network Capture"] --> NetworkCaptureClass["NetworkCapture <packages/cli/src/lib/driver/network-capture.ts:42-161>"]
    NL_NetworkCapture --> SidecarClass["NetworkCdpSidecar <packages/cli/src/lib/driver/network-cdp-sidecar.ts:42-220>"]
    NL_NetworkCapture --> NetworkCommands["networkHandlers <packages/cli/src/lib/driver/commands/network.ts:3-21>"]
```

## Summary Diagram: Telemetry and Self-Healing Workflow

```mermaid
sequenceDiagram
    participant CLI as browse CLI
    participant Telemetry as PostHog Telemetry
    participant Browserbase as Browserbase Cloud API
    participant NetworkCap as NetworkCapture/Sidecar

    CLI->>CLI: resolveInstallId()
    CLI->>Browserbase: API requests with attribution headers (x-bb-install-id)
    CLI->>Telemetry: captureCommandInvoked()
    CLI->>NetworkCap: Enable/Disable network capture
    NetworkCap->>Browserbase: CDP Network events
    CLI->>Telemetry: captureCommandCompleted() or captureCommandNotFound()
```

Sources: [packages/cli/src/lib/cloud/api.ts:20-38](), [packages/cli/src/lib/telemetry.ts:79-133](), [packages/cli/src/lib/driver/network-capture.ts:42-161]()

---

## References and Sources

- Installation ID and attribution: [packages/cli/src/lib/cloud/api.ts:12-38]()  
- PostHog telemetry integration: [packages/cli/src/lib/telemetry.ts:1-201]()  
- Network capture implementation: [packages/cli/src/lib/driver/network-capture.ts:42-161](), [packages/cli/src/lib/driver/network-cdp-sidecar.ts:42-220](), [packages/cli/src/lib/driver/commands/network.ts:3-21]()

---

# Page: Evaluation and CI/CD

# Evaluation and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [packages/evals/README.md](packages/evals/README.md)
- [packages/evals/core/targets/browserbase.ts](packages/evals/core/targets/browserbase.ts)
- [packages/evals/framework/benchHarness.ts](packages/evals/framework/benchHarness.ts)
- [packages/evals/framework/providerConcurrency.ts](packages/evals/framework/providerConcurrency.ts)
- [packages/evals/framework/runner.ts](packages/evals/framework/runner.ts)
- [packages/evals/framework/verifierAdapter.ts](packages/evals/framework/verifierAdapter.ts)
- [packages/evals/lib/AISdkClientWrapped.ts](packages/evals/lib/AISdkClientWrapped.ts)
- [packages/evals/package.json](packages/evals/package.json)
- [packages/evals/tests/core/browserbase-target.test.ts](packages/evals/tests/core/browserbase-target.test.ts)
- [packages/evals/tests/framework/benchHarness.test.ts](packages/evals/tests/framework/benchHarness.test.ts)
- [packages/evals/tests/framework/providerConcurrency.test.ts](packages/evals/tests/framework/providerConcurrency.test.ts)
- [packages/evals/tests/framework/runnerProgressEvents.test.ts](packages/evals/tests/framework/runnerProgressEvents.test.ts)
- [packages/evals/tests/tui/run.test.ts](packages/evals/tests/tui/run.test.ts)
- [packages/evals/tui/commands/core.ts](packages/evals/tui/commands/core.ts)
- [packages/evals/tui/commands/run.ts](packages/evals/tui/commands/run.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of Stagehand's evaluation framework and continuous integration/continuous deployment (CI/CD) pipeline. Stagehand leverages a robust evaluation architecture that combines deterministic core tests with benchmark agent suites to ensure quality and measure capabilities [packages/evals/README.md:1-5](). This infrastructure is complemented by automated GitHub Actions workflows enforcing quality gates, workspace change filtering, and platform-specific testing [.github/workflows/ci.yml:1-45]().

As a PARENT page, this document outlines the high-level architecture and links to detailed child pages:
- [Evaluation System Architecture](#10.1) — Two-tier eval framework: EvalTask, categories, harness registry, tool surfaces, task discovery, suites, datasets, benchPlanner.
- [Running Evaluations](#10.2) — Evals CLI/TUI: run/list/config/experiments commands, flags parsing, welcome screen, doctor, REPL, tracing.
- [CI/CD Pipeline and Quality Gates](#10.3) — GitHub Actions workflows, determine-changes filters, extension-drift, python-wheel-smoke, external contributor PR workflows, coverage actions.
- [Verifier and Trajectory System](#10.4) — V3Evaluator, Verifier gates, Trajectory/TrajectoryStep, Rubric scoring and cache, trajectory persistence, benchmark datasets.
- [External Agent Runners and Adapters](#10.5) — External harness runners and tool adapters in packages/evals/framework and their shared externalRunner/adapter contracts.

Sources:
[packages/evals/README.md:1-5](), [.github/workflows/ci.yml:1-45]()

---

## System Overview

Stagehand's validation and testing infrastructure consists of three key subsystems that work together to maintain code quality and advance capabilities:

1. **Evaluation Framework (`packages/evals`):**  
   A two-tier harness structure validates Stagehand's core primitives (`act`, `extract`, `observe`) as well as more complex LLM agent trajectories. The framework supports lightweight deterministic tests in the core tier alongside external agent benchmarks in the bench tier. A rich CLI and text-based UI provide interfaces to run and inspect evaluations, featuring telemetry and tracing integrations with Braintrust, OpenTelemetry, and LangSmith systems [packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:33-45]().

2. **CI/CD Pipeline (`.github/workflows`):**  
   Automated GitHub Actions workflows implement quality gates that include linting, formatting checks, typechecking, test execution, and protocol synchronization verification. The central `determine-changes` job efficiently filters which tests and builds need to run based on changed files, optimizing pipeline run times [.github/workflows/ci.yml:27-87]().

3. **Build and Release Orchestration:**  
   The monorepo build uses Turbo to manage task dependency graphs and coordinate incremental builds across packages. Changesets maintain multi-language release versions synchronizing TypeScript, Python, and Go SDKs and applications [package.json:16-31](), [turbo.json:1-14]().

Sources:  
[packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:33-45](), [.github/workflows/ci.yml:27-87](), [package.json:16-31](), [turbo.json:1-14]()

---

## Architecture Overview

At its core, the evaluation system leverages automatic task discovery and a unified runner that supports distinct execution logic for core deterministic tests vs. bench agent harnesses. Tasks are organized by categories and tiers, with rich meta tags and configurations to support granular CLI filtering and reporting [packages/evals/README.md:5-6](), [packages/evals/framework/benchHarness.ts:77-100]().

### CI/CD Workflow and Evaluation Command Mapping

```mermaid
graph TB
    subgraph "CI_Environment [.github/workflows/ci.yml]"
        GITHUB["GitHub Actions PR Workflow"]
        DETERMINE_CHANGES["determine-changes job"]
        TURBO["Turbo test-evals task [turbo.json]"]
        GITHUB --> DETERMINE_CHANGES --> TURBO
    end

    subgraph "Evaluation_Framework [packages/evals]"
        TURBO --> EVALS_CLI["evals CLI binary [packages/evals/package.json]"]
        EVALS_CLI --> DISCOVERY["discoverTasks() [runner.ts]"]
        DISCOVERY --> TASKS["Core & Bench Task Registry"]
        EVALS_CLI --> RUN_OPTIONS["RunEvalsOptions [runner.ts]"]
        RUN_OPTIONS --> EXECUTE["executeTask()"]
    end

    subgraph "Harness_Execution"
        EXECUTE --> CORE["executeCoreTask()"]
        EXECUTE --> BENCH["executeBenchTask()"]
        BENCH --> HARNESS["Harness BenchHarness"]
        HARNESS --> STAGEHAND_INSTANCE["stagehand SDK"]
        HARNESS --> CLAUDE_CODE["claude_code harness"]
        HARNESS --> CODEX["codex harness"]
    end

    EXECUTE --> TRACED["tracedSpan [braintrust.ts]"]
    TRACED --> TELEMETRY["Braintrust or OpenTelemetry"]
```

This diagram maps CI workflows and Turbo build tasks (`[turbo.json]`) to evaluation entry points (`[packages/evals/package.json]`) and runner functions (`[runner.ts]`).

Sources:  
[packages/evals/framework/benchHarness.ts:77-100](), [packages/evals/package.json:6-8](), [turbo.json:1-14](), [.github/workflows/ci.yml:1-45]()

---

### Evaluation Runtime: Bridging Natural Language to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserIntent["User Command 'evals run act'"]
        DiscoveredTask["DiscoveredTask (bench tier)"]
        Category["primaryCategory 'act'"]
        UserIntent --> DiscoveredTask --> Category
    end

    subgraph "Code_Entity_Space"
        DiscoveredTask --> GenTests["generateTestcases() [runner.ts]"]
        GenTests --> TC["Testcase Object"]
        TC --> EvalInput["EvalInput Data Structure"]
        EvalInput --> ResolveModel["resolveUnambiguousModel() [trajectoryGroup.ts]"]
    end

    subgraph "Telemetry_and_Tracing"
        ResolveModel --> Span["tracedSpan() [braintrust.ts]"]
        Span --> WrappedAISDK["AISdkClientWrapped [AISdkClientWrapped.ts]"]
        WrappedAISDK --> GenText["ai.generateText()"]
        WrappedAISDK --> GenObject["ai.generateObject()"]
    end
```

This diagram illustrates how user intent and discovered tasks map to test cases and model resolution via `AISdkClientWrapped` calls [packages/evals/lib/AISdkClientWrapped.ts:41-65]().

Sources:  
[packages/evals/lib/AISdkClientWrapped.ts:41-65](), [packages/evals/framework/runner.ts:1-45]()

---

## Key Components

### Evaluation Runner and CLI

The `evals` CLI (entry point defined in `packages/evals/package.json` bin field) orchestrates evaluation runs. It provides commands to run tests, list tasks, configure experiments, and interact with tracing backends [packages/evals/package.json:6-8](). For details, see [Running Evaluations](#10.2).

Sources:
[packages/evals/package.json:6-8]()

### Task Discovery and Configuration

Tasks are automatically discovered by scanning the filesystem under core and bench task directories, eliminating manual registration and enabling dynamic task categorization and subset filtering [packages/evals/README.md:5-6](). For details, see [Evaluation System Architecture](#10.1).

Sources:
[packages/evals/README.md:5-6]()

### Verifiers and Benchmarks

Stagehand uses advanced evaluation systems with components such as `V3Evaluator`, `Verifier`, and trajectory abstractions to score runs against rubric criteria across benchmark suites like WebVoyager, OnlineMind2Web, WebTailBench, Odysseys, and HardBench [packages/evals/README.md:3](). For details, see [Verifier and Trajectory System](#10.4).

Sources:
[packages/evals/README.md:3]()

### Telemetry and Tracing

If `BRAINTRUST_API_KEY` is set, runs stream tracing data to Braintrust via `AISdkClientWrapped`; otherwise, a local summary is written to stdout [packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:121-123](). For details, see [Running Evaluations](#10.2).

Sources:
[packages/evals/lib/AISdkClientWrapped.ts:30-39](), [packages/evals/README.md:121-123]()

### CI/CD Quality Gates

GitHub Actions workflows enforce quality gates consistently across pull requests and pushes [.github/workflows/ci.yml:1-45]():
- File filtering (`determine-changes` job) [.github/workflows/ci.yml:27-42]()
- Linting, formatting, and typechecking
- Protocol schema verification and documentation validation [.github/workflows/ci.yml:146-164]()
- Python wheel build smoke tests and extension runtime artifacts

For details, see [CI/CD Pipeline and Quality Gates](#10.3).

Sources:  
[.github/workflows/ci.yml:1-164]()

---

## Child Pages

- [Evaluation System Architecture](#10.1) — Two-tier eval framework: EvalTask, categories, harness registry, tool surfaces, task discovery, suites, datasets, benchPlanner.
- [Running Evaluations](#10.2) — Evals CLI/TUI: run/list/config/experiments commands, flags parsing, welcome screen, doctor, REPL, tracing.
- [CI/CD Pipeline and Quality Gates](#10.3) — GitHub Actions workflows, determine-changes filters, extension-drift, python-wheel-smoke, external contributor PR workflows, coverage actions.
- [Verifier and Trajectory System](#10.4) — V3Evaluator, Verifier gates, Trajectory/TrajectoryStep, Rubric scoring and cache, trajectory persistence, benchmark datasets.
- [External Agent Runners and Adapters](#10.5) — External harness runners and tool adapters in packages/evals/framework and their shared externalRunner/adapter contracts.

Sources:  
[packages/evals/README.md:1-5](), [.github/workflows/ci.yml:1-45]()

---

# Page: Evaluation System Architecture

# Evaluation System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evals/ARCHITECTURE.mmd](packages/evals/ARCHITECTURE.mmd)
- [packages/evals/core/contracts/tool.ts](packages/evals/core/contracts/tool.ts)
- [packages/evals/core/tools/registry.ts](packages/evals/core/tools/registry.ts)
- [packages/evals/core/tools/stagehand_facade.ts](packages/evals/core/tools/stagehand_facade.ts)
- [packages/evals/datasets/hardbenchmark/HardBenchmark_data.jsonl](packages/evals/datasets/hardbenchmark/HardBenchmark_data.jsonl)
- [packages/evals/datasets/hardbenchmark/README.md](packages/evals/datasets/hardbenchmark/README.md)
- [packages/evals/datasets/hardbenchmark/RUBRIC-CLARIFICATIONS.md](packages/evals/datasets/hardbenchmark/RUBRIC-CLARIFICATIONS.md)
- [packages/evals/datasets/webtailbench/WebTailBench_data.jsonl](packages/evals/datasets/webtailbench/WebTailBench_data.jsonl)
- [packages/evals/framework/adHocRubric.ts](packages/evals/framework/adHocRubric.ts)
- [packages/evals/framework/benchPlanner.ts](packages/evals/framework/benchPlanner.ts)
- [packages/evals/framework/codexToolAdapter.ts](packages/evals/framework/codexToolAdapter.ts)
- [packages/evals/framework/context.ts](packages/evals/framework/context.ts)
- [packages/evals/framework/discovery.ts](packages/evals/framework/discovery.ts)
- [packages/evals/framework/externalHarnessPlan.ts](packages/evals/framework/externalHarnessPlan.ts)
- [packages/evals/initV3.ts](packages/evals/initV3.ts)
- [packages/evals/scripts/backfill-webtailbench-rubrics.ts](packages/evals/scripts/backfill-webtailbench-rubrics.ts)
- [packages/evals/suites/hardbenchmark.ts](packages/evals/suites/hardbenchmark.ts)
- [packages/evals/suites/webtailbench.ts](packages/evals/suites/webtailbench.ts)
- [packages/evals/taskConfig.ts](packages/evals/taskConfig.ts)
- [packages/evals/tests/core/stagehand-facade.test.ts](packages/evals/tests/core/stagehand-facade.test.ts)
- [packages/evals/tests/framework/benchPlanner.test.ts](packages/evals/tests/framework/benchPlanner.test.ts)
- [packages/evals/tests/framework/discovery.test.ts](packages/evals/tests/framework/discovery.test.ts)
- [packages/evals/tests/framework/rubricCache.test.ts](packages/evals/tests/framework/rubricCache.test.ts)
- [packages/evals/tui/commands/verify.ts](packages/evals/tui/commands/verify.ts)
- [packages/evals/types/evals.ts](packages/evals/types/evals.ts)

</details>



This page documents the technical architecture of Stagehand's evaluation framework located in `packages/evals`. The framework provides quality assurance, performance tracking, and regression detection for browser automation primitives across two distinct execution tiers: a deterministic core tier and an LLM agent benchmark tier.

Sources: [packages/evals/taskConfig.ts:1-7](), [packages/evals/framework/discovery.ts:1-11]()

---

## Two-Tier Framework Design

The evaluation framework consists of two primary tiers that serve complementary purposes:

1. **Core Tier (Deterministic Tool Surfaces):**  
   This tier validates the core browser automation primitives and deterministic APIs via static, reproducible test scripts. The tests target low-level tools such as `understudy_code`, `stagehand_code`, `playwright_code`, and `cdp_code` managed via `getCoreTool()` [packages/evals/core/tools/registry.ts:51-78](). This tier ensures fundamental reliability of Stagehand’s underlying driver and protocol implementations.  
   
2. **Bench Tier (LLM Agent Benchmarks):**  
   This tier evaluates autonomous agent behaviors on complex web workflows, measuring instruction-following and interaction fidelity using AI models. Multiple agent harnesses implemented via `defineExternalHarness()` [packages/evals/framework/benchHarness.ts:121-134]() utilize diverse tool surfaces such as `stagehand_facade` [packages/evals/core/tools/stagehand_facade.ts:152-178]() or `browse_cli` [packages/evals/core/tools/registry.ts:73-74]() to drive the browser.  

This two-tier design cleanly separates low-level deterministic validation from high-level agent-centric evaluation.

Title: "Tier Architecture and Code Bridge"
```mermaid
graph TD
  UserIntent["Natural Language Test Requirement:'Test dropdown and form fill'"] --> CoreTier["Core Tier: Deterministic Validation<br/>packages/evals/core/tools/registry.ts:listCoreRunnableTools()"]
  UserIntent --> BenchTier["Bench Tier: LLM Agent Benchmarks<br/>packages/evals/framework/benchHarness.ts"]

  CoreTier --> CoreTools["Core Code Surfaces<br/>UnderstudyCodeTool / StagehandCodeTool / PlaywrightCodeTool"]
  BenchTier --> HarnessRegistry["Harness Registry<br/>stagehand, claude_code, codex, mastra"]
  HarnessRegistry --> FacadeSurface["Tool Surfaces<br/>StagehandFacadeTool / BrowseCliTool"]
```

Sources: [packages/evals/core/tools/registry.ts:21-49](), [packages/evals/framework/benchHarness.ts:66-134](), [packages/evals/core/tools/stagehand_facade.ts:152-178]()

---

## Task Discovery, Categories, and Registry

### Dynamic Task Discovery

Instead of static task manifests, the evaluation framework dynamically discovers tasks by scanning the filesystem. The function `discoverTasks(tasksRoot, eager)` [packages/evals/framework/discovery.ts:186-200]() recursively loads task modules from:

- `core/tasks/` for core deterministic tests [packages/evals/framework/discovery.ts:105-112]()  
- `tasks/bench/` for bench tier agent and benchmark tasks [packages/evals/framework/discovery.ts:105-108]()

Discovery supports both modern task definitions exported by `defineTask()` (default export flagged by `__taskDefinition`) and legacy named export patterns matching filenames via `loadTaskModule()` [packages/evals/framework/discovery.ts:149-168](). During this process, discovery assigns tiers, categories, and enriches metadata by referencing cross-cutting category maps.

Title: "Discovery and Registry Code Mapping"
```mermaid
graph TD
  FilesystemScan["Filesystem Scan<br/>core/tasks/ & tasks/bench/"] --> ParsePath["parseTaskPath()<br/>packages/evals/framework/discovery.ts:120-143"]
  ParsePath --> LoadMod["loadTaskModule()<br/>packages/evals/framework/discovery.ts:149-168"]
  LoadMod --> Reg["discoverTasks()<br/>packages/evals/framework/discovery.ts:186-200"]
  Reg --> TaskRegMap["TaskRegistry<br/>byName, byTier, byCategory Maps"]
```

### Cross-Cutting Categories and Overrides

Discovery incorporates static mappings to enrich or modify categories:

- `EXTRA_CATEGORIES`: Adds tags like `regression` or `targeted_extract` to tasks across categories (e.g., `extract_hamilton_weather` tagged as regression and targeted_extract) [packages/evals/taskConfig.ts:105-130]().  
- `CATEGORY_OVERRIDES`: Replaces category for tasks like external agent benchmark suites (`agent/webvoyager` is overridden to category `external_agent_benchmarks`) [packages/evals/taskConfig.ts:137-143]().  

These maps ensure backward compatibility with legacy category-based filtering like `evals run regression`.

### Evaluation Categories

The core evaluation categories, validated by the `EvalCategorySchema`, are:

- `observe`: Element discovery tasks  
- `act`: Semantic browser action tasks  
- `extract`: Structured data extraction tasks  
- `targeted_extract`: Targeted extraction subtasks  
- `regression`: Regression/guardrail tests  
- `regression_llm_providers`: Provider-specific regression tests  
- `agent`: Autonomous agent workflow tests  
- `external_agent_benchmarks`: External benchmark suites [packages/evals/types/evals.ts:27-36]()

These categories drive filtering, test grouping, and reporting semantics.

Sources: [packages/evals/taskConfig.ts:105-196](), [packages/evals/framework/discovery.ts:1-201](), [packages/evals/types/evals.ts:27-36]()

---

## Harness Registry and Tool Surfaces

### BenchHarness Interface and Implementations

The evaluation framework defines a `BenchHarness` interface for orchestrating agent execution environments, each implementing:

- Supported task kinds (`act`, `extract`, `observe`, `suite`)  
- Supported tool surfaces (able to mount various browser control surfaces)  
- Default model lists and optional adapter preparation/execution lifecycle  

Harnesses form the bridge between tests and the runtime environment/tool integration.

Notable registered harnesses include:

| Harness       | Supported Task Kinds      | Supported Tool Surfaces                 | Default Models               | Notes                          |
|---------------|---------------------------|----------------------------------------|-----------------------------|--------------------------------|
| `stagehand`   | `act`, `extract`, `observe`| code-based surfaces                    | Uses category defaults       | Core deterministic harness      |
| `claude_code` | `agent`, `suite`           | `browse_cli`                           | `anthropic/claude-sonnet-4-6` | Agent-specific harness           |
| `codex`       | `agent`, `suite`           | `browse_cli`                           | `openai/gpt-5.4-mini`         | Agent-specific harness           |
| `mastra`      | `agent`, `suite`           | `stagehand_facade`, others             | `openai/gpt-5.4-mini`         | Multiple tool surfaces           |
| `pi`          | `agent`, `suite`           | `stagehand_facade`, others             | `openai/gpt-5.4-mini`         | Multiple tool surfaces           |
| `eve`         | `agent`, `suite`           | `stagehand_facade`, `playwright_mcp`, `chrome_devtools_mcp`| `openai/gpt-5.4-mini` | More complex surface support    |
| `deepagents`  | `agent`, `suite`           | `stagehand_facade`, `playwright_mcp`, `chrome_devtools_mcp`| `openai/gpt-5.4-mini` | More complex surface support    |
| `fx`          | `agent`, `suite`           | `stagehand_facade`, `playwright_mcp`, `chrome_devtools_mcp`| `openai/gpt-5.4-mini` | More complex surface support    |
| `cursor`      | `agent`, `suite`           | Similar to above                      | `openai/gpt-5.4-mini`         | Recent addition                 |

External harnesses wrap adapters and agent runner logic with a shared lifecycle, including telemetry spans and resource cleanup, using `defineExternalHarness()` [packages/evals/framework/benchHarness.ts:121-134]().

### Tool Surfaces Overview

Tool surfaces described by `ToolSurface` types in `packages/evals/core/contracts/tool.ts` specify the communication and control interface agents or tests use to interact with browsers [packages/evals/core/contracts/tool.ts:7-18]():

- **`stagehand_facade`**:  
  A facade MCP mount wrapping Stagehand automation APIs via `StagehandFacadeTool` [packages/evals/core/tools/stagehand_facade.ts:152-178](). Purpose-built for agent usage, it exposes browser automation over an MCP channel. Note this surface is *agent-mount-only* (no direct core runner session) [packages/evals/core/tools/registry.ts:16-22]().

- **`browse_cli`**:  
  An oclif-based CLI command surface (`BrowseCliTool`) enabling command-driven browser control through a console interface [packages/evals/core/tools/registry.ts:73-74]().

- **`stagehand_code`**:  
  The native Stagehand code execution interface (`StagehandCodeTool`) for direct API-driven control in code tests [packages/evals/core/tools/registry.ts:55-56]().

- Other code and MCP tool surfaces like `understudy_code`, `playwright_code`, `cdp_code`, `playwright_mcp`, and `chrome_devtools_mcp` provide varied control granularity and driver layers [packages/evals/core/tools/registry.ts:52-64]().

Sources: [packages/evals/framework/benchHarness.ts:66-134](), [packages/evals/core/contracts/tool.ts:7-18](), [packages/evals/core/tools/registry.ts:1-78](), [packages/evals/core/tools/stagehand_facade.ts:152-178]()

---

## Suites, Datasets, and benchPlanner

### Suites and Dataset Builders

Agent benchmark suites are *planner-level* constructs rather than filesystem tasks. For example, suites like `WebVoyager`, `OnlineMind2Web`, and `HardBenchmark` construct datasets of test cases dynamically based on evaluation options.

These suites are implemented as dataset builders returning arrays of `Testcase` objects [packages/evals/types/evals.ts:48-86]():

- `buildWebVoyagerTestcases()` constructs WebVoyager testcases [packages/evals/framework/benchPlanner.ts:7-7]()  
- `buildOnlineMind2WebTestcases()` constructs OnlineMind2Web testcases with page-scoping constraints [packages/evals/framework/benchPlanner.ts:4-4]()  
- `buildWebTailBenchTestcases()`, `buildHardBenchmarkTestcases()`, and `buildOdysseysBenchTestcases()` construct other domain-specific benchmark testcases [packages/evals/framework/benchPlanner.ts:5-8](). HardBenchmark uses precomputed rubrics for scoring to improve efficiency.

### benchPlanner Pipeline

The `benchPlanner` component converts discovered tasks and user options into curated `Testcase` matrices ready for execution:

- **Model Resolution:** Selecting appropriate models via `resolveBenchModelEntries()` based on category, harness, and overrides [packages/evals/framework/benchPlanner.ts:82-104]().
- **BenchMatrixRow Construction:** `buildBenchMatrixRow()` builds detailed row objects representing a single test configuration, including environment, harness, dataset, tool surface, and parameters [packages/evals/framework/benchPlanner.ts:147-192]().
- **Testcase Generation:** Functions `generateBenchTestcases()` and `generateSuiteTestcases()` produce arrays of `Testcase` objects for driving evaluation runs [packages/evals/tests/framework/benchPlanner.test.ts:7-10]().

Title: "Bench Planner Pipeline Code Mapping"
```mermaid
graph TD
  Options["BenchPlanOptions<br/>packages/evals/framework/benchPlanner.ts:42-51"] --> InferCat["inferEffectiveBenchCategory()<br/>packages/evals/framework/benchPlanner.ts:64-80"]
  InferCat --> ResolveModels["resolveBenchModelEntries()<br/>packages/evals/framework/benchPlanner.ts:82-104"]
  ResolveModels --> BuildRow["buildBenchMatrixRow()<br/>packages/evals/framework/benchPlanner.ts:147-192"]
  BuildRow --> MatrixRows["BenchMatrixRow[] / Testcase[]"]
```

Sources: [packages/evals/types/evals.ts:48-86](), [packages/evals/framework/benchPlanner.ts:1-210](), [packages/evals/tests/framework/benchPlanner.test.ts:1-10]()

---

# Summary

Stagehand’s evaluation framework leverages a structured two-tier system separating:

- **Core deterministic tasks** (`core/tasks/`) to validate underlying browser automation APIs  
- **Bench agent tasks** (`tasks/bench/`) to evaluate autonomous AI agent performance on realistic web workflows

Dynamic filesystem-based task discovery via `discoverTasks()` enriches task metadata for filtering and category management. Diverse harnesses implement multiple agent integration patterns using a variety of tool surfaces including the Stagehand facade, CLI, and code-level control. The `benchPlanner` orchestrates suite/dataset construction and robust test matrix generation facilitating repeatable, scalable model benchmarking.

Sources:  
- [packages/evals/taskConfig.ts:1-7]()  
- [packages/evals/framework/discovery.ts:1-201]()  
- [packages/evals/types/evals.ts:27-36]()  
- [packages/evals/framework/benchHarness.ts:66-134]()  
- [packages/evals/core/tools/registry.ts:12-78]()  
- [packages/evals/core/tools/stagehand_facade.ts:152-178]()  
- [packages/evals/framework/benchPlanner.ts:1-210]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evals/.gitignore](packages/evals/.gitignore)
- [packages/evals/assets/readme/doctor.png](packages/evals/assets/readme/doctor.png)
- [packages/evals/cli.ts](packages/evals/cli.ts)
- [packages/evals/evals.config.json](packages/evals/evals.config.json)
- [packages/evals/evalsEnv.ts](packages/evals/evalsEnv.ts)
- [packages/evals/framework/verifierModel.ts](packages/evals/framework/verifierModel.ts)
- [packages/evals/scripts/build-cli.ts](packages/evals/scripts/build-cli.ts)
- [packages/evals/tests/cli.test.ts](packages/evals/tests/cli.test.ts)
- [packages/evals/tests/evalsEnv.test.ts](packages/evals/tests/evalsEnv.test.ts)
- [packages/evals/tests/tui/commandTree.test.ts](packages/evals/tests/tui/commandTree.test.ts)
- [packages/evals/tests/tui/doctor.test.ts](packages/evals/tests/tui/doctor.test.ts)
- [packages/evals/tests/tui/doctorHarnesses.test.ts](packages/evals/tests/tui/doctorHarnesses.test.ts)
- [packages/evals/tests/tui/parse.test.ts](packages/evals/tests/tui/parse.test.ts)
- [packages/evals/tests/tui/tracing.test.ts](packages/evals/tests/tui/tracing.test.ts)
- [packages/evals/tests/tui/welcomeState.test.ts](packages/evals/tests/tui/welcomeState.test.ts)
- [packages/evals/tests/tui/welcomeStatus.test.ts](packages/evals/tests/tui/welcomeStatus.test.ts)
- [packages/evals/tui/banner.ts](packages/evals/tui/banner.ts)
- [packages/evals/tui/commandTree.ts](packages/evals/tui/commandTree.ts)
- [packages/evals/tui/commands/config.ts](packages/evals/tui/commands/config.ts)
- [packages/evals/tui/commands/doctor.ts](packages/evals/tui/commands/doctor.ts)
- [packages/evals/tui/commands/doctorHarnesses.ts](packages/evals/tui/commands/doctorHarnesses.ts)
- [packages/evals/tui/commands/help.ts](packages/evals/tui/commands/help.ts)
- [packages/evals/tui/commands/parse.ts](packages/evals/tui/commands/parse.ts)
- [packages/evals/tui/commands/tracing.ts](packages/evals/tui/commands/tracing.ts)
- [packages/evals/tui/repl.ts](packages/evals/tui/repl.ts)
- [packages/evals/tui/welcome/detect.ts](packages/evals/tui/welcome/detect.ts)
- [packages/evals/tui/welcomeStatus.ts](packages/evals/tui/welcomeStatus.ts)

</details>



This page documents the practical aspects of running evaluations using the Stagehand evaluation CLI and TUI. It covers entry points, command structure, CLI flag parsing, configuration options, task discovery, interactive REPL behavior, diagnostic checks via the doctor command, and multi-sink trace export supporting Braintrust, OpenTelemetry (OTEL), and LangSmith.

## Overview and Scope

The evaluation system orchestrates the execution of task suites against various LLM models or core tool surfaces to measure performance, reliability, and regression. It integrates with experiment tracking tools to log metrics, metadata, and trajectories.

### Key Capabilities
- **Multi-Model Testing**: Runs tasks against a configurable list of models or tool surfaces [packages/evals/tui/commands/config.ts:38-65](), [packages/evals/tui/commands/help.ts:15-38]().
- **Parallel Execution**: Supports concurrent evaluation runs via configurable concurrency limits [packages/evals/tui/commands/config.ts:38-49]().
- **Benchmark Integration**: Built-in support for benchmark suites like WebVoyager, OnlineMind2Web, WebTailBench, and HardBench [packages/evals/tui/commands/parse.ts:16-19](), [packages/evals/tests/tui/parse.test.ts:37-60]().
- **Interactive REPL**: A terminal interface providing command history, context namespacing, and cooperative/aggressive abort handling [packages/evals/cli.ts:110-144](), [packages/evals/tui/commandTree.ts:1-196]().
- **Unified Health Diagnostics**: An on-demand diagnostic report (`evals doctor`) checking environment variables, config files, and task discovery [packages/evals/tui/commands/doctor.ts:1-44]().

Sources: [packages/evals/cli.ts:1-24](), [packages/evals/tui/repl.ts:1-1](), [packages/evals/tui/commands/config.ts:38-65](), [packages/evals/tui/commands/help.ts:15-38](), [packages/evals/tui/commands/parse.ts:16-19](), [packages/evals/tui/commands/doctor.ts:1-44]()

---

## CLI Installation and Build

The `evals` CLI operates as a bundled Node utility. It supports both running directly from TypeScript source code and via a pre-compiled distribution bundle.

### Build Pipeline and Entry Point
- **Source Mode**: Executes via `tsx` loader which enables loading `.ts` task files with Node-style imports [packages/evals/cli.ts:39-52]().
- **Built Mode**: Bundled into `dist/cli/cli.js` using `esbuild` with a `#!/usr/bin/env node` shebang for direct CLI usage [packages/evals/scripts/build-cli.ts:24-36]().
- **Config Seeding**: The build script merges the base `evals.config.json` with any user-specific config sections in the distribution target, preserving user settings such as defaults, core configuration, and tracing settings across rebuilds [packages/evals/scripts/build-cli.ts:38-97]().

```bash
# Build and invoke the CLI from the repository root
pnpm install
pnpm run build:cli
evals help
```

Sources: [packages/evals/cli.ts:39-52](), [packages/evals/scripts/build-cli.ts:24-97]()

---

## Command Structure and Flag Parsing

The evaluation CLI supports multiple command modes: running evals, listing tasks, configuring defaults, inspecting experiments, verifying trajectories, running diagnostics, and scaffolding tasks. The commands are available both via direct CLI invocation and the interactive REPL.

### Command Tree Architecture

Commands are modeled as a nested tree (`CommandNode[]`) defined in `packages/evals/tui/commandTree.ts` [packages/evals/tui/commandTree.ts:34-47](). Relevant commands include:

- `run [target] [options]`: Run selected eval tasks with concurrency and trials options [packages/evals/tui/commands/help.ts:20-20]().
- `list [tier] [--detailed]`: List known tasks and categories by tier [packages/evals/tui/commands/help.ts:21-21]().
- `config [subcommand]`: Manage persistent run defaults including tool surface, startup profiles, and tracing options [packages/evals/tui/commands/help.ts:22-22]().
- `experiments [subcommand]`: Explore and compare Braintrust experiment runs [packages/evals/tui/commands/help.ts:24-26]().
- `doctor` / `health`: Emit environment health and diagnostic report [packages/evals/tui/commands/help.ts:28-28]().
- `new <tier> <cat> <name>`: Scaffold a new evaluation task file [packages/evals/tui/commands/help.ts:31-31]().
- `welcome [variant]`: Guided onboarding on a benchmark task [packages/evals/tui/commands/help.ts:30-30]().
- `help`: Display command summary and help for subcommands [packages/evals/tui/commands/help.ts:32-32]().

These commands are wrapped in handlers implemented under `packages/evals/tui/commands/` and the tree is resolved dynamically by the CLI and REPL entrypoints [packages/evals/tui/commandTree.ts:139-184](), [packages/evals/tui/commands/help.ts:15-38]().

### Flag Parsing and Precedence

The flag and argument parsing logic is centralized in the `parseRunArgs()` function in `packages/evals/tui/commands/parse.ts` [packages/evals/tui/commands/parse.ts:191-228](). It supports aliases, type validations (e.g., positive integers), and custom parsing for filters [packages/evals/tui/commands/parse.ts:143-177]().

Precedence for run options (with highest first):
1. CLI flags (e.g., `--trials`, `--concurrency`, `--env`, `--model`) as parsed from argv or REPL input [packages/evals/tui/commands/parse.ts:9-15]().
2. Benchmark shorthand-derived overrides for common benchmarking targets (e.g., `b:webvoyager`) [packages/evals/tui/commands/parse.ts:9-15]().
3. Environment variables like `STAGEHAND_BROWSER_TARGET` fallback for `--env` [packages/evals/tui/commands/parse.ts:9-15]().
4. Persistent defaults from `evals.config.json` [packages/evals/tui/commands/parse.ts:9-15]().

Parsing supports flags including environment selection (`local` or `browserbase`), concurrency, model overrides, API mode, run limits, harness selection, success mode for rubrics, dry run, and preview options [packages/evals/tui/commands/parse.ts:21-50]().

### Natural Language Space to Code Entity Space: CLI Dispatch

```mermaid
graph TD
    NL[""User Types CLI: evals run core:navigation -t 5""] --> CLI["packages/evals/cli.ts"]
    CLI --> TOKENS["tokenizeArgv()"]
    TOKENS --> TREE["packages/evals/tui/commandTree.ts: dispatch()"]

    subgraph "Code Entity Space"
        TREE --> RUN_HANDLER["packages/evals/tui/commands/parse.ts: parseRunArgs()"]
        RUN_HANDLER --> OPTIONS["ResolvedRunOptions"]
        OPTIONS --> RUNNER["packages/evals/framework/runner.ts: runEvals()"]
    end
```
Sources: [packages/evals/cli.ts:1-172](), [packages/evals/tui/commandTree.ts:1-196](), [packages/evals/tui/commands/parse.ts:1-228](), [packages/evals/tui/commands/help.ts:15-38]()

---

## Interactive REPL, Welcome Screen, and Abort Handling

When launched with no arguments or only `--quiet`/`-q`, the `evals` CLI enters an interactive terminal UI (REPL) mode managed by `packages/evals/tui/repl.ts`.

### REPL Features
- **Contextual Prompt**: Displays a prompt showing the current command context path via `renderPrompt()` providing namespace awareness [packages/evals/tui/commandTree.ts:190-193]().
- **Command History & Meta Commands**: Supports meta-commands like `..`, `clear`, `exit`, and `help` regardless of namespace level [packages/evals/tui/commandTree.ts:78-88]().
- **Welcome Screen**: On first run (detected by absence of `_meta.firstRunCompletedAt` in `evals.config.json`), a welcoming tutorial panel explains available benchmarks, environment setup, and guidance before interaction begins [packages/evals/cli.ts:17-18](), [packages/evals/tui/commands/config.ts:89-96]().
- **Cooperative & Aggressive Aborts**: The REPL installs keypress listeners to handle Escape and Ctrl+C:
  - Single Escape or Ctrl+C issues a cooperative abort signaled to the eval runner's `AbortController` to finish the current step gracefully [packages/evals/cli.ts:115-132]().
  - Double Escape triggers an aggressive abort that immediately closes active tasks and aborts active harnesses and sessions [packages/evals/cli.ts:77-104]().

### Natural Language Space to Code Entity Space: REPL Execution and Abort State Machine

```mermaid
graph TD
    NL[""User presses Escape / Ctrl+C""] --> ABORT_REF["packages/evals/framework/runner.ts: handleSignal()"]
    ABORT_REF -->|First Press| COOP["abort('cooperative') -> cleanupActiveRunResources()"]
    ABORT_REF -->|Second Press| AGGR["abort('aggressive') -> process.exit(130/143)"]

    REPL["packages/evals/tui/repl.ts: startRepl()"] --> TREE["packages/evals/tui/commandTree.ts: dispatch()"]
    TREE --> RUNNER["packages/evals/cli.ts: dispatchCommand()"]
```
Sources: [packages/evals/cli.ts:72-158](), [packages/evals/tui/repl.ts:1-1](), [packages/evals/tui/commandTree.ts:78-193](), [packages/evals/framework/runner.ts:83-84]()

---

## Configuration Management (`evals.config.json`)

The CLI maintains persistent configuration under the `evals.config.json` file relative to the run directory. The config file schema outlines sections for defaults, core tool options, tracing, and metadata [packages/evals/tui/commands/config.ts:38-135]().

### Configuration Schema: `ConfigFile`
- `defaults`: Global CLI options such as `env` (environment), `trials`, `concurrency`, `model`, `api` (Stagehand API mode), `verbose`, `harness`, and `successMode` [packages/evals/tui/commands/config.ts:38-49]().
- `core`: Default core tier tool surface (`tool`) and startup profile (`startup`) [packages/evals/tui/commands/config.ts:83-86]().
- `tracing`: Controls trace transport selection and project overrides for Braintrust and LangSmith [packages/evals/tui/commands/config.ts:110-114]().
- `_meta`: Stores metadata like `firstRunCompletedAt` to track welcome screens and onboarding states [packages/evals/tui/commands/welcomeStatus.ts:1-15](), [packages/evals/tui/commands/config.ts:89-96]().

Users can query or mutate this config via the CLI's `evals config` subcommands [packages/evals/cli.ts:9-9]().

Sources: [packages/evals/tui/commands/config.ts:38-135](), [packages/evals/tui/commands/help.ts:22-22]()

---

## Health Reporting (`evals doctor`)

The `evals doctor` command (aliased as `health`) provides a detailed diagnostic report to verify environment readiness and configuration correctness [packages/evals/tui/commands/doctor.ts:1-44]().

### Diagnostic Report Structure

1. **Runtime Info**: Includes Node.js version, Stagehand version extracted from `core/package.json`, and runtime mode (`source` or `dist`) determined by directory structure [packages/evals/tui/commands/doctor.ts:46-50, 150-166]().
2. **Config Summary**: Shows path to `evals.config.json` and key default values such as environment, trials, concurrency, and core tool/startup choices [packages/evals/tui/commands/doctor.ts:52-58, 168-191]().
3. **Task Discovery**: Uses `discoverTasks()` to count total tasks, tier splits (core/bench), and root directory for tasks [packages/evals/tui/commands/doctor.ts:76-83]().
4. **API Key Snapshot**: Verifies presence and validity of keys for OpenAI, Browserbase, Braintrust, and LangSmith, tracking their source and state [packages/evals/tui/commands/doctor.ts:31-31](), [packages/evals/tui/welcomeStatus.ts:44-51]().
5. **Tracing Summary**: Shows effective trace transport mode and selected Braintrust and LangSmith project names, evaluating if LangSmith tracing is effectively enabled [packages/evals/tui/commands/doctor.ts:60-74]().
6. **Verdict and Reasons**: Determines overall verdict (`ok`, `warn`, or `fail`) with reasons for warnings or failures [packages/evals/tui/commands/doctor.ts:44-44, 85-94]().

Use the `--json` flag to emit a machine-readable JSON summary always emitting exit code zero for scripted usage [packages/evals/tui/commands/doctor.ts:96-100]().

Sources: [packages/evals/cli.ts:11-11](), [packages/evals/tui/commands/doctor.ts:1-112](), [packages/evals/tui/welcomeStatus.ts:44-51]()

---

## Tracing and Observability

The evaluation system supports exporting detailed traces and telemetry to multiple backends through configurable trace transports. These include Braintrust's native tracing, OpenTelemetry (OTEL), and LangSmith. The tracing system integrates with the evaluation runtime, recording spans for task runs, agent actors, and internal phases.

### Trace Transport Modes

Controlled by the environment variable or config `EVAL_TRACE_TRANSPORT` with possible values:
- **`native` (default)**: Uses Braintrust's native tracing API via tracked helpers. When no Braintrust API key is present, tracing calls no-op safely.
- **`otel`**: Activates OpenTelemetry provider configuration with multi-sink support for Braintrust and LangSmith exporters [packages/evals/tui/commands/doctor.ts:150-160]().

### Environment Variables for Tracing
- `EVAL_TRACE_TRANSPORT`: `"native"` or `"otel"` [packages/evals/tui/commands/config.ts:116-116]().
- `BRAINTRUST_API_KEY`: Enables Braintrust native or OTEL integration [packages/evals/tests/tui/doctor.test.ts:7-23]().
- `BRAINTRUST_PROJECT_NAME`: Project name to record runs against [packages/evals/tui/commands/config.ts:117-120]().
- `LANGSMITH_API_KEY` or legacy `LANGCHAIN_API_KEY`: Enables LangSmith trace export [packages/evals/tests/tui/doctor.test.ts:7-23]().
- `LANGSMITH_TRACING`: Must be `"true"` for LangSmith OTEL export to activate [packages/evals/tests/tui/doctor.test.ts:7-23]().

Sources: [packages/evals/tui/commands/config.ts:110-122](), [packages/evals/tests/tui/doctor.test.ts:7-23](), [packages/evals/tui/commands/doctor.ts:150-160]()

---

# Page: CI/CD Pipeline and Quality Gates

# CI/CD Pipeline and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-node-pnpm/action.yml](.github/actions/setup-node-pnpm/action.yml)
- [.github/actions/upload-ctrf-report/action.yml](.github/actions/upload-ctrf-report/action.yml)
- [.github/actions/upload-v8-coverage/action.yml](.github/actions/upload-v8-coverage/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs-preview.yml](.github/workflows/docs-preview.yml)
- [.github/workflows/external-contributor-pr-approval-handoff.yml](.github/workflows/external-contributor-pr-approval-handoff.yml)
- [.github/workflows/external-contributor-pr.yml](.github/workflows/external-contributor-pr.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/publish-python.yml](.github/workflows/publish-python.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [packages/evals/framework/benchHarness.ts](packages/evals/framework/benchHarness.ts)
- [packages/evals/lib/AISdkClientWrapped.ts](packages/evals/lib/AISdkClientWrapped.ts)
- [packages/evals/package.json](packages/evals/package.json)
- [packages/evals/tests/framework/benchHarness.test.ts](packages/evals/tests/framework/benchHarness.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/release/python-alpha-version.test.ts](scripts/release/python-alpha-version.test.ts)
- [scripts/release/python-alpha-version.ts](scripts/release/python-alpha-version.ts)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This page documents the complete CI/CD pipeline for Stagehand, managed via GitHub Actions and orchestrated across the monorepo using Turbo, pnpm workspaces, and Astral uv. The pipeline enforces rigorous quality gates through automated change detection, protocol schema validation, multi-language SDK code generation, cross-language linting, python wheel smoke testing, external contributor PR workflows, and comprehensive test coverage actions.

Sources: [.github/workflows/ci.yml:1-193](), [turbo.json:1-190](), [.github/workflows/publish-python.yml:1-138]()

---

## 1. Pipeline Architecture and Orchestration

The primary CI/CD workflow is defined in GitHub Actions and integrates closely with task orchestration specified in `turbo.json`. The system runs multiple jobs in parallel to reduce feedback latency while ensuring all code changes meet prescriptive quality standards. Reusable composite actions like `setup-node-pnpm` handle environment bootstrap, workspace installation, and Turbo cache restoration [.github/actions/setup-node-pnpm/action.yml:1-1]().

### CI Execution and Task DAG

The following diagram illustrates the high-level data flow and dependencies across the CI jobs and Turbo build tasks, bridging natural language concepts to concrete code entities:

```mermaid
graph TB
    PR["PullRequestEvent"]

    subgraph "NaturalLanguageSpace: ChangeDetection & PR Context"
        DetermineChanges["determine-changes<br/>(.github/workflows/ci.yml:27)"]
        LoadPRContext["load-pr-context<br/>(.github/workflows/ci.yml:98)"]
    end

    subgraph "CodeEntitySpace: Quality Gates & Checks"
        CheckJob["check<br/>(.github/workflows/ci.yml:146)"]
        SetupNode["setup-node-pnpm<br/>(.github/actions/setup-node-pnpm/action.yml:1)"]
        ProtocolDrift["ProtocolDriftCheck<br/>(git diff stagehand.v4.json)"]
        LintTypecheck["pnpm check<br/>(package.json:17)"]
        PythonRuff["ruff check / format<br/>(.github/workflows/ci.yml:183)"]

        CheckJob --> SetupNode
        SetupNode --> LintTypecheck
        LintTypecheck --> ProtocolDrift
        CheckJob --> PythonRuff
    end

    subgraph "CodeEntitySpace: Build & Generation DAG (turbo.json)"
        TurboProtocol["@browserbasehq/stagehand-protocol#build<br/>(turbo.json:15)"]
        TurboExtension["@browserbasehq/stagehand-extension#build<br/>(turbo.json:19)"]
        GeneratePython["//#generate:python<br/>(turbo.json:107)"]
        GenerateGo["//#generate:go<br/>(turbo.json:112)"]
        BuildWheel["//#build:wheel<br/>(turbo.json:124)"]

        TurboProtocol --> TurboExtension
        TurboProtocol --> GeneratePython
        TurboExtension --> GenerateGo
        GeneratePython --> BuildWheel
    end

    PR --> DetermineChanges
    PR --> LoadPRContext
    DetermineChanges --> CheckJob
    LoadPRContext --> CheckJob
    CheckJob --> TurboProtocol
```

- **Natural Language Space** involves jobs that detect what parts of the repository changed and load PR metadata, controlling downstream execution.
- **Code Entity Space** enforces static quality gates, including linting, formatting, and protocol synchronization, before enabling the build and code generation DAG managed by Turbo.

Sources: [.github/workflows/ci.yml:27-193](), [turbo.json:1-190](), [.github/actions/setup-node-pnpm/action.yml:1-1]()

---

## 2. Change Detection and Path Filtering

The `determine-changes` job uses path filters to inspect modified files in pull requests, assigning outputs that indicate which sub-packages and components should run CI checks. This avoids unnecessary job invocations and reduces CI load.

Path rules map to logical parts of the Stagehand monorepo:

| Filter Identifier     | Monorepo Paths Evaluated                                                                                                       | Pipeline Purpose                                                                              |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| `evals`               | `packages/evals/**`, `packages/sdk-ts/**`, `packages/extension/**`, `packages/protocol/**`, `package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `turbo.json`, `.github/**` | Triggers evaluation suite CI and core dependency suite runs                                 |
| `extension`           | `packages/extension/**`, `packages/protocol/**`, `pnpm-lock.yaml`, `turbo.json`, `.github/**`                                   | Triggers compilation of the browser extension package                                       |
| `sdk-ts`              | `packages/sdk-ts/**`, `packages/extension/**`, `packages/protocol/**`, `packages/integrations/**`, `pnpm-lock.yaml`, `turbo.json`, `.github/**` | Triggers TypeScript SDK and integration tests                                               |
| `sdk-python`          | `packages/sdk-python/**`, `packages/extension/**`, `packages/protocol/**`, `pnpm-lock.yaml`, `.github/**`                        | Triggers Python SDK testing and package build steps                                         |
| `sdk-go`              | `packages/sdk-go/**`, `packages/extension/**`, `packages/protocol/**`, `.github/**`                                              | Triggers Go SDK code generation and tests                                                  |
| `deepagents-runner`   | `packages/integrations/deepagents/runner/**`, `.github/**`                                                                       | Triggers Deep Agents runner validation                                                     |
| `docs-only`           | `**/*.md`, `examples/**`, `!packages/**/*.md`                                                                                   | Identifies doc-only changes to fast-track documentation CI runs                             |

Sources: [.github/workflows/ci.yml:27-96]()

---

## 3. Quality Gates, Linting, and Protocol Synchronization

The central `check` job consolidates static analysis, formatting checks, and protocol validation to enforce repository consistency before any further build or test steps.

### Protocol Drift Detection

Stagehand’s protocol-first design relies on `packages/protocol/stagehand.v4.json` as the canonical contract between the extension runtime and all SDKs. The CI executes:
- Building the protocol package to regenerate schema artifacts.
- A `git diff --exit-code -- packages/protocol/stagehand.v4.json` command to detect uncommitted schema drift, failing the pipeline immediately if discrepancies are found.

### Multi-Language Linting and Integration Test Discovery

- **TypeScript**: Validated via `pnpm check` executing `tsc --noEmit` and `oxlint` [package.json:17](). Integration tests are discovered and grouped via `scripts/test-integration.ts`, which maps integration files into semantic execution groups.
- **Python**: Checked using Astral `uv` for lockfile integrity and `ruff` for code style enforcement (`ruff check` and `ruff format --check`) [.github/workflows/publish-python.yml:44-56]().

Sources: [.github/workflows/ci.yml:146-193](), [package.json:17-25](), [.github/workflows/publish-python.yml:44-56]()

---

## 4. Multi-Language Code Generation and Python Wheel Smoke Pipeline

Stagehand maintains strict multi-language SDK parity by generating language bindings from the central JSON protocol and compiled extension assets. The Python publishing and smoke testing pipeline (`.github/workflows/publish-python.yml`) verifies build artifacts thoroughly.

### Python Wheel and Source Distribution Smoke Testing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace: Build Workflow"
        PythonPublish["publish-python.yml<br/>(.github/workflows/publish-python.yml:1)"]
        BuildJob["build<br/>(.github/workflows/publish-python.yml:15)"]
    end

    subgraph "CodeEntitySpace: Compilation & Packaging"
        ExtBuild["pnpm --filter ./packages/extension build<br/>(.github/workflows/publish-python.yml:71)"]
        PyBuild["python scripts/build.py<br/>(.github/workflows/publish-python.yml:72)"]
        AlphaVersion["applyPythonAlphaVersion()<br/>(scripts/release/python-alpha-version.ts:1)"]
    end

    subgraph "CodeEntitySpace: Smoke Verification"
        WheelSmoke["uv run --with stagehand*.whl python scripts/smoke.py<br/>(.github/workflows/publish-python.yml:80)"]
        SdistSmoke["uv run --with stagehand*.tar.gz python -c ...<br/>(.github/workflows/publish-python.yml:88)"]
    end

    PythonPublish --> BuildJob
    BuildJob --> ExtBuild
    ExtBuild --> PyBuild
    PyBuild --> AlphaVersion
    AlphaVersion --> WheelSmoke
    WheelSmoke --> SdistSmoke
```

- **Alpha Versioning**: When building alpha distributions, version transformations map changesets snapshot versions onto PEP 440 developmental releases using commit counts.
- **Wheel Smoke Test**: Installs the built wheel (`packages/sdk-python/dist/*.whl`) in an isolated environment using `uv run --isolated --no-project` and executes `packages/sdk-python/scripts/smoke.py` [.github/workflows/publish-python.yml:80-87]().
- **Source Distribution Smoke Test**: Validates the `.tar.gz` distribution to guarantee asset inclusion (such as `_extension/manifest.json`) [.github/workflows/publish-python.yml:88-93]().

Sources: [.github/workflows/publish-python.yml:1-138]()

---

## 5. External Contributor Pull Request Workflows

Stagehand enforces strict security boundaries for pull requests originating from external forks via `.github/workflows/external-contributor-pr.yml` and `.github/workflows/external-contributor-pr-approval-handoff.yml`.

### External PR Lifecycle & Handoff

1. **Submission**: External PRs (`pull_request_target`) receive the `external-contributor` and `external-contributor:awaiting-approval` labels along with a notice comment [.github/workflows/external-contributor-pr.yml:1-41]().
2. **Review Approval**: When a team maintainer submits an approval review, `External Contributor PR Approval Handoff` writes an `approved-review` artifact containing the review details.
3. **Mirroring**: The main workflow mirrors the approved external commit into an internal branch (`external-contributor-pr-<number>`), marking it `external-contributor:mirrored`, allowing secure CI execution with repository secrets [.github/workflows/external-contributor-pr.yml:77-154]().

Sources: [.github/workflows/external-contributor-pr.yml:1-154]()

---

## 6. Custom GitHub Actions for Test Reporting and Coverage

Stagehand defines custom composite actions under `.github/actions` to standardize artifact uploads and reporting across workflows.

- **`upload-v8-coverage`**: Normalizes V8 JavaScript coverage paths and uploads coverage artifacts anchored around `package.json`.
- **`upload-ctrf-report`**: Processes Common Test Report Format (CTRF) JSON test reports and uploads them for downstream quality analytics.

Sources: [.github/workflows/ci.yml:1-193]()

---

# Summary

The Stagehand CI/CD pipeline combines path filtering, protocol drift verification, Turbo-managed task graphs, Python wheel smoke tests with PEP 440 alpha versioning, secure external contributor mirroring, and custom CTRF/V8 coverage actions to maintain high reliability across all SDK languages.

Sources:
- [.github/workflows/ci.yml:1-193]()
- [.github/workflows/publish-python.yml:1-138]()
- [.github/workflows/external-contributor-pr.yml:1-154]()
- [turbo.json:1-190]()
- [package.json:1-76]()
- [.github/actions/setup-node-pnpm/action.yml:1-1]()

---

# Page: Verifier and Trajectory System

# Verifier and Trajectory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evals/README.md](packages/evals/README.md)
- [packages/evals/core/targets/browserbase.ts](packages/evals/core/targets/browserbase.ts)
- [packages/evals/docs/verifier-gates.md](packages/evals/docs/verifier-gates.md)
- [packages/evals/framework/browserSession.ts](packages/evals/framework/browserSession.ts)
- [packages/evals/framework/costEstimate.ts](packages/evals/framework/costEstimate.ts)
- [packages/evals/framework/evalSystemPrompt.ts](packages/evals/framework/evalSystemPrompt.ts)
- [packages/evals/framework/harnesses/claudeCodeAdapter.ts](packages/evals/framework/harnesses/claudeCodeAdapter.ts)
- [packages/evals/framework/harnesses/codexAdapter.ts](packages/evals/framework/harnesses/codexAdapter.ts)
- [packages/evals/framework/harnesses/externalRunner.ts](packages/evals/framework/harnesses/externalRunner.ts)
- [packages/evals/framework/harnesses/persistTrajectory.ts](packages/evals/framework/harnesses/persistTrajectory.ts)
- [packages/evals/framework/harnesses/toolSurfaceResolution.ts](packages/evals/framework/harnesses/toolSurfaceResolution.ts)
- [packages/evals/framework/harnesses/traceLog.ts](packages/evals/framework/harnesses/traceLog.ts)
- [packages/evals/framework/harnesses/trajectoryAdapter.ts](packages/evals/framework/harnesses/trajectoryAdapter.ts)
- [packages/evals/framework/observationRecorder.ts](packages/evals/framework/observationRecorder.ts)
- [packages/evals/framework/providerConcurrency.ts](packages/evals/framework/providerConcurrency.ts)
- [packages/evals/framework/reasoningSummary.ts](packages/evals/framework/reasoningSummary.ts)
- [packages/evals/framework/runner.ts](packages/evals/framework/runner.ts)
- [packages/evals/framework/verifierAdapter.ts](packages/evals/framework/verifierAdapter.ts)
- [packages/evals/tests/core/browserbase-target.test.ts](packages/evals/tests/core/browserbase-target.test.ts)
- [packages/evals/tests/framework/claudeCodeAdapterImages.test.ts](packages/evals/tests/framework/claudeCodeAdapterImages.test.ts)
- [packages/evals/tests/framework/codexToolAdapter.test.ts](packages/evals/tests/framework/codexToolAdapter.test.ts)
- [packages/evals/tests/framework/externalRunner.test.ts](packages/evals/tests/framework/externalRunner.test.ts)
- [packages/evals/tests/framework/harnessObservations.test.ts](packages/evals/tests/framework/harnessObservations.test.ts)
- [packages/evals/tests/framework/persistTrajectory.test.ts](packages/evals/tests/framework/persistTrajectory.test.ts)
- [packages/evals/tests/framework/providerConcurrency.test.ts](packages/evals/tests/framework/providerConcurrency.test.ts)
- [packages/evals/tests/framework/runnerProgressEvents.test.ts](packages/evals/tests/framework/runnerProgressEvents.test.ts)
- [packages/evals/tests/tui/run.test.ts](packages/evals/tests/tui/run.test.ts)
- [packages/evals/tui/commands/core.ts](packages/evals/tui/commands/core.ts)
- [packages/evals/tui/commands/run.ts](packages/evals/tui/commands/run.ts)
- [packages/integrations/codex-sdk/src/diagnostics.ts](packages/integrations/codex-sdk/src/diagnostics.ts)
- [packages/integrations/codex-sdk/src/isolation.ts](packages/integrations/codex-sdk/src/isolation.ts)

</details>



The Verifier and Trajectory subsystem provides a robust, decoupled framework for post-hoc evaluation of agent executions in Stagehand. By capturing an agent's run into a serializable `Trajectory` [packages/evals/framework/harnesses/persistTrajectory.ts:13](), the system allows developers to replay, score, and analyze agent behavior offline via `V3Evaluator` [packages/evals/framework/verifierAdapter.ts:103-122]() without requiring a live browser session. This subsystem underpins high-fidelity benchmarks including **OdysseysBench**, **WebTailBench**, and **HardBenchmark**.

---

## 1. System Overview and Architecture

The verifier ecosystem separates agent execution from outcome verification. When an agent runs through a harness (such as Claude Code, Codex, or the native Stagehand runner), its tool calls, reasoning steps, observations, and usage metrics are captured. These are compiled into a `Trajectory` and persisted to disk via `persistAdapterTrajectory()` [packages/evals/framework/harnesses/persistTrajectory.ts:50-112]().

Verification is conducted by `V3Evaluator` [packages/evals/framework/verifierAdapter.ts:103-122](), which consumes a hydrated `Trajectory` and a task `Rubric` to judge correctness and score the agent's performance against expected criteria.

### Trajectory Generation and Verification Flow

```mermaid
flowchart TD
    ExecutionPhase["AgentExecution"] --> AR["AgentRunner.run"]
    AR --> ES["EventStreamAndToolCalls"]
    ES --> HA["HarnessAdapter"]
    HA --> TO["TrajectoryObject"]

    subgraph PersistenceLayer["PersistenceLayer"]
        TO --> PAT["persistAdapterTrajectory"]
        PAT --> TF["TrajectoryFile"]
        PAT --> RF["ResultFile"]
    end

    subgraph EvaluationPhase["EvaluationPhase"]
        TF --> V3E["V3Evaluator.verify"]
        RR["resolveRubricTraced"] --> V3E
        V3E --> ER["EvaluationResult"]
        ER --> GR["GradeProcessing"]
    end
```

Sources:  
[packages/evals/framework/verifierAdapter.ts:103-184](),  
[packages/evals/framework/harnesses/persistTrajectory.ts:50-112]()

---

## 2. Trajectory Structure, Persistence, and Adapters

The `Trajectory` type encapsulates a full record of an agent task execution, composed of:
- Task metadata (`TaskSpec`): identifies the task, instructions, and any precomputed rubric.
- Execution steps (`TrajectoryStep[]`): sequential tool invocations with reasoning, agent evidence, page probe snapshots, and tool outputs.
- Terminal status: including completion or failure reasons (`TerminationReason`) [packages/evals/framework/harnesses/trajectoryAdapter.ts:15-20]().
- Usage statistics: token counts and cost/pricing data.

The type is extended in `HarnessTrajectory` to include harness-specific metadata like implementation info or run configuration [packages/evals/framework/harnesses/trajectoryAdapter.ts:23-28]().

### Key Data Types and Responsibilities

| Concept               | Code Symbol                   | Location                                                            | Description                                                         |
|-----------------------|-------------------------------|--------------------------------------------------------------------|---------------------------------------------------------------------|
| Trajectory Root       | `Trajectory` / `HarnessTrajectory` | [packages/evals/framework/harnesses/trajectoryAdapter.ts:23-28]()| Full serialized execution record with task and step info.          |
| Individual Steps       | `TrajectoryStep`              | [packages/evals/framework/harnesses/trajectoryAdapter.ts:129-145]() | One step/action in the trajectory, including evidence and outputs. |
| Task Specification    | `TaskSpec`                    | [packages/evals/framework/verifierAdapter.ts:8]()                 | Identifier, instruction, and rubric for the evaluation task.       |
| Persistence Manager    | `persistAdapterTrajectory()`  | [packages/evals/framework/harnesses/persistTrajectory.ts:50-112]()| Manages writing trajectories and results atomically to disk.       |
| Trajectory Loader     | `loadTrajectoryFromDisk()`     | [packages/evals/tui/commands/verify.ts:134]()                      | Reads serialized trajectory from disk for offline verification.    |
| Observation Recorder  | `ObservationRecorder`         | [packages/evals/framework/observationRecorder.ts:29-70]()          | Buffers per-step probe observations during external-harness runs.    |

### Trajectory Persistence Process

`persistAdapterTrajectory()` atomically reserves a unique directory and writes:
- `trajectory.json`: the serialized trajectory data.
- `scores/result.json`: evaluation results (if available).
- `task_data.json`: merged task and evaluation metadata.
- Screenshots and probe images under a screenshots subdirectory.

This enables reproducible offline verification and auditing [packages/evals/framework/harnesses/persistTrajectory.ts:50-112]().

Sources:  
[packages/evals/framework/harnesses/trajectoryAdapter.ts:23-145](),  
[packages/evals/framework/harnesses/persistTrajectory.ts:50-112](),  
[packages/evals/framework/observationRecorder.ts:29-70](),  
[packages/evals/tui/commands/verify.ts:134]()

---

## 3. V3Evaluator, Verifier, and Rubric Scoring

The core evaluation engine is the `V3Evaluator` class, encapsulating a language model–powered judge that:
- Loads or generates task rubrics.
- Scores each step and the overall process in the trajectory.
- Produces a detailed `EvaluationResult` [packages/evals/framework/verifierAdapter.ts:103-122]().

### Rubric Resolution and Caching

Rubrics (criteria for scoring) are sourced in priority order:
1. **Precomputed Rubrics**: Provided with the dataset (`taskSpec.precomputedRubric`) and normalized for consistency [packages/evals/framework/verifierAdapter.ts:150-153]().
2. **Cached Rubrics**: Previously generated rubrics stored on disk, retrieved from `RubricCache` to avoid redundant generation and save costs [packages/evals/framework/rubricCache.ts:46-103]().
3. **Generated Rubrics**: Generated on demand by invoking `V3Evaluator.generateRubric()` and then cached for reuse [packages/evals/framework/verifierAdapter.ts:164-166]().

Caching tracks rubric hashes to detect instruction changes and invalidate stale rubrics, ensuring freshness without excessive LLM calls.

### Verifier and Evaluator Architecture

```mermaid
classDiagram
    class V3Evaluator {
        +verify(trajectory: Trajectory) Promise~EvaluationResult~
        +generateRubric(taskSpec: TaskSpec) Promise~Rubric~
    }

    class RubricCache {
        +read(taskSpec: TaskSpec) Promise~Rubric~
        +write(taskSpec: TaskSpec, rubric: Rubric) Promise~void~
        +clear() Promise~void~
    }

    class VerifierAdapter {
        +createVerifierEvaluator(v3: V3, modelOverride?: string) V3Evaluator
        +resolveRubricTraced(evaluator, options) Promise~{rubric, source}~
        +buildPersistedEvaluationResult(evaluation, gates) PersistedEvaluationResult
        +gradeExternalTrajectory(opts) Promise~TaskResult~
    }

    class PersistTrajectory {
        +persistAdapterTrajectory(opts) Promise~PersistAdapterTrajectoryResult~
    }

    VerifierAdapter --> V3Evaluator : uses
    VerifierAdapter --> RubricCache : manages
    PersistTrajectory --> Trajectory : persists
```

Sources:  
[packages/evals/framework/verifierAdapter.ts:103-184](),  
[packages/evals/framework/rubricCache.ts:46-103](),  
[packages/evals/framework/harnesses/persistTrajectory.ts:50-112]()

---

## 4. Verifier Gates and Verdict Processing

After an `EvaluationResult` is produced by the judge, it is passed through deterministic `verifierGates` [packages/evals/framework/verifierAdapter.ts:28]() which impose strict acceptance criteria and process the scores into final verdict fields such as:
- `outcomeSuccess`: final judged task success.
- `processScore`: numeric score reflecting process adherence.
- `judgeOutcomeSuccess`: raw judge outcome for audit.
- `processScoreStrict` and `processScoreLenient`: alternate scoring modes accounting for missing or ambiguous evidence.

If the judge reports uncertainty (e.g., provider unavailability), gating logic prevents promoting uncertain results to a successful grade and generates an ungraded diagnostic record [packages/evals/tests/framework/gradeExternalTrajectory.test.ts:54-94]().

This gating mechanism ensures high confidence in declared success and flags tasks needing human audit or re-run.

Sources:  
[packages/evals/framework/verifierAdapter.ts:28-90](),  
[packages/evals/tests/framework/gradeExternalTrajectory.test.ts:54-94]()

---

## 5. Dataset Integrations

Several benchmark datasets are fully integrated into the evaluation and scoring framework, each contributing test task definitions and rubrics.

### WebTailBench
- Originates from `datasets/webtailbench/WebTailBench_data.jsonl` [packages/evals/suites/webtailbench.ts:14]().
- Tasks include an optional upstream `precomputed_rubric`, propagated from Microsoft’s published rubrics [packages/evals/suites/webtailbench.ts:33-38]().
- Environment variables (`EVAL_WEBTAILBENCH_LIMIT`, `EVAL_MAX_K`) control sampling and suite size [packages/evals/suites/webtailbench.ts:19-23]().
- The suite builder `buildWebTailBenchTestcases()` normalizes model entries and task rows, creating structured testcases [packages/evals/suites/webtailbench.ts:12-103]().
- `backfill-webtailbench-rubrics.ts` script fetches rubrics TSV from HuggingFace and merges them into the JSONL source, maintaining idempotent updates [packages/evals/scripts/backfill-webtailbench-rubrics.ts:1-162]().

### OdysseysBench
- Tasks defined in `packages/evals/suites/odysseysbench.ts` incorporate structured testcases mapped from source datasets.  
- Used to evaluate assistant navigation tasks and complex agent workflows.

### HardBenchmark
- Comprises curated tasks split into `core` and `extended` categories.
- Tasks source from `datasets/hardbenchmark/HardBenchmark_data.jsonl`.
- Includes strict validation ensuring unique task IDs and valid rubric schemas [packages/evals/tests/suites/hardbenchmark.test.ts:7-134]().

Sources:  
[packages/evals/suites/webtailbench.ts:1-103](),  
[packages/evals/scripts/backfill-webtailbench-rubrics.ts:1-162](),  
[packages/evals/tests/suites/hardbenchmark.test.ts:1-134]()

---

## 6. Offline Verification Command (`evals verify`)

The `evals verify` CLI command provides offline re-scoring of saved trajectories without requiring a browser, enabling audit and debugging post-execution.

### Command Workflow
- Accepts a trajectory directory path (usually under `.trajectories/<group>/<task>/<run>/`) [packages/evals/tui/commands/verify.ts:41-63]().
- Loads the saved trajectory JSON via `loadTrajectoryFromDisk()` [packages/evals/tui/commands/verify.ts:134]().
- Constructs a lightweight `V3Evaluator` instance without launching a browser [packages/evals/tui/commands/verify.ts:149-155]().
- Invokes `V3Evaluator.verify()` on the trajectory [packages/evals/tui/commands/verify.ts:165-169]().
- Applies gating to produce the final verdict and writes new result files `scores/result_<label>.json` by default [packages/evals/tui/commands/verify.ts:23-36]().
- Supports JSON output mode and dry-run to control output formats and side effects.
- When enabled via `VERIFIER_TRACE=1`, records detailed LLM trace logs for transparency [packages/evals/tui/commands/verify.ts:147-173]().

Sources:  
[packages/evals/tui/commands/verify.ts:40-175]()

---

# Summary Table: Mapping System Concepts to Code Entities

| Concept                      | Code Entity / Class                      | Files / Line Ranges                                      | Description                                       |
| ---------------------------- | --------------------------------------- | ------------------------------------------------------- | ------------------------------------------------- |
| Agent Evaluation             | `V3Evaluator`                           | [packages/evals/framework/verifierAdapter.ts:103-122]() | Runs LLM-based verification/scoring of trajectories |
| Rubric Caching              | `RubricCache`                           | [packages/evals/framework/rubricCache.ts:46-103]()      | Persistent caching of AI-generated rubrics        |
| Task Specification          | `TaskSpec`                             | [packages/evals/framework/verifierAdapter.ts:8]()       | Task metadata, instruction, and rubric info       |
| Trajectory Representation   | `Trajectory`, `TrajectoryStep`         | [packages/evals/framework/harnesses/trajectoryAdapter.ts:23-145]() | Captures execution steps, evidence, and metadata  |
| Trajectory Persistence      | `persistAdapterTrajectory()`            | [packages/evals/framework/harnesses/persistTrajectory.ts:50-112]() | Writes trajectory and results atomically          |
| Rubric Resolution & Logic   | `resolveRubricTraced()`                 | [packages/evals/framework/verifierAdapter.ts:141-184]() | Loads/creates rubric with caching and tracing      |
| Verdict Processing & Gates  | `applyVerdictGates()`                   | [packages/evals/framework/verifierAdapter.ts:28]()      | Processes raw judge scores through acceptance gates |
| Dataset Integration: WebTailBench | `buildWebTailBenchTestcases()`      | [packages/evals/suites/webtailbench.ts:12-103]()        | Loads/parses WebTailBench tasks and rubrics        |
| Offline Verification CLI    | `handleVerify()`                        | [packages/evals/tui/commands/verify.ts:117-180]()       | Runs offline verifier on persisted trajectory      |

Sources:  
[packages/evals/framework/verifierAdapter.ts:8-122](),  
[packages/evals/framework/rubricCache.ts:46-103](),  
[packages/evals/framework/harnesses/trajectoryAdapter.ts:23-145](),  
[packages/evals/framework/harnesses/persistTrajectory.ts:50-112](),  
[packages/evals/suites/webtailbench.ts:12-103](),  
[packages/evals/tui/commands/verify.ts:23-180]()

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: Execution & Persistence Mapping

```mermaid
graph TD
    NaturalExecution["NaturalLanguageTaskExecution"] --> CodeTrajectoryAdapter["TrajectoryAdapter / CodexTrajectoryAdapter"]
    CodeTrajectoryAdapter --> CodeBuildTrajectory["buildTrajectory"]
    CodeBuildTrajectory --> CodePersist["persistAdapterTrajectory"]
    CodePersist --> CodeDiskFiles["trajectory.json / scores/result.json"]
```

Sources:  
[packages/evals/framework/harnesses/trajectoryAdapter.ts:1-186](),  
[packages/evals/framework/harnesses/persistTrajectory.ts:50-112]()

### Diagram 2: Evaluation & Verification Mapping

```mermaid
graph TD
    NaturalJudgeSpec["NaturalLanguageRubricAndInstructions"] --> CodeV3Evaluator["V3Evaluator.verify"]
    CodeV3Evaluator --> CodeRubricCache["RubricCache.read / write"]
    CodeV3Evaluator --> CodeVerifierGates["applyVerdictGates"]
    CodeVerifierGates --> CodeEvaluationResult["EvaluationResult"]
```

Sources:  
[packages/evals/framework/verifierAdapter.ts:103-184](),  
[packages/evals/framework/rubricCache.ts:46-103]()

---

# Summary

The Verifier and Trajectory System introduces a powerful evaluation pipeline enabling offline, reproducible scoring of AI agent behavior using archived execution traces enriched with human- and AI-derived rubrics. The decoupling of live agent runs from the costly LLM evaluation yields scalable benchmarking across multiple datasets and models. Through careful persistence, rubric caching, and verdict gating, the system ensures high-quality, trustworthy grades while supporting fail-safe audit and debugging capabilities.

Sources:  
- [packages/evals/framework/verifierAdapter.ts:1-192]()  
- [packages/evals/framework/harnesses/persistTrajectory.ts:1-112]()  
- [packages/evals/framework/harnesses/trajectoryAdapter.ts:1-186]()  
- [packages/evals/tui/commands/verify.ts:1-175]()  
- [packages/evals/suites/webtailbench.ts:1-103]()  
- [packages/evals/scripts/backfill-webtailbench-rubrics.ts:1-162]()  
- [packages/evals/framework/rubricCache.ts:1-103]()

---

# Page: External Agent Runners and Adapters

# External Agent Runners and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/integrations/cli-agents/cursor.mdx](packages/docs/v4/integrations/cli-agents/cursor.mdx)
- [packages/evals/browseCliPaths.ts](packages/evals/browseCliPaths.ts)
- [packages/evals/core/tools/browse_cli.ts](packages/evals/core/tools/browse_cli.ts)
- [packages/evals/framework/claudeCodeRunner.ts](packages/evals/framework/claudeCodeRunner.ts)
- [packages/evals/framework/claudeCodeToolAdapter.ts](packages/evals/framework/claudeCodeToolAdapter.ts)
- [packages/evals/framework/codexRunner.ts](packages/evals/framework/codexRunner.ts)
- [packages/evals/framework/cursorRunner.ts](packages/evals/framework/cursorRunner.ts)
- [packages/evals/framework/cursorToolAdapter.ts](packages/evals/framework/cursorToolAdapter.ts)
- [packages/evals/framework/eveToolAdapter.ts](packages/evals/framework/eveToolAdapter.ts)
- [packages/evals/framework/harnesses/cursorAdapter.ts](packages/evals/framework/harnesses/cursorAdapter.ts)
- [packages/evals/tests/browseCliPaths.test.ts](packages/evals/tests/browseCliPaths.test.ts)
- [packages/evals/tests/core/browse-cli-adapter.test.ts](packages/evals/tests/core/browse-cli-adapter.test.ts)
- [packages/evals/tests/framework/claudeCodeRunner.test.ts](packages/evals/tests/framework/claudeCodeRunner.test.ts)
- [packages/evals/tests/framework/claudeCodeToolAdapter.test.ts](packages/evals/tests/framework/claudeCodeToolAdapter.test.ts)
- [packages/evals/tests/framework/codexRunner.test.ts](packages/evals/tests/framework/codexRunner.test.ts)
- [packages/evals/tests/framework/cursorAdapter.test.ts](packages/evals/tests/framework/cursorAdapter.test.ts)
- [packages/evals/tests/framework/cursorRunner.test.ts](packages/evals/tests/framework/cursorRunner.test.ts)
- [packages/evals/tests/framework/cursorToolAdapter.test.ts](packages/evals/tests/framework/cursorToolAdapter.test.ts)
- [packages/evals/tests/framework/eveFinalAnswer.test.ts](packages/evals/tests/framework/eveFinalAnswer.test.ts)
- [packages/evals/tests/framework/eveRunner.test.ts](packages/evals/tests/framework/eveRunner.test.ts)
- [packages/evals/tests/framework/eveToolAdapter.test.ts](packages/evals/tests/framework/eveToolAdapter.test.ts)
- [packages/evals/tests/framework/stepBudget.test.ts](packages/evals/tests/framework/stepBudget.test.ts)
- [packages/evals/tests/framework/toolSurfaceResolution.test.ts](packages/evals/tests/framework/toolSurfaceResolution.test.ts)
- [packages/integrations/claude-agent-sdk/src/index.ts](packages/integrations/claude-agent-sdk/src/index.ts)
- [packages/integrations/claude-agent-sdk/tsconfig.json](packages/integrations/claude-agent-sdk/tsconfig.json)
- [packages/integrations/claude-agent-sdk/tsdown.config.ts](packages/integrations/claude-agent-sdk/tsdown.config.ts)
- [packages/integrations/codex-sdk/src/index.ts](packages/integrations/codex-sdk/src/index.ts)
- [packages/integrations/codex-sdk/tsconfig.json](packages/integrations/codex-sdk/tsconfig.json)
- [packages/integrations/codex-sdk/tsdown.config.ts](packages/integrations/codex-sdk/tsdown.config.ts)
- [packages/integrations/codex/src/agent.ts](packages/integrations/codex/src/agent.ts)
- [packages/integrations/cursor-sdk/src/index.ts](packages/integrations/cursor-sdk/src/index.ts)

</details>



This page documents the external harness runners and tool adapters located in `packages/evals/framework`. These packages include the runners and adapters for external AI systems such as Claude Code, Codex, Cursor, Eve, fx, Mastra, Pi, and DeepAgents. They integrate external AI agents within the Stagehand evaluation framework by adhering to a shared `externalRunner` and adapter contract that standardizes interaction with the evaluation system.

---

## External Harness Runner Contract

At the core of executing external AI agents is the `runExternalHarnessTask` function, the main orchestrator for running an external agent's session, processing its raw output, interpreting structured results, and converting those into trajectories for verification and metrics generation [packages/evals/framework/harnesses/externalRunner.ts:1-240]().

### Key Components

- **ExternalHarnessTaskPlan** — Defines the evaluation task specifics: `dataset`, `taskId`, `startUrl`, and natural-language `instruction` given to the agent [packages/evals/framework/externalHarnessPlan.js:1-10]().

- **EvalResultContract** — Specifies the expected format for final results from external agents:
  - `"marker"`: The agent prints a line beginning with `EVAL_RESULT:` followed by compact JSON.
  - `"structured_output"`: The agent returns compact JSON directly, matching a schema [packages/evals/framework/harnesses/externalRunner.ts:76-99]().

- **EVAL_RESULT_SCHEMA** — JSON schema defining required fields `success` (bool), `summary` (string), and `finalAnswer` (string) for validation of structured output [packages/evals/framework/harnesses/externalRunner.ts:20-29]().

- **parseEvalResult** — Robust parser that detects and extracts JSON results either from the EVAL_RESULT marker line or raw JSON output, prioritizing the last marker when multiple exist [packages/evals/framework/harnesses/externalRunner.ts:39-59](), [packages/evals/tests/framework/externalRunner.test.ts:45-50]().

- **buildExternalHarnessPrompt** — Constructs the initial prompt given to the external agent by combining task instructions, tool usage instructions, and the result contract requirements [packages/evals/framework/harnesses/externalRunner.ts:68-100]().

- **ExternalHarnessSessionOutcome** — Encapsulates the agent run's raw output, result text, transcript, status, stop reason, token usage, and metrics [packages/evals/framework/harnesses/externalRunner.ts:112-122]().

- **ExternalHarnessToolAdapterLike** — Interface for tool adapters to communicate prompts, capture evidence, drain step observations, and match observed tools [packages/evals/framework/harnesses/externalRunner.ts:124-129]().

- **runSession** — Provided by specific agent runners, this asynchronously executes the agent transcript and returns the session outcome [packages/evals/framework/harnesses/externalRunner.ts:151]().

- **toTrajectory** — Converts raw and parsed session results with observations into a `Trajectory` object for verification and analysis [packages/evals/framework/harnesses/externalRunner.ts:152]().

### Data Flow and Natural Language to Code Entity Space Bridge

Title: External Harness Runner Lifecycle and Entity Bridge
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TaskSpec["ExternalHarnessTaskPlan: dataset, taskId, startUrl, instruction"]
        UserPrompt["buildExternalHarnessPrompt()"]
        TaskSpec --> UserPrompt
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        UserPrompt --> HarnessRunner["runExternalHarnessTask()"]
        HarnessRunner --> RunSession["runSession()"]
        RunSession --> SessionOutcome["ExternalHarnessSessionOutcome"]
        SessionOutcome --> ParseEval["parseEvalResult()"]
        ParseEval --> ParsedResult["ParsedEvalResult"]
        ParsedResult --> ToTrajectory["toTrajectory()"]
        ToTrajectory --> TrajectoryObj["Trajectory"]
        TrajectoryObj --> Verifier["ExternalHarnessVerifierConfig"]
    end
```

Sources:  
* [packages/evals/framework/harnesses/externalRunner.ts:20-171]()  
* [packages/evals/framework/externalHarnessPlan.js:1-10]()  
* [packages/evals/tests/framework/externalRunner.test.ts:45-50]()

---

## External Agent Tool Adapters

External agents utilize tool adapters which provide an abstraction over how agent tools/capabilities are instantiated, run, and how their outputs are parsed into the evaluation framework’s standard `Trajectory` format. These adapters often wrap or prepare external tool runtimes and environments [packages/evals/framework/claudeCodeToolAdapter.ts:33-70]().

### `TrajectoryAdapter` Interface

The `TrajectoryAdapter` interface defines a critical conversion method:

- `fromHarnessResult(result: TRunResult, taskSpec: TaskSpec): Trajectory`

This method converts raw agent run results and messages from the harness into the normalized `Trajectory` data format consumed by the evaluation and verification layers [packages/evals/framework/harnesses/cursorAdapter.ts:1-40]().

Handlers implementing this interface include:

- `CursorTrajectoryAdapter`: used for Cursor agent runs [packages/evals/framework/harnesses/cursorAdapter.ts:1-40]()
- `FxTrajectoryAdapter`: for fx agent runs [packages/evals/framework/harnesses/fxAdapter.ts:1-30]()

### `PreparedToolAdapter` Contract

Tool adapter preparation functions (e.g., `prepareClaudeCodeToolAdapter`, `prepareBrowseCliHarnessAdapter`) are responsible for:

- Selecting the tool surface for interaction (e.g., `browse_cli`, `stagehand_facade`, `playwright_mcp`, `cdp_code`) [packages/evals/framework/claudeCodeToolAdapter.ts:33-101]().
- Resolving startup profiles which define how the tool sessions are bootstrapped (e.g., `tool_launch_local`, `tool_create_browserbase`) [packages/evals/framework/claudeCodeToolAdapter.ts:33-39]().
- Establishing working directories and environment variable maps for tool runtime isolation [packages/evals/framework/claudeCodeToolAdapter.ts:41-48]().

They also provide:

- System prompt / instruction injections (`promptInstructions`) [packages/evals/framework/claudeCodeToolAdapter.ts:48]().
- Hooks for evidence capture (`captureEvidence`) [packages/evals/framework/claudeCodeToolAdapter.ts:57]().
- Functions for collecting step observations (`drainStepObservations`) [packages/evals/framework/claudeCodeToolAdapter.ts:60]().
- Clean-up functions for asynchronous teardown (`cleanup`) [packages/evals/framework/claudeCodeToolAdapter.ts:69]().

Sources:  
* [packages/evals/framework/harnesses/cursorAdapter.ts:1-40]()  
* [packages/evals/framework/harnesses/fxAdapter.ts:1-30]()  
* [packages/evals/framework/claudeCodeToolAdapter.ts:33-101]()

---

## Claude Code Runner and Adapter

The Claude Code harness executes sessions with the `runClaudeCodeAgent` function leveraging the `@browserbasehq/stagehand-integrations-claude-agent-sdk` [packages/evals/framework/claudeCodeRunner.ts:1-8](). 

### Tool Surface Preparation

- `prepareClaudeCodeToolAdapter` resolves the tool surface, defaulting to `browse_cli` when unspecified [packages/evals/framework/claudeCodeToolAdapter.ts:181-189]().

- Supported tool surfaces for Claude Code include:
  - `browse_cli`
  - `playwright_code`
  - `cdp_code`
  - `stagehand_code`
  - `playwright_mcp`
  - `chrome_devtools_mcp`
  - `stagehand_facade`
  - `stagehand_facade_legacy`
  
  [packages/evals/framework/claudeCodeToolAdapter.ts:92-101]().

- For `browse_cli`, the adapter installs the CLI skill into an isolated workspace. It also appends an "eval harness addendum" to the skill source that restricts certain operations, such as ecosystem-wide installs or repository edits, to maintain evaluation isolation and determinism [packages/evals/framework/claudeCodeToolAdapter.ts:110-134]().

- Allowed tools default to `["Skill"]`, but can include `"Bash"` if the `EVAL_CLAUDE_CODE_ALLOW_UNSANDBOXED_LOCAL` environment variable is set to `"true"` [packages/evals/framework/claudeCodeToolAdapter.ts:173-179]().

- `isAllowedBrowseCommand` enforces that only direct `browse` commands are allowed during evaluation, forbidding shell operators or arbitrary command strings [packages/evals/tests/framework/claudeCodeToolAdapter.test.ts:96-104]().

### Execution and Result Handling

- The prompt to Claude Code agents is constructed with a `"marker"` contract so the agent emits an `EVAL_RESULT:` line carrying result JSON [packages/evals/framework/claudeCodeRunner.ts:45-50]().

- Results are parsed with `parseClaudeCodeResult` to extract outcome details [packages/evals/framework/claudeCodeRunner.ts:52-54]().

- Token counts (input, output, cached tokens) and total turns are extracted and exposed as Braintrust metrics for telemetry and billing [packages/evals/framework/claudeCodeRunner.ts:160-174]().

- `runClaudeAgentSession` runs the actual interaction with the Claude model, managing allowed tools, MCP server integration, environmental variables, and startup profiles to control the agent runtime sandbox and permissions [packages/evals/framework/claudeCodeRunner.ts:85-109]().

### Claude Code & Browse CLI Natural Language to Code Entity Space Bridge

Title: Claude Code and Browse CLI Execution Bridge
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PromptInstructions["promptInstructions: Use browse CLI"]
        AgentNaturalGoal["User task instructions & startUrl"]
        PromptInstructions & AgentNaturalGoal --> ClaudeModel["Claude Agent (Claude Agent SDK)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ClaudeModel --> RunClaudeAgent["runClaudeCodeAgent()"]
        RunClaudeAgent --> PrepareAdapter["prepareClaudeCodeToolAdapter()"]
        PrepareAdapter --> BrowseCliSession["BrowseCliSession (browse_cli.ts)"]
        BrowseCliSession --> BrowseCliRuntime["BrowseCliRuntime.runJson()"]
        BrowseCliRuntime --> ExecFile["execFileAsync(browse bin/run.js)"]
        ExecFile --> BrowserInstance["Active Browser Session"]
    end
```

Sources:  
* [packages/evals/framework/claudeCodeRunner.ts:1-109]()  
* [packages/evals/framework/claudeCodeToolAdapter.ts:92-189]()  
* [packages/evals/tests/framework/claudeCodeToolAdapter.test.ts:96-104]()  
* [packages/evals/core/tools/browse_cli.ts:95-117]()

---

## Codex Runner and Adapter

The Codex agent integration is implemented via the `runCodexAgent` function in `packages/evals/framework/codexRunner.ts`, which calls into `@browserbasehq/stagehand-integrations-codex-sdk` [packages/evals/framework/codexRunner.ts:1-76]().

### Execution Characteristics

- Uses a `"structured_output"` result contract expected to produce JSON conforming to the `EVAL_RESULT_SCHEMA` [packages/evals/framework/codexRunner.ts:101-133]().
- Thread parameters include sandbox mode, approval policy, network access control, and search mode flags [packages/evals/framework/codexRunner.ts:124-132]().
- The SDK’s prepared threads run asynchronously and stream events back, including tool-step completions and token usage [packages/evals/framework/codexRunner.ts:146-168]().
- The adapter maps raw Codex events and token usage into normalized trajectory structures and metrics using `codexAdapter.fromHarnessResult` [packages/evals/framework/codexRunner.ts:170-185]().
- Maximum allowed tool steps is configured via `EVAL_CODEX_MAX_STEPS` or `AGENT_EVAL_MAX_STEPS` [packages/evals/framework/codexRunner.ts:89-93]().
- MCP server configurations in `packages/integrations/codex/src/agent.ts` bind the Stagehand facade stdio server (`@browserbasehq/stagehand-integrations/facade/stdio-server`) for headless tool execution [packages/integrations/codex/src/agent.ts:17-40]().

Sources:  
* [packages/evals/framework/codexRunner.ts:1-185]()  
* [packages/integrations/codex/src/agent.ts:17-40]()

---

## Cursor, Eve, fx, and Other Agent Runners

The evaluation framework includes similar runner and adapter pairs for the following external agent integrations:

- **Cursor**: Runner via `runCursorAgent` and prepared by `prepareCursorToolAdapter` with runtime adapters in `cursorAdapter.ts` [packages/evals/framework/cursorRunner.ts:1-97](), [packages/evals/framework/cursorToolAdapter.ts:1-50]().
- **Eve**: Runner via `runEveAgent` and prepared by `prepareEveToolAdapter` with generated app structures, MCP bridge support, and middleware wrappers for reasoning summaries [packages/evals/framework/eveToolAdapter.ts:1-176]().
- **fx**: Runner via `runFxAgent` with tool adapters configured in `fxToolAdapter.ts` and result conversion via `fxAdapter.ts`.
- **DeepAgents, Mastra, Pi**: Each supply modular runner utilities and tool adapters adhering to the shared external harness runner contract [packages/evals/framework/deepagentsRunner.ts:1-50]().

Sources:  
* [packages/evals/framework/cursorRunner.ts:1-97]()  
* [packages/evals/framework/cursorToolAdapter.ts:1-50]()  
* [packages/evals/framework/eveToolAdapter.ts:1-176]()

---

## References

- `packages/evals/framework/harnesses/externalRunner.ts`  
- `packages/evals/framework/externalHarnessPlan.js`  
- `packages/evals/framework/claudeCodeToolAdapter.ts`  
- `packages/evals/framework/claudeCodeRunner.ts`  
- `packages/evals/framework/codexRunner.ts`  
- `packages/evals/framework/cursorRunner.ts`
- `packages/evals/framework/cursorToolAdapter.ts`
- `packages/evals/framework/eveToolAdapter.ts`
- `packages/evals/framework/eveRunner.ts`
- `packages/evals/core/tools/browse_cli.ts`
- `packages/integrations/codex/src/agent.ts`

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/docs/v2/best-practices/contributing.mdx](packages/docs/v2/best-practices/contributing.mdx)
- [packages/docs/v2/first-steps/introduction.mdx](packages/docs/v2/first-steps/introduction.mdx)
- [packages/docs/v3/first-steps/introduction.mdx](packages/docs/v3/first-steps/introduction.mdx)
- [packages/sdk-go/README.md](packages/sdk-go/README.md)
- [packages/sdk-python/README.md](packages/sdk-python/README.md)
- [packages/sdk-python/scripts/generate.py](packages/sdk-python/scripts/generate.py)
- [packages/sdk-python/scripts/smoke.py](packages/sdk-python/scripts/smoke.py)
- [packages/sdk-python/src/stagehand/_validation.py](packages/sdk-python/src/stagehand/_validation.py)
- [packages/sdk-python/tests/test_generate.py](packages/sdk-python/tests/test_generate.py)
- [packages/sdk-python/tests/test_page.py](packages/sdk-python/tests/test_page.py)

</details>



This page provides a high-level overview for developers who want to contribute to or extend Stagehand. The project uses a protocol-first architecture with multi-language SDKs (TypeScript, Python, and Go), relying on a common JSON-RPC schema (`stagehand.v4.json`) to ensure parity and correctness across all implementations [README.md:43-50]().

This guide introduces the monorepo structure, core development workflows, builds, testing strategies, release process, and documentation tooling. Each topic links to more detailed child pages for in-depth explanations.

---

## Monorepo Structure and Packages

Stagehand is managed as a single `pnpm` workspace that organizes packages for the protocol, extension runtime, and language SDKs:

| Package | Directory | Purpose |
|---------|-----------|---------|
| **@browserbasehq/stagehand-protocol** | `packages/protocol/` | Defines JSON-RPC API schema, types, and protocol contract to drive SDKs and extension [turbo.json:15-18]() |
| **@browserbasehq/stagehand-extension** | `packages/extension/` | The browser runtime extension implementing protocol handlers [turbo.json:19-23]() |
| **@browserbasehq/stagehand (SDK-TS)** | `packages/sdk-ts/` | TypeScript SDK built from protocol specs [turbo.json:24-28]() |
| **stagehand (SDK-Python)** | `packages/sdk-python/` | Python SDK with Pydantic models generated from protocol schema [turbo.json:44-48]() |
| **sdk-go (SDK-Go)** | `packages/sdk-go/` | Go SDK with code generation for JSON-RPC bindings and types [turbo.json:49-60]() |
| **@browserbasehq/stagehand-evals** | `packages/evals/` | Evaluation harness for testing and benchmarking integrations [packages/evals/package.json:2-5]() |
| **integrations** | `packages/integrations/` | Framework connectors and session facades (MCP, Mastra, CrewAI, etc.) [pnpm-workspace.yaml:3-3]() |
| **docs** | `packages/docs/` | Documentation site source with Mintlify and versioned content |

For details on prerequisites, toolchain installation (Node, `pnpm`, `just`, `uv`, Go), and the `justfile` command runner, see [Development Environment Setup](#11.1).

Sources: [pnpm-workspace.yaml:1-4](), [turbo.json:14-65](), [README.md:128-131]()

---

## Development Workflow and Code Generation

A key feature of Stagehand’s development workflow is the protocol-first code generation pipeline, which drives multi-language parity and ensures consistent runtime behavior. The process starts with the single source-of-truth JSON schema (`stagehand.v4.json`) that defines all RPC methods, schemas, and messages.

### Bridge Diagram: Protocol to Code Generation

```mermaid
graph TD
  subgraph "Natural_Language_Protocol_Space"
    ProtocolFile["packages/protocol/stagehand.v4.json"]
  end

  subgraph "Code_Entity_Space"
    ProtocolFile -->|"just generate"| PyModels["packages/sdk-python/src/stagehand/_generated/models.py"]
    ProtocolFile -->|"just generate"| GoModels["packages/sdk-go/models.gen.go"]
    ProtocolFile -->|"just generate"| ExtensionBuild["packages/extension/dist/"]
  end

  subgraph "Parity_Verification"
    PyModels -- validated by --> ast_grep["ast-grep parity rules"]
    GoModels -- validated by --> ast_grep
    ast_grep --> Vitest["sdk-parity.test.ts in TypeScript SDK"]
  end
```
Sources: [justfile:11-17](), [packages/sdk-python/scripts/generate.py:26-28](), [turbo.json:14-60]()

---

## Build System Architecture

The Stagehand build system relies on Turbo to manage and cache builds respecting the package dependency graph.

### Bridge Diagram: Build DAG to Code Entities

```mermaid
graph LR
  subgraph "Natural_Language_Build_Space"
    TurboDag["Turbo Task DAG"]
  end

  subgraph "Code_Entity_Space"
    protocol["@browserbasehq/stagehand-protocol#build"] --> extension["@browserbasehq/stagehand-extension#build"]
    extension --> sdk_ts["@browserbasehq/stagehand#build"]
    protocol --> sdk_python_generate["packages/sdk-python/scripts/generate.py"]
    protocol --> sdk_go_generate["packages/sdk-go/internal/generator"]

    sdk_ts --> evals["@browserbasehq/stagehand-evals#build"]
    sdk_ts --> integrations["@browserbasehq/stagehand-integrations#build"]
  end
```
Sources: [turbo.json:14-43](), [.github/workflows/release.yml:105-106]()

For full Turbo config, caching details, tsconfig setup, and dependency version management via the `pnpm` catalog, see [Build System and Turbo](#11.2).

---

## Testing & Quality Infrastructure

Stagehand enforces cross-language parity and correctness through comprehensive test suites and code quality tools, including Vitest for unit/browser tests, Pytest for Python, Go tests, ast-grep and oxlint rule validations, package contract tests, protocol schema tests, and CTRF coverage reporting [justfile:38]().

For details on executing test suites and quality gates, see [Testing Infrastructure](#11.3).

Sources: [justfile:37-41](), [.github/workflows/release.yml:56-60]()

---

## Release Process and Multi-Language Coordination

Stagehand’s release process is automated via GitHub Actions workflows that coordinate versioning, building, and publishing across all supported languages:

- **TypeScript SDK**: Uses Changesets to manage version bumps and release pull requests, publishing packages to npm [.github/workflows/release.yml:19-75]().
- **Python SDK**: Uses `uv` with PEP 440-compliant alpha versions for pre-release snapshots [.github/workflows/release.yml:43-60]().
- **Go SDK**: Uses Go module versioning and Git tags.
- Changelogs from each language area are automatically consolidated with `consolidate-changelogs.ts` [justfile:20]().

### Bridge Diagram: Release Coordination Workflow

```mermaid
flowchart TD
    subgraph "Natural_Language_Release_Space"
      ReleaseWorkflow["GitHub Actions Release Workflow"]
    end

    subgraph "Code_Entity_Space"
      Source["GitHub main branch"]
      Changesets["changesets/action"]
      UVPython["scripts/release/python-alpha-version.ts"]
      GoRelease["Go module git tags"]
      Consolidate["scripts/release/consolidate-changelogs.ts"]
      PublishTS["_publish-typescript target"]
      PublishPy["PyPI wheels build.py"]
      PublishGo["Go SDK publish"]

      Source --> Changesets --> PublishTS
      Source --> UVPython --> PublishPy
      Source --> GoRelease --> PublishGo
      Changesets & UVPython & GoRelease --> Consolidate
    end
```
Sources: [.github/workflows/release.yml:1-220](), [scripts/release/consolidate-changelogs.ts:66-93](), [.changeset/config.json:1-23]()

For comprehensive details on the release workflow, see [Release Process and Changesets](#11.4).

---

## Documentation Site

The Stagehand documentation is generated and hosted from `packages/docs` using Mintlify tools, featuring versioned content, automated snippet synchronization via `sync-sdk-docs.js`, language selectors, OpenAPI references, and media assets.

For details on configuring navigation in `docs.json` and managing assets, see [Documentation Site](#11.5).

Sources: [justfile:43-45]()

---

## Related Child Pages

- [Development Environment Setup](#11.1)  
- [Build System and Turbo](#11.2)  
- [Testing Infrastructure](#11.3)  
- [Release Process and Changesets](#11.4)  
- [Documentation Site](#11.5)  

---

This page serves as the parent overview for developer guidance on Stagehand. Please refer to the linked child pages for deeper technical and operational specifics.

Sources:  
[README.md:43-50](), [pnpm-workspace.yaml:1-4](), [turbo.json:14-65](), [justfile:1-107](), [.github/workflows/release.yml:1-220](), [scripts/release/consolidate-changelogs.ts:66-93](), [packages/sdk-python/scripts/generate.py:26-28]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/docs/v2/best-practices/contributing.mdx](packages/docs/v2/best-practices/contributing.mdx)
- [packages/docs/v2/first-steps/introduction.mdx](packages/docs/v2/first-steps/introduction.mdx)
- [packages/docs/v3/first-steps/introduction.mdx](packages/docs/v3/first-steps/introduction.mdx)
- [packages/sdk-go/README.md](packages/sdk-go/README.md)
- [packages/sdk-python/README.md](packages/sdk-python/README.md)
- [packages/sdk-python/scripts/generate.py](packages/sdk-python/scripts/generate.py)
- [packages/sdk-python/scripts/smoke.py](packages/sdk-python/scripts/smoke.py)
- [packages/sdk-python/src/stagehand/_validation.py](packages/sdk-python/src/stagehand/_validation.py)
- [packages/sdk-python/tests/test_generate.py](packages/sdk-python/tests/test_generate.py)
- [packages/sdk-python/tests/test_page.py](packages/sdk-python/tests/test_page.py)

</details>



This document provides technical instructions for setting up a local development environment for the Stagehand v4 monorepo. It covers prerequisites, environment configuration, the multi-language build pipeline driven by the `justfile` command runner, detailed installation and build steps, and verification mechanisms.

Sources: [.github/workflows/release.yml:1-193](), [justfile:1-81]()

---

## Prerequisites

Stagehand v4 supports TypeScript, Python, and Go SDKs, each with specific runtime and tooling requirements. The following software must be installed and appropriately versioned to develop, build, and test the repository:

| Software | Version | Role and Notes |
|---|---|---|
| **Node.js** | `>= 24.0.0` | JavaScript runtime for TypeScript packages and monorepo orchestration with `pnpm` [.github/workflows/release.yml:34-36]() |
| **pnpm** | `11.11.0` | Fast, disk-efficient package manager for Node.js workspaces [.github/workflows/release.yml:29-31]() |
| **uv** | `0.11.29` | Python package manager, environment isolation, and tooling utility [.github/workflows/release.yml:48-52]() |
| **Go** | Latest stable | Go toolchain for `packages/sdk-go` compilation, extension packaging, and code generation [justfile:8-9]() |
| **Chrome** | Latest stable | Chromium-based browser needed for local browser automation and running the extension runtime |
| **just** | Latest | Command runner system invoked by the `justfile` to automate multi-language build and tests [.github/workflows/release.yml:56]() |

These versions align with `.github/workflows/release.yml` and `justfile` specifications to ensure consistency between local development and CI/CD pipelines.

Sources: [.github/workflows/release.yml:1-62](), [justfile:1-9]()

---

## Environment Configuration

### API Keys and Runtime Environment Variables

Local execution of tests, examples, and agent workloads requires specific environment variables:

| Variable | Usage |
|---|---|
| `OPENAI_API_KEY` | API key for OpenAI models used by Stagehand AI primitives (`act()`, `extract()`, `observe()`) |
| `BROWSERBASE_API_KEY` | Browserbase platform API key for hosting managed sessions via `browserbase.launch()` or `browserbase.connect()` |
| `CHROME_PATH` | Optional explicit filesystem path to the Chrome/Chromium executable if local autodetection fails |

The `.env.example` file serves as a template for local configuration across the monorepo packages.

Sources: [.github/workflows/release.yml:1-193](), [justfile:1-81]()

---

## Setup Tools and Recipes Code Mapping

This diagram bridges the natural language description of setup tasks to the underlying code entities, build scripts, and recipe targets defined in `justfile` and python generation scripts.

```mermaid
title "Setup Tools and Recipes Code Mapping"
graph TD
    subgraph "Setup_Tools"
        PNPM["pnpm"]
        UV["uv"]
        GO["go"]
        JUST["just"]
    end

    subgraph "Core_Scripts"
        S_GEN_PY["packages/sdk-python/scripts/generate.py"]
        S_GEN_GO["packages/sdk-go/internal/generator"]
    end

    subgraph "Justfile_Recipes"
        J_INSTALL["just install"]
        J_GENERATE["just generate"]
        J_BUILD["just build"]
        J_CHECK["just check"]
    end

    JUST -- "triggers" --> J_INSTALL
    J_INSTALL -- "calls" --> PNPM
    J_INSTALL -- "calls" --> UV
    J_INSTALL -- "calls" --> GO

    JUST -- "triggers" --> J_GENERATE
    J_GENERATE -- "runs" --> S_GEN_PY
    J_GENERATE -- "runs" --> S_GEN_GO

    JUST -- "triggers" --> J_BUILD
    J_BUILD -- "runs" --> PNPM

    J_CHECK -- "executes" --> J_CHECK
```

Sources: [justfile:5-34](), [packages/sdk-python/scripts/generate.py:1-40]()

---

## Cross-Language Build Pipeline and Data Flow

Stagehand v4 enforces multi-language SDK parity via a protocol-first architecture centered on a single JSON schema (`stagehand.v4.json`). The build pipeline compiles assets and generates SDK bindings in order:

```mermaid
title "Cross-Language Build Pipeline"
graph LR
    subgraph "Source_of_Truth"
        SCHEMA["stagehand.v4.json"]
    end

    subgraph "TypeScript_Pipeline"
        EXT["packages/extension"]
        SDK_TS["packages/sdk-ts"]
    end

    subgraph "Python_Pipeline"
        SDK_PY["packages/sdk-python"]
        GEN_PY["packages/sdk-python/scripts/generate.py"]
    end

    subgraph "Go_Pipeline"
        SDK_GO["packages/sdk-go"]
        GEN_GO["packages/sdk-go/internal/generator"]
    end

    SCHEMA -- "pnpm build" --> EXT
    EXT -- "pnpm --filter ./packages/sdk-ts build" --> SDK_TS
    SCHEMA -- "python scripts/generate.py" --> GEN_PY
    GEN_PY -- "generates" --> SDK_PY
    SCHEMA -- "go generate" --> GEN_GO
    GEN_GO -- "generates" --> SDK_GO
```

Sources: [justfile:11-16](), [packages/sdk-python/scripts/generate.py:23-28]()

---

## Installation and Build Steps

Developers use the `just` command runner to orchestrate tasks across TypeScript, Python, and Go environments.

### 1. Initial Setup

Clone the repository and install dependencies across all language ecosystems using the install recipe [justfile:5-9]():

```bash
git clone https://github.com/browserbase/stagehand.git
cd stagehand
just install
```

This recipe executes:
- `pnpm install` for TypeScript workspace packages.
- `uv --directory packages/sdk-python sync --locked` for the Python virtual environment and locked dependencies.
- `go mod download` for Go SDK and generator modules.

Sources: [justfile:5-9]()

### 2. Multi-Language Build

Compile all packages, SDKs, and browser extensions with [justfile:75-81]():

```bash
just build
```

This recipe executes TypeScript compilation (`pnpm build`), Python build scripts (`packages/sdk-python/scripts/build.py`), extension verification (`internal/extensionpack`), and Go compilation (`go build`).

Sources: [justfile:75-81]()

### 3. Protocol and SDK Code Generation

Regenerate Python and Go SDK wire models and serialization schemas from the core protocol definition via [justfile:11-16]():

```bash
just generate
```

Sources: [justfile:11-16]()

### 4. Linting, Verification, and Testing

Run the comprehensive validation suite via [justfile:18-34]():

```bash
just check
```

This executes linter checks, typechecking (`ty check` / `pnpm check`), schema validation, formatting verification (`ruff format --check`, `gofmt`), and vetting (`go vet`). 

To automatically format codebase sources across languages, run [justfile:69-74]():

```bash
just fmt
```

To execute unit tests across all language SDKs [justfile:38-43]():

```bash
just test
```

Sources: [justfile:18-43](), [justfile:69-74]()

### 5. Running Examples

Validate runtime setup by executing provided SDK examples [justfile:47-68]():

```bash
just example act
just go-example act
```

Sources: [justfile:47-68]()

---

# Page: Build System and Turbo

# Build System and Turbo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [packages/evals/framework/benchHarness.ts](packages/evals/framework/benchHarness.ts)
- [packages/evals/lib/AISdkClientWrapped.ts](packages/evals/lib/AISdkClientWrapped.ts)
- [packages/evals/package.json](packages/evals/package.json)
- [packages/evals/tests/framework/benchHarness.test.ts](packages/evals/tests/framework/benchHarness.test.ts)
- [packages/protocol/package.json](packages/protocol/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope
This page details the Stagehand monorepo build system, which relies on **Turborepo (Turbo)** to orchestrate parallel tasks, builds, linting, and testing across the workspace (`https://github.com/browserbase/stagehand`). It explains the Turbo task dependency graph (DAG) that sequences builds from the core protocol schema through the browser extension, multi-language SDKs, CLI, integrations, and evaluation packages. It covers Turbo's caching mechanism, tooling configurations, and the `pnpm` catalog used for central dependency version management.

Sources: [package.json:1-31](), [turbo.json:1-12](), [pnpm-workspace.yaml:1-6]()

---

## Turbo Monorepo Orchestration

Stagehand uses Turborepo to manage task execution order, input/output caching, and parallelism across packages. The core configuration files controlling Turbo's behavior reside at the repository root:

- `turbo.json`: Defines the task graph, dependencies, inputs, and outputs [turbo.json:1-12]().
- `package.json`: Central workspace descriptor containing workspace scripts and root dependency references [package.json:1-31]().
- `pnpm-workspace.yaml`: Manages workspace packages and catalogs dependency versions [pnpm-workspace.yaml:1-6]().

Build tasks focus on compiling and generating outputs in a prescribed order given inter-package dependencies. Turbo caches build outputs keyed by inputs and environment variables, which accelerates repeated builds by skipping unchanged targets.

### Title: Turbo Orchestration Mapping to Code Entities
```mermaid
graph TB
    subgraph "Configuration Space"
        RootConfig["package.json"]
        TurboTaskConfig["turbo.json"]
        WorkspaceCatalog["pnpm-workspace.yaml"]
    end

    subgraph "Package Manifest Space"
        ProtocolPackage["packages/protocol/package.json"]
        ExtensionPackage["packages/extension/package.json"]
        SdkTsPackage["packages/sdk-ts/package.json"]
    end

    subgraph "Code Generation Space"
        PythonGen["scripts/generate.py"]
    end

    RootConfig -->|"orchestrated by"| TurboTaskConfig
    TurboTaskConfig -->|"targets"| ProtocolPackage
    TurboTaskConfig -->|"targets"| ExtensionPackage
    TurboTaskConfig -->|"targets"| SdkTsPackage
    ProtocolPackage -->|"schema source for"| PythonGen
    ExtensionPackage -->|"depends on"| ProtocolPackage
    SdkTsPackage -->|"depends on"| ExtensionPackage
    WorkspaceCatalog -.->|"pins versions for"| RootConfig
```
Sources: [package.json:1-31](), [turbo.json:1-33](), [pnpm-workspace.yaml:1-6]()

---

## Build Pipeline Logic: The Task DAG

The dependency graph enforced by Turbo sequences package builds so that artifacts flow correctly from upstream to downstream packages in the pipeline. The primary DAG path forms:

```
protocol → extension → SDKs → cli/integrations/evals
```

### Task Sequence Details

1. **Protocol Package** (`@browserbasehq/stagehand-protocol`):
    - Responsible for generating the core JSON-RPC schema describing the Stagehand v4 protocol.
    - Outputs the canonical schema file `stagehand.v4.json`.
    - Declared as task `@browserbasehq/stagehand-protocol#build` [turbo.json:15-18]().

2. **Extension Package** (`@browserbasehq/stagehand-extension`):
    - Packages the browser extension runtime using the generated protocol schema.
    - Produces browser extension bundles and zip artifacts.
    - Task `@browserbasehq/stagehand-extension#build` depends on protocol build completion [turbo.json:19-28]().

3. **SDK Packages** (`sdk-ts`, `sdk-python`, `sdk-go`):
   - **TypeScript SDK** (`@browserbasehq/stagehand`): Depends on the extension package build and compiles the main TypeScript SDK exposed to users [turbo.json:29-33]().
   - **Python SDK** (`@browserbasehq/sdk-python`): Uses Python generation script (`scripts/generate.py`) driven by the protocol schema to regenerate Python classes, then packages the Python wheel (`build:wheel`) [package.json:28-30](), [turbo.json:107-111]().
   - **Go SDK** (`@browserbasehq/sdk-go`): Runs the Go code generator that embeds the protocol schema and extension assets via task `//#generate:go` [turbo.json:112-123]().

4. **CLI, Integrations, and Eval Suites**:
    - Build tasks depend on upstream SDK builds (using caret `^build` dependencies).
    - Tasks like `@browserbasehq/stagehand-integrations#build` and `@browserbasehq/stagehand-evals#build` execute downstream [turbo.json:42-101]().

### Title: Task DAG Pipeline
```mermaid
flowchart TD
    ProtocolBuild["@browserbasehq/stagehand-protocol#build"]
    ExtensionBuild["@browserbasehq/stagehand-extension#build"]
    TsSdkBuild["@browserbasehq/stagehand#build"]
    PyGen["//#generate:python"]
    GoGen["//#generate:go"]
    IntegrationsBuild["@browserbasehq/stagehand-integrations#build"]
    EvalsBuild["@browserbasehq/stagehand-evals#build"]

    ProtocolBuild --> ExtensionBuild
    ExtensionBuild --> TsSdkBuild
    ProtocolBuild --> PyGen
    ProtocolBuild --> GoGen
    ExtensionBuild --> GoGen
    TsSdkBuild --> IntegrationsBuild
    IntegrationsBuild --> EvalsBuild
```
Sources: [turbo.json:14-118](), [package.json:16-31]()

---

## Dependency Management with pnpm Catalog

Stagehand leverages **pnpm workspaces** for managing multiple interdependent packages and uses `pnpm` catalogs as a centralized version pinning mechanism.

### The pnpm Catalog System

- Defined in the root `pnpm-workspace.yaml`, the `catalog` section pins dependency versions across the entire monorepo [pnpm-workspace.yaml:7-69]().
- Dependencies such as `typescript`, `zod`, `openai`, and various AI SDK providers are listed with fixed versions [pnpm-workspace.yaml:8-67]().
- Package manifests (`package.json`) use `"catalog:"` as a version specifier to reference these centrally pinned versions [package.json:32-60]().

### Title: Catalog Version Pinning Mapping to Package Manifests
```mermaid
graph TD
    CatalogDef["pnpm-workspace.yaml"]
    ZodSpec["zod: 4.4.3"]
    TypescriptSpec["typescript: ^5"]
    OpenAiSpec["openai: ^6.48.0"]

    RootPkg["package.json"]
    ProtocolPkg["packages/protocol/package.json"]
    EvalPkg["packages/evals/package.json"]

    CatalogDef --> ZodSpec
    CatalogDef --> TypescriptSpec
    CatalogDef --> OpenAiSpec

    RootPkg -.->|"consumes"| TypescriptSpec
    ProtocolPkg -.->|"consumes"| ZodSpec
    EvalPkg -.->|"consumes"| OpenAiSpec
```
Sources: [pnpm-workspace.yaml:7-69](), [package.json:32-60](), [packages/evals/package.json:22-57]()

---

## Turbo Caching and Inputs/Outputs

Turbo implements an efficient caching layer keyed by explicit task inputs and outputs:

- **Global Dependencies:** Core configuration files such as `package.json`, workspace files, and `turbo.json` act as global inputs for all tasks [turbo.json:3-12]().
- **Task Inputs:** Each task explicitly declares inputs, including source files and configs, while excluding output directories using negative patterns like `"!dist/**"` or `"!stagehand.v4.json"` [turbo.json:16-36]().
- **Task Outputs:** Outputs are explicitly declared, typically directories like `dist/**` or generated artifacts like `stagehand.v4.json` [turbo.json:17-37]().
- **Environmental Variables:** Turbo observes environment flags such as `CI` to differentiate build execution behaviors [turbo.json:13]().

Sources: [turbo.json:3-190]()

---

## Summary Table: Build Entities

| Component | Key Code Entities / Files | Description |
| :--- | :--- | :--- |
| **Protocol Schema** | `@browserbasehq/stagehand-protocol`, `stagehand.v4.json` | Core JSON-RPC protocol schema driving cross-language SDK generation [turbo.json:15-18]() |
| **Extension Runtime** | `@browserbasehq/stagehand-extension`, `dist/**`, `artifacts/stagehand-extension.zip` | Packaged browser extension runtime bundle [turbo.json:19-28]() |
| **TypeScript SDK** | `@browserbasehq/stagehand`, `packages/sdk-ts` | Main TypeScript SDK package, depending on extension build [turbo.json:29-33]() |
| **Python SDK Generation** | `packages/sdk-python`, `scripts/generate.py` | Python SDK code generator pipeline triggered by protocol updates [package.json:28-30]() |
| **Go SDK Generation** | `packages/sdk-go`, `models.gen.go` | Go SDK code generator requiring protocol and extension outputs [turbo.json:112-123]() |
| **Integrations & Evals** | `@browserbasehq/stagehand-integrations`, `@browserbasehq/stagehand-evals` | Integration packages and evaluation suite relying on SDK builds [turbo.json:42-101]() |
| **Task Runner Config** | `turbo.json` | Central pipeline task and dependency definitions [turbo.json:1-12]() |
| **Catalog for Versions** | `pnpm-workspace.yaml` | Centralized dependency version catalog for uniform workspace versions [pnpm-workspace.yaml:7-69]() |

Sources: [turbo.json:1-190](), [pnpm-workspace.yaml:1-69](), [package.json:16-31]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cubic/docs-style-guide.md](.cubic/docs-style-guide.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [cubic.yaml](cubic.yaml)
- [packages/docs/v4/configuration/browser.mdx](packages/docs/v4/configuration/browser.mdx)
- [packages/extension/prompt.ts](packages/extension/prompt.ts)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/browser_factories.go](packages/sdk-go/browser_factories.go)
- [packages/sdk-go/browser_test.go](packages/sdk-go/browser_test.go)
- [packages/sdk-go/browserbase_client.go](packages/sdk-go/browserbase_client.go)
- [packages/sdk-go/browserbase_client_options_test.go](packages/sdk-go/browserbase_client_options_test.go)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/browser-runtime/rpcClientExtensionSmoke.test.ts](packages/sdk-ts/tests/browser-runtime/rpcClientExtensionSmoke.test.ts)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)
- [rules/ast-grep/sdk-client-schema-parity.test.ts](rules/ast-grep/sdk-client-schema-parity.test.ts)

</details>



Stagehand employs a comprehensive and multi-layered testing infrastructure to ensure consistency, correctness, and parity across its multi-language SDKs, protocol, and runtime components. This infrastructure supports unit and browser-based testing with Vitest, AST-driven parity rules using ast-grep, custom static analysis via oxlint, as well as package contract and protocol schema validation. End-to-end browser-runtime smoke tests and CI-oriented coverage reporting are also integral parts of the system.

## Purpose and Scope

The testing infrastructure is designed to maintain strict parity and correctness across the TypeScript, Python, and Go SDK implementations (`sdk-ts`, `sdk-python`, `sdk-go`), verify the protocol schemas defined in `stagehand.v4.json`, and validate the browser extension runtime. This involves:

- Unit tests for core logic and protocol handling.
- Parity enforcement across language SDKs using AST queries and cross-language schema checks `[rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()`.
- Static analysis for protocol schema conformance.
- Browser-runtime integration and smoke testing, including Browserbase-backed smoke flows `[packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts:12-42]()`.
- Contract tests for the published package artifacts.
- Coverage reporting compatible with CI/CD workflows using CTRF.

Sources: `[rules/ast-grep/sdk-parity.test.ts:103-174]()`, `[rules/ast-grep/sdk-field-pipeline.test.ts:56-156]()`, `[rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]`, `[packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts:12-42]()`

---

## Test Framework and Vitest Organization

Stagehand's testing uses **Vitest** as the primary test runner across all packages with special configurations for browser and Node environments. Integration tests are orchestrated via dedicated runner scripts such as `scripts/test-integration.ts` `[scripts/test-integration.ts:1-24]()`.

### Test Suite Categories

1. **Unit & Integration Tests**  
   Cover core SDK logic, protocol method parsers, and facade runtime correctness. Integration tests are grouped into semantic suites (e.g., local browser lifecycle, context network, locators) via `integrationTestGroups` `[scripts/test-integration.ts:28-67]()`.

2. **Browser Runtime Tests**  
   Verify interactions with real Chromium instances for extension handshake, API compatibility, and Browserbase remote sessions `[packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts:39-81]()`.

3. **Protocol Schema and Type Tests**  
   Use JSON schemas and Zod/Pydantic validations for runtime and compile-time checks across languages.

4. **AST-Grep Parity Rules**  
   Enforce exact API parity in the SDKs using AST queries covering method implementations, data structures, and client schema synchronization `[rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()`.

5. **Oxlint Static Analysis Rules**  
   Custom linting rules to restrict protocol schema definitions and prevent regressions in shared JSON schemas.

### Test Orchestration Overview

```mermaid
graph TB
    subgraph "Test Suites (Natural Language Space)"
        SDKParity["SDK Parity & Pipeline\nrules/ast-grep/sdk-parity.test.ts"]
        ClientSchemaParity["SDK Client Schema Parity\nrules/ast-grep/sdk-client-schema-parity.test.ts"]
        TypeTests["Protocol Type Tests\nschema-registry.test-d.ts"]
        CommandTests["Protocol Command Schema Tests\npage-command-schemas.test.ts"]
        RuntimeTests["Browser Runtime Tests\nstagehandBrowserbaseSmoke.test.ts"]
        IntegrationRunner["Integration Test Runner\nscripts/test-integration.ts"]
    end
    
    subgraph "Execution Engine (Code Entity Space)"
        Vitest["Vitest Runner\nvitest.config.ts"]
        AstGrep["ast-grep NAPI\nregisterDynamicLanguage"]
        Oxlint["oxlint Engine\noxlint.config.ts"]
    end
    
    subgraph "Core Entities"
        Registry["Schema Registry\nschema-registry.ts"]
        Schemas["Protocol JSON Schemas\nschemas.ts"]
        ProtocolJson["Protocol Spec\nstagehand.v4.json"]
        ClientSchemas["Client Schemas\npackages/sdk-ts/src/clientSchemas.js"]
        IntegrationGroups["Integration Groups\nintegrationTestGroups"]
    end
    
    SDKParity --> Vitest
    ClientSchemaParity --> Vitest
    TypeTests --> Vitest
    CommandTests --> Vitest
    RuntimeTests --> Vitest
    IntegrationRunner --> Vitest
    
    Vitest --> AstGrep
    AstGrep --> ProtocolJson
    SDKParity --> Registry
    ClientSchemaParity --> ClientSchemas
    TypeTests --> Registry
    CommandTests --> Schemas
    RuntimeTests --> ClientSchemas
    IntegrationRunner --> IntegrationGroups
```

Sources:  
`[rules/ast-grep/sdk-parity.test.ts:4-7]()`,  
`[rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()`,  
`[scripts/test-integration.ts:28-67]()`,  
`[packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts:39-81]()`

---

## AST-Grep Parity Rules (`rules/ast-grep/`)

Cross-language SDK parity is enforced automatically by AST queries using `@ast-grep/napi`.

### Key Parity Rule Suites

- **Protocol Operation Synchronization** `[rules/ast-grep/sdk-parity.test.ts]`: Validates that every protocol method registered in `schema-registry.ts` and specified in `stagehand.v4.json` has matching implementations and references in TypeScript, Python, and Go SDKs `[rules/ast-grep/sdk-parity.test.ts:103-174]()`.

- **SDK Client Schema Parity** `[rules/ast-grep/sdk-client-schema-parity.test.ts]`: Asserts that comparable SDK-only configuration and model objects (such as `LocalBrowserLaunchOptions`, `BrowserbaseConnectOptions`, and request options) maintain identical field definitions across TypeScript, Python, and Go `[rules/ast-grep/sdk-client-schema-parity.test.ts:100-123]()`.

- **Field Pipeline Integrity** `[rules/ast-grep/sdk-field-pipeline.test.ts]`: Ensures every declared request field in the protocol is either explicitly constructed or forwarded in SDK calls, and every result field is consumed or returned wholesale `[rules/ast-grep/sdk-field-pipeline.test.ts:56-156]()`.

### Workflow Diagram: SDK Parity Enforcement

```mermaid
graph LR
    ProtocolSpec["stagehand.v4.json"]
    SchemaRegistry["schema-registry.ts"]
    ClientSchemas["clientSchemas.js"]
    AstGrepSDK["ast-grep SDK Parity Tests\nrules/ast-grep/sdk-parity.test.ts"]
    ClientSchemaParityTest["Client Schema Parity\nrules/ast-grep/sdk-client-schema-parity.test.ts"]
    TSClient["TypeScript SDK\npackages/sdk-ts/src/"]
    PyClient["Python SDK\npackages/sdk-python/src/stagehand/"]
    GoClient["Go SDK\npackages/sdk-go/"]

    ProtocolSpec --> SchemaRegistry
    SchemaRegistry --> AstGrepSDK
    ClientSchemas --> ClientSchemaParityTest
    AstGrepSDK --> TSClient
    AstGrepSDK --> PyClient
    AstGrepSDK --> GoClient
    ClientSchemaParityTest --> PyClient
    ClientSchemaParityTest --> GoClient
```

Sources: `[rules/ast-grep/sdk-parity.test.ts:1-174]()`, `[rules/ast-grep/sdk-client-schema-parity.test.ts:30-123]()`, `[rules/ast-grep/sdk-field-pipeline.test.ts:56-156]()`

---

## Protocol Schema and Package Contract Testing

### Protocol Schema Validation

- **Schema Registry Type Tests (`schema-registry.test-d.ts`)** leverage Vitest's `expectTypeOf` to assert compile-time TypeScript consistency of protocol methods, notifications, and payload types `[packages/protocol/tests/protocol/schema-registry.test-d.ts:1-39]()`.

- **Page Command Schemas (`page-command-schemas.test.ts`)** validate runtime parsing and correctness of per-command Zod schemas covering navigation, locator options, keyboard inputs, and script evaluations `[packages/protocol/tests/protocol/page-command-schemas.test.ts:1-233]()`.

### Package Contract Tests

The TypeScript SDK package contract tests validate that published package artifacts correctly include all required assets, and public API surfaces remain consistent:

- These tests create tarballs of the `sdk-ts` package and simulate installation within a temporary workspace.
- They verify the presence of all extension assets (e.g., `stagehand-extension.zip`), and assert the presence and types of exported interfaces to guarantee API stability `[packages/sdk-ts/tests/packageContract.test.ts:1-152]()`.

Sources:  
`[packages/protocol/tests/protocol/schema-registry.test-d.ts:1-39]()`,  
`[packages/protocol/tests/protocol/page-command-schemas.test.ts:1-233]()`,  
`[packages/sdk-ts/tests/packageContract.test.ts:1-152]()`

---

## Browser-Runtime Smoke and Compatibility Tests

Stagehand includes tests that run against real Chromium instances and Browserbase remote sessions to ensure that full integrations function as expected end-to-end.

### Key Test Suites

- **Browserbase Smoke Tests (`stagehandBrowserbaseSmoke.test.ts`)**  
  Drives cloud sessions through `browserbase.launch()` and `Stagehand.create()`, validating page navigation, WebMCP tool discovery/invocation (`calculateSum`), file uploads, and session re-attachment semantics `[packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts:12-140]()`.

- **Launch and Connect Smoke Tests (`stagehandLaunchConnectSmoke.test.ts`)**  
  Test the full lifecycle of connection to a local or remote browser, including LLM-driven calls to `act()`, `extract()`, and `observe()` operations `[packages/sdk-ts/tests/browser-runtime/stagehandLaunchConnectSmoke.test.ts:33-189]()`.

- **Cross-Version Compatibility Tests (`crossVersionCompat.test.ts`)**  
  Verify that current SDK versions can connect to older published extension versions with graceful failure handling on version mismatches `[packages/sdk-ts/tests/browser-runtime/crossVersionCompat.test.ts:59-130]()`.

- **Facade DOM Behavior Tests (`facade-dom.test.ts`)**  
  Compare the facade runtime against native Playwright behaviors for DOM interactions, label matching, and shadow DOM traversal `[packages/integrations/core/integration/facade-dom.test.ts:21-169]()`.

### Browser Runtime Testing Flow

```mermaid
graph TD
    subgraph "Browser Runtime Tests (Natural Language)"
        BrowserbaseSmoke["Browserbase Smoke Test\nstagehandBrowserbaseSmoke.test.ts"]
        SmokeTest["Launch/Connect Smoke Test\nstagehandLaunchConnectSmoke.test.ts"]
        CompatTest["Cross-Version Compatibility\ncrossVersionCompat.test.ts"]
        FacadeTest["Facade DOM Runtime Test\nfacade-dom.test.ts"]
    end
    
    subgraph "Execution & Client Modules (Code Entities)"
        StagehandCreate["Stagehand.create()\npackages/sdk-ts/src/stagehand.ts"]
        BrowserbaseLaunch["browserbase.launch()\npackages/sdk-ts/src/browserbase.ts"]
        CDPClientConnect["CDPClient.connect()\npackages/sdk-ts/src/cdp.ts"]
        FacadeRuntimeModule["createPlaywrightCompatRuntime()\npackages/integrations/core/src/facade/runtime.ts"]
    end
    
    subgraph "Test Targets"
        CloudChromium["Browserbase Cloud Session"]
        LocalChromium["Local Chromium Instance"]
    end

    BrowserbaseSmoke --> BrowserbaseLaunch
    BrowserbaseLaunch --> CloudChromium
    SmokeTest --> StagehandCreate
    StagehandCreate --> LocalChromium
    CompatTest --> CDPClientConnect
    FacadeTest --> FacadeRuntimeModule
```

Sources:  
`[packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts:12-140]()`,  
`[packages/sdk-ts/tests/browser-runtime/stagehandLaunchConnectSmoke.test.ts:33-189]()`,  
`[packages/sdk-ts/tests/browser-runtime/crossVersionCompat.test.ts:59-130]()`,  
`[packages/integrations/core/integration/facade-dom.test.ts:21-169]()`

---

## Static Analysis and Oxlint Custom Rules (`rules/oxlint/`)

Beyond tests, Stagehand enforces additional static analysis rules via custom `oxlint` plugins.

### Key Custom Rule: No Loose JSON Schema in Protocol Operations

- **Rule Location:** `rules/oxlint/no-loose-json-schema-in-protocol-operations.ts`
- **Purpose:** To enforce that protocol operation fields (`params`, `result`) do not contain inline or "loose" object schemas. Instead, all schemas must reference named definitions imported from the canonical `schemas.ts` module.
- **Rationale:** This prevents code generation failures and inconsistencies in Python and Go SDKs and maintains strict schema modularity.

Sources: `[rules/oxlint/no-loose-json-schema-in-protocol-operations.ts:1-74]()`

---

## CI/CD Pipeline and CTRF Coverage Reporting

Stagehand's tests integrate with GitHub Actions workflows for consistent CI execution and standardized reporting.

### Highlights

- **Multi-package Quality Gates:** Turbo orchestrated builds verify tests and type checks across the monorepo workspace.
- **Integration Test Matrix:** Test suites like `scripts/test-integration.ts` support automated test discovery and group execution in CI runners.
- **Coverage Recording:** Test runs generate coverage reports using V8's coverage machinery and transform them into CTRF (Common Test Report Format) for unified visualization in external dashboards.

Sources: `[scripts/test-integration.ts:1-166]()`, `[packages/integrations/core/vitest.browser.config.ts:1-9]()`

---

# Summary

This layered testing infrastructure enforces correctness and consistency at all levels of the Stagehand system, from the JSON-RPC protocol interface, through language-specific SDK implementations, up to runtime browser validation and CI/CD traceability. Strict cross-language parity enforcement via AST queries, client schema checks, and custom lint rules guards against drift in this multi-language SDK ecosystem.

# References

- Integration Test Runner: `scripts/test-integration.ts`
- Client Schema Parity Tests: `rules/ast-grep/sdk-client-schema-parity.test.ts`
- Browserbase Smoke Tests: `packages/sdk-ts/tests/browser-runtime/stagehandBrowserbaseSmoke.test.ts`
- AST-Grep SDK Parity Tests: `rules/ast-grep/sdk-parity.test.ts`  
- AST-Grep SDK Field Pipeline Tests: `rules/ast-grep/sdk-field-pipeline.test.ts`  
- Protocol Schema Tests: `packages/protocol/tests/protocol/schema-registry.test-d.ts`  
- Package Contract Tests: `packages/sdk-ts/tests/packageContract.test.ts`  
- Cross-Version Compatibility: `packages/sdk-ts/tests/browser-runtime/crossVersionCompat.test.ts`  
- Facade DOM Integration: `packages/integrations/core/integration/facade-dom.test.ts`  
- Oxlint Custom Rules: `rules/oxlint/no-loose-json-schema-in-protocol-operations.ts`  
- CI Coverage Reporting: `packages/integrations/core/vitest.browser.config.ts`

---

# Page: Release Process and Changesets

# Release Process and Changesets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [justfile](justfile)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/sdk-python/scripts/generate.py](packages/sdk-python/scripts/generate.py)
- [packages/sdk-python/scripts/smoke.py](packages/sdk-python/scripts/smoke.py)
- [packages/sdk-python/src/stagehand/_validation.py](packages/sdk-python/src/stagehand/_validation.py)
- [packages/sdk-python/tests/test_generate.py](packages/sdk-python/tests/test_generate.py)
- [packages/sdk-python/tests/test_page.py](packages/sdk-python/tests/test_page.py)
- [scripts/release/README.md](scripts/release/README.md)
- [scripts/release/cli-alpha.test.ts](scripts/release/cli-alpha.test.ts)
- [scripts/release/cli-alpha.ts](scripts/release/cli-alpha.ts)
- [scripts/release/consolidate-changelogs.test.ts](scripts/release/consolidate-changelogs.test.ts)
- [scripts/release/consolidate-changelogs.ts](scripts/release/consolidate-changelogs.ts)
- [scripts/release/push-cli-release-tag.test.ts](scripts/release/push-cli-release-tag.test.ts)
- [scripts/release/push-cli-release-tag.ts](scripts/release/push-cli-release-tag.ts)
- [scripts/release/scoped-release.test.ts](scripts/release/scoped-release.test.ts)
- [scripts/release/scoped-release.ts](scripts/release/scoped-release.ts)

</details>



## Purpose and Scope

This document specifies the release automation workflow and version management strategy for the Stagehand monorepo. It details the integration of [Changesets](https://github.com/changesets/changesets) for TypeScript/Node.js packages, synchronization mechanisms for Python (uv/PEP 440 alpha and stable wheels) and Go SDKs, changelog consolidation via `scripts/release/consolidate-changelogs.ts`, scoped release toolings (`scripts/release/scoped-release.ts`), and the GitHub Actions release pipeline.

---

## Changesets and Multi-Language Coordination

Stagehand employs Changesets to manage semantic versioning and release notes across packages in the monorepo. Given the release scope covers multiple languages (TypeScript, Python, Go) alongside the independent `browse` CLI package, changeset management ensures cross-language version consistency, isolated release groups, and reliable publication without mixed release notes.

### Release Groups and Scoping

To handle separate release cadences between the core SDKs and the `browse` CLI, the release infrastructure divides changesets into distinct release groups:
- **CLI Release Group (`release/browse`)**: Contains changesets affecting `browse`. Publishing is gated until required workspace SDK dependencies are verified on the npm registry [scripts/release/scoped-release.ts:53-90]().
- **SDK Release Group (`changeset-release/main`)**: Contains all other changesets for TypeScript, Python, Go, and extension packages.
- **Scoped Release Wrappers**: Changesets 2.x `publish` does not natively honor configuration `ignore` rules [scripts/release/scoped-release.ts:119-122](). The release tooling in `scripts/release/scoped-release.ts` temporarily marks packages outside the active scope as `private: true` during publishing and restores exact manifests afterward [scripts/release/scoped-release.ts:123-144]().

### Changesets Configuration

The `.changeset/config.json` configures the release and changelog generation behavior:
- **Base branch**: `main` is the primary development branch for releases [non-code/config reference or .changeset/config.json:6-6]().
- **Changelog plugin**: Uses `@changesets/changelog-github` targeted at `browserbase/stagehand` [`.changeset/config.json:9-14`]().
- **Package ignoring**: Internal evaluation packages like `@browserbasehq/stagehand-evals` are excluded from versioning and publishing [`.changeset/config.json:5-5`]().
- **Snapshot prereleases**: Snapshot releases use `alpha-{commit}` templates to generate commit-addressed alpha versions [`.changeset/config.json:19-22`]().

Sources: [`.changeset/config.json:1-23`](), [scripts/release/scoped-release.ts:1-144]()

---

## Release Workflow and CI/CD Automation

The core release automation runs in GitHub Actions workflows defined in `.github/workflows/release.yml`. This workflow handles release promotion, versioning, changelog consolidation, and publishing for TypeScript, Python, and Go SDK packages, as well as the CLI package.

Key behaviors:
- Triggers on pushes to `main` or manual dispatch [`.github/workflows/release.yml:3-8`]().
- Defines isolated jobs for releasing the TypeScript SDK, the CLI (`browse`), Python packages, Go SDK tags, and alpha publishes [`.github/workflows/release.yml:19-193`]().
- Changesets determine required version bumps, rejecting mixed files to preserve independent release streams.
- The CLI publishing path waits up to 15 minutes for workspace SDK dependencies to propagate on npm before executing `browse` publication [scripts/release/scoped-release.ts:53-90]().

### High-Level CI/CD Workflow Diagram

Title: "Stagehand Release Workflow Architecture"

```mermaid
graph TD
    Push["PushToMain"] --> CheckChangeset{"ChangesetsPresent"}

    subgraph "SDKReleasePath"
        CheckChangeset -- "SDKChangesets" --> ReleaseTS["release-typescript"]
        ReleaseTS --> InstallBuild["InstallDependenciesAndBuild"]
        InstallBuild --> ChangesetAction["changesets/action@v1"]
        ChangesetAction --> Consolidate["ConsolidateChangelogs"]
        ChangesetAction --> TriggerPython["TriggerPythonPublish"]
        ChangesetAction --> TriggerGo["CheckAndTriggerGoPublish"]
        TriggerPython --> PublishPython["publish-python"]
        TriggerGo --> PublishGo["publish-go"]
    end

    subgraph "CLIReleasePath"
        CheckChangeset -- "CLIChangesets" --> ReleaseCLI["release-cli"]
        ReleaseCLI --> CheckCLIStatus["CheckCLIChangesetsStatus"]
        CheckCLIStatus -- "HasChangesets" --> PreparePR["PrepareCLIReleasePR"]
        CheckCLIStatus -- "ShouldPublish" --> WaitDeps["assertPublishedCliDependencies"]
        WaitDeps --> SmokeTestCLI["BuildAndSmokeTestBrowse"]
        SmokeTestCLI --> PublishCLI["PublishBrowseToNpm"]
        PublishCLI --> PushCliTag["pushCliReleaseTag"]
    end

    subgraph "AlphaPath"
        ChangesetAction --> PublishTSAlpha["publish-typescript-alpha"]
        Push --> PrepareAlpha["prepareCliAlpha"]
        PrepareAlpha --> PublishBrowseAlpha["PublishBrowseAlphaNpm"]
    end
```

Sources: [`.github/workflows/release.yml:1-193`](), [scripts/release/scoped-release.ts:53-90]()

---

## Changelog Consolidation

Stagehand maintains individual `CHANGELOG.md` files per package during release planning but consolidates them into a single root `CHANGELOG.md` for a unified release notes history.

### Implementation Details

- **Script Runner**: `scripts/release/consolidate-changelogs.ts` manages the discovery, parsing, and merging of individual package changelogs [scripts/release/consolidate-changelogs.ts:7-32]().
- **Formatting**: `formatPackageChangelog(contents, label)` locates version headings (`## X.Y.Z`) and prefixes them with the respective package label (e.g., `## TypeScript SDK 4.1.0`) [scripts/release/consolidate-changelogs.ts:53-64]().
- **Consolidation**: `consolidateChangelog(rootChangelog, sections)` inserts new generated sections directly ahead of historical entries in the root changelog while rejecting partial or duplicate merges [scripts/release/consolidate-changelogs.ts:70-97]().
- **Cleanup**: `cleanupGeneratedChangelogs()` removes individual package changelogs post-consolidation unless `CHANGESETS_ACTION_PRESERVE_CHANGELOGS` is set to `true` [scripts/release/consolidate-changelogs.ts:99-114]().

Sources: [scripts/release/consolidate-changelogs.ts:1-175](), [scripts/release/consolidate-changelogs.test.ts:1-193]()

---

## Language-Specific Release Mechanisms & Tooling

Publishing each SDK utilizes specialized helper scripts to satisfy ecosystem constraints:

### TypeScript SDK & Browse Alphas
- **TypeScript**: Governed by standard Changesets workflow (`changesets/action@v1`) publishing to `@browserbasehq/stagehand`.
- **Browse Alphas**: Every push to `main` modifying `packages/cli/` without a version bump invokes `prepareCliAlpha()` in `scripts/release/cli-alpha.ts`. This publishes a commit-addressed alpha version (`<current-version>-alpha-<full-commit-sha>`) under the `alpha` npm dist-tag.

### Python SDK & PEP 440 Alphas
- **Stable Releases**: Managed via `.github/workflows/publish-python.yml`, building wheels and source distributions using `uv` with trusted publishing.
- **Alpha Versioning**: `scripts/release/python-alpha-version.ts` maps Changesets snapshot versions (`4.0.3-alpha-<sha>`) onto PEP 440 developmental releases (`4.0.3a0.dev<N>`), where `<N>` represents the total Git commit count [scripts/release/python-alpha-version.ts:11-51](). PyPI rejects local specifiers (`+<sha>`), making `a0.dev<N>` necessary for valid pre-releases.

### Go SDK
- Go relies on Git tags for module resolution and semantic versioning.
- Inspection of pending changesets and existing version tags determines if a new tag (`packages/sdk-go/vX.Y.Z`) must be pushed.

### Tag Recovery & Push Logic
- `scripts/release/push-cli-release-tag.ts` implements robust tag recovery if npm accepted a CLI release but the GitHub Action publisher failed to push the tag [scripts/release/push-cli-release-tag.ts:7-48](). It verifies npm registry status and ensures tagging occurs strictly on the version-bump commit [scripts/release/push-cli-release-tag.ts:26-34]().

Sources: [scripts/release/python-alpha-version.ts:1-92](), [scripts/release/push-cli-release-tag.ts:1-52]()

---

## Release Entity and Code Mapping

The following diagram maps the conceptual release tiers to their precise implementation files and functions within the repository.

Title: "Release Process Code Entity Mapping"

```mermaid
graph LR
    subgraph "ChangesetData"
        ConfigJson[".changeset/config.json"]
        ChangesetFiles[".changeset/*.md"]
    end

    subgraph "ReleaseScriptModules"
        ConsolidateScript["scripts/release/consolidate-changelogs.ts"]
        PythonAlphaScript["scripts/release/python-alpha-version.ts"]
        CliAlphaScript["scripts/release/cli-alpha.ts"]
        ScopedReleaseScript["scripts/release/scoped-release.ts"]
        PushTagScript["scripts/release/push-cli-release-tag.ts"]
    end

    subgraph "WorkspaceManifests"
        TsPkg["packages/sdk-ts/package.json"]
        PyProject["packages/sdk-python/pyproject.toml"]
        CliPkg["packages/cli/package.json"]
    end

    subgraph "WorkflowExecution"
        ReleaseTS["release-typescript"]
        ReleaseCLI["release-cli"]
        PublishPython["publish-python"]
    end

    ChangesetFiles --> ConfigJson
    ChangesetFiles --> ReleaseTS
    ChangesetFiles --> ReleaseCLI

    ReleaseTS -- "invokes" --> ConsolidateScript
    ConsolidateScript -- "reads/writes" --> RootChangelog["CHANGELOG.md"]

    ReleaseCLI -- "invokes" --> ScopedReleaseScript
    ScopedReleaseScript -- "asserts deps" --> CliPkg
    ReleaseCLI -- "invokes" --> PushTagScript
    PushTagScript -- "tags release" --> GitTagCLI["Tag: browse@vX.Y.Z"]

    PublishPython -- "invokes" --> PythonAlphaScript
    PythonAlphaScript -- "updates" --> PyProject

    CliAlphaScript -- "prepares alpha" --> CliPkg
```

Sources: [scripts/release/consolidate-changelogs.ts:1-175](), [scripts/release/python-alpha-version.ts:1-92](), [scripts/release/scoped-release.ts:1-144](), [scripts/release/push-cli-release-tag.ts:1-52](), [`.github/workflows/release.yml:1-193]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/dark_discord.svg](media/dark_discord.svg)
- [media/dark_license.svg](media/dark_license.svg)
- [media/dark_logo.png](media/dark_logo.png)
- [media/light_discord.svg](media/light_discord.svg)
- [media/light_license.svg](media/light_license.svg)
- [media/light_logo.png](media/light_logo.png)
- [packages/docs/README.md](packages/docs/README.md)
- [packages/docs/docs.json](packages/docs/docs.json)
- [packages/docs/favicon.svg](packages/docs/favicon.svg)
- [packages/docs/images/favicon.svg](packages/docs/images/favicon.svg)
- [packages/docs/images/logo_dark.svg](packages/docs/images/logo_dark.svg)
- [packages/docs/images/logo_light.svg](packages/docs/images/logo_light.svg)
- [packages/docs/images/typescript_yellow.svg](packages/docs/images/typescript_yellow.svg)
- [packages/docs/language-selector.js](packages/docs/language-selector.js)
- [packages/docs/logo/dark.svg](packages/docs/logo/dark.svg)
- [packages/docs/logo/dark_logo.png](packages/docs/logo/dark_logo.png)
- [packages/docs/logo/light.svg](packages/docs/logo/light.svg)
- [packages/docs/logo/light_logo.png](packages/docs/logo/light_logo.png)
- [packages/docs/package.json](packages/docs/package.json)
- [packages/docs/scripts/sync-sdk-docs.js](packages/docs/scripts/sync-sdk-docs.js)
- [packages/docs/snippets/v3-banner.mdx](packages/docs/snippets/v3-banner.mdx)
- [packages/docs/tests/v3-openapi.test.ts](packages/docs/tests/v3-openapi.test.ts)
- [packages/docs/v3/openapi.json](packages/docs/v3/openapi.json)
- [packages/docs/v4/add-ons/fetch.mdx](packages/docs/v4/add-ons/fetch.mdx)
- [packages/docs/v4/add-ons/search.mdx](packages/docs/v4/add-ons/search.mdx)
- [packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx](packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx)
- [packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx](packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx)
- [packages/docs/v4/integrations/agent-frameworks/overview.mdx](packages/docs/v4/integrations/agent-frameworks/overview.mdx)
- [packages/docs/v4/integrations/applications/stripe.mdx](packages/docs/v4/integrations/applications/stripe.mdx)
- [packages/docs/v4/integrations/overview.mdx](packages/docs/v4/integrations/overview.mdx)

</details>



The `packages/docs` directory hosts the Stagehand documentation site, built using Mintlify. This page details the structure, versioning, dynamic content features, and key scripts that manage the documentation.

Sources:  
- [packages/docs/package.json:1-17]()

## Mintlify Configuration and Navigation

The documentation site's structure and appearance are primarily controlled by the configuration file `packages/docs/docs.json` [packages/docs/docs.json:1-198](). This JSON file defines the site's global properties including the name ("Stagehand"), theme ("maple"), color scheme, favicon, SEO settings, and, importantly, the structured navigation.

The `navigation` property in `docs.json` supports multiple versions of the documentation, such as `v4` and `v3`. This versioning allows users to browse content relevant to the specific Stagehand API or SDK version.

### Versioned Navigation

- **v4 Navigation**:  
  The v4 navigation is organized into logical groups (e.g., "First steps", "The basics", "Configuration", "Integrations", "Best practices"). Each group lists markdown pages covering detailed topics like introductions, API references, best practices, and integration guides. The pages appear as relative paths such as `v4/first-steps/introduction`.  
  This grouping supports a user-friendly sidebar for exploring the modern Stagehand API documentation.  

- **v3 Navigation**:  
  The v3 documentation uses a dropdown-based layout for multi-language SDK coverage. There is a dropdown per language (TypeScript, Python, Java, Go, Ruby). Each dropdown contains groups like "First Steps", "The Basics", "Configuration", and "API Reference". This structure reflects the older SDK design and multi-language parity approach.  

- **OpenAPI Specification**:  
  The `api` property references the `v3/openapi.json` OpenAPI spec file, which is used to automatically generate the API reference documentation pages for v3 across different languages.

### Diagram: `docs.json` Structure and Navigation

```mermaid
graph TD
    A["packages/docs/docs.json"] --> B["Site Metadata & Appearance"]
    B --> C["name: Stagehand"]
    B --> D["theme: maple"]
    B --> E["colors: primary, light, dark"]
    B --> F["favicon: /images/favicon.svg"]
    B --> G["seo: indexing, metatags"]
    B --> H["API Reference Spec"]
    H --> I["Spec Path: v3/openapi.json"]
    B --> J["navigation: versioned content"]

    J --> K["Version: v4"]
    K --> K1["Groups"]
    K1 --> K1a["First steps: v4/first-steps/introduction, quickstart, etc."]
    K1 --> K2a["The basics: act, extract, observe, webmcp"]
    K1 --> K3a["Configuration, Integrations, Best practices, etc."]

    J --> L["Version: v3"]
    L --> L1["Dropdown: TypeScript"]
    L1 --> L1a["Groups: First Steps, The Basics, Config, API Reference"]
    L --> L2["Dropdown: Python"]
    L --> L3["Dropdown: Java"]
    L --> L4["Dropdown: Go"]
    L --> L5["Dropdown: Ruby"]
```

Sources:  
- [packages/docs/docs.json:1-198]()

## Versioned Content and Snippets

The documentation site uses directory-based versioning under `packages/docs`:

- `v4/`: Contains the current Stagehand v4 doc pages using MDX files. Example: `v4/integrations/overview.mdx` details integration options available in v4.
- `v3/`: Contains legacy Stagehand v3 documentation structured by language and features.
- `v2/`: Older content similarly organized (not detailed here).

**Snippets** are reusable JSX content blocks in MDX. For example, `packages/docs/snippets/v3-banner.mdx` exports a mostly no-op banner component reused in many v3 pages to control banner display states without editing numerous files.

This modular approach facilitates consistent messaging and content reuse across versions.

Sources:  
- [packages/docs/snippets/v3-banner.mdx:1-10]()  
- [packages/docs/v4/integrations/overview.mdx:1-66]()

## Dynamic Language Selection (`language-selector.js`)

The script `packages/docs/language-selector.js` implements dynamic language selection specifically for the v3 documentation pages. Since v3 docs feature multiple SDK languages (TypeScript, Python, Java, Go, Ruby), it provides:

- Sidebar dropdown language switching.
- Synchronized display of code blocks according to the selected language.
- Visibility toggling for SDK reference sidebar links.
- Show/hide of the version switcher button based on the selected language.

This script uses a guard function `isV3Page()` to only execute on v3 pages, avoiding interference with v4 (which uses native `<Tabs>` components for language switching).

### Key Variables and Functions

- `DROPDOWN_LANGUAGES`: List of languages in the dropdown.
- `LANGUAGE_MAP`: Mapping from dropdown display names to code block language keys.
- `SDK_PATH_MAP`: Maps language names to sidebar SDK doc paths.
- `NAVIGATION_MAP`: Maps languages to introductory page URLs within v3.
- `currentSelectedLanguage`: State of active language selection.
- `resetState()`: Clears selection styles for non-v3 pages.
- `updateSDKReferenceVisibility()`: Shows/hides sidebar SDK reference links per language.
- `updateVersionSwitcherVisibility()`: Manages visibility of version switcher in header.
- Code block synchronization logic to highlight active snippets.

### Data Flow Diagram: Language Selection and UI Updates

```mermaid
graph TD
    A["User loads a page"] --> B{"isV3Page()?"}
    B -- yes --> C["Initialize language selector"]
    C --> D["Load currentSelectedLanguage from localStorage"]
    C --> E["Inject dropdown CSS dropdownStyle"]

    D --> F["updateSDKReferenceVisibility()"]
    F --> G["Filter sidebar items based on currentSelectedLanguage"]
    G -- "TypeScript" --> G1["Hide all v3 SDK references"]
    G -- Other languages --> G2["Show matching SDK reference"]

    D --> H["updateVersionSwitcherVisibility()"]
    H --> I["Find version switcher button"]
    I -- "TypeScript" --> I1["Show version switcher"]
    I -- Otherwise --> I2["Hide version switcher"]

    D --> J["syncCodeBlocks()"]
    J --> K["Find all CodeGroup elements"]
    K --> L["Set active CodeBlock matching currentSelectedLanguage"]

    L --> M["Set CSS class and attributes"]

    N["User selects a new language"] --> O["handleDropdownItemClick()"]
    O --> P["Update currentSelectedLanguage"]
    P --> Q["Save to localStorage"]
    P --> R["updateSDKReferenceVisibility()"]
    P --> S["updateVersionSwitcherVisibility()"]
    P --> T["syncCodeBlocks()"]
    P --> U["Update dropdown button text and checkmark indicator"]

    B -- no --> V["resetState()"]
```

Sources:  
- [packages/docs/language-selector.js:1-203]()

## SDK Documentation Synchronization (`sync-sdk-docs.js`)

The `packages/docs/scripts/sync-sdk-docs.js` script automates synchronizing SDK documentation content into the Mintlify site:

- It fetches or consolidates documentation source from multi-language SDK packages (`sdk-ts`, `sdk-python`, `sdk-go`).
- It integrates this content seamlessly into the versioned documentation directories (`v4`, `v3`).
- This ensures parity and reduces manual updating errors between SDK source and published docs.

This script is invoked via the `sync-sdk` script defined in `packages/docs/package.json` [packages/docs/package.json:1-17]().

Automatic invocation of this sync streamlines documentation maintenance.

Sources:  
- [packages/docs/package.json:1-17]()  
- [packages/docs/scripts/sync-sdk-docs.js:1-50]()

## OpenAPI Reference

The documentation integrates a comprehensive OpenAPI specification (`v3/openapi.json`) [packages/docs/v3/openapi.json:1-2466](). This API spec drives:

- The API reference pages in the v3 documentation.
- Validation of API operations, parameters, responses via tests in `packages/docs/tests/v3-openapi.test.ts`.

The OpenAPI file includes detailed multi-language code samples and full schemas for API endpoints such as `/v1/sessions/start`, `/v1/sessions/{id}/navigate`, `/v1/sessions/{id}/act`, etc.

### Validation Test Coverage

Unit tests ensure:

- The `docs.json` points to the correct OpenAPI spec location.
- All endpoints and operation summaries match expected values.
- All schema references are resolved locally without external fetch.
- Authentication schemes and API servers are consistent.

This provides confidence that the Stagehand API docs remain accurate and up-to-date.

Sources:  
- [packages/docs/docs.json:1-198]()  
- [packages/docs/tests/v3-openapi.test.ts:1-100]()

## Logos and Media Assets

The documentation site includes various media assets to enhance branding and UI:

- **Favicons and Site Logos**:  
  `packages/docs/images/favicon.svg` plus dark/light logo PNGs and SVGs in the `logo/` and `images/logo_*` directories.
- **Integration icons** for cards and sections, e.g.:  
  - `packages/docs/images/integrations/claude-code.svg`  
  - `packages/docs/images/integrations/codex.svg`  
  - `packages/docs/images/integrations/deep-agents.svg`  
  - `packages/docs/images/integrations/eve.svg`  
  - `packages/docs/images/integrations/pi.svg`  
  - `packages/docs/images/integrations/vercel-ai-sdk.svg`  
- **Additional badges** such as license and Discord icons under `media/`.

These graphic assets are referenced inline in MDX integration pages (like `v4/integrations/overview.mdx` cards) and in `docs.json` for global site theming.

Sources:  
- [packages/docs/docs.json:10]()  
- [packages/docs/images/favicon.svg]()  
- [packages/docs/images/integrations/claude-code.svg]()  
- [packages/docs/images/integrations/codex.svg]()  
- [packages/docs/images/integrations/deep-agents.svg]()  
- [packages/docs/images/integrations/eve.svg]()  
- [packages/docs/images/integrations/pi.svg]()  
- [packages/docs/images/integrations/vercel-ai-sdk.svg]()  
- [packages/docs/images/typescript_yellow.svg]()  
- [packages/docs/logo/dark.svg]()  
- [packages/docs/logo/dark_logo.png]()  
- [packages/docs/logo/light.svg]()  
- [packages/docs/logo/light_logo.png]()  
- [packages/docs/v4/integrations/overview.mdx:15-43]()  
- [media/dark_discord.svg:1-24]()  
- [media/dark_license.svg:1-18]()  
- [media/dark_logo.png:1-24]()  
- [media/light_discord.svg:1-25]()  
- [media/light_license.svg:1-18]()  
- [media/light_logo.png:1-24]()

## Docs Style Guide

Stagehand documentation uses MDX to combine Markdown content with React components, enhancing the presentation:

- **Informational components** like `<Info>` provide highlighted notes or tips.
- **Grid layout** components `<CardGroup>` and cards `<Card>` are used to render sections such as integrations with logos and links.
- **Collapsible sections** using `<AccordionGroup>` and `<Accordion>` for detailed guides.
- **Warnings** with `<Warning>` emphasize important caveats or breaking changes.
- **Step-based instructions** use `<Steps>` and `<Step>` for sequential workflows.
- **Code block grouping** with `<CodeGroup>` allows showing language-specific code samples with tabs.

These components enable flexible, interactive, and well-structured documentation pages such as integration overviews and migration guides.

Sources:  
- [packages/docs/v4/integrations/overview.mdx:9-66]()  
- [packages/docs/v4/integrations/eve.mdx:21-62]()  
- [packages/docs/v4/integrations/eve.mdx:83-86]()  
- [packages/docs/v4/migrations/browser-use.mdx:37-81]()

---

# Bridging the Natural Language System Names with Code Entities

To understand how the documentation site components connect, the below diagrams map system concepts to code entities.

## Diagram: Documentation Navigation System to Configuration Code Entities

```mermaid
graph TD
    NaturalLanguageDocsNavigation[""NaturalLanguage:DocsNavigation""] --> CodeEntityDocsJson[""CodeEntity:docs.json""]
    CodeEntityDocsJson --> PropertyNavigation[""Property:navigation""]
    PropertyNavigation --> ArrayVersions[""Array:versions""]
    ArrayVersions --> ObjectVersionV4[""Object:versionv4""]
    ObjectVersionV4 --> GroupingsFirstStepsBasics[""GroupingsFirststeps,Basics,etc.""]
    ArrayVersions --> ObjectVersionV3[""Object:versionv3""]
    ObjectVersionV3 --> DropdownsLanguagesTSPythonGoEtc[""Dropdownslanguages:TS,Python,Go,etc.""]
    CodeEntityDocsJson --> PropertyApi[""Property:api""]
    PropertyApi --> FileOpenApiJson[""File:v3/openapi.json""]
```

Sources:  
- [packages/docs/docs.json:1-198]()

## Diagram: Language Switcher Runtime to Script Code Entities

```mermaid
graph TD
    UserNavigatesToV3DocPage[""UsernavigatestoV3docpage""] --> ScriptLanguageSelectorJs[""Script:language-selector.js""]
    ScriptLanguageSelectorJs --> FunctionIsV3Page[""Function:isV3Page()""]
    ScriptLanguageSelectorJs --> StateCurrentSelectedLanguage[""State:currentSelectedLanguage""]
    ScriptLanguageSelectorJs --> FunctionsUpdateSDKReferenceVisibility[""Functions:updateSDKReferenceVisibility()""]
    ScriptLanguageSelectorJs --> FunctionsUpdateVersionSwitcherVisibility[""Functions:updateVersionSwitcherVisibility()""]
    ScriptLanguageSelectorJs --> FunctionsSyncCodeBlocks[""Functions:syncCodeBlocks()""]
    UserSelectsLanguage[""Userselectslanguage""] --> FunctionHandleDropdownItemClick[""Function:handleDropdownItemClick()""]
    FunctionHandleDropdownItemClick --> UpdateCurrentSelectedLanguage[""UpdatecurrentSelectedLanguage""]
    UpdateCurrentSelectedLanguage --> TriggersUIUpdates[""TriggersUIupdates""]
```

Sources:  
- [packages/docs/language-selector.js:1-203]()

---

This page is a LEAF page and concludes the detailed documentation site overview and technical explanation for Stagehand docs management.

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/webmcp.mdx](packages/docs/v4/basics/webmcp.mdx)
- [packages/docs/v4/reference/clipboard.mdx](packages/docs/v4/reference/clipboard.mdx)
- [packages/docs/v4/reference/context.mdx](packages/docs/v4/reference/context.mdx)
- [packages/docs/v4/reference/locator.mdx](packages/docs/v4/reference/locator.mdx)
- [packages/docs/v4/reference/response.mdx](packages/docs/v4/reference/response.mdx)
- [packages/docs/v4/reference/stagehand.mdx](packages/docs/v4/reference/stagehand.mdx)
- [packages/sdk-ts/src/locator.ts](packages/sdk-ts/src/locator.ts)
- [rules/ast-grep/sdk-parity.test.ts](rules/ast-grep/sdk-parity.test.ts)
- [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts](rules/oxlint/no-loose-json-schema-in-protocol-operations.ts)

</details>



This page provides a high-level overview of configuration options for Stagehand. Stagehand is designed to be secure by default, relying on environment variables for sensitive credentials and constructor options for execution parameters. For deep technical details, see the child pages:
- [Stagehand.create() Options](#12.1)
- [Browser Configuration](#12.2)
- [Environment Variables](#12.3)

Sources: [packages/docs/v4/reference/stagehand.mdx:1-78]()

---

## Configuration Surfaces

Configuration in Stagehand is organized into three primary surfaces:

1. **`Stagehand.create()` Options**: Parameters passed during initialization, defining execution environments, models, caching behavior, and more. These options control how Stagehand connects to browsers and executes AI-powered actions. For details, see [Stagehand.create() Options](#12.1). [packages/docs/v4/reference/stagehand.mdx:40-78]()

2. **Browser Configuration**: Settings related to Browserbase cloud sessions and local browser launches. This includes multi-region endpoints, proxy configurations, session keep-alive, headless launch modes, and API endpoint overrides. For details, see [Browser Configuration](#12.2). [packages/docs/v4/reference/stagehand.mdx:41-43]()

3. **Environment Variables**: System-level environment variables controlling API keys, evaluation frameworks, tracing transports, and feature flags. Environment variables centralize credentials and operational settings without embedding them in code. For details, see [Environment Variables](#12.3). [packages/docs/v4/reference/stagehand.mdx:44-46]()

Sources: [packages/docs/v4/reference/stagehand.mdx:40-78]()

---

## Configuration Architecture

Title: "Natural Language to Code Entity Configuration Flow"

```mermaid
graph TB
  subgraph "Natural_Language_Space"
    UserIntent["User intent & CLI instructions"]
  end

  subgraph "Environment_and_Files"
    EnvFile["process.env & .env file"]
  end

  subgraph "Code_Entity_Space"
    CreateOpts["Stagehand.create() parameters"]
    BrowserConfig["browserbase.launch() / localBrowser.launch()"]
    EnvVars["Model API keys & configuration"]
  end

  subgraph "Runtime_Space"
    StagehandInst["Stagehand class instance"]
    BrowserSessions["Browserbase sessions / localBrowser"]
    LLMProviders["Model Gateway / AISdkClient"]
    CacheSystem["Server-side cache"]
  end

  UserIntent --> CreateOpts
  EnvFile --> EnvVars

  CreateOpts --> StagehandInst
  BrowserConfig --> BrowserSessions
  EnvVars --> LLMProviders

  StagehandInst --> BrowserSessions
  StagehandInst --> LLMProviders
  StagehandInst --> CacheSystem

  BrowserSessions --> StagehandInst
```

This diagram illustrates the bridge from high-level user intents and environment configurations into specific code entities (`Stagehand.create()`, browser factories, and runtime instances).

Sources: [packages/docs/v4/reference/stagehand.mdx:1-78]()

---

## Core Configuration Options: `Stagehand.create()`

Stagehand instances are initialized via the asynchronous factory method `Stagehand.create()` [packages/docs/v4/reference/stagehand.mdx:33-38](). This method accepts configuration options that govern browser connection, AI model usage, caching behavior, and timeouts.

| Option | Type | Default | Description |
|---|---|---|---|
| `browser` | `StagehandBrowser` (required) | N/A | Browser handle from local launch or Browserbase connection [packages/docs/v4/reference/stagehand.mdx:40-42](). |
| `apiKey` | `string` (optional) | - | API key used for Browserbase managed services like Model Gateway and caching [packages/docs/v4/reference/stagehand.mdx:44-46](). |
| `model` | `ModelConfig \| ClientLLM` (optional) | Model Gateway auto-selection | Default model configuration or custom client LLM [packages/docs/v4/reference/stagehand.mdx:52-54](). |
| `cache` | `Caching` (optional) | - | Controls server-side caching for `act()`, `observe()`, and `extract()` [packages/docs/v4/reference/stagehand.mdx:72-74](). |

Example usage snippet in TypeScript:

```typescript
import { localBrowser, Stagehand } from "@browserbasehq/stagehand";

const browser = await localBrowser.launch();
const stagehand = await Stagehand.create({
  browser,
  model: { modelName: "openai/gpt-4o" },
});
```

Sources: [packages/docs/v4/reference/stagehand.mdx:14-78]()

---

## Browser Configuration

Stagehand supports both local browser instances and managed cloud sessions via Browserbase. Configuration governs session parameters, launch options, and API endpoint overrides.

### Browserbase Sessions and Local Launches
- Cloud sessions use `browserbase.launch()` taking options like `apiKey`, `timeout`, and `keepAlive`.
- Local runs use `localBrowser.launch()` accepting options such as headless launch modes, executable paths, and user data directories [packages/docs/v4/reference/stagehand.mdx:15-28]().

Title: "Browser Configuration Binding"

```mermaid
graph TB
  subgraph "Natural_Language_Intent"
    BrowserIntent["Configure local or remote browser execution"]
  end

  subgraph "Code_Entity_Space"
    BrowserbaseLaunch["browserbase.launch()"]
    LocalLaunch["localBrowser.launch()"]
  end

  subgraph "Runtime_Space"
    CloudSession["Browserbase Cloud Session"]
    LocalInstance["Local Chromium Instance"]
  end

  BrowserIntent --> BrowserbaseLaunch
  BrowserIntent --> LocalLaunch
  BrowserbaseLaunch --> CloudSession
  LocalLaunch --> LocalInstance
```

Sources: [packages/docs/v4/reference/stagehand.mdx:15-28]()

---

## Environment Variables

Environment variables configure sensitive parameters external to code, such as API keys and operational feature flags. Stagehand requires credentials to be read explicitly in application code and passed to browser factories or model configs.

Typical variables include `BROWSERBASE_API_KEY`, model provider keys (e.g., `OPENAI_API_KEY`), and tracing configuration variables. For complete details, see [Environment Variables](#12.3).

Sources: [packages/docs/v4/reference/stagehand.mdx:44-54]()

---

## Navigating Configuration: Summary and Links

| Configuration Surface | Description | Link |
|---|---|---|
| **Stagehand.create() Options** | Controls runtime connection, AI models, caching, and execution timeouts | [Stagehand.create() Options](#12.1) |
| **Browser Configuration** | Specifies parameters for Browserbase sessions, local Chromium launch options, and proxies | [Browser Configuration](#12.2) |
| **Environment Variables** | Environment-based configuration for authentication keys, tracing, and settings | [Environment Variables](#12.3) |

For detailed technical references, please consult the linked child pages.

Sources: [packages/docs/v4/reference/stagehand.mdx:1-78]()

---

# Page: Stagehand.create() Options

# Stagehand.create() Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/basics/webmcp.mdx](packages/docs/v4/basics/webmcp.mdx)
- [packages/docs/v4/reference/clipboard.mdx](packages/docs/v4/reference/clipboard.mdx)
- [packages/docs/v4/reference/context.mdx](packages/docs/v4/reference/context.mdx)
- [packages/docs/v4/reference/locator.mdx](packages/docs/v4/reference/locator.mdx)
- [packages/docs/v4/reference/response.mdx](packages/docs/v4/reference/response.mdx)
- [packages/docs/v4/reference/stagehand.mdx](packages/docs/v4/reference/stagehand.mdx)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/src/locator.ts](packages/sdk-ts/src/locator.ts)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)
- [rules/ast-grep/sdk-parity.test.ts](rules/ast-grep/sdk-parity.test.ts)
- [rules/oxlint/no-loose-json-schema-in-protocol-operations.ts](rules/oxlint/no-loose-json-schema-in-protocol-operations.ts)

</details>



This page provides a comprehensive technical reference for all configuration parameters accepted by the `Stagehand.create()` static factory across the three main SDK languages: TypeScript, Python, and Go. The options control how a `Stagehand` instance binds to an underlying browser handle, configures AI model usage, caching behavior, DOM observation, system prompts, telemetry, and logging.

---

## Overview and Initialization Flow

In Stagehand v4, the `Stagehand` class is instantiated exclusively via the static async factory method `Stagehand.create()` [packages/docs/v4/reference/stagehand.mdx:31-33](). There is no public constructor; configuration of options and resources happens at creation time. These options configure connections to a browser (`StagehandBrowser`), model providers (`ModelConfig` or a custom LLM client), cache settings, and miscellaneous operational flags.

### Initialization Flow Diagram — "Natural Language Space" to "Code Entity Space"

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserConfig["UserConfigurationInput"]
    end

    subgraph "CodeEntitySpace"
        Opts["StagehandCreateOptions"]
        Browser["StagehandBrowser"]
        Model["ModelConfig"]
        Cache["Caching"]
        Create["Stagehand.create()"]
        Instance["Stagehand"]
    end

    UserConfig --> Opts
    Opts --> Browser
    Opts --> Model
    Opts --> Cache
    Browser --> Create
    Model --> Create
    Cache --> Create
    Create --> Instance
```

Sources: [packages/docs/v4/reference/stagehand.mdx:31-82](), [packages/sdk-ts/tests/stagehandCreate.test.ts:83-112]()

---

## Configuration Parameter Reference

The configuration interface for `Stagehand.create()` is defined in the protocol schema (`stagehand.v4.json`) and enforced across languages with schema validation libraries:

- TypeScript: Zod validation via `StagehandCreateOptionsSchema` [packages/sdk-ts/tests/stagehandCreate.test.ts:11]()
- Python: Pydantic models with `StagehandInitParams` [packages/sdk-python/src/stagehand/_generated/models.py:137-140]()
- Go: Struct `CreateOptions` processed by internal adapters [packages/sdk-go/client_test.go:16-29]()

| Option               | Type                              | Required | Description                                                                                         |
|----------------------|----------------------------------|----------|-------------------------------------------------------------------------------------------------|
| `browser`            | `StagehandBrowser`                | Yes      | Browser handle from `browserbase.launch()`, `browserbase.connect()`, `localBrowser.launch()`, or `localBrowser.connect()`. One handle per Stagehand instance. [packages/docs/v4/reference/stagehand.mdx:40-42]() |
| `model`              | `ModelConfig \| ClientLLM`        | No       | Default AI model configuration or client-provided LLM generation callback. Absent implies auto-selection via Browserbase Model Gateway. [packages/docs/v4/reference/stagehand.mdx:52-54]() |
| `cache`              | `Caching`                        | No       | Server-side caching configuration applied to `act()`, `observe()`, and `extract()`. Reduces redundant LLM calls. [packages/docs/v4/reference/stagehand.mdx:72-74]() |
| `selfHeal`           | `boolean`                       | No       | Enables automatic fallback inference retries when cached selectors become stale/fail. [packages/docs/v4/reference/stagehand.mdx:64-66]() |
| `domSettleTimeoutMs` | `number`                        | No       | Duration (ms) to wait for DOM stability before AI operations proceed. Defaults to 30000 ms. [packages/docs/v4/reference/stagehand.mdx:68-70]() |
| `systemPrompt`       | `string`                        | No       | Additional instructions prepended as system prompt in AI model calls. [packages/docs/v4/reference/stagehand.mdx:60-62]() |
| `apiKey`             | `string`                        | No       | Browserbase API key for managed services like Model Gateway and server caching. If omitted, derived from environment or client. [packages/docs/v4/reference/stagehand.mdx:44-46]() |
| `apiUrl`             | `string`                        | No       | Stagehand API origin override URL. Use base URL without `/v1` suffix. Overrides default regional endpoint selection. [packages/docs/v4/reference/stagehand.mdx:48-50]() |
| `telemetry`          | `StagehandCreateOptions['telemetry']` | No       | OpenTelemetry trace export configuration to record calls and diagnostics. [packages/docs/v4/reference/stagehand.mdx:56-58]()|
| `logging`            | `StagehandClientLoggingConfig`  | No       | Client-side logging level, output format, and optional callback for runtime diagnostics. [packages/docs/v4/reference/stagehand.mdx:76-78]() |

Sources: [packages/docs/v4/reference/stagehand.mdx:40-78](), [packages/sdk-ts/tests/stagehandCreate.test.ts:83-125]()

---

## Browser Handle Configuration (`browser`)

The `browser` option is required and represents an active browser connection encapsulated by a `StagehandBrowser` handle. This handle is obtained by one of four factory functions:

- `browserbase.launch()` — Launch managed cloud browser instances on Browserbase infrastructure.
- `browserbase.connect()` — Connect to existing Browserbase browser sessions.
- `localBrowser.launch()` — Launch a browser locally for development/testing.
- `localBrowser.connect()` — Attach to a local Chromium browser over a CDP URL.

### Browser Factory to Stagehand.create() Flow Diagram — "Natural Language Space" to "Code Entity Space"

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LocalEnv["LocalBrowserEnvironment"]
        CloudEnv["BrowserbaseCloudEnvironment"]
    end

    subgraph "CodeEntitySpace"
        LocalLaunch["localBrowser.launch()"]
        LocalConnect["localBrowser.connect()"]
        BBLaunch["browserbase.launch()"]
        BBConnect["browserbase.connect()"]
        BrowserHandle["StagehandBrowser"]
        CreateCall["Stagehand.create()"]
    end

    LocalEnv --> LocalLaunch & LocalConnect
    CloudEnv --> BBLaunch & BBConnect
    LocalLaunch --> BrowserHandle
    LocalConnect --> BrowserHandle
    BBLaunch --> BrowserHandle
    BBConnect --> BrowserHandle
    BrowserHandle --> CreateCall
```

Sources: [packages/docs/v4/reference/stagehand.mdx:40-42](), [packages/sdk-ts/tests/stagehandCreate.test.ts:82-86]()

---

## LLM and Model Configuration (`model`)

The `model` option configures the AI model or client used for text generation and inference. It accepts either:

- A `ModelConfig` object describing model identity, provider, credentials, and endpoint details [packages/sdk-ts/tests/stagehandCreate.test.ts:85]().
- A `ClientLLM` callback function that directly performs generation requests [packages/docs/v4/reference/stagehand.mdx:52-54]().

If unset, the client relies on the **Browserbase Model Gateway** to perform automatic model selection and routing.

Sources: [packages/docs/v4/reference/stagehand.mdx:52-54](), [packages/sdk-ts/tests/stagehandCreate.test.ts:77-90]()

---

## Behavior and Caching Options

### selfHeal

When `selfHeal` is enabled, Stagehand performs self-healing behavior: if a previously cached AI action fails due to the recorded selector no longer matching any DOM element, Stagehand triggers a fallback LLM inference call to re-discover the element [packages/docs/v4/reference/stagehand.mdx:64-66]().

### cache

The `cache` option configures server-side result caching for intensive AI operations (`act()`, `observe()`, `extract()`) [packages/docs/v4/reference/stagehand.mdx:72-74]().

### domSettleTimeoutMs

Defines the timeout in milliseconds to wait for the page DOM to become stable before executing AI primitives. The default is 30,000 ms [packages/docs/v4/reference/stagehand.mdx:68-70]().

Sources: [packages/docs/v4/reference/stagehand.mdx:64-74]()

---

## Language-Specific Options Implementation Details

### TypeScript

- Uses Zod-validated `StagehandCreateOptionsSchema` [packages/sdk-ts/tests/stagehandCreate.test.ts:11]().
- Supports client logging control via `StagehandClientLoggingConfig` [packages/docs/v4/reference/stagehand.mdx:76-78]().

Sources: [packages/docs/v4/reference/stagehand.mdx:76-78](), [packages/sdk-ts/tests/stagehandCreate.test.ts:10-15]()

### Python

- Uses Pydantic class `StagehandInitParams` with runtime validation [packages/sdk-python/src/stagehand/_generated/models.py:137-140]().
- Async factory method `Stagehand.create()` returns an initialized instance.

Sources: [packages/sdk-python/src/stagehand/_generated/models.py:137-150]()

### Go

- Holds create-time parameters in a `CreateOptions` struct [packages/sdk-go/client_test.go:16-29]().
- Processes options in internal client setup adapters.

Sources: [packages/sdk-go/client_test.go:16-29]()

---

## Summary Diagram: Cross-Language Stagehand.create() Parameters Mapping

```mermaid
flowchart TD
    subgraph TypeScript ["TypeScript SDK"]
        TSOpts["StagehandCreateOptions"]
        TSBrowser["StagehandBrowser"]
        TSModel["ModelConfig"]
        TSCache["Caching"]
    end

    subgraph Python ["Python SDK"]
        PYOpts["StagehandInitParams"]
        PYBrowser["StagehandBrowser"]
        PYModel["ModelConfig"]
        PYCache["Caching"]
    end

    subgraph Go ["Go SDK"]
        GOOpts["CreateOptions"]
        GOBrowser["Browser"]
        GOModel["ModelConfig"]
        GOCache["Cache"]
    end

    TSOpts --> TSBrowser
    TSOpts --> TSModel
    TSOpts --> TSCache

    PYOpts --> PYBrowser
    PYOpts --> PYModel
    PYOpts --> PYCache

    GOOpts --> GOBrowser
    GOOpts --> GOModel
    GOOpts --> GOCache
```

Sources: [packages/docs/v4/reference/stagehand.mdx:31-82](), [packages/sdk-ts/tests/stagehandCreate.test.ts:80-95](), [packages/sdk-go/client_test.go:16-29]()

---

## Related Links

- [Browser Configuration (Section 12.2)](/v4/configuration/browser)
- [LLM Provider Config & Model Gateway (Section 7)](/v4/configuration/models)
- [Caching and Self-Healing](/v4/best-practices/caching)
- [Stagehand Class and Initialization](/v4/core-architecture/3.1-stagehand-class-and-initialization)

Sources: [packages/docs/v4/reference/stagehand.mdx:30-82]()

---

# Page: Browser Configuration

# Browser Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/configuration/browser.mdx](packages/docs/v4/configuration/browser.mdx)
- [packages/sdk-go/browser_factories.go](packages/sdk-go/browser_factories.go)
- [packages/sdk-go/browser_test.go](packages/sdk-go/browser_test.go)
- [packages/sdk-go/browserbase_client.go](packages/sdk-go/browserbase_client.go)
- [packages/sdk-go/browserbase_client_options_test.go](packages/sdk-go/browserbase_client_options_test.go)
- [packages/sdk-go/chrome_launcher.go](packages/sdk-go/chrome_launcher.go)
- [packages/sdk-go/chrome_launcher_test.go](packages/sdk-go/chrome_launcher_test.go)
- [packages/sdk-python/src/stagehand/browser.py](packages/sdk-python/src/stagehand/browser.py)
- [packages/sdk-python/src/stagehand/client_models.py](packages/sdk-python/src/stagehand/client_models.py)
- [packages/sdk-python/src/stagehand/client_types.py](packages/sdk-python/src/stagehand/client_types.py)
- [packages/sdk-python/tests/test_browser.py](packages/sdk-python/tests/test_browser.py)
- [packages/sdk-ts/src/browser/factories.ts](packages/sdk-ts/src/browser/factories.ts)
- [packages/sdk-ts/src/browser/localBrowser.ts](packages/sdk-ts/src/browser/localBrowser.ts)
- [packages/sdk-ts/src/clientSchemas.ts](packages/sdk-ts/src/clientSchemas.ts)
- [packages/sdk-ts/tests/browser/factories.test.ts](packages/sdk-ts/tests/browser/factories.test.ts)
- [packages/sdk-ts/tests/browser/localBrowser.test.ts](packages/sdk-ts/tests/browser/localBrowser.test.ts)
- [rules/ast-grep/sdk-client-schema-parity.test.ts](rules/ast-grep/sdk-client-schema-parity.test.ts)
- [tests/fixtures/local-browser-default-flags.json](tests/fixtures/local-browser-default-flags.json)

</details>



This page documents the configuration options for browser environments in Stagehand v4. Stagehand supports three primary browser acquisition methods across TypeScript, Python, and Go SDKs: cloud-managed **Browserbase** sessions, locally launched **Chromium** instances, and existing browser connections attached over the Chrome DevTools Protocol (CDP) [packages/docs/v4/configuration/browser.mdx:7-12]().

Sources: [packages/docs/v4/configuration/browser.mdx:7-12]()

---

## Overview and Configuration Flow

In Stagehand v4, browser lifecycle management is decoupled from client creation. Developers obtain a `StagehandBrowser` handle using dedicated browser factories (`browserbase.launch()`, `localBrowser.launch()`, or `localBrowser.connect()`), which is then passed into `Stagehand.create()` [packages/docs/v4/configuration/browser.mdx:7-22](), [packages/sdk-ts/src/browser/factories.ts:72-139](), [packages/sdk-go/browser_factories.go:133-210]().

The following diagram illustrates how user configuration parameters flow through browser factories to establish the `StagehandBrowser` handle and bind it via `CDPClient`:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["UserConfigurationParameters"]
    end

    subgraph "CodeEntitySpace"
        BB_Launch["browserbase.launch()"]
        Local_Launch["localBrowser.launch()"]
        Local_Connect["localBrowser.connect()"]
        BrowserHandle["StagehandBrowser"]
        SH_Create["Stagehand.create()"]
        CDP_Client["CDPClient"]
    end

    UserReq --> BB_Launch
    UserReq --> Local_Launch
    UserReq --> Local_Connect
    BB_Launch --> BrowserHandle
    Local_Launch --> BrowserHandle
    Local_Connect --> BrowserHandle
    BrowserHandle --> SH_Create
    SH_Create --> CDP_Client
```

Sources: 
[packages/docs/v4/configuration/browser.mdx:7-22](), 
[packages/sdk-ts/src/browser/factories.ts:72-139](), 
[packages/sdk-python/src/stagehand/browser.py:121-190]()

---

## Browserbase Configuration

Browserbase provides managed cloud browser infrastructure optimized for scalable web automation, supporting features like stealth mode, residential proxies, persistent contexts, and server-side caching [packages/docs/v4/configuration/browser.mdx:52-58]().

### Main Session Parameters

`browserbase.launch()` accepts launch parameters defined in the canonical client schemas and SDK models:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `apiKey` | `string` | Browserbase API key for session authentication. |
| `baseUrl` | `string` | Overrides the default Browserbase API endpoint URL [packages/sdk-python/src/client_models.py:126](). |
| `region` | `BrowserbaseRegion` | Geographic region datacenter selection (e.g., `"us-west-2"`, `"eu-central-1"`) [packages/docs/v4/configuration/browser.mdx:62-115](). |
| `proxies` | `BrowserbaseProxies` | Enables managed residential proxy routing [packages/sdk-go/browser_factories.go:71](). |
| `keepAlive` | `boolean` | Preserves the remote browser session after implicit SDK client termination [packages/sdk-go/browser_factories.go:70](). |
| `browserSettings` | `BrowserbaseBrowserSettings` | Configuration for browser behavior, blockAds, solveCaptchas, and viewport sizing [packages/sdk-go/browser_factories.go:68](). |

Sources: 
[packages/docs/v4/configuration/browser.mdx:52-115](), 
[packages/sdk-python/src/client_models.py:122-131](), 
[packages/sdk-go/browser_factories.go:63-75]()

### Multi-Region Support

Browserbase executes sessions across multiple global regions to minimize latency and enforce data jurisdiction compliance. The default region is `us-west-2`. Supported regions include `us-west-2`, `us-east-1`, `eu-central-1`, and `ap-southeast-1` [packages/docs/v4/configuration/browser.mdx:60-115]().

Sources: [packages/docs/v4/configuration/browser.mdx:60-115]()

### Browserbase Client Options

`browserbase.launch()` and `browserbase.connect()` accept an optional `clientOptions` parameter (`BrowserbaseClientOptions`) to configure HTTP request behavior such as custom timeouts, max retries, default headers, and default query parameters [packages/sdk-python/src/client_models.py:112-120](), [packages/sdk-go/browser_factories.go:46-61]().

Sources: 
[packages/sdk-python/src/client_models.py:112-120](), 
[packages/sdk-go/browser_factories.go:46-61]()

---

## Local Browser Configuration

Local browser factories (`localBrowser.launch()` and `localBrowser.connect()`) spawn or attach to local Chromium instances for development and debugging [packages/docs/v4/configuration/browser.mdx:7-11]().

### Launch Options (`LocalBrowserLaunchOptions`)

`localBrowser.launch()` accepts options controlling process execution, profile persistence, and debugging flags:

| Option | Default | Description |
| :--- | :--- | :--- |
| `headless` | `undefined` (`true` in practice) | Runs Chromium in headless mode [packages/sdk-python/src/client_models.py:89](). |
| `executablePath` | `undefined` | Absolute path to Chrome or Chromium binary. |
| `userDataDir` | `undefined` | Directory path for browser profile persistence. If omitted, a temporary profile is created [packages/sdk-ts/src/browser/localBrowser.ts:170-183](). |
| `preserveUserDataDir` | `false` | Prevents deletion of temporary user data directory upon session closure [packages/sdk-python/src/client_models.py:88](). |
| `keepAlive` | `false` | Preserves the local browser process after Stagehand disconnection [packages/sdk-go/browser_factories.go:36](). |
| `port` | `0` (dynamic) | Port number for Chrome DevTools Protocol remote debugging [packages/sdk-python/src/client_models.py:86](). |
| `devtools` | `false` | Automatically opens developer tools for tabs (`--auto-open-devtools-for-tabs`) [packages/sdk-python/src/client_models.py:90](). |
| `proxy` | `undefined` | Local proxy configuration (`server`, `bypass`, `username`, `password`) [packages/sdk-python/src/client_models.py:49-56](). |
| `viewport` | `undefined` | Initial viewport dimensions (`width`, `height`) [packages/sdk-python/src/client_models.py:74-79](). |
| `ignoreDefaultArgs` | `false` | Omits all default flags or specific arguments when provided as an array [packages/sdk-go/chrome_launcher_test.go:155-206](). |

Sources: 
[packages/sdk-python/src/client_models.py:49-102](), 
[packages/sdk-ts/src/browser/localBrowser.ts:170-183](), 
[packages/sdk-go/browser_factories.go:16-37]()

### Default Chrome Flags

Stagehand automatically injects robust default Chrome arguments (`DEFAULT_CHROME_FLAGS`) to stabilize execution, disable telemetry throttling, and enable WebMCP testing hooks without disabling browser extensions [packages/sdk-ts/src/browser/localBrowser.ts:14-43]().

```ts
// Example default flags in TypeScript SDK
const DEFAULT_CHROME_FLAGS = [
  "--disable-features=Translate,OptimizationHints,MediaRouter,DialMediaRouteProvider,...",
  "--enable-unsafe-extension-debugging",
  "--remote-allow-origins=*",
  "--enable-features=WebMCPTesting,DevToolsWebMCPSupport",
];
```

Sources: [packages/sdk-ts/src/browser/localBrowser.ts:14-43]()

---

## API Endpoint Overrides

Stagehand separates Browserbase infrastructure requests from managed Stagehand AI service requests. 

- **Browserbase URL (`baseUrl`):** Configured via `browserbase.launch()` or `browserbase.connect()`, controlling session provisioning and extension connection requests [packages/docs/v4/configuration/browser.mdx:123-180]().
- **Stagehand URL (`apiUrl`):** Configured via `Stagehand.create()`, controlling Model Gateway and managed cache requests made by the in-browser runtime [packages/docs/v4/configuration/browser.mdx:123-180]().

Sources: [packages/docs/v4/configuration/browser.mdx:123-180]()

---

## Configuration Mapping and Architecture

The following diagram bridges natural language configuration inputs to their corresponding code entities and underlying runtime execution primitives across local and cloud environments.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ConfigInput["UserConfigurationInput"]
    end

    subgraph "CodeEntitySpace"
        BBLaunch["browserbase.launch()"]
        LocalLaunch["localBrowser.launch()"]
        LocalConnect["localBrowser.connect()"]
        BrowserObj["StagehandBrowser"]
        CreateClient["Stagehand.create()"]
        CDP["CDPClient"]
    end

    subgraph "ExternalInfrastructure"
        CloudInst["BrowserbaseCloudSession"]
        LocalInst["LocalChromiumProcess"]
    end

    ConfigInput --> BBLaunch
    ConfigInput --> LocalLaunch
    ConfigInput --> LocalConnect
    BBLaunch --> BrowserObj
    LocalLaunch --> BrowserObj
    LocalConnect --> BrowserObj
    BrowserObj --> CreateClient
    CreateClient --> CDP
    BBLaunch -- "ProvisionSession" --> CloudInst
    LocalLaunch -- "SpawnProcess" --> LocalInst
    CDP -- "AttachWebSocket" --> CloudInst
    CDP -- "AttachWebSocket" --> LocalInst
```

Sources: 
[packages/sdk-ts/src/browser/factories.ts:72-139](), 
[packages/sdk-python/src/stagehand/browser.py:121-190](), 
[packages/sdk-go/browser_factories.go:133-210]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [packages/evals/.gitignore](packages/evals/.gitignore)
- [packages/evals/evals.config.json](packages/evals/evals.config.json)
- [packages/evals/evalsEnv.ts](packages/evals/evalsEnv.ts)
- [packages/evals/framework/braintrust.ts](packages/evals/framework/braintrust.ts)
- [packages/evals/framework/langsmith.ts](packages/evals/framework/langsmith.ts)
- [packages/evals/framework/otel.ts](packages/evals/framework/otel.ts)
- [packages/evals/framework/rubricCache.ts](packages/evals/framework/rubricCache.ts)
- [packages/evals/framework/verifierModel.ts](packages/evals/framework/verifierModel.ts)
- [packages/evals/tests/evalsEnv.test.ts](packages/evals/tests/evalsEnv.test.ts)
- [packages/evals/tests/framework/braintrust-optional.test.ts](packages/evals/tests/framework/braintrust-optional.test.ts)
- [packages/evals/tests/framework/braintrust-runner-nolog.test.ts](packages/evals/tests/framework/braintrust-runner-nolog.test.ts)
- [packages/evals/tests/framework/gradeExternalTrajectory.test.ts](packages/evals/tests/framework/gradeExternalTrajectory.test.ts)
- [packages/evals/tests/framework/runner.test.ts](packages/evals/tests/framework/runner.test.ts)

</details>



## Purpose and Scope

Stagehand relies heavily on environment variables for configuring runtime behavior, managing API credentials, controlling evaluation and tracing behavior, and enabling feature flags. This document catalogs all environment variables present in the `.env.example` `[/.env.example:1-22]()` file, grouped by their purpose. It traces how these variables propagate into key functions and classes in the evaluation framework, telemetry subsystems, and browser automation layers, as well as how environment files are resolved via `evalsEnv.ts` `[packages/evals/evalsEnv.ts:1-119]()`.

| Category | Purpose | Key Variables |
| --- | --- | --- |
| **Authentication** | API keys for LLMs and infrastructure | `BROWSERBASE_API_KEY`, `OPENAI_API_KEY`, `BRAINTRUST_API_KEY` |
| **Browser Config** | Local browser executable overrides | `CHROME_PATH` |
| **Evaluation & Tracing** | Model selection, tracing transport and projects | `EVAL_TRACE_TRANSPORT`, `LANGSMITH_API_KEY`, `BRAINTRUST_PROJECT_NAME`, `LANGSMITH_TRACING`, `BRAINTRUST_OTEL_PARENT`, `LANGSMITH_PROJECT` |
| **Feature Flags** | Enable specific runtime tracing features | `LANGSMITH_TRACING` |

Sources: `[/.env.example:1-22]`, `[packages/evals/evalsEnv.ts:1-119]()`

---

## Environment Variable Flow

This diagram illustrates the flow from environment variables specified in `.env` files or runtime environment, through Node.js `process.env`, into core modules handling authentication, tracing, evaluation, and browser launching.

### Configuration Consumption Flow

```mermaid
graph TB
    subgraph "Configuration_Sources"
        EnvFile[".env_file_or_OS_Environment"] -- "populates" --> ProcEnv["process.env"]
    end
    
    subgraph "Env_Vars"
        APIKeys["API_Keys:_OPENAI_API_KEY,_BROWSERBASE_API_KEY,_BRAINTRUST_API_KEY"]
        TraceFlags["Tracing_flags:_EVAL_TRACE_TRANSPORT,_BRAINTRUST_PROJECT_NAME,_LANGSMITH_PROJECT,_LANGSMITH_TRACING,_BRAINTRUST_OTEL_PARENT"]
        BrowserConfig["Browser_Config:_CHROME_PATH"]
    end
    
    subgraph "Code_Entities"
        BraintrustUtils["braintrust.ts:\nhasBraintrustApiKey(), resolveBraintrustProjectName()"]
        OtelInit["otel.ts:\ninitializeTracerProvider(), buildTracerProvider()"]
        LangsmithUtils["langsmith.ts:\nlangSmithTracingEnabled(), resolveTraceTransport()"]
        StagehandSDK["SDK:\nPlaywright chromium.launch() uses CHROME_PATH"]
    end

    ProcEnv --> APIKeys
    ProcEnv --> TraceFlags
    ProcEnv --> BrowserConfig
    
    APIKeys --> BraintrustUtils
    APIKeys --> OtelInit
    
    TraceFlags --> BraintrustUtils
    TraceFlags --> LangsmithUtils
    TraceFlags --> OtelInit
    
    BrowserConfig --> StagehandSDK
```

Sources:  
- `[/.env.example:1-22]()`  
- `[packages/evals/framework/braintrust.ts:16-40]()`  
- `[packages/evals/framework/otel.ts:40-67]()`  
- `[packages/evals/framework/langsmith.ts:8-25]()`

---

## API Key and Authentication Variables

### `BROWSERBASE_API_KEY`

- **Type:** `string`  
- **Scope:** Required for authenticating with Browserbase cloud browser services.  
- **Description:** Enables access to Browserbase infrastructure for session creation, connecting to cloud browsers, and managing browser lifecycles. Used primarily in the browser factory functions in the SDK.  
- **Code usage:** Environment choice and session authorization read `BROWSERBASE_API_KEY` from `process.env` `[/.env.example:2]()`.

Sources: `[/.env.example:1-20]()`

---

### Model Provider Keys

- **`OPENAI_API_KEY`**  
  Key for authenticating against OpenAI's language models, required whenever OpenAI models are invoked by the SDK or evaluation layer `[/.env.example:1]()`.

- **`BRAINTRUST_API_KEY`**  
  Required to log evaluation results and export traces to Braintrust's backend, enabling distributed tracing and telemetry aggregation `[packages/evals/framework/braintrust.ts:16-18]()`.

- **`LANGSMITH_API_KEY`** (alias: `LANGCHAIN_API_KEY`)  
  Used when the OTEL trace transport is active to export traces to LangSmith. This key supports the newer LangSmith API and can also be set via the `LANGCHAIN_API_KEY` legacy variable `[/.env.example:10-11]()`, `[packages/evals/framework/langsmith.ts:3-5]()`.

Sources:  
- `[/.env.example:1-12]()`  
- `[packages/evals/framework/braintrust.ts:16-18]()`  
- `[packages/evals/framework/langsmith.ts:3-5]()`

---

## Browser and SDK Configuration

### `CHROME_PATH`

- **Type:** `string` (Optional)  
- **Description:** Overrides automatic detection of the Chrome/Chromium executable path by the SDK. Useful for environments where Chrome is installed in a custom location or when the default detection fails.  
- **Code usage:** Passed as a launch option in Playwright chromium browser factories `[/.env.example:5]()`.

Sources: `[/.env.example:4-6]()`

---

## Tracing and Evaluation Framework Variables

### `EVAL_TRACE_TRANSPORT`

- **Type:** `"native"` (default) | `"otel"`  
- **Description:** Controls the tracing transport mechanism.  
  - `"native"` uses Braintrust's native SDK for tracing.  
  - `"otel"` routes traces to both Braintrust and LangSmith via OpenTelemetry (OTEL).  
- **Code usage:**  
  - Resolved in `resolveTraceTransport()` to determine which tracing infrastructure to enable `[packages/evals/framework/langsmith.ts:13-25]()`.  
  - Used by the OpenTelemetry initialization in `initializeTracerProvider()` to conditionally configure exporters `[packages/evals/framework/otel.ts:28-67]()`.  
- **Default:** `"native"` if unset.

Sources:  
- `[/.env.example:7-9]()`  
- `[packages/evals/framework/langsmith.ts:13-25]()`  
- `[packages/evals/framework/otel.ts:28-67]()`

---

### `LANGSMITH_TRACING`

- **Type:** `"true"` (string) to enable  
- **Description:** Enables LangSmith trace export when the OTEL transport is active. If set to `"true"` and `EVAL_TRACE_TRANSPORT` is `"otel"`, tracing to LangSmith is enabled `[/.env.example:12-13]()`, `[packages/evals/framework/langsmith.ts:7-9]()`.

Sources:  
- `[/.env.example:10-13]()`  
- `[packages/evals/framework/langsmith.ts:7-9]()`

---

### `BRAINTRUST_PROJECT_NAME`

- **Type:** `string` (Optional)  
- **Description:** Overrides the Braintrust project used by evaluation and tracing runs. Controls the routing within Braintrust services to designated project spaces.  
- **Default:** Computed based on evaluation tier and CI environment, resulting in `stagehand-core`, `stagehand-core-dev`, `stagehand`, or `stagehand-dev` automatically `[packages/evals/framework/braintrust.ts:34-40]()`.

Sources:  
- `[/.env.example:14-16]()`  
- `[packages/evals/framework/braintrust.ts:34-40]()`

---

### `BRAINTRUST_OTEL_PARENT`

- **Type:** `string` (Optional)  
- **Description:** Sets the OpenTelemetry raw parent span for Braintrust traces, bypassing `BRAINTRUST_PROJECT_NAME`. It supports values like `"project_name:x"` or `"experiment_id:..."`. This is only applicable when the OTEL transport is used.  
- **Code usage:** Passed as `parent` option to `BraintrustSpanProcessor` in the OTEL tracer provider setup `[/.env.example:18-20]`, `[packages/evals/framework/otel.ts:51-54]()`.

Sources:  
- `[/.env.example:17-20]()`  
- `[packages/evals/framework/otel.ts:50-55]()`

---

### `LANGSMITH_PROJECT`

- **Type:** `string` (Optional)  
- **Description:** LangSmith project name for OTEL-exported traces. Defaults to the LangSmith workspace default if unset.

Sources:  
- `[/.env.example:21-22]()`

---

## Code Entity Association Diagram

This diagram bridges the natural language environment variable names to the exact code functions and classes that use them within the evals framework and SDK layers. It enables quick navigation from concepts in `.env` config to implementation details.

### Environment Variables to Code Entities

```mermaid
graph LR
    subgraph "Env_Variables"
        BRAINTRUST_API_KEY["BRAINTRUST_API_KEY"]
        BRAINTRUST_PROJECT_NAME["BRAINTRUST_PROJECT_NAME"]
        LANGSMITH_API_KEY["LANGSMITH_API_KEY_or_LANGCHAIN_API_KEY"]
        LANGSMITH_TRACING["LANGSMITH_TRACING"]
        CHROME_PATH["CHROME_PATH"]
        EVAL_TRACE_TRANSPORT["EVAL_TRACE_TRANSPORT"]
        BRAINTRUST_OTEL_PARENT["BRAINTRUST_OTEL_PARENT"]
        LANGSMITH_PROJECT["LANGSMITH_PROJECT"]
    end

    subgraph "Code_Entities"
        Braintrust_hasKey["braintrust.ts::hasBraintrustApiKey()"]
        Braintrust_resolveProj["braintrust.ts::resolveBraintrustProjectName()"]
        Otel_initProvider["otel.ts::initializeTracerProvider()"]
        Langsmith_traceEnabled["langsmith.ts::langSmithTracingEnabled()"]
        Langsmith_resolveTransport["langsmith.ts::resolveTraceTransport()"]
        Playwright_launch["sdk-ts::Playwright_chromium.launch()"]
    end

    BRAINTRUST_API_KEY --> Braintrust_hasKey
    BRAINTRUST_API_KEY --> Otel_initProvider
    BRAINTRUST_PROJECT_NAME --> Braintrust_resolveProj
    BRAINTRUST_PROJECT_NAME --> Otel_initProvider
    LANGSMITH_API_KEY --> Langsmith_traceEnabled
    LANGSMITH_API_KEY --> Otel_initProvider
    LANGSMITH_TRACING --> Langsmith_traceEnabled
    CHROME_PATH --> Playwright_launch
    EVAL_TRACE_TRANSPORT --> Langsmith_resolveTransport
    EVAL_TRACE_TRANSPORT --> Otel_initProvider
    BRAINTRUST_OTEL_PARENT --> Otel_initProvider
    LANGSMITH_PROJECT --> Otel_initProvider
```

Sources:  
- `[/.env.example:1-22]()`  
- `[packages/evals/framework/braintrust.ts:16-40]()`  
- `[packages/evals/framework/otel.ts:40-67]()`  
- `[packages/evals/framework/langsmith.ts:7-25]()`

---

## Summary

Stagehand's configuration through environment variables primarily controls authentication credentials for API access, evaluation tracing, and SDK runtime parameters like browser paths. The `.env.example` file defines the canonical list, which is subsequently consumed across the system with clearly delineated responsibilities:

- **API keys** enable access to Browserbase, OpenAI, Braintrust, and LangSmith.  
- **Tracing-related flags** select the tracing pipeline, transport, and project destinations for observability data.  
- **Browser configuration variables** affect local browser launch specifics.  

The intertwined use of these variables in `braintrust.ts`, `otel.ts`, `langsmith.ts`, and the SDK makes them foundational to reliable and secure operation of Stagehand's AI-driven browser automation and evaluation framework.

Sources:  
- `[/.env.example:1-22]()`  
- `[packages/evals/framework/braintrust.ts:16-40]()`  
- `[packages/evals/framework/otel.ts:40-67]()`  
- `[packages/evals/framework/langsmith.ts:7-25]()`

---

# Page: Observability and Debugging

# Observability and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/configuration/observability.mdx](packages/docs/v4/configuration/observability.mdx)

</details>



This document provides a high-level overview of the tools and systems available for monitoring and debugging Stagehand v4 applications. Observability in Stagehand encompasses structured multi-level logging, metrics and token usage tracking, and integration with Browserbase cloud services to offer real-time session visibility, session replay, and remote diagnostics [packages/docs/v4/configuration/observability.mdx:1-150](). These capabilities empower developers to track automation workflows, analyze LLM costs, and troubleshoot execution issues effectively across local and cloud environments.

---

## Logging System

Stagehand implements a comprehensive multi-level logging system enabling detailed visibility into session events, errors, and inference operations. The logging framework supports configurable verbosity levels, file-based session logs, custom logger overrides, and specialized inference debug logging to inspect raw LLM payloads [packages/docs/v3/configuration/logging.mdx:1-265]().

For deep technical details on usage, configuration, and custom loggers, see the child page [Logging System](#13.1).

### Architecture Diagram: Logging Components and Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        DEV_CFG["Developer Configuration"]
    end

    subgraph "Code_Entity_Space"
        DEV_CFG -->|"defines"| V3Options["V3Options Interface"]
        V3Options -->|"verbose/logger"| SHLogger["StagehandLogger"]
        SHLogger -->|"manages"| PinoLogger["Pino Logger Instance"]
        SHLogger -->|"outputs to"| Console["Console Output"]
        SHLogger -->|"optionally writes"| LogFile["llm_events.log / Session Log Files"]
    end

    subgraph "System_Identifiers"
        V3Options -.->|"interface definition"| CIT_OPTS["packages/docs/v3/references/stagehand.mdx"]
        PinoLogger -.->|"library instance"| CIT_LOG["packages/docs/v3/configuration/logging.mdx"]
    end
```
Sources: [packages/docs/v3/references/stagehand.mdx:39-69](), [packages/docs/v3/configuration/logging.mdx:63-265]()

---

## Metrics and Token Usage

Stagehand tracks token consumption, inference latency, and operation history to provide exact insights into the cost and performance of AI-driven browser automation. Through properties like `stagehand.metrics`, users can inspect token totals (`totalPromptTokens`, `totalCompletionTokens`) and inference times across automation steps [packages/docs/v4/configuration/observability.mdx:7-150]().

For comprehensive details on metrics, token accounting, and the metrics accumulator, see the child page [Metrics and Token Usage](#13.2).

### Metrics Tracking Diagram

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        USER_REQ["User Request act/extract/observe"]
    end

    subgraph "Code_Entity_Space"
        USER_REQ -->|"calls method"| ACT["Stagehand.act()"]
        ACT -->|"updates accumulator"| METRICS["stagehand.metrics"]
        METRICS --> TOKEN_PROMPT["totalPromptTokens"]
        METRICS --> TOKEN_COMP["totalCompletionTokens"]
        METRICS --> INF_TIME["totalInferenceTimeMs"]
    end

    subgraph "System_Identifiers"
        METRICS -.->|"property of"| STAGEHAND["Stagehand Class"]
        ACT -.->|"method of"| STAGEHAND
    end
```
Sources: [packages/docs/v4/configuration/observability.mdx:7-150](), [packages/docs/v3/configuration/observability.mdx:142-222]()

---

## Browserbase Integration and Debugging

Using Stagehand in the Browserbase cloud environment unlocks extensive observability features designed for managing automation at scale. These features include live session visibility, session replays, session management APIs, multi-region routing, and reconnection capabilities [packages/docs/v4/configuration/observability.mdx:9-150]().

For detailed explanations, API references, and multi-language connection examples (TypeScript, Python, and Go), see the child page [Browserbase Integration and Debugging](#13.3).

### Browserbase Session Observability Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SESSION_MON["Browserbase Session Monitoring"]
    end

    subgraph "Code_Entity_Space"
        SDK_CLIENT["Browserbase SDK Client"]
        SESSION_OBJ["Session Object id, status, region, metrics"]
        STAGEHAND_BB["Stagehand Browserbase Integration"]
        DASHBOARD["Browserbase Dashboard and API"]
    end

    SESSION_MON --> SDK_CLIENT
    SDK_CLIENT --> SESSION_OBJ
    SESSION_OBJ --> STAGEHAND_BB
    SESSION_OBJ --> DASHBOARD
    STAGEHAND_BB -.->|"integrates with"| DASHBOARD
```
Sources: [packages/docs/v4/configuration/observability.mdx:9-130]()

---

# Summary

Stagehand’s observability and debugging tooling span three core pillars:
- A structured logging system for session tracking and inference diagnostics [packages/docs/v3/configuration/logging.mdx:1-265]().
- Token and performance metrics collection via `stagehand.metrics` [packages/docs/v4/configuration/observability.mdx:7-150]().
- Cloud observability features powered by Browserbase for remote live views, session replays, and session lifecycle APIs [packages/docs/v4/configuration/observability.mdx:9-150]().

For detailed information on each topic, refer to the corresponding child pages:
- [Logging System](#13.1) — Multi-level logs, session files, custom loggers, and inference debug logs.
- [Metrics and Token Usage](#13.2) — Token/inference tracking, extension metrics accumulator, and operation history.
- [Browserbase Integration and Debugging](#13.3) — Cloud session monitoring, session recordings, multi-region routing, Keep Alive, and reconnection.

Sources:
[packages/docs/v4/configuration/observability.mdx:1-150](),
[packages/docs/v3/references/stagehand.mdx:38-69](),
[packages/docs/v3/configuration/logging.mdx:1-265](),
[packages/docs/v3/configuration/observability.mdx:1-222]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/configuration/browser.mdx](packages/docs/v3/configuration/browser.mdx)
- [packages/docs/v3/configuration/logging.mdx](packages/docs/v3/configuration/logging.mdx)
- [packages/docs/v3/configuration/observability.mdx](packages/docs/v3/configuration/observability.mdx)
- [packages/docs/v3/references/stagehand.mdx](packages/docs/v3/references/stagehand.mdx)
- [packages/evals/logger.ts](packages/evals/logger.ts)

</details>



## Purpose and Scope

The Stagehand logging system provides a multi-level, structured infrastructure for monitoring, debugging, and auditing browser automation workflows. It is designed for high-performance concurrent execution, leveraging `AsyncLocalStorage` to route logs correctly to specific `Stagehand` instances in multi-tenant or concurrent environments [packages/evals/logger.ts:7-11]().

This system integrates with:
- **Pino** — a high-speed structured JSON logger for console and file output [packages/docs/v3/configuration/logging.mdx:138-139]().
- **Custom loggers** — user-provided callbacks to forward logs to external observability or error-tracking platforms such as Sentry, DataDog, or CloudWatch [packages/docs/v3/references/stagehand.mdx:64-68](), [packages/docs/v3/configuration/logging.mdx:222-225]().
- **Session file logging** — detailed per-session logs capturing AI inference events (LLM requests/responses) and Chrome DevTools Protocol (CDP) messages for deep diagnostics [packages/docs/v3/configuration/logging.mdx:55-84]().

Sources:  
[packages/evals/logger.ts:7-11](), [packages/docs/v3/references/stagehand.mdx:64-68](), [packages/docs/v3/configuration/logging.mdx:55-84](), [packages/docs/v3/configuration/logging.mdx:138-139](), [packages/docs/v3/configuration/logging.mdx:222-225]()

---

## LogLine Format and Interfaces

All structured log entries emitted by Stagehand conform to the `LogLine` interface, ensuring consistent machine-readable fields across all transports and consumers [packages/evals/logger.ts:15-16]().

| Field         | Type                              | Description                                                                                 |
|---------------|----------------------------------|---------------------------------------------------------------------------------------------|
| `category`    | `string`                         | Functional area origin (e.g., `"init"`, `"v3"`, `"openai"`, `"locator"`, `"observation"`)  |
| `message`     | `string`                         | Human-readable log message text                                                             |
| `level`       | `0 | 1 | 2`                     | Severity level: <br>0 = Error/Critical <br>1 = Info (default) <br>2 = Debug (verbose)       |
| `timestamp?`  | `string`                         | ISO 8601 timestamp (optional)                                                              |
| `auxiliary?`  | `Record<string, AuxiliaryLogData>` | Additional metadata with typed content (string, integer, float, object)                     |

The `auxiliary` field permits loggers to attach rich contextual telemetry without schema violations [packages/evals/logger.ts:26-26]().

Sources:  
[packages/evals/logger.ts:15-16](), [packages/evals/logger.ts:26-26]()

---

## Logger Architecture and Routing

Stagehand's logging architecture cleanly separates emission logic from routing and transport. Because multiple browser automation sessions may run concurrently within the same Node.js process, logging calls must be isolated per instance.

### Execution Flow and Logger Routing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        InstanceIsolation["Instance-based Log Routing"]
        AsyncRouting["Async Context Propagation"]
    end

    subgraph "CodeEntitySpace"
        SH["Stagehand"]
        Act["act()/extract()/observe()"]
        ALS["AsyncLocalStorage"]
        InstMap["instanceLoggers"]
        LoggerClass["StagehandLogger"]
        PinoWorker["sharedPinoLogger"]
    end

    SH -->|"bindInstanceLogger()"| InstMap
    Act -->|"invokes methods"| ALS
    ALS -->|"resolves context"| InstMap
    InstMap -->|"retrieves"| LoggerClass
    LoggerClass -->|"emits JSON"| PinoWorker
```
Sources:  
[packages/evals/logger.ts:7-11](), [packages/extension/tests/stagehand-legacy-logging.test.ts:38-52]()

- Each `Stagehand` instance registers its logging callback into an instance map.
- When an SDK operation executes, `AsyncLocalStorage` maintains the execution context, ensuring that logs emitted by `StagehandLogger` route exclusively to the invoking instance.
- Logs flow into both the console via Pino and any user-configured custom logger callback.

Sources:  
[packages/evals/logger.ts:7-11](), [packages/extension/tests/stagehand-legacy-logging.test.ts:38-52](), [packages/docs/v3/configuration/logging.mdx:133-220]()

---

### Logger Initialization and Pathways

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigRouting["Configuration and Verbosity Routing"]
        ExternalEmission["External Telemetry Emission"]
    end

    subgraph "CodeEntitySpace"
        Constructor["Stagehand Constructor"]
        OptLogger["V3Options.logger"]
        LoggerInst["StagehandLogger"]
        Config["Logger Config"]
        Verbosity["verbose: 0 | 1 | 2"]
        PinoWorker["sharedPinoLogger"]
        ExternalTarget["Custom Logger Callback"]
        Storage["instanceLoggers Map"]
    end

    Constructor --> Config
    Constructor --> OptLogger
    Constructor --> LoggerInst
    Config --> Verbosity
    LoggerInst --> PinoWorker
    Constructor -->|"bindInstanceLogger()"| Storage
    Storage -->|"route"| ExternalTarget
```
Sources:  
[packages/docs/v3/references/stagehand.mdx:64-68](), [packages/docs/v3/configuration/logging.mdx:133-220]()

- On initialization, `Stagehand` evaluates configuration options such as verbosity level and custom logger hooks [packages/docs/v3/references/stagehand.mdx:64-68]().
- The internal `StagehandLogger` filters messages based on the configured verbosity threshold before passing them to Pino or custom handlers [packages/extension/tests/stagehand-legacy-logging.test.ts:64-81]().

Sources:  
[packages/docs/v3/references/stagehand.mdx:64-68](), [packages/docs/v3/configuration/logging.mdx:133-220](), [packages/extension/tests/stagehand-legacy-logging.test.ts:64-81]()

---

## Session File Logging and Inference Debug Logging

Stagehand supports writing session logs to disk to assist with debugging complex automation steps and inspecting AI reasoning.

### LLM Inference Logging
- Setting `logInferenceToFile` during initialization enables persistence of raw LLM requests and responses [packages/docs/v3/references/stagehand.mdx:64-68]().
- Captures prompt payloads, completion text, and token usage metadata [packages/docs/v3/configuration/logging.mdx:55-84]().

### Session Log Files
Each session directory contains specialized trace files:

| File Name         | Description                                                                                 |
|-------------------|---------------------------------------------------------------------------------------------|
| `stagehand.log`   | General operational log containing SDK lifecycle events and structured JSON log lines      |
| `llm_events.log`  | Chronological history of LLM interactions, prompts, completions, and token counts           |
| `cdp_events.log`  | Raw Chrome DevTools Protocol traffic recording communication between SDK and browser        |

Sources:  
[packages/docs/v3/references/stagehand.mdx:64-68](), [packages/docs/v3/configuration/logging.mdx:55-84]()

---

## EvalLogger and Verbosity Level Mapping

### EvalLogger Implementation
The `EvalLogger` class manages log lines during evaluation suites (`packages/evals/logger.ts:67-143()`):
- Collects structured `LogLine` items in memory [packages/evals/logger.ts:25-53]().
- Exposes methods like `log()`, `error()`, and `warn()` to record execution state [packages/evals/logger.ts:92-121]().
- Provides retrieval methods such as `getLogs()` filtered by maximum severity level [packages/evals/logger.ts:128-131]().

### Verbosity and Level Mapping

| Stagehand Level | Corresponding Pino Level | Usage                                  |
|-----------------|-------------------------|---------------------------------------|
| `0`             | `error`                 | Critical errors and exceptions         |
| `1`             | `info`                  | Standard operational progress (default) [packages/extension/tests/stagehand-legacy-logging.test.ts:64-81]() |
| `2`             | `debug`                 | Verbose diagnostics and tracing [packages/extension/tests/stagehand-legacy-logging.test.ts:39-40]() |

Sources:  
[packages/evals/logger.ts:67-143](), [packages/extension/tests/stagehand-legacy-logging.test.ts:39-81](), [packages/docs/v3/configuration/logging.mdx:59-129]()

---

## Summary Diagram: Natural Language Logging Concepts to Code Entities

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    LevelDef["Logging Levels and Severity"]
    SessionLogs["Persistent Session Files"]
    CustomLogger["External Telemetry Hook"]
  end

  subgraph "CodeEntitySpace"
    LogLineDef["interface LogLine"]
    StagehandLogger["class StagehandLogger"]
    EvalLoggerClass["class EvalLogger"]
    PinoWorker["sharedPinoLogger"]
    InstanceMap["instanceLoggers Map"]
  end

  LevelDef --> LogLineDef
  SessionLogs --> StagehandLogger
  CustomLogger --> StagehandLogger
  EvalLoggerClass -->|uses| LogLineDef
  StagehandLogger --> PinoWorker
  InstanceMap --> StagehandLogger
```
Sources:  
[packages/evals/logger.ts:7-140](), [packages/docs/v3/configuration/logging.mdx:59-220]()

---

# Page: Metrics and Token Usage

# Metrics and Token Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/configuration/observability.mdx](packages/docs/v4/configuration/observability.mdx)
- [packages/evals/scripts/publish-braintrust-ui-data.ts](packages/evals/scripts/publish-braintrust-ui-data.ts)
- [packages/extension/clients/rpcClient.ts](packages/extension/clients/rpcClient.ts)
- [packages/extension/controllers/stagehandController.ts](packages/extension/controllers/stagehandController.ts)
- [packages/extension/metrics.ts](packages/extension/metrics.ts)
- [packages/extension/runtimeState.ts](packages/extension/runtimeState.ts)
- [packages/extension/tests/metrics.test.ts](packages/extension/tests/metrics.test.ts)
- [packages/extension/tests/rpc-client.test.ts](packages/extension/tests/rpc-client.test.ts)
- [packages/extension/tests/rpc-router.test.ts](packages/extension/tests/rpc-router.test.ts)
- [packages/extension/tests/runtime-state.test.ts](packages/extension/tests/runtime-state.test.ts)
- [packages/extension/tests/stagehand-tracing.test.ts](packages/extension/tests/stagehand-tracing.test.ts)
- [packages/extension/tracing.ts](packages/extension/tracing.ts)

</details>



This page documents the internal architecture and implementation of Stagehand's observability layer, focusing on token consumption tracking, inference latency measurement via `StagehandMetricsAccumulator`, operation history, and OpenTelemetry tracing across the extension runtime.

---

## Purpose and Scope

Stagehand tracks resource consumption across all LLM-driven browser automation primitives (`act`, `extract`, `observe`). This page covers the mechanics of token and latency accumulation, the internal state machine of the `StagehandMetricsAccumulator`, JSON-RPC metric endpoints (`stagehand.metrics`), and distributed tracing integration in the extension runtime.

Sources:
[packages/extension/controllers/stagehandController.ts:153-156]()  
[packages/extension/metrics.ts:31-73]()

---

## 1. Token and Inference Tracking Architecture

Stagehand automatically accumulates token counts and timing metrics whenever an operation invokes an LLM provider. Within the extension controller, methods such as `act`, `extract`, and `observe` intercept the model response, extract its usage statistics (`StagehandResultUsage`), and commit them to the runtime's metrics accumulator [packages/extension/controllers/stagehandController.ts:64-152]().

Clients can query these aggregated counters remotely by dispatching the `stagehand.metrics` JSON-RPC request. The controller handles this request by calling `runtime.metrics.snapshot()` and returning an immutable data structure containing per-method breakdown statistics as well as global totals [packages/extension/controllers/stagehandController.ts:153-156]().

### Natural Language Space to Code Entity Space: Metrics Recording Flow

```mermaid
graph TD
    UserPrompt["NaturalLanguagePromptRequest"] -->|invokes| ActService["actService.act()"]
    ActService -->|returns| ResultUsage["StagehandResultUsage"]
    ResultUsage -->|passed to| Accumulator["StagehandMetricsAccumulator.record()"]
    Accumulator -->|updates| MetricsState["StagehandMetrics"]
    MetricsState -->|queried by| Controller["stagehandController.ts"]
```
*Figure 1: Natural language execution bridging to `StagehandMetricsAccumulator` and `stagehandController.ts`.*

Sources:  
[packages/extension/controllers/stagehandController.ts:64-92]()  
[packages/extension/metrics.ts:31-72]()

---

## 2. The Extension Metrics Accumulator

The core entity responsible for tracking inference usage is `StagehandMetricsAccumulator`, defined in `packages/extension/metrics.ts`. It maintains a private `values` object initialized to zero [packages/extension/metrics.ts:31-33]().

### Key Methods in `StagehandMetricsAccumulator`

- **`record(method: StagehandMetricMethod, usage: StagehandResultUsage): void`**: Updates method-specific prompt, completion, reasoning, cached input tokens, and inference time milliseconds, while simultaneously updating global totals [packages/extension/metrics.ts:34-64]().
- **`snapshot(): StagehandMetrics`**: Returns a detached, shallow-copied clone of the accumulated metrics, ensuring read-only safety for callers [packages/extension/metrics.ts:66-68]().
- **`reset(): void`**: Clears all counters back to zero when initializing or resetting a Stagehand session [packages/extension/metrics.ts:70-72]().

### Metrics Schema Fields

| Metric Field                 | Type   | Description                                      |
|------------------------------|--------|--------------------------------------------------|
| actPromptTokens              | number | Input prompt tokens for `act` operations         |
| actCompletionTokens          | number | Output completion tokens for `act`               |
| actReasoningTokens           | number | Reasoning/thought tokens for `act`               |
| actCachedInputTokens         | number | Cached prompt tokens for `act`                   |
| actInferenceTimeMs           | number | Model inference latency for `act` (ms)           |
| extractPromptTokens          | number | Input prompt tokens for `extract` operations     |
| extractCompletionTokens      | number | Output completion tokens for `extract`           |
| extractReasoningTokens       | number | Reasoning tokens for `extract`                   |
| extractCachedInputTokens     | number | Cached prompt tokens for `extract`               |
| extractInferenceTimeMs       | number | Model inference latency for `extract` (ms)       |
| observePromptTokens          | number | Input prompt tokens for `observe` operations     |
| observeCompletionTokens      | number | Output completion tokens for `observe`           |
| observeReasoningTokens       | number | Reasoning tokens for `observe`                   |
| observeCachedInputTokens     | number | Cached prompt tokens for `observe`               |
| observeInferenceTimeMs       | number | Model inference latency for `observe` (ms)       |
| totalPromptTokens            | number | Aggregate prompt tokens across all methods       |
| totalCompletionTokens        | number | Aggregate completion tokens across all methods   |
| totalReasoningTokens         | number | Aggregate reasoning tokens across all methods    |
| totalCachedInputTokens       | number | Aggregate cached input tokens across all methods |
| totalInferenceTimeMs         | number | Aggregate inference duration across all methods  |

### Metrics Class Relationship Diagram

```mermaid
classDiagram
    class StagehandRuntime {
        +metrics StagehandMetricsAccumulator
    }
    class StagehandMetricsAccumulator {
        -values: StagehandMetrics
        +record(method, usage) void
        +snapshot() StagehandMetrics
        +reset() void
    }
    class StagehandMetrics {
        +number actPromptTokens
        +number actCompletionTokens
        +number actReasoningTokens
        +number actCachedInputTokens
        +number actInferenceTimeMs
        +number extractPromptTokens
        +number extractCompletionTokens
        +number extractReasoningTokens
        +number extractCachedInputTokens
        +number extractInferenceTimeMs
        +number observePromptTokens
        +number observeCompletionTokens
        +number observeReasoningTokens
        +number observeCachedInputTokens
        +number observeInferenceTimeMs
        +number totalPromptTokens
        +number totalCompletionTokens
        +number totalReasoningTokens
        +number totalCachedInputTokens
        +number totalInferenceTimeMs
    }
    class StagehandResultUsage {
        +number inputTokens
        +number outputTokens
        +number reasoningTokens
        +number cachedInputTokens
        +number inferenceTimeMs
    }

    StagehandRuntime --> StagehandMetricsAccumulator : "has"
    StagehandMetricsAccumulator ..> StagehandMetrics : "aggregates"
    StagehandMetricsAccumulator ..> StagehandResultUsage : "records"
```
*Figure 2: Class diagram illustrating `StagehandMetricsAccumulator` and related types.*

Sources:  
[packages/extension/metrics.ts:1-73]()  
[packages/extension/controllers/stagehandController.ts:43-166]()

---

## 3. Tracing and Telemetry Integration

In addition to programmatic metric accumulation, Stagehand captures execution traces using OpenTelemetry within the extension service worker runtime (`packages/extension/tracing.ts`) [packages/extension/tracing.ts:50-86]().

When requests such as `stagehand.metrics` are processed through the JSON-RPC router (`packages/extension/rpcRouter.ts`), server spans are automatically created [packages/extension/tests/rpc-router.test.ts:29-54](). Tracing infrastructure propagates W3C trace contexts across the protocol boundary [packages/extension/tests/rpc-router.test.ts:58-91](), and finishes spans through a `BatchSpanProcessor` connected to an OTLP trace exporter [packages/extension/tracing.ts:159-177]().

### Natural Language Space to Code Entity Space: Tracing Flow

```mermaid
graph TD
    JSONRPCRequest["JSONRPCRequest: stagehand.metrics"] -->|handled by| RPCRouter["RPCRouter"]
    RPCRouter -->|starts span| Tracer["WebTracerProvider"]
    Tracer -->|creates span| ServerSpan["Span: stagehand.metrics"]
    ServerSpan -->|batched by| SpanProcessor["BatchSpanProcessor"]
    SpanProcessor -->|exported via| Exporter["OTLPTraceExporter"]
```
*Figure 3: Distributed tracing propagation for RPC requests in the extension runtime.*

Sources:  
[packages/extension/tests/rpc-router.test.ts:29-56]()  
[packages/extension/tracing.ts:50-86]()  
[packages/extension/tracing.ts:159-177]()

---

## 4. Operation History and Metadata

Individual operations (`act`, `extract`, `observe`) return detailed execution metadata wrapped inside their respective result objects. Specifically, `metadata.usage` captures the precise token consumption and inference latency incurred by that discrete interaction [packages/extension/controllers/stagehandController.ts:64-152](). 

This granular per-call metadata enables:
- Step-by-step cost allocation.
- Detailed debugging of slow or token-heavy prompts.
- Correlation of specific execution trajectories with distributed OpenTelemetry traces.

Sources:  
[packages/extension/controllers/stagehandController.ts:64-166]()  
[packages/extension/metrics.ts:1-73]()

---

# Page: Browserbase Integration and Debugging

# Browserbase Integration and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/README.md](packages/docs/README.md)
- [packages/docs/docs.json](packages/docs/docs.json)
- [packages/docs/tests/v3-openapi.test.ts](packages/docs/tests/v3-openapi.test.ts)
- [packages/docs/v3/openapi.json](packages/docs/v3/openapi.json)
- [packages/docs/v4/add-ons/fetch.mdx](packages/docs/v4/add-ons/fetch.mdx)
- [packages/docs/v4/add-ons/search.mdx](packages/docs/v4/add-ons/search.mdx)
- [packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx](packages/docs/v4/integrations/agent-frameworks/claude-cua-toolset-quickstart.mdx)
- [packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx](packages/docs/v4/integrations/agent-frameworks/deep-agents.mdx)
- [packages/docs/v4/integrations/agent-frameworks/overview.mdx](packages/docs/v4/integrations/agent-frameworks/overview.mdx)
- [packages/docs/v4/integrations/applications/stripe.mdx](packages/docs/v4/integrations/applications/stripe.mdx)
- [packages/docs/v4/integrations/overview.mdx](packages/docs/v4/integrations/overview.mdx)
- [packages/sdk-go/browserbase_client_test.go](packages/sdk-go/browserbase_client_test.go)
- [packages/sdk-go/browserbase_session.go](packages/sdk-go/browserbase_session.go)
- [packages/sdk-go/browserbase_session_test.go](packages/sdk-go/browserbase_session_test.go)
- [packages/sdk-python/src/stagehand/_sdk_identity.py](packages/sdk-python/src/stagehand/_sdk_identity.py)
- [packages/sdk-python/src/stagehand/browserbase_session.py](packages/sdk-python/src/stagehand/browserbase_session.py)
- [packages/sdk-python/src/stagehand/stagehand.py](packages/sdk-python/src/stagehand/stagehand.py)
- [packages/sdk-python/tests/test_browserbase_session.py](packages/sdk-python/tests/test_browserbase_session.py)
- [packages/sdk-python/tests/test_sdk_identity.py](packages/sdk-python/tests/test_sdk_identity.py)
- [packages/sdk-ts/src/browser/browserbaseSession.ts](packages/sdk-ts/src/browser/browserbaseSession.ts)
- [packages/sdk-ts/src/sdkIdentity.ts](packages/sdk-ts/src/sdkIdentity.ts)
- [packages/sdk-ts/tests/browser/browserbaseSession.test.ts](packages/sdk-ts/tests/browser/browserbaseSession.test.ts)

</details>



This page details Browserbase-specific features in Stagehand v4, covering cloud session management, debug URLs, session replay, live view, Keep Alive, Verified Identity, multi-region routing, and session reconnection across the TypeScript, Python, and Go SDKs.

---

## Introduction to Browserbase Integration

Browserbase integration enables Stagehand to execute browser automation tasks on managed cloud infrastructure rather than local hardware. The SDK handles session creation, browser extension injection, and multi-region routing.

**Core Components:**
- `_BrowserbaseAPI`: `[packages/sdk-python/src/stagehand/browserbase_session.py:66-85]()` — Protocol interface defining asynchronous Browserbase API operations in Python.
- `_OfficialBrowserbaseAPI`: `[packages/sdk-python/src/stagehand/browserbase_session.py:87-157]()` — Official implementation wrapping the Python Browserbase SDK.
- `_BrowserbaseSessionConnection`: `[packages/sdk-python/src/stagehand/browserbase_session.py:159-168]()` — Represents an active cloud session connection with cleanup callbacks.

Sources: `[packages/sdk-python/src/stagehand/browserbase_session.py:66-168]()`

---

## Session Management and Lifecycle

Stagehand manages cloud browser sessions through explicit creation, extension injection, and teardown workflows. When launching a session, the SDK archives and uploads the Stagehand runtime extension, instantiates the remote browser, and opens a CDP WebSocket connection.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLStart["Launch Cloud Browser Session"]
    end
    subgraph CodeEntitySpace
        API["_BrowserbaseAPI.create_session()"]
        Ext["_OfficialBrowserbaseAPI.upload_extension()"]
        Client["_OwnedBrowserbaseSession"]
    end
    NLStart --> Ext
    Ext --> API
    API --> Client
```
*Diagram 1: Bridging natural language session creation to internal API and extension classes.*

Sources: `[packages/sdk-python/src/stagehand/browserbase_session.py:114-140]`, `[packages/sdk-ts/tests/browser/browserbaseSession.test.ts:13-57]()`

---

## Debug URLs, Session Replay, and Live View

Upon successful initialization (`stagehand.init()`), the SDK returns session identifiers and diagnostic URLs:
- **`debugUrl`**: A Chrome DevTools Protocol inspector URL used for live debugging and human-in-the-loop observation.
- **`sessionUrl`**: The Browserbase dashboard URL pointing to full session recordings and network logs.
- **`sessionId`**: Unique identifier for the remote session instance.

Sources: `[packages/sdk-ts/tests/browser/browserbaseSession.test.ts:13-48]()`

---

## Keep Alive and Verified Identity

Advanced features can be configured via `browserbaseSessionCreateParams`:
- **Keep Alive**: Setting `keepAlive: true` prevents automatic session teardown when the client disconnects, enabling subsequent re-connections (`[packages/sdk-python/tests/test_browserbase_session.py:133]()`).
- **Verified Identity & Stealth**: Setting `advanced_stealth: true` and configuring browser fingerprinting parameters (such as `BrowserbaseFingerprint`) helps bypass bot protection systems (`[packages/sdk-python/tests/test_browserbase_session.py:112-127]()`).

Sources: `[packages/sdk-python/tests/test_browserbase_session.py:112-133]()`, `[packages/sdk-ts/src/browser/browserbaseSession.ts:1-100]()`

---

## Multi-Region Routing

Stagehand supports global multi-region deployments to optimize latency and meet data residency requirements. The SDK routes API requests to specific regional endpoints based on the session's configured region (`[packages/sdk-python/src/stagehand/browserbase_session.py:9-9]()`):

| Region | Description / Endpoint Routing |
| --- | --- |
| **us-west-2** (Default) | US West (Oregon) managed cloud infrastructure |
| **us-east-1** | US East (Northern Virginia) deployment |
| **eu-central-1** | Europe Central (Frankfurt) deployment |
| **ap-southeast-1** | Asia Pacific (Singapore) deployment |

Sources: `[packages/sdk-python/src/stagehand/browserbase_session.py:9-10]()`, `[packages/sdk-python/tests/test_browserbase_session.py:156-156]()`

---

## Session Reconnection and Persistence

Users can reconnect to an existing, running session by referencing its unique session identifier without spinning up a new browser instance (`[packages/sdk-ts/tests/browser/browserbaseSession.test.ts:108-138]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLReconnect["Reconnect to Existing Session ID"]
    end
    subgraph CodeEntitySpace
        ConnectMethod["connectSession()"]
        RetrieveAPI["_BrowserbaseAPI.retrieve_session()"]
        ConnInstance["_BrowserbaseSessionConnection"]
    end
    NLReconnect --> ConnectMethod
    ConnectMethod --> RetrieveAPI
    RetrieveAPI --> ConnInstance
```
*Diagram 2: Bridging session reconnection requests to underlying retrieval and connection entities.*

Sources: `[packages/sdk-ts/tests/browser/browserbaseSession.test.ts:108-138]()`, `[packages/sdk-python/src/stagehand/browserbase_session.py:141-151]()`

---

# Page: Best Practices and Patterns

# Best Practices and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v4/best-practices/cost-optimization.mdx](packages/docs/v4/best-practices/cost-optimization.mdx)
- [packages/docs/v4/best-practices/deployments.mdx](packages/docs/v4/best-practices/deployments.mdx)
- [packages/docs/v4/configuration/models.mdx](packages/docs/v4/configuration/models.mdx)
- [packages/docs/v4/first-steps/ai-rules.mdx](packages/docs/v4/first-steps/ai-rules.mdx)
- [packages/docs/v4/first-steps/installation.mdx](packages/docs/v4/first-steps/installation.mdx)
- [packages/docs/v4/first-steps/introduction.mdx](packages/docs/v4/first-steps/introduction.mdx)
- [packages/docs/v4/first-steps/quickstart.mdx](packages/docs/v4/first-steps/quickstart.mdx)
- [packages/docs/v4/migrations/playwright.mdx](packages/docs/v4/migrations/playwright.mdx)

</details>



This wiki page provides high-level guidance on effective patterns for using Stagehand v4 to build reliable, maintainable browser automations. It covers strategic primitive selection, caching and deterministic workflows, model selection guidelines, and cloud deployment architectures.

As a PARENT page, this document provides a high-level overview. For deep technical details, refer to the child pages:
- **When to Use Each Operation** — Choosing between `act()`, `extract()`, `observe()`, and deterministic page methods. For details, see [When to Use Each Operation](#14.1).
- **Building Deterministic Workflows** — Caching, observe+act, mixing deterministic APIs with AI primitives; cost/speed optimization and prompting. For details, see [Building Deterministic Workflows](#14.2).
- **Model Selection Guidelines** — Model choice balancing cost, speed, accuracy; Model Gateway vs explicit selection. For details, see [Model Selection Guidelines](#14.3).
- **Deployment Patterns** — Deployment patterns: Vercel Functions, cloud deployment, multi-tab workflows, user data persistence, production security. For details, see [Deployment Patterns](#14.4).

---

## Core Primitive Selection

Stagehand v4 exposes core AI-driven methods through the `Stagehand` class: `act()`, `extract()`, and `observe()` [packages/docs/v4/first-steps/ai-rules.mdx:93-105](). Choosing the right primitive is critical for creating resilient automations. Instead of autonomous agent loops, v4 encourages developers to compose these AI primitives with deterministic browser logic for predictable control flow [packages/docs/v4/first-steps/ai-rules.mdx:105-105]().

### Diagram: Natural Language Space to Code Entity Space: Core Primitives
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["SemanticActionInstruction"]
        NL2["StructuredDataExtractionPrompt"]
        NL3["ElementDiscoveryQuery"]
    end

    subgraph "CodeEntitySpace"
        ActMethod["Stagehand.act()"]
        ExtractMethod["Stagehand.extract()"]
        ObserveMethod["Stagehand.observe()"]
        ModelGateway["Model Gateway"]
    end

    NL1 --> ActMethod
    NL2 --> ExtractMethod
    NL3 --> ObserveMethod

    ActMethod --> ModelGateway
    ExtractMethod --> ModelGateway
    ObserveMethod --> ModelGateway
```
Sources: [packages/docs/v4/first-steps/ai-rules.mdx:93-105]()

For a deep dive into these decision criteria, see **When to Use Each Operation** (#14.1).

---

## Determinism and Performance

A core design philosophy of Stagehand is to transform non-deterministic AI-driven steps into deterministic, repeatable, and cacheable workflows. This is achieved through server-side caching and deterministic replay patterns that improve performance and cost-effectiveness [packages/docs/v4/best-practices/cost-optimization.mdx:127-129]().

### Diagram: Natural Language Space to Code Entity Space: Execution Flow
```mermaid
sequenceDiagram
    participant UserCode as "UserScriptCode"
    participant StagehandSDK as "Stagehand.act()"
    participant BrowserbaseAPI as "BrowserbaseCache"
    participant BrowserRuntime as "UnderstudyCDPRouter"

    UserCode->>StagehandSDK: act("click the login button")
    StagehandSDK->>BrowserbaseAPI: Request act() with cache key
    alt Cache Hit
        BrowserbaseAPI-->>StagehandSDK: ActResult (Cached Action)
        StagehandSDK->>BrowserRuntime: Execute Action via JSON-RPC
    else Cache Miss
        BrowserbaseAPI->>BrowserbaseAPI: Model Gateway Inference
        BrowserbaseAPI-->>StagehandSDK: ActResult (Fresh Inference)
        StagehandSDK->>BrowserRuntime: Execute Action via JSON-RPC
    end
```
Sources: [packages/docs/v4/best-practices/cost-optimization.mdx:127-129]()

For more detailed strategies and examples, see **Building Deterministic Workflows** (#14.2).

---

## Model Selection Guidelines

Stagehand v4 introduces the **Model Gateway**, a server-side model routing system that simplifies LLM provider management and enables automatic model picking for each operation [packages/docs/v4/configuration/models.mdx:7-14](). By omitting the `model` configuration in `Stagehand.create()`, all operations route through Model Gateway, which selects the most appropriate model per call [packages/docs/v4/configuration/models.mdx:7-14]().

When you require specific model features or provider control, you can explicitly configure your desired model and supply its API key to bypass the gateway [packages/docs/v4/configuration/models.mdx:13-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:17-38]().

For model evaluation, accuracy benchmarks, and detailed configuration syntax, see **Model Selection Guidelines** (#14.3).

Sources: [packages/docs/v4/configuration/models.mdx:7-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:17-38]()

---

## Deployment Patterns

Stagehand supports flexible deployment modes adapted to developer needs and production security requirements, including serverless cloud functions and Browserbase-hosted sessions [packages/docs/v4/best-practices/deployments.mdx:6-14](). Browserbase recommends deploying Stagehand as a Browserbase Function, running next to its browser session while reading encrypted API keys from project secrets [packages/docs/v4/best-practices/deployments.mdx:6-7](). Alternatively, automations can run within serverless environments like Vercel Functions by securing public endpoints with authorization headers [packages/docs/v4/best-practices/deployments.mdx:180-186]().

For more examples, troubleshooting guidance, and integration patterns, see **Deployment Patterns** (#14.4).

Sources: [packages/docs/v4/best-practices/deployments.mdx:6-14,180-186]()

---

### Diagram: Connecting Natural Language to Code Primitives and Deployment
```mermaid
graph LR
    NL["NaturalLanguageInstructions"]

    subgraph "CodeEntitySpace"
      SH1["Stagehand.act()"]
      SH2["Stagehand.extract()"]
      SH3["Stagehand.observe()"]
      SH4["page.locator()"]
      SGW["ModelGateway"]
      Cache["ServerSideCache"]
      Deploy["DeploymentPatterns"]
    end

    NL --> SH1 & SH2 & SH3
    SH1 & SH2 & SH3 --> SGW
    SGW --> Cache
    SH4 --> Cache
    Deploy --> SH1 & SH2 & SH3 & SH4
```
Sources: [packages/docs/v4/first-steps/ai-rules.mdx:93-105](), [packages/docs/v4/configuration/models.mdx:7-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:127-129]()

---

## Summary

This page introduces essential best practices for using Stagehand v4 effectively:

- Select core AI-driven operations (`act()`, `extract()`, `observe()`) appropriately, combining them with deterministic page methods (`locator`) for reliability.
- Leverage server-side caching and the observe-act pattern to build deterministic, cost-efficient workflows.
- Use Model Gateway for seamless model selection and fall back to explicit configuration when necessary.
- Deploy Stagehand using Browserbase Functions or serverless platforms with proper security and secrets management.

Refer to the linked child pages for deeper technical detail on each topic.

Sources: [packages/docs/v4/first-steps/ai-rules.mdx:93-105](), [packages/docs/v4/configuration/models.mdx:7-14](), [packages/docs/v4/best-practices/cost-optimization.mdx:127-129](), [packages/docs/v4/best-practices/deployments.mdx:6-14]()

---

# Page: When to Use Each Operation

# When to Use Each Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/best-practices/user-data.mdx](packages/docs/v2/best-practices/user-data.mdx)
- [packages/docs/v3/basics/act.mdx](packages/docs/v3/basics/act.mdx)
- [packages/docs/v3/basics/extract.mdx](packages/docs/v3/basics/extract.mdx)
- [packages/docs/v3/basics/observe.mdx](packages/docs/v3/basics/observe.mdx)
- [packages/docs/v3/best-practices/caching.mdx](packages/docs/v3/best-practices/caching.mdx)
- [packages/docs/v3/best-practices/cost-optimization.mdx](packages/docs/v3/best-practices/cost-optimization.mdx)
- [packages/docs/v3/best-practices/deterministic-agent.mdx](packages/docs/v3/best-practices/deterministic-agent.mdx)
- [packages/docs/v3/references/act.mdx](packages/docs/v3/references/act.mdx)
- [packages/docs/v3/references/extract.mdx](packages/docs/v3/references/extract.mdx)
- [packages/docs/v3/references/observe.mdx](packages/docs/v3/references/observe.mdx)
- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)

</details>



## Purpose and Scope

This page provides technical guidance for choosing between Stagehand's core operations: `act()`, `extract()`, `observe()`, and direct deterministic page methods such as `page.goto()` or `page.evaluate()`. Each operation fits different use cases, balancing control granularity, runtime performance, reliability, and LLM token usage.

Stagehand v4's design integrates conventional browser automation APIs with AI-driven semantic operations (`act`, `extract`, `observe`), empowering developers to select the most appropriate primitive per automation step to optimize script determinism and efficiency `[packages/docs/v4/basics/act.mdx:6-33]`, `[packages/docs/v4/basics/extract.mdx:6-48]`.

---

## Operation Overview

Stagehand's operations lie along a continuum from deterministic browser control to high-level AI-primed interaction. The core operations and their trade-offs are summarized below:

| Operation     | Purpose                      | Control Level      | Execution Speed         | Primary Use Case                                                 |
|---------------|------------------------------|--------------------|-------------------------|-----------------------------------------------------------------|
| `act()`       | Execute single semantic action | High (semantic intent) | Fast (with LLM caching)  | Perform UI interactions using natural language, avoiding brittle selectors `[packages/docs/v4/basics/act.mdx:30-33]` |
| `extract()`   | Extract structured data       | High (structured)   | Fast (with LLM caching)  | Scrape well-defined data adhering to strict schemas `[packages/docs/v4/basics/extract.mdx:47-49]`      |
| `observe()`   | Discover actionable elements  | Medium (exploratory) | Fast (with LLM caching)  | Identify UI elements or plan workflows without immediate action `[packages/docs/v4/basics/observe.mdx:30-32]` |
| `page.*`      | Deterministic page operations | Maximum determinism | Fastest (no LLM involved) | Navigation, DOM querying, and JavaScript evaluation where selectors are stable `[packages/docs/v4/migrations/v3.mdx:65-66]`  |

**Key Notes:**
- `act()`, `extract()`, and `observe()` use natural language instructions hashed into cache keys with page content snapshots.
- Deterministic `page.*` methods rely on explicit selectors and known stable page states, with zero LLM cost or inference.
- Server-side caching on Browserbase optimizes AI primitive calls by eliminating redundant model inferences `[packages/docs/v4/best-practices/caching.mdx:6-18]`.  
- The design embraces a **"Code Mode"** paradigm, composing deterministic and semantic steps to balance reliability and cost `[packages/docs/v4/migrations/browser-use.mdx:26-28]`.

Sources:  
`[packages/docs/v4/basics/act.mdx:30-33]`,  
`[packages/docs/v4/basics/extract.mdx:47-49]`,  
`[packages/docs/v4/basics/observe.mdx:30-32]`,  
`[packages/docs/v4/migrations/browser-use.mdx:26-28]`,  
`[packages/docs/v4/migrations/v3.mdx:20-22]`,  
`[packages/docs/v4/migrations/v3.mdx:65-66]`,  
`[packages/docs/v4/best-practices/caching.mdx:6-18]`

---

## Decision Framework

### Operation Selection Decision Flow

The following decision flow illustrates how to choose the appropriate operation based on the nature of the automation task:

Title: "Operation Selection Decision Flow"
```mermaid
graph TD
    Start["Start: Automation Task"] --> Q1{"Is it navigation or<br/>simple JS evaluation?"}

    Q1 -- "Yes" --> UseDirect["Use page.goto(), page.evaluate(), etc."]
    Q1 -- "No" --> Q2{"Need structured data<br/>extraction?"}

    Q2 -- "Yes" --> UseExtract["Use extract()"]
    Q2 -- "No" --> Q3{"Know the semantic<br/>action to take?"}

    Q3 -- "Yes" --> UseAct["Use act()"]
    Q3 -- "No, need to discover<br/>interactable elements" --> UseObserve["Use observe()<br/>then act()"]

    subgraph AI_Primitives ["AI Primitives (LLM Powered)"]
        UseExtract
        UseAct
        UseObserve
    end
```

This flow operationalizes the guideline to select the primitive matching the task's semantic intent and data needs. Deterministic page methods are preferred when the action is simple or has stable selectors.

Sources:  
`[packages/docs/v4/basics/act.mdx:52-81]`,  
`[packages/docs/v4/basics/extract.mdx:61-115]`,  
`[packages/docs/v4/basics/observe.mdx:50-97]`

---

## Detailed Operation Guidelines

### Use `act()` When:

- You have a clear, atomic action instruction such as `"click the login button"` or `"type 'foo@example.com' into the email field"` `[packages/docs/v4/basics/act.mdx:60-61]`.
- You want to build robust, stepwise automation that tolerates page changes using runtime self-healing and cached inference results `[packages/docs/v4/basics/act.mdx:43-45]`.
- You intend to replay an explicit, deterministic `Action` object previously discovered by `observe()` to avoid unnecessary LLM calls `[packages/docs/v4/basics/act.mdx:31-33]`.
- You want to keep your script readable and semantically clear by expressing instructions in natural language rather than brittle selectors `[packages/docs/v4/basics/act.mdx:34-48]`.
- You want to secure sensitive inputs via the variables feature to avoid logging secrets, while maintaining cache reuse `[packages/docs/v4/best-practices/prompting-best-practices.mdx:210-224]`.

**Runtime Details:**

- Returns an `ActResult` data structure with detailed action outcomes, executed selectors, cached inference metadata, and server cache status `[packages/docs/v4/basics/act.mdx:107-137]`.
- Supports optional targeting with page or frame context.
- Supports robust self-healing fallbacks when selectors fail.

Sources:  
`[packages/docs/v4/basics/act.mdx:30-49]`,  
`[packages/docs/v4/best-practices/prompting-best-practices.mdx:210-224]`

---

### Use `extract()` When:

- You need to obtain **structured data** from the page in a typed and validated format, using schemas (TypeScript `Zod`, Python `Pydantic`, Go structs) `[packages/docs/v4/basics/extract.mdx:47-49]`.
- You want to convert unstructured HTML page content into strongly typed models to facilitate further processing `[packages/docs/v4/basics/extract.mdx:145-207]`.
- You want the reliability of schema validation at runtime, ensuring your extraction results conform to expected types and structures `[packages/docs/v4/basics/extract.mdx:47-49]`.
- You want to efficiently extract primitives such as URLs or numbers, benefiting from schema-level constraints (`z.url()`, etc.) to improve accuracy `[packages/docs/v4/basics/extract.mdx:326-330]`.
- You want to benefit from server-side caching of extraction results to avoid repeated LLM token costs `[packages/docs/v4/best-practices/caching.mdx:10-18]`.
  
**Runtime Details:**

- Returns an extraction result with `data` containing the validated output object and `metadata` with cache and action telemetry `[packages/docs/v4/basics/extract.mdx:61-63]`.
- The schema-driven approach enforces type safety across all supported SDK languages.
- Supports timeout and screenshot options for resilient extraction workflows.

Sources:  
`[packages/docs/v4/basics/extract.mdx:47-49]`,  
`[packages/docs/v4/basics/extract.mdx:61-63]`,  
`[packages/docs/v4/basics/extract.mdx:145-207]`,  
`[packages/docs/v4/best-practices/caching.mdx:10-18]`

---

### Use `observe()` When:

- You want to **discover** actionable elements on a page without performing an immediate action, e.g., `"find the login button"` or `"find all input fields"` `[packages/docs/v4/basics/observe.mdx:30-32]`.
- You want to explore an unfamiliar or dynamic page, mapping out potential interactions by retrieving a list of precise `Action` objects `[packages/docs/v4/basics/observe.mdx:39-41]`.
- You want to implement the **observe+act** pattern, whereby you **cache** discovered actions and replay them deterministically with `act()` in subsequent runs to minimize inference usage `[packages/docs/v4/basics/observe.mdx:117-131]`.
- You want to validate elements' presence, properties, or state before performing potentially critical operations `[packages/docs/v4/basics/observe.mdx:39-41]`.
- You want to take advantage of built-in iFrame and shadow DOM support without additional configuration `[packages/docs/v4/basics/observe.mdx:99-101]`.
  
**Runtime Details:**

- Returns a list of `Action` objects with attributes: `selector`, `description`, `method`, and `arguments`. These are ready to be passed into `act()` for deterministic execution `[packages/docs/v4/basics/observe.mdx:117-131]`.
- Improves robustness of workflows by externalizing UI discovery from action execution.

Sources:  
`[packages/docs/v4/basics/observe.mdx:30-41]`

---

### Use Deterministic `page.*` Methods When:

- Your automation step requires **stable selectors** or **direct DOM references**, e.g., `page.goto(url)`, `page.locator(selector).click()`, or `page.evaluate(js)` `[packages/docs/v4/migrations/v3.mdx:65-66]`.
- You want **maximum speed** and zero LLM cost, as these operations happen synchronously without token usage.
- The UI interactions or data extraction can be done with **unambiguous locators** and straightforward script commands.
- You want to build **hybrid workflows**, explicitly mixing deterministic API calls with AI primitives (`act`/`extract`) for steps that need semantic understanding `[packages/docs/v4/migrations/v3.mdx:20-22]`.
  
Using these APIs avoids any inference or caching overhead and should be favored when stable page structure exists.

Sources:  
`[packages/docs/v4/migrations/v3.mdx:65-66]`,  
`[packages/docs/v4/migrations/v3.mdx:20-22]`

---

## Caching and Performance Architecture

Stagehand v4 incorporates managed server-side caching to eliminate redundant LLM inferences for `act()`, `observe()`, and `extract()` operations. This caching is central to efficient automations and cost containment.

### Caching Data Flow and Resolution

Title: "Caching Data Flow and Resolution"
```mermaid
sequenceDiagram
    participant SDK as "SDK (TS/Python/Go)"
    participant Stagehand as "Stagehand SDK"
    participant API as "Browserbase API"
    participant LLM as "LLM Provider"

    SDK->>Stagehand: Call act()/extract()/observe() with instruction
    Stagehand->>API: Send request including page snapshot and options
    API->>API: Check Redis server-side cache for match
    alt Cache Hit
        API-->>Stagehand: Return cached result immediately (no token use)
    else Cache Miss
        API->>LLM: Forward request for inference
        LLM-->>API: Return LLM output
        API->>API: Persist result in cache
        API-->>Stagehand: Return inference result
    end
    Stagehand->>SDK: Return result with cache metadata
```

### Performance Mechanics

- **Browserbase Cache:** A fully managed, distributed cache inside the Browserbase API infrastructure. It uses the instruction text, page content (including accessibility tree), and options to compute a cache key for each call, transparently saving LLM tokens on repeated calls `[packages/docs/v4/best-practices/caching.mdx:10-18]`.
- **Thresholds:** The cache only returns hits after a stable threshold of identical results is observed, configurable per call or per instance `[packages/docs/v4/best-practices/caching.mdx:197-202]`.
- **Bypass:** Developers can disable caching per call with `cache: false` options, useful when handling sensitive data or when dynamic page content invalidates cached results `[packages/docs/v4/best-practices/caching.mdx:110-112]`.
- **Self-Healing:** On replay failure, Stagehand can fall back to re-run inference, enabling robust recovery from stale cache entries `[packages/docs/v4/basics/act.mdx:43-45]`.

Sources:  
`[packages/docs/v4/best-practices/caching.mdx:6-18]`,  
`[packages/extension/services/cacheService.ts:165-194]`,  
`[packages/extension/tests/cache-service.test.ts:20-30]`

---

## Code Mode and Tool Calling Paradigms

Stagehand v4 supports two dominant interaction models with language models and browser automation:

### 1. Code Mode

In **Code Mode**, a developer or coding assistant writes a Stagehand script that uses `act()`, `extract()`, `observe()`, and deterministic page methods explicitly. The model runs only once to generate the script, which can then be run repeatedly without further inference calls, making the execution deterministic and debuggable `[packages/docs/v4/migrations/browser-use.mdx:26-28]`.

### 2. Tool Calling

In **Tool Calling**, a model drives the browser at runtime, invoking Stagehand's discrete tools (`act()`, `extract()`, `observe()`) as needed instead of a monolithic `agent()` loop. This enables granular control and better reliability by narrowing the model's tasks and providing typed contracts for each step `[packages/docs/v4/migrations/browser-use.mdx:29-30]`, `[packages/docs/v4/migrations/v3.mdx:23-24]`.  

---

### Mapping Natural Language to Code Entities

Title: "Mapping Natural Language to Code Entities"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Task["User Intent: 'Login and extract product details'"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SH_Act["Stagehand.act()"]
        SH_Extract["Stagehand.extract()"]
        SH_Observe["Stagehand.observe()"]
        SH_PageGoto["Page.goto()"]

        NL_Task --> SH_PageGoto
        NL_Task --> SH_Observe
        NL_Task --> SH_Act
        NL_Task --> SH_Extract
    end

    SH_PageGoto --> Navigation["Deterministic Browser Navigation"]
    SH_Observe --> Actions["List of Action Objects"]
    SH_Act --> Execution["Executed ActResult Details"]
    SH_Extract --> Data["Typed Structured Data"]
```

This diagram bridges the conceptual user instructions to concrete API calls and returned data structures, clarifying the roles each primitive plays in fulfilling automation tasks.

Sources:  
`[packages/docs/v4/basics/act.mdx:30-33]`,  
`[packages/docs/v4/basics/extract.mdx:47-49]`,  
`[packages/docs/v4/migrations/browser-use.mdx:26-30]`,  
`[packages/docs/v4/migrations/v3.mdx:20-24]`

---

### Execution Workflow Mapping

Title: "Execution Workflow Mapping"
```mermaid
graph TD
    NLInstr["Natural Language Instruction"] --> Parser["Stagehand Protocol Layer"]
    Parser --> ActOp["Stagehand.act()"]
    Parser --> ExtractOp["Stagehand.extract()"]
    Parser --> ObserveOp["Stagehand.observe()"]

    ActOp --> Runtime["Understudy & CDP Runtime"]
    ExtractOp --> Runtime
    ObserveOp --> Runtime
```

This shows how natural language instructions flow through the Stagehand protocol layer to specific SDK methods, then into the browser runtime layer powered by the Understudy abstraction for Chrome DevTools Protocol (CDP).

Sources:  
`[packages/docs/v4/basics/act.mdx:30-33]`,  
`[packages/docs/v4/basics/extract.mdx:47-49]`,  
`[packages/docs/v4/basics/observe.mdx:30-32]`

---

## Best Practices Summary

1. **Prefer `act()` for Atomic Operations**: Use single-step natural language instructions with `act()` rather than lumping multiple actions to maximize reliability and clarity `[packages/docs/v4/best-practices/prompting-best-practices.mdx:10-22]`.
2. **Use `observe()` to Discover and Validate**: Before executing actions on uncertain UI targets, call `observe()` to obtain stable `Action` objects, then replay them with `act()` to minimize LLM token consumption `[packages/docs/v4/basics/act.mdx:31-33]`.
3. **Employ `extract()` for Typed Data**: Model outputs are validated against schemas to ensure that extracted data meets expectations and improves robustness `[packages/docs/v4/basics/extract.mdx:47-49]`.
4. **Leverage Server-Side Caching**: Keep caching enabled to reduce token costs and improve speed across repeated runs. Use call-level cache bypass only when handling sensitive data or highly dynamic content `[packages/docs/v4/best-practices/caching.mdx:10-18]`.
5. **Mix Deterministic APIs and AI Primitives**: Use deterministic page methods whenever possible for speed and reliability, reserving AI calls (`act()`, `extract()`, `observe()`) for tasks requiring semantic interpretation `[packages/docs/v4/migrations/v3.mdx:20-22]`.
6. **Use Variables for Sensitive Data**: Utilize the variables feature in `act()` calls to keep secrets out of prompts and logs while maintaining cache hits `[packages/docs/v4/best-practices/prompting-best-practices.mdx:210-224]`.
  
Sources:  
`[packages/docs/v4/basics/act.mdx:31-33]`,  
`[packages/docs/v4/best-practices/caching.mdx:10-18]`,  
`[packages/docs/v4/best-practices/prompting-best-practices.mdx:10-22]`,  
`[packages/docs/v4/best-practices/prompting-best-practices.mdx:210-224]`

---

This guidance will help maintain a robust balance between semantic flexibility and deterministic reliability in your Stagehand v4 automation workflows, leveraging the full power of the SDK's multi-language, protocol-first architecture.

---

# Page: Building Deterministic Workflows

# Building Deterministic Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/best-practices/user-data.mdx](packages/docs/v2/best-practices/user-data.mdx)
- [packages/docs/v3/basics/act.mdx](packages/docs/v3/basics/act.mdx)
- [packages/docs/v3/basics/extract.mdx](packages/docs/v3/basics/extract.mdx)
- [packages/docs/v3/basics/observe.mdx](packages/docs/v3/basics/observe.mdx)
- [packages/docs/v3/best-practices/caching.mdx](packages/docs/v3/best-practices/caching.mdx)
- [packages/docs/v3/best-practices/cost-optimization.mdx](packages/docs/v3/best-practices/cost-optimization.mdx)
- [packages/docs/v3/best-practices/deterministic-agent.mdx](packages/docs/v3/best-practices/deterministic-agent.mdx)
- [packages/docs/v3/references/act.mdx](packages/docs/v3/references/act.mdx)
- [packages/docs/v3/references/extract.mdx](packages/docs/v3/references/extract.mdx)
- [packages/docs/v3/references/observe.mdx](packages/docs/v3/references/observe.mdx)
- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)

</details>



This page is a practical guide for writing reliable, repeatable browser automations with Stagehand v4. It covers best practices for caching, the observe+act deterministic replay pattern, mixing deterministic Playwright-style APIs (`page.locator()`, `page.goto()`) with AI primitives (`act()`, `observe()`, `extract()`), cost and speed optimization, and prompt engineering to ensure high cache hit rates and predictable execution [packages/docs/v4/migrations/browser-use.mdx:20-32](), [packages/docs/v4/best-practices/caching.mdx:6-18]().

---

## What "Deterministic" Means Here

In default mode, every call to `stagehand.act()`, `stagehand.observe()`, or `stagehand.extract()` invokes an LLM. The same instruction on the same page can produce slightly different selector choices or data shapes across runs. Enabling caching converts these non-deterministic AI calls into replays of recorded actions or data. After the first (cold) run, subsequent runs execute the exact same selectors or return the same data without any LLM calls [packages/docs/v4/best-practices/caching.mdx:10-18]().

| Property                | Cold run (no cache / cache miss) | Warm run (cache hit)          |
|-------------------------|---------------------------------|------------------------------|
| **LLM calls**           | Yes                             | No                           |
| **Token cost**          | Non-zero                        | 0                            |
| **Selector choice**     | LLM-determined                  | Fixed from first run          |
| **Execution time**      | Slower (inference)              | Faster (DOM/Cache only)       |
| **Variability**         | Higher                         | Low (selector-anchored)       |

Sources: [packages/docs/v4/best-practices/caching.mdx:10-18]()

---

## Enabling Caching in v4

Stagehand utilizes managed server-side caching via Browserbase to reduce LLM costs and speed up automations without requiring manual state management files [packages/docs/v4/best-practices/caching.mdx:6-18]().

### Browserbase Cache (Server-Side)

Browserbase Cache is built into the Stagehand API and is enabled by default when using a Browserbase session initialized through `browserbase.launch()` and `Stagehand.create()` [packages/docs/v4/best-practices/caching.mdx:10-34](). Repeated calls with identical inputs return instantly without consuming LLM tokens [packages/docs/v4/best-practices/caching.mdx:12-14]().

- **Activation**: Enabled by default; configure thresholds or opt-out via the `cache` option on `Stagehand.create()` [packages/docs/v4/best-practices/caching.mdx:22-34]().
- **Control**: Disable per call by passing `cache: false` in method options (e.g., `stagehand.act("...", { cache: false })`) [packages/docs/v4/best-practices/caching.mdx:129-133]().
- **Threshold Tuning**: Pass `{ threshold: number }` to the `cache` option to control how many times Browserbase must see an identical result before serving cache hits [packages/docs/v4/best-practices/caching.mdx:196-210]().

Sources: [packages/docs/v4/best-practices/caching.mdx:10-210]()

---

## System Architecture and Data Flow

The following diagram bridges natural language inputs to the underlying code entities in `Stagehand`, `AISdkClient`, and the managed server-side caching layer.

Title: "Natural Language to Code Entity Space Data Flow"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"["Natural Language Space"]
    Prompt["\"click the login button\""]
    Instruction["\"extract product price\""]
  end

  subgraph "CodeEntitySpace"["Code Entity Space"]
    StagehandCreate["Stagehand.create()"]
    AISdkClient["AISdkClient"]
    BrowserbaseCache["BrowserbaseCache_Server"]
    BrowserbaseAPI["Browserbase_API_Server"]

    StagehandCreate --> AISdkClient
    AISdkClient -->|checks_cache| BrowserbaseCache
    BrowserbaseCache -->|stores_or_retrieves| BrowserbaseAPI
  end

  Prompt --> AISdkClient
  Instruction --> AISdkClient
```

Sources: [packages/docs/v4/best-practices/caching.mdx:22-34](), [packages/docs/v4/basics/act.mdx:6-33]()

---

## How Cache Keys Are Computed

The cache key determines whether a given execution produces a hit or a miss:

- **Instruction**: The sanitized natural language prompt string. Minor wording changes or punctuation differences lead to cache misses [packages/docs/v4/best-practices/caching.mdx:12-15]().
- **URL**: Normalized page URL at the time of invocation [packages/docs/v4/best-practices/caching.mdx:12-15]().
- **Page Content**: Accessibility tree snapshot representing the structured DOM state sent to the LLM [packages/docs/v4/best-practices/caching.mdx:12-15]().
- **Variables**: Variable names (keys) used in `act()` instructions contribute to cache keys while keeping sensitive values out of the cache payload [packages/docs/v3/best-practices/caching.mdx:98-102]().

Sources: [packages/docs/v4/best-practices/caching.mdx:12-15](), [packages/docs/v3/best-practices/caching.mdx:98-102]()

---

## Patterns for Reliable, Cacheable Workflows

### 1. Mixing Deterministic APIs with AI Primitives

Stagehand v4 encourages a hybrid approach: combining deterministic Playwright-style commands (`page.goto()`, `page.locator().click()`) with AI-driven primitives (`act()`, `observe()`, `extract()`) [packages/docs/v4/migrations/browser-use.mdx:20-32]().

- Use deterministic methods for navigating and interacting with stable, well-identified selectors [packages/docs/v4/migrations/browser-use.mdx:20-25]().
- Reserve `act()`, `extract()`, and `observe()` for complex steps requiring semantic judgment [packages/docs/v4/migrations/browser-use.mdx:20-32]().

Sources: [packages/docs/v4/migrations/browser-use.mdx:20-32]()

### 2. Observe + Act Deterministic Pattern

Use `observe()` to discover actionable elements and receive structured `Action` objects containing selectors and methods. Pass those `Action` objects directly into `act()` for deterministic replay without LLM inference [packages/docs/v4/basics/observe.mdx:31-118](), [packages/docs/v4/basics/act.mdx:30-33]().

```typescript
const { data: actions } = await stagehand.observe("find the learn more button");
if (actions[0]) {
  await stagehand.act(actions[0]);
}
```

- **Observe**: Discovers elements and yields `Action[]` [packages/docs/v4/basics/observe.mdx:31-118]().
- **Act**: Executes recorded actions with zero inference cost [packages/docs/v4/basics/act.mdx:30-33]().

Sources: [packages/docs/v4/basics/observe.mdx:31-118](), [packages/docs/v4/basics/act.mdx:30-33]()

### 3. Scoping with Selectors

Passing a `selector` option to `act()`, `observe()`, or `extract()` scopes the accessibility tree snapshot to a specific container, improving speed, reducing token costs, and stabilizing cache keys against layout shifts outside the target subtree [packages/docs/v3/best-practices/caching.mdx:79-93]().

Sources: [packages/docs/v3/best-practices/caching.mdx:79-93]()

---

## Variable Substitution and Caching

Variables allow general instructions with placeholders for dynamic inputs. Cache keys are built from variable names, allowing distinct parameterizations to share a single cache entry [packages/docs/v3/best-practices/caching.mdx:98-102]().

Title: "Variable Substitution Cache Flow"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"["Natural Language Space"]
    PromptVar["\"type_%email%_into_email_field\""]
  end

  subgraph "CodeEntitySpace"["Code Entity Space"]
    StagehandInstance["Stagehand"]
    ActMethod["act()"]
    VariablesObj["variables_Record_string_VariableValue"]
    CacheKeyGen["CacheKeyGenerator"]

    PromptVar -->|passed_with| ActMethod
    VariablesObj -->|key_names_used_for| CacheKeyGen
    ActMethod -->|invokes| CacheKeyGen
  end

  StagehandInstance --> ActMethod
```

Sources: [packages/docs/v3/best-practices/caching.mdx:98-117]()

---

## Replay and Self-Healing Logic

When a cached action is replayed, Stagehand attempts to execute the recorded selector. If the element fails to resolve due to DOM modifications, the system falls back to LLM inference to self-heal and updates the cache entry [packages/docs/v3/best-practices/caching.mdx:10-18](), [packages/docs/v4/basics/act.mdx:30-49]().

Title: "Cache Replay and Self-Healing Sequence"
```mermaid
sequenceDiagram
  participant UserScript as "UserScript"
  participant StagehandCore as "Stagehand"
  participant CacheServer as "BrowserbaseCache_Server"
  participant BrowserDOM as "BrowserDOM"

  UserScript->>StagehandCore: act("click login")
  StagehandCore->>CacheServer: check_cache_key()
  alt Cache HIT
    CacheServer-->>StagehandCore: return_cached_action_data
    StagehandCore->>BrowserDOM: execute_cached_selector()
    alt Selector fails (element missing)
      StagehandCore->>StagehandCore: self_heal_using_llm()
      StagehandCore->>BrowserDOM: perform_new_action()
      StagehandCore->>CacheServer: update_cache()
    end
  else Cache MISS
    StagehandCore->>StagehandCore: run_llm_inference()
    StagehandCore->>BrowserDOM: perform_action()
    StagehandCore->>CacheServer: store_new_action_result()
  end
  StagehandCore-->>UserScript: return_ActResult
```

Sources: [packages/docs/v4/best-practices/caching.mdx:10-18](), [packages/docs/v4/basics/act.mdx:30-49]()

---

## Cost and Speed Optimization Summary

| Technique                | Cost Impact                     | Speed Impact                    | Implementation Notes                                             |
|--------------------------|--------------------------------|--------------------------------|-----------------------------------------------------------------|
| **Enable Caching**       | Eliminates repeated tokens      | Faster execution               | Default on Browserbase environment [packages/docs/v4/best-practices/caching.mdx:10-18]() |
| **Scoping**              | Reduces token input size        | Faster inference               | Pass `selector` option to scoping container [packages/docs/v3/best-practices/caching.mdx:79-93]() |
| **Variables**            | Primes cache for all values     | Instant replay for dynamic text | Use `variables` option [packages/docs/v3/best-practices/caching.mdx:98-102]() |
| **Deterministic APIs**   | Zero token cost                 | Instant local execution        | Use `page.locator()` for stable elements [packages/docs/v4/migrations/browser-use.mdx:20-32]() |

Sources: [packages/docs/v4/best-practices/caching.mdx:10-18](), [packages/docs/v3/best-practices/caching.mdx:79-102](), [packages/docs/v4/migrations/browser-use.mdx:20-32]()

---

# Page: Model Selection Guidelines

# Model Selection Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/basics/agent.mdx](packages/docs/v3/basics/agent.mdx)
- [packages/docs/v3/best-practices/computer-use.mdx](packages/docs/v3/best-practices/computer-use.mdx)
- [packages/docs/v3/configuration/models.mdx](packages/docs/v3/configuration/models.mdx)
- [packages/docs/v3/references/agent.mdx](packages/docs/v3/references/agent.mdx)
- [packages/docs/v4/best-practices/cost-optimization.mdx](packages/docs/v4/best-practices/cost-optimization.mdx)
- [packages/docs/v4/best-practices/deployments.mdx](packages/docs/v4/best-practices/deployments.mdx)
- [packages/docs/v4/configuration/models.mdx](packages/docs/v4/configuration/models.mdx)
- [packages/docs/v4/first-steps/ai-rules.mdx](packages/docs/v4/first-steps/ai-rules.mdx)
- [packages/docs/v4/first-steps/installation.mdx](packages/docs/v4/first-steps/installation.mdx)
- [packages/docs/v4/first-steps/introduction.mdx](packages/docs/v4/first-steps/introduction.mdx)
- [packages/docs/v4/first-steps/quickstart.mdx](packages/docs/v4/first-steps/quickstart.mdx)
- [packages/docs/v4/migrations/playwright.mdx](packages/docs/v4/migrations/playwright.mdx)

</details>



This page provides technical guidance for selecting appropriate LLM models within the Stagehand v4 ecosystem [packages/docs/v4/first-steps/introduction.mdx:1-7](). It covers the trade-offs between cost, speed, and accuracy, best practices for model configuration, and the architectural distinction between using the Browserbase Model Gateway with automatic model selection (omitting `model`) and explicit model pinning [packages/docs/v4/configuration/models.mdx:11-73](). This guidance applies to core Stagehand operations (`act`, `extract`, `observe`) across TypeScript, Python, and Go SDKs [packages/docs/v4/first-steps/introduction.mdx:21-23]().

---

## Model Selection by Use Case

Stagehand supports multiple LLMs from providers like Google, Anthropic, and OpenAI, each optimized for different workloads [packages/docs/v4/configuration/models.mdx:86-238](). The choice of model affects the cost, speed, and accuracy of browser automation tasks [packages/docs/v4/best-practices/cost-optimization.mdx:7-17]().

### Quick Reference Table

| Use Case | Recommended Model | Provider | Reasoning / Notes |
| :--- | :--- | :--- | :--- |
| **Production (Balanced)** | `google/gemini-3.8-flash` | Google | Balanced speed and cost, recommended for typical automated workflows [packages/docs/v4/configuration/models.mdx:196-198]() |
| **Intelligence / Reasoning** | `anthropic/claude-sonnet-5` | Anthropic | Strong reasoning capabilities for complex multi-step workflows [packages/docs/v4/configuration/models.mdx:147-149]() |
| **Speed Critical** | `google/gemini-3.8-flash` | Google | Optimized for low-latency and high-throughput execution [packages/docs/v4/configuration/models.mdx:196-198]() |
| **Cost Optimization** | Omit `model` option | Browserbase | Automatic routing to the optimal capable model via Model Gateway to reduce inference costs [packages/docs/v4/configuration/models.mdx:11-14]() |
| **Complex Extraction** | `anthropic/claude-sonnet-5` (per-call override) | Anthropic | Used via per-call model overrides for high-accuracy tasks while keeping default operations inexpensive [packages/docs/v4/best-practices/cost-optimization.mdx:32-37]() |

Sources:
- [packages/docs/v4/configuration/models.mdx:86-238]()
- [packages/docs/v4/best-practices/cost-optimization.mdx:13-37]()

---

## Decision Tree for Model Selection

This decision tree illustrates the branching logic for selecting models based on operational constraints and task requirements, bridging natural language intent to code configuration entities (`ModelConfig`, `Stagehand.create()`).

Title: Model Selection Decision Tree

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["\"Define automation requirements\""]
    end

    subgraph "Code Entity Space"
        UseCase{"PrimaryRequirement?"}
        CostPath["ModelConfig: omitted / Gateway"]
        SpeedPath["ModelConfig: google/gemini-3.8-flash"]
        AccuracyPath{"TaskComplexity?"}
        ComplexAccuracy["ModelConfig: anthropic/claude-sonnet-5"]
        SimpleAccuracy["ModelConfig: google/gemini-3.8-flash"]
        StagehandCreate["Stagehand.create()"]
    end

    Start --> UseCase
    UseCase -->|CostEfficiency| CostPath
    UseCase -->|Speed| SpeedPath
    UseCase -->|Accuracy| AccuracyPath
    
    AccuracyPath -->|SimpleTasks| SimpleAccuracy
    AccuracyPath -->|ComplexReasoning| ComplexAccuracy
    
    CostPath --> StagehandCreate
    SpeedPath --> StagehandCreate
    SimpleAccuracy --> StagehandCreate
    ComplexAccuracy --> StagehandCreate
```

Sources:
- [packages/docs/v4/configuration/models.mdx:11-84]()
- [packages/docs/v4/best-practices/cost-optimization.mdx:13-67]()

---

## Model Gateway and Automatic Selection

Stagehand supports the **Browserbase Model Gateway** to simplify model management and reduce overhead [packages/docs/v4/configuration/models.mdx:11-14]().

- When you omit the `model` parameter in `Stagehand.create()`, Browserbase automatically selects a model for each `act`, `extract`, and `observe` call [packages/docs/v4/configuration/models.mdx:11-14]().
- The gateway routes requests through supported upstream providers such as OpenAI, Anthropic, and Google using your Browserbase API key [packages/docs/v4/configuration/models.mdx:86-238]().
- Selection happens server-side on every call, allowing your code to pick up new models automatically as Browserbase adds them [packages/docs/v4/configuration/models.mdx:63]().

### Configuration Behavior Matrix

| Configuration | Where Inference Runs |
| --- | --- |
| No `model` provided | Model Gateway, with Browserbase selecting the model per call [packages/docs/v4/configuration/models.mdx:69]() |
| `model` with no model-specific `apiKey` | Model Gateway, pinned to that specific model name [packages/docs/v4/configuration/models.mdx:70]() |
| `model` with an explicit provider `apiKey` | Direct to that provider, bypassing Model Gateway [packages/docs/v4/configuration/models.mdx:71]() |
| Client-side LLM callback / custom client | Custom callback, bypassing Model Gateway [packages/docs/v4/configuration/models.mdx:72]() |

<Note>
Model Gateway requires Browserbase-hosted browsers launched via `browserbase.launch()`. It does not work with local browsers (`localBrowser.launch()`), as local runs lack a cloud session context to bill and authorize against [packages/docs/v4/configuration/models.mdx:74-76]().
</Note>

Sources:
- [packages/docs/v4/configuration/models.mdx:11-84]()

---

## Technical Architecture: Model Provider System

The underlying architecture routes model requests through the SDK's client abstraction or directly via the Model Gateway depending on initialization parameters.

Title: Model Gateway Routing Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["\"Extract pricing table data via extract()\""]
    end

    subgraph "Code Entity Space"
        StagehandCreate["Stagehand.create()"]
        BrowserbaseLaunch["browserbase.launch()"]
        ExtractMethod["stagehand.extract()"]
        ModelGateway["BrowserbaseModelGateway"]
        UpstreamProvider["UpstreamProviderAPI"]
    end

    BrowserbaseLaunch --> StagehandCreate
    StagehandCreate --> ExtractMethod
    Instruction --> ExtractMethod
    ExtractMethod -->|NoLocalAPIKey| ModelGateway
    ModelGateway -->|AuthorizationHeader| UpstreamProvider
```

Sources:
- [packages/docs/v4/configuration/models.mdx:11-84]()
- [packages/docs/v4/first-steps/installation.mdx:67-72]()

---

## Cost Optimization Strategies

1. **Leverage Model Gateway Auto-Routing**: Omitting the `model` configuration allows the server-side router to select the cheapest capable model per task, reducing overall token costs by 30–40% [packages/docs/v4/configuration/models.mdx:11-14]().
2. **Selective Per-Call Overrides**: Pin an economical default model at initialization (e.g., `google/gemini-3.8-flash`), but override with a higher-capability model (e.g., `anthropic/claude-sonnet-5`) only on complex extraction or multi-step execution calls [packages/docs/v4/best-practices/cost-optimization.mdx:13-37]().
3. **Action Caching**: Combine Model Gateway selection with server-side caching (`cache: { threshold: 1 }`) to ensure repeated execution steps skip LLM inference entirely [packages/docs/v4/best-practices/cost-optimization.mdx:127-142]().

Sources:
- [packages/docs/v4/configuration/models.mdx:11-14]()
- [packages/docs/v4/best-practices/cost-optimization.mdx:13-142]()

---

## Best Practices Summary

- **Prefer Model Gateway auto-routing (omitting `model`) for production workloads** to benefit from automated cost reduction and zero-downtime model updates [packages/docs/v4/configuration/models.mdx:11-14]().
- **Pin explicit concrete models** (`openai/gpt-5.6-sol`, `anthropic/claude-sonnet-5`) when strict deterministic behavior or local fallback execution is required [packages/docs/v4/configuration/models.mdx:86-187]().
- **Use local browsers with explicitly provided model keys** when running development or air-gapped automation scripts [packages/docs/v4/first-steps/quickstart.mdx:57-63]().

Sources:
- [packages/docs/v4/configuration/models.mdx:11-238]()
- [packages/docs/v4/first-steps/quickstart.mdx:57-63]()

---

# Page: Deployment Patterns

# Deployment Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/best-practices/deployments.mdx](packages/docs/v3/best-practices/deployments.mdx)
- [packages/docs/v3/first-steps/ai-rules.mdx](packages/docs/v3/first-steps/ai-rules.mdx)
- [packages/docs/v3/first-steps/installation.mdx](packages/docs/v3/first-steps/installation.mdx)
- [packages/docs/v3/integrations/playwright.mdx](packages/docs/v3/integrations/playwright.mdx)
- [packages/docs/v3/integrations/puppeteer.mdx](packages/docs/v3/integrations/puppeteer.mdx)
- [packages/docs/v3/integrations/vercel/configuration.mdx](packages/docs/v3/integrations/vercel/configuration.mdx)
- [packages/docs/v3/migrations/v2.mdx](packages/docs/v3/migrations/v2.mdx)
- [packages/docs/v3/references/clipboard.mdx](packages/docs/v3/references/clipboard.mdx)
- [packages/docs/v3/references/context.mdx](packages/docs/v3/references/context.mdx)
- [packages/docs/v4/best-practices/cost-optimization.mdx](packages/docs/v4/best-practices/cost-optimization.mdx)
- [packages/docs/v4/best-practices/deployments.mdx](packages/docs/v4/best-practices/deployments.mdx)
- [packages/docs/v4/configuration/models.mdx](packages/docs/v4/configuration/models.mdx)
- [packages/docs/v4/first-steps/ai-rules.mdx](packages/docs/v4/first-steps/ai-rules.mdx)
- [packages/docs/v4/first-steps/installation.mdx](packages/docs/v4/first-steps/installation.mdx)
- [packages/docs/v4/first-steps/introduction.mdx](packages/docs/v4/first-steps/introduction.mdx)
- [packages/docs/v4/first-steps/quickstart.mdx](packages/docs/v4/first-steps/quickstart.mdx)
- [packages/docs/v4/migrations/playwright.mdx](packages/docs/v4/migrations/playwright.mdx)

</details>



This page documents technical patterns for deploying Stagehand v4 automations to production environments. It covers serverless execution on Vercel, multi-tab orchestration, user data persistence, managed cloud deployments via Browserbase Browser Functions, and production security considerations.

---

## Deployment Architectures

Stagehand v4 decouples automation logic from the browser runtime by communicating with remote or local instances over the Chrome DevTools Protocol (CDP) [packages/docs/v4/first-steps/quickstart.mdx:40-40](). Connections are instantiated through browser factories such as `browserbase.launch()` for managed cloud sessions or `localBrowser.launch()` for local execution [packages/docs/v4/first-steps/ai-rules.mdx:110-112](). This architecture supports flexible deployment targets, including serverless functions and containerized cloud workers, while preserving API parity across environments.

### Vercel Functions (Serverless)

Deploying Stagehand to Vercel enables running web automations as HTTP endpoints or scheduled Cron jobs [packages/docs/v4/best-practices/deployments.mdx:181-182](). Because serverless functions enforce strict execution duration limits and cannot maintain local browser states, automations must offload browser execution to managed remote sessions [packages/docs/v3/best-practices/deployments.mdx:231-232](). The handler initializes a remote connection via `browserbase.launch()` and wraps it with `Stagehand.create()` [packages/docs/v4/best-practices/deployments.mdx:61-68]().

Title: "Vercel to Browserbase Data Flow and Code Entity Association"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Req["TriggerCronOrHTTPRequest"]
    NL_Action["ExecuteSemanticActAndExtract"]
  end

  subgraph "CodeEntitySpace"
    Handler["api/run.ts (handler)"]
    Launch["browserbase.launch()"]
    Create["Stagehand.create()"]
    SDK["Stagehand SDK"]
    RemoteBrowser["Chromium Browser Instance"]
  end

  NL_Req --> Handler
  Handler --> Launch
  Launch --> Create
  Create --> SDK
  SDK -- "CDP Connection" --> RemoteBrowser
  NL_Action --> SDK
```
Sources: [packages/docs/v4/best-practices/deployments.mdx:12-156]()

The execution lifecycle begins when an external HTTP or cron trigger invokes the Vercel function handler [packages/docs/v4/best-practices/deployments.mdx:181-186](). The handler executes `browserbase.launch()`, connecting to Browserbase infrastructure to provision a remote Chromium instance [packages/docs/v4/best-practices/deployments.mdx:61-66](). `Stagehand.create()` wraps the resulting browser handle to expose semantic automation primitives [packages/docs/v4/best-practices/deployments.mdx:68-68](). All downstream calls (`act()`, `extract()`, `observe()`) flow across the CDP wire protocol.

Sources: [packages/docs/v4/best-practices/deployments.mdx:12-156]()

### Implementation Examples

Canonical implementations across supported language runtimes demonstrate serverless endpoint wiring, request authorization, and error handling:

* **TypeScript**: Uses `@vercel/node` request/response types and `browserbase.launch()` [packages/docs/v4/best-practices/deployments.mdx:59-68]().
* **Python**: Utilizes standard HTTP handler abstractions alongside `anyio` event loops [packages/docs/v4/best-practices/deployments.mdx:161-185]().
* **Go**: Implements `net/http` handlers with strongly typed JSON serialization and context propagation [packages/docs/v4/best-practices/deployments.mdx:231-255]().

Sources: [packages/docs/v4/best-practices/deployments.mdx:100-320]()

---

## Managed Cloud Deployments (Browserbase Browser Functions)

Browserbase offers **Browser Functions** as a managed execution environment designed specifically for Stagehand automations [packages/docs/v4/best-practices/deployments.mdx:6-8](). Functions execute directly alongside their browser session within Browserbase infrastructure, eliminating the need for intermediate serverless runtimes or local Chrome binaries [packages/docs/v4/best-practices/deployments.mdx:6-8]().

### Function Definition and Deployment Lifecycle

Using the `browse` CLI and `@browserbasehq/sdk-functions`, functions are defined using `defineFn` [packages/docs/v4/best-practices/deployments.mdx:29-54](). Secrets such as `BROWSERBASE_API_KEY` are encrypted locally and injected securely via `context.secrets` at runtime [packages/docs/v4/best-practices/deployments.mdx:6-7]().

Title: "Browser Function Deployment Data Flow"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Deploy["PublishStagehandFunction"]
    NL_Invoke["InvokeCloudFunction"]
  end

  subgraph "CodeEntitySpace"
    CLI["browse functions publish"]
    Define["defineFn()"]
    SecretStore["context.secrets"]
    CloudBrowser["Browserbase Remote Session"]
  end

  NL_Deploy --> CLI
  CLI --> Define
  NL_Invoke --> Define
  Define --> SecretStore
  SecretStore --> CloudBrowser
```
Sources: [packages/docs/v4/best-practices/deployments.mdx:54-148]()

Sources: [packages/docs/v4/best-practices/deployments.mdx:6-150]()

---

## Multi-Tab and Context Management

Stagehand v4 manages browser tabs and session state via the `BrowserContext` abstraction exposed through `browser.context` [packages/docs/v4/first-steps/ai-rules.mdx:102-103](). This container coordinates multiple `Page` instances (tabs) within a single session [packages/docs/v3/references/context.mdx:22-23]().

### Multi-Tab Workflow Pattern

Workflows involving multiple pages follow a structured lifecycle:
1. **Inspection**: Retrieve existing pages using `browser.context.pages()` or get the active tab via `browser.context.activePage()` [packages/docs/v4/first-steps/ai-rules.mdx:103-103]().
2. **Creation**: Spawn new tabs using `browser.context.newPage(url)` [packages/docs/v3/references/context.mdx:39-40](), which automatically promotes the new tab to active status [packages/docs/v3/references/context.mdx:50-50]().
3. **Targeted Execution**: Scope `act()`, `extract()`, or `observe()` calls to specific tabs by passing `{ page: targetPage }` in the operation options [packages/docs/v4/first-steps/ai-rules.mdx:152-153]().

Title: "Context and Page Entity Relationships"
```mermaid
classDiagram
  class Stagehand {
    +create(options)
    +act(instruction, options)
    +extract(instruction, schema)
    +observe(instruction)
    +close()
  }
  class StagehandBrowser {
    +context: BrowserContext
    +close()
  }
  class BrowserContext {
    +pages() Page[]
    +activePage() Page | undefined
    +newPage(url?: string) Page
    +clipboard
    +addInitScript()
    +setDomainPolicy()
  }
  class Page {
    +goto(url: string)
    +locator(selector)
    +screenshot()
  }
  Stagehand --> StagehandBrowser : "drives"
  StagehandBrowser *-- BrowserContext : "manages"
  BrowserContext *-- Page : "contains"
```
Sources: [packages/docs/v4/first-steps/ai-rules.mdx:98-128](), [packages/docs/v3/references/context.mdx:34-204]()

Sources: [packages/docs/v4/first-steps/ai-rules.mdx:98-128](), [packages/docs/v3/migrations/playwright.mdx:64-67]()

---

## Persistence and User Data

Maintaining session persistence across runs reduces authentication overhead and prevents redundant setup steps.

### Local Persistence
Local browser instances launched via `localBrowser.launch()` accept a `userDataDir` parameter pointing to a filesystem path. This directory retains cookies, local storage, and profile state between automation runs.

### Cloud Persistence (Browserbase)
Managed cloud sessions persist state on Browserbase infrastructure. By reusing session identifiers and configuring `keepAlive` settings, automations can reattach to existing browser instances with cookies and storage intact [packages/docs/v4/best-practices/cost-optimization.mdx:209-210]().

Sources: [packages/docs/v4/best-practices/cost-optimization.mdx:208-211](), [packages/docs/v4/migrations/playwright.mdx:143-147]()

---

## Production Security Considerations

Cloud and serverless deployments require strict adherence to security boundaries and resource governance policies:

1. **Endpoint Authentication**: Serverless HTTP handlers must validate incoming requests using bearer tokens (e.g., checking `Authorization: Bearer $CRON_SECRET`) [packages/docs/v4/best-practices/deployments.mdx:185-186]().
2. **Explicit API Key Management**: Stagehand factories do not implicitly read `.env` files or environment variables; keys must be explicitly retrieved and passed into `browserbase.launch()` or model configurations [packages/docs/v4/first-steps/installation.mdx:53-59]().
3. **Domain Policies**: Enforce boundary restrictions across navigation by applying `allowedDomains` or `blockedDomains` via `context.setDomainPolicy()` [packages/docs/v3/references/context.mdx:184-201]().
4. **Execution Timeouts**: Configure strict platform limits (such as `maxDuration` in Vercel configuration files) to prevent runaway processes [packages/docs/v3/best-practices/deployments.mdx:139-143]().
5. **Model Gateway Usage**: Route LLM inference requests through the Model Gateway by omitting explicit model API keys, centralizing billing and eliminating client-side credential exposure [packages/docs/v4/configuration/models.mdx:11-13]().

Title: "Security and Configuration Flow"
```mermaid
graph TD
    ClientApp["ClientApplication"] --> EnvVars{"EnvironmentVariables"};
    EnvVars --> BBKey["BROWSERBASE_API_KEY"];
    EnvVars --> CronSec["CRON_SECRET"];
    BBKey --> LaunchFn["browserbase.launch()"];
    CronSec --> HandlerFn["VercelFunctionHandler"];
    LaunchFn --> CreateClient["Stagehand.create()"];
    CreateClient --> CloudBrowser["BrowserbaseCloudBrowser"];
    HandlerFn --> CreateClient;
    CreateClient --> Gateway{"ModelGateway"};
    Gateway --> Providers["LLMProviders"];
    subgraph "SecurityConsiderations"
        HandlerFn -- "ValidateAuthorizationHeader" --> AuthReq["AuthorizedRequest"];
        CreateClient -- "ExplicitAPIKeyPassing" --> SecureInit["SecureStagehandInit"];
        CloudBrowser -- "DomainPolicies" --> SafeNav["SafeNavigation"];
        Gateway -- "SingleAPIKeyForLLMs" --> SimplifiedKey["SimplifiedKeyManagement"];
    end
```
Sources: [packages/docs/v4/best-practices/deployments.mdx:140-145](), [packages/docs/v4/first-steps/installation.mdx:53-59](), [packages/docs/v4/configuration/models.mdx:11-13](), [packages/docs/v4/configuration/models.mdx:69-71]()

Sources: [packages/docs/v4/best-practices/deployments.mdx:140-145](), [packages/docs/v4/first-steps/installation.mdx:53-59](), [packages/docs/v4/configuration/models.mdx:11-13](), [packages/docs/v4/configuration/models.mdx:69-71]()

---

# Summary

This documentation details the recommended deployment patterns for Stagehand v4:
- Use `browserbase.launch()` to connect to cloud browsers for all hosted deployments [packages/docs/v4/first-steps/installation.mdx:67-68]().
- Deploy serverless functions with explicit authorization header verification [packages/docs/v4/best-practices/deployments.mdx:184-186]().
- Coordinate multi-tab workflows via `BrowserContext` and scoped page targeting [packages/docs/v4/first-steps/ai-rules.mdx:102-103]().
- Manage session state persistence via local profiles or cloud session reuse [packages/docs/v4/best-practices/cost-optimization.mdx:209-210]().
- Enforce production security through request validation, explicit key passing, and domain policy isolation [packages/docs/v3/best-practices/deployments.mdx:139-143]().
- Utilize Browserbase Browser Functions for managed, zero-infrastructure scaling [packages/docs/v4/best-practices/deployments.mdx:6-8]().

Sources:  
- [packages/docs/v4/best-practices/deployments.mdx]()  
- [packages/docs/v4/first-steps/ai-rules.mdx]()  
- [packages/docs/v4/first-steps/installation.mdx]()  
- [packages/docs/v4/configuration/models.mdx]()  
- [packages/docs/v4/migrations/playwright.mdx]()

---

# Page: Version History and Migration

# Version History and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)

</details>



This page documents the version history of Stagehand across major releases, architectural shifts, and migration paths between versions. As a PARENT page, it provides a high-level overview of version milestones, changelogs, upgrade paths, and legacy features, leaving deep technical guidance to the child pages.

For a detailed changelog, see [Changelog and Release Notes](#15.1). For upgrade walkthroughs, see [Migration Guides](#15.2). For legacy architecture references, see [Legacy v2/v3 Feature Reference](#15.3).

---

## Overview of Stagehand Evolution

Stagehand follows semantic versioning (`MAJOR.MINOR.PATCH`) across its SDK packages (`@browserbasehq/stagehand`, `stagehand` Python, and `stagehand` Go) as reflected in package metadata and generated files [packages/sdk-ts/package.json:3-3](), [packages/sdk-python/pyproject.toml:3-3](), [packages/sdk-go/sdk_version.gen.go:5-5]().

The framework has evolved from a Playwright-dependent TypeScript utility into a protocol-first, multi-language SDK ecosystem driven by a shared JSON-RPC specification (`stagehand.v4.json`). Major milestones include the introduction of AI primitives (`act`, `extract`, `observe`), progressive removal of autonomous agent modes (`agent()`), and the transition to a multi-language parity SDK with a unified protocol and runtime.

```mermaid
timeline
    title "Stagehand Evolution Timeline"
    section "v1.x - v2.x"
        "Foundation" : "Initial act, extract, observe primitives"
        "Autonomy" : "Introduction of agent() and CUA support"
    section "v3.x (Universal)"
        "v3.0.0" : "Framework Agnostic" : "Removed Playwright dependency"
        "v3.7.0" : "Security & Models" : "Domain policies and Gemini Flash support"
    section "v4.x (Protocol-First)"
        "v4.0.0" : "Multi-Language" : "TypeScript, Python, and Go SDK parity"
                 : "Architecture" : "Shared stagehand.v4.json protocol, protocol-first architecture"
        "v4.2.0" : "PDFs & Timeouts" : "Page PDF export, clientOptions, and per-call locator timeouts"
```

**Sources:** [CHANGELOG.md:1-40](), [packages/sdk-ts/package.json:3-3](), [packages/sdk-python/pyproject.toml:3-3](), [packages/sdk-go/sdk_version.gen.go:5-5]()

---

## 15.1. Changelog and Release Notes

The changelog tracks releases across the monorepo packages, including the TypeScript SDK, Python SDK, Go SDK, extension runtime, and CLI. The v4.0.0 release marked the protocol-first redesign introducing full TypeScript/Python/Go SDK parity powered by a shared JSON-RPC protocol (`stagehand.v4.json`). Subsequent releases like v4.2.0 introduced features such as page PDF export across all SDKs [CHANGELOG.md:10-10](), `clientOptions` for browser launches [CHANGELOG.md:12-12](), and robust per-call locator timeouts [CHANGELOG.md:33-33]().

Below is a simplified mapping of natural language operations to code entities illustrating the v4 release architecture:

#### Natural Language to Code Entity Mapping (v4 Release Architecture)

```mermaid
graph TD
    subgraph "Natural Language Space"
        "NL_Act"["'Click the checkout button'"]
        "NL_Extract"["'Extract pricing table'"]
    end

    subgraph "Protocol Layer (Shared)"
        "ProtocolSchema"["stagehand.v4.json"]
        "JsonRpc"["JSON-RPC Router"]
    end

    subgraph "Code Entity Space (SDKs)"
        "TsSdk"["@browserbasehq/stagehand"]
        "PySdk"["stagehand (Python SDK)"]
        "GoSdk"["stagehand (Go SDK)"]
    end

    subgraph "Browser Runtime"
        "ServiceWorker"["Extension Service Worker"]
        "CdpConnection"["Chrome DevTools Protocol"]
    end

    "NL_Act" --> "TsSdk"
    "NL_Extract" --> "PySdk"
    "TsSdk" --> "ProtocolSchema"
    "PySdk" --> "ProtocolSchema"
    "GoSdk" --> "ProtocolSchema"
    "ProtocolSchema" --> "JsonRpc"
    "JsonRpc" --> "ServiceWorker"
    "ServiceWorker" --> "CdpConnection"
```

For detailed release notes, including patch changes and CLI package updates, refer to [Changelog and Release Notes](#15.1).

**Sources:** [CHANGELOG.md:1-40](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:3-5]()

---

## 15.2. Migration Guides

Upgrading between major versions involves structural changes to how browser sessions and AI primitives are invoked. The jump from v3 to v4 entails:

- Dropping the legacy autonomous `agent()` method in favor of the `Stagehand.create()` factory and explicit browser factory usage.
- Transitioning to a protocol-first architecture with unified cross-language APIs.
- Adopting updated `act()`, `extract()`, and `observe()` usage with refined result data shapes.
- Leveraging the new `StagehandBrowser` abstraction for browser session lifecycle management.
  
Stagehand v4 also aligns multi-language SDKs (TypeScript, Python, Go) on consistent patterns driven by the shared `stagehand.v4.json` protocol schema.

#### Integration Entity Mapping Across SDKs

```mermaid
graph LR
    subgraph "Agent Frameworks"
        "MastraFacade"["@mastra/core"]
        "VercelAi"["Vercel AI SDK"]
        "EveFacade"["Eve Integration"]
    end

    subgraph "Stagehand Facade Layer"
        "IntegrationsCore"["@browserbasehq/stagehand-integrations"]
        "StdioServer"["stdio-server.mjs"]
    end

    subgraph "Core SDK"
        "StagehandCreate"["Stagehand.create()"]
        "StagehandBrowser"["StagehandBrowser"]
    end

    "MastraFacade" --> "IntegrationsCore"
    "VercelAi" --> "IntegrationsCore"
    "EveFacade" --> "IntegrationsCore"
    "IntegrationsCore" --> "StdioServer"
    "StdioServer" --> "StagehandCreate"
    "StagehandCreate" --> "StagehandBrowser"
```

See [Migration Guides](#15.2) for step-by-step instructions covering migration paths from v3→v4 (including `agent()` removal), v2→v3, Playwright→v4, and browser-use→v4.

**Sources:** [CHANGELOG.md:1-40](), [packages/integrations/core/package.json:2-8](), [packages/integrations/mastra/package.json:12-16](), [packages/integrations/vercel-ai/package.json:12-16](), [packages/integrations/eve/package.json:13-19]()

---

## 15.3. Legacy v2/v3 Feature Reference

Legacy features from v2 and v3 remain documented in archived packages/docs and include:

- The `agent()` / Computer Use Automation (CUA) modes which provided autonomous browser agent interaction patterns now deprecated in v4.
- DOM mode versus hybrid extraction modes — earlier approaches to data extraction now superseded by schema-driven extraction and the protocol-first design.
- Integration support for Convex, LangChain, and CrewAI frameworks predating the unified facade pattern.
- Language SDK references reflecting pre-protocol code structure.

For legacy feature references and advanced architectures from older versions, see [Legacy v2/v3 Feature Reference](#15.3).

**Sources:** [CHANGELOG.md:1-40]()

---

## Child Pages Summary

- **[Changelog and Release Notes](#15.1)** — Changelog across versions with detailed notes for major releases (v4.x protocol-first redesign, v3 features), including the CLI package changelog.
- **[Migration Guides](#15.2)** — Migration guides: v3→v4 (agent() removal, Stagehand.create(), browser factories, result shapes), v2→v3, Playwright→v4, and browser-use→v4.
- **[Legacy v2/v3 Feature Reference](#15.3)** — Reference for legacy v2/v3 features still documented in packages/docs/v2 and v3: agent()/CUA modes, DOM vs hybrid modes, Convex/LangChain/CrewAI integrations, and older SDK language pages.

**Sources:** [CHANGELOG.md:1-40](), [packages/sdk-ts/package.json:3-3](), [packages/sdk-python/pyproject.toml:3-3](), [packages/sdk-go/sdk_version.gen.go:5-5]()

---

# Page: Changelog and Release Notes

# Changelog and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/config.json](.changeset/config.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [justfile](justfile)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/integrations/core/package.json](packages/integrations/core/package.json)
- [packages/integrations/eve/package.json](packages/integrations/eve/package.json)
- [packages/integrations/mastra/package.json](packages/integrations/mastra/package.json)
- [packages/integrations/vercel-ai/package.json](packages/integrations/vercel-ai/package.json)
- [packages/sdk-go/package.json](packages/sdk-go/package.json)
- [packages/sdk-go/sdk_version.gen.go](packages/sdk-go/sdk_version.gen.go)
- [packages/sdk-python/package.json](packages/sdk-python/package.json)
- [packages/sdk-python/pyproject.toml](packages/sdk-python/pyproject.toml)
- [packages/sdk-python/scripts/generate.py](packages/sdk-python/scripts/generate.py)
- [packages/sdk-python/scripts/smoke.py](packages/sdk-python/scripts/smoke.py)
- [packages/sdk-python/src/stagehand/_validation.py](packages/sdk-python/src/stagehand/_validation.py)
- [packages/sdk-python/tests/test_generate.py](packages/sdk-python/tests/test_generate.py)
- [packages/sdk-python/tests/test_page.py](packages/sdk-python/tests/test_page.py)
- [packages/sdk-python/uv.lock](packages/sdk-python/uv.lock)
- [packages/sdk-ts/package.json](packages/sdk-ts/package.json)

</details>



This page details the version history, release notes, and release automation architecture for Stagehand and its associated monorepo packages. It covers major and minor releases (such as v4.2.1, v4.2.0, and the v4.0.0 protocol-first redesign), cross-language SDK changes across TypeScript, Python, and Go, extension runtime updates, and the changelog for the `packages/cli` package (`browse`).

Sources: [CHANGELOG.md:1-4](), [packages/cli/CHANGELOG.md:1-3](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3]()

---

## Changelog Locations

Stagehand distributes its release history across package-level changelogs, which are consolidated by the automated release pipeline:

| Location | Content | Purpose |
| --- | --- | --- |
| `CHANGELOG.md` | Root repository log | Comprehensive history of public SDKs (TypeScript, Python, Go) and the Extension Runtime |
| `packages/sdk-ts/CHANGELOG.md` | TypeScript SDK directory | Detailed changes for `@browserbasehq/stagehand` |
| `packages/sdk-python/CHANGELOG.md` | Python SDK directory | Detailed changes for the PyPI-distributed `stagehand` package |
| `packages/sdk-go/sdk_version.gen.go` | Go SDK directory | Detailed versioning and release notes for the Go module |
| `packages/cli/CHANGELOG.md` | CLI package directory | Changelog for the `browse` CLI utility |

Sources: [CHANGELOG.md:1-4](), [packages/cli/CHANGELOG.md:1-5](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:1-5]()

---

## Version History Overview

Stagehand adheres to Semantic Versioning (SemVer). Version `4.0.0` established strict cross-language feature parity across TypeScript, Python, and Go SDKs, driven by the shared protocol schema `stagehand.v4.json` which governs JSON-RPC message passing and the extension runtime.

### Diagram: Version Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    "NaturalLanguageVersion"[""v4.2.1 Protocol-First Release""] --> "TypeScriptSDK"["packages/sdk-ts/src/index.ts"]
    "NaturalLanguageVersion" --> "PythonSDK"["packages/sdk-python/stagehand/"]
    "NaturalLanguageVersion" --> "GoSDK"["packages/sdk-go/sdk_version.gen.go"]
    "NaturalLanguageVersion" --> "ExtensionRuntime"["packages/extension/"]

    "TypeScriptSDK" --> "StagehandClass"["Stagehand.create() factory"]
    "PythonSDK" --> "AsyncClient"["AsyncStagehand (async client)"]
    "GoSDK" --> "GoGeneric"["Extract[T]() generics implementation"]
    "ExtensionRuntime" --> "ServiceWorker"["background.ts (extension service worker)"]
```

This diagram illustrates how high-level version releases map to concrete code entities:
- The TypeScript SDK exports `Stagehand.create()` in `packages/sdk-ts/src/index.ts`.
- The Python SDK implements asynchronous client patterns in `packages/sdk-python/stagehand/`.
- The Go SDK uses Go generics for `Extract[T]()` in `packages/sdk-go/`.
- The extension runtime manages background service communication via `packages/extension/`.

Sources: [CHANGELOG.md:6-35](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3](), [packages/sdk-go/sdk_version.gen.go:1-5]()

---

## Major and Recent Releases

### Version 4.2.1

The v4.2.1 patch release introduces flexible model identification handling across all SDKs and runtime layers:
- **Dynamic Model IDs:** Accepted new model IDs for supported providers without requiring a full Stagehand release, while rejecting empty or whitespace-containing IDs and letting providers report model availability [CHANGELOG.md:10-11]().

Sources: [CHANGELOG.md:6-35](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3]()

### Version 4.2.0

The v4.2.0 release introduces major feature additions, enhanced diagnostics, and robust timeout management across all SDKs:
- **PDF Export:** Added support for exporting browser pages as PDF bytes in TypeScript, Python, and Go, with configurable print settings, timeouts, and optional local file saving [CHANGELOG.md:47]().
- **Browserbase Client Options:** Added `clientOptions` / `client_options` to `browserbase.launch()` and `browserbase.connect()` [CHANGELOG.md:49]().
- **Snapshot Timeouts:** Exposed a configurable timeout option for `page.snapshot()` across all SDKs (defaulting to 20 seconds, with `0` for unlimited execution) [CHANGELOG.md:51-52]().
- **Extension Auto-Discovery:** Automatically discovers Stagehand extensions when connecting to browsers, deprecating explicit extension IDs passed into `.connect()` [CHANGELOG.md:54]().
- **WebMCP Page Hooks:** Added page-level hooks for `webmcp tools added` and `webmcp tools removed` events [CHANGELOG.md:56]().
- **Bounded Heartbeats and RPC Deadlines:** Added bounded experimental batching and RPC deadlines, along with configurable CDP heartbeats and sanitized disconnect diagnostics [CHANGELOG.md:62-64]().
- **Locator and Frame Enhancements:** Fixed locator failures in loading iframes, added per-call locator timeouts across TypeScript, Python, and Go (defaulting to 20s), and matched native XPath semantics for `text()` predicates [CHANGELOG.md:68-74]().

Sources: [CHANGELOG.md:43-74](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:2-3]()

### Version 4.1.0

Building upon the v4 protocol architecture, v4.1.0 introduced:
- **Search and Fetch Integration:** Exposed Browserbase Search and Fetch features consistently in TypeScript, Python, and Go SDKs [CHANGELOG.md:6-11]().
- **OOPIF WebMCP Support:** Discovers and invokes WebMCP tools residing inside cross-origin iframes [CHANGELOG.md:16-17]().
- **Fail-Fast Protocol Checks:** SDK clients and extension runtimes fail immediately on protocol version mismatches or missing extension components during `browserbase.connect()` [CHANGELOG.md:18-21]().
- **Lifecycle Improvements:** `stagehand.close()` respects `keepAlive` semantics, while `browser.close()` and `context.close()` force termination [CHANGELOG.md:14-15,22-23]().

Sources: [CHANGELOG.md:6-23]()

### Version 4.0.0

The 4.0.0 milestone represents the complete protocol-first redesign:
- **Multi-Language SDK Launch:** Official Python and Go SDKs launched alongside TypeScript, generated via `stagehand.v4.json` [CHANGELOG.md:1-5]().
- **Protocol-First Architecture:** Replaced tight Playwright coupling with a JSON-RPC protocol layer over CDP.
- **Removal of Legacy `agent()`:** Deprecated the legacy `agent()` API in favor of explicit `Stagehand.create()` calls and the unified `act()`, `extract()`, and `observe()` programming model [CHANGELOG.md:1-5]().

Sources: [CHANGELOG.md:1-5](), [packages/sdk-ts/package.json:2-3]()

---

## CLI Package Changelog (`browse` CLI)

The `browse` CLI (`packages/cli`) is versioned and released independently using Oclif [packages/cli/package.json:2-3]().

### Recent CLI Updates (v0.11.x)
- **v0.11.2:**
  - Added `--provider` and `--mode` flags to `browse cloud search` [packages/cli/CHANGELOG.md:7]().
- **v0.11.1:**
  - `functions init` scaffolds Stagehand projects using `@browserbasehq/stagehand` and matching `zod` versions [packages/cli/CHANGELOG.md:13]().
  - `functions publish` generates private-registry-compatible lockfiles and handles local `file:` dependencies [packages/cli/CHANGELOG.md:15-20]().
  - Fixed local browser discovery `--auto-connect` and `browse doctor` bugs related to stale debugging ports [packages/cli/CHANGELOG.md:22]().
- **v0.11.0:**
  - Added `browse cloud secrets` and `browse functions secrets` command families for managing project secrets with local HPKE encryption and function attachments [packages/cli/CHANGELOG.md:28-41]().

### Earlier CLI Releases
- **v0.10.0:** Migrated Browse CLI runtime to Stagehand v4 and removed `--return-xpath` from coordinate actions [packages/cli/CHANGELOG.md:50-51]().
- **v0.9.3:** Distributed as official multi-architecture Docker image `ghcr.io/browserbase/browse` (`linux/amd64`, `linux/arm64`) [packages/cli/CHANGELOG.md:76]().

Sources: [packages/cli/package.json:2-3](), [packages/cli/CHANGELOG.md:1-76]()

---

## Release Automation Architecture

Stagehand orchestrates multi-language releases across packages using Changesets, the Turbo build system, and automated GitHub Actions pipelines.

### Diagram: Release Pipeline (Natural Language Space to Code Entity Space)

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        "TSPackage"["packages/sdk-ts/package.json"]
        "PyProject"["packages/sdk-python/pyproject.toml"]
        "GoGen"["packages/sdk-go/sdk_version.gen.go"]
        "CliPkg"["packages/cli/package.json"]
        "ReleaseWorkflow"[".github/workflows/release.yml"]
    end
    
    subgraph "AutomationEngine"
        "Changesets"["Changesets Action .changeset/config.json"]
        "TurboTask"["Turbo Build DAG justfile"]
    end
    
    subgraph "PublishTargets"
        "NPM"["NPM Registry"]
        "PyPI"["PyPI Registry"]
        "GitHubReleases"["GitHub Release for Go Module"]
        "DockerHub"["GHCR/Docker Container Registry"]
    end
    
    "TSPackage" --> "Changesets"
    "CliPkg" --> "Changesets"
    "Changesets" --> "TurboTask"
    "ReleaseWorkflow" --> "Changesets"
    "TurboTask" --> "NPM"
    "PyProject" --> "PyPI"
    "GoGen" --> "GitHubReleases"
    "CliPkg" --> "DockerHub"
```

- **Changesets** collects version bumps and changelog fragments across packages (`packages/sdk-ts/package.json`, `packages/cli/package.json`, etc.) governed by `.changeset/config.json` [/.changeset/config.json:1-23]().
- **Turbo** and `justfile` coordinate the build DAG, triggering protocol code generation, extension compilation, and SDK bundling [justfile:11-17]().
- **Release Workflows** defined in `.github/workflows/release.yml` automate TypeScript SDK releases, browse CLI publishing, and alpha snapshot distributions [.github/workflows/release.yml:1-193]().

Sources: [.github/workflows/release.yml:1-193](), [.changeset/config.json:1-23](), [justfile:11-34](), [packages/cli/package.json:1-22](), [packages/sdk-ts/package.json:2-3](), [packages/sdk-python/pyproject.toml:1-6](), [packages/sdk-go/sdk_version.gen.go:1-5]()

---

## Summary

Stagehand's versioning strategy unifies TypeScript, Python, and Go SDKs, extension runtimes, and CLI tooling under protocol-driven release governance. Automated changelogs and Changesets integration maintain cross-language parity, enabling robust AI-powered browser automation.

Sources: [CHANGELOG.md:1-38](), [packages/cli/CHANGELOG.md:1-16](), [packages/sdk-ts/package.json:1-3]()

---

# Page: Migration Guides

# Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v3/best-practices/deployments.mdx](packages/docs/v3/best-practices/deployments.mdx)
- [packages/docs/v3/first-steps/ai-rules.mdx](packages/docs/v3/first-steps/ai-rules.mdx)
- [packages/docs/v3/first-steps/installation.mdx](packages/docs/v3/first-steps/installation.mdx)
- [packages/docs/v3/integrations/playwright.mdx](packages/docs/v3/integrations/playwright.mdx)
- [packages/docs/v3/integrations/puppeteer.mdx](packages/docs/v3/integrations/puppeteer.mdx)
- [packages/docs/v3/integrations/vercel/configuration.mdx](packages/docs/v3/integrations/vercel/configuration.mdx)
- [packages/docs/v3/migrations/v2.mdx](packages/docs/v3/migrations/v2.mdx)
- [packages/docs/v3/references/clipboard.mdx](packages/docs/v3/references/clipboard.mdx)
- [packages/docs/v3/references/context.mdx](packages/docs/v3/references/context.mdx)
- [packages/docs/v4/basics/act.mdx](packages/docs/v4/basics/act.mdx)
- [packages/docs/v4/basics/extract.mdx](packages/docs/v4/basics/extract.mdx)
- [packages/docs/v4/basics/observe.mdx](packages/docs/v4/basics/observe.mdx)
- [packages/docs/v4/best-practices/caching.mdx](packages/docs/v4/best-practices/caching.mdx)
- [packages/docs/v4/best-practices/prompting-best-practices.mdx](packages/docs/v4/best-practices/prompting-best-practices.mdx)
- [packages/docs/v4/migrations/browser-use.mdx](packages/docs/v4/migrations/browser-use.mdx)
- [packages/docs/v4/migrations/v3.mdx](packages/docs/v4/migrations/v3.mdx)
- [packages/extension/tests/cache-service.test.ts](packages/extension/tests/cache-service.test.ts)

</details>



This page provides comprehensive migration guides across major versions and alternative frameworks of Stagehand. It details transitioning from v3 to v4 (incorporating the protocol-first architecture, `Stagehand.create()`, browser factories, and result shapes), migrating from autonomous frameworks like Browser Use (`browser-use`), moving from Playwright to Stagehand v4, and reviewing legacy v2-to-v3 changes [packages/docs/v4/migrations/browser-use.mdx:8-12]().

---

## v3 to v4 Migration

Stagehand v4 is a complete architectural rebuild centered around a shared browser protocol defined in `stagehand.v4.json`. This version introduces multi-language parity (TypeScript, Python, Go) and separates browser lifecycle management from the core client instance [packages/docs/v4/migrations/browser-use.mdx:8-12]().

### Key Changes Summary

| Category           | v3 Approach                    | v4 Approach                                          |
|--------------------|-------------------------------|-----------------------------------------------------|
| **Initialization**  | `new Stagehand().init()`       | `Stagehand.create({ browser })` static factory [packages/docs/v4/migrations/v3.mdx:59]()  |
| **Browser Lifecycle** | Internal to `Stagehand` class | Explicit `browser` factories (`browserbase.launch()`) [packages/docs/v4/migrations/v3.mdx:58]() |
| **Agent API**       | `stagehand.agent()`            | **Removed.** Replaced by Code Mode or Tool Calling patterns [packages/docs/v4/migrations/v3.mdx:9-10]() |
| **Result Shapes**   | Varies by primitive            | Unified `ActResult`, `ExtractResult`, `ObserveResult` [packages/docs/v4/basics/act.mdx:107-207](), [packages/docs/v4/basics/extract.mdx:61-319](), [packages/docs/v4/basics/observe.mdx:117-162]()  |
| **Playwright Dep**  | Core dependency                | **No dependency.** Direct CDP communication [packages/docs/v3/migrations/v2.mdx:31]()  |
| **Multi-Language**  | TypeScript primary             | Parity across TS, Python, and Go [packages/docs/v4/migrations/v3.mdx:50-52]() |

Sources: [packages/docs/v4/migrations/v3.mdx:9-10](), [packages/docs/v4/migrations/v3.mdx:50-52](), [packages/docs/v4/migrations/v3.mdx:58-59](), [packages/docs/v4/basics/act.mdx:107-207](), [packages/docs/v4/basics/extract.mdx:61-319](), [packages/docs/v4/basics/observe.mdx:117-162](), [packages/docs/v3/migrations/v2.mdx:31]()

### Initialization & Browser Factories

In v4, browser management is decoupled from the Stagehand client. You must first launch a browser instance using a dedicated factory (`browserbase` or `localBrowser`) and pass that instance to `Stagehand.create()` [packages/docs/v4/migrations/v3.mdx:58-59]().

Diagram: "v4 Initialization Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Launch["Launch cloud or local browser session"]
        NL_Init["Initialize Stagehand automation client"]
    end

    subgraph "CodeEntitySpace"
        BrowserbaseLaunch["browserbase.launch()"]
        LocalBrowserLaunch["localBrowser.launch()"]
        StagehandBrowser["StagehandBrowser"]
        StagehandCreate["Stagehand.create()"]
        StagehandInstance["Stagehand_Instance"]
    end
    
    NL_Launch --> BrowserbaseLaunch
    NL_Launch --> LocalBrowserLaunch
    BrowserbaseLaunch -->|returns| StagehandBrowser
    LocalBrowserLaunch -->|returns| StagehandBrowser
    NL_Init --> StagehandCreate
    StagehandBrowser -->|passed_to| StagehandCreate
    StagehandCreate -->|returns| StagehandInstance
```

Sources: [packages/docs/v4/migrations/v3.mdx:58-59]()

### Removal of `agent()`

The `agent()` method was removed in v4 to favor deterministic code structures and explicit tool-calling patterns [packages/docs/v4/migrations/v3.mdx:9-10](). Autonomous execution loops like those found in legacy agents are replaced by:

1. **Code Mode**: A coding assistant or developer writes a deterministic Stagehand script using `act()`, `extract()`, and `observe()` once, which is then executed repeatedly [packages/docs/v4/migrations/v3.mdx:25-28]().

2. **Tool Calling**: An LLM is provided the Stagehand API as individual tools to drive the browser in real-time [packages/docs/v4/migrations/v3.mdx:197-200]().

Sources: [packages/docs/v4/migrations/v3.mdx:9-10](), [packages/docs/v4/migrations/v3.mdx:25-28](), [packages/docs/v4/migrations/v3.mdx:197-200]()

### Result Shapes

In v4, `act()`, `extract()`, and `observe()` return a unified result object containing `data` and `metadata` fields. The `metadata` field includes `actionId` and `cache` status [packages/docs/v4/basics/act.mdx:107-108](), [packages/docs/v4/basics/extract.mdx:61-62](), [packages/docs/v4/basics/observe.mdx:117-118]().

Diagram: "Result Shape Class Hierarchy"
```mermaid
classDiagram
    direction LR
    class StagehandResult {
        +data: T
        +metadata: StagehandResultMetadata
    }
    class StagehandResultMetadata {
        +actionId: string
        +cache: CacheMetadata
    }
    class CacheMetadata {
        +status: "HIT" | "MISS" | "DISABLED"
        +missReason?: string
        +count?: number
        +threshold?: number
        +tokensSaved?: CacheLlmUsage
    }
    class CacheLlmUsage {
        +inputTokens: number
        +outputTokens: number
        +totalTokens: number
    }

    StagehandResult "1" *-- "1" StagehandResultMetadata
    StagehandResultMetadata "1" *-- "1" CacheMetadata
    CacheMetadata "1" *-- "0..1" CacheLlmUsage
```

Sources: [packages/docs/v4/basics/act.mdx:107-108](), [packages/docs/v4/basics/extract.mdx:61-62](), [packages/docs/v4/basics/observe.mdx:117-118](), [packages/extension/services/cacheService.ts:166-179](), [packages/extension/services/cacheService.ts:187-194](), [packages/extension/tests/cache-service.test.ts:48-55]()

---

## Browser Use to v4 Migration

Frameworks like Browser Use rely on an autonomous `Agent` that accepts a high-level task string and runs a continuous inference loop. Stagehand v4 does not provide a black-box agent object; instead, it exposes granular browser automation primitives (`act()`, `extract()`, `observe()`) alongside deterministic Playwright-style APIs [packages/docs/v4/migrations/browser-use.mdx:8-13]().

### Why There Is No Agent

Autonomous agent loops invoke a model on every single step, introducing latency, token costs, and non-determinism even for routine tasks like navigating URLs or clicking stable CSS selectors. In v4, developers split workflows into:

- **Deterministic control flow**: Using `page.locator()` and `page.goto()` for stable UI interactions.

- **AI-driven primitives**: Calling `stagehand.act()`, `stagehand.extract()`, and `stagehand.observe()` only where semantic understanding or healing is required [packages/docs/v4/migrations/browser-use.mdx:21-25]().

### Environment Configuration Difference

Unlike Browser Use, which automatically loads `.env` files and infers API keys, Stagehand v4 requires explicit configuration. Environment variables must be loaded via external libraries (like `dotenv`) and passed explicitly to browser factories and model configurations [packages/docs/v4/migrations/browser-use.mdx:89-91]().

Sources: [packages/docs/v4/migrations/browser-use.mdx:8-13](), [packages/docs/v4/migrations/browser-use.mdx:21-25](), [packages/docs/v4/migrations/browser-use.mdx:89-91]()

---

## Playwright to v4 Migration

Stagehand v4 does not depend on Playwright. It implements a subset of standard browser automation APIs (`goto`, `evaluate`, `locator`) directly over the Chrome DevTools Protocol (CDP) [packages/docs/v3/migrations/v2.mdx:31]().

### API Differences

| Feature          | Playwright          | Stagehand v4                                |
|------------------|---------------------|---------------------------------------------|
| **Test Runner**  | `playwright test`    | Use Vitest, Jest, or standard runners       |
| **Locators**     | `page.locator()`     | `page.locator()` (supports `deepLocator`)  |
| **Navigation**   | `page.goto(url)`     | `page.goto(url)` (returns `Response`)       |
| **AI Integration**| None (requires plugins) | Native `act()`, `extract()`, `observe()` [packages/docs/v4/basics/act.mdx:30](), [packages/docs/v4/basics/extract.mdx:48](), [packages/docs/v4/basics/observe.mdx:34]()|

Sources: [packages/docs/v3/migrations/v2.mdx:31](), [packages/docs/v4/basics/act.mdx:30](), [packages/docs/v4/basics/extract.mdx:48](), [packages/docs/v4/basics/observe.mdx:34]()

---

## v2 to v3 Migration (Legacy)

For reference during deep-legacy updates, v3 introduced the following breaking changes:

- **Model Configuration**: `modelName` and `modelClientOptions` were unified into a single `model` parameter [packages/docs/v3/migrations/v2.mdx:47-85]().

- **DOM Settle Timeout**: Renamed from `domSettleTimeoutMs` to `domSettleTimeout` for consistency [packages/docs/v3/migrations/v2.mdx:87-103]().

- **Context API**: Introduced `stagehand.context` for multi-page management, replacing direct `stagehand.page` access [packages/docs/v3/migrations/v2.mdx:152-203]().

- **Init Return Value**: `stagehand.init()` changed to return `Promise<void>`, with session identifiers moved to properties like `stagehand.browserbaseSessionID` on the Stagehand instance [packages/docs/v3/migrations/v2.mdx:105-132]().

- **Caching**: `enableCaching` boolean replaced with a `cacheDir` string for local cache management [packages/docs/v3/migrations/v2.mdx:134-150]().

Sources: [packages/docs/v3/migrations/v2.mdx:47-85](), [packages/docs/v3/migrations/v2.mdx:87-103](), [packages/docs/v3/migrations/v2.mdx:105-132](), [packages/docs/v3/migrations/v2.mdx:134-150](), [packages/docs/v3/migrations/v2.mdx:152-203](), [packages/docs/v3/references/context.mdx:20-30]()

---

## Migration Checklist (v3 to v4)

- [ ] **Update Dependencies**: Change package versions to `@browserbasehq/stagehand@4.x`.

- [ ] **Refactor Initialization**: Replace `new Stagehand()` and `.init()` with `browserbase.launch()` or `localBrowser.launch()` followed by `Stagehand.create()` [packages/docs/v4/migrations/v3.mdx:58-59]().

- [ ] **Result Handling**: Adapt to unified result shapes for `act`, `extract`, and `observe` [packages/docs/v4/basics/act.mdx:107-108](), [packages/docs/v4/basics/extract.mdx:61-62](), [packages/docs/v4/basics/observe.mdx:117-118]().

- [ ] **Remove agent()**: Transition logic loops to direct `act()`, `extract()`, or code mode patterns [packages/docs/v4/migrations/v3.mdx:9-10]().

- [ ] **Session Reattachment**: Configure persistent session parameters where long-running browser sessions are required.

---

### Protocol-First Parity Architecture

Diagram: "Protocol Generation Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Schema["Define shared JSON RPC protocol schema"]
        NL_Gen["Generate multi-language client SDKs"]
    end

    subgraph "CodeEntitySpace"
        StagehandV4Json["stagehand.v4.json"]
        SdkTs["packages/sdk-ts"]
        SdkPython["packages/sdk-python"]
        SdkGo["packages/sdk-go"]
    end
    
    NL_Schema --> StagehandV4Json
    NL_Gen --> SdkTs
    NL_Gen --> SdkPython
    NL_Gen --> SdkGo
    StagehandV4Json -->|drives_codegen| SdkTs
    StagehandV4Json -->|drives_codegen| SdkPython
    StagehandV4Json -->|drives_codegen| SdkGo
    
    SdkTs ---|parity_checked| SdkPython
    SdkPython ---|parity_checked| SdkGo
```

This architecture ensures language SDKs maintain full API parity via a shared JSON-RPC protocol schema, enabling maintainable multi-language support with synchronized features and bug fixes.

Sources: [packages/docs/v4/migrations/v3.mdx:9-10](), [packages/docs/v4/migrations/v3.mdx:58-59](), [packages/docs/v4/basics/act.mdx:107-108](), [packages/docs/v4/basics/extract.mdx:61-62](), [packages/docs/v4/basics/observe.mdx:117-118]()

---

This page covers the principal migration paths for Stagehand users from legacy versions and related frameworks into the modern v4 protocol-first SDK, empowering maintainable, deterministic, and multi-language browser automation.

---

# Page: Legacy v2/v3 Feature Reference

# Legacy v2/v3 Feature Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/v2/basics/agent.mdx](packages/docs/v2/basics/agent.mdx)
- [packages/docs/v2/best-practices/computer-use.mdx](packages/docs/v2/best-practices/computer-use.mdx)
- [packages/docs/v2/configuration/evals.mdx](packages/docs/v2/configuration/evals.mdx)
- [packages/docs/v2/configuration/models.mdx](packages/docs/v2/configuration/models.mdx)
- [packages/docs/v2/first-steps/quickstart.mdx](packages/docs/v2/first-steps/quickstart.mdx)
- [packages/docs/v2/integrations/vercel/configuration.mdx](packages/docs/v2/integrations/vercel/configuration.mdx)
- [packages/docs/v2/references/agent.mdx](packages/docs/v2/references/agent.mdx)
- [packages/docs/v2/references/stagehand.mdx](packages/docs/v2/references/stagehand.mdx)
- [packages/docs/v3/basics/agent.mdx](packages/docs/v3/basics/agent.mdx)
- [packages/docs/v3/basics/evals.mdx](packages/docs/v3/basics/evals.mdx)
- [packages/docs/v3/best-practices/computer-use.mdx](packages/docs/v3/best-practices/computer-use.mdx)
- [packages/docs/v3/configuration/models.mdx](packages/docs/v3/configuration/models.mdx)
- [packages/docs/v3/first-steps/quickstart.mdx](packages/docs/v3/first-steps/quickstart.mdx)
- [packages/docs/v3/migrations/python.mdx](packages/docs/v3/migrations/python.mdx)
- [packages/docs/v3/references/agent.mdx](packages/docs/v3/references/agent.mdx)
- [packages/docs/v3/sdk/go.mdx](packages/docs/v3/sdk/go.mdx)
- [packages/docs/v3/sdk/java.mdx](packages/docs/v3/sdk/java.mdx)
- [packages/docs/v3/sdk/python.mdx](packages/docs/v3/sdk/python.mdx)
- [packages/docs/v3/sdk/ruby.mdx](packages/docs/v3/sdk/ruby.mdx)

</details>



## Purpose and Scope

This page serves as a detailed technical reference for legacy features and architectural patterns from Stagehand versions v2 and v3. These features remain documented primarily in `packages/docs/v2` and `packages/docs/v3`. It includes the formerly crucial `agent()` method and its operation modes (CUA/DOM/Hybrid), legacy interaction modes (DOM versus hybrid), the v3 Model Gateway and Model Router system for LLM selection and routing, integrations with frameworks, and references to older multi-language SDKs and their usage patterns.

Sources: 
[packages/docs/v2/basics/agent.mdx:1-15]()  
[packages/docs/v3/basics/agent.mdx:1-57]()  
[packages/docs/v3/configuration/models.mdx:10-65]()

---

## Agent Functionality (`agent()`)

In Stagehand v2 and v3, the `agent()` method was the main API for executing autonomous, multi-step AI-driven browser workflows. It converted high-level natural language instructions into sequences of browser actions, integrating observation, reasoning, and execution phases.

### Agent Creation and Configuration

The `agent()` function was called on the `stagehand` client and accepted an `AgentConfig` object enabling fine-tuned customization of the agent's behavior and capabilities:

- **`provider`**: AI backend provider such as `"openai"`, `"anthropic"` [packages/docs/v2/references/agent.mdx:26-63]().
- **`model`**: Specifies the model to use (e.g., `"claude-sonnet-4-6"`, `"computer-use-preview"`) [packages/docs/v2/references/agent.mdx:65-71]().
- **`instructions` (v2) / `systemPrompt` (v3)**: Custom system prompt guiding agent action style [packages/docs/v2/references/agent.mdx:73-74](), [packages/docs/v3/references/agent.mdx:60-62]().
- **`options`**: Provider-specific configuration such as API keys or baseURLs [packages/docs/v2/references/agent.mdx:76-81]().
- **`integrations`**: MCP (Model Context Protocol) connections allowing external tools or APIs integration [packages/docs/v2/references/agent.mdx:83-87](), [packages/docs/v3/references/agent.mdx:105-109]().
- **`tools`**: Additional custom tools to extend agent abilities [packages/docs/v2/references/agent.mdx:89-93](), [packages/docs/v3/references/agent.mdx:111-114]().

The created agent instance exposes an `.execute()` method to run instructions, returning an `AgentResult` containing status, output messages, and action traces [packages/docs/v2/references/agent.mdx:38-40](), [packages/docs/v3/references/agent.mdx:48-52]().

Sources:  
[packages/docs/v2/basics/agent.mdx:8-11]()  
[packages/docs/v2/references/agent.mdx:20-33]()  
[packages/docs/v3/basics/agent.mdx:10-15]()  
[packages/docs/v3/references/agent.mdx:29-39]()

### Agent Workflow: Bridging Natural Language to Code Entities

The following diagram illustrates how a user natural language task flows through the `agent()` API, producing execution loops between model inference and browser control operations.

```mermaid
graph TD
    NaturalLanguageTask["NaturalLanguageTask: 'apply for a job'"] --> Call["stagehand.agent(config: AgentConfig)"]
    Call --> Inst["AgentInstance"]
    Inst --> Exec["agent.execute(options: AgentExecuteOptions)"]
    
    subgraph CodeEntitySpace
        Exec --> Loop["LLMInferenceToolLoop"]
        Loop --> Act["BrowserActionExecutionEngine"]
        Act --> Obs["DOMScreenshotObservation"]
        Obs --> Eval["ProgressEvaluation"]
    end
    
    Eval -- "Incomplete" --> Loop
    Eval -- "Complete" --> Res["PromiseAgentResult"]
```
*Title: Natural Language Space to Code Entity Space: Agent Workflow*  

Sources:  
[packages/docs/v2/basics/agent.mdx:8-11]()  
[packages/docs/v2/references/agent.mdx:20-33]()  
[packages/docs/v3/basics/agent.mdx:10-15]()  
[packages/docs/v3/references/agent.mdx:29-39]()

### Legacy Agent Execution Loop

Depicting the sequential steps of the `agent()` operation, this cycle describes how user instructions are transformed into actionable browser events, observed, evaluated, and iterated until completion or max steps.

```mermaid
graph TD
    A["UserCallsAgentExecute"] --> B["AgentConfig: mode, model, systemPrompt, integrations"]
    B --> C["LLMInference"]
    C --> D["LLMOutputActionPlan"]
    D --> E["ActionExecutionEngine"]
    E --> F["BrowserInteraction: click, type, navigate"]
    F --> G["ObservePageState: DOM, Screenshot"]
    G --> H["EvaluateProgress"]
    H -- "TaskNotComplete" --> C
    H -- "TaskComplete" --> I["ReturnAgentResult"]

    subgraph AgentLoop
        C --> D --> E --> F --> G --> H
    end
```
*Title: Legacy Agent() Workflow*  

Sources:  
[packages/docs/v2/basics/agent.mdx:8-11]()  
[packages/docs/v2/references/agent.mdx:24-33]()  
[packages/docs/v3/basics/agent.mdx:10-15]()  
[packages/docs/v3/references/agent.mdx:29-39]()

---

## CUA, DOM, and Hybrid Modes

Stagehand v3 expanded agent interaction models into three distinct modes, reflecting different operational styles and model capabilities.

### Computer Use Agent (CUA) Mode

- Specialized for computer vision AI models like Google Gemini Computer Use, Anthropic Claude Computer Use, or OpenAI's Computer Using Agent.
- Operates primarily on screenshots and screen coordinate-based interactions (`click(x,y)`, `typeAt(x,y)`) rather than DOM element targeting.
- Activated via `mode: "cua"` in the agent config.
- Requires browser viewport configuration (default recommended 1288x711).
- Feature restrictions exist (e.g., no streaming or variables support) but provides powerful visual navigation [packages/docs/v3/basics/agent.mdx:58-61](), [packages/docs/v3/best-practices/computer-use.mdx:36-42]().

### DOM Mode

- Conventional approach using DOM element selectors and Playwright-like actions.
- Compatible with any LLM model.
- Supports advanced features such as streaming output, callbacks, message continuation, and abort signals.
- Enabled by `mode: "dom"` or by default for non-hybrid capable models [packages/docs/v3/basics/agent.mdx:41-57](), [packages/docs/v3/references/agent.mdx:123-141]().

### Hybrid Mode

- Combines DOM tools with coordinate-based screen tools.
- Enables best-of-both-worlds accuracy for natural language automation workflows.
- Requires models with reliable coordinate prediction capabilities, such as Anthropic Claude variants, OpenAI GPT-5.4 series, or Google Gemini 3 series.
- Requires `experimental: true` flag in the Stagehand constructor.
- Activated via `mode: "hybrid"` [packages/docs/v3/basics/agent.mdx:126-128](), [packages/docs/v3/basics/agent.mdx:140](), [packages/docs/v3/references/agent.mdx:123-141]().

Sources:  
[packages/docs/v3/basics/agent.mdx:37-140]()  
[packages/docs/v3/references/agent.mdx:123-141]()  
[packages/docs/v3/best-practices/computer-use.mdx:36-42]()

### Mapping Natural Language Intent to Agent Mode Configuration

```mermaid
graph TD
    NLIntent["UserIntent: 'VisualBrowserControl'"] --> Config["AgentConfigObject"]
    Config --> ModeSelector["modeProperty"]
    
    subgraph CodeEntitySpace
        ModeSelector -->|"mode: 'dom'"| DOMTools["DOMTools: act, fillForm"]
        ModeSelector -->|"mode: 'cua'"| CUATools["CUATools: ScreenshotAndCoordinates"]
        ModeSelector -->|"mode: 'hybrid'"| HybTools["HybridTools: DOMPlusCoordinates"]
    end
```
*Title: Natural Language Space to Code Entity Space: Agent Modes*  

Sources:  
[packages/docs/v3/basics/agent.mdx:37-57]()  
[packages/docs/v3/references/agent.mdx:123-141]()  
[packages/docs/v3/best-practices/computer-use.mdx:36-42]()

### v3 Agent Modes Summary

```mermaid
graph TD
    subgraph AgentModesV3
        A["DOMMode"] --> A1["UsesDOMTools: act, fillForm"]
        A1 --> A2["WorksWithAnyLLM"]
        A1 --> A3["SupportsStreamingCallbacksStructuredOutput"]

        B["CUAMode"] --> B1["UsesCoordinateBasedActionsFromScreenshots"]
        B1 --> B2["RequiresSpecializedCUAModels"]
        B2 --> B3["LimitedFeatureSupport"]
        B3 --> B4["RequiresViewportConfiguration"]

        C["HybridMode"] --> C1["CombinesDOMAndCoordinateTools"]
        C1 --> C2["RequiresReliableCoordinateModels"]
        C2 --> C3["SupportsFullFeatureSet"]
        C2 --> C4["RequiresExperimentalTrue"]
    end
```
*Title: v3 Agent Modes*  

Sources:  
[packages/docs/v3/basics/agent.mdx:37-140]()  
[packages/docs/v3/references/agent.mdx:123-141]()  
[packages/docs/v3/best-practices/computer-use.mdx:36-42]()

---

## Model Gateway and Model Router (v3)

The v3 architecture introduced the **Model Gateway** and **Model Router**, representing key improvements in LLM provider integration and cost optimization:

- **Model Gateway:** A Browserbase-hosted proxy service allowing users to access multiple providers (OpenAI, Anthropic, Google) via a single Browserbase API key. This abstracts away individual provider keys and billing [packages/docs/v3/configuration/models.mdx:19-44]().
- **Model Router (`model: "auto"`):** Automatically selects the most suitable and cost-effective model for each operation (`act`, `extract`, `observe`). This typically reduces inference cost by 30–40% while maintaining accuracy and requiring no code changes [packages/docs/v3/configuration/models.mdx:43-111]().

The Model Gateway supports per-call and session-wide model selection with bidding between providers handled server-side, allowing clients to maintain simple configurations and gain seamless model upgrades [packages/docs/v3/configuration/models.mdx]().

Sources:
[packages/docs/v3/configuration/models.mdx:10-183]()

---

## Integrations

Legacy v2/v3 supported integrations connecting Stagehand with external frameworks and AI agent orchestration platforms:

- **Convex Integration:** Embedded AI-powered browser automation into Convex backend actions, leveraging Zod schema definitions and TypeScript support [packages/docs/v3/integrations/convex/introduction.mdx]().
- **LangChain & CrewAI:** Provided adapter layers exposing Stagehand's primary primitives—`act`, `extract`, `observe`—as callable tools in these frameworks for dynamic orchestration.

Sources:
[packages/docs/v3/integrations/convex/introduction.mdx:10-20]()

---

## Older SDK Language References

The legacy v2 and v3 documentation covers older official SDKs for multiple languages before the v4 protocol-first redesign. These SDKs used direct client-server REST/JSON-RPC calls or run local servers for browser orchestration.

- **Python SDK**: Asyncio-based Python client `AsyncStagehand`, installed via `uv pip install stagehand`. Supports session lifecycles, navigation, `act`, `extract`, `observe`, and `agent()` calls [packages/docs/v3/sdk/python.mdx:10-177]().
- **Go SDK**: Strongly typed Go client (`stagehand-go`) with `NewClient()`, supporting sessions and automation via Go idioms and contexts [packages/docs/v3/sdk/go.mdx:20-130]().
- **Ruby SDK**: Ruby gem `stagehand` with synchronous and streaming API support, handling robust error subclasses [packages/docs/v3/sdk/ruby.mdx:30-130]().
- **Java SDK**: Maven/Gradle-based Java client exposing full Stagehand APIs with session management and `StagehandOkHttpClient` initialization [packages/docs/v3/sdk/java.mdx:30-130]().

Sources:
[packages/docs/v3/sdk/python.mdx:1-177]()  
[packages/docs/v3/sdk/go.mdx:1-150]()  
[packages/docs/v3/sdk/ruby.mdx:1-130]()  
[packages/docs/v3/sdk/java.mdx:1-130]()

---

# Summary

This legacy reference highlights the v2 and v3 era of Stagehand characterized by:

- The autonomous AI-driven `agent()` method with support for computer use agents (CUA), DOM, and hybrid modes.
- Seamless model management via the Model Gateway and cost-optimizing Model Router.
- Integrations enabling Stagehand as a tool within broader AI orchestration frameworks.
- Rich SDK implementations for multiple languages providing the foundation for v4 extensions.

Understanding these legacy foundations aids in migrating to the v4 protocol-first architecture and retaining compatibility with earlier workflows and integrations.

Sources:
[packages/docs/v2/basics/agent.mdx:1-199]()  
[packages/docs/v3/basics/agent.mdx:1-182]()  
[packages/docs/v3/configuration/models.mdx:10-183]()

---

# Sources

- [packages/docs/v2/basics/agent.mdx:1-199]()  
- [packages/docs/v2/references/agent.mdx:1-93]()  
- [packages/docs/v3/basics/agent.mdx:1-182]()  
- [packages/docs/v3/references/agent.mdx:1-184]()  
- [packages/docs/v3/configuration/models.mdx:10-183]()  
- [packages/docs/v3/best-practices/computer-use.mdx:1-193]()  
- [packages/docs/v3/sdk/python.mdx:1-177]()  
- [packages/docs/v3/sdk/go.mdx:1-150]()  
- [packages/docs/v3/sdk/ruby.mdx:1-130]()  
- [packages/docs/v3/sdk/java.mdx:1-130]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/bin/run.js](packages/cli/bin/run.js)
- [packages/cli/skills/browse/SKILL.md](packages/cli/skills/browse/SKILL.md)
- [packages/cli/src/commands/cloud/search.ts](packages/cli/src/commands/cloud/search.ts)
- [packages/cli/src/commands/screenshot.ts](packages/cli/src/commands/screenshot.ts)
- [packages/cli/src/commands/snapshot.ts](packages/cli/src/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/snapshot.ts](packages/cli/src/lib/driver/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/types.ts](packages/cli/src/lib/driver/commands/types.ts)
- [packages/cli/tests/cli-cloud-contract.test.ts](packages/cli/tests/cli-cloud-contract.test.ts)
- [packages/evals/README.md](packages/evals/README.md)
- [packages/evals/core/targets/browserbase.ts](packages/evals/core/targets/browserbase.ts)
- [packages/evals/framework/providerConcurrency.ts](packages/evals/framework/providerConcurrency.ts)
- [packages/evals/framework/runner.ts](packages/evals/framework/runner.ts)
- [packages/evals/framework/verifierAdapter.ts](packages/evals/framework/verifierAdapter.ts)
- [packages/evals/tests/core/browserbase-target.test.ts](packages/evals/tests/core/browserbase-target.test.ts)
- [packages/evals/tests/framework/providerConcurrency.test.ts](packages/evals/tests/framework/providerConcurrency.test.ts)
- [packages/evals/tests/framework/runnerProgressEvents.test.ts](packages/evals/tests/framework/runnerProgressEvents.test.ts)
- [packages/evals/tests/tui/run.test.ts](packages/evals/tests/tui/run.test.ts)
- [packages/evals/tui/commands/core.ts](packages/evals/tui/commands/core.ts)
- [packages/evals/tui/commands/run.ts](packages/evals/tui/commands/run.ts)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)

</details>



This leaf page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Stagehand repository (https://github.com/browserbase/stagehand). It details the internal architecture, protocol-first design, multi-language SDK parity, evaluation systems, and tooling across the monorepo.

---

## Core System Terms

### V4 (Protocol-First Architecture)
The major v4 version of Stagehand, centered around a shared browser protocol defined in JSON schema. This architecture enables multi-language parity (TypeScript, Python, Go) by decoupling SDK client wrappers from the browser runtime engine.

- **Protocol Definition**: Specified in the JSON schema file `[packages/protocol/stagehand.v4.json:1-20]()`. This schema formally describes JSON-RPC methods like `stagehand.act`, `stagehand.observe`, `stagehand.extract`, and others.  
- **Implementation**: SDK libraries act as thin JSON-RPC clients communicating with a browser extension service worker that implements the runtime logic and communicates with the browser via CDP.

**Code pointers:**  
- Protocol schema: `[packages/protocol/stagehand.v4.json:1-20]()`  
- Example usage and SDK layering: `[README.md:53-89]()`  

Sources: `[packages/protocol/stagehand.v4.json:1-20]()`, `[README.md:53-89]()`

---

### Understudy
Understudy is an internal browser abstraction layer that provides a Playwright-like API to Stagehand’s runtime. It communicates directly over Chrome DevTools Protocol (CDP) without relying on Playwright or Puppeteer as dependencies.

- **Responsibilities**: Handling frame navigation, context management, event routing, shadow DOM traversal, and element locator translation.  
- **CDP Integration**: Manages raw CDP sessions for frames and browser targets, enabling fine-grained command execution and state tracking.

**Code pointers:**  
- Generated Pydantic/Wire models and runtime options: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]()`

---

### CUA (Computer Use Agent)
CUA refers to legacy model modes from v3, predicated on specialized vision-language models that operate as end-to-end computer-use agents. They capture the concept of having an AI model controlling the browser visually and semantically.

- Replaced in v4 by protocol-first, code-centric onboarding with explicit `act()`, `extract()`, and `observe()` calls, and multi-language SDK parity.  

**Code pointers:**  
- Model configuration schemas: `[packages/protocol/schemas.ts:35-46]()`  

Sources: `[packages/protocol/schemas.ts:35-46]()`

---

### CDP (Chrome DevTools Protocol)
Chrome DevTools Protocol is the underlying communication protocol Stagehand uses to control Chromium-based browsers. It enables sending commands, receiving events, and managing browser state.

- **Event subscription**: Extensions subscribe to CDP events via target routing.  
- **Command routing**: CDP connections are managed and multiplexed for multiple targets including OOPIF frames.

**Code pointers:**  
- Protocol configuration and schemas: `[packages/protocol/schemas.ts:1-60]()`  

Sources: `[packages/protocol/schemas.ts:1-60]()`

---

### OOPIF (Out-of-Process IFrame)
OOPIFs are iframes rendered in separate browser processes. This separation isolates frame execution for security and performance.

- Stagehand natively supports interaction with OOPIFs by tracking and routing commands to distinct CDP connections per frame.  
- Traversal through OOPIFs and shadow DOMs is handled by the advanced locator system called `deepLocator`.

**Code pointers:**  
- Protocol definitions for page navigation: `[packages/protocol/stagehand.v4.json:113-138]()`  

Sources: `[packages/protocol/stagehand.v4.json:113-138]()`

---

### Model Gateway
A Browserbase-hosted service that provides unified access to multiple top-tier LLM providers (OpenAI, Anthropic, Google) via a single API key.

- Automatically routes model inference requests, allowing developers to specify model routing preferences for transparent selection and fallback without worrying about provider-specific details.

**Code pointers:**  
- Model definitions in protocol: `[packages/protocol/schemas.ts:7-46]()`  

Sources: `[packages/protocol/schemas.ts:7-46]()`

---

### FrameRegistry
An internal registry maintaining the topology of frames and their relationships, including cross-process frames in OOPIF scenarios.

- Tracks parents, children, and root frame swaps to manage DOM and event routing correctly.  
- Enables correct mapping of frame values to their corresponding communication sessions.

**Code pointers:**  
- Context and page schemas: `[packages/protocol/stagehand.v4.json:113-151]()`  

Sources: `[packages/protocol/stagehand.v4.json:113-151]()`

---

### CdpConnection
The manager for WebSocket connections to Chromium's CDP endpoints. Responsible for command dispatch, event listening, and multiplexing across multiple browser targets.

- Used extensively within the extension runtime and tests to establish reliable browser communication.

**Code pointers:**  
- Protocol configuration: `[packages/protocol/schemas.ts:1-20]()`  

Sources: `[packages/protocol/schemas.ts:1-20]()`

---

### MCP (Model Context Protocol) & stdio-server
MCP is an open protocol allowing LLMs to interact with external tools. Stagehand implements MCP-based integration servers that use:

- **stdio-server transport**: A standard I/O based JSON-RPC server that agents like Claude or Codex use to communicate with Stagehand tooling.  
- These servers expose commands over MCP for agent code-mode tool calling.

**Code pointers:**  
- CLI and CLI skills integration: `[packages/cli/README.md:1-46]()`  

Sources: `[packages/cli/README.md:1-46]()`

---

### Facade Pattern
Used in integration packages to provide a simplified, unified interface exposing Stagehand’s browser automation capabilities to external AI frameworks.

- Wraps low-level SDK calls with a consistent tool contract for agent frameworks.  
- Abstracts complexity of browser session management, protocol calls, and retry/backoff logic.

**Code pointers:**  
- Evaluation framework runner: `[packages/evals/framework/runner.ts:1-64]()`  

Sources: `[packages/evals/framework/runner.ts:1-64]()`

---

## Automation Primitives & SDK Concepts

### act()
The primary semantic action primitive where instructions — either natural-language or structured `Action` objects — execute browser interactions like clicking or navigation.

- Employs self-healing to adapt to UI changes without failing scripts.  
- Supports options such as explicit locators, variables, timeouts, and cache overrides.

**Code pointers:**  
- Act options and result definitions: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]()`  
- Runtime invocation: `[README.md:73-76]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]`, `[README.md:73-76]()`

---

### extract()
An extraction primitive that pulls structured data from pages by validating results against language-native schemas (Zod in TS, Pydantic in Python, Go structs).

- Ensures type safety and reliability of data extraction with customizable schemas passed to the API method.

**Code pointers:**  
- Generated models and extraction logic: `[packages/sdk-python/src/stagehand/_generated/models.py:1-66]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:1-66]()`

---

### observe()
Used to discover actionable page elements, returning a list of structured `Action` objects describing UI elements.

- Enables the deterministic observe+act pattern where observed actions can be replayed reliably without further inference for speed and cost reduction.

**Code pointers:**  
- Action and observe models: `[packages/sdk-python/src/stagehand/_generated/models.py:107-141]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:107-141]()`

---

### Code Mode vs. Tool Calling
- **Code Mode**: An assistant or user writes a standalone Stagehand script once (using `act`, `extract`, `observe`) for deterministic execution.  
- **Tool Calling**: An LLM interacts live, driving the browser by calling Stagehand APIs step-by-step as external tools, often through MCP or facade layers.

**Code pointers:**  
- Quickstart script workflows: `[README.md:53-89]()`  

Sources: `[README.md:53-89]()`

---

### StagehandBrowser
The main browser handle returned by factory methods such as local launch options or remote browserbase launch.

- Manages one or more browser contexts, connection lifecycle, and provides methods to open pages, control sessions, and shutdown the browser instance.

**Code pointers:**  
- Instantiation examples: `[README.md:58-64]()`  

Sources: `[README.md:58-64]()`

---

### experimentalBatch()
A batch API for executing multiple Stagehand operations in a single combined request to optimize socket round-trips and inference latency.

- Primarily exposed in TypeScript SDK and used internally in advanced workflows.

**Code pointers:**  
- Published package contracts: `[packages/sdk-ts/tests/packageContract.test.ts:1-60]()`  

Sources: `[packages/sdk-ts/tests/packageContract.test.ts:1-60]()`

---

### AISdkClient
Abstracts communication with LLM model providers. Used internally by SDKs to route requests to official APIs or to Browserbase’s Model Gateway.

- Supports multiple LLM providers with pluggable key management and API endpoint overrides.

**Code pointers:**  
- Evaluation framework runner options: `[packages/evals/framework/runner.ts:107-137]()`  

Sources: `[packages/evals/framework/runner.ts:107-137]()`

---

### refs & deepLocator
- **refs** are compact stable references to accessibility tree elements generated by snapshots. They enable fast, robust element targeting without brittle selectors.  
- **deepLocator** is a runtime capability to traverse closed shadow DOMs and Out-of-Process IFrames (OOPIFs) for locating elements more reliably than standard selectors.

**Code pointers:**  
- Protocol schemas for locators: `[packages/sdk-python/src/stagehand/_generated/models.py:50-51]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:50-51]()`

---

## Infrastructure, CLI & Tooling

### Browserbase Cache
A server-side caching layer on Browserbase cloud that stores results of AI calls (`act`, `observe`, `extract`) to dramatically reduce inference costs and speed up repeated runs.

- Managed automatically when running through Browserbase APIs.

**Code pointers:**  
- Caching parameter definitions: `[packages/sdk-python/src/stagehand/_generated/models.py:63-65]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:63-65]()`

---

### browse daemon & CLI
The command line interface for browser automation.

- Runs a lightweight daemon to maintain browser sessions, cookie state, and open tabs across CLI commands.  
- Supports commands for snapshotting, element interaction, and cloud resource management.

**Code pointers:**  
- CLI commands and description: `[packages/cli/README.md:23-46]()`  

Sources: `[packages/cli/README.md:23-46]()`

---

### Browse.sh Skills
Cataloged automation skills discoverable and installable via the CLI.

- Each skill teaches the agent how to interact with specific websites or APIs.  
- Skills enable reuse of automation recipes and facilitate agent capability extensions.

**Code pointers:**  
- CLI skill definitions: `[packages/cli/skills/browse/SKILL.md:1-34]()`  

Sources: `[packages/cli/skills/browse/SKILL.md:1-34]()`

---

### install ID
A unique identifier generated and used by the CLI and evaluation systems for telemetry, usage attribution, and diagnostics.

**Code pointers:**  
- Generated models validation: `[packages/sdk-python/tests/test_generated_models.py:1-45]()`  

Sources: `[packages/sdk-python/tests/test_generated_models.py:1-45]()`

---

### Changeset
A multi-package versioning and changelog management tool used throughout the monorepo.

- Stagehand uses Changesets with standard patch/minor/major semver tagging.  
- Ensures coordinated changelogs and version bumps across TypeScript, Python, and Go packages.

**Code pointers:**  
- Generated Pydantic tests: `[packages/sdk-python/tests/test_generated_models.py:53-85]()`  

Sources: `[packages/sdk-python/tests/test_generated_models.py:53-85]()`

---

### Turbo
The monorepo’s high-performance build orchestrator.

- Manages the task dependency graph, ensuring protocol generation occurs before extension and SDK builds.  
- Configured via workspace declarations.

**Code pointers:**  
- Package contract tests: `[packages/sdk-ts/tests/packageContract.test.ts:1-25]()`  

Sources: `[packages/sdk-ts/tests/packageContract.test.ts:1-25]()`

---

### CTRF (Common Test Report Format)
A test reporting format standardized for CI pipelines to unify test summaries and coverage reports.

**Code pointers:**  
- Evaluation TUI command implementation: `[packages/evals/tui/commands/run.ts:1-51]()`  

Sources: `[packages/evals/tui/commands/run.ts:1-51]()`

---

### ast-grep & oxlint
- **ast-grep** is a static analysis tool used to enforce SDK parity rules across TypeScript, Python, and Go.  
- **oxlint** is a performant linter configured in the workspace to enforce consistent code style.

**Code pointers:**  
- Evaluation runner tests: `[packages/evals/tests/tui/run.test.ts:1-30]()`  

Sources: `[packages/evals/tests/tui/run.test.ts:1-30]()`

---

### pnpm catalog, just, and uv
- **pnpm catalog** centrally manages dependency versions for the monorepo’s numerous packages.  
- **just** is a command runner orchestrating dev, build, lint, test, and release workflows.  
- **uv** manages dependency resolution and virtual environments for the Python SDK.

**Code pointers:**  
- Python model tests: `[packages/sdk-python/tests/test_generated_models.py:1-25]()`  

Sources: `[packages/sdk-python/tests/test_generated_models.py:1-25]()`

---

## Evaluation Framework & Benchmarks

### V3Evaluator & Verifier
Core components in the evaluation framework responsible for evaluating agent-generated trajectories against formal rubrics.

- **V3Evaluator** executes test runs using tasks and agents.  
- **Verifier** applies rubric scoring rules and gates to measure success/failure per step or trajectory.

**Code pointers:**  
- Evaluation command tests: `[packages/evals/tests/tui/run.test.ts:1-30]()`  

Sources: `[packages/evals/tests/tui/run.test.ts:1-30]()`

---

### BenchHarness
Interface defining how external agent harnesses integrate into the evaluation system.

- Provides execution APIs to run agents inside eval tasks, exposing Stagehand tools.

**Code pointers:**  
- Evaluation quickstart docs: `[packages/evals/README.md:1-45]()`  

Sources: `[packages/evals/README.md:1-45]()`

---

### Trajectory, Rubric, and ToolSurface
- **Trajectory**: A recorded sequence of agent steps, actions, and states during an eval run.  
- **Rubric**: Defines scoring criteria and metrics to evaluate success/failure of the trajectory.  
- **ToolSurface**: Defines the available agent tools/interfaces used in evaluating the agent's behavior.

**Code pointers:**  
- Evaluation run options and configuration: `[packages/evals/framework/runner.ts:107-137]()`  

Sources: `[packages/evals/framework/runner.ts:107-137]()`

---

### Core Tier
The deterministic tier of evaluation tasks focusing on SDK correctness and reproducibility, separated from agent-based suites.

- Tasks discovered through filesystem auto-discovery.  
- Provides foundational tests to ensure SDK components operate properly.

**Code pointers:**  
- Discovery and task definition in runner: `[packages/evals/framework/runner.ts:164-184]()`  

Sources: `[packages/evals/framework/runner.ts:164-184]()`

---

### Evaluation Datasets & Benchmarks
- **OdysseysBench**, **WebTailBench**, **OnlineMind2Web**, and **HardBenchmark**: Standardized agent evaluation datasets and suites designed to stress-test browser automation reliability.

**Code pointers:**  
- Evaluation bench planner runner: `[packages/evals/README.md:1-45]()`  

Sources: `[packages/evals/README.md:1-45]()`

---

### Braintrust
A telemetry, logging, and tracing platform integrated with Stagehand’s evaluation system.

- Captures detailed logs on eval runs, prompts, conversation states, and token usage.

**Code pointers:**  
- Evaluation runner tracing setup: `[packages/evals/framework/runner.ts:34-44]()`  

Sources: `[packages/evals/framework/runner.ts:34-44]()`

---

## System Architecture Diagrams

### V4 Protocol-First Execution Flow

Mapping the relationship between natural language API calls made by SDK users and the underlying code components managing protocol, runtime, and browser interaction:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Act["stagehand.act('click login')"] --> TS_SDK["Stagehand.create() / SDK Client"]
    end

    subgraph "CodeEntitySpace"
        TS_SDK --> ProtocolGen["Protocol schema: stagehand.v4.json"]
        ProtocolGen -- "JSON-RPC calls" --> ServiceWorker["startStagehandServiceWorker()"]
        ServiceWorker -- "RPC routing" --> Runtime["createStagehandRuntime()"]
        Runtime -- "UnderstudyRuntimePage API" --> DomHandler["Page.goTo(), click(), etc."]
    end

    DomHandler -- "CDP commands/events" --> BrowserAction["Browser/Tab Browser State"]
```

Sources: `[packages/protocol/stagehand.v4.json:1-20]()`, `[README.md:53-89]()`

---

### Integration Facade Architecture

Illustrates integration of external AI frameworks with Stagehand through the facade pattern and MCP transport:

```mermaid
graph BT
    subgraph "NaturalLanguageSpace"
        AgentClaude["ClaudeCode Agent"]
        AgentMastra["Mastra Agent"]
    end

    subgraph "CodeEntitySpace"
        AgentClaude --> StdioServer["stdio-server.ts (MCP Transport)"]
        AgentMastra --> Facade["packages/evals/framework/runner.ts Facade Pattern"]
        StdioServer --> Facade
        Facade --> BenchHarness["BenchHarness.execute() Interface"]
        BenchHarness --> StagehandCore["Stagehand Core SDK"]
    end
```

Sources: `[packages/evals/framework/runner.ts:1-64]()`, `[README.md:53-89]()`

---

## Tooling & Configuration Summary

| Term               | Definition                                                                                            | Code Pointer                                              |
|--------------------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **AISdkClient**    | LLM provider abstraction client used across SDKs for multi-provider model calls.                     | `[packages/evals/framework/runner.ts:107-137]()` |
| **BenchHarness**   | Interface for integrating external agent harnesses into the eval system.                             | `[packages/evals/README.md:1-45]()`          |
| **Braintrust**     | Telemetry and tracing platform for evaluation logs and metrics.                                      | `[packages/evals/framework/runner.ts:34-44]()`      |
| **Core Tier**      | Deterministic evaluation tier focusing on SDK correctness.                                          | `[packages/evals/framework/runner.ts:164-184]()`             |
| **CTRF**           | Common Test Report Format used in CI for unified reporting.                                          | `[packages/evals/tui/commands/run.ts:1-51]()`                                    |
| **CdpConnection**  | Manages WebSocket connections and command routing for Chrome DevTools Protocol.                      | `[packages/protocol/schemas.ts:1-20]()`|
| **FrameRegistry**  | Tracks iframe/OOPIF frame topology for correct DOM and event routing.                                | `[packages/protocol/stagehand.v4.json:113-151]()`  |
| **MCP**            | Model Context Protocol enabling LLM-tool interop over JSON-RPC.                                     | `[packages/cli/README.md:1-46]()`                           |
| **StagehandBrowser**| Main browser session handle returned by factory functions.                                         | `[README.md:58-64]()`                                          |
| **ToolSurface**    | Declares agent tool boundaries and interface for evaluation.                                        | `[packages/evals/framework/runner.ts:107-137]()`                      |
| **Trajectory**     | Recorded agent execution path during eval runs.                                                    | `[packages/evals/framework/runner.ts:1-64]()`          |
| **Verifier**       | Evaluates and scores trajectories using Rubrics within the eval framework.                          | `[packages/evals/tests/tui/run.test.ts:1-30]()`   |
| **deepLocator**    | Locator that traverses closed Shadow DOMs and OOPIF frames for robust element targeting.            | `[packages/sdk-python/src/stagehand/_generated/models.py:50-51]()`                    |
| **experimentalBatch**| Batch API in TS SDK to execute multiple browser operations in one request.                        | `[packages/sdk-ts/tests/packageContract.test.ts:1-60]()`       |
| **oxlint**         | High-performance linter configured for Stagehand codebase consistency and style.                   | `[packages/evals/tests/tui/run.test.ts:1-30]()`                                       |
| **stdio-server**   | Standard I/O JSON-RPC transport server for MCP integrations with external agent frameworks.         | `[packages/cli/README.md:1-46]()`                           |
| **pnpm catalog**   | Central dependency version management in the monorepo.                                            | `[packages/sdk-python/tests/test_generated_models.py:1-25]()`                             |
| **just**           | Command runner used to orchestrate builds, tests, linting, and releases.                          | `[packages/sdk-python/tests/test_generated_models.py:1-25]()`                                    |
| **uv**             | Python environment and dependency manager used in Python SDK workflows.                             | `[packages/sdk-python/tests/test_generated_models.py:1-25]()`                                    |

---

# End of Glossary

Sources:  
- [README.md:53-89]()  
- [packages/cli/skills/browse/SKILL.md:1-34]()  
- [packages/cli/README.md:1-46]()  
- [packages/evals/README.md:1-45]()  
- [packages/evals/framework/runner.ts:1-184]()  
- [packages/evals/tests/tui/run.test.ts:1-30]()  
- [packages/sdk-python/src/stagehand/_generated/models.py:26-141]()  
- [packages/protocol/stagehand.v4.json:1-151]()  
- [packages/protocol/schemas.ts:1-46]()  
- [packages/sdk-ts/tests/packageContract.test.ts:1-60]()  
- [packages/sdk-python/tests/test_generated_models.py:1-85]()  
- [packages/evals/tui/commands/run.ts:1-51]()