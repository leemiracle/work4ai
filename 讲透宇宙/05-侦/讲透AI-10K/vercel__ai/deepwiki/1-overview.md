<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/00-introduction/index.mdx](content/docs/00-introduction/index.mdx)
- [content/providers/01-ai-sdk-providers/70-perplexity.mdx](content/providers/01-ai-sdk-providers/70-perplexity.mdx)
- [content/providers/02-ai-sdk-harnesses/index.mdx](content/providers/02-ai-sdk-harnesses/index.mdx)
- [examples/ai-functions/src/decide/anthropic/basic.ts](examples/ai-functions/src/decide/anthropic/basic.ts)
- [examples/ai-functions/src/embed-many/perplexity/basic.ts](examples/ai-functions/src/embed-many/perplexity/basic.ts)
- [examples/ai-functions/src/embed/perplexity/basic.ts](examples/ai-functions/src/embed/perplexity/basic.ts)
- [examples/ai-functions/src/generate-text/perplexity/search-queries.ts](examples/ai-functions/src/generate-text/perplexity/search-queries.ts)
- [examples/ai-functions/src/stream-text/perplexity/search-queries.ts](examples/ai-functions/src/stream-text/perplexity/search-queries.ts)
- [examples/harness-e2e-next/app/page.tsx](examples/harness-e2e-next/app/page.tsx)
- [examples/harness-e2e-next/tsconfig.json](examples/harness-e2e-next/tsconfig.json)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/README.md](packages/ai/README.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/langchain/CHANGELOG.md](packages/langchain/CHANGELOG.md)
- [packages/langchain/package.json](packages/langchain/package.json)
- [packages/llamaindex/CHANGELOG.md](packages/llamaindex/CHANGELOG.md)
- [packages/llamaindex/package.json](packages/llamaindex/package.json)
- [packages/perplexity/src/index.ts](packages/perplexity/src/index.ts)
- [packages/perplexity/src/lazy-schemas.test.ts](packages/perplexity/src/lazy-schemas.test.ts)
- [packages/perplexity/src/perplexity-agent-api.ts](packages/perplexity/src/perplexity-agent-api.ts)
- [packages/perplexity/src/perplexity-decision-model.test.ts](packages/perplexity/src/perplexity-decision-model.test.ts)
- [packages/perplexity/src/perplexity-decision-model.ts](packages/perplexity/src/perplexity-decision-model.ts)
- [packages/perplexity/src/perplexity-embedding-model-options.ts](packages/perplexity/src/perplexity-embedding-model-options.ts)
- [packages/perplexity/src/perplexity-embedding-model.test.ts](packages/perplexity/src/perplexity-embedding-model.test.ts)
- [packages/perplexity/src/perplexity-embedding-model.ts](packages/perplexity/src/perplexity-embedding-model.ts)
- [packages/perplexity/src/perplexity-language-model-options.ts](packages/perplexity/src/perplexity-language-model-options.ts)
- [packages/perplexity/src/perplexity-language-model.test.ts](packages/perplexity/src/perplexity-language-model.test.ts)
- [packages/perplexity/src/perplexity-language-model.ts](packages/perplexity/src/perplexity-language-model.ts)
- [packages/perplexity/src/perplexity-provider.ts](packages/perplexity/src/perplexity-provider.ts)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/rsc/CHANGELOG.md](packages/rsc/CHANGELOG.md)
- [packages/rsc/package.json](packages/rsc/package.json)
- [packages/rsc/tests/e2e/next-server/CHANGELOG.md](packages/rsc/tests/e2e/next-server/CHANGELOG.md)
- [packages/svelte/CHANGELOG.md](packages/svelte/CHANGELOG.md)
- [packages/svelte/package.json](packages/svelte/package.json)
- [packages/vue/CHANGELOG.md](packages/vue/CHANGELOG.md)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/vue/src/TestChatAppendAttachmentsComponent.vue](packages/vue/src/TestChatAppendAttachmentsComponent.vue)
- [packages/vue/src/TestChatAttachmentsComponent.vue](packages/vue/src/TestChatAttachmentsComponent.vue)
- [packages/vue/src/TestChatPrepareRequestBodyComponent.vue](packages/vue/src/TestChatPrepareRequestBodyComponent.vue)
- [packages/vue/src/TestChatUrlAttachmentsComponent.vue](packages/vue/src/TestChatUrlAttachmentsComponent.vue)
- [skills/update-harness-dependencies/SKILL.md](skills/update-harness-dependencies/SKILL.md)
- [tools/verify-harness-adapter-deps.mjs](tools/verify-harness-adapter-deps.mjs)

</details>



This document provides a high-level introduction to the AI SDK repository architecture, package structure, and core design principles. The AI SDK is a modular TypeScript framework for building AI-powered applications with unified interfaces to multiple AI providers and reactive UI framework integrations [packages/ai/package.json:1-10]().

