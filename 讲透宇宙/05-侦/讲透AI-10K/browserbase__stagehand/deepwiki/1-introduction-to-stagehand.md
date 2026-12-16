<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 1 Introduction to Stagehand · fetched 2026-11-19 -->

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