For detailed information about specific subsystems, see:
- Architecture and Design Principles: [Architecture and Design Principles](#1.1) — Layered architecture, Provider-V4 specification, LanguageModelV4 interface, OpenAI-Compatible bridge, tool execution model, streaming architecture, and four-level message architecture.
- Package Structure and Organization: [Package Structure and Organization](#1.2) — Monorepo layout with 20+ SDK packages, 50+ examples, category classification, workspace dependencies, and internal development tools.

Sources: [packages/ai/package.json:1-10]()

## What is the AI SDK

The AI SDK (`ai` package at [packages/ai/package.json:1-130]()) is a comprehensive TypeScript framework that provides:

- **Unified Provider Interfaces**: Standardized specifications for language models (`LanguageModelV4`), embedding models (`EmbeddingModelV4`), image models (`ImageModelV4`), and newer experimental types like `VideoModelV4` [packages/ai/package.json:58-62](), [packages/ai/CHANGELOG.md:108-113]().
- **Framework-Agnostic Core**: Text generation (`generateText`, `streamText`), structured outputs, tool calling, and multi-step agents in the core `ai` package [packages/ai/package.json:105-129]().
- **UI Framework Adapters**: Ready-to-use reactive hooks and components for React, Vue, Svelte, Angular, and Solid [packages/react/package.json:2-3](), [packages/vue/package.json:2-3](), [packages/svelte/package.json:2-3]().
- **AI Provider Integrations**: Native implementations for OpenAI, Anthropic, Google, Amazon Bedrock, and OpenAI-compatible providers [packages/ai/package.json:112-128]().
- **Production Features**: Observability (OpenTelemetry), middleware, streaming, and tool approval workflows [packages/ai/CHANGELOG.md:45-54](), [packages/ai/CHANGELOG.md:151-163]().

The repository is structured as a **pnpm workspace monorepo** containing 20+ SDK packages and 50+ example applications [packages/ai/package.json:58-62]().

Sources: [packages/ai/package.json:1-130](), [packages/ai/CHANGELOG.md:45-163](), [packages/react/package.json:2-3]()

## Repository Structure

The monorepo follows a clear organizational hierarchy divided into core packages, UI integrations, provider packages, and runtime harnesses. The diagram below bridges high-level workspace identifiers to their respective package file paths in the codebase.

Title: "Repository Workspace Organization"
```mermaid
graph TB
    Root["Root"]
    
    subgraph CorePackages ["Core Packages"]
        AI["ai [packages/ai]"]
        Provider["@ai-sdk/provider [packages/provider]"]
        Utils["@ai-sdk/provider-utils [packages/provider-utils]"]
        Gateway["@ai-sdk/gateway [packages/gateway]"]
    end
    
    subgraph UIFrameworkPackages ["UI Framework Packages"]
        React["@ai-sdk/react [packages/react]"]
        Vue["@ai-sdk/vue [packages/vue]"]
        Svelte["@ai-sdk/svelte [packages/svelte]"]
        Rsc["@ai-sdk/rsc [packages/rsc]"]
    end
    
    subgraph ProviderPackages ["Provider Packages"]
        Openai["@ai-sdk/openai [packages/openai]"]
        Anthropic["@ai-sdk/anthropic [packages/anthropic]"]
        Google["@ai-sdk/google [packages/google]"]
        Bedrock["@ai-sdk/amazon-bedrock [packages/amazon-bedrock]"]
        Compat["@ai-sdk/openai-compatible [packages/openai-compatible]"]
    end

    Root --> AI
    Root --> Provider
    Root --> Utils
    Root --> Gateway
    Root --> React
    Root --> Vue
    Root --> Svelte
    Root --> Rsc
    Root --> Openai
    Root --> Anthropic
    Root --> Google
    Root --> Bedrock
    Root --> Compat
```

**Package Dependency Pattern:**
- All workspace packages use `workspace:*` dependency declarations for internal references [packages/ai/package.json:59-61]().
- Core packages (`ai`, `@ai-sdk/provider`, `@ai-sdk/provider-utils`) act as dependency foundations.
- UI framework packages depend on `ai` and `@ai-sdk/provider-utils` [packages/react/package.json:37-44]().
- Providers consume `@ai-sdk/provider` and `@ai-sdk/provider-utils` to implement standard model contracts [packages/ai/package.json:59-61]().

For detailed package listings, exports, and dependency topologies, see [Package Structure and Organization](#1.2).

Sources: [packages/ai/package.json:58-62](), [packages/react/package.json:37-44]()

## Layered Architecture

The AI SDK implements a multi-layer architecture with clear separation of concerns, mapping abstract operational concepts to concrete TypeScript symbols and functions within the codebase.

Title: "AI SDK Layered Architecture and Code Mapping"
```mermaid
graph TB
    subgraph Layer1CoreSDK ["Layer 1: Core SDK"]
        GenerateText["generateText / streamText [packages/ai]"]
        OutputApi["Output API [packages/ai]"]
        ToolCall["Tool Execution [packages/ai]"]
    end
    
    subgraph Layer2ProviderInterfaces ["Layer 2: Provider Interfaces"]
        LangModel["LanguageModelV4 [packages/provider]"]
        EmbedModel["EmbeddingModelV4 [packages/provider]"]
    end
    
    subgraph Layer3ProviderImplementations ["Layer 3: Provider Implementations"]
        Native["Native Providers [packages/openai]"]
        CompatImpl["OpenAI-Compatible Bridge [packages/openai-compatible]"]
    end
    
    subgraph Layer4UIFrameworks ["Layer 4: UI Frameworks"]
        UseChat["useChat / useObject [packages/react]"]
        ChatTransport["ChatTransport [packages/ai]"]
    end
    
    GenerateText --> LangModel
    OutputApi --> LangModel
    ToolCall --> LangModel
    
    LangModel --> Native
    LangModel --> CompatImpl
    
    UseChat --> ChatTransport
    ChatTransport --> GenerateText
```

**Layer Responsibilities:**

| Layer | Package(s) | Primary Entities | Purpose |
|-------|-----------|-----------------|---------|
| Core SDK | `ai` | `generateText`, `streamText`, `Output` | Framework-agnostic AI operations [packages/ai/package.json:105-129]() |
| Provider Spec | `@ai-sdk/provider` | `LanguageModelV4`, `VideoModelV4` | Standardized model interfaces [packages/ai/CHANGELOG.md:108-113]() |
| Provider Utils | `@ai-sdk/provider-utils` | `postJsonToApi`, `createJsonResponseHandler` | Shared provider utilities [packages/ai/CHANGELOG.md:92]() |
| UI Frameworks | `@ai-sdk/react`, `@ai-sdk/vue`, etc. | `useChat`, `useObject`, `AbstractChat` | Client-side UI integration [packages/react/package.json:2-3]() |
| RSC | `@ai-sdk/rsc` | `createStreamableUI` | React Server Components streaming [packages/rsc/package.json:2-3]() |

For a deep dive into the underlying specifications (`LanguageModelV4`, Provider-V4 contract), streaming architecture, and design patterns, see [Architecture and Design Principles](#1.1).

Sources: [packages/ai/package.json:1-130](), [packages/ai/CHANGELOG.md:92](), [packages/ai/CHANGELOG.md:108-113](), [packages/react/package.json:2-3](), [packages/rsc/package.json:2-3]()

## Package Organization and Versioning

### ESM-Only Architecture
As of version 7.0.0, the SDK has transitioned to an **ESM-only** architecture (`"type": "module"`). This ensures modern tree-shaking and compatibility with edge runtimes [packages/ai/package.json:4]().

### Package Categories
- **Core**: `ai`, `@ai-sdk/provider`, `@ai-sdk/provider-utils`.
- **UI**: `@ai-sdk/react`, `@ai-sdk/vue`, `@ai-sdk/svelte`, `@ai-sdk/rsc`.
- **Adapters**: `@ai-sdk/langchain`, `@ai-sdk/llamaindex`.
- **Providers**: Native implementations like `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`, and `@ai-sdk/amazon-bedrock` [packages/ai/package.json:112-128]().

Sources: [packages/ai/package.json:1-10]()

## Core Package Structure

### The `ai` Package
The central `ai` package provides the framework-agnostic core and manages high-level agentic logic [packages/ai/package.json:2-5]().

**Primary Exports:**
- `generateText()` and `streamText()` [packages/ai/CHANGELOG.md:21]().
- `ToolLoopAgent` for multi-step agentic behavior, supporting tool approval configurations [packages/ai/CHANGELOG.md:22]().
- Unified telemetry system for OpenTelemetry integration [packages/ai/CHANGELOG.md:148-150]().

Sources: [packages/ai/package.json:1-130](), [packages/ai/CHANGELOG.md:7-163]()

## Development Infrastructure

### Build and Quality Tooling
The monorepo uses `tsdown` for bundling and `vitest` for testing across Node.js and Edge runtimes [packages/ai/package.json:27-37]().

**Standard Package Scripts:**
- `build`: Clean and build using `tsdown` with TypeScript configs [packages/ai/package.json:27]().
- `test`: Run both Node and Edge runtime test suites [packages/ai/package.json:33]().
- `type-check`: Run `tsc --build` [packages/ai/package.json:32]().

Sources: [packages/ai/package.json:26-39](), [packages/react/package.json:9-17]()

### Release Management
Coordinated releases are managed via **Changesets** and GitHub Actions. The repository uses a patch/minor/major workflow with provenance enabled for secure public npm publishing [packages/ai/package.json:92-95]().

Sources: [packages/ai/package.json:92-95](), [packages/ai/CHANGELOG.md:3-20]()

---

