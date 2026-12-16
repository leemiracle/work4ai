# Page: Overview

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

# Page: Architecture and Design Principles

# Architecture and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture/provider-abstraction.md](architecture/provider-abstraction.md)
- [content/docs/07-reference/01-ai-sdk-core/20-tool.mdx](content/docs/07-reference/01-ai-sdk-core/20-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx](content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx](content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx)
- [content/docs/09-troubleshooting/21-missing-tool-results-error.mdx](content/docs/09-troubleshooting/21-missing-tool-results-error.mdx)
- [contributing/add-new-provider.md](contributing/add-new-provider.md)
- [contributing/naming-conventions.md](contributing/naming-conventions.md)
- [contributing/packages.md](contributing/packages.md)
- [contributing/pre-release-cycle.md](contributing/pre-release-cycle.md)
- [contributing/project-philosophies.md](contributing/project-philosophies.md)
- [contributing/provider-architecture.md](contributing/provider-architecture.md)
- [contributing/releases.md](contributing/releases.md)
- [examples/ai-e2e-next/tool/sandbox-shell-tool.ts](examples/ai-e2e-next/tool/sandbox-shell-tool.ts)
- [examples/ai-functions/README.md](examples/ai-functions/README.md)
- [examples/ai-functions/src/sandbox/local-sandbox.ts](examples/ai-functions/src/sandbox/local-sandbox.ts)
- [examples/ai-functions/src/tools/sandbox-shell-tool.ts](examples/ai-functions/src/tools/sandbox-shell-tool.ts)
- [packages/ai/src/error/missing-tool-result-error.ts](packages/ai/src/error/missing-tool-result-error.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/logger/log-warnings.test.ts](packages/ai/src/logger/log-warnings.test.ts)
- [packages/ai/src/logger/log-warnings.ts](packages/ai/src/logger/log-warnings.ts)
- [packages/ai/src/prompt/__snapshots__/convert-to-language-model-prompt.validation.test.ts.snap](packages/ai/src/prompt/__snapshots__/convert-to-language-model-prompt.validation.test.ts.snap)
- [packages/ai/src/prompt/content-part.ts](packages/ai/src/prompt/content-part.ts)
- [packages/ai/src/prompt/convert-to-language-model-prompt.test.ts](packages/ai/src/prompt/convert-to-language-model-prompt.test.ts)
- [packages/ai/src/prompt/convert-to-language-model-prompt.ts](packages/ai/src/prompt/convert-to-language-model-prompt.ts)
- [packages/ai/src/prompt/convert-to-language-model-prompt.validation.test.ts](packages/ai/src/prompt/convert-to-language-model-prompt.validation.test.ts)
- [packages/ai/src/prompt/create-tool-model-output.test.ts](packages/ai/src/prompt/create-tool-model-output.test.ts)
- [packages/ai/src/prompt/create-tool-model-output.ts](packages/ai/src/prompt/create-tool-model-output.ts)
- [packages/ai/src/prompt/data-content.ts](packages/ai/src/prompt/data-content.ts)
- [packages/ai/src/prompt/prepare-tools.test.ts](packages/ai/src/prompt/prepare-tools.test.ts)
- [packages/ai/src/prompt/prepare-tools.ts](packages/ai/src/prompt/prepare-tools.ts)
- [packages/ai/src/test/mock-sandbox.ts](packages/ai/src/test/mock-sandbox.ts)
- [packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.2.json](packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.2.json)
- [packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.error.json](packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.error.json)
- [packages/anthropic/src/tool/bash_20241022.test.ts](packages/anthropic/src/tool/bash_20241022.test.ts)
- [packages/anthropic/src/tool/bash_20250124.test.ts](packages/anthropic/src/tool/bash_20250124.test.ts)
- [packages/harness/src/utils/bridge-ready.test.ts](packages/harness/src/utils/bridge-ready.test.ts)
- [packages/provider-utils/src/types/content-part.ts](packages/provider-utils/src/types/content-part.ts)
- [packages/provider-utils/src/types/index.ts](packages/provider-utils/src/types/index.ts)
- [packages/provider-utils/src/types/sandbox.test-d.ts](packages/provider-utils/src/types/sandbox.test-d.ts)
- [packages/provider-utils/src/types/sandbox.ts](packages/provider-utils/src/types/sandbox.ts)
- [packages/provider-utils/src/types/tool-execute-function.test-d.ts](packages/provider-utils/src/types/tool-execute-function.test-d.ts)
- [packages/provider-utils/src/types/tool-execute-function.ts](packages/provider-utils/src/types/tool-execute-function.ts)
- [packages/provider-utils/src/types/tool.test-d.ts](packages/provider-utils/src/types/tool.test-d.ts)
- [packages/provider-utils/src/types/tool.ts](packages/provider-utils/src/types/tool.ts)
- [packages/provider/src/language-model/v4/language-model-v4-call-options.ts](packages/provider/src/language-model/v4/language-model-v4-call-options.ts)
- [packages/provider/src/language-model/v4/language-model-v4-file.ts](packages/provider/src/language-model/v4/language-model-v4-file.ts)
- [packages/provider/src/language-model/v4/language-model-v4-function-tool.ts](packages/provider/src/language-model/v4/language-model-v4-function-tool.ts)
- [packages/provider/src/language-model/v4/language-model-v4-prompt.ts](packages/provider/src/language-model/v4/language-model-v4-prompt.ts)
- [packages/provider/src/language-model/v4/language-model-v4-reasoning.ts](packages/provider/src/language-model/v4/language-model-v4-reasoning.ts)
- [packages/provider/src/language-model/v4/language-model-v4-source.ts](packages/provider/src/language-model/v4/language-model-v4-source.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-result.ts](packages/provider/src/language-model/v4/language-model-v4-stream-result.ts)
- [packages/provider/src/language-model/v4/language-model-v4-text.ts](packages/provider/src/language-model/v4/language-model-v4-text.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.test.ts](packages/sandbox-vercel/src/vercel-sandbox-session.test.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.ts](packages/sandbox-vercel/src/vercel-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox.test-d.ts](packages/sandbox-vercel/src/vercel-sandbox.test-d.ts)
- [skills/use-ai-sdk/SKILL.md](skills/use-ai-sdk/SKILL.md)

</details>



## Purpose and Scope

This document explains the foundational architecture and design principles of the Vercel AI SDK [skills/use-ai-sdk/SKILL.md:6-10](). It details the multi-layered system architecture (Core SDK, UI Framework Layer, and Provider Ecosystem), the Provider-V4 specification with the `LanguageModelV4` interface, the four-level message architecture, tool execution models [packages/provider-utils/src/types/tool.ts:56-177](), streaming pipelines, and core design patterns like the OpenAI-Compatible bridge.

Sources: [skills/use-ai-sdk/SKILL.md:6-10](), [packages/provider-utils/src/types/tool.ts:56-177]()

---

## Layered Architecture

The AI SDK is structured as a modular TypeScript monorepo that decouples user-facing orchestration from provider implementations and framework-specific bindings. This guarantees tree-shaking and enables independent third-party provider development.

### System Overview and Code Entities

The following diagram bridges the conceptual layers to specific code entities and packages within the monorepo workspace:

```mermaid
graph TB
    subgraph "Layer_1_Core_SDK"
        AI["generateText / streamText<br/>(packages/ai/src/generate-text)"]
        PROMPT["convertToLanguageModelPrompt<br/>(packages/ai/src/prompt/convert-to-language-model-prompt.ts)"]
        TOOL["tool / dynamicTool<br/>(packages/ai/src/index.ts)"]
    end
    
    subgraph "Layer_2_Provider_Ecosystem"
        SPEC["LanguageModelV4<br/>(packages/provider/src/language-model/v4)"]
        UTILS["postJsonToApi / Schema<br/>(packages/provider-utils/src)"]
        BRIDGE["OpenAI-Compatible Bridge<br/>(packages/provider-utils/src/index.ts)"]
    end
    
    subgraph "Layer_3_UI_Framework_Layer"
        REACT["useChat / useObject<br/>(packages/react)"]
        SVELTE["Chat / $state<br/>(packages/svelte)"]
    end
    
    REACT --> AI
    SVELTE --> AI
    
    AI --> PROMPT
    AI --> TOOL
    PROMPT --> SPEC
    SPEC --> UTILS
    BRIDGE --> SPEC
```

- **Layer 1 (Core SDK)**: Houses orchestration entrypoints like `generateText` and `streamText` (`packages/ai`), handles prompt standardization (`convertToLanguageModelPrompt`), and defines tool helpers (`tool`, `dynamicTool`) [packages/ai/src/index.ts:15-60](), [packages/ai/src/prompt/convert-to-language-model-prompt.ts:36-50]().
- **Layer 2 (Provider Ecosystem)**: Defines core contracts like `LanguageModelV4` (`@ai-sdk/provider`) and shared networking/validation utilities (`@ai-sdk/provider-utils`) [packages/ai/src/index.ts:5-39]().
- **Layer 3 (UI Framework Layer)**: Implements reactive hooks and primitives (`useChat`, `useObject`) across framework packages (`@ai-sdk/react`, `@ai-sdk/svelte`, etc.) [packages/ai/src/index.ts:64]().

Sources: [packages/ai/src/index.ts:5-66](), [packages/ai/src/prompt/convert-to-language-model-prompt.ts:36-50]()

---

## Provider-V4 Specification and LanguageModelV4 Interface

The Provider-V4 specification enforces a strict contract between the Core SDK and underlying model adapters, ensuring uniform execution behavior across disparate AI backends.

### Model Specifications and Interfaces

```mermaid
classDiagram
    class LanguageModelV4 {
        <<interface>>
        +specificationVersion: "v4"
        +provider: string
        +modelId: string
        +defaultObjectGenerationMode: string
        +doGenerate(options)
        +doStream(options)
    }
    class EmbeddingModelV4 {
        <<interface>>
        +specificationVersion: "v4"
        +provider: string
        +modelId: string
        +doEmbed(options)
    }
    class ImageModelV4 {
        <<interface>>
        +specificationVersion: "v4"
        +provider: string
        +modelId: string
        +doGenerate(options)
    }
    class OpenAIChatLanguageModel {
        +doGenerate()
        +doStream()
    }
    OpenAIChatLanguageModel ..|> LanguageModelV4 : implements
```

- **`LanguageModelV4`**: Implements text generation and streaming contracts via `doGenerate` and `doStream`.
- **Modality Interfaces**: `EmbeddingModelV4` and `ImageModelV4` standardize embedding generation and image synthesis.
- **Reasoning Parameter Handling**: The `reasoning` property on call options controls thinking budget/effort across providers.

Sources: [packages/ai/src/index.ts:5-66]()

---

## Four-Level Message Architecture

To bridge frontend UI abstractions with diverse downstream provider APIs, the SDK processes messages through four distinct abstraction levels:

1. **UI Messages (`UIMessage`)**: Frontend representations utilized by framework hooks like `useChat`.
2. **Model Messages (`ModelMessage`)**: Internal standardized representation handling multimodal content parts (`TextPart`, `FilePart`, `ToolCallPart`) [packages/provider-utils/src/types/index.ts:1-81]().
3. **Language Model Messages (`LanguageModelV4Prompt`)**: Standardized prompt format conforming to the V4 specification [packages/ai/src/prompt/convert-to-language-model-prompt.ts:36-50]().
4. **Provider-Specific Payloads**: Final formatted payloads matching target API schemas (e.g., Anthropic Messages format or OpenAI Chat Completion payloads).

### Transformation Flow

Prompt conversion utilities parse input messages, validate content structures, download remote assets securely, and combine consecutive tool messages [packages/ai/src/prompt/convert-to-language-model-prompt.ts:36-105]().

Sources: [packages/ai/src/prompt/convert-to-language-model-prompt.ts:36-105](), [packages/provider-utils/src/types/index.ts:1-81]()

---

## Streaming Architecture and Tool Execution Model

Tool execution loops and streaming architectures operate across both `generateText` and `streamText` orchestration functions [packages/ai/src/index.ts:50-59]().

### Data Flow: Tool Execution Loop

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDK as "streamText / generateText"
    participant Model as "LanguageModelV4"
    participant Tool as "Tool"

    App->>SDK: "Invoke with tool definitions"
    loop maxSteps
        SDK->>Model: "doStream / doGenerate"
        Model-->>SDK: "LanguageModelStreamPart (ToolCall)"
        SDK->>Tool: "execute() function"
        Tool-->>SDK: "ToolResultOutput via toModelOutput"
    end
    SDK->>App: "Final Response Stream"
```

- **Tool Definitions**: Created via `tool()` or `dynamicTool()` with strict input schemas and lifecycle hooks (`onInputStart`, `onInputDelta`, `toModelOutput`) [packages/ai/src/index.ts:15-21](), [packages/provider-utils/src/types/tool.ts:56-177]().
- **Multi-Step Execution**: Managed via `maxSteps` loop control, feeding tool results back into subsequent language model invocations.

Sources: [packages/ai/src/index.ts:15-21](), [packages/provider-utils/src/types/tool.ts:56-177]()

---

## Key Design Patterns

- **OpenAI-Compatible Bridge**: Shared streaming and tool-handling logic allows third-party ecosystem providers to interface smoothly through shared bridge utilities in `@ai-sdk/provider-utils`.
- **Robust Tool Output Mapping**: Tools can define custom `toModelOutput` functions to format execution results into text, JSON, or complex content parts [packages/ai/src/prompt/create-tool-model-output.test.ts:69-92]().
- **Strict Validation**: Runtime parsing with flexible schemas (`FlexibleSchema`) ensures inputs and outputs match expected shapes safely [packages/provider-utils/src/types/tool.ts:1-51]().

Sources: [packages/provider-utils/src/types/tool.ts:1-51](), [packages/ai/src/prompt/create-tool-model-output.test.ts:69-92]()

---

# Page: Package Structure and Organization

# Package Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/230-parallel.mdx](content/providers/01-ai-sdk-providers/230-parallel.mdx)
- [examples/ai-functions/.env.example](examples/ai-functions/.env.example)
- [examples/ai-functions/package.json](examples/ai-functions/package.json)
- [examples/ai-functions/src/decide/parallel/basic.ts](examples/ai-functions/src/decide/parallel/basic.ts)
- [examples/ai-functions/src/embed-many/openai/compatible-togetherai.ts](examples/ai-functions/src/embed-many/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/embed/openai/compatible-togetherai.ts](examples/ai-functions/src/embed/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai-output-object.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai-output-object.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai-tool-call.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai-tool-call.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai-output-object.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai-output-object.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai-tool-call.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai-tool-call.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai.ts)
- [examples/ai-functions/tsconfig.json](examples/ai-functions/tsconfig.json)
- [examples/next-google-vertex/package.json](examples/next-google-vertex/package.json)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/amazon-bedrock/CHANGELOG.md](packages/amazon-bedrock/CHANGELOG.md)
- [packages/amazon-bedrock/package.json](packages/amazon-bedrock/package.json)
- [packages/anthropic/CHANGELOG.md](packages/anthropic/CHANGELOG.md)
- [packages/anthropic/package.json](packages/anthropic/package.json)
- [packages/azure/CHANGELOG.md](packages/azure/CHANGELOG.md)
- [packages/azure/package.json](packages/azure/package.json)
- [packages/google-vertex/CHANGELOG.md](packages/google-vertex/CHANGELOG.md)
- [packages/google-vertex/package.json](packages/google-vertex/package.json)
- [packages/google/CHANGELOG.md](packages/google/CHANGELOG.md)
- [packages/google/package.json](packages/google/package.json)
- [packages/langchain/CHANGELOG.md](packages/langchain/CHANGELOG.md)
- [packages/langchain/package.json](packages/langchain/package.json)
- [packages/llamaindex/CHANGELOG.md](packages/llamaindex/CHANGELOG.md)
- [packages/llamaindex/package.json](packages/llamaindex/package.json)
- [packages/mistral/CHANGELOG.md](packages/mistral/CHANGELOG.md)
- [packages/mistral/package.json](packages/mistral/package.json)
- [packages/openai/CHANGELOG.md](packages/openai/CHANGELOG.md)
- [packages/openai/package.json](packages/openai/package.json)
- [packages/parallel/README.md](packages/parallel/README.md)
- [packages/parallel/src/__fixtures__/decisions.json](packages/parallel/src/__fixtures__/decisions.json)
- [packages/parallel/src/index.ts](packages/parallel/src/index.ts)
- [packages/parallel/src/parallel-decision-api.ts](packages/parallel/src/parallel-decision-api.ts)
- [packages/provider-utils/CHANGELOG.md](packages/provider-utils/CHANGELOG.md)
- [packages/provider-utils/package.json](packages/provider-utils/package.json)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/rsc/CHANGELOG.md](packages/rsc/CHANGELOG.md)
- [packages/rsc/package.json](packages/rsc/package.json)
- [packages/rsc/tests/e2e/next-server/CHANGELOG.md](packages/rsc/tests/e2e/next-server/CHANGELOG.md)
- [packages/svelte/CHANGELOG.md](packages/svelte/CHANGELOG.md)
- [packages/svelte/package.json](packages/svelte/package.json)
- [packages/vue/CHANGELOG.md](packages/vue/CHANGELOG.md)
- [packages/vue/package.json](packages/vue/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)
- [turbo.json](turbo.json)

</details>



This document covers the physical organization, monorepo topology, package categorization, workspace dependency resolution, export structures, and internal automation tools of the AI SDK repository. For broader architectural design principles, see [Architecture and Design Principles](). For release processes and contribution guidelines, see [Development and Contribution]().

---

## Monorepo Topology and Orchestration

The AI SDK repository is structured as a high-performance **pnpm workspace** monorepo containing over 20 SDK packages, 50+ example applications (`examples/`), and internal development tools (`tools/` and `skills/`). Orchestration across workspace tasks is managed via Turborepo (`turbo.json`), while synchronized versioning and changelogs are coordinated using Changesets.

### Diagram: Repository Architecture Topology
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Ecosystem Layers"]
        CoreLayer["Core AI SDK Layer"]
        ProviderLayer["Provider Ecosystem Layer"]
        UILayer["UI Framework Integration Layer"]
        ToolingLayer["Internal Tools & Automation Layer"]
    end

    subgraph CodeEntitySpace ["Codebase Package Entities"]
        PkgAi["packages/ai"]
        PkgProvider["packages/provider"]
        PkgUtils["packages/provider-utils"]
        PkgOpenAI["packages/openai"]
        PkgAnthropic["packages/anthropic"]
        PkgGoogle["packages/google"]
        PkgReact["packages/react"]
        PkgVue["packages/vue"]
        PkgRsc["packages/rsc"]
        ToolsGen["tools/generate-llms-txt"]
        ToolsAnalyze["tools/analyze-downloads"]
    end

    CoreLayer --> PkgAi
    CoreLayer --> PkgProvider
    CoreLayer --> PkgUtils
    ProviderLayer --> PkgOpenAI
    ProviderLayer --> PkgAnthropic
    ProviderLayer --> PkgGoogle
    UILayer --> PkgReact
    UILayer --> PkgVue
    UILayer --> PkgRsc
    ToolingLayer --> ToolsGen
    ToolingLayer --> ToolsAnalyze
```
**Sources:** [packages/google-vertex/package.json:1-125](), [packages/amazon-bedrock/package.json:1-96]()

---

## Package Categories by Layer

Packages are grouped into distinct layers to separate model execution logic, provider integrations, UI bindings, and developer tooling.

### Core SDK and Infrastructure Layer

| Package Name | File Path | Primary Responsibility |
| `ai` | `packages/ai` | Unified text/stream generation, structured outputs (`generateObject`/`streamObject`), multi-step tool loops (`ToolLoopAgent`), and agent pipelines. |
| `@ai-sdk/provider` | `packages/provider` | Defines the Provider-V4 contract specifications (`LanguageModelV4`, `EmbeddingModelV4`, `FilesV4`). |
| `@ai-sdk/provider-utils` | `packages/provider-utils` | Shared primitives for HTTP transport, multipart streaming, JSON schema conversion, and file utilities. |
| `@ai-sdk/gateway` | `packages/gateway` | Integration layer for Vercel AI Gateway routing, spend controls, and unified telemetry (`GatewayProvider`). |
| `@ai-sdk/code-mode` | `packages/code-mode` | Sandboxed JavaScript execution environment for model-generated code tools via QuickJS. |

**Sources:** [packages/ai/package.json:1-130](), [packages/google-vertex/package.json:86-93](), [packages/amazon-bedrock/package.json:56-64]()

### AI Provider Ecosystem Packages

Providers implement the Provider-V4 specification (`doGenerate`, `doStream`), translating core requests into provider-specific API payloads across native, cloud, and OpenAI-compatible endpoints:

- **Native Direct Providers:** `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`
- **Cloud Enterprise Providers:** `@ai-sdk/google-vertex`, `@ai-sdk/amazon-bedrock`, `@ai-sdk/azure`
- **OpenAI-Compatible & Specialized:** `@ai-sdk/openai-compatible`, `@ai-sdk/deepseek`, `@ai-sdk/cohere`, `@ai-sdk/groq`, `@ai-sdk/xai`, `@ai-sdk/mistral`

**Sources:** [packages/ai/package.json:58-85](), [packages/google-vertex/package.json:86-93](), [packages/amazon-bedrock/package.json:56-64]()

### UI Framework and Integration Layers

| Package Name | File Path | Primary Responsibility |
| `@ai-sdk/react` | `packages/react` | React bindings including `useChat`, `useCompletion`, and `useObject`. |
| `@ai-sdk/vue` | `packages/vue` | Vue composables for reactive chat and completion state management using `swrv`. |
| `@ai-sdk/svelte` | `packages/svelte` | Svelte 5 rune-based state management and streaming utility bindings. |
| `@ai-sdk/rsc` | `packages/rsc` | React Server Components streaming integration (`createStreamableUI`/`streamUI`). |
| `@ai-sdk/langchain` | `packages/langchain` | Interoperability adapter for LangChain and LangGraph runtimes (`toUIMessageStream`). |
| `@ai-sdk/llamaindex` | `packages/llamaindex` | Adapter for LlamaIndex query engines and chat integrations. |

**Sources:** [packages/react/package.json:1-87](), [packages/vue/package.json:1-81](), [packages/svelte/package.json:1-86](), [examples/next-google-vertex/package.json:1-27]()

---

## Workspace Dependencies and Version Coordination

Internal packages declare their interdependencies using the `workspace:*` protocol (e.g., `packages/google-vertex/package.json` depending on `@ai-sdk/google` and `@ai-sdk/anthropic`). This ensures that local monorepo builds are consumed during compilation and testing phases rather than published registry artifacts.

### Diagram: Workspace Dependency Resolution
```mermaid
graph LR
    subgraph "Core and Utilities"
        ProviderPkg["@ai-sdk/provider<br/>packages/provider"]
        UtilsPkg["@ai-sdk/provider-utils<br/>packages/provider-utils"]
    end

    subgraph "Direct Providers"
        GooglePkg["@ai-sdk/google<br/>packages/google"]
        AnthropicPkg["@ai-sdk/anthropic<br/>packages/anthropic"]
    end

    subgraph "Advanced Cloud Providers"
        VertexPkg["@ai-sdk/google-vertex<br/>packages/google-vertex"]
        BedrockPkg["@ai-sdk/amazon-bedrock<br/>packages/amazon-bedrock"]
    end

    GooglePkg -->|workspace:*| ProviderPkg
    GooglePkg -->|workspace:*| UtilsPkg
    VertexPkg -->|workspace:*| GooglePkg
    VertexPkg -->|workspace:*| AnthropicPkg
    VertexPkg -->|workspace:*| ProviderPkg
    VertexPkg -->|workspace:*| UtilsPkg
    BedrockPkg -->|workspace:*| AnthropicPkg
    BedrockPkg -->|workspace:*| ProviderPkg
    BedrockPkg -->|workspace:*| UtilsPkg
```
**Sources:** [packages/google-vertex/package.json:86-93](), [packages/amazon-bedrock/package.json:56-64]()

---

## Package Export Structure and ESM Configuration

All SDK packages are configured as **ESM-only** (`"type": "module"`), optimizing bundle sizes and supporting tree-shaking across Node.js, Edge, and browser runtimes.

### Subpath Exports Configuration
Packages employ explicit subpath exports in their `package.json` manifests to isolate public entry points, internal helper modules, and provider sub-features. For instance, `@ai-sdk/google-vertex` exposes multiple entry points for core operations (`.`), edge runtimes (`./edge`), Anthropic model mappings (`./anthropic`), and specialized MAAS routing (`./maas`):

```json
{
  "exports": {
    "./package.json": "./package.json",
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js",
      "default": "./dist/index.js"
    },
    "./edge": {
      "types": "./dist/edge/index.d.ts",
      "import": "./dist/edge/index.js",
      "default": "./dist/edge/index.js"
    },
    "./anthropic": {
      "types": "./dist/anthropic/index.d.ts",
      "import": "./dist/anthropic/index.js",
      "default": "./dist/anthropic/index.js"
    }
  }
}
```

**Sources:** [packages/google-vertex/package.json:43-85](), [packages/amazon-bedrock/package.json:38-55]()

---

## Internal Development Automation (`tools/` and `skills/`)

The monorepo includes dedicated directories for internal automation, documentation generation, metrics analysis, and AI agent rulebooks.

### Diagram: Automation Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Automation Workflows"]
        DocGen["Documentation Indexing"]
        MetricsAnalysis["Download Metrics Tracking"]
        AgentSpecs["Agentic SDK Guidance"]
    end

    subgraph CodeEntitySpace ["Automation Code Entities"]
        ToolLLMs["tools/generate-llms-txt"]
        ToolAnalyze["tools/analyze-downloads"]
        SkillSdk["skills/use-ai-sdk"]
    end

    DocGen --> ToolLLMs
    MetricsAnalysis --> ToolAnalyze
    AgentSpecs --> SkillSdk
```
- **`tools/generate-llms-txt`**: Compiles codebase guides and API references into `llms.txt` formats optimized for LLM consumption.
- **`tools/analyze-downloads`**: Evaluates provider adoption rates, version distributions, and framework usage across published builds.
- **`skills/`**: Stores strict rulebooks and behavioral specifications used by internal coding agents to correctly author AI SDK integrations.

**Sources:** [packages/google-vertex/package.json:30-42](), [packages/amazon-bedrock/package.json:25-37]()

---

## Build, Prepack, and Documentation Pipelines

Compilation across packages is powered by bundlers like `tsdown` using TypeScript configuration files and `sideEffects: false` optimization flags.

### Prepack Lifecycle and Documentation Staging
To embed relevant documentation guides within published packages, provider packages execute prepack lifecycle scripts that stage markdown files into a local `docs/` folder prior to archive creation:

```json
{
  "scripts": {
    "build": "pnpm clean && tsdown",
    "prepack": "mkdir -p docs && cp ../../content/providers/01-ai-sdk-providers/16-google-vertex.mdx ./docs/",
    "postpack": "del-cli docs"
  }
}
```

**Sources:** [packages/google-vertex/package.json:30-35](), [packages/amazon-bedrock/package.json:25-30]()

---

# Page: Core SDK Functionality

# Core SDK Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/01-next/122-caching-middleware.mdx](content/cookbook/01-next/122-caching-middleware.mdx)
- [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx](content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx)
- [content/docs/03-ai-sdk-core/55-testing.mdx](content/docs/03-ai-sdk-core/55-testing.mdx)
- [content/docs/06-advanced/04-caching.mdx](content/docs/06-advanced/04-caching.mdx)
- [content/docs/07-reference/01-ai-sdk-core/01-generate-text.mdx](content/docs/07-reference/01-ai-sdk-core/01-generate-text.mdx)
- [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx](content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx)
- [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx](content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx)
- [content/docs/07-reference/01-ai-sdk-core/29-filter-active-tools.mdx](content/docs/07-reference/01-ai-sdk-core/29-filter-active-tools.mdx)
- [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx](content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx)
- [content/docs/07-reference/01-ai-sdk-core/index.mdx](content/docs/07-reference/01-ai-sdk-core/index.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-invalid-tool-input-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-invalid-tool-input-error.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-tool-call-repair-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-tool-call-repair-error.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/index.mdx](content/docs/07-reference/05-ai-sdk-errors/index.mdx)
- [content/docs/08-migration-guides/23-migration-guide-7-0.mdx](content/docs/08-migration-guides/23-migration-guide-7-0.mdx)
- [packages/ai/src/error/index.ts](packages/ai/src/error/index.ts)
- [packages/ai/src/generate-text/__snapshots__/generate-text.test.ts.snap](packages/ai/src/generate-text/__snapshots__/generate-text.test.ts.snap)
- [packages/ai/src/generate-text/__snapshots__/stream-text.test.ts.snap](packages/ai/src/generate-text/__snapshots__/stream-text.test.ts.snap)
- [packages/ai/src/generate-text/content-part.ts](packages/ai/src/generate-text/content-part.ts)
- [packages/ai/src/generate-text/generate-text-result.ts](packages/ai/src/generate-text/generate-text-result.ts)
- [packages/ai/src/generate-text/generate-text.test-d.ts](packages/ai/src/generate-text/generate-text.test-d.ts)
- [packages/ai/src/generate-text/generate-text.test.ts](packages/ai/src/generate-text/generate-text.test.ts)
- [packages/ai/src/generate-text/generate-text.ts](packages/ai/src/generate-text/generate-text.ts)
- [packages/ai/src/generate-text/index.ts](packages/ai/src/generate-text/index.ts)
- [packages/ai/src/generate-text/prepare-step.ts](packages/ai/src/generate-text/prepare-step.ts)
- [packages/ai/src/generate-text/step-result.ts](packages/ai/src/generate-text/step-result.ts)
- [packages/ai/src/generate-text/stream-language-model-call.test.ts](packages/ai/src/generate-text/stream-language-model-call.test.ts)
- [packages/ai/src/generate-text/stream-language-model-call.ts](packages/ai/src/generate-text/stream-language-model-call.ts)
- [packages/ai/src/generate-text/stream-text-result.ts](packages/ai/src/generate-text/stream-text-result.ts)
- [packages/ai/src/generate-text/stream-text.test-d.ts](packages/ai/src/generate-text/stream-text.test-d.ts)
- [packages/ai/src/generate-text/stream-text.test.ts](packages/ai/src/generate-text/stream-text.test.ts)
- [packages/ai/src/generate-text/stream-text.ts](packages/ai/src/generate-text/stream-text.ts)
- [packages/ai/test/index.ts](packages/ai/test/index.ts)

</details>



The core SDK, published as the `ai` package (`packages/ai`), provides the foundational APIs for building AI-powered applications [packages/ai/README.md:3-6](). It implements provider-agnostic text generation, structured outputs, tool execution workflows, streaming, embedding, image generation, transcription, and observability primitives.

For provider-specific implementations, see [Provider Ecosystem](#3). For UI framework integrations, see [UI Framework Integrations](#4). This page provides a high-level overview of core package capabilities, linking to detailed child pages for each subsystem.

Sources: [packages/ai/README.md:3-6]()

---

## 2.1. Text Generation (`generateText` and `streamText`)

The core generation capabilities are exposed via `generateText()` and `streamText()`. `generateText()` returns a promise that resolves once generation, multi-step tool loops, and re-validations complete [content/docs/03-ai-sdk-core/05-generating-text.mdx:18-30](). `streamText()` returns a `StreamTextResult` containing real-time text streams, object streams, and UI message stream builders [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:6-24]().

### Text Generation Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        PromptInput["UserPromptAndChatHistory"]
        ModelResponse["StreamedOrCompletedTextResponse"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        GT["generateText() [packages/ai/src/generate-text/generate-text.ts:164-166]()"]
        ST["streamText() [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:6-8]()"]
        LMV4["LanguageModelV4 [packages/ai/src/generate-text/stream-text.ts:4-6]()"]
    end

    PromptInput --> GT
    PromptInput --> ST
    GT --> LMV4
    ST --> LMV4
    LMV4 --> ModelResponse
```
Sources: [content/docs/03-ai-sdk-core/05-generating-text.mdx:18-30](), [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:6-24](), [packages/ai/src/generate-text/generate-text.ts:164-166](), [packages/ai/src/generate-text/stream-text.ts:4-6]()

For details on parameters, per-chunk timeouts, `doGenerate`/`doStream` lifecycles, stitchable stream pipelines, `smoothStream`, and loop control, see [Text Generation (generateText and streamText)](#2.1).

Sources: [content/docs/03-ai-sdk-core/05-generating-text.mdx:18-30]()

---

## 2.2. Structured Output (Output API)

The Output API enables structured data generation and validation using helper functions like `Output.json()`, `Output.array()`, `Output.choice()`, and `Output.text()` [packages/ai/src/generate-text/index.ts:36-41](). These helper functions integrate directly with `generateText()`, `streamText()`, `generateObject()`, and `streamObject()` to guarantee type-safe responses conforming to provided JSON schemas [packages/ai/README.md:66-86]().

For details on schema conversion, `responseFormat`, provider `structuredOutputs` configurations, and partial output streaming, see [Structured Output (Output API)](#2.2).

Sources: [packages/ai/README.md:66-86](), [packages/ai/src/generate-text/index.ts:36-41]()

---

## 2.3. Tool Calling and Multi-Step Agents

The SDK supports defining tools using `tool()` with type-safe input schemas and execution functions [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:9-20](). Multi-step agent loops orchestrate successive calls, handling approval gates via `toolApproval`, provider-executed tools, and custom stop conditions like `isStepCount` [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:25-45]().

### Tool Execution Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        AgentTask["MultiStepAgentGoal"]
        ToolOutput["ExecutionResultOrApprovalRequest"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        ToolDef["tool() [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:17-20]()"]
        AgentLoop["ToolLoopAgent [packages/ai/README.md:92-95]()"]
    end

    AgentTask --> AgentLoop
    AgentLoop --> ToolDef
    ToolDef --> ToolOutput
```
Sources: [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:9-45](), [packages/ai/README.md:92-95]()

For details on `ToolLoopAgent`, `createAgentUIStream`, MCP client integration, `WorkflowAgent`, and policy-based approvals, see [Tool Calling and Multi-Step Agents](#2.3).

Sources: [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:9-45](), [packages/ai/README.md:92-95]()

---

## 2.4. Message Processing and Content Types

Message processing centers around the four-level message architecture, handling structures like `UIMessage`, content parts (`text`, `file`, `tool-call`, `tool-result`, `reasoning`, `source`), and translation utilities via `convertToModelMessages` [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:59-165]().

For details on stream processing with `processUIMessageStream`, validation, and file upload handling, see [Message Processing and Content Types](#2.4).

Sources: [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:59-165]()

---

## 2.5. Observability and Telemetry

OpenTelemetry integration is built directly into the core SDK through the `telemetry` configuration option [packages/ai/README.md:3-6](). It captures span hierarchies across generation and tool execution steps, supporting custom `TelemetryIntegration` implementations and tools like `@ai-sdk/otel` and `@ai-sdk/devtools` [content/docs/08-migration-guides/23-migration-guide-7-0.mdx:93-95]().

For details on configuration options, lifecycle callbacks (such as `onStart`, `onStepStart`, `onLanguageModelCallStart`, and `onToolExecutionStart`), and error normalization, see [Observability and Telemetry](#2.5).

Sources: [content/docs/03-ai-sdk-core/05-generating-text.mdx:137-164](), [content/docs/08-migration-guides/23-migration-guide-7-0.mdx:93-95](), [packages/ai/README.md:3-6]()

---

## 2.6. Middleware System

The middleware subsystem allows intercepting and modifying model calls across language, image, and embedding models. Functions like `wrapLanguageModel()`, `extractReasoningMiddleware()`, and `simulateStreamingMiddleware()` enable cross-cutting behaviors like caching, reasoning extraction, and test simulation.

For details on middleware interfaces and testing utilities, see [Middleware System](#2.6).

Sources: [packages/ai/README.md:3-6]()

---

## 2.7. Image, Video, Speech, and Transcription

Beyond text and structured outputs, the core SDK provides multimodal generation and analysis functions: `generateImage()`, `generateVideo()`, `generateSpeech()`, and `transcribe()` [content/docs/08-migration-guides/23-migration-guide-7-0.mdx:73-84](). It also supports embedding and batch operations.

For details on model interfaces, provider support, and usage patterns, see [Image, Video, Speech, and Transcription](#2.7).

Sources: [content/docs/08-migration-guides/23-migration-guide-7-0.mdx:73-84]()

---

## 2.8. Code Mode Tool

The `@ai-sdk/code-mode` package and `experimental_codeModeTool` provide secure sandbox execution environments (such as QuickJS sandboxes) to let models execute dynamic code blocks, handle `DIRECT_TOOL_CALL`, and support approval or interrupt continuations [packages/ai/src/generate-text/generate-text.test.ts:214-226]().

For details on tool callers, sandbox lifecycle management, and specific use cases, see [Code Mode Tool](#2.8).

Sources: [packages/ai/src/generate-text/generate-text.test.ts:214-226]()

---

# Page: Text Generation (generateText and streamText)

# Text Generation (generateText and streamText)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/05-generating-text.mdx](content/docs/03-ai-sdk-core/05-generating-text.mdx)
- [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx](content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx)
- [content/docs/03-ai-sdk-core/42-batch.mdx](content/docs/03-ai-sdk-core/42-batch.mdx)
- [content/docs/07-reference/01-ai-sdk-core/01-generate-text.mdx](content/docs/07-reference/01-ai-sdk-core/01-generate-text.mdx)
- [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx](content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx)
- [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx](content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx)
- [content/docs/07-reference/01-ai-sdk-core/80-smooth-stream.mdx](content/docs/07-reference/01-ai-sdk-core/80-smooth-stream.mdx)
- [content/docs/07-reference/03-ai-sdk-rsc/01-stream-ui.mdx](content/docs/07-reference/03-ai-sdk-rsc/01-stream-ui.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-invalid-prompt-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-invalid-prompt-error.mdx)
- [content/docs/08-migration-guides/23-migration-guide-7-0.mdx](content/docs/08-migration-guides/23-migration-guide-7-0.mdx)
- [packages/ai/src/batch/batch-types.test-d.ts](packages/ai/src/batch/batch-types.test-d.ts)
- [packages/ai/src/batch/batch-types.ts](packages/ai/src/batch/batch-types.ts)
- [packages/ai/src/batch/batch.test.ts](packages/ai/src/batch/batch.test.ts)
- [packages/ai/src/batch/batch.ts](packages/ai/src/batch/batch.ts)
- [packages/ai/src/batch/index.ts](packages/ai/src/batch/index.ts)
- [packages/ai/src/generate-object/validate-object-generation-input.ts](packages/ai/src/generate-object/validate-object-generation-input.ts)
- [packages/ai/src/generate-speech/stream-speech.test.ts](packages/ai/src/generate-speech/stream-speech.test.ts)
- [packages/ai/src/generate-speech/stream-speech.ts](packages/ai/src/generate-speech/stream-speech.ts)
- [packages/ai/src/generate-text/__snapshots__/generate-text.test.ts.snap](packages/ai/src/generate-text/__snapshots__/generate-text.test.ts.snap)
- [packages/ai/src/generate-text/__snapshots__/stream-text.test.ts.snap](packages/ai/src/generate-text/__snapshots__/stream-text.test.ts.snap)
- [packages/ai/src/generate-text/content-part.ts](packages/ai/src/generate-text/content-part.ts)
- [packages/ai/src/generate-text/generate-text-result.ts](packages/ai/src/generate-text/generate-text-result.ts)
- [packages/ai/src/generate-text/generate-text.test-d.ts](packages/ai/src/generate-text/generate-text.test-d.ts)
- [packages/ai/src/generate-text/generate-text.test.ts](packages/ai/src/generate-text/generate-text.test.ts)
- [packages/ai/src/generate-text/generate-text.ts](packages/ai/src/generate-text/generate-text.ts)
- [packages/ai/src/generate-text/index.ts](packages/ai/src/generate-text/index.ts)
- [packages/ai/src/generate-text/prepare-step.ts](packages/ai/src/generate-text/prepare-step.ts)
- [packages/ai/src/generate-text/smooth-stream.test.ts](packages/ai/src/generate-text/smooth-stream.test.ts)
- [packages/ai/src/generate-text/smooth-stream.ts](packages/ai/src/generate-text/smooth-stream.ts)
- [packages/ai/src/generate-text/step-result.ts](packages/ai/src/generate-text/step-result.ts)
- [packages/ai/src/generate-text/stream-language-model-call.test.ts](packages/ai/src/generate-text/stream-language-model-call.test.ts)
- [packages/ai/src/generate-text/stream-language-model-call.ts](packages/ai/src/generate-text/stream-language-model-call.ts)
- [packages/ai/src/generate-text/stream-text-result.ts](packages/ai/src/generate-text/stream-text-result.ts)
- [packages/ai/src/generate-text/stream-text.test-d.ts](packages/ai/src/generate-text/stream-text.test-d.ts)
- [packages/ai/src/generate-text/stream-text.test.ts](packages/ai/src/generate-text/stream-text.test.ts)
- [packages/ai/src/generate-text/stream-text.ts](packages/ai/src/generate-text/stream-text.ts)
- [packages/ai/src/prompt/prompt.ts](packages/ai/src/prompt/prompt.ts)
- [packages/ai/src/prompt/standardize-prompt.test.ts](packages/ai/src/prompt/standardize-prompt.test.ts)
- [packages/ai/src/prompt/standardize-prompt.ts](packages/ai/src/prompt/standardize-prompt.ts)
- [packages/provider/src/batch/v4/batch-v4.ts](packages/provider/src/batch/v4/batch-v4.ts)
- [packages/provider/src/batch/v4/index.ts](packages/provider/src/batch/v4/index.ts)
- [packages/provider/src/language-model/v4/index.ts](packages/provider/src/language-model/v4/index.ts)

</details>



## Purpose and Scope

This page details the two core text generation functions in the AI SDK: `generateText` and `streamText`. These functions provide the foundation for all language model interactions in the SDK, handling both synchronous and streaming text generation with unified parameters, multi-step agent loops, tool execution, timeouts, stitchable stream pipelines, `smoothStream`, loop control, and provider abstraction.

Sources: `[packages/ai/src/generate-text/generate-text.ts:176-184]()`, `[packages/ai/src/generate-text/stream-text.ts:1-6]()`, `[content/docs/03-ai-sdk-core/05-generating-text.mdx:11-16]()`

---

## Function Overview and Core Signatures

The AI SDK provides two primary functions for text generation:

- **`generateText`**: Executes a synchronous generation request and returns the complete result after the model finishes processing all steps `[packages/ai/src/generate-text/generate-text.ts:176-179]()`. Defined in `packages/ai/src/generate-text/generate-text.ts`.
- **`streamText`**: Executes a streaming generation request and returns an asynchronous stream of partial results along with result promises, defined in `packages/ai/src/generate-text/stream-text.ts` `[packages/ai/src/generate-text/stream-text.ts:1-6]()`.

Both functions share a unified parameter interface and rely on the `LanguageModelV4` provider contract (`doGenerate` and `doStream`) to bridge core logic to provider implementations `[packages/ai/src/generate-text/generate-text.ts:1-4]`, `[packages/ai/src/generate-text/stream-text.ts:1-7]`.

### Model Interaction Flow

The following diagram bridges the Natural Language Space to the Code Entity Space, illustrating how application calls flow into `generateText` and `streamText` and interact with `LanguageModelV4` contracts.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        APP["ApplicationPromptAndAgent"]
    end
    
    subgraph "CodeEntitySpaceCoreSDK"
        GT["generateText() <br/> packages/ai/src/generate-text/generate-text.ts"]
        ST["streamText() <br/> packages/ai/src/generate-text/stream-text.ts"]
    end
    
    subgraph "CodeEntitySpaceProviderInterface"
        LM["LanguageModelV4 <br/> @ai-sdk/provider"]
        DG["doGenerate()"]
        DS["doStream()"]
    end
    
    APP --> GT
    APP --> ST
    
    GT -- "invokes" --> DG
    ST -- "invokes" --> DS
    
    DG -- "implementedBy" --> LM
    DS -- "implementedBy" --> LM
```
Sources: `[packages/ai/src/generate-text/generate-text.ts:176-179]`, `[packages/ai/src/generate-text/stream-text.ts:1-6]`, `[packages/ai/src/prompt/language-model-call-options.ts:1-10]()`

---

## Core Parameters

Both functions accept a standard set of parameters defined in request options and prompt builders:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `LanguageModel` | The language model instance to use `[content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:49-52]()`. |
| `prompt` | `string` \| `Array<ModelMessage>` | The input prompt or list of messages `[content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:60-63]()`. |
| `instructions` | `Instructions` | System instructions for the model (renamed from `system` in v7) `[content/docs/08-migration-guides/23-migration-guide-7-0.mdx:87-90]()`. |
| `tools` | `ToolSet` | Definitions for tools the model can call `[content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:21-30]()`. |
| `stopWhen` | `StopCondition` \| `StopCondition[]` | Condition(s) for ending the multi-step agent loop `[content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:87-92]()`. |
| `telemetry` | `TelemetryOptions` | Configuration for OpenTelemetry tracking `[packages/ai/src/generate-text/generate-text.ts:40-42]()`. |
| `abortSignal` | `AbortSignal` | Signal to cancel the request and active tool executions `[packages/ai/src/generate-text/generate-text.ts:140-142]()`. |

Sources: `[packages/ai/src/generate-text/generate-text.ts:40-42]`, `[content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx:43-63]`, `[content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:21-45]`, `[content/docs/08-migration-guides/23-migration-guide-7-0.mdx:87-90]()`

---

## Streaming Architecture and Stitchable Pipeline

`streamText` uses a sophisticated pipeline of transformations to process raw provider chunks (`LanguageModelV4StreamPart`) into structured text deltas, tool calls, and UI streams `[packages/ai/src/generate-text/stream-text.ts:88-153]`.

### Streaming Pipeline Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS["RealtimeUserStream"]
    end

    subgraph "CodeEntitySpaceCoreSDK"
        RAW["LanguageModelV4StreamPart <br/> @ai-sdk/provider"]
        CSTPT["createStreamTextPartTransform <br/> packages/ai/src/generate-text/"]
        CETT["executeToolsFromStream <br/> packages/ai/src/generate-text/execute-tools-from-stream.ts"]
        SS["smoothStream <br/> packages/ai/src/generate-text/smooth-stream.ts"]
        AIS["AsyncIterableStream <br/> packages/ai/src/util/async-iterable-stream.ts"]
    end
    
    NS --> RAW
    RAW --> CSTPT
    CSTPT --> CETT
    CETT --> SS
    SS --> AIS
    AIS --> TRS["textStream"]
    AIS --> FTS["fullStream"]
```
Sources: `[packages/ai/src/generate-text/stream-text.ts:88-153]`, `[packages/ai/src/generate-text/smooth-stream.ts:1-54]`, `[packages/ai/src/util/async-iterable-stream.ts:70-76]()`

### Stitchable Streams and Multi-Step Stitching
When multi-step tool execution occurs across multiple sequential LLM calls, `streamText` uses `createStitchableStream` (`packages/ai/src/util/create-stitchable-stream.ts`) to seamlessly append subsequent model generation streams into a single unbroken consumer stream without breaking client connections or stream protocols `[packages/ai/src/generate-text/stream-text.ts:76-85]()`.

### `smoothStream` Transformation
`smoothStream` (`packages/ai/src/generate-text/smooth-stream.ts`) is a chunk transformation utility that spaces out text deltas to provide a natural, even typing effect for UI consumption, supporting custom chunk detectors (`ChunkDetector`) `[packages/ai/src/generate-text/index.ts:54]`.

Sources: `[packages/ai/src/generate-text/stream-text.ts:76-94]`, `[packages/ai/src/generate-text/smooth-stream.ts:1-54]`, `[packages/ai/src/util/async-iterable-stream.ts:70-76]()`

---

## Lifecycle and Multi-Step Generation (`doGenerate` / `doStream`)

Both functions support multi-step execution where the model generates a tool call, the SDK executes the tool, feeds the result back into the prompt messages, and continues until a stop condition is met `[packages/ai/src/generate-text/generate-text.ts:99-110]`, `[packages/ai/src/generate-text/stop-condition.ts:1-77]()`.

```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant Core as "generateText() / streamText() <br/> packages/ai/src/generate-text/"
    participant LM as "LanguageModelV4 <br/> doGenerate / doStream"
    
    App->>Core: Call with tools and prompt
    loop Until stopWhen condition met (isStepCount)
        Core->>LM: doGenerate() / doStream()
        LM-->>Core: Stream / Generate Part (Tool Call / Text Delta)
        Core->>Core: Execute Tool (executeToolCall)
        Core->>Core: Update Messages with Tool Result
    end
    Core-->>App: Final Result or Stream
```
Sources: `[packages/ai/src/generate-text/generate-text.ts:99-110]`, `[packages/ai/src/generate-text/stop-condition.ts:1-150]`, `[packages/ai/src/generate-text/execute-tool-call.ts:1-100]()`

### Loop Control and Stop Conditions
Loop termination is governed by `StopCondition` helpers defined in `packages/ai/src/generate-text/stop-condition.ts`:
- `isStepCount(maxSteps)`: Terminates the loop when the step count reaches the specified limit `[packages/ai/src/generate-text/stop-condition.ts:69]`.
- `hasToolCall`: Checks if tool calls were emitted `[packages/ai/src/generate-text/stop-condition.ts:67]`.
- `isLoopFinished`: Determines if the execution has completed all necessary turns `[packages/ai/src/generate-text/stop-condition.ts:68]`.

Sources: `[packages/ai/src/generate-text/stop-condition.ts:1-150]`, `[content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx:3-4]()`

---

## Per-Chunk Timeouts and Request Options

Timeout configurations (`TimeoutConfiguration`) are managed via `packages/ai/src/prompt/request-options.ts`, providing granular control over request longevity `[packages/ai/src/prompt/request-options.ts:36-44]()`:

| Timeout | Scope | Logic Function |
|---------|-------|----------------|
| `total` | The entire function call (including all multi-step iterations) | `getTotalTimeoutMs` `[packages/ai/src/prompt/request-options.ts:41]()` |
| `step` | A single LLM request step | `getStepTimeoutMs` `[packages/ai/src/prompt/request-options.ts:40]()` |
| `chunk` | The maximum idle time allowed between individual stream chunks | `getChunkTimeoutMs` `[packages/ai/src/prompt/request-options.ts:38]()` |
| `firstChunk` | The maximum time allowed before receiving the first chunk (TTFT) | `getFirstChunkTimeoutMs` `[packages/ai/src/prompt/request-options.ts:39]()` |

Sources: `[packages/ai/src/prompt/request-options.ts:36-44]`, `[packages/ai/src/generate-text/stream-text.ts:38-41]()`

---

## Result Objects

### `GenerateTextResult`
Contains resolved values for the entire generation process, defined in `packages/ai/src/generate-text/generate-text-result.ts` `[packages/ai/src/generate-text/generate-text.ts:81-82]`:
- `text`: The generated text from the final step `[content/docs/03-ai-sdk-core/05-generating-text.mdx:50]()`.
- `toolCalls`: Array of all tool calls made across all steps `[content/docs/03-ai-sdk-core/05-generating-text.mdx:53]()`.
- `usage`: Total token usage across all steps `[content/docs/03-ai-sdk-core/05-generating-text.mdx:57]()`.
- `steps`: Detailed results for each intermediate step, including `performance` metrics (`effectiveOutputTokensPerSecond`, `timeToFirstOutputMs`, etc.) `[content/docs/03-ai-sdk-core/05-generating-text.mdx:59-73]()`.

### `StreamTextResult`
Provides access to live asynchronous streams and result promises, defined in `packages/ai/src/generate-text/stream-text-result.ts` `[packages/ai/src/generate-text/stream-text-result.ts:136-140]`:
- `textStream`: An `AsyncIterableStream<string>` streaming text deltas `[packages/ai/src/generate-text/stream-text-result.ts:136]()`.
- `fullStream` (accessed via `stream`): An `AsyncIterableStream<TextStreamPart>` containing all fine-grained events (text deltas, tool calls, tool results, usage) `[packages/ai/src/generate-text/stream-text-result.ts:253]()`.
- Result promises like `content`, `text`, `toolCalls`, `usage`, and `steps` that automatically consume the stream when awaited `[packages/ai/src/generate-text/stream-text-result.ts:146-215]()`.

Sources: `[packages/ai/src/generate-text/generate-text-result.ts:1-50]`, `[packages/ai/src/generate-text/stream-text-result.ts:136-255]`, `[content/docs/03-ai-sdk-core/05-generating-text.mdx:50-73]()`

---

## Lifecycle Callbacks

Both functions expose comprehensive experimental and stable lifecycle hooks to monitor execution phases `[content/docs/03-ai-sdk-core/05-generating-text.mdx:115-174]()`:
- `onStart`: Triggered once when generation begins `[packages/ai/src/generate-text/generate-text.ts:74-78]`.
- `onStepStart` / `onStepEnd`: Triggered at the beginning and end of each multi-step iteration `[packages/ai/src/generate-text/generate-text.ts:75-77]`.
- `onLanguageModelCallStart` / `onLanguageModelCallEnd`: Triggered around underlying provider `doGenerate` / `doStream` calls `[packages/ai/src/generate-text/generate-text.ts:85-87]`.
- `onToolExecutionStart` / `onToolExecutionEnd`: Triggered around tool execution functions `[packages/ai/src/generate-text/generate-text.ts:125-127]`.
- `onEnd`: Triggered when the entire operation completes (renamed from `onFinish` in v7) `[content/docs/08-migration-guides/23-migration-guide-7-0.mdx:90-92]()`.

Sources: `[content/docs/03-ai-sdk-core/05-generating-text.mdx:115-174]`, `[packages/ai/src/generate-text/generate-text.ts:73-87]`, `[content/docs/08-migration-guides/23-migration-guide-7-0.mdx:90-92]()`

---

# Page: Structured Output (Output API)

# Structured Output (Output API)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx](content/docs/03-ai-sdk-core/10-generating-structured-data.mdx)
- [content/docs/03-ai-sdk-core/32-decisions.mdx](content/docs/03-ai-sdk-core/32-decisions.mdx)
- [content/docs/07-reference/01-ai-sdk-core/05-embed.mdx](content/docs/07-reference/01-ai-sdk-core/05-embed.mdx)
- [content/docs/07-reference/01-ai-sdk-core/06-embed-many.mdx](content/docs/07-reference/01-ai-sdk-core/06-embed-many.mdx)
- [content/docs/07-reference/01-ai-sdk-core/06-rerank.mdx](content/docs/07-reference/01-ai-sdk-core/06-rerank.mdx)
- [content/docs/07-reference/01-ai-sdk-core/14-decide.mdx](content/docs/07-reference/01-ai-sdk-core/14-decide.mdx)
- [content/docs/07-reference/01-ai-sdk-core/28-output.mdx](content/docs/07-reference/01-ai-sdk-core/28-output.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-decision-refusal-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-decision-refusal-error.mdx)
- [content/providers/01-ai-sdk-providers/105-typesafe-ai.mdx](content/providers/01-ai-sdk-providers/105-typesafe-ai.mdx)
- [examples/ai-functions/src/decide/typesafe-ai/box.ts](examples/ai-functions/src/decide/typesafe-ai/box.ts)
- [examples/ai-functions/src/decide/typesafe-ai/image.ts](examples/ai-functions/src/decide/typesafe-ai/image.ts)
- [examples/ai-functions/src/decide/typesafe-ai/long-context.ts](examples/ai-functions/src/decide/typesafe-ai/long-context.ts)
- [examples/ai-functions/src/stream-text/google/bounded-output-array.ts](examples/ai-functions/src/stream-text/google/bounded-output-array.ts)
- [packages/ai/src/decide/decide-events.ts](packages/ai/src/decide/decide-events.ts)
- [packages/ai/src/decide/decide.test-d.ts](packages/ai/src/decide/decide.test-d.ts)
- [packages/ai/src/decide/decide.test.ts](packages/ai/src/decide/decide.test.ts)
- [packages/ai/src/decide/decide.ts](packages/ai/src/decide/decide.ts)
- [packages/ai/src/decide/decision-result.ts](packages/ai/src/decide/decision-result.ts)
- [packages/ai/src/decide/openai-decisions.test.ts](packages/ai/src/decide/openai-decisions.test.ts)
- [packages/ai/src/decide/unsupported-box.test.ts](packages/ai/src/decide/unsupported-box.test.ts)
- [packages/ai/src/decide/validate-decision.ts](packages/ai/src/decide/validate-decision.ts)
- [packages/ai/src/embed/__snapshots__/embed-many.test.ts.snap](packages/ai/src/embed/__snapshots__/embed-many.test.ts.snap)
- [packages/ai/src/embed/__snapshots__/embed.test.ts.snap](packages/ai/src/embed/__snapshots__/embed.test.ts.snap)
- [packages/ai/src/embed/embed-events.ts](packages/ai/src/embed/embed-events.ts)
- [packages/ai/src/embed/embed-many.test.ts](packages/ai/src/embed/embed-many.test.ts)
- [packages/ai/src/embed/embed-many.ts](packages/ai/src/embed/embed-many.ts)
- [packages/ai/src/embed/embed.test.ts](packages/ai/src/embed/embed.test.ts)
- [packages/ai/src/embed/embed.ts](packages/ai/src/embed/embed.ts)
- [packages/ai/src/error/decision-refusal-error.test.ts](packages/ai/src/error/decision-refusal-error.test.ts)
- [packages/ai/src/generate-object/__snapshots__/stream-object.test.ts.snap](packages/ai/src/generate-object/__snapshots__/stream-object.test.ts.snap)
- [packages/ai/src/generate-object/generate-object.test.ts](packages/ai/src/generate-object/generate-object.test.ts)
- [packages/ai/src/generate-object/generate-object.ts](packages/ai/src/generate-object/generate-object.ts)
- [packages/ai/src/generate-object/stream-object.test.ts](packages/ai/src/generate-object/stream-object.test.ts)
- [packages/ai/src/generate-object/stream-object.ts](packages/ai/src/generate-object/stream-object.ts)
- [packages/ai/src/generate-object/structured-output-events.ts](packages/ai/src/generate-object/structured-output-events.ts)
- [packages/ai/src/generate-text/output.test.ts](packages/ai/src/generate-text/output.test.ts)
- [packages/ai/src/generate-text/output.ts](packages/ai/src/generate-text/output.ts)
- [packages/ai/src/rerank/__snapshots__/rerank.test.ts.snap](packages/ai/src/rerank/__snapshots__/rerank.test.ts.snap)
- [packages/ai/src/rerank/index.ts](packages/ai/src/rerank/index.ts)
- [packages/ai/src/rerank/rerank-events.ts](packages/ai/src/rerank/rerank-events.ts)
- [packages/ai/src/rerank/rerank.test.ts](packages/ai/src/rerank/rerank.test.ts)
- [packages/ai/src/rerank/rerank.ts](packages/ai/src/rerank/rerank.ts)
- [packages/ai/src/test/mock-embedding-model-v2.ts](packages/ai/src/test/mock-embedding-model-v2.ts)
- [packages/ai/src/util/create-stitchable-stream.test.ts](packages/ai/src/util/create-stitchable-stream.test.ts)
- [packages/ai/src/util/create-stitchable-stream.ts](packages/ai/src/util/create-stitchable-stream.ts)
- [packages/gateway/src/gateway-decision-model.test.ts](packages/gateway/src/gateway-decision-model.test.ts)
- [packages/gateway/src/gateway-decision-model.ts](packages/gateway/src/gateway-decision-model.ts)
- [packages/openai/src/openai-decision-model-options.ts](packages/openai/src/openai-decision-model-options.ts)
- [packages/openai/src/openai-decision-model.ts](packages/openai/src/openai-decision-model.ts)
- [packages/openai/src/openai-decision.test.ts](packages/openai/src/openai-decision.test.ts)
- [packages/provider-utils/src/decision-language-model.test.ts](packages/provider-utils/src/decision-language-model.test.ts)
- [packages/provider-utils/src/decision-language-model.ts](packages/provider-utils/src/decision-language-model.ts)
- [packages/provider/src/decision-model/v4/decision-model-v4-call-options.ts](packages/provider/src/decision-model/v4/decision-model-v4-call-options.ts)
- [packages/provider/src/decision-model/v4/decision-model-v4-question.ts](packages/provider/src/decision-model/v4/decision-model-v4-question.ts)
- [packages/provider/src/decision-model/v4/decision-model-v4-result.ts](packages/provider/src/decision-model/v4/decision-model-v4-result.ts)
- [packages/rsc/src/stream-ui/stream-ui.tsx](packages/rsc/src/stream-ui/stream-ui.tsx)
- [packages/typesafe-ai/src/index.ts](packages/typesafe-ai/src/index.ts)
- [packages/typesafe-ai/src/lazy-schemas.test.ts](packages/typesafe-ai/src/lazy-schemas.test.ts)
- [packages/typesafe-ai/src/typesafe-ai-decision-api.ts](packages/typesafe-ai/src/typesafe-ai-decision-api.ts)
- [packages/typesafe-ai/src/typesafe-ai-decision-model-options.ts](packages/typesafe-ai/src/typesafe-ai-decision-model-options.ts)
- [packages/typesafe-ai/src/typesafe-ai-decision-model.test.ts](packages/typesafe-ai/src/typesafe-ai-decision-model.test.ts)
- [packages/typesafe-ai/src/typesafe-ai-decision-model.ts](packages/typesafe-ai/src/typesafe-ai-decision-model.ts)
- [packages/typesafe-ai/src/typesafe-ai-file-part-options.ts](packages/typesafe-ai/src/typesafe-ai-file-part-options.ts)
- [packages/typesafe-ai/src/typesafe-ai-provider.test.ts](packages/typesafe-ai/src/typesafe-ai-provider.test.ts)

</details>



This page documents the Output API — the `Output` namespace and the `output` parameter accepted by `generateText` and `streamText` — which enables schema-validated structured data generation from language models.

The `Output` API is the modern standard for structured data in the AI SDK. While the legacy `generateObject` and `streamObject` functions remain available, the Output API integrates structured generation directly into the core text generation lifecycle [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:14-16]().

---

## Overview and Architecture

The Output API standardizes structured object generation across model providers by mapping high-level schema definitions to provider-specific "JSON modes" or tool-calling constraints [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:11-14]().

The core of this system is the `Output` interface (`Output<OUTPUT, PARTIAL, ELEMENT>` defined in `packages/ai/src/generate-text/output.ts`), which defines how to:
1. **Request a format:** Via the `responseFormat` property sent to the language model [packages/ai/src/generate-text/output.ts:30-32]().
2. **Parse the complete output:** Validating the final string against a schema via `parseCompleteOutput()` [packages/ai/src/generate-text/output.ts:35-44]().
3. **Parse the partial output:** Handling incomplete JSON chunks during streaming via `parsePartialOutput()` [packages/ai/src/generate-text/output.ts:47-51]().
4. **Create stream transforms:** Emitting individual elements for array outputs via `createElementStreamTransform()` [packages/ai/src/generate-text/output.ts:54-58]().

### Diagram: Natural Language to Code Entity Mapping for Structured Output

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL_Prompt["User Prompt: 'Generate a lasagna recipe'"]
        NL_Schema["Data Requirements: Object with name, ingredients, steps"]
    end

    subgraph "CodeEntitySpace"
        CE_Generate["generateText() / streamText()"]
        CE_Output["Output.object({ schema })"]
        CE_Interface["Output Interface"]
        CE_ParseComplete["parseCompleteOutput()"]
        CE_ParsePartial["parsePartialOutput()"]
    end

    subgraph "ProviderLayer"
        PL_Model["LanguageModelV4"]
        PL_Format["responseFormat: { type: 'json', schema }"]
    end

    NL_Prompt --> CE_Generate
    NL_Schema --> CE_Output
    CE_Output --> CE_Generate
    CE_Generate --> CE_Interface
    CE_Interface -- "implements" --> CE_ParseComplete
    CE_Interface -- "implements" --> CE_ParsePartial
    CE_ParseComplete --> PL_Model
    PL_Model --> PL_Format
```

Sources: [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:14-50](), [packages/ai/src/generate-text/output.ts:21-57]()

---

## Output Modes and Factory Methods

The `Output` namespace provides several factory methods to define expected data structures and validation boundaries [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:131-134]().

| Factory Method | Return Type | Validation Strategy | Streaming Support |
| :--- | :--- | :--- | :--- |
| `Output.text()` | `string` | None | `textStream` [packages/ai/src/generate-text/output.ts:67-77]() |
| `Output.object({ schema })` | `OBJECT` | Schema Validation | `partialOutputStream` [packages/ai/src/generate-text/output.ts:110-179]() |
| `Output.array({ element })` | `Array<ELEMENT>` | Per-element Validation | `elementStream` [packages/ai/src/generate-text/output.ts:200-256]() |
| `Output.json()` | `JSONValue` | Valid JSON only | `partialOutputStream` [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:250-253]() |
| `Output.choice(options)` | `string` | Enum Validation | N/A [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:270-273]() |

### `Output.text()`
The default mode. It requests `responseFormat: { type: 'text' }` and returns the model's response as a raw string [packages/ai/src/generate-text/output.ts:65-67]().

### `Output.object({ schema, name, description })`
Requests a single JSON object matching the provided schema. It uses `asSchema()` to normalize Zod, Valibot, or JSON schemas [packages/ai/src/generate-text/output.ts:109-111]().
- **JSON Schema Conversion:** The SDK resolves the internal `jsonSchema` from the provided validator to pass to the provider [packages/ai/src/generate-text/output.ts:114-119]().
- **Validation:** Uses `safeValidateTypes` to ensure the final string matches the schema [packages/ai/src/generate-text/output.ts:144-147](). If validation fails, it throws a `NoObjectGeneratedError` [packages/ai/src/generate-text/output.ts:150-158]().

### `Output.array({ element })`
Specialized for generating lists. It wraps the provided `element` schema into a JSON schema of `type: "array"` [packages/ai/src/generate-text/output.ts:200-228]().
- **Element Streaming:** Unlike standard objects, `Output.array` provides a `createElementStreamTransform` which uses `EnrichedStreamPart` to identify and emit completed array elements as soon as they are parsed [packages/ai/src/generate-text/output.ts:54-58]().

### `Output.json()` and `Output.choice()`
- `Output.json()` ensures that the response parses successfully as arbitrary JSON without enforcing a strict static schema [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:250-253]().
- `Output.choice(options)` validates that the generated output string belongs to a predefined set of enum choices [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:270-273]().

Sources: [packages/ai/src/generate-text/output.ts:59-256](), [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:131-280]()

---

## `generateObject` and `streamObject` Implementation

While the Output API integrated into `generateText` and `streamText` is preferred, the standalone functions `generateObject` (defined in `packages/ai/src/generate-object/generate-object.ts`) and `streamObject` (defined in `packages/ai/src/generate-object/stream-object.ts`) provide dedicated wrappers for object generation.

- **`generateObject`**: Calls the language model with an implicit JSON response format derived from the schema, parses the text response via `safeParseJSON`, validates it against the schema, and returns a `GenerateObjectResult` containing the typed `.object` [packages/ai/src/generate-object/generate-object.ts:48-129]().
- **`streamObject`**: Wraps `streamText` behavior, emitting a `partialObjectStream` that yields deeply partial typed objects as tokens stream in [packages/ai/src/generate-object/stream-object.ts:126-162]().

### Diagram: Natural Language to Code Entity Mapping for `generateObject`

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL_Query["Prompt: 'Extract user profile from text'"]
    end

    subgraph "CodeEntitySpace"
        CE_GenObj["generateObject()"]
        CE_ValInput["validateObjectGenerationInput()"]
        CE_GetStrategy["getOutputStrategy()"]
        CE_ParseVal["parseAndValidateObjectResultWithRepair()"]
    end

    subgraph "ProviderSpace"
        LM_V4["MockLanguageModelV4 / LanguageModelV4"]
        LM_Gen["doGenerate()"]
    end

    NL_Query --> CE_GenObj
    CE_GenObj --> CE_ValInput
    CE_GenObj --> CE_GetStrategy
    CE_GenObj --> LM_Gen
    LM_Gen --> LM_V4
    LM_V4 --> CE_ParseVal
```

Sources: [packages/ai/src/generate-object/generate-object.ts:48-129](), [packages/ai/src/generate-object/stream-object.ts:126-162]()

---

## JSON Schema Conversion and `responseFormat`

Model providers require structured formatting rules to be transmitted via standardized payloads. The AI SDK translates high-level validation schemas into provider-agnostic `responseFormat` structures [packages/ai/src/generate-text/output.ts:30-32]().

- **Schema Normalization:** Schemas defined via Zod or Valibot are converted into standard JSON Schema representations [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:17-18]().
- **Response Format Object:** The resulting `responseFormat` object passed to `LanguageModelV4` contains `{ type: 'json', schema, name, description }` [packages/ai/src/generate-text/output.ts:116-121]().

### Diagram: Schema Conversion and Response Format Pipeline

```mermaid
flowchart TD
    subgraph "ValidationSchema"
        VS["Zod / Valibot Schema"]
    end

    subgraph "AISDKCorePipeline"
        AS["asSchema()"]
        JS["JSON Schema 7"]
        RF["responseFormat Object"]
    end

    subgraph "ProviderAdapters"
        LM["LanguageModelV4 doGenerate() / doStream()"]
    end

    VS --> AS --> JS --> RF --> LM
```

Sources: [packages/ai/src/generate-text/output.ts:109-121](), [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:17-18]()

---

## Provider Structured Outputs Options

Providers may accept custom structured output configurations via `providerOptions` passed to `generateText`, `streamText`, `generateObject`, or `streamObject` [packages/ai/src/generate-object/generate-object.ts:105-107]().

- **Strict Schema Enforcement:** Providers like OpenAI support strict structured output flags (`strict: true`) embedded in provider options or response format definitions to guarantee adherence to the JSON schema.
- **Provider Metadata:** During generation, provider-specific metadata returned in model responses is captured under `providerMetadata` and made available in result objects and completion callbacks [packages/ai/src/generate-object/stream-object.ts:118-122]().

Sources: [packages/ai/src/generate-object/generate-object.ts:105-107](), [packages/ai/src/generate-object/stream-object.ts:91-123]()

---

## Partial Output Streaming & Element Stream Transforms

When streaming structured data via `streamText` or `streamObject`, the SDK handles incomplete JSON chunks using robust partial parsing routines [packages/ai/src/generate-text/output.ts:163-180]().

- **Partial Parsing:** `parsePartialOutput` utilizes `parsePartialJson` to repair and parse truncated JSON strings into `DeepPartial<OBJECT>` [packages/ai/src/generate-text/output.ts:163-178](), [packages/ai/src/generate-object/stream-object.ts:43]().
- **Element Stream Transform:** For array outputs, the stream transform monitors the accumulation buffer and emits fully realized elements as they complete [packages/ai/src/generate-text/output.ts:54-58]().

### Diagram: Partial Stream Processing Flow

```mermaid
flowchart LR
    subgraph "StreamChunks"
        SC1["Chunk: '{ \"recipe\": { \"name\": \"Las\" } }'"]
    end

    subgraph "OutputParser"
        PO["parsePartialOutput()"]
        PP["parsePartialJson()"]
    end

    subgraph "DerivedStreams"
        POS["partialOutputStream"]
    end

    SC1 --> PO --> PP -->|"partial object"| POS
```

Sources: [packages/ai/src/generate-text/output.ts:47-58](), [packages/ai/src/generate-object/stream-object.ts:43](), [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:80-107]()

---

## Experimental Decide / Decision API

The AI SDK provides an experimental `decide()` function and corresponding decision models (e.g., `DecisionModelV4`, `openai-decision-model.ts`, `gateway-decision-model.ts`) for classification and decision-making workflows [packages/ai/src/decide/decide.ts]().

- **Decision Routing:** Evaluates prompts against strict choice or action criteria and returns structured decision objects via `validateDecision` [packages/ai/src/decide/validate-decision.ts]().
- **Integration:** Bridges underlying decision language models (`DecisionLanguageModel`) with unified provider options and type-safe schema definitions [packages/provider-utils/src/decision-language-model.ts]().

Sources: [packages/ai/src/decide/decide.ts](), [packages/ai/src/decide/validate-decision.ts](), [packages/provider-utils/src/decision-language-model.ts]()

---

## Error Handling and Lifecycle Events

Structured output generation introduces distinct validation failure modes when model outputs deviate from the requested schema [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:11-12]().

- **Completion Errors:** If `generateText` or `generateObject` receives unparseable JSON or data failing type validation, it throws a `NoObjectGeneratedError` containing response metadata, usage statistics, and raw text [packages/ai/src/generate-text/output.ts:132-158]().
- **Stream Error Handling:** `streamText` and `streamObject` intercept streaming errors and route them through the `onError` callback instead of crashing the execution stream [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:111-127](), [packages/ai/src/generate-object/stream-object.ts:82-84]().
- **Lifecycle Callbacks:** Operations support lifecycle hooks such as `onStart`, `onStepStart`, `onStepEnd`, and `onFinish` to inspect token usage, parsed objects, and validation errors [packages/ai/src/generate-object/stream-object.ts:87-123](), [packages/ai/src/generate-object/generate-object.ts:109-116]().

Sources: [packages/ai/src/generate-text/output.ts:132-158](), [packages/ai/src/generate-object/stream-object.ts:82-123](), [content/docs/03-ai-sdk-core/10-generating-structured-data.mdx:111-127]()

---

# Page: Tool Calling and Multi-Step Agents

# Tool Calling and Multi-Step Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/docs/model-cards.tsx](apps/docs/components/docs/model-cards.tsx)
- [content/cookbook/00-guides/03-slackbot.mdx](content/cookbook/00-guides/03-slackbot.mdx)
- [content/cookbook/00-guides/06-agent-skills.mdx](content/cookbook/00-guides/06-agent-skills.mdx)
- [content/cookbook/00-guides/08-agent-context-compaction.mdx](content/cookbook/00-guides/08-agent-context-compaction.mdx)
- [content/cookbook/00-guides/index.mdx](content/cookbook/00-guides/index.mdx)
- [content/cookbook/05-node/22-stream-text-with-image-prompt.mdx](content/cookbook/05-node/22-stream-text-with-image-prompt.mdx)
- [content/cookbook/05-node/23-stream-text-with-file-prompt.mdx](content/cookbook/05-node/23-stream-text-with-file-prompt.mdx)
- [content/cookbook/05-node/56-web-search-agent.mdx](content/cookbook/05-node/56-web-search-agent.mdx)
- [content/docs/02-foundations/03-prompts.mdx](content/docs/02-foundations/03-prompts.mdx)
- [content/docs/02-foundations/04-tools.mdx](content/docs/02-foundations/04-tools.mdx)
- [content/docs/03-agents/01-overview.mdx](content/docs/03-agents/01-overview.mdx)
- [content/docs/03-agents/02-building-agents.mdx](content/docs/03-agents/02-building-agents.mdx)
- [content/docs/03-agents/04-loop-control.mdx](content/docs/03-agents/04-loop-control.mdx)
- [content/docs/03-agents/06-tool-approvals.mdx](content/docs/03-agents/06-tool-approvals.mdx)
- [content/docs/03-agents/09-chat-platforms.mdx](content/docs/03-agents/09-chat-platforms.mdx)
- [content/docs/03-agents/10-eve.mdx](content/docs/03-agents/10-eve.mdx)
- [content/docs/03-agents/index.mdx](content/docs/03-agents/index.mdx)
- [content/docs/03-ai-sdk-core/16-mcp-tools.mdx](content/docs/03-ai-sdk-core/16-mcp-tools.mdx)
- [content/docs/04-ai-sdk-ui/04-generative-user-interfaces.mdx](content/docs/04-ai-sdk-ui/04-generative-user-interfaces.mdx)
- [content/docs/04-ai-sdk-ui/21-transport.mdx](content/docs/04-ai-sdk-ui/21-transport.mdx)
- [content/docs/05-ai-sdk-rsc/10-migrating-to-ui.mdx](content/docs/05-ai-sdk-rsc/10-migrating-to-ui.mdx)
- [content/docs/06-advanced/10-vercel-deployment-guide.mdx](content/docs/06-advanced/10-vercel-deployment-guide.mdx)
- [content/docs/07-reference/01-ai-sdk-core/15-agent.mdx](content/docs/07-reference/01-ai-sdk-core/15-agent.mdx)
- [content/docs/07-reference/01-ai-sdk-core/17-create-agent-ui-stream.mdx](content/docs/07-reference/01-ai-sdk-core/17-create-agent-ui-stream.mdx)
- [content/docs/07-reference/01-ai-sdk-core/18-create-agent-ui-stream-response.mdx](content/docs/07-reference/01-ai-sdk-core/18-create-agent-ui-stream-response.mdx)
- [content/docs/07-reference/01-ai-sdk-core/18-pipe-agent-ui-stream-to-response.mdx](content/docs/07-reference/01-ai-sdk-core/18-pipe-agent-ui-stream-to-response.mdx)
- [content/docs/07-reference/01-ai-sdk-core/23-create-mcp-client.mdx](content/docs/07-reference/01-ai-sdk-core/23-create-mcp-client.mdx)
- [content/docs/09-troubleshooting/10-use-chat-tools-no-response.mdx](content/docs/09-troubleshooting/10-use-chat-tools-no-response.mdx)
- [content/tools-registry/registry.ts](content/tools-registry/registry.ts)
- [contributing/add-new-tool-to-registry.md](contributing/add-new-tool-to-registry.md)
- [examples/ai-e2e-next/app/chat/test-perplexity/page.tsx](examples/ai-e2e-next/app/chat/test-perplexity/page.tsx)
- [examples/ai-functions/src/stream-text/perplexity/finance-search.ts](examples/ai-functions/src/stream-text/perplexity/finance-search.ts)
- [packages/ai/src/agent/agent.ts](packages/ai/src/agent/agent.ts)
- [packages/ai/src/agent/create-agent-ui-stream-response.ts](packages/ai/src/agent/create-agent-ui-stream-response.ts)
- [packages/ai/src/agent/create-agent-ui-stream.ts](packages/ai/src/agent/create-agent-ui-stream.ts)
- [packages/ai/src/agent/pipe-agent-ui-stream-to-response.ts](packages/ai/src/agent/pipe-agent-ui-stream-to-response.ts)
- [packages/ai/src/agent/tool-loop-agent-settings.ts](packages/ai/src/agent/tool-loop-agent-settings.ts)
- [packages/ai/src/agent/tool-loop-agent.test-d.ts](packages/ai/src/agent/tool-loop-agent.test-d.ts)
- [packages/ai/src/agent/tool-loop-agent.test.ts](packages/ai/src/agent/tool-loop-agent.test.ts)
- [packages/ai/src/agent/tool-loop-agent.ts](packages/ai/src/agent/tool-loop-agent.ts)
- [packages/ai/src/generate-text/collect-tool-approvals.test.ts](packages/ai/src/generate-text/collect-tool-approvals.test.ts)
- [packages/ai/src/generate-text/collect-tool-approvals.ts](packages/ai/src/generate-text/collect-tool-approvals.ts)
- [packages/ai/src/generate-text/tool-approval-follow-up.test.ts](packages/ai/src/generate-text/tool-approval-follow-up.test.ts)
- [packages/ai/src/generate-text/validate-tool-approvals.node.test.ts](packages/ai/src/generate-text/validate-tool-approvals.node.test.ts)
- [packages/ai/src/generate-text/validate-tool-approvals.test.ts](packages/ai/src/generate-text/validate-tool-approvals.test.ts)
- [packages/ai/src/generate-text/validate-tool-approvals.ts](packages/ai/src/generate-text/validate-tool-approvals.ts)
- [packages/mcp/src/error/mcp-client-error.ts](packages/mcp/src/error/mcp-client-error.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/mcp/src/tool/mcp-client.test.ts](packages/mcp/src/tool/mcp-client.test.ts)
- [packages/mcp/src/tool/mcp-client.ts](packages/mcp/src/tool/mcp-client.ts)
- [packages/mcp/src/tool/mcp-http-transport.test.ts](packages/mcp/src/tool/mcp-http-transport.test.ts)
- [packages/mcp/src/tool/mcp-http-transport.ts](packages/mcp/src/tool/mcp-http-transport.ts)
- [packages/mcp/src/tool/mcp-sse-transport.test.ts](packages/mcp/src/tool/mcp-sse-transport.test.ts)
- [packages/mcp/src/tool/mcp-sse-transport.ts](packages/mcp/src/tool/mcp-sse-transport.ts)
- [packages/mcp/src/tool/mcp-transport.ts](packages/mcp/src/tool/mcp-transport.ts)
- [packages/mcp/src/tool/mock-mcp-transport.ts](packages/mcp/src/tool/mock-mcp-transport.ts)
- [packages/mcp/src/tool/oauth-credential-invalidation.test.ts](packages/mcp/src/tool/oauth-credential-invalidation.test.ts)
- [packages/mcp/src/tool/oauth-types.ts](packages/mcp/src/tool/oauth-types.ts)
- [packages/mcp/src/tool/oauth.test.ts](packages/mcp/src/tool/oauth.test.ts)
- [packages/mcp/src/tool/oauth.ts](packages/mcp/src/tool/oauth.ts)
- [packages/mcp/src/tool/types.ts](packages/mcp/src/tool/types.ts)
- [packages/mcp/src/util/oauth-util.ts](packages/mcp/src/util/oauth-util.ts)
- [packages/workflow/src/workflow-agent-approval.test.ts](packages/workflow/src/workflow-agent-approval.test.ts)

</details>



This page covers the technical architecture of tool calling, execution lifecycles, approval workflows, provider-executed tools, multi-step agents, Model Context Protocol (MCP) client integration, code-mode tools, and policy-based authorization in the AI SDK.

---

## 1. Tool Definitions and Types

Tools allow language models to interact with external APIs, execute code, and perform discrete computational tasks [content/docs/02-foundations/04-tools.mdx:8-12](). The AI SDK provides a provider-agnostic tool definition model via the `tool()` and `dynamicTool()` helpers [content/docs/02-foundations/04-tools.mdx:46-87]().

### Tool Structure and Schema Properties
A tool object consists of:
- **`description`**: Static guidance text or a dynamic function deriving context from the environment [content/docs/02-foundations/04-tools.mdx:26-26]().
- **`inputSchema`**: A Zod or JSON schema used by the LLM and the SDK to validate arguments [content/docs/02-foundations/04-tools.mdx:27-27]().
- **`contextSchema`**: Optional schema specifying dependency injections supplied through `toolsContext` [content/docs/03-agents/02-building-agents.mdx:100-103]().
- **`execute`**: An asynchronous execution handler receiving validated inputs and execution options [content/docs/02-foundations/04-tools.mdx:28-28]().
- **`toModelOutput`**: Optional mapper converting execution results into text or binary content parts [packages/mcp/src/tool/mcp-client.ts:209-239]().

### Tool Categories
| Type | Execution Host | Schema Source | Portability |
| :--- | :--- | :--- | :--- |
| **Function Tools** | Application code | User-defined | Provider-agnostic |
| **Dynamic Tools** | Application code | Runtime-discovered | Provider-agnostic |
| **Provider-Defined** | Application code | Provider specification | Provider-specific |
| **Provider-Executed**| Provider servers | Provider specification | Provider-specific |

Sources: [content/docs/02-foundations/04-tools.mdx:42-144](), [packages/mcp/src/tool/mcp-client.ts:209-239]()

---

## 2. Tool Execution Lifecycle and Flow

When `generateText` or `streamText` processes a prompt containing tools, the core runtime negotiates tool calls across single or multiple generation steps.

### Execution Flow Architecture

This diagram bridges the natural language request space to the concrete code entities handling tool resolution and execution.

```mermaid
sequenceDiagram
    participant NL as "Natural Language Prompt"
    participant Core as "generateText / streamText [packages/ai/src/agent/agent.ts:209-218]()"
    participant Model as "LanguageModelV4 (Provider)"
    participant ToolSet as "ToolSet & tool() [content/docs/02-foundations/04-tools.mdx:54-54]()"
    participant Exec as "Tool.execute() [content/docs/02-foundations/04-tools.mdx:28-28]()"

    NL->>Core: "User asks for real-time data"
    Core->>Model: "Submits prompt with serialized ToolSet schemas"
    Model-->>Core: "Emits tool-call part (id, args)"
    Core->>ToolSet: "Validates args against inputSchema [content/docs/02-foundations/04-tools.mdx:27-27]()"
    ToolSet->>Exec: "Invokes execute({args}, {toolsContext})"
    Exec-->>Core: "Returns structured ToolResultOutput"
    Core->>Model: "Feeds tool results back in multi-step iteration"
    Model-->>Core: "Generates final synthesized text response"
```

Sources: [content/docs/02-foundations/04-tools.mdx:18-41](), [packages/ai/src/agent/agent.ts:209-218]()

---

## 3. Tool Approvals, `needsApproval`, and Policy Authorization

To safeguard automated workflows, the AI SDK supports granular tool approval configurations [content/docs/03-agents/02-building-agents.mdx:188-190]().

### Approval Statuses and Configuration
Approvals are configured via `toolApproval` on `ToolLoopAgent`, `generateText`, or `streamText` [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:108-113]().
- **`'not-applicable'`**: Default execution path without approval overhead.
- **`'approved'`**: Automatic approval with attached metadata or reason.
- **`'denied'`**: Automatic denial blocking tool execution.
- **`'user-approval'`**: Pauses execution to await human authorization.

Security against client tampering is maintained using `experimental_toolApprovalSecret`, which HMAC-signs approval payloads upon issuance [packages/ai/src/agent/tool-loop-agent-settings.ts:148-152]().

### Policy-Based Approvals (`@ai-sdk/policy-opa`)
The `@ai-sdk/policy-opa` package provides policy-as-code authorization using Open Policy Agent (OPA). It evaluates Rego policies against tool call payloads, supporting shadow modes and automated capability checks [packages/workflow/src/workflow-agent.ts:39-46]().

Sources: [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:108-113](), [packages/ai/src/agent/tool-loop-agent-settings.ts:148-152](), [packages/workflow/src/workflow-agent.ts:39-46]()

---

## 4. Multi-Step Agents, Loop Control, and `stopWhen`

Multi-step agents orchestrate reasoning-and-acting loops where the model evaluates tool outputs over successive turns [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:6-10]().

### `ToolLoopAgent`
The `ToolLoopAgent` class encapsulates model settings, instructions, and tool sets into a reusable agent runtime [content/docs/03-agents/02-building-agents.mdx:8-19](), [packages/ai/src/agent/tool-loop-agent.ts:39-44]().

- **`stopWhen`**: Determines loop termination conditions (e.g., `isStepCount(20)`) [packages/ai/src/agent/tool-loop-agent-settings.ts:89-93]().
- **`prepareStep`**: Intercepts step generation to dynamically alter model parameters like temperature or inject runtime context overrides [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:129-134]().
- **`runtimeContext`**: Immutable context object flowing through loop iterations, available in lifecycle callbacks and tool execution functions [content/docs/03-agents/02-building-agents.mdx:80-86]().

### `WorkflowAgent`
The `WorkflowAgent` (from `@ai-sdk/workflow`) leverages a `streamTextIterator` to execute resilient multi-step workflows, handling fatal errors by converting them into tool execution failure results to prevent workflow crashes [packages/workflow/src/workflow-agent.ts:48-112]().

Sources: [packages/ai/src/agent/tool-loop-agent.ts:39-44](), [packages/ai/src/agent/tool-loop-agent-settings.ts:89-95](), [packages/workflow/src/workflow-agent.ts:48-112]()

---

## 5. Model Context Protocol (MCP) Client Integration

The `@ai-sdk/mcp` package implements the Model Context Protocol client, allowing applications to discover and execute tools hosted on external MCP servers [packages/mcp/src/tool/mcp-client.ts:241-270]().

### MCP Transport and Discovery Architecture

```mermaid
graph TD
    subgraph "AI SDK Application"
        A["ToolLoopAgent / generateText"] --> B["createMCPClient() [packages/mcp/src/tool/mcp-client.ts:5-5]()"]
    end
    subgraph "MCP Transport Layer"
        B --> C["HttpMCPTransport / SseMCPTransport / StdioTransport [packages/mcp/src/tool/mcp-http-transport.ts:39-39]()"]
    end
    subgraph "External MCP Server"
        C -- "JSON-RPC (tools/list)" --> D["Server Tool Registry"]
        D -- "Tool Definitions & Schemas" --> C
        C -- "JSON-RPC (tools/call)" --> E["Server Execution Engine"]
        E -- "CallToolResult" --> C
    end
    C --> F["mcpToModelOutput() [packages/mcp/src/tool/mcp-client.ts:209-239]()"]
    F --> A
```

- **`createMCPClient`**: Establishes connection via SSE, HTTP Streamable, or Stdio transports with automatic protocol version negotiation [packages/mcp/src/tool/mcp-client.ts:241-270](), [packages/mcp/src/tool/mcp-http-transport.ts:39-39]().
- **Retry Logic**: Configurable `maxRetries` handles transient network or rate-limit failures during JSON-RPC tool calls [packages/mcp/src/tool/mcp-client.ts:80-137]().
- **Result Mapping**: `mcpToModelOutput` normalizes MCP server response blocks (text, image, binary files) into standard `ToolResultOutput` structures [packages/mcp/src/tool/mcp-client.ts:209-239]().

Sources: [packages/mcp/src/tool/mcp-client.ts:80-270](), [packages/mcp/src/tool/mcp-http-transport.ts:39-39]()

---

## 6. Advanced Agent Features

### `createAgentUIStream`
The `createAgentUIStream` function manages streaming output for UI consumers, translating multi-step agent iterations, tool calls, and execution events into a unified UI message stream format [packages/ai/src/agent/create-agent-ui-stream.ts:15-20]().

### Code Mode Tool (`experimental_codeModeTool`)
The `@ai-sdk/code-mode` integration enables models to generate JavaScript/Python code that runs inside a QuickJS or Vercel Sandbox environment [content/tools-registry/registry.ts:26-56]().
- **`experimental_toolCallers`**: Restricts which tools model-generated code can invoke [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:115-120]().
- **`DIRECT_TOOL_CALL`**: Permits direct model invocation alongside sandboxed execution paths [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx:115-120]().

### Experimental Sandbox Sessions
Tools requiring isolated execution environments receive a `SandboxSession` instance via `ToolExecutionOptions`, allowing explicit delegation of file and command execution [content/docs/03-agents/02-building-agents.mdx:142-169](), [packages/ai/src/agent/agent.ts:158-158]().

Sources: [content/docs/03-agents/02-building-agents.mdx:142-169](), [content/tools-registry/registry.ts:26-56](), [packages/ai/src/agent/create-agent-ui-stream.ts:15-20](), [packages/ai/src/agent/agent.ts:158-158]()

---

# Page: Message Processing and Content Types

# Message Processing and Content Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/04-ai-sdk-ui/50-stream-protocol.mdx](content/docs/04-ai-sdk-ui/50-stream-protocol.mdx)
- [content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx](content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx](content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx)
- [content/docs/09-troubleshooting/21-missing-tool-results-error.mdx](content/docs/09-troubleshooting/21-missing-tool-results-error.mdx)
- [examples/ai-functions/src/types/tool-output-error-ui-part.ts](examples/ai-functions/src/types/tool-output-error-ui-part.ts)
- [packages/ai/src/error/missing-tool-result-error.ts](packages/ai/src/error/missing-tool-result-error.ts)
- [packages/ai/src/generate-text/to-response-messages.test.ts](packages/ai/src/generate-text/to-response-messages.test.ts)
- [packages/ai/src/generate-text/to-response-messages.ts](packages/ai/src/generate-text/to-response-messages.ts)
- [packages/ai/src/logger/log-warnings.test.ts](packages/ai/src/logger/log-warnings.test.ts)
- [packages/ai/src/logger/log-warnings.ts](packages/ai/src/logger/log-warnings.ts)
- [packages/ai/src/prompt/__snapshots__/convert-to-language-model-prompt.validation.test.ts.snap](packages/ai/src/prompt/__snapshots__/convert-to-language-model-prompt.validation.test.ts.snap)
- [packages/ai/src/prompt/content-part.ts](packages/ai/src/prompt/content-part.ts)
- [packages/ai/src/prompt/convert-to-language-model-prompt.test.ts](packages/ai/src/prompt/convert-to-language-model-prompt.test.ts)
- [packages/ai/src/prompt/convert-to-language-model-prompt.ts](packages/ai/src/prompt/convert-to-language-model-prompt.ts)
- [packages/ai/src/prompt/convert-to-language-model-prompt.validation.test.ts](packages/ai/src/prompt/convert-to-language-model-prompt.validation.test.ts)
- [packages/ai/src/prompt/data-content.ts](packages/ai/src/prompt/data-content.ts)
- [packages/ai/src/ui-message-stream/ui-message-chunks.ts](packages/ai/src/ui-message-stream/ui-message-chunks.ts)
- [packages/ai/src/ui/chat.test.ts](packages/ai/src/ui/chat.test.ts)
- [packages/ai/src/ui/chat.ts](packages/ai/src/ui/chat.ts)
- [packages/ai/src/ui/convert-to-model-messages.test.ts](packages/ai/src/ui/convert-to-model-messages.test.ts)
- [packages/ai/src/ui/convert-to-model-messages.ts](packages/ai/src/ui/convert-to-model-messages.ts)
- [packages/ai/src/ui/index.ts](packages/ai/src/ui/index.ts)
- [packages/ai/src/ui/process-ui-message-stream.test.ts](packages/ai/src/ui/process-ui-message-stream.test.ts)
- [packages/ai/src/ui/process-ui-message-stream.ts](packages/ai/src/ui/process-ui-message-stream.ts)
- [packages/ai/src/ui/ui-messages.test-d.ts](packages/ai/src/ui/ui-messages.test-d.ts)
- [packages/ai/src/ui/ui-messages.test.ts](packages/ai/src/ui/ui-messages.test.ts)
- [packages/ai/src/ui/ui-messages.ts](packages/ai/src/ui/ui-messages.ts)
- [packages/ai/src/ui/validate-ui-messages.test.ts](packages/ai/src/ui/validate-ui-messages.test.ts)
- [packages/ai/src/ui/validate-ui-messages.ts](packages/ai/src/ui/validate-ui-messages.ts)
- [packages/angular/src/lib/chat.ng.test.ts](packages/angular/src/lib/chat.ng.test.ts)
- [packages/angular/src/lib/chat.ng.ts](packages/angular/src/lib/chat.ng.ts)
- [packages/provider-utils/src/types/content-part.ts](packages/provider-utils/src/types/content-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-call-options.ts](packages/provider/src/language-model/v4/language-model-v4-call-options.ts)
- [packages/provider/src/language-model/v4/language-model-v4-file.ts](packages/provider/src/language-model/v4/language-model-v4-file.ts)
- [packages/provider/src/language-model/v4/language-model-v4-function-tool.ts](packages/provider/src/language-model/v4/language-model-v4-function-tool.ts)
- [packages/provider/src/language-model/v4/language-model-v4-prompt.ts](packages/provider/src/language-model/v4/language-model-v4-prompt.ts)
- [packages/provider/src/language-model/v4/language-model-v4-reasoning.ts](packages/provider/src/language-model/v4/language-model-v4-reasoning.ts)
- [packages/provider/src/language-model/v4/language-model-v4-source.ts](packages/provider/src/language-model/v4/language-model-v4-source.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-part.ts](packages/provider/src/language-model/v4/language-model-v4-stream-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-result.ts](packages/provider/src/language-model/v4/language-model-v4-stream-result.ts)
- [packages/provider/src/language-model/v4/language-model-v4-text.ts](packages/provider/src/language-model/v4/language-model-v4-text.ts)
- [packages/provider/src/language-model/v4/language-model-v4-tool-call.ts](packages/provider/src/language-model/v4/language-model-v4-tool-call.ts)
- [packages/react/src/use-chat.ts](packages/react/src/use-chat.ts)
- [packages/react/src/use-chat.ui.test.tsx](packages/react/src/use-chat.ui.test.tsx)
- [packages/svelte/src/chat.svelte.test.ts](packages/svelte/src/chat.svelte.test.ts)
- [packages/svelte/src/chat.svelte.ts](packages/svelte/src/chat.svelte.ts)
- [packages/vue/src/TestChatComponent.vue](packages/vue/src/TestChatComponent.vue)
- [packages/vue/src/TestChatReloadComponent.vue](packages/vue/src/TestChatReloadComponent.vue)
- [packages/vue/src/TestChatTextStreamComponent.vue](packages/vue/src/TestChatTextStreamComponent.vue)
- [packages/vue/src/TestChatToolInvocationsComponent.vue](packages/vue/src/TestChatToolInvocationsComponent.vue)
- [packages/vue/src/chat.vue.ui.test.tsx](packages/vue/src/chat.vue.ui.test.tsx)
- [packages/vue/src/use-chat.ts](packages/vue/src/use-chat.ts)

</details>



This page documents the message structures, content part types, and processing flows used throughout the AI SDK. Messages serve as the primary data structure for conversations between users and AI models, bridging frontend UI state with backend language model execution.

## Overview and Four-Level Message Architecture

The AI SDK uses a four-level message architecture to bridge the gap between user interfaces and provider-specific APIs:

1. **UI Messages (`UIMessage`)**: Rich structures used in frontend frameworks (`useChat`, `Chat`) and for client-server communication via the AI SDK stream protocol. They track UI-specific states like "streaming" or "approval-requested" [packages/ai/src/ui/ui-messages.ts:44-75]().
2. **Model Messages (`ModelMessage`)**: A clean, provider-agnostic representation used by AI SDK Core functions (`generateText`, `streamText`) [packages/ai/src/ui/convert-to-model-messages.ts:7-11]().
3. **Language Model Messages (`LanguageModelV4Prompt`)**: The standardized prompt format defined in the Provider-V4 specification.
4. **Provider-Specific Messages**: The final format required by the underlying API (e.g., OpenAI Chat Completion, Anthropic Messages).

Title: "FourLevelMessageArchitecture"
```mermaid
graph TD
    Level1["UIMessage packages/ai/src/ui/ui-messages.ts"] -->|"convertToModelMessages()"| Level2["ModelMessage packages/ai/src/ui/convert-to-model-messages.ts"]
    Level2 -->|"convertToLanguageModelPrompt()"| Level3["LanguageModelV4Prompt Provider-V4"]
    Level3 -->|"ProviderAPIAdapter"| Level4["ProviderSpecificAPIPayload"]
```

Sources: [packages/ai/src/ui/ui-messages.ts:44-75](), [packages/ai/src/ui/convert-to-model-messages.ts:7-11]()

## UIMessage Structure and Content Part Types

### Message Schema

The `UIMessage` interface is designed for rich UI rendering and tracking the lifecycle of asynchronous events like tool execution and streaming.

Title: "UIMessageEntityRelationship"
```mermaid
classDiagram
    class UIMessage {
        +string id
        +string role
        +METADATA metadata
        +Array~UIMessagePart~ parts
    }
    
    class UIMessagePart {
        <<interface>>
    }
    
    class TextUIPart {
        +type: "text"
        +string text
        +state: "streaming" | "done"
        +ProviderMetadata providerMetadata
    }
    
    class ReasoningUIPart {
        +type: "reasoning"
        +string text
        +state: "streaming" | "done"
        +ProviderMetadata providerMetadata
    }
    
    class ToolUIPart {
        +type: "tool-{name}"
        +string toolCallId
        +state: "input-streaming" | "input-available" | "output-available" | "output-error"
        +unknown input
        +unknown output
        +string errorText
        +boolean providerExecuted
    }
    
    class FileUIPart {
        +type: "file"
        +string url
        +string mediaType
        +string filename
        +ProviderReference providerReference
    }
    
    class DataUIPart {
        +type: "data-{dataType}"
        +unknown data
    }
    
    UIMessage --> UIMessagePart
    UIMessagePart <|-- TextUIPart
    UIMessagePart <|-- ReasoningUIPart
    UIMessagePart <|-- ToolUIPart
    UIMessagePart <|-- FileUIPart
    UIMessagePart <|-- DataUIPart
```

**UIMessage Properties**:
- `id`: Unique identifier for the message [packages/ai/src/ui/ui-messages.ts:51-53]().
- `role`: One of `"system"`, `"user"`, or `"assistant"` [packages/ai/src/ui/ui-messages.ts:56-58]().
- `parts`: Array of content parts that compose the message [packages/ai/src/ui/ui-messages.ts:74-76]().

Sources: [packages/ai/src/ui/ui-messages.ts:44-75]()

### Content Part Types

| Type | Purpose | Key Fields |
| :--- | :--- | :--- |
| `text` | Natural language content. | `text`, `state` ('streaming'\|'done') [packages/ai/src/ui/ui-messages.ts:97-117]() |
| `reasoning` | Model's internal thought process. | `text`, `state` [packages/ai/src/ui/ui-messages.ts:138-161]() |
| `tool` | Tool call and result lifecycle. | `toolCallId`, `state`, `input`, `output` [packages/ai/src/ui/ui-messages.ts:78-92]() |
| `file` | Multimedia or document attachments. | `url`, `mediaType`, `providerReference` [packages/ai/src/ui/ui-messages.ts:189-228]() |
| `source-url` | RAG/Grounding sources via URL. | `sourceId`, `url`, `title` [packages/ai/src/ui/ui-messages.ts:166-172]() |
| `source-document` | RAG/Grounding sources via Document. | `sourceId`, `mediaType`, `title` [packages/ai/src/ui/ui-messages.ts:177-184]() |
| `data-*` | Application-specific custom data. | `data` [packages/ai/src/ui/ui-messages.ts:262-268]() |
| `step-start` | Multi-step boundary marker. | `type: "step-start"` [packages/ai/src/ui/ui-messages.ts:258-260]() |

Sources: [packages/ai/src/ui/ui-messages.ts:78-268]()

## Message Processing Flow

### Conversion: UI Space to Model Space
The `convertToModelMessages` function transforms `UIMessage` arrays into `ModelMessage` objects. This is typically executed on the server prior to invoking core generation functions like `generateText` or `streamText` [packages/ai/src/ui/convert-to-model-messages.ts:39-57]().

Title: "ConvertToModelMessagesDataFlow"
```mermaid
flowchart TD
    UIM["UIMessage[]"] --> CONV["convertToModelMessages()"]
    CONV --> ROLE_CHECK{CheckRole}
    
    ROLE_CHECK -- system --> SYS["ConcatTextUIParts"]
    ROLE_CHECK -- user --> USR["MapTextAndFileUIParts"]
    ROLE_CHECK -- assistant --> AST["MapTextReasoningAndToolUIParts"]
    
    USR -- "hasProviderReference?" --> REF["UseSharedV4ProviderReference"]
    USR -- "noReference" --> URL["UseURLOrDataURL"]
    
    AST --> TC["GenerateToolCallParts"]
    AST --> TR["GenerateToolResultParts"]
    
    SYS & URL & REF & TC & TR --> MM["ModelMessage[]"]
```

**File Upload Handling and `providerReference`**:
When files are uploaded, they can include a `providerReference` (type `ProviderReference`). During conversion in `convertToModelMessages`, if a `providerReference` is present in a `FileUIPart`, it maps to a reference object which takes precedence over the `url` in the resulting `ModelMessage` [packages/ai/src/ui/ui-messages.ts:218-223](), [packages/ai/src/ui/convert-to-model-messages.ts:168-174]().

Sources: [packages/ai/src/ui/convert-to-model-messages.ts:39-189](), [packages/ai/src/ui/ui-messages.ts:189-228]()

### Stream Assembly: `processUIMessageStream`
On the client and within stream handlers, `processUIMessageStream` processes a stream of `UIMessageChunk` objects to incrementally build and update the UI message state [packages/ai/src/ui/process-ui-message-stream.ts:117-147]().

**Key Implementation Details**:
- **`StreamingUIMessageState`**: Tracks the current message being built, along with maps of active parts (`activeTextParts`, `activeReasoningParts`, `partialToolCalls`) receiving streaming deltas [packages/ai/src/ui/process-ui-message-stream.ts:34-51]().
- **Partial JSON Parsing**: Tool inputs update in real-time using `parsePartialJson`, allowing the UI to render tool arguments incrementally [packages/ai/src/ui/process-ui-message-stream.ts:15-15]().
- **Step Management**: Handles `start-step`, `finish-step`, and `reset-step` chunks to manage multi-step generation loops, preserving active parts across interleaved boundaries [packages/ai/src/ui/process-ui-message-stream.ts:137-194](), [packages/ai/src/ui/process-ui-message-stream.test.ts:137-194]().

Sources: [packages/ai/src/ui/process-ui-message-stream.ts:34-147](), [packages/ai/src/ui/process-ui-message-stream.test.ts:137-194]()

## Message Validation

The SDK guarantees message integrity via schema validation utilities like `validateUIMessages`. It utilizes Zod schemas to ensure that:
1. Message roles are restricted to `system`, `user`, or `assistant` [packages/ai/src/ui/validate-ui-messages.ts:90-93]().
2. Content parts match supported specifications (text, reasoning, tool, file, source, etc.) [packages/ai/src/ui/validate-ui-messages.ts:94-151]().
3. Tool states (e.g., `input-streaming`, `approval-requested`, `output-available`) conform to valid state transitions [packages/ai/src/ui/validate-ui-messages.ts:152-181]().

Sources: [packages/ai/src/ui/validate-ui-messages.ts:64-181]()

## UI Integration and Framework Architecture

UI framework integrations (`@ai-sdk/react`, `@ai-sdk/vue`) leverage the `AbstractChat` class to orchestrate state synchronization and request dispatching.

Title: "UIStateSynchronization"
```mermaid
sequenceDiagram
    participant UI as "UIComponent"
    participant Hook as "useChat packages/react/src/use-chat.ts"
    participant Core as "AbstractChat packages/ai/src/ui/chat.ts"
    participant Proc as "processUIMessageStream packages/ai/src/ui/process-ui-message-stream.ts"

    UI->>Hook: sendMessage(input)
    Hook->>Core: sendMessage()
    Core->>Proc: PipeResponseStream
    loop EveryChunk
        Proc->>Core: UpdateStateMessagesViaRunUpdateMessageJob
        Core-->>Hook: TriggerSubscriptionViaUseSyncExternalStore
        Hook-->>UI: ReRenderWithNewMessages
    end
```

**Framework Specifics**:
- **React**: Uses `useSyncExternalStore` to subscribe to `messages` and `status` changes from the underlying `Chat` instance.
- **Vue**: Uses `shallowRef` and custom reactive state handlers within a `VueChatState` wrapper to maintain fine-grained reactivity while avoiding unnecessary deep-watch overhead [packages/vue/src/use-chat.ts:61-172]().

Sources: [packages/ai/src/ui/chat.ts:152-163](), [packages/ai/src/ui/process-ui-message-stream.ts:117-147](), [packages/vue/src/use-chat.ts:61-172]()

---

# Page: Observability and Telemetry

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/60-telemetry.mdx](content/docs/03-ai-sdk-core/60-telemetry.mdx)
- [packages/ai/src/telemetry/create-telemetry-dispatcher.test.ts](packages/ai/src/telemetry/create-telemetry-dispatcher.test.ts)
- [packages/ai/src/telemetry/create-telemetry-dispatcher.ts](packages/ai/src/telemetry/create-telemetry-dispatcher.ts)
- [packages/ai/src/telemetry/index.ts](packages/ai/src/telemetry/index.ts)
- [packages/ai/src/telemetry/telemetry.ts](packages/ai/src/telemetry/telemetry.ts)
- [packages/ai/src/telemetry/tracing-channel.test.ts](packages/ai/src/telemetry/tracing-channel.test.ts)
- [packages/ai/src/telemetry/tracing-channel.ts](packages/ai/src/telemetry/tracing-channel.ts)
- [packages/devtools/CHANGELOG.md](packages/devtools/CHANGELOG.md)
- [packages/devtools/package.json](packages/devtools/package.json)
- [packages/otel/package.json](packages/otel/package.json)
- [packages/otel/src/durable-span-ids.ts](packages/otel/src/durable-span-ids.ts)
- [packages/otel/src/gen-ai-format-messages.test.ts](packages/otel/src/gen-ai-format-messages.test.ts)
- [packages/otel/src/gen-ai-format-messages.ts](packages/otel/src/gen-ai-format-messages.ts)
- [packages/otel/src/index.ts](packages/otel/src/index.ts)
- [packages/otel/src/legacy-open-telemetry.test.ts](packages/otel/src/legacy-open-telemetry.test.ts)
- [packages/otel/src/legacy-open-telemetry.ts](packages/otel/src/legacy-open-telemetry.ts)
- [packages/otel/src/open-telemetry.test.ts](packages/otel/src/open-telemetry.test.ts)
- [packages/otel/src/open-telemetry.ts](packages/otel/src/open-telemetry.ts)
- [packages/otel/src/supplemental-attributes.ts](packages/otel/src/supplemental-attributes.ts)

</details>



This page details the observability and telemetry capabilities built into AI SDK Core. The SDK utilizes [OpenTelemetry](https://opentelemetry.io/) as its primary mechanism for collecting telemetry data, providing standardized instrumentation for LLM text/object generation, tool executions, and embedding operations [content/docs/03-ai-sdk-core/60-telemetry.mdx:8-10]().

---

## Architecture and Data Flow

The telemetry system intercepts execution at critical points in the core SDK lifecycle. When an operation such as `generateText` or `streamText` is invoked, it instantiates a `TelemetryDispatcher` via `createTelemetryDispatcher` [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:119-124](). This dispatcher fans out lifecycle events to the resolved set of registered `Telemetry` integrations [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:131-136]().

**Diagram: Telemetry Dispatcher and Event Fan-Out**

```mermaid
graph TD
    subgraph "Core Execution [ai]"
        A["generateText() / streamText()"] -->|Calls| B["createTelemetryDispatcher()"]
        B -->|Reads Global Registry| C["getGlobalTelemetryIntegrations()"]
        B -->|Resolves Callbacks| D["mergeTelemetryCallback()"]
    end

    subgraph "Telemetry Implementations [@ai-sdk/otel]"
        D -->|Fans out Event| E["OpenTelemetry.onStart()"]
        D -->|Fans out Event| F["OpenTelemetry.onLanguageModelCallStart()"]
        D -->|Fans out Event| G["OpenTelemetry.onToolExecutionStart()"]
    end

    subgraph "Context Propagation"
        H["OpenTelemetry.executeLanguageModelCall()"] -->|context.with| I["Model Provider doGenerate()"]
        J["OpenTelemetry.executeTool()"] -->|context.with| K["Tool execute()"]
    end
```
Sources: [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:119-144](), [packages/otel/src/open-telemetry.ts:164-200]()

---

## Enabling Telemetry and Configuration

Telemetry is enabled by default once an integration is registered [content/docs/03-ai-sdk-core/60-telemetry.mdx:55-56]().

### 1. Global Registration
Integrations are registered globally at application startup using `registerTelemetry()`. For Next.js applications, this registration is typically placed inside an `instrumentation.ts` file [content/docs/03-ai-sdk-core/60-telemetry.mdx:32-48]():

```ts
import { registerTelemetry } from 'ai';
import { OpenTelemetry } from '@ai-sdk/otel';

registerTelemetry(new OpenTelemetry());
```

### 2. Per-Call Configuration and Metadata
You can customize or opt out of telemetry on a per-call basis using the `telemetry` configuration object [content/docs/03-ai-sdk-core/60-telemetry.mdx:57-84]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `isEnabled` | `boolean` | Set to `false` to disable telemetry entirely for a specific call [content/docs/03-ai-sdk-core/60-telemetry.mdx:105-108](). |
| `functionId` | `string` | A unique string identifier classifying the logical function or agent [content/docs/03-ai-sdk-core/60-telemetry.mdx:66-68](). |
| `recordInputs` | `boolean` | Whether to record prompt inputs. Defaults to `true` [content/docs/03-ai-sdk-core/60-telemetry.mdx:72-76](). |
| `recordOutputs` | `boolean` | Whether to record response outputs. Defaults to `true` [content/docs/03-ai-sdk-core/60-telemetry.mdx:72-76](). |

### Runtime and Tool Context Filtering
To prevent sensitive information (such as user identifiers, tenant IDs, or API keys) from leaking into telemetry backends, use `telemetry.includeRuntimeContext` and `telemetry.includeToolsContext` [content/docs/03-ai-sdk-core/60-telemetry.mdx:140-166]():

- **`runtimeContext`**: Arbitrary key-value pairs representing application-level execution context [content/docs/03-ai-sdk-core/60-telemetry.mdx:120-124]().
- **`telemetry.includeRuntimeContext`**: A boolean map specifying which top-level properties of `runtimeContext` are forwarded to telemetry backends [content/docs/03-ai-sdk-core/60-telemetry.mdx:142-160]().
- **`telemetry.includeToolsContext`**: A nested map controlling which tool-specific context variables are included in telemetry spans [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:81-87]().

Sources: [content/docs/03-ai-sdk-core/60-telemetry.mdx:25-170](), [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:75-101]()

---

## Telemetry Interface and Lifecycle Callbacks

The `Telemetry` interface defines the event-driven contract for all observability integrations [packages/ai/src/telemetry/telemetry.ts:191-230]().

### Lifecycle Callbacks
- **`onStart`**: Triggered when a generation, object creation, embedding, or rerank operation begins [packages/ai/src/telemetry/telemetry.ts:122-128]().
- **`onStepStart` / `onStepEnd`**: Track individual iterations within multi-step generation loops [packages/ai/src/telemetry/telemetry.ts:159-164]().
- **`onLanguageModelCallStart` / `onLanguageModelCallEnd`**: Fired directly around provider `doGenerate` or `doStream` execution [packages/ai/src/telemetry/telemetry.ts:160-161]().
- **`onToolExecutionStart` / `onToolExecutionEnd`**: Track tool dispatch, input arguments, and execution results [packages/ai/src/telemetry/telemetry.ts:162-163]().

### Execution Wrappers
Integrations can implement wrapper methods to bind asynchronous execution within active OpenTelemetry span contexts:
- **`executeTool`**: Wraps tool execution functions using `context.with()` [packages/otel/src/legacy-open-telemetry.ts:184-200]().
- **`executeLanguageModelCall`**: Wraps provider model requests inside the inference span context [packages/otel/src/legacy-open-telemetry.ts:206-220]().

Sources: [packages/ai/src/telemetry/telemetry.ts:138-185](), [packages/otel/src/legacy-open-telemetry.ts:184-220]()

---

## OpenTelemetry Integration and Span Hierarchy

The `@ai-sdk/otel` package implements the `OpenTelemetry` class, which maps core lifecycle events into a hierarchical OpenTelemetry trace tree [packages/otel/src/open-telemetry.ts:164-179]().

**Diagram: OpenTelemetry Span Hierarchy and Code Entities**

```mermaid
graph TD
    subgraph "Root Operation Span"
        ROOT["OpenTelemetry.onStart() -> Span: ai.generateText"]
    end

    subgraph "Step Level Spans"
        STEP["OpenTelemetry.onStepStart() -> Span: ai.generateText.step"]
        LMCALL["OpenTelemetry.executeLanguageModelCall() -> Span: ai.languageModel.call"]
        TOOL["OpenTelemetry.executeTool() -> Span: ai.toolExecution"]
    end

    ROOT -->|Child Context| STEP
    STEP -->|Child Context| LMCALL
    STEP -->|Child Context| TOOL
```
Sources: [packages/otel/src/open-telemetry.ts:164-200](), [packages/otel/src/open-telemetry.test.ts:60-101]()

### Semantic Conventions and Performance Metrics
Spans are enriched with GenAI semantic conventions, including provider identity, token consumption counts, and performance durations (`gen_ai.client.operation.duration`, `gen_ai.client.operation.time_to_first_chunk`) [packages/otel/src/open-telemetry.ts:150-161]().

**Diagram: OpenTelemetry Class Structure**

```mermaid
classDiagram
    direction LR
    class OpenTelemetry {
        -tracer: Tracer
        -callStates: Map~string, CallState~
        +constructor(options: OpenTelemetryOptions)
        +onStart(event) void
        +executeTool(options) Promise
        +executeLanguageModelCall(options) Promise
    }

    class Tracer {
        <<interface>>
        +startSpan(name, options, context) Span
        +startActiveSpan(name, options, context, fn)
    }

    class Span {
        <<interface>>
        +setAttribute(key, value) Span
        +setStatus(status) Span
        +recordException(error) void
        +end() void
    }

    OpenTelemetry "1" *-- "1" Tracer : uses
    Tracer "1" *-- "0..N" Span : creates
```
Sources: [packages/otel/src/open-telemetry.ts:164-179](), [packages/otel/src/open-telemetry.test.ts:103-118]()

---

## Local Debugging with @ai-sdk/devtools

The `@ai-sdk/devtools` package provides a lightweight, local-first debugging environment for monitoring AI SDK applications [packages/devtools/package.json:2-16]().

### Architecture
- **`DevToolsTelemetry`**: Captures generation events and model metrics through the core telemetry dispatcher [packages/devtools/CHANGELOG.md:1-5]().
- **Viewer Server**: A local server built with Hono and `@hono/node-server` that persists run states and serves a React-based inspection UI [packages/devtools/package.json:27-34](), [packages/devtools/package.json:41-46]().

### CLI Usage
To launch the interactive local viewer dashboard and inspect real-time generations, run the CLI binary:
```bash
npx @ai-sdk/devtools@latest
```
The CLI entry point is defined in the package binary distribution settings [packages/devtools/package.json:14-16]().

Sources: [packages/devtools/package.json:1-98](), [packages/devtools/CHANGELOG.md:1-10]()

---

# Page: Middleware System

# Middleware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/01-next/122-caching-middleware.mdx](content/cookbook/01-next/122-caching-middleware.mdx)
- [content/docs/03-ai-sdk-core/20-prompt-engineering.mdx](content/docs/03-ai-sdk-core/20-prompt-engineering.mdx)
- [content/docs/03-ai-sdk-core/40-middleware.mdx](content/docs/03-ai-sdk-core/40-middleware.mdx)
- [content/docs/03-ai-sdk-core/45-provider-management.mdx](content/docs/03-ai-sdk-core/45-provider-management.mdx)
- [content/docs/03-ai-sdk-core/55-testing.mdx](content/docs/03-ai-sdk-core/55-testing.mdx)
- [content/docs/06-advanced/04-caching.mdx](content/docs/06-advanced/04-caching.mdx)
- [content/docs/07-reference/01-ai-sdk-core/29-filter-active-tools.mdx](content/docs/07-reference/01-ai-sdk-core/29-filter-active-tools.mdx)
- [content/docs/07-reference/01-ai-sdk-core/40-provider-registry.mdx](content/docs/07-reference/01-ai-sdk-core/40-provider-registry.mdx)
- [content/docs/07-reference/01-ai-sdk-core/42-custom-provider.mdx](content/docs/07-reference/01-ai-sdk-core/42-custom-provider.mdx)
- [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx](content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx)
- [content/docs/07-reference/01-ai-sdk-core/65-language-model-v2-middleware.mdx](content/docs/07-reference/01-ai-sdk-core/65-language-model-v2-middleware.mdx)
- [content/docs/07-reference/01-ai-sdk-core/68-default-instructions-middleware.mdx](content/docs/07-reference/01-ai-sdk-core/68-default-instructions-middleware.mdx)
- [content/docs/07-reference/01-ai-sdk-core/68-default-settings-middleware.mdx](content/docs/07-reference/01-ai-sdk-core/68-default-settings-middleware.mdx)
- [content/docs/07-reference/01-ai-sdk-core/index.mdx](content/docs/07-reference/01-ai-sdk-core/index.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-invalid-tool-input-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-invalid-tool-input-error.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-tool-call-repair-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-tool-call-repair-error.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/index.mdx](content/docs/07-reference/05-ai-sdk-errors/index.mdx)
- [examples/ai-functions/src/middleware/default-instructions.ts](examples/ai-functions/src/middleware/default-instructions.ts)
- [packages/ai/src/error/index.ts](packages/ai/src/error/index.ts)
- [packages/ai/src/middleware/__snapshots__/simulate-streaming-middleware.test.ts.snap](packages/ai/src/middleware/__snapshots__/simulate-streaming-middleware.test.ts.snap)
- [packages/ai/src/middleware/default-instructions-middleware.test.ts](packages/ai/src/middleware/default-instructions-middleware.test.ts)
- [packages/ai/src/middleware/default-instructions-middleware.ts](packages/ai/src/middleware/default-instructions-middleware.ts)
- [packages/ai/src/middleware/default-settings-middleware.ts](packages/ai/src/middleware/default-settings-middleware.ts)
- [packages/ai/src/middleware/index.ts](packages/ai/src/middleware/index.ts)
- [packages/ai/src/middleware/simulate-streaming-middleware.test.ts](packages/ai/src/middleware/simulate-streaming-middleware.test.ts)
- [packages/ai/src/middleware/simulate-streaming-middleware.ts](packages/ai/src/middleware/simulate-streaming-middleware.ts)
- [packages/ai/src/middleware/wrap-language-model.test.ts](packages/ai/src/middleware/wrap-language-model.test.ts)
- [packages/ai/src/middleware/wrap-language-model.ts](packages/ai/src/middleware/wrap-language-model.ts)
- [packages/ai/src/middleware/wrap-provider.test.ts](packages/ai/src/middleware/wrap-provider.test.ts)
- [packages/ai/src/middleware/wrap-provider.ts](packages/ai/src/middleware/wrap-provider.ts)
- [packages/ai/src/registry/custom-provider.test-d.ts](packages/ai/src/registry/custom-provider.test-d.ts)
- [packages/ai/src/registry/custom-provider.test.ts](packages/ai/src/registry/custom-provider.test.ts)
- [packages/ai/src/registry/custom-provider.ts](packages/ai/src/registry/custom-provider.ts)
- [packages/ai/src/registry/no-such-provider-error.ts](packages/ai/src/registry/no-such-provider-error.ts)
- [packages/ai/src/registry/provider-registry.test-d.ts](packages/ai/src/registry/provider-registry.test-d.ts)
- [packages/ai/src/registry/provider-registry.test.ts](packages/ai/src/registry/provider-registry.test.ts)
- [packages/ai/src/registry/provider-registry.ts](packages/ai/src/registry/provider-registry.ts)
- [packages/ai/src/types/index.ts](packages/ai/src/types/index.ts)
- [packages/ai/src/types/language-model-middleware.ts](packages/ai/src/types/language-model-middleware.ts)
- [packages/ai/src/util/extract-literal-union.ts](packages/ai/src/util/extract-literal-union.ts)
- [packages/ai/test/index.ts](packages/ai/test/index.ts)
- [packages/provider/src/index.ts](packages/provider/src/index.ts)

</details>



The AI SDK Middleware system provides a mechanism to intercept and modify AI model calls at runtime. This enables cross-cutting concerns such as guardrails, RAG, caching, and logging in a language-model-agnostic way. Middleware can be developed and distributed independently from the providers they are applied to [content/docs/03-ai-sdk-core/40-middleware.mdx:8-13]().

## Middleware Architecture

The middleware system operates as an interception layer between high-level AI SDK Core functions (like `generateText` or `streamText`) and the underlying provider implementation.

### System Overview

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt / Messages"]
        Response["Generated Text / Tools"]
    end

    subgraph "CodeEntitySpace"
        SDK["generateText / streamText"]
        Wrap["wrapLanguageModel()"]
        MW["LanguageModelV4Middleware"]
        Provider["LanguageModelV4"]
    end
    
    Prompt --> SDK
    SDK --> Wrap
    Wrap --> MW
    MW -- "intercepts doGenerate / doStream" --> Provider
    Provider -- "returns Result / Stream" --> MW
    MW --> SDK
    SDK --> Response
```

**Diagram: Bridging Intent to Implementation via Middleware**

Middleware wraps the model in layers. When multiple middlewares are provided, they are applied in the order they are listed: `firstMiddleware(secondMiddleware(baseModel))` [content/docs/03-ai-sdk-core/40-middleware.mdx:41-51]().

Sources: [content/docs/03-ai-sdk-core/40-middleware.mdx:15-51](), [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:36-41]()

---

## Core Middleware Wrappers and Interfaces

### wrapLanguageModel

The `wrapLanguageModel` function takes a language model and one or more middleware objects, returning a new `LanguageModelV4` instance [content/docs/03-ai-sdk-core/40-middleware.mdx:17-20](), [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:31-59]().

| Parameter | Type | Description |
|---|---|---|
| `model` | `LanguageModelV4` | The original `LanguageModelV4` instance to be wrapped [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:31-35](). |
| `middleware` | `LanguageModelV4Middleware \| LanguageModelV4Middleware[]` | The middleware logic to apply. When multiple are provided, the first transforms input first and the last wraps the base model directly [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:36-41](). |
| `modelId` | `string` | Optional custom model ID to override the original model's ID [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:43-47](). |
| `providerId` | `string` | Optional custom provider ID to override the original model's provider [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:48-53](). |

#### LanguageModelV4Middleware Interface

The `LanguageModelV4Middleware` interface allows interception of the two primary model execution paths:

*   **`wrapGenerate`**: Intercepts `doGenerate` calls for non-streaming generations [content/docs/06-advanced/04-caching.mdx:32-33]().
*   **`wrapStream`**: Intercepts `doStream` calls for streaming generations [content/docs/06-advanced/04-caching.mdx:58]().
*   **`transformParams`**: Optional method to manipulate input parameters prior to generation or streaming [content/docs/06-advanced/04-caching.mdx:121]().

### wrapImageModel & wrapEmbeddingModel

Similar to language models, other model types can be enhanced using specialized wrappers:
*   **`wrapImageModel`**: Wraps an image model (`ImageModelV4`) with middleware to intercept generation calls [packages/ai/test/index.ts:11-12]().
*   **`wrapEmbeddingModel`**: Wraps an embedding model (`EmbeddingModelV4`) to intercept `doEmbed` calls [packages/ai/test/index.ts:10]().

### Provider Registry and Custom Provider Integration

Provider registries created via `createProviderRegistry` support registering multiple providers mapped under unified string identifiers (`providerId:modelId`) [content/docs/03-ai-sdk-core/45-provider-management.mdx:177-186](). Similarly, custom providers constructed via `customProvider` allow binding specific pre-wrapped models, overrides, and fallback handlers [content/docs/03-ai-sdk-core/45-provider-management.mdx:20-69](), [content/docs/07-reference/01-ai-sdk-core/42-custom-provider.mdx:6-14]().

Sources: [content/docs/03-ai-sdk-core/40-middleware.mdx:17-51](), [content/docs/03-ai-sdk-core/45-provider-management.mdx:20-186](), [content/docs/07-reference/01-ai-sdk-core/42-custom-provider.mdx:6-14](), [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx:31-59](), [packages/ai/test/index.ts:1-25]()

---

## Built-in Middleware Functions

The AI SDK includes several pre-built middlewares for common transformation tasks [content/docs/03-ai-sdk-core/40-middleware.mdx:53-62]().

### extractReasoningMiddleware

This middleware extracts reasoning sections (wrapped in XML-like tags such as `<think>`) from the generated text and exposes them via the `reasoning` property on the result object [content/docs/03-ai-sdk-core/40-middleware.mdx:57,63-69]().

*   **Options**:
    *   `tagName`: The name of the XML tag to extract (e.g., `'think'`) [content/docs/03-ai-sdk-core/40-middleware.mdx:76]().
    *   `startWithReasoning`: Set to `true` when the response starts with reasoning but omits the opening tag [content/docs/03-ai-sdk-core/40-middleware.mdx:82-84]().

### extractJsonMiddleware

Strips markdown code fences (e.g., ` ```json ... ``` `) from model responses, ensuring compatibility with `Output.object()` [content/docs/03-ai-sdk-core/40-middleware.mdx:58,87-92](). Accepts a custom `transform` function for specialized string cleaning [content/docs/03-ai-sdk-core/40-middleware.mdx:119-128]().

### simulateStreamingMiddleware

Simulates streaming behavior with responses from non-streaming language models, providing a unified streaming interface [content/docs/03-ai-sdk-core/40-middleware.mdx:59,131-133]().

### defaultSettingsMiddleware

Applies default model parameters such as `temperature`, `maxOutputTokens`, and provider-specific configurations [content/docs/03-ai-sdk-core/40-middleware.mdx:61,144-161]().

### defaultInstructionsMiddleware

Applies default system instructions if a call does not already contain a system message in its normalized prompt [content/docs/03-ai-sdk-core/40-middleware.mdx:60,163-168]().

### addToolInputExamplesMiddleware

Serializes tool input examples into tool descriptions for providers that do not natively support the `inputExamples` property [content/docs/03-ai-sdk-core/40-middleware.mdx:62,192-195]().

Sources: [content/docs/03-ai-sdk-core/40-middleware.mdx:53-211](), [content/docs/07-reference/01-ai-sdk-core/66-extract-reasoning-middleware.mdx:1-10]()

---

## Use Case: Caching Middleware

One of the most powerful applications of the middleware system is implementing response caching. By intercepting `wrapGenerate` and `wrapStream`, developers can check a storage layer (like Redis or KV storage) before proceeding with a model call [content/docs/06-advanced/04-caching.mdx:12-16]().

```mermaid
sequenceDiagram
    participant App as generateText / streamText
    participant MW as cacheMiddleware
    participant DB as Redis / KV
    participant Provider as LanguageModelV4

    App->>MW: wrapGenerate / wrapStream
    MW->>DB: get(cacheKey)
    alt Cache Hit
        DB-->>MW: cached result
        MW-->>App: return cached result
    else Cache Miss
        MW->>Provider: doGenerate / doStream
        Provider-->>MW: result / stream
        MW->>DB: set(cacheKey, result)
        MW-->>App: return result / stream
    end
```

**Diagram: Caching Implementation Flow**

In the case of `wrapStream`, the middleware caches an array of `LanguageModelV4StreamPart` and uses `simulateReadableStream` to replay them for subsequent identical requests [content/docs/06-advanced/04-caching.mdx:58-79](), [content/cookbook/01-next/122-caching-middleware.mdx:67-155]().

Sources: [content/docs/06-advanced/04-caching.mdx:18-106](), [content/cookbook/01-next/122-caching-middleware.mdx:67-155]()

---

## Testing Utilities and Mock Integration

Testing applications that use middleware and language models is facilitated by mock providers and test helpers available in `ai/test` [content/docs/03-ai-sdk-core/55-testing.mdx:11-13]().

### Mock Models and Stream Simulators

*   **`MockLanguageModelV4`**: A mock language model implementing the language model v4 specification for unit testing `generateText` and `streamText` [content/docs/03-ai-sdk-core/55-testing.mdx:15,35-99]().
*   **`MockEmbeddingModelV4`**: A mock embedding model implementing the embedding model v4 specification [content/docs/03-ai-sdk-core/55-testing.mdx:14]().
*   **`simulateReadableStream`**: Simulates readable streams with custom chunk delays and payload arrays for verifying stream middleware and UI message consumption [content/docs/03-ai-sdk-core/55-testing.mdx:19,63-95,182-207]().

```mermaid
flowchart TB
    subgraph "TestingValidationSpace"
        UnitTest["Unit Test Suite (Vitest)"]
        Assert["Assertions & Verification"]
    end

    subgraph "CodeEntitySpace"
        MockModel["MockLanguageModelV4"]
        SimStream["simulateReadableStream()"]
        TestWrap["wrapLanguageModel() with Middleware"]
    end
    
    UnitTest --> MockModel
    MockModel --> TestWrap
    TestWrap --> SimStream
    SimStream --> Assert
```

**Diagram: Bridging Testing Intent to Mock Execution Entities**

Sources: [content/docs/03-ai-sdk-core/55-testing.mdx:1-210](), [packages/ai/test/index.ts:1-31]()

---

# Page: Image, Video, Speech, and Transcription

# Image, Video, Speech, and Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/35-image-generation.mdx](content/docs/03-ai-sdk-core/35-image-generation.mdx)
- [content/docs/03-ai-sdk-core/36-transcription.mdx](content/docs/03-ai-sdk-core/36-transcription.mdx)
- [content/docs/03-ai-sdk-core/37-speech.mdx](content/docs/03-ai-sdk-core/37-speech.mdx)
- [content/docs/03-ai-sdk-core/38-video-generation.mdx](content/docs/03-ai-sdk-core/38-video-generation.mdx)
- [content/docs/07-reference/01-ai-sdk-core/10-generate-image.mdx](content/docs/07-reference/01-ai-sdk-core/10-generate-image.mdx)
- [content/docs/07-reference/01-ai-sdk-core/11-stream-transcribe.mdx](content/docs/07-reference/01-ai-sdk-core/11-stream-transcribe.mdx)
- [content/docs/07-reference/01-ai-sdk-core/11-transcribe.mdx](content/docs/07-reference/01-ai-sdk-core/11-transcribe.mdx)
- [content/docs/07-reference/01-ai-sdk-core/12-generate-speech.mdx](content/docs/07-reference/01-ai-sdk-core/12-generate-speech.mdx)
- [content/docs/07-reference/01-ai-sdk-core/13-generate-video.mdx](content/docs/07-reference/01-ai-sdk-core/13-generate-video.mdx)
- [examples/ai-functions/src/e2e/google-vertex.test.ts](examples/ai-functions/src/e2e/google-vertex.test.ts)
- [examples/ai-functions/src/e2e/google.test.ts](examples/ai-functions/src/e2e/google.test.ts)
- [examples/ai-functions/src/generate-speech/google/gemini-3-8.ts](examples/ai-functions/src/generate-speech/google/gemini-3-8.ts)
- [examples/ai-functions/src/generate-speech/google/output-format.ts](examples/ai-functions/src/generate-speech/google/output-format.ts)
- [examples/ai-functions/src/generate-speech/google/structured-dialogue.ts](examples/ai-functions/src/generate-speech/google/structured-dialogue.ts)
- [examples/ai-functions/src/generate-speech/mistral/basic.ts](examples/ai-functions/src/generate-speech/mistral/basic.ts)
- [examples/ai-functions/src/generate-video/gateway/bfl-flux-3-video.ts](examples/ai-functions/src/generate-video/gateway/bfl-flux-3-video.ts)
- [examples/ai-functions/src/generate-video/xai/basic.ts](examples/ai-functions/src/generate-video/xai/basic.ts)
- [examples/ai-functions/src/generate-video/xai/edit-concurrent.ts](examples/ai-functions/src/generate-video/xai/edit-concurrent.ts)
- [examples/ai-functions/src/generate-video/xai/edit.ts](examples/ai-functions/src/generate-video/xai/edit.ts)
- [examples/ai-functions/src/generate-video/xai/extend-warnings.ts](examples/ai-functions/src/generate-video/xai/extend-warnings.ts)
- [examples/ai-functions/src/generate-video/xai/extend.ts](examples/ai-functions/src/generate-video/xai/extend.ts)
- [examples/ai-functions/src/generate-video/xai/first-last-frame-audio.ts](examples/ai-functions/src/generate-video/xai/first-last-frame-audio.ts)
- [examples/ai-functions/src/generate-video/xai/i2v-base64.ts](examples/ai-functions/src/generate-video/xai/i2v-base64.ts)
- [examples/ai-functions/src/generate-video/xai/i2v-url.ts](examples/ai-functions/src/generate-video/xai/i2v-url.ts)
- [examples/ai-functions/src/generate-video/xai/keyframes.ts](examples/ai-functions/src/generate-video/xai/keyframes.ts)
- [examples/ai-functions/src/generate-video/xai/legacy-edit-warnings.ts](examples/ai-functions/src/generate-video/xai/legacy-edit-warnings.ts)
- [examples/ai-functions/src/generate-video/xai/storage-options.ts](examples/ai-functions/src/generate-video/xai/storage-options.ts)
- [examples/ai-functions/src/generate-video/xai/t2v-1080p.ts](examples/ai-functions/src/generate-video/xai/t2v-1080p.ts)
- [examples/ai-functions/src/stream-transcribe/gateway/basic.ts](examples/ai-functions/src/stream-transcribe/gateway/basic.ts)
- [examples/ai-functions/src/transcribe/mistral/basic.ts](examples/ai-functions/src/transcribe/mistral/basic.ts)
- [packages/ai/src/generate-image/generate-image-result.ts](packages/ai/src/generate-image/generate-image-result.ts)
- [packages/ai/src/generate-image/generate-image.test.ts](packages/ai/src/generate-image/generate-image.test.ts)
- [packages/ai/src/generate-image/generate-image.ts](packages/ai/src/generate-image/generate-image.ts)
- [packages/ai/src/generate-image/index.ts](packages/ai/src/generate-image/index.ts)
- [packages/ai/src/generate-speech/generate-speech.test.ts](packages/ai/src/generate-speech/generate-speech.test.ts)
- [packages/ai/src/generate-speech/generate-speech.ts](packages/ai/src/generate-speech/generate-speech.ts)
- [packages/ai/src/generate-video/generate-video.test.ts](packages/ai/src/generate-video/generate-video.test.ts)
- [packages/ai/src/generate-video/generate-video.ts](packages/ai/src/generate-video/generate-video.ts)
- [packages/ai/src/transcribe/stream-transcribe-result.ts](packages/ai/src/transcribe/stream-transcribe-result.ts)
- [packages/ai/src/transcribe/stream-transcribe.test.ts](packages/ai/src/transcribe/stream-transcribe.test.ts)
- [packages/ai/src/transcribe/stream-transcribe.ts](packages/ai/src/transcribe/stream-transcribe.ts)
- [packages/ai/src/transcribe/transcribe.test.ts](packages/ai/src/transcribe/transcribe.test.ts)
- [packages/ai/src/transcribe/transcribe.ts](packages/ai/src/transcribe/transcribe.ts)
- [packages/ai/src/types/usage.ts](packages/ai/src/types/usage.ts)
- [packages/ai/src/util/download/create-download.ts](packages/ai/src/util/download/create-download.ts)
- [packages/ai/src/util/prepare-retries.test.ts](packages/ai/src/util/prepare-retries.test.ts)
- [packages/ai/src/util/prepare-retries.ts](packages/ai/src/util/prepare-retries.ts)
- [packages/ai/src/util/retry-with-exponential-backoff.test.ts](packages/ai/src/util/retry-with-exponential-backoff.test.ts)
- [packages/ai/src/util/retry-with-exponential-backoff.ts](packages/ai/src/util/retry-with-exponential-backoff.ts)
- [packages/gateway/src/gateway-config.ts](packages/gateway/src/gateway-config.ts)
- [packages/google-vertex/src/google-vertex-embedding-model.test.ts](packages/google-vertex/src/google-vertex-embedding-model.test.ts)
- [packages/google-vertex/src/google-vertex-embedding-model.ts](packages/google-vertex/src/google-vertex-embedding-model.ts)
- [packages/google-vertex/src/google-vertex-image-model.test.ts](packages/google-vertex/src/google-vertex-image-model.test.ts)
- [packages/google-vertex/src/google-vertex-image-model.ts](packages/google-vertex/src/google-vertex-image-model.ts)
- [packages/google-vertex/src/google-vertex-image-settings.ts](packages/google-vertex/src/google-vertex-image-settings.ts)
- [packages/google-vertex/src/google-vertex-provider.test.ts](packages/google-vertex/src/google-vertex-provider.test.ts)
- [packages/google-vertex/src/google-vertex-provider.ts](packages/google-vertex/src/google-vertex-provider.ts)
- [packages/google-vertex/src/google-vertex-video-settings.ts](packages/google-vertex/src/google-vertex-video-settings.ts)
- [packages/google/src/google-image-model.test.ts](packages/google/src/google-image-model.test.ts)
- [packages/google/src/google-image-model.ts](packages/google/src/google-image-model.ts)
- [packages/google/src/google-image-settings.ts](packages/google/src/google-image-settings.ts)
- [packages/google/src/google-speech-api.ts](packages/google/src/google-speech-api.ts)
- [packages/google/src/google-speech-model.test.ts](packages/google/src/google-speech-model.test.ts)
- [packages/google/src/google-speech-model.ts](packages/google/src/google-speech-model.ts)
- [packages/hume/src/hume-speech-model.ts](packages/hume/src/hume-speech-model.ts)
- [packages/mistral/src/mistral-conversation-language-model.ts](packages/mistral/src/mistral-conversation-language-model.ts)
- [packages/mistral/src/mistral-embedding-model.ts](packages/mistral/src/mistral-embedding-model.ts)
- [packages/mistral/src/mistral-model-catalog.ts](packages/mistral/src/mistral-model-catalog.ts)
- [packages/mistral/src/mistral-speech-model-options.ts](packages/mistral/src/mistral-speech-model-options.ts)
- [packages/mistral/src/mistral-speech-model.test.ts](packages/mistral/src/mistral-speech-model.test.ts)
- [packages/mistral/src/mistral-speech-model.ts](packages/mistral/src/mistral-speech-model.ts)
- [packages/mistral/src/mistral-transcription-model-options.ts](packages/mistral/src/mistral-transcription-model-options.ts)
- [packages/mistral/src/mistral-transcription-model.test-d.ts](packages/mistral/src/mistral-transcription-model.test-d.ts)
- [packages/mistral/src/mistral-transcription-model.test.ts](packages/mistral/src/mistral-transcription-model.test.ts)
- [packages/mistral/src/mistral-transcription-model.ts](packages/mistral/src/mistral-transcription-model.ts)
- [packages/provider-utils/src/detect-media-type.test.ts](packages/provider-utils/src/detect-media-type.test.ts)
- [packages/provider-utils/src/detect-media-type.ts](packages/provider-utils/src/detect-media-type.ts)
- [packages/provider-utils/src/transcription-stream-envelope.test.ts](packages/provider-utils/src/transcription-stream-envelope.test.ts)
- [packages/provider-utils/src/transcription-stream-envelope.ts](packages/provider-utils/src/transcription-stream-envelope.ts)
- [packages/provider-utils/src/websocket.test.ts](packages/provider-utils/src/websocket.test.ts)
- [packages/provider-utils/src/websocket.ts](packages/provider-utils/src/websocket.ts)
- [packages/provider/src/speech-model/v2/speech-model-v2-call-options.ts](packages/provider/src/speech-model/v2/speech-model-v2-call-options.ts)
- [packages/provider/src/video-model/v3/video-model-v3-call-options.ts](packages/provider/src/video-model/v3/video-model-v3-call-options.ts)
- [packages/provider/src/video-model/v4/video-model-v4-call-options.ts](packages/provider/src/video-model/v4/video-model-v4-call-options.ts)
- [packages/xai/src/xai-video-model-options.ts](packages/xai/src/xai-video-model-options.ts)
- [packages/xai/src/xai-video-model.test.ts](packages/xai/src/xai-video-model.test.ts)
- [packages/xai/src/xai-video-model.ts](packages/xai/src/xai-video-model.ts)
- [packages/xai/src/xai-video-options.test-d.ts](packages/xai/src/xai-video-options.test-d.ts)
- [packages/xai/src/xai-video-settings.ts](packages/xai/src/xai-video-settings.ts)

</details>



This page documents the AI SDK's unified interfaces for multimodal generation and processing. Beyond text generation, the SDK provides standardized functions for image generation, video generation, speech synthesis, audio transcription, embeddings, and reranking. These functions adhere to the Provider-V4 specification, ensuring a consistent developer experience across multiple AI providers while supporting provider-specific capabilities.

Sources: [packages/ai/src/generate-image/generate-image.ts:116-120](), [content/docs/03-ai-sdk-core/36-transcription.mdx:8-9](), [content/docs/03-ai-sdk-core/35-image-generation.mdx:8-19]()

## Core Functions and Model Interfaces

The AI SDK defines primary top-level functions and corresponding model interfaces for each multimodal domain under the V4 provider specification.

| Function | Model Interface | Description |
| :--- | :--- | :--- |
| `generateImage` | `ImageModelV4` | Generates one or more images from text or image prompts. |
| `experimental_generateVideo` | `VideoModelV4` | Generates videos from text or image inputs. |
| `generateSpeech` | `SpeechModelV4` | Converts text into high-quality audio speech. |
| `transcribe` | `TranscriptionModelV4` | Converts audio data into text with optional segment timing. |
| `experimental_streamTranscribe` | `TranscriptionModelV4` | Experimental streaming audio transcription over WebSockets. |
| `embed` / `embedMany` | `EmbeddingModelV4` | Generates vector representations of textual or multimodal data. |
| `rerank` | `RerankingModelV4` | Re-orders documents based on relevance to a search query. |

Sources: [packages/ai/src/generate-image/generate-image.ts:116-120](), [content/docs/03-ai-sdk-core/36-transcription.mdx:8-9](), [content/docs/03-ai-sdk-core/35-image-generation.mdx:8-19]()

## Model Resolution Lifecycle

The SDK resolves model identifiers (either raw strings or model instances) into active V4 model objects using resolution helper utilities located in `packages/ai/src/model/resolve-model.ts`. String-based model IDs resolve through the configured global provider or the default AI Gateway.

Title: "Model Resolution Flow"
```mermaid
graph TD
    UserQuery["User Input Model Argument (String | ModelInstance)"] --> IsString{Is model a string?};
    IsString -- "Yes" --> ResolveModel["resolveImageModel() or resolveEmbeddingModel() (packages/ai/src/model/resolve-model.ts:33)"];
    IsString -- "No" --> CheckVersion{Check specificationVersion};
    ResolveModel --> ReturnModel["Return V4 Model Instance"];
    CheckVersion -- "v4, v3, v2" --> AdaptModel["Adapt to V4 Interface via asImageModelV4()"];
    CheckVersion -- "Unsupported" --> ThrowError["Throw UnsupportedModelVersionError"];
    AdaptModel --> ReturnModel;
```
Sources: [packages/ai/src/model/resolve-model.ts:31-151]()

## Image Generation (`generateImage`)

The `generateImage` function handles single and batched image generation tasks. It manages automatic request chunking when the requested number of images (`n`) exceeds the underlying model's `maxImagesPerCall` limit [content/docs/03-ai-sdk-core/35-image-generation.mdx:86-88]().

### Key Parameters and Implementation Details
- **Prompting:** Accepts text strings or complex prompt objects containing images and masks [content/docs/03-ai-sdk-core/35-image-generation.mdx:8-19]().
- **Batching & Parallelization:** Computes total call counts using `maxImagesPerCall` and invokes provider `doGenerate` methods concurrently [packages/ai/src/generate-image/generate-image.ts:185-200]().
- **Settings:** Manages dimensions via `size` (`{width}x{height}`) or `aspectRatio` (`{width}:{height}`) [content/docs/03-ai-sdk-core/35-image-generation.mdx:34-64]().
- **Output:** Returns a `GenerateImageResult` containing flattened arrays of images in `base64` and `uint8Array` formats [content/docs/03-ai-sdk-core/35-image-generation.mdx:21-26]().

Title: "Image Generation and Batching Pipeline"
```mermaid
graph TD
    UserCall["generateImage({ model, prompt, n }) (packages/ai/src/generate-image/generate-image.ts:85)"] --> Resolve["resolveImageModel() (packages/ai/src/model/resolve-model.ts:136)"];
    Resolve --> CalcBatch["Calculate callCount & maxImagesPerCall (packages/ai/src/generate-image/generate-image.ts:185)"];
    CalcBatch --> ParallelExec["Promise.all() across Batch Requests"];
    ParallelExec --> ModelDoGen["ImageModelV4.doGenerate() (packages/google-vertex/src/google-vertex-image-model.ts:57)"];
    ModelDoGen --> CollectResults["Aggregate Generated Files and Usage"];
    CollectResults --> ReturnResult["Return GenerateImageResult"];
```
Sources: [packages/ai/src/generate-image/generate-image.ts:85-215](), [content/docs/03-ai-sdk-core/35-image-generation.mdx:8-26](), [packages/google-vertex/src/google-vertex-image-model.ts:57-182]()

## Video Generation (`experimental_generateVideo`)

Video generation relies on the `VideoModelV4` interface, supporting advanced configurations such as image-to-video, first/last frame interpolation, and video extension. Providers like xAI (`XaiVideoModel`) and ByteDance (`ByteDanceVideoModel`) map these parameters to specific provider REST endpoints or WebSocket sessions [packages/xai/src/xai-video-model.ts:152-183]().

Sources: [packages/xai/src/xai-video-model.ts:185-206](), [packages/bytedance/src/bytedance-video-model.ts:176-214]()

## Speech Synthesis (`generateSpeech`)

The `generateSpeech` function converts text into spoken audio via speech models implementing `SpeechModelV4`. It processes text inputs and passes voice selections, audio encodings, and provider-specific configurations through `providerOptions`.

Sources: [packages/ai/src/generate-image/generate-image.ts:116-120]()

## Transcription and Streaming Transcription (`transcribe` and `experimental_streamTranscribe`)

Audio transcription handles raw audio buffers, files, base64 strings, or remote URLs. 

### Audio Input and Download Security
- **Input Types:** Supports `Uint8Array`, `ArrayBuffer`, `Buffer`, base64 `string`, or `URL` instances [content/docs/03-ai-sdk-core/36-transcription.mdx:22]().
- **Download Enforcement:** Remote URL fetching uses `createDownload` with a default **2 GiB** size limit and configurable byte bounds to prevent resource exhaustion [content/docs/03-ai-sdk-core/36-transcription.mdx:157-159]().
- **Streaming STT:** `experimental_streamTranscribe` enables real-time WebSocket transcription updates (`transcript-delta`, `transcript-partial`, `transcript-final`) [content/docs/03-ai-sdk-core/36-transcription.mdx:37-69]().

Sources: [content/docs/03-ai-sdk-core/36-transcription.mdx:22-169](), [packages/ai/src/model/resolve-model.ts:65-82]()

## Embeddings and Reranking

### Embeddings (`embed` and `embedMany`)
The `EmbeddingModelV4` interface powers vector generation. The `embedMany` function automatically shards input arrays when values exceed a model's `maxEmbeddingsPerCall` limit or UTF-8 byte thresholds [packages/ai/src/embed/embed-many.ts:32-35]().

- **Parallelization:** When `supportsParallelCalls` is enabled on the model, sharded chunks execute concurrently subject to `maxParallelCalls` [packages/ai/src/embed/embed-many.test.ts:88-100]().
- **Vertex AI Specifics:** `GoogleVertexEmbeddingModel` handles model-specific routing, differentiating between the standard `:predict` batch endpoint and `:embedContent` for newer Gemini embedding models [packages/google-vertex/src/google-vertex-embedding-model.ts:48-52]().

### Reranking (`rerank`)
The `rerank` function resolves models via `resolveRerankingModel` and executes document scoring against a given query string using the provider's `doRerank` contract [packages/ai/src/rerank/rerank.ts:35-50]().

Sources: [packages/ai/src/embed/embed-many.ts:32-155](), [packages/ai/src/embed/embed.ts:41-137](), [packages/google-vertex/src/google-vertex-embedding-model.ts:48-185]()

## Error Handling

Multimodal routines throw specialized SDK errors during failure states:
- `AI_NoImageGeneratedError`: Thrown when image generation fails to return valid image payloads [content/docs/03-ai-sdk-core/35-image-generation.mdx:223-224]().
- `DownloadError`: Thrown when remote audio or image downloads exceed defined size limits [content/docs/03-ai-sdk-core/36-transcription.mdx:190-206]().
- `TooManyEmbeddingValuesForCallError`: Thrown by embedding functions when input value counts exceed model limits [packages/google-vertex/src/google-vertex-embedding-model.test.ts:1]().

Sources: [content/docs/03-ai-sdk-core/35-image-generation.mdx:223-231](), [content/docs/03-ai-sdk-core/36-transcription.mdx:190-206](), [packages/google-vertex/src/google-vertex-embedding-model.test.ts:1-2]()

---

# Page: Code Mode Tool

# Code Mode Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/07-reference/01-ai-sdk-core/20-tool.mdx](content/docs/07-reference/01-ai-sdk-core/20-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx](content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx](content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx)
- [examples/ai-e2e-next/tool/sandbox-shell-tool.ts](examples/ai-e2e-next/tool/sandbox-shell-tool.ts)
- [examples/ai-functions/src/sandbox/local-sandbox.ts](examples/ai-functions/src/sandbox/local-sandbox.ts)
- [examples/ai-functions/src/tools/sandbox-shell-tool.ts](examples/ai-functions/src/tools/sandbox-shell-tool.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/prompt/create-tool-model-output.test.ts](packages/ai/src/prompt/create-tool-model-output.test.ts)
- [packages/ai/src/prompt/create-tool-model-output.ts](packages/ai/src/prompt/create-tool-model-output.ts)
- [packages/ai/src/prompt/prepare-tools.test.ts](packages/ai/src/prompt/prepare-tools.test.ts)
- [packages/ai/src/prompt/prepare-tools.ts](packages/ai/src/prompt/prepare-tools.ts)
- [packages/ai/src/test/mock-sandbox.ts](packages/ai/src/test/mock-sandbox.ts)
- [packages/anthropic/src/tool/bash_20241022.test.ts](packages/anthropic/src/tool/bash_20241022.test.ts)
- [packages/anthropic/src/tool/bash_20250124.test.ts](packages/anthropic/src/tool/bash_20250124.test.ts)
- [packages/harness/src/utils/bridge-ready.test.ts](packages/harness/src/utils/bridge-ready.test.ts)
- [packages/provider-utils/src/types/index.ts](packages/provider-utils/src/types/index.ts)
- [packages/provider-utils/src/types/sandbox.test-d.ts](packages/provider-utils/src/types/sandbox.test-d.ts)
- [packages/provider-utils/src/types/sandbox.ts](packages/provider-utils/src/types/sandbox.ts)
- [packages/provider-utils/src/types/tool-execute-function.test-d.ts](packages/provider-utils/src/types/tool-execute-function.test-d.ts)
- [packages/provider-utils/src/types/tool-execute-function.ts](packages/provider-utils/src/types/tool-execute-function.ts)
- [packages/provider-utils/src/types/tool.test-d.ts](packages/provider-utils/src/types/tool.test-d.ts)
- [packages/provider-utils/src/types/tool.ts](packages/provider-utils/src/types/tool.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.test.ts](packages/sandbox-vercel/src/vercel-sandbox-session.test.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.ts](packages/sandbox-vercel/src/vercel-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox.test-d.ts](packages/sandbox-vercel/src/vercel-sandbox.test-d.ts)

</details>



## Overview and Scope

The `@ai-sdk/code-mode` package provides an experimental tool execution pattern where a Large Language Model (LLM) writes JavaScript or TypeScript code to orchestrate AI SDK tools [content/docs/03-ai-sdk-core/18-code-mode.mdx:8-18](). Instead of invoking tools sequentially across multiple round-trips, the model compiles its intent into a sandboxed script that runs via QuickJS, executing concurrent calls, filtering raw data, and performing JavaScript control flow [content/docs/03-ai-sdk-core/18-code-mode.mdx:11-17]().

This page details the implementation of `experimental_codeModeTool`, QuickJS sandbox execution, `DIRECT_TOOL_CALL`, `experimental_toolCallers` resolution (`resolveToolCallerConfiguration` and `prepareToolsForToolCallers`), approval/interrupt handling, and production use cases [content/docs/03-ai-sdk-core/18-code-mode.mdx:33-106](), [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]().

<Note type="warning">
  Code mode requires Node.js 22 or newer and is not available in browser or edge runtimes [content/docs/03-ai-sdk-core/18-code-mode.mdx:20-23]().
</Note>

Sources: [content/docs/03-ai-sdk-core/18-code-mode.mdx:8-23](), [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]()

---

## Architecture and Tool Caller Resolution

When tools are routed through code mode, `generateText` and `streamText` utilize tool caller configurations to control which tools are exposed directly to the model versus which are delegated to local callers like `code_mode` [packages/ai/src/generate-text/tool-caller-configuration.ts:82-181]().

### Natural Language to Code Entity Mapping

Title: "Code Mode Natural Language and Entity Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["Compare inventory and demand for product sku_123"]
    end

    subgraph "CodeEntitySpace"
        GenerateText["generateText()"]
        ResolveCallers["resolveToolCallerConfiguration()"]
        PrepareTools["prepareToolsForToolCallers()"]
        CodeModeTool["experimental_codeModeTool"]
        Sandbox["QuickJS Sandbox"]
    end

    UserPrompt -->|Passed to| GenerateText
    GenerateText -->|Calls| ResolveCallers
    ResolveCallers -->|Maps tool dependencies| PrepareTools
    PrepareTools -->|Binds toolset to| CodeModeTool
    CodeModeTool -->|Executes in| Sandbox
```
Sources: [content/docs/03-ai-sdk-core/18-code-mode.mdx:84-94](), [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]()

### Tool Caller Configuration Pipeline

Title: "Tool Caller Resolution Lifecycle"
```mermaid
sequenceDiagram
    participant Call as "generateText()"
    participant Res as "resolveToolCallerConfiguration()"
    participant Prep as "prepareToolsForToolCallers()"
    participant CM as "experimental_codeModeTool"

    Call->>Res: "Evaluate experimental_toolCallers"
    Res-->>Call: "ResolvedToolCallers record"
    Call->>Prep: "Split executionTools and modelTools"
    Prep->>CM: "Bind local tools to global tools object"
    Prep-->>Call: "Model sees only code_mode (or DIRECT_TOOL_CALL)"
```
Sources: [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]()

Sources: [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]()

---

## Key Components and Functions

### `experimental_codeModeTool`
Defined in `@ai-sdk/code-mode`, `experimental_codeModeTool` creates the code-execution tool instance. It accepts options such as `executionPolicy` (timeouts, memory bounds) and `toolDiscovery` (`'conversation'` or direct definition updates) [content/docs/03-ai-sdk-core/18-code-mode.mdx:75-125]().

### `DIRECT_TOOL_CALL`
Exported from `@ai-sdk/code-mode` (and referenced in AI SDK core tool caller configuration), `DIRECT_TOOL_CALL` marks tools that should remain directly callable by the LLM alongside code mode routing [content/docs/03-ai-sdk-core/18-code-mode.mdx:99-106](), [packages/ai/src/generate-text/tool-caller-configuration.ts:11-11]().

```ts
import { DIRECT_TOOL_CALL, experimental_codeModeTool as codeModeTool } from '@ai-sdk/code-mode';

const tools = {
  code_mode: codeModeTool(),
  getInventory,
};

// In generateText:
// experimental_toolCallers: { getInventory: ['code_mode', DIRECT_TOOL_CALL] }
```
Sources: [content/docs/03-ai-sdk-core/18-code-mode.mdx:37-106](), [packages/ai/src/generate-text/tool-caller-configuration.ts:11-11]()

### `experimental_toolCallers`
This parameter maps domain tools to their permitted caller names (e.g., `code_mode`) [content/docs/03-ai-sdk-core/18-code-mode.mdx:87-90](). The SDK verifies these mappings via `resolveToolCallerConfiguration` and configures visibility through `prepareToolsForToolCallers` [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]().

Sources: [content/docs/03-ai-sdk-core/18-code-mode.mdx:87-90](), [packages/ai/src/generate-text/tool-caller-configuration.ts:28-181]()

---

## QuickJS Sandbox Execution & Script Writing

Model-generated scripts execute inside an isolated **QuickJS** environment [content/docs/03-ai-sdk-core/18-code-mode.mdx:8-10]().

### Supported Script Features
- **Type-stripped TypeScript / JavaScript**: Top-level `await` and `return` statements [content/docs/03-ai-sdk-core/18-code-mode.mdx:189-192]().
- **Global `tools` Namespace**: All bound tools are accessed via `tools.toolName(...)` or bracket notation for invalid identifiers [content/docs/03-ai-sdk-core/18-code-mode.mdx:168-174]().
- **Concurrency**: `Promise.all([tools.getInventory(...), tools.getDemand(...)])` [content/docs/03-ai-sdk-core/18-code-mode.mdx:157-160]().
- **Safe I/O**: Only JSON-serializable values cross the sandbox boundary [content/docs/03-ai-sdk-core/18-code-mode.mdx:202-205]().

Sources: [content/docs/03-ai-sdk-core/18-code-mode.mdx:8-10](), [content/docs/03-ai-sdk-core/18-code-mode.mdx:157-205]()

---

## Approval, Interrupts, and Continuation

Code mode scripts can invoke tools that trigger policy-based approvals or user confirmation interrupts. 
- When an execution hits a tool requiring approval, the QuickJS sandbox pauses state and emits an approval request (`ToolApprovalRequest`) [packages/provider-utils/src/types/index.ts:48-49]().
- Once authorized via `ToolApprovalResponse`, execution resumes from the exact continuation point without restarting the script [packages/provider-utils/src/types/index.ts:48-49]().

Sources: [packages/provider-utils/src/types/index.ts:48-49]()

---

## Use Cases

| Use Case | Description |
| :--- | :--- |
| **Concurrent Data Fetching** | Executing multiple asynchronous tool calls simultaneously using `Promise.all` [content/docs/03-ai-sdk-core/18-code-mode.mdx:194-194](). |
| **Data Reduction & Filtering** | Filtering large JSON arrays from tool responses inside the script before sending payloads back to the LLM [content/docs/03-ai-sdk-core/18-code-mode.mdx:13-15](). |
| **Conditional Control Flow** | Using `if/else` branches and loops based on intermediate tool outputs [content/docs/03-ai-sdk-core/18-code-mode.mdx:16-16](). |
| **Direct Code Testing** | Running custom automation scripts via `experimental_runCodeMode` without LLM round-trips [content/docs/03-ai-sdk-core/18-code-mode.mdx:207-214](). |

Sources: [content/docs/03-ai-sdk-core/18-code-mode.mdx:13-16](), [content/docs/03-ai-sdk-core/18-code-mode.mdx:194-214]()

---

# Page: Provider Ecosystem

# Provider Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ai-functions/src/generate-text/anthropic/workload-identity-federation.ts](examples/ai-functions/src/generate-text/anthropic/workload-identity-federation.ts)
- [examples/ai-functions/src/generate-text/google/vertex-anthropic-eu-multi-region.ts](examples/ai-functions/src/generate-text/google/vertex-anthropic-eu-multi-region.ts)
- [examples/ai-functions/src/generate-text/mistral/web-search-tool.ts](examples/ai-functions/src/generate-text/mistral/web-search-tool.ts)
- [examples/ai-functions/src/lib/anthropic-workload-identity.ts](examples/ai-functions/src/lib/anthropic-workload-identity.ts)
- [examples/ai-functions/src/stream-text/mistral/web-search-tool.ts](examples/ai-functions/src/stream-text/mistral/web-search-tool.ts)
- [examples/next-google-vertex/package.json](examples/next-google-vertex/package.json)
- [packages/amazon-bedrock/CHANGELOG.md](packages/amazon-bedrock/CHANGELOG.md)
- [packages/amazon-bedrock/package.json](packages/amazon-bedrock/package.json)
- [packages/anthropic/CHANGELOG.md](packages/anthropic/CHANGELOG.md)
- [packages/anthropic/package.json](packages/anthropic/package.json)
- [packages/anthropic/src/anthropic-files.test.ts](packages/anthropic/src/anthropic-files.test.ts)
- [packages/anthropic/src/anthropic-files.ts](packages/anthropic/src/anthropic-files.ts)
- [packages/anthropic/src/anthropic-provider.test-d.ts](packages/anthropic/src/anthropic-provider.test-d.ts)
- [packages/anthropic/src/anthropic-provider.test.ts](packages/anthropic/src/anthropic-provider.test.ts)
- [packages/anthropic/src/anthropic-provider.ts](packages/anthropic/src/anthropic-provider.ts)
- [packages/azure/CHANGELOG.md](packages/azure/CHANGELOG.md)
- [packages/azure/package.json](packages/azure/package.json)
- [packages/google-vertex/CHANGELOG.md](packages/google-vertex/CHANGELOG.md)
- [packages/google-vertex/package.json](packages/google-vertex/package.json)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.test.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.test.ts)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.ts)
- [packages/google/CHANGELOG.md](packages/google/CHANGELOG.md)
- [packages/google/package.json](packages/google/package.json)
- [packages/google/src/google-provider.test.ts](packages/google/src/google-provider.test.ts)
- [packages/google/src/google-provider.ts](packages/google/src/google-provider.ts)
- [packages/google/src/google-supported-file-url.test.ts](packages/google/src/google-supported-file-url.test.ts)
- [packages/google/src/google-supported-file-url.ts](packages/google/src/google-supported-file-url.ts)
- [packages/mistral/CHANGELOG.md](packages/mistral/CHANGELOG.md)
- [packages/mistral/package.json](packages/mistral/package.json)
- [packages/mistral/src/index.ts](packages/mistral/src/index.ts)
- [packages/mistral/src/mistral-conversation-language-model.test.ts](packages/mistral/src/mistral-conversation-language-model.test.ts)
- [packages/mistral/src/mistral-conversation-prepare-tools.test.ts](packages/mistral/src/mistral-conversation-prepare-tools.test.ts)
- [packages/mistral/src/mistral-provider.ts](packages/mistral/src/mistral-provider.ts)
- [packages/openai/CHANGELOG.md](packages/openai/CHANGELOG.md)
- [packages/openai/package.json](packages/openai/package.json)
- [packages/openai/src/index.ts](packages/openai/src/index.ts)
- [packages/openai/src/openai-provider.ts](packages/openai/src/openai-provider.ts)
- [packages/provider-utils/CHANGELOG.md](packages/provider-utils/CHANGELOG.md)
- [packages/provider-utils/package.json](packages/provider-utils/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Provider Ecosystem encompasses over 15 AI provider integration packages that implement the unified provider interface specification, enabling seamless switching between different AI services. This page covers the provider abstraction layer, package organization, major commercial providers, cloud platform adapters, and specialized model providers.

For detailed information about the provider specification, see [Provider Architecture and V4 Specification](#3.1).

## Provider Package Organization

The provider ecosystem is structured as a collection of independent npm packages under the `@ai-sdk/` scope. Each package implements model interfaces defined in `@ai-sdk/provider` [packages/openai/package.json:50-53]() and utilizes helper utilities from `@ai-sdk/provider-utils` [packages/google/package.json:50-53]().

### Provider Package Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Core["Core Provider Spec"]
        NL_OpenAI["OpenAI Cloud API"]
        NL_Google["Google Gemini Cloud"]
    end
    
    subgraph "CodeEntitySpace"
        PROVIDER["@ai-sdk/provider<br/>LanguageModelV4<br/>EmbeddingModelV4"]
        OPENAI["@ai-sdk/openai<br/>OpenAIChatLanguageModel<br/>OpenAIResponsesLanguageModel"]
        GOOGLE["@ai-sdk/google<br/>GoogleGenerativeAILanguageModel"]
        UTILS["@ai-sdk/provider-utils<br/>postJsonToApi()<br/>loadApiKey()"]
    end
    
    NL_Core --> PROVIDER
    NL_OpenAI --> OPENAI
    NL_Google --> GOOGLE
    PROVIDER --> OPENAI
    PROVIDER --> GOOGLE
    UTILS --> OPENAI
```

**Diagram: Provider Package Hierarchy and Code Entities**

Sources: [pnpm-lock.yaml:149-177](), [packages/anthropic/package.json:50-53](), [packages/google/package.json:50-53](), [packages/google-vertex/package.json:86-93]()

## Provider Abstraction Layer

The provider abstraction layer relies on the **V4 specification** for language, embedding, image, speech, and transcription models, enforcing standard contracts like `doGenerate`, `doStream`, and `doEmbed`. For details, see [Provider Architecture and V4 Specification](#3.1).

### Provider Interface Implementation Contracts

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Gen["Text Generation Service"]
        NL_Embed["Vector Embeddings Service"]
    end
    
    subgraph "CodeEntitySpace"
        LMV4["LanguageModelV4<br/>doGenerate()<br/>doStream()"]
        EMV4["EmbeddingModelV4<br/>doEmbed()"]
        OPENAI_RESP["OpenAIResponsesLanguageModel"]
        ANTH_MSG["AnthropicMessagesLanguageModel"]
        GOOGLE_GEN["GoogleGenerativeAILanguageModel"]
    end
    
    NL_Gen --> LMV4
    NL_Embed --> EMV4
    LMV4 --> OPENAI_RESP
    LMV4 --> ANTH_MSG
    LMV4 --> GOOGLE_GEN
```

**Diagram: Provider Interface Implementation Contracts**

Sources: [packages/anthropic/package.json:37-49](), [packages/google/package.json:37-49](), [packages/openai/package.json:37-49]()

## Major Commercial Providers

- **OpenAI Provider**: Supports both the Chat Completions and Responses APIs via `OpenAIChatLanguageModel` and `OpenAIResponsesLanguageModel` [packages/openai/package.json:37-49](). For details, see [OpenAI Provider - Responses API](#3.2) and [OpenAI Provider - Chat Completions, Images, and Audio](#3.3).
- **Anthropic Provider**: Implemented via `AnthropicMessagesLanguageModel`, focusing on prompt caching, adaptive thinking, and provider-defined tools [packages/anthropic/package.json:37-49](). For details, see [Anthropic Provider](#3.4).
- **Google AI Providers**: Documented through `GoogleGenerativeAILanguageModel` for Gemini models, supporting safety settings, thinking configurations, and grounding metadata [packages/google/package.json:37-49](). For details, see [Google AI Providers (Generative AI and Vertex AI)](#3.5).

Sources: [packages/openai/package.json:37-49](), [packages/anthropic/package.json:37-49](), [packages/google/package.json:37-49]()

## Cloud Platform and Gateway Providers

Cloud platform packages wrap base provider implementations with enterprise authentication layers, regional endpoints, and custom routing behaviors.

- **Azure OpenAI Provider**: Extends OpenAI functionality with Azure-specific authentication, API versioning, and Responses API support [packages/azure/package.json:36-43](). For details, see [Azure OpenAI Provider](#3.6).
- **Amazon Bedrock**: Implements AWS SigV4 signing over the Converse API, supporting Anthropic and other foundation models [packages/amazon-bedrock/package.json:38-55](). For details, see [Mistral, Cohere, Amazon Bedrock, and Additional Providers](#3.8).
- **Vercel AI Gateway**: Provides unified routing via `GatewayModelId`, spend reporting, and OIDC auth [packages/google-vertex/package.json:86-93](). For details, see [Vercel AI Gateway](#3.11).

Sources: [packages/azure/package.json:36-43](), [packages/amazon-bedrock/package.json:38-55]()

## OpenAI-Compatible and Specialized Providers

- **OpenAI-Compatible Bridge**: Integrates providers like xAI, Fireworks, Cerebras, TogetherAI, DeepInfra, and DeepSeek via shared streaming and tool-handling logic [packages/google-vertex/package.json:86-93](). For details, see [OpenAI-Compatible Providers (xAI, Fireworks, Cerebras, TogetherAI, DeepInfra, DeepSeek)](#3.7).
- **Mistral, Cohere, and Audio Providers**: Support for Mistral models, Cohere citations/reranking, and media/audio models [packages/amazon-bedrock/package.json:38-55](). For details, see [Mistral, Cohere, Amazon Bedrock, and Additional Providers](#3.8).

Sources: [packages/google-vertex/package.json:86-93](), [packages/amazon-bedrock/package.json:38-55]()

## Common Infrastructure, Adapters, and Observability

- **Provider-Utils**: Shared utilities such as `postJsonToApi`, response validation, schema validation, and secure downloads [packages/google/CHANGELOG.md:160-165](). For details, see [Provider-Utils and Common Infrastructure](#3.9).
- **Framework Adapters**: LangChain and LlamaIndex integration layers [pnpm-lock.yaml:149-177](). For details, see [LangChain and LlamaIndex Adapters](#3.10).
- **Observability Integrations**: Third-party tracing and telemetry handlers connecting to OpenTelemetry [packages/google-vertex/package.json:86-93](). For details, see [Observability Integrations](#3.12).

Sources: [packages/google/CHANGELOG.md:160-165](), [pnpm-lock.yaml:149-177]()

---

# Page: Provider Architecture and V4 Specification

# Provider Architecture and V4 Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture/model-capabilities.md](architecture/model-capabilities.md)
- [architecture/provider-abstraction.md](architecture/provider-abstraction.md)
- [content/docs/02-foundations/02-providers-and-models.mdx](content/docs/02-foundations/02-providers-and-models.mdx)
- [content/providers/01-ai-sdk-providers/index.mdx](content/providers/01-ai-sdk-providers/index.mdx)
- [contributing/add-new-provider.md](contributing/add-new-provider.md)
- [contributing/naming-conventions.md](contributing/naming-conventions.md)
- [contributing/packages.md](contributing/packages.md)
- [contributing/pre-release-cycle.md](contributing/pre-release-cycle.md)
- [contributing/project-philosophies.md](contributing/project-philosophies.md)
- [contributing/provider-architecture.md](contributing/provider-architecture.md)
- [contributing/releases.md](contributing/releases.md)
- [examples/ai-functions/README.md](examples/ai-functions/README.md)
- [examples/ai-functions/src/generate-text/anthropic/workload-identity-federation.ts](examples/ai-functions/src/generate-text/anthropic/workload-identity-federation.ts)
- [examples/ai-functions/src/generate-text/google/vertex-anthropic-eu-multi-region.ts](examples/ai-functions/src/generate-text/google/vertex-anthropic-eu-multi-region.ts)
- [examples/ai-functions/src/generate-text/mistral/web-search-tool.ts](examples/ai-functions/src/generate-text/mistral/web-search-tool.ts)
- [examples/ai-functions/src/lib/anthropic-workload-identity.ts](examples/ai-functions/src/lib/anthropic-workload-identity.ts)
- [examples/ai-functions/src/stream-text/mistral/web-search-tool.ts](examples/ai-functions/src/stream-text/mistral/web-search-tool.ts)
- [packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.2.json](packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.2.json)
- [packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.error.json](packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.error.json)
- [packages/anthropic/src/anthropic-files.test.ts](packages/anthropic/src/anthropic-files.test.ts)
- [packages/anthropic/src/anthropic-files.ts](packages/anthropic/src/anthropic-files.ts)
- [packages/anthropic/src/anthropic-provider.test-d.ts](packages/anthropic/src/anthropic-provider.test-d.ts)
- [packages/anthropic/src/anthropic-provider.test.ts](packages/anthropic/src/anthropic-provider.test.ts)
- [packages/anthropic/src/anthropic-provider.ts](packages/anthropic/src/anthropic-provider.ts)
- [packages/gateway/src/gateway-decision-model-settings.ts](packages/gateway/src/gateway-decision-model-settings.ts)
- [packages/gateway/src/gateway-embedding-model-settings.ts](packages/gateway/src/gateway-embedding-model-settings.ts)
- [packages/gateway/src/gateway-image-model-settings.ts](packages/gateway/src/gateway-image-model-settings.ts)
- [packages/gateway/src/gateway-language-model-settings.ts](packages/gateway/src/gateway-language-model-settings.ts)
- [packages/gateway/src/gateway-realtime-model-settings.ts](packages/gateway/src/gateway-realtime-model-settings.ts)
- [packages/gateway/src/gateway-reranking-model-settings.ts](packages/gateway/src/gateway-reranking-model-settings.ts)
- [packages/gateway/src/gateway-speech-model-settings.ts](packages/gateway/src/gateway-speech-model-settings.ts)
- [packages/gateway/src/gateway-transcription-model-settings.ts](packages/gateway/src/gateway-transcription-model-settings.ts)
- [packages/gateway/src/gateway-video-model-settings.ts](packages/gateway/src/gateway-video-model-settings.ts)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.test.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.test.ts)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-provider.ts)
- [packages/google/src/google-provider.test.ts](packages/google/src/google-provider.test.ts)
- [packages/google/src/google-provider.ts](packages/google/src/google-provider.ts)
- [packages/google/src/google-supported-file-url.test.ts](packages/google/src/google-supported-file-url.test.ts)
- [packages/google/src/google-supported-file-url.ts](packages/google/src/google-supported-file-url.ts)
- [packages/mistral/src/index.ts](packages/mistral/src/index.ts)
- [packages/mistral/src/mistral-conversation-language-model.test.ts](packages/mistral/src/mistral-conversation-language-model.test.ts)
- [packages/mistral/src/mistral-conversation-prepare-tools.test.ts](packages/mistral/src/mistral-conversation-prepare-tools.test.ts)
- [packages/mistral/src/mistral-provider.ts](packages/mistral/src/mistral-provider.ts)
- [packages/openai/src/index.ts](packages/openai/src/index.ts)
- [packages/openai/src/openai-provider.ts](packages/openai/src/openai-provider.ts)
- [skills/use-ai-sdk/SKILL.md](skills/use-ai-sdk/SKILL.md)
- [tools/generate-model-capabilities-docs.mjs](tools/generate-model-capabilities-docs.mjs)
- [tools/model-capabilities-docs/load-catalog.mjs](tools/model-capabilities-docs/load-catalog.mjs)
- [tools/model-capabilities-docs/providers.mjs](tools/model-capabilities-docs/providers.mjs)
- [tools/model-capabilities-docs/render-tables.mjs](tools/model-capabilities-docs/render-tables.mjs)

</details>



This wiki page covers section 3.1, defining the **Provider-V4 specification**, which provides the standard interfaces implemented by all AI model providers in the Vercel AI SDK. This includes `LanguageModelV4`, `EmbeddingModelV4`, `ImageModelV4`, `SpeechModelV4`, `TranscriptionModelV4`, `VideoModelV4`, `RerankingModelV4`, their execution contracts (`doGenerate`/`doStream`/`doEmbed`), batch APIs, reasoning parameter handling, and common provider patterns.

## Purpose and Scope

The Provider specification establishes a unified contract between AI SDK Core and individual provider packages (e.g., `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`). All providers implement these standard interfaces to guarantee consistent usage across disparate APIs [content/docs/02-foundations/02-providers-and-models.mdx:10-13](). The versioned specifications (such as `v4` for language models) enable the Core SDK to verify compatibility, manage advanced feature sets like reasoning parameters and structured outputs, and route execution reliably.

Sources: [content/docs/02-foundations/02-providers-and-models.mdx:10-13]()

## Provider Interface Hierarchy

The provider architecture is designed as a modular ecosystem. Provider factories instantiate model entities that conform to precise TypeScript interfaces exported from `@ai-sdk/provider`.

Title: "Provider to Model Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserRequest"]
        Task["AITask"]
    end

    subgraph "CodeEntitySpace"
        Provider["ProviderV4"]
        LM_V4["LanguageModelV4"]
        EM_V4["EmbeddingModelV4"]
        IM_V4["ImageModelV4"]
        SM_V4["SpeechModelV4"]
        TM_V4["TranscriptionModelV4"]
        VM_V4["Experimental_VideoModelV4"]
        RM_V4["RerankingModelV4"]
        
        createAnthropic["createAnthropic()"]
        anthropic["anthropic()"]
        
        doGen["doGenerate()"]
        doStream["doStream()"]
        doEmbed["doEmbed()"]
        
        User --> Provider
        Provider -->|"languageModel(id)"| LM_V4
        Provider -->|"embeddingModel(id)"| EM_V4
        Provider -->|"imageModel(id)"| IM_V4
        Provider -->|"speechModel(id)"| SM_V4
        Provider -->|"transcriptionModel(id)"| TM_V4
        Provider -->|"videoModel(id)"| VM_V4
        Provider -->|"rerankingModel(id)"| RM_V4
        
        createAnthropic --> anthropic
        anthropic --> Provider
        
        LM_V4 --> doGen
        LM_V4 --> doStream
        EM_V4 --> doEmbed
    end

    Task -.-> Provider
```
Sources: [packages/anthropic/src/anthropic-provider.ts:44-84](), [packages/openai/src/openai-provider.ts:55-164](), [packages/google/src/google-provider.ts:61-180]()

## LanguageModelV4 Specification

The `LanguageModelV4` interface serves as the foundation for text and multi-modal generation. It supports standard text completion, tool calling, structured outputs, and reasoning tokens.

### Core Contract: doGenerate, doStream, and Batch APIs

Every `LanguageModelV4` must implement:
- `doGenerate`: Executes a non-streaming call, returning complete text, tool calls, token usage, and finish reasons.
- `doStream`: Executes a streaming call, returning an `AsyncIterable` of delta parts.
- `doBatch` / text batch hooks (where supported by the provider, such as Anthropic's Message Batches API and OpenAI/Google/xAI batch implementations) [packages/anthropic/src/anthropic-provider.ts:66](), [packages/openai/src/openai-provider.ts:156-159]().

Title: "LanguageModelV4 Execution Flow"
```mermaid
sequenceDiagram
    participant Core as AISDKCore
    participant Model as LanguageModelV4
    participant Utils as ProviderUtils
    participant API as ProviderHTTPApi

    Core->>Model: doGenerate(options)
    Model->>Utils: postJsonToApi(url, headers, body)
    Utils->>API: POST /v1/chat (JSON)
    API-->>Utils: 200 OK (JSON)
    Utils-->>Model: createJsonResponseHandler()
    Model-->>Core: LanguageModelV4GenerateResult

    Core->>Model: doStream(options)
    Model->>API: POST /v1/chat (Stream)
    loop SSE Chunks
        API-->>Utils: EventSourceParserStream
        Utils-->>Model: createEventSourceResponseHandler()
        Model-->>Core: yield LanguageModelV4StreamPart
    end
```
Sources: [packages/anthropic/src/anthropic-provider.ts:66](), [packages/openai/src/openai-provider.ts:156-159]()

### Reasoning Parameter Handling

V4 models manage reasoning/thinking parameters uniformly across providers using utility helpers in `@ai-sdk/provider-utils`:
- **Effort Mapping**: Translates abstract effort levels (`'low'`, `'medium'`, `'high'`, etc.) to provider-specific configuration fields.
- **Budget Mapping**: Handles token budgets for models requiring explicit reasoning token limits.
- **State Control**: Automatically handles parameter exclusions (e.g., clearing `temperature` or `topP` when reasoning budgets are active on supported models).

Sources: [packages/anthropic/src/anthropic-provider.ts:44-84](), [packages/openai/src/openai-provider.ts:55-164]()

## Additional V4 Model Specifications

Beyond `LanguageModelV4`, the V4 provider specification standardizes all model modalities:

| Model Interface | Primary Function | Key Contract Method |
| :--- | :--- | :--- |
| `EmbeddingModelV4` | Vector embedding generation | `doEmbed({ values })` |
| `ImageModelV4` | Text-to-image / image editing | `doGenerate({ prompt, n, size })` |
| `SpeechModelV4` | Text-to-speech synthesis | `doGenerate({ text, voice })` |
| `TranscriptionModelV4` | Audio transcription (STT) | `doGenerate({ audio })` |
| `Experimental_VideoModelV4` | Video generation | `doGenerate({ prompt })` |
| `RerankingModelV4` | Document/text reranking | `doRerank({ query, documents })` |

Sources: [packages/google/src/google-provider.ts:83-122]()

## Common Provider Patterns

### 1. Provider Instance Factories
Providers expose default instances alongside factory functions (e.g., `createAnthropic`, `createGoogle`, `createOpenAI`) to configure custom options like base URLs, custom fetch implementations, headers, and authentication keys [packages/anthropic/src/anthropic-provider.ts:137-146](), [packages/openai/src/openai-provider.ts:166-215]()].

### 2. Tool Preparation (`prepareTools`)
Providers convert SDK tool definitions into native provider formats using utilities like `prepareTools`. This step processes input schemas, validates strict mode support, configures tool choices, and handles provider-specific extensions (such as Anthropic cache controls, advanced code execution, or computed input examples).

Title: "Tool Preparation Pipeline"
```mermaid
graph TD
    subgraph "AISDKCore"
        Tools["LanguageModelV4CallOptionsTools"]
    end

    subgraph "ProviderPackage"
        Prepare["prepareTools()"]
        Validate["CacheControlValidator"]
        Strict["StrictModeVerification"]
        Format["AnthropicToolTranslation"]
    end

    Tools --> Prepare
    Prepare --> Validate
    Prepare --> Strict
    Strict --> Format
```
Sources: [packages/anthropic/src/anthropic-provider.ts:27](), [packages/openai/src/openai-provider.ts:38]()

### 3. Implementation Utilities (`@ai-sdk/provider-utils`)
The `@ai-sdk/provider-utils` package provides shared infrastructure across all provider integrations:
- **API Communication**: `postJsonToApi`, `postToApi`, and response stream handlers.
- **Schema Validation**: `asSchema`, `jsonSchema`, and `zodSchema` normalization.
- **Security**: URL validation and SSRF protection checks via download verification helpers.
- **Resource Management**: Response body cleanup and size-limited reading to prevent memory leaks.

Sources: [packages/anthropic/src/anthropic-provider.ts:11-21](), [packages/openai/src/openai-provider.ts:14-24]()

---

# Page: OpenAI Provider - Responses API

# OpenAI Provider - Responses API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/03-openai.mdx](content/providers/01-ai-sdk-providers/03-openai.mdx)
- [examples/ai-functions/src/generate-text/openai/gpt-6-1-terra.ts](examples/ai-functions/src/generate-text/openai/gpt-6-1-terra.ts)
- [examples/ai-functions/src/stream-text/openai/gpt-6-1-terra.ts](examples/ai-functions/src/stream-text/openai/gpt-6-1-terra.ts)
- [packages/openai/src/chat/openai-chat-language-model-options.ts](packages/openai/src/chat/openai-chat-language-model-options.ts)
- [packages/openai/src/chat/openai-chat-language-model.test.ts](packages/openai/src/chat/openai-chat-language-model.test.ts)
- [packages/openai/src/chat/openai-chat-language-model.ts](packages/openai/src/chat/openai-chat-language-model.ts)
- [packages/openai/src/openai-language-model-capabilities.test.ts](packages/openai/src/openai-language-model-capabilities.test.ts)
- [packages/openai/src/openai-tools.ts](packages/openai/src/openai-tools.ts)
- [packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.chunks.txt](packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.chunks.txt)
- [packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.json](packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.json)
- [packages/openai/src/responses/__snapshots__/openai-responses-language-model.test.ts.snap](packages/openai/src/responses/__snapshots__/openai-responses-language-model.test.ts.snap)
- [packages/openai/src/responses/convert-to-openai-responses-input.test.ts](packages/openai/src/responses/convert-to-openai-responses-input.test.ts)
- [packages/openai/src/responses/convert-to-openai-responses-input.ts](packages/openai/src/responses/convert-to-openai-responses-input.ts)
- [packages/openai/src/responses/openai-responses-api.ts](packages/openai/src/responses/openai-responses-api.ts)
- [packages/openai/src/responses/openai-responses-language-model-options.ts](packages/openai/src/responses/openai-responses-language-model-options.ts)
- [packages/openai/src/responses/openai-responses-language-model.test.ts](packages/openai/src/responses/openai-responses-language-model.test.ts)
- [packages/openai/src/responses/openai-responses-language-model.ts](packages/openai/src/responses/openai-responses-language-model.ts)
- [packages/openai/src/responses/openai-responses-prepare-tools.test.ts](packages/openai/src/responses/openai-responses-prepare-tools.test.ts)
- [packages/openai/src/responses/openai-responses-prepare-tools.ts](packages/openai/src/responses/openai-responses-prepare-tools.ts)
- [packages/openai/src/tool/image-generation.ts](packages/openai/src/tool/image-generation.ts)
- [packages/openai/src/tool/web-search-preview.ts](packages/openai/src/tool/web-search-preview.ts)
- [packages/openai/src/tool/web-search.ts](packages/openai/src/tool/web-search.ts)

</details>



## Purpose and Scope

This document details the OpenAI Responses API integration within the AI SDK's `@ai-sdk/openai` package. The Responses API is OpenAI's newer generation API that supports advanced models including GPT-5.x, o1, o3, and o4 series. It has been the default API for the OpenAI provider since AI SDK version 5 [content/providers/01-ai-sdk-providers/03-openai.mdx:154-157]().

The Responses API differs from the Chat Completions API in its support for reasoning models, enhanced provider-defined tools, prompt caching breakpoints, and conversation continuity features. It uses a structured input/output format with item-based message representation and includes built-in support for tools like web search, code interpretation, file search, and computer use that execute server-side.

Sources: `[packages/openai/src/responses/openai-responses-language-model.ts:1-18]`, `[content/providers/01-ai-sdk-providers/03-openai.mdx:154-157]()`

## Architecture Overview

The Responses API implementation follows the `LanguageModelV4` specification and integrates with the core SDK through the `OpenAIResponsesLanguageModel` class and supporting conversion utilities.

### System to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GenerateText["generateText()"]
        StreamText["streamText()"]
    end
    
    subgraph "CodeEntitySpace"
        ProviderFactory["openai() / openai.responses()"]
        ResponsesModel["OpenAIResponsesLanguageModel"]
        
        subgraph "ConversionAndParsing"
            InputConverter["convertToOpenAIResponsesInput()"]
            OutputParser["Response Parser doGenerate/doStream"]
            UsageConverter["convertOpenAIResponsesUsage()"]
        end
        
        subgraph "ToolManagement"
            ToolPreparer["prepareResponsesTools()"]
            ToolMapping["createToolNameMapping()"]
        end
        
        subgraph "APISpecifications"
            InputTypes["OpenAIResponsesInput"]
            ChunkTypes["OpenAIResponsesChunk"]
            API_Schema["openaiResponsesResponseSchema"]
        end
    end
    
    subgraph "OpenAIAPIs"
        Endpoint["/v1/responses"]
    end
    
    GenerateText --> ProviderFactory
    StreamText --> ProviderFactory
    ProviderFactory --> ResponsesModel
    
    ResponsesModel --> InputConverter
    ResponsesModel --> ToolPreparer
    ToolPreparer --> ToolMapping
    
    InputConverter --> InputTypes
    InputTypes --> Endpoint
    
    Endpoint --> ChunkTypes
    Endpoint --> API_Schema
    API_Schema --> OutputParser
    ChunkTypes --> OutputParser
    
    OutputParser --> UsageConverter
    OutputParser --> ResponsesModel
```

Sources: `[packages/openai/src/responses/openai-responses-language-model.ts:1-18]`, `[packages/openai/src/responses/convert-to-openai-responses-input.ts:1-51]`, `[packages/openai/src/responses/openai-responses-prepare-tools.ts:56-100]`, `[packages/openai/src/responses/openai-responses-api.ts:178-225]()`

## Core Implementation: OpenAIResponsesLanguageModel

The `OpenAIResponsesLanguageModel` class implements the `LanguageModelV4` interface and serves as the primary entry point for Responses API interactions.

### Class Structure

| Property | Type | Description |
|----------|------|-------------|
| `specificationVersion` | `'v4'` | Identifies this as a V4 provider `[packages/openai/src/responses/openai-responses-language-model.ts:66-67]()` |
| `modelId` | `OpenAIResponsesModelId` | The specific model identifier `[packages/openai/src/responses/openai-responses-language-model.ts:93-96]()` |
| `config` | `OpenAIConfig` | Provider configuration including API keys and base URLs `[packages/openai/src/responses/openai-responses-language-model.ts:36-38]()` |

**Key Internal Functions:**

- `extractApprovalRequestIdToToolCallIdMapping`: Maps MCP approval request IDs to tool call IDs to maintain state across user approvals `[packages/openai/src/responses/openai-responses-language-model.ts:114-130]()`.
- `mapComputerAction`: Converts provider-specific computer actions (click, drag, type, etc.) into the SDK's internal representation `[packages/openai/src/responses/openai-responses-language-model.ts:132-182]()`.
- `mapComputerCallInput`: Aggregates computer tool actions and safety checks into a unified input object `[packages/openai/src/responses/openai-responses-language-model.ts:184-204]()`.

Sources: `[packages/openai/src/responses/openai-responses-language-model.ts:107-204]()`

### Model ID and Capabilities Detection

The implementation determines model capabilities and parameter compatibility by checking the model ID against reasoning-specific lists.

```mermaid
graph LR
    ModelId["OpenAIResponsesModelId"]
    
    ReasoningCheck{"openaiResponsesReasoningModelIds.includes()"}
    ModelCapabilities["getOpenAILanguageModelEntry()"]
    
    ConfigCheck{"openaiOptions.reasoningEffort?"}
    
    IsReasoning["isReasoningModel = true"]
    NotReasoning["isReasoningModel = false"]
    
    ModelId --> ReasoningCheck
    ReasoningCheck -->|Yes| IsReasoning
    ReasoningCheck -->|No| ConfigCheck
    ConfigCheck -->|Yes| IsReasoning
    ConfigCheck -->|No| ModelCapabilities
    ModelCapabilities --> NotReasoning
```

Reasoning models include `o1`, `o3`, `o4-mini`, `gpt-5`, and their dated variants `[packages/openai/src/responses/openai-responses-language-model-options.ts:17-65]()`.

Sources: `[packages/openai/src/responses/openai-responses-language-model-options.ts:17-65]`, `[packages/openai/src/openai-language-model-capabilities.test.ts:1-20]()`

## Input Conversion Pipeline

The `convertToOpenAIResponsesInput()` function transforms the SDK's unified `LanguageModelV4Prompt` into the Responses API's item-based `OpenAIResponsesInput` structure `[packages/openai/src/responses/convert-to-openai-responses-input.ts:1-51]()`.

### Message and Part Mapping

| SDK Role/Part | OpenAI Responses Role/Type | Conversion Logic |
|---------------|----------------------------|------------------|
| `system` | `system` or `developer` | Controlled by `systemMessageMode` `[packages/openai/src/responses/convert-to-openai-responses-input.test.ts:128-135]()`. |
| `user` (text) | `input_text` | Maps directly to `text` part, supporting prompt cache breakpoints `[packages/openai/src/responses/convert-to-openai-responses-input.ts:172-180]()`. |
| `user` (file) | `input_image` or `input_file` | Handles URL, base64 data, or `file_id` references `[packages/openai/src/responses/convert-to-openai-responses-input.ts:220-226]()`. |
| `assistant` | `assistant` | Supports phase metadata and structured outputs `[packages/openai/src/responses/openai-responses-api.ts:180-211]()`. |
| `tool-call` | `function_call` / `computer_call` | Maps to specific tool types like `computer_call` or `shell_call` `[packages/openai/src/responses/openai-responses-api.ts:180-211]()`. |

Sources: `[packages/openai/src/responses/convert-to-openai-responses-input.ts:1-51]`, `[packages/openai/src/responses/openai-responses-api.ts:178-212]()`

### Prompt Caching and Store/Conversation ID

The Responses API supports prompt caching breakpoints (`prompt_cache_breakpoint: { mode: 'explicit' }`) on system messages, user messages, and tool outputs `[packages/openai/src/responses/openai-responses-api.ts:213-225]`, `[packages/openai/src/responses/convert-to-openai-responses-input.ts:161-180]()`.

Additionally, conversation persistence and continuity are managed via:
1. **`store`**: Boolean flag indicating whether to store the generation and context on OpenAI servers `[content/providers/01-ai-sdk-providers/03-openai.mdx:83-91]()`.
2. **`conversation`**: The ID of an OpenAI Conversation to continue `[packages/openai/src/responses/openai-responses-language-model-options.ts:167-173]()`.
3. **`instructions`**: Optional instructions used when continuing via conversation options `[packages/openai/src/responses/openai-responses-language-model-options.ts:200-205]()`.

Sources: `[content/providers/01-ai-sdk-providers/03-openai.mdx:83-125]`, `[packages/openai/src/responses/openai-responses-language-model-options.ts:163-231]()`

## Provider-Defined Tools

The Responses API supports advanced built-in tools that execute server-side or provide specialized interfaces.

### Supported Provider Tools

| Tool ID | Provider Type | Description |
|---------|---------------|-------------|
| `openai.web_search` | `web_search_call` | Internet search with source citations `[packages/openai/src/responses/convert-to-openai-responses-input.ts:114-125]()`. |
| `openai.file_search` | `file_search_call` | Vector store search with rankers and filters `[packages/openai/src/responses/openai-responses-prepare-tools.ts:16-17]()`. |
| `openai.code_interpreter`| `code_interpreter_call` | Python execution in a sandboxed container `[packages/openai/src/responses/openai-responses-prepare-tools.ts:15-16]()`. |
| `openai.image_generation`| `image_generation` | DALL-E image creation `[packages/openai/src/responses/openai-responses-prepare-tools.ts:17-18]()`. |
| `openai.mcp` | `mcp` | Model Context Protocol integration `[packages/openai/src/responses/openai-responses-prepare-tools.ts:19-20]()`. |
| `openai.computer` | `computer_call` | Desktop automation (`click`, `type`, `screenshot`) `[packages/openai/src/responses/openai-responses-language-model.ts:132-182]()`. |
| `openai.apply_patch` | `apply_patch` | File editing and patch application operations `[packages/openai/src/responses/openai-responses-language-model.ts:46-50]()`. |

Sources: `[packages/openai/src/responses/openai-responses-prepare-tools.ts:15-30]`, `[packages/openai/src/responses/openai-responses-api.ts:123-176]()`

### Tool Preparation and Schema Validation

The `prepareResponsesTools` function validates tool arguments against specific schemas (e.g., `computerInputSchema`, `fileSearchArgsSchema`) before sending them to the API `[packages/openai/src/responses/openai-responses-prepare-tools.ts:56-100]()`.

```mermaid
graph LR
    subgraph "InputSpace"
        Tools["LanguageModelV4CallOptions['tools']"]
    end
    
    subgraph "CodeEntitySpace"
        Switch["prepareResponsesTools()"]
        Val["validateTypes(tool.args, schema)"]
    end
    
    subgraph "OutputSpace"
        Web["type: web_search"]
        File["type: file_search"]
        Comp["type: computer"]
    end
    
    Tools --> Switch
    Switch --> Val
    Val --> Web
    Val --> File
    Val --> Comp
```

Sources: `[packages/openai/src/responses/openai-responses-prepare-tools.ts:56-100]`, `[packages/openai/src/responses/openai-responses-api.ts:220-260]()`

## Reasoning Models and Phase Metadata

Reasoning models (`o1`, `o3`, `o5`, etc.) use a multi-step thinking process. The Responses API exposes this via `reasoning` items and phase metadata.

### Parameter Restrictions
For reasoning models, certain standard parameters are restricted or modified:
- `reasoningEffort`: Controls how much work the model performs (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`) `[packages/openai/src/responses/openai-responses-language-model-options.ts:17-65]()`.

### Phase Metadata and Include Options
Assistant messages and generation items can include phase indicators and extended metadata via the `include` option array (e.g., `'reasoning.encrypted_content'`, `'file_search_call.results'`, `'web_search_call.results'`, `'message.output_text.logprobs'`) `[packages/openai/src/responses/openai-responses-api.ts:213-222]`, `[packages/openai/src/responses/openai-responses-language-model-options.ts:179-188]()`.

Sources: `[packages/openai/src/responses/openai-responses-api.ts:213-222]`, `[packages/openai/src/responses/openai-responses-language-model-options.ts:163-188]()`

## Azure OpenAI Integration

The Azure OpenAI provider also supports the Responses API, allowing enterprise users to access advanced models within their Azure environments.

### Azure-Specific Features
- **Authentication**: Supports standard API keys or token-based authentication via configuration.
- **Deployment Routing**: Uses Azure deployment identifiers instead of raw model IDs.
- **API Versioning**: Custom versioning support for compatibility.

Sources: `[content/providers/01-ai-sdk-providers/03-openai.mdx:80-134]`

---

# Page: OpenAI Provider - Chat Completions, Images, and Audio

# OpenAI Provider - Chat Completions, Images, and Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/03-openai.mdx](content/providers/01-ai-sdk-providers/03-openai.mdx)
- [examples/ai-functions/src/generate-text/openai/gpt-6-1-terra.ts](examples/ai-functions/src/generate-text/openai/gpt-6-1-terra.ts)
- [examples/ai-functions/src/stream-text/openai/gpt-6-1-terra.ts](examples/ai-functions/src/stream-text/openai/gpt-6-1-terra.ts)
- [examples/ai-functions/src/stream-transcribe/openai/gpt-live-transcribe.ts](examples/ai-functions/src/stream-transcribe/openai/gpt-live-transcribe.ts)
- [examples/ai-functions/src/stream-transcribe/openai/gpt-transcribe.ts](examples/ai-functions/src/stream-transcribe/openai/gpt-transcribe.ts)
- [examples/ai-functions/src/transcribe/openai/prompt.ts](examples/ai-functions/src/transcribe/openai/prompt.ts)
- [packages/openai/src/chat/openai-chat-api.ts](packages/openai/src/chat/openai-chat-api.ts)
- [packages/openai/src/chat/openai-chat-language-model-options.ts](packages/openai/src/chat/openai-chat-language-model-options.ts)
- [packages/openai/src/chat/openai-chat-language-model.test.ts](packages/openai/src/chat/openai-chat-language-model.test.ts)
- [packages/openai/src/chat/openai-chat-language-model.ts](packages/openai/src/chat/openai-chat-language-model.ts)
- [packages/openai/src/completion/openai-completion-api.ts](packages/openai/src/completion/openai-completion-api.ts)
- [packages/openai/src/image/openai-image-api.ts](packages/openai/src/image/openai-image-api.ts)
- [packages/openai/src/image/openai-image-model-options.ts](packages/openai/src/image/openai-image-model-options.ts)
- [packages/openai/src/image/openai-image-model.test.ts](packages/openai/src/image/openai-image-model.test.ts)
- [packages/openai/src/image/openai-image-model.ts](packages/openai/src/image/openai-image-model.ts)
- [packages/openai/src/lazy-schemas.test.ts](packages/openai/src/lazy-schemas.test.ts)
- [packages/openai/src/live/openai-realtime-model-live.ts](packages/openai/src/live/openai-realtime-model-live.ts)
- [packages/openai/src/openai-error.test.ts](packages/openai/src/openai-error.test.ts)
- [packages/openai/src/openai-error.ts](packages/openai/src/openai-error.ts)
- [packages/openai/src/openai-language-model-capabilities.test.ts](packages/openai/src/openai-language-model-capabilities.test.ts)
- [packages/openai/src/openai-tools.ts](packages/openai/src/openai-tools.ts)
- [packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.chunks.txt](packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.chunks.txt)
- [packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.json](packages/openai/src/responses/__fixtures__/openai-web-search-tool.1.json)
- [packages/openai/src/responses/__snapshots__/openai-responses-language-model.test.ts.snap](packages/openai/src/responses/__snapshots__/openai-responses-language-model.test.ts.snap)
- [packages/openai/src/responses/convert-to-openai-responses-input.test.ts](packages/openai/src/responses/convert-to-openai-responses-input.test.ts)
- [packages/openai/src/responses/convert-to-openai-responses-input.ts](packages/openai/src/responses/convert-to-openai-responses-input.ts)
- [packages/openai/src/responses/openai-responses-api.ts](packages/openai/src/responses/openai-responses-api.ts)
- [packages/openai/src/responses/openai-responses-language-model-options.ts](packages/openai/src/responses/openai-responses-language-model-options.ts)
- [packages/openai/src/responses/openai-responses-language-model.test.ts](packages/openai/src/responses/openai-responses-language-model.test.ts)
- [packages/openai/src/responses/openai-responses-language-model.ts](packages/openai/src/responses/openai-responses-language-model.ts)
- [packages/openai/src/responses/openai-responses-prepare-tools.test.ts](packages/openai/src/responses/openai-responses-prepare-tools.test.ts)
- [packages/openai/src/responses/openai-responses-prepare-tools.ts](packages/openai/src/responses/openai-responses-prepare-tools.ts)
- [packages/openai/src/tool/image-generation.ts](packages/openai/src/tool/image-generation.ts)
- [packages/openai/src/tool/web-search-preview.ts](packages/openai/src/tool/web-search-preview.ts)
- [packages/openai/src/tool/web-search.ts](packages/openai/src/tool/web-search.ts)
- [packages/openai/src/transcription/__fixtures__/openai-diarized-transcription.json](packages/openai/src/transcription/__fixtures__/openai-diarized-transcription.json)
- [packages/openai/src/transcription/openai-transcription-api.ts](packages/openai/src/transcription/openai-transcription-api.ts)
- [packages/openai/src/transcription/openai-transcription-model-options.ts](packages/openai/src/transcription/openai-transcription-model-options.ts)
- [packages/openai/src/transcription/openai-transcription-model.test.ts](packages/openai/src/transcription/openai-transcription-model.test.ts)
- [packages/openai/src/transcription/openai-transcription-model.ts](packages/openai/src/transcription/openai-transcription-model.ts)

</details>



This document describes the `OpenAIChatLanguageModel`, `OpenAIImageModel`, and `OpenAITranscriptionModel` implementations in the `@ai-sdk/openai` package. It covers OpenAI's standard Chat Completions endpoint (`/v1/chat/completions`), image generation models (`/v1/images/generations`), and transcription/speech-to-text models (`/v1/audio/transcriptions`), as well as how they differ from the newer Responses API.

**Scope**: This page covers the chat completions architecture, function calling, parallel tool calls, legacy JSON mode, image generation capabilities, transcription models, and key architectural distinctions from the Responses API.

---

## Architecture Overview

The OpenAI provider integrates multiple modalities through dedicated model classes implementing the Provider-V4 specification (`LanguageModelV4`, `ImageModelV4`, and `TranscriptionModelV4`).

### Multi-Modal Model Classes

```mermaid
graph TB
    subgraph "Natural Language & Media Space"
        PROMPT["LanguageModelV4Prompt / Audio / Image Prompts"]
        SETTINGS["CallOptions / ImageModelOptions / TranscriptionModelOptions"]
    end

    subgraph "Code Entity Space: @ai-sdk/openai"
        OCL["OpenAIChatLanguageModel"]
        OIM["OpenAIImageModel"]
        OTM["OpenAITranscriptionModel"]
        
        OCL_getArgs["getArgs()"]
        OIM_doGen["doGenerate()"]
        OTM_doGen["doGenerate()"]
    end
    
    subgraph "API Endpoints"
        CHAT_END["/v1/chat/completions"]
        IMG_END["/v1/images/generations"]
        TR_END["/v1/audio/transcriptions"]
        POST_JSON["postJsonToApi() / postFormDataToApi()"]
    end
    
    PROMPT --> OCL_getArgs
    PROMPT --> OIM_doGen
    PROMPT --> OTM_doGen
    SETTINGS --> OCL_getArgs
    
    OCL_getArgs --> POST_JSON
    OIM_doGen --> POST_JSON
    OTM_doGen --> POST_JSON
    
    POST_JSON --> CHAT_END
    POST_JSON --> IMG_END
    POST_JSON --> TR_END
    
    OCL -- "implements" --> LMV4["LanguageModelV4"]
    OIM -- "implements" --> IMV4["ImageModelV4"]
    OTM -- "implements" --> TMV4["TranscriptionModelV4"]
```

**Diagram: Mapping of AI SDK multi-modal model invocations to their respective OpenAI endpoint handlers.**

Sources: [packages/openai/src/chat/openai-chat-language-model.ts:65-93](), [packages/openai/src/image/openai-image-model.ts](), [packages/openai/src/transcription/openai-transcription-model.ts:135-160]()

---

## Chat Completions API (`OpenAIChatLanguageModel`)

The `OpenAIChatLanguageModel` class handles interaction with OpenAI's `/v1/chat/completions` endpoint for traditional models like GPT-4o, GPT-3.5-Turbo, and reasoning models.

### Request and Response Flow

```mermaid
graph TD
    subgraph "Natural Language Inputs"
        NAT_PROMPT["Prompt & Tool Arguments"]
    end

    subgraph "Code Entity Space: Execution Flow"
        START["doGenerate / doStream"]
        ARGS["OpenAIChatLanguageModel.getArgs()"]
        FETCH["postJsonToApi()"]
        SUCCESS["successfulResponseHandler"]
        FAIL["openaiFailedResponseHandler"]
    end

    subgraph "Data Handling & Parsers"
        MAP_FINISH["mapOpenAIFinishReason()"]
        CONV_USAGE["convertOpenAIChatUsage()"]
        TRACKER["StreamingToolCallTracker"]
    end

    NAT_PROMPT --> START
    START --> ARGS
    ARGS --> FETCH
    FETCH --> SUCCESS
    FETCH --> FAIL
    SUCCESS --> MAP_FINISH
    SUCCESS --> CONV_USAGE
    SUCCESS --> TRACKER
```

**Diagram: Internal data flow from call initiation to response parsing for chat completions.**

Sources: [packages/openai/src/chat/openai-chat-language-model.ts:13-29](), [packages/openai/src/chat/openai-chat-language-model.ts:94-218]()

---

## Function Calling and Parallel Tool Calls

OpenAI's Function Calling maps directly to the AI SDK's tool calling interface. The Chat Completions API supports parallel tool calls, allowing the model to request multiple tool executions in a single generation step.

### Tool Call Mapping
The model response for tool calls includes an array of `tool_calls`. The SDK uses `StreamingToolCallTracker` to handle these during streaming, ensuring that partial JSON arguments are buffered until a complete tool call can be emitted [packages/openai/src/chat/openai-chat-language-model.ts:16]().
The `prepareChatTools` function converts the AI SDK's `tools` and `toolChoice` options into the OpenAI API's `tools` and `tool_choice` format [packages/openai/src/chat/openai-chat-language-model.ts:53]().

| AI SDK Entity | OpenAI Chat API Entity |
| :--- | :--- |
| `tool-call` part | `tool_calls` array element |
| `toolCallId` | `id` |
| `input` | `function.arguments` (serialized JSON) |
| `toolName` | `function.name` |

Sources: [packages/openai/src/chat/openai-chat-language-model.ts:16](), [packages/openai/src/chat/openai-chat-language-model.ts:53](), [packages/openai/src/chat/openai-chat-prepare-tools.ts]()

---

## Structured Outputs and Legacy JSON Mode

The Chat Completions API supports structured data via two primary mechanisms:

1. **JSON Schema (Strict)**: Enabled when `responseFormat.type === 'json'` and a schema is provided. It maps to OpenAI's `json_schema` with `strict: true` by default, guaranteeing compliance with the schema [packages/openai/src/chat/openai-chat-language-model.ts:194-203]().
2. **JSON Object**: Fallback for legacy JSON mode without a specific schema, mapping to `json_object` [packages/openai/src/chat/openai-chat-language-model.ts:212]().

Sources: [packages/openai/src/chat/openai-chat-language-model.ts:194-213]()

---

## Image Models (`OpenAIImageModel`)

The `@ai-sdk/openai` package implements image generation via `OpenAIImageModel`, connecting to OpenAI's image generation endpoints (such as `dall-e-3`).

### Implementation and Options
- **Model Interface**: Implements `ImageModelV4`, handling image generation requests with parameters such as prompt, aspect ratio, size, and quality.
- **Provider Options**: Supports OpenAI-specific settings like `responseFormat` (`url` or `b64_json`), `style` (`vivid` or `natural`), and `user`.

Sources: [packages/openai/src/image/openai-image-model.ts](), [packages/openai/src/image/openai-image-model-options.ts]()

---

## Transcription Models (`OpenAITranscriptionModel`)

The `OpenAITranscriptionModel` class provides speech-to-text transcription capabilities using models like `whisper-1` via the `/v1/audio/transcriptions` endpoint [packages/openai/src/transcription/openai-transcription-model.ts:135-160]().

### Request Handling and Form Data
- **Audio Conversion**: Handles `Uint8Array` or base64 encoded audio inputs, converting them into multipart form data files with appropriate media type extensions [packages/openai/src/transcription/openai-transcription-model.ts:175-188]().
- **Parameters**: Supports options such as `responseFormat` (`json`, `text`, `srt`, `verbose_json`, `vtt`), `language`, `temperature`, and `timestampGranularities` [packages/openai/src/transcription/openai-transcription-model.ts:194-215]().

Sources: [packages/openai/src/transcription/openai-transcription-model.ts:161-239]()

---

## Differences from Responses API

The `OpenAIChatLanguageModel` (Chat Completions) differs from `OpenAIResponsesLanguageModel` (Responses API) in architecture and capabilities:

| Feature | Chat Completions (`.chat()`) | Responses API (`.responses()`) |
| :--- | :--- | :--- |
| **Endpoint** | `/v1/chat/completions` | `/v1/responses` |
| **Model Class** | `OpenAIChatLanguageModel` | `OpenAIResponsesLanguageModel` |
| **Tool Execution** | Client-side only | Supports provider-executed tools (e.g., `web_search`, `code_interpreter`) |
| **Reasoning** | Unified `reasoning` parameter | Detailed phase metadata and encrypted reasoning content |
| **JSON Mode** | Supports legacy `json_object` | Primarily uses `json_schema` |
| **Conversation State** | Stateless (must pass all history) | Supports `conversation` and `previousResponseId` |

Sources: [packages/openai/src/chat/openai-chat-language-model.ts:65-93](), [packages/openai/src/responses/openai-responses-language-model.ts:1-204]()

---

# Page: Anthropic Provider

# Anthropic Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/05-anthropic.mdx](content/providers/01-ai-sdk-providers/05-anthropic.mdx)
- [packages/amazon-bedrock/src/anthropic/amazon-bedrock-anthropic-structured-output.test.ts](packages/amazon-bedrock/src/anthropic/amazon-bedrock-anthropic-structured-output.test.ts)
- [packages/anthropic/src/__snapshots__/anthropic-language-model.test.ts.snap](packages/anthropic/src/__snapshots__/anthropic-language-model.test.ts.snap)
- [packages/anthropic/src/anthropic-api.ts](packages/anthropic/src/anthropic-api.ts)
- [packages/anthropic/src/anthropic-batch.test.ts](packages/anthropic/src/anthropic-batch.test.ts)
- [packages/anthropic/src/anthropic-batch.ts](packages/anthropic/src/anthropic-batch.ts)
- [packages/anthropic/src/anthropic-forced-tool-structured-output.test.ts](packages/anthropic/src/anthropic-forced-tool-structured-output.test.ts)
- [packages/anthropic/src/anthropic-language-model-options.ts](packages/anthropic/src/anthropic-language-model-options.ts)
- [packages/anthropic/src/anthropic-language-model.test.ts](packages/anthropic/src/anthropic-language-model.test.ts)
- [packages/anthropic/src/anthropic-language-model.ts](packages/anthropic/src/anthropic-language-model.ts)
- [packages/anthropic/src/anthropic-prepare-tools.test.ts](packages/anthropic/src/anthropic-prepare-tools.test.ts)
- [packages/anthropic/src/anthropic-prepare-tools.ts](packages/anthropic/src/anthropic-prepare-tools.ts)
- [packages/anthropic/src/anthropic-tools.ts](packages/anthropic/src/anthropic-tools.ts)
- [packages/anthropic/src/convert-to-anthropic-prompt.test.ts](packages/anthropic/src/convert-to-anthropic-prompt.test.ts)
- [packages/anthropic/src/convert-to-anthropic-prompt.ts](packages/anthropic/src/convert-to-anthropic-prompt.ts)
- [packages/anthropic/src/has-circular-schema-reference.test.ts](packages/anthropic/src/has-circular-schema-reference.test.ts)
- [packages/anthropic/src/has-circular-schema-reference.ts](packages/anthropic/src/has-circular-schema-reference.ts)
- [packages/anthropic/src/sanitize-json-schema.test.ts](packages/anthropic/src/sanitize-json-schema.test.ts)
- [packages/anthropic/src/sanitize-json-schema.ts](packages/anthropic/src/sanitize-json-schema.ts)
- [packages/anthropic/src/supports-native-structured-output-schema.test.ts](packages/anthropic/src/supports-native-structured-output-schema.test.ts)
- [packages/anthropic/src/supports-native-structured-output-schema.ts](packages/anthropic/src/supports-native-structured-output-schema.ts)
- [packages/gateway/src/gateway-batch.test.ts](packages/gateway/src/gateway-batch.test.ts)
- [packages/gateway/src/gateway-batch.ts](packages/gateway/src/gateway-batch.ts)
- [packages/google-vertex/src/anthropic/google-vertex-anthropic-structured-output.test.ts](packages/google-vertex/src/anthropic/google-vertex-anthropic-structured-output.test.ts)
- [packages/google/src/google-batch.test.ts](packages/google/src/google-batch.test.ts)
- [packages/google/src/google-batch.ts](packages/google/src/google-batch.ts)

</details>



The Anthropic provider (`@ai-sdk/anthropic`) integrates Anthropic's Claude models into the AI SDK through the Messages API. It implements the `LanguageModelV4` specification (`AnthropicLanguageModel`) with support for advanced features including extended thinking (reasoning), prompt caching, provider-defined tools, context management, and asynchronous text batches [content/providers/01-ai-sdk-providers/05-anthropic.mdx:8-9](), [packages/anthropic/src/anthropic-language-model.ts:219-221]().

---

## Provider Architecture

The Anthropic provider is initialized via `createAnthropic`, which configures authentication headers, custom `baseURL`, fetch overrides, and default settings [content/providers/01-ai-sdk-providers/05-anthropic.mdx:24-32](). The core runtime logic is encapsulated within `AnthropicLanguageModel`, which handles requests, payload transformations, and stream parsing [packages/anthropic/src/anthropic-language-model.ts:219-230]().

Title: "Provider Initialization and Architecture Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N_Config["UserConfig<br/>baseURL, apiKey, headers"]
    end

    subgraph "CodeEntitySpace"
        E_Factory["createAnthropic()<br/>anthropic-provider.ts"]
        E_Model["AnthropicLanguageModel<br/>anthropic-language-model.ts"]
        E_Config["AnthropicLanguageModelConfig<br/>anthropic-language-model.ts"]
        E_Generate["doGenerate() / doStream()"]
    end

    N_Config -.-> E_Factory
    E_Factory -->|"instantiates"| E_Model
    E_Model --> E_Config
    E_Model --> E_Generate
```

Sources: [content/providers/01-ai-sdk-providers/05-anthropic.mdx:24-63](), [packages/anthropic/src/anthropic-language-model.ts:198-230]()

### Configuration Parameters

The provider supports the following initialization options:
- `baseURL`: Overrides the default endpoint (`https://api.anthropic.com/v1`) [content/providers/01-ai-sdk-providers/05-anthropic.mdx:36-39]().
- `apiKey`: Sent via the `x-api-key` header (defaults to `ANTHROPIC_API_KEY`) [content/providers/01-ai-sdk-providers/05-anthropic.mdx:41-45]().
- `authToken`: Sent via the `Authorization: Bearer` header (defaults to `ANTHROPIC_AUTH_TOKEN`) [content/providers/01-ai-sdk-providers/05-anthropic.mdx:47-51]().
- `headers`: Custom headers merged into API requests [content/providers/01-ai-sdk-providers/05-anthropic.mdx:53-55]().
- `fetch`: Custom fetch implementation for mocking or proxies [content/providers/01-ai-sdk-providers/05-anthropic.mdx:57-62]().

Sources: [content/providers/01-ai-sdk-providers/05-anthropic.mdx:34-63](), [packages/anthropic/src/anthropic-language-model.ts:203-217]()

---

## Model Catalog and Capabilities

Models are referenced via `anthropic(modelId)` or helpers like `anthropic.chat()`, `anthropic.messages()`, and `anthropic.languageModel()` [content/providers/01-ai-sdk-providers/05-anthropic.mdx:70-79](). Supported models span the Claude 3, 3.5, 4, and 5 generations (`AnthropicModelId`) [packages/anthropic/src/anthropic-language-model-options.ts:4-26]().

Provider options available per request include:
- `disableParallelToolUse`: Restricts the model to a single tool call per turn [content/providers/01-ai-sdk-providers/05-anthropic.mdx:98-102]().
- `sendReasoning`: Controls whether reasoning content is included in outgoing payloads [content/providers/01-ai-sdk-providers/05-anthropic.mdx:104-109]().
- `effort`: Sets reasoning depth (`"low" | "medium" | "high" | "xhigh" | "max"`) [content/providers/01-ai-sdk-providers/05-anthropic.mdx:111-113]().
- `thinking`: Fine-grained configuration for extended thinking [content/providers/01-ai-sdk-providers/05-anthropic.mdx:127-129]().
- `structuredOutputMode`: Controls JSON generation strategy (`"outputFormat" | "jsonTool" | "auto"`) [content/providers/01-ai-sdk-providers/05-anthropic.mdx:135-140]().

Sources: [content/providers/01-ai-sdk-providers/05-anthropic.mdx:64-146](), [packages/anthropic/src/anthropic-language-model-options.ts:4-140]()

---

## Request Flow and Message Conversion

When `doGenerate` or `doStream` is invoked, the model prepares tools via `prepareTools` and maps prompt messages via `convertToAnthropicPrompt` [packages/anthropic/src/anthropic-language-model.ts:223-350]().

Title: "Request Conversion and Execution Flow"
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Model as "AnthropicLanguageModel"
    participant Tools as "prepareTools()"
    participant Prompt as "convertToAnthropicPrompt()"
    participant API as "Anthropic API Endpoint"

    App->>Model: "generateText({ prompt, tools })"
    Model->>Tools: "prepareTools({ tools, toolChoice })"
    Tools-->>Model: "{ tools, toolChoice, betas }"
    Model->>Prompt: "convertToAnthropicPrompt({ prompt, sendReasoning })"
    Prompt-->>Model: "{ prompt, betas }"
    Model->>API: "POST /v1/messages (with beta headers)"
    API-->>Model: "JSON Response / EventStream"
    Model-->>App: "LanguageModelV4GenerateResult"
```

Sources: [packages/anthropic/src/anthropic-language-model.ts:223-350](), [packages/anthropic/src/anthropic-prepare-tools.ts:26-60](), [packages/anthropic/src/convert-to-anthropic-prompt.ts:78-93]()

### Prompt Conversion Mechanics
`convertToAnthropicPrompt` groups conversation blocks, extracts top-level system messages, and serializes inline mid-conversation system instructions, tool additions/removals, and document/image blocks [packages/anthropic/src/convert-to-anthropic-prompt.ts:78-203](). Required feature flags (`anthropic-beta` headers) are accumulated in a `Set<string>` and passed as request headers [packages/anthropic/src/convert-to-anthropic-prompt.ts:94-94]().

Sources: [packages/anthropic/src/convert-to-anthropic-prompt.ts:78-140](), [packages/anthropic/src/convert-to-anthropic-prompt.test.ts:54-162]()

---

## Extended Thinking and Reasoning

Anthropic's extended thinking capability allows models to generate internal reasoning blocks before returning final output [packages/anthropic/src/anthropic-language-model-options.ts:143-146]().

- **Configuration**: Activated via `thinking: { type: 'enabled', budgetTokens }` or `thinking: { type: 'adaptive' }` [packages/anthropic/src/anthropic-language-model-options.ts:147-174]().
- **Token Budget Adjustment**: Enabling thinking automatically adjusts `max_tokens` by adding the specified `budgetTokens` [packages/anthropic/src/anthropic-language-model.test.ts:67-103]().
- **Parameter Validation**: Sampling parameters such as `temperature`, `topP`, and `topK` are incompatible with thinking and trigger validation warnings when supplied simultaneously [packages/anthropic/src/anthropic-language-model.test.ts:105-123]().

Sources: [packages/anthropic/src/anthropic-language-model.test.ts:66-124](), [packages/anthropic/src/anthropic-language-model-options.ts:143-186]()

---

## Provider-Defined Tools

The provider exposes server-side and specialized capabilities via `anthropicTools` [packages/anthropic/src/anthropic-tools.ts:24-210](). These tools are prepared in `prepareTools` and map to specific Anthropic tool types and beta headers [packages/anthropic/src/anthropic-prepare-tools.ts:134-181]().

| Tool Identifier | SDK Reference | Beta Header / Requirement |
|-----------------|---------------|--------------------------|
| Web Search | `anthropicTools.web_search_20260318` | `web-search` |
| Web Fetch | `anthropicTools.web_fetch_20260318` | `web-fetch` |
| Code Execution | `anthropicTools.code_execution_20260120` | `code-execution` |
| Computer Use | `anthropicTools.computer_20251124` | `computer-use-2025-11-24` |
| Advisor Model | `anthropicTools.advisor_20260301` | `advisor-tool-2026-03-01` |

Sources: [packages/anthropic/src/anthropic-tools.ts:1-210](), [packages/anthropic/src/anthropic-prepare-tools.ts:134-181]()

---

## Cache Control

Prompt caching is supported through ephemeral cache breakpoints (`cache_control: { type: 'ephemeral' }`) [packages/anthropic/src/anthropic-api.ts:19-22]().

- **Validation**: The `CacheControlValidator` ensures cache breakpoints are placed correctly across system messages, user message parts, and tool definitions [packages/anthropic/src/anthropic-language-model.ts:70-70](), [packages/anthropic/src/anthropic-prepare-tools.ts:38-80]().
- **Cost Reduction**: Caching large reference documents or system prompts significantly reduces latency and token billing for repeated interactions.

Sources: [packages/anthropic/src/anthropic-language-model.ts:70-70](), [packages/anthropic/src/anthropic-prepare-tools.ts:76-80](), [packages/anthropic/src/convert-to-anthropic-prompt.ts:174-177]()

---

## Text Batches and Context Management

Anthropic models support asynchronous batch processing via the Message Batches API [content/providers/01-ai-sdk-providers/05-anthropic.mdx:153-156](). In addition, execution metadata records detailed usage iterations, compaction events, and container sessions [packages/anthropic/src/anthropic-message-metadata.ts:18-214]().

- **Message Batches API**: Enables bulk asynchronous evaluation with results retrieved via persistence and polling helpers [content/providers/01-ai-sdk-providers/05-anthropic.mdx:153-156]().
- **Context Management Metadata**: The `contextManagement` response object tracks applied edits such as `clear_tool_uses_20250919`, `clear_thinking_20251015`, and `compact_20260112` [packages/anthropic/src/anthropic-message-metadata.ts:153-214]().

Sources: [content/providers/01-ai-sdk-providers/05-anthropic.mdx:147-170](), [packages/anthropic/src/anthropic-message-metadata.ts:18-214]()

---

## Streaming and Structured Output

- **Tool Streaming**: Enabled by default (`toolStreaming: true`), mapping to `eager_input_streaming` on function tools for low-latency tool argument parsing [content/providers/01-ai-sdk-providers/05-anthropic.mdx:131-134](), [packages/anthropic/src/anthropic-prepare-tools.ts:51-89]().
- **Structured Output Generation**: Managed via `structuredOutputMode` (`"outputFormat" | "jsonTool" | "auto"`), using native `output_format` parameters when supported or falling back to a synthetic JSON tool [content/providers/01-ai-sdk-providers/05-anthropic.mdx:135-140](), [packages/anthropic/src/anthropic-language-model-options.ts:133-140]().

Sources: [content/providers/01-ai-sdk-providers/05-anthropic.mdx:131-141](), [packages/anthropic/src/anthropic-prepare-tools.ts:123-125](), [packages/anthropic/src/anthropic-language-model-options.ts:133-140]()

---

# Page: Google AI Providers (Generative AI and Vertex AI)

# Google AI Providers (Generative AI and Vertex AI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/35-image-generation.mdx](content/docs/03-ai-sdk-core/35-image-generation.mdx)
- [content/docs/07-reference/01-ai-sdk-core/10-generate-image.mdx](content/docs/07-reference/01-ai-sdk-core/10-generate-image.mdx)
- [content/providers/01-ai-sdk-providers/15-google.mdx](content/providers/01-ai-sdk-providers/15-google.mdx)
- [content/providers/01-ai-sdk-providers/16-google-vertex.mdx](content/providers/01-ai-sdk-providers/16-google-vertex.mdx)
- [examples/ai-functions/src/e2e/google-vertex.test.ts](examples/ai-functions/src/e2e/google-vertex.test.ts)
- [examples/ai-functions/src/e2e/google.test.ts](examples/ai-functions/src/e2e/google.test.ts)
- [examples/ai-functions/src/generate-text/google/forward-compatible-model-defaults.ts](examples/ai-functions/src/generate-text/google/forward-compatible-model-defaults.ts)
- [examples/ai-functions/src/generate-text/google/video-metadata.ts](examples/ai-functions/src/generate-text/google/video-metadata.ts)
- [examples/ai-functions/src/stream-text/google/audio-output.ts](examples/ai-functions/src/stream-text/google/audio-output.ts)
- [examples/ai-functions/src/stream-text/google/video-metadata.ts](examples/ai-functions/src/stream-text/google/video-metadata.ts)
- [packages/amazon-bedrock/src/__snapshots__/amazon-bedrock-chat-language-model.test.ts.snap](packages/amazon-bedrock/src/__snapshots__/amazon-bedrock-chat-language-model.test.ts.snap)
- [packages/amazon-bedrock/src/amazon-bedrock-usage-raw.test.ts](packages/amazon-bedrock/src/amazon-bedrock-usage-raw.test.ts)
- [packages/amazon-bedrock/src/convert-amazon-bedrock-usage.ts](packages/amazon-bedrock/src/convert-amazon-bedrock-usage.ts)
- [packages/google-vertex/src/google-vertex-embedding-model.test.ts](packages/google-vertex/src/google-vertex-embedding-model.test.ts)
- [packages/google-vertex/src/google-vertex-embedding-model.ts](packages/google-vertex/src/google-vertex-embedding-model.ts)
- [packages/google-vertex/src/google-vertex-image-model.test.ts](packages/google-vertex/src/google-vertex-image-model.test.ts)
- [packages/google-vertex/src/google-vertex-image-model.ts](packages/google-vertex/src/google-vertex-image-model.ts)
- [packages/google-vertex/src/google-vertex-image-settings.ts](packages/google-vertex/src/google-vertex-image-settings.ts)
- [packages/google-vertex/src/google-vertex-options.ts](packages/google-vertex/src/google-vertex-options.ts)
- [packages/google-vertex/src/google-vertex-provider.test.ts](packages/google-vertex/src/google-vertex-provider.test.ts)
- [packages/google-vertex/src/google-vertex-provider.ts](packages/google-vertex/src/google-vertex-provider.ts)
- [packages/google-vertex/src/google-vertex-tools.ts](packages/google-vertex/src/google-vertex-tools.ts)
- [packages/google/src/__fixtures__/google-429-retry-info.json](packages/google/src/__fixtures__/google-429-retry-info.json)
- [packages/google/src/convert-google-usage.test.ts](packages/google/src/convert-google-usage.test.ts)
- [packages/google/src/convert-google-usage.ts](packages/google/src/convert-google-usage.ts)
- [packages/google/src/convert-to-google-messages.test.ts](packages/google/src/convert-to-google-messages.test.ts)
- [packages/google/src/convert-to-google-messages.ts](packages/google/src/convert-to-google-messages.ts)
- [packages/google/src/google-error.test.ts](packages/google/src/google-error.test.ts)
- [packages/google/src/google-error.ts](packages/google/src/google-error.ts)
- [packages/google/src/google-image-model.test.ts](packages/google/src/google-image-model.test.ts)
- [packages/google/src/google-image-model.ts](packages/google/src/google-image-model.ts)
- [packages/google/src/google-image-settings.ts](packages/google/src/google-image-settings.ts)
- [packages/google/src/google-language-model-options.ts](packages/google/src/google-language-model-options.ts)
- [packages/google/src/google-language-model.test.ts](packages/google/src/google-language-model.test.ts)
- [packages/google/src/google-language-model.ts](packages/google/src/google-language-model.ts)
- [packages/google/src/google-model-capabilities.test.ts](packages/google/src/google-model-capabilities.test.ts)
- [packages/google/src/google-model-capabilities.ts](packages/google/src/google-model-capabilities.ts)
- [packages/google/src/google-model-catalog.ts](packages/google/src/google-model-catalog.ts)
- [packages/google/src/google-prepare-tools.test.ts](packages/google/src/google-prepare-tools.test.ts)
- [packages/google/src/google-prepare-tools.ts](packages/google/src/google-prepare-tools.ts)
- [packages/google/src/google-prompt.ts](packages/google/src/google-prompt.ts)
- [packages/google/src/google-tools.ts](packages/google/src/google-tools.ts)
- [packages/google/src/index.ts](packages/google/src/index.ts)
- [packages/google/src/interactions/convert-google-interactions-usage.ts](packages/google/src/interactions/convert-google-interactions-usage.ts)
- [packages/google/src/interactions/google-interactions-language-model-options.ts](packages/google/src/interactions/google-interactions-language-model-options.ts)
- [packages/mistral/src/mistral-embedding-model.ts](packages/mistral/src/mistral-embedding-model.ts)

</details>



## Purpose and Scope

This document describes the Google provider packages (`@ai-sdk/google` and `@ai-sdk/google-vertex`) that implement support for Google's Gemini models through both the Google Generative AI API and Vertex AI. These packages provide language model support implementing the `LanguageModelV4` interface, as well as embedding, image, and transcription capabilities [content/providers/01-ai-sdk-providers/15-google.mdx:6-10](), [content/providers/01-ai-sdk-providers/16-google-vertex.mdx:6-9]().

The document covers the `GoogleLanguageModel` class implementation, the Interactions API (`GoogleInteractionsLanguageModel`), supported model IDs, provider-specific options (thinking configuration, safety settings, service tiers), provider-defined tools (Google Search, Google Maps, URL Context, File Search, Code Execution, Vertex RAG Store), grounding metadata extraction, and the architectural differences between Google AI and Vertex AI provider configurations [packages/google/src/google-language-model.ts:107-134](), [packages/google/src/google-prepare-tools.ts:20-50](), [packages/google/src/google-language-model.test.ts:120-137]().

Sources: [content/providers/01-ai-sdk-providers/15-google.mdx:6-10](), [content/providers/01-ai-sdk-providers/16-google-vertex.mdx:6-9](), [packages/google/src/google-language-model.ts:107-134](), [packages/google/src/google-prepare-tools.ts:20-50](), [packages/google/src/google-language-model.test.ts:120-137]()

---

## Core Architecture & `GoogleLanguageModel`

### Class Structure and Initialization

The `GoogleLanguageModel` class serves as the primary implementation of the `LanguageModelV4` interface for both Google Generative AI and Vertex AI APIs [packages/google/src/google-language-model.ts:107-134](). This class handles message conversion, request construction, streaming, and response parsing for Gemini models [packages/google/src/google-language-model.ts:143-224]().

**Diagram: Google AI Provider Class Hierarchy to Code Entities**
This diagram bridges the natural language concept of Google model integration to the specific TypeScript classes and factory functions in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GoogleAIProvider["Google AI / Vertex Provider"]
        GeminiModel["Gemini Model Instance"]
    end

    subgraph "CodeEntitySpace"
        createGoogle["createGoogle() in packages/google/src/google-provider.ts"]
        createGoogleVertex["createGoogleVertex() in packages/google-vertex/src/google-vertex-provider.ts"]
        GoogleLanguageModel["GoogleLanguageModel in packages/google/src/google-language-model.ts"]
        GoogleVertexEmbeddingModel["GoogleVertexEmbeddingModel in packages/google-vertex/src/google-vertex-embedding-model.ts"]
    end

    GoogleAIProvider --> createGoogle
    GoogleAIProvider --> createGoogleVertex
    GeminiModel --> GoogleLanguageModel
    createGoogle --> GoogleLanguageModel
    createGoogleVertex --> GoogleLanguageModel
    createGoogleVertex --> GoogleVertexEmbeddingModel
```

Sources: [packages/google/src/google-language-model.ts:107-134](), [packages/google-vertex/src/google-vertex-provider.ts:21-35](), [packages/google-vertex/src/google-vertex-embedding-model.ts:25-63]()

The class constructor accepts a model ID and configuration object [packages/google/src/google-language-model.ts:129-133](). The configuration differs between Google AI and Vertex AI based on the `provider` field:

| Configuration Field | Type | Purpose |
|-------------------|------|---------|
| `provider` | `string` | Provider identifier (e.g., `"google"`, `"google.vertex.chat"`) [packages/google/src/google-language-model.ts:86-105]() |
| `baseURL` | `string` | API endpoint base URL [packages/google/src/google-language-model.ts:86-105]() |
| `headers` | `Resolvable<Record<string, string | undefined>>` | Request headers (can be async/function) [packages/google/src/google-language-model.ts:86-105]() |
| `fetch` | `FetchFunction` | Custom fetch implementation [packages/google/src/google-language-model.ts:86-105]() |
| `generateId` | `() => string` | ID generator for tool calls and sources [packages/google/src/google-language-model.ts:86-105]() |

Sources: [packages/google/src/google-language-model.ts:86-105]()

### Request Flow Architecture

**Diagram: Language Model Request Pipeline**

```mermaid
graph LR
    subgraph "Input_Processing"
        LanguageModelV4CallOptions["LanguageModelV4CallOptions<br/>prompt, tools, providerOptions"]
        parseProviderOptions["parseProviderOptions()<br/>extract google options"]
    end

    subgraph "Message_Conversion"
        convertToGoogleMessages_func["convertToGoogleMessages()<br/>contents, systemInstruction"]
    end

    subgraph "Tool_Preparation"
        prepareTools_func["prepareTools()<br/>functionDeclarations, googleTools"]
    end

    subgraph "Request_Execution"
        postJsonToApi["postJsonToApi()<br/>generateContent / streamGenerateContent"]
    end

    LanguageModelV4CallOptions --> parseProviderOptions
    parseProviderOptions --> convertToGoogleMessages_func
    LanguageModelV4CallOptions --> prepareTools_func
    convertToGoogleMessages_func --> postJsonToApi
    prepareTools_func --> postJsonToApi
```

Sources: [packages/google/src/google-language-model.ts:143-224](), [packages/google/src/google-prepare-tools.ts:20-50]()

Sources: [packages/google/src/google-language-model.ts:107-224](), [packages/google/src/google-prepare-tools.ts:20-50]()

---

## Interactions API & Advanced Generation

### GoogleInteractionsLanguageModel

In addition to standard text generation via `GoogleLanguageModel`, the Google provider implements the Interactions API through specialized model wrappers that route requests through the Google Interactions API endpoint, supporting advanced agentic video generation, structured outputs, and complex multi-modal workflows [content/providers/01-ai-sdk-providers/15-google.mdx:56-59]().

**Diagram: Interactions API Pipeline**

```mermaid
graph LR
    subgraph "Interactions_Input"
        CallOptions["LanguageModelV4CallOptions"]
        convertToGoogleInteractionsInput["convertToGoogleInteractionsInput()"]
    end

    subgraph "API_Communication"
        googleInteractionsApi["googleInteractionsApi()"]
        buildGoogleInteractionsStreamTransform["buildGoogleInteractionsStreamTransform()"]
    end

    subgraph "Output_Parsing"
        parseGoogleInteractionsOutputs["parseGoogleInteractionsOutputs()"]
    end

    CallOptions --> convertToGoogleInteractionsInput
    convertToGoogleInteractionsInput --> googleInteractionsApi
    googleInteractionsApi --> buildGoogleInteractionsStreamTransform
    buildGoogleInteractionsStreamTransform --> parseGoogleInteractionsOutputs
```

Sources: [content/providers/01-ai-sdk-providers/15-google.mdx:56-59]()

---

## Vertex AI Implementation & Embeddings

### Vertex AI Configuration & Authentication

The `@ai-sdk/google-vertex` package provides specialized support for Google Cloud Vertex AI infrastructure [content/providers/01-ai-sdk-providers/16-google-vertex.mdx:6-9](). 
- **Node.js**: Utilizes `google-auth-library` to handle Service Accounts, Application Default Credentials (ADC), and custom private keys [content/providers/01-ai-sdk-providers/16-google-vertex.mdx:111-128]().
- **Edge**: Operates via lightweight Edge runtime configurations using environment keys or API keys [content/providers/01-ai-sdk-providers/16-google-vertex.mdx:70-76]().

### Vertex Embedding Models

Vertex AI includes specialized implementations for embeddings via `GoogleVertexEmbeddingModel` (`[packages/google-vertex/src/google-vertex-embedding-model.ts:25-191]()`):
- **Batch Embedding**: Implements `doEmbed` calling the `:predict` endpoint (supporting batch requests up to 250 values) [packages/google-vertex/src/google-vertex-embedding-model.ts:52-54](), [packages/google-vertex/src/google-vertex-embedding-model.ts:148-190]().
- **Gemini Embedding**: Uses embedding prediction endpoints (`:embedContent`) for single-value vector generation [packages/google-vertex/src/google-vertex-embedding-model.ts:52-54](), [packages/google-vertex/src/google-vertex-embedding-model.ts:111-146]().

**Diagram: Vertex Embedding Request Code Flow**

```mermaid
graph TB
    subgraph "Embedding_Execution"
        doEmbed["GoogleVertexEmbeddingModel.doEmbed()"]
        parseProviderOptions["parseProviderOptions()<br/>extract googleVertex / vertex options"]
        postJsonToApi["postJsonToApi()<br/>predict or embedContent endpoint"]
    end

    doEmbed --> parseProviderOptions
    parseProviderOptions --> postJsonToApi
```

Sources: [packages/google-vertex/src/google-vertex-embedding-model.ts:25-190](), [packages/google-vertex/src/google-vertex-provider.ts:21-53]()

Sources: [content/providers/01-ai-sdk-providers/16-google-vertex.mdx:6-128](), [packages/google-vertex/src/google-vertex-embedding-model.ts:25-190](), [packages/google-vertex/src/google-vertex-provider.ts:21-53]()

---

## Provider-Defined Tools & Grounding Metadata

### Tool Preparation (`prepareTools`)

The `prepareTools` function (`[packages/google/src/google-prepare-tools.ts:20-50]`) maps standard AI SDK tools and provider-defined tools into Google API tool structures.

| Tool ID | Tool Name | Supported Models | Purpose |
|---------|-----------|------------------|---------|
| `google.google_search` | `googleSearch` | Gemini 2.0+ | Real-time web search grounding [packages/google/src/google-prepare-tools.ts:80-90]() |
| `google.enterprise_web_search` | `enterpriseWebSearch` | Gemini 2.0+ | Enterprise web search grounding [packages/google/src/google-prepare-tools.ts:91-101]() |
| `google.google_maps` | `googleMaps` | Gemini 2.0+ | Location-based grounding with Maps data [packages/google/src/google-prepare-tools.ts:159-170]() |
| `google.url_context` | `urlContext` | Gemini 2.0+ | Direct URL content retrieval [packages/google/src/google-prepare-tools.ts:102-113]() |
| `google.file_search` | `fileSearch` | Gemini 2.5, 3 | RAG from File Search stores [packages/google/src/google-prepare-tools.ts:126-137]() |
| `google.code_execution` | `codeExecution` | Gemini 2.0+ | Python code generation and execution [packages/google/src/google-prepare-tools.ts:114-125]() |
| `google.vertex_rag_store`| `vertex_rag_store`| Gemini 2.0+ (Vertex) | RAG from Vertex RAG Engine corpus [packages/google/src/google-prepare-tools.ts:138-158]() |

Sources: [packages/google/src/google-prepare-tools.ts:79-178]()

### Grounding Metadata

When grounding tools execute, models return rich metadata including search queries, chunks, and support confidence scores [packages/google/src/google-language-model.test.ts:163-195](). These are validated in tests via `getGroundingMetadataSchema()` and `getUrlContextMetadataSchema()` (`[packages/google/src/google-language-model.test.ts:14-17]()`).

Sources: [packages/google/src/google-prepare-tools.ts:79-178](), [packages/google/src/google-language-model.test.ts:14-17](), [packages/google/src/google-language-model.test.ts:163-195]()

---

## Thinking Models & Provider Options

### Thinking Configuration

Google Gemini models support internal reasoning configurations passed via `providerOptions.google` or `providerOptions.googleVertex` [content/providers/01-ai-sdk-providers/15-google.mdx:166-187]():

| Field | Type | Description |
|-------|------|-------------|
| `thinkingBudget` | `number` | Guidance on the number of thinking tokens (Gemini 2.5) |
| `thinkingLevel` | `'minimal' \| 'low' \| 'medium' \| 'high'` | Controls thinking depth for Gemini 3 models |
| `includeThoughts` | `boolean` | If true, returns synthesized versions of the model's raw thoughts |

Sources: [content/providers/01-ai-sdk-providers/15-google.mdx:166-192](), [packages/google/src/google-language-model.ts:143-201]()

---

# Page: Azure OpenAI Provider

# Azure OpenAI Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/00-guides/19-openai-responses.mdx](content/cookbook/00-guides/19-openai-responses.mdx)
- [content/providers/01-ai-sdk-providers/04-azure.mdx](content/providers/01-ai-sdk-providers/04-azure.mdx)
- [examples/ai-functions/src/generate-text/azure/model-id.ts](examples/ai-functions/src/generate-text/azure/model-id.ts)
- [examples/ai-functions/src/generate-text/azure/responses-provider-metadata-source-document-part.ts](examples/ai-functions/src/generate-text/azure/responses-provider-metadata-source-document-part.ts)
- [examples/ai-functions/src/generate-text/azure/responses-provider-metadata-text-part.ts](examples/ai-functions/src/generate-text/azure/responses-provider-metadata-text-part.ts)
- [examples/ai-functions/src/generate-text/azure/responses-tool-search.ts](examples/ai-functions/src/generate-text/azure/responses-tool-search.ts)
- [examples/ai-functions/src/generate-text/azure/responses-web-search.ts](examples/ai-functions/src/generate-text/azure/responses-web-search.ts)
- [examples/ai-functions/src/lib/codex-acp-handoff.ts](examples/ai-functions/src/lib/codex-acp-handoff.ts)
- [examples/ai-functions/src/stream-text/azure/model-id.ts](examples/ai-functions/src/stream-text/azure/model-id.ts)
- [examples/ai-functions/src/stream-text/azure/responses-web-search.ts](examples/ai-functions/src/stream-text/azure/responses-web-search.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-provider.test.ts](packages/amazon-bedrock/src/amazon-bedrock-provider.test.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-provider.ts](packages/amazon-bedrock/src/amazon-bedrock-provider.ts)
- [packages/amazon-bedrock/src/index.ts](packages/amazon-bedrock/src/index.ts)
- [packages/azure/src/azure-model-id.test.ts](packages/azure/src/azure-model-id.test.ts)
- [packages/azure/src/azure-openai-provider.test.ts](packages/azure/src/azure-openai-provider.test.ts)
- [packages/azure/src/azure-openai-provider.ts](packages/azure/src/azure-openai-provider.ts)
- [packages/azure/src/azure-openai-tools.test-d.ts](packages/azure/src/azure-openai-tools.test-d.ts)
- [packages/azure/src/azure-openai-tools.ts](packages/azure/src/azure-openai-tools.ts)
- [packages/azure/src/index.ts](packages/azure/src/index.ts)
- [packages/openai/src/completion/openai-completion-language-model.ts](packages/openai/src/completion/openai-completion-language-model.ts)
- [packages/openai/src/internal/index.ts](packages/openai/src/internal/index.ts)
- [packages/openai/src/openai-config.ts](packages/openai/src/openai-config.ts)

</details>



The `@ai-sdk/azure` package provides an AI SDK provider implementation for the [Azure OpenAI Service](https://azure.microsoft.com/en-us/products/ai-services/openai-service). It acts as an extension and adapter over the internal model classes of `@ai-sdk/openai`, configuring them for Azure-specific endpoint routing, API versioning, Microsoft Entra ID authentication, and Azure deployment conventions.

---

## 1. Package Overview and Scope

The Azure OpenAI provider handles the translation between AI SDK request parameters and Azure OpenAI REST endpoints. It supports text generation, chat completion, structured output, embeddings, image generation, audio transcription, and speech synthesis by delegating execution to the OpenAI provider core while customizing authentication headers and base URL composition.

Sources: [packages/azure/src/azure-openai-provider.ts:1-29](), [content/providers/01-ai-sdk-providers/04-azure.mdx:6-15]()

---

## 2. Architecture and Delegation Model

The Azure provider conforms to the `ProviderV4` specification (`[packages/azure/src/azure-openai-provider.ts:66]()`). Rather than implementing raw protocol handlers, `createAzure` instantiates underlying classes from `@ai-sdk/openai/internal` (`[packages/azure/src/azure-openai-provider.ts:1-10]`), overriding URL resolution, header injection, and provider identity strings (`'azure.responses'`, `'azure.chat'`, `'azure.deepseek'`, etc.).

### Diagram: Azure Provider Implementation Structure (Code Entity Space)

Title: "AzureOpenAIProvider Delegation Architecture"
```mermaid
graph TD
  UserApp["User Application"] --> createAzure["createAzure(options: AzureOpenAIProviderSettings)"]
  createAzure --> AzureProv["AzureOpenAIProvider\n(azure-openai-provider.ts)"]
  
  AzureProv -->|responses| ResponsesModel["OpenAIResponsesLanguageModel\n(openai-responses-language-model.ts)"]
  AzureProv -->|chat| ChatModel["OpenAIChatLanguageModel\n(openai-chat-language-model.ts)"]
  AzureProv -->|deepseek| DeepSeekModel["DeepSeekChatLanguageModel\n(deepseek-chat-language-model.ts)"]
  AzureProv -->|embedding| EmbeddingModel["OpenAIEmbeddingModel\n(openai-embedding-model.ts)"]
  AzureProv -->|image| ImageModel["OpenAIImageModel\n(openai-image-model.ts)"]

  ResponsesModel --> OpenAIInternal["@ai-sdk/openai/internal"]
  ChatModel --> OpenAIInternal
  DeepSeekModel --> OpenAIInternal
  EmbeddingModel --> OpenAIInternal
  ImageModel --> OpenAIInternal
```

Sources: [packages/azure/src/azure-openai-provider.ts:1-10](), [packages/azure/src/azure-openai-provider.ts:66-175]()

---

## 3. Authentication and Security

The Azure provider supports two exclusive authentication mechanisms configurable via `AzureOpenAIProviderSettings` (`[packages/azure/src/azure-openai-provider.ts:177-214]`):

1. **API Key Authentication**: Loaded via `loadApiKey` checking explicit options or the `AZURE_API_KEY` environment variable. The key is sent using the `api-key` header (`[packages/azure/src/azure-openai-provider.test.ts:196]()`).
2. **Microsoft Entra ID (Token Provider)**: When a `tokenProvider` callback function is supplied (`[packages/azure/src/azure-openai-provider.ts:206-207]`), `createAzure` wraps the request `fetch` pipeline to automatically acquire and inject an `Authorization: Bearer <token>` header. Providing both `apiKey` and `tokenProvider` simultaneously throws an `InvalidArgumentError`.

User-Agent headers are automatically suffixed with `ai-sdk-azure/{VERSION}` (`[packages/azure/src/azure-openai-provider.test.ts:206-208]()`).

Sources: [packages/azure/src/azure-openai-provider.ts:177-234](), [packages/azure/src/azure-openai-provider.test.ts:196-212]()

---

## 4. URL Construction and API Versioning

Azure OpenAI endpoints require explicit API versioning (`api-version` query parameter) and deployment path routing. The provider computes request URLs dynamically based on `resourceName`, `baseURL`, and `apiVersion` settings (`[content/providers/01-ai-sdk-providers/04-azure.mdx:116-166]()`).

### Diagram: Azure URL Generation Flow (Code Entity Space)

Title: "Azure Endpoint URL Resolution Logic"
```mermaid
flowchart TD
  CallModel["LanguageModelV4.doGenerate() / doStream()"] --> EvalBase{"baseURL provided?"}
  EvalBase -- "No" --> ResName["Construct via resourceName:\nhttps://{resourceName}.openai.azure.com/openai"]
  EvalBase -- "Yes" --> CheckAzure{"Is Azure OpenAI Domain?\n(.openai.azure.com / services.ai.azure.com)"}
  CheckAzure -- "No" --> CustomGateway["Use baseURL as-is\n(No api-version appended)"]
  CheckAzure -- "Yes" --> CheckDeployment{"useDeploymentBasedUrls === true?"}
  ResName --> CheckDeployment
  CheckDeployment -- "Yes" --> LegacyURL["{baseURL}/deployments/{deploymentId}{path}?api-version={apiVersion}"]
  CheckDeployment -- "No" --> V1URL["{baseURL}/v1{path}?api-version={apiVersion}"]
```

Sources: [content/providers/01-ai-sdk-providers/04-azure.mdx:116-166](), [packages/azure/src/azure-openai-provider.test.ts:156-178]()

---

## 5. Model Factory Methods and Responses API Support

The `AzureOpenAIProvider` interface exposes factory methods for binding deployments to concrete AI capabilities (`[packages/azure/src/azure-openai-provider.ts:66-175]`). By default, invoking `azure(deploymentId)` or `azure.responses(deploymentId)` instantiates `OpenAIResponsesLanguageModel` configured with `fileIdPrefixes: ['assistant-']` to correctly parse Azure file references (`[packages/azure/src/azure-openai-provider.test.ts:70-78]()`).

| Method | Return Type | Target Implementation / Provider ID |
|---|---|---|
| `azure(deploymentId)` | `LanguageModelV4` | `OpenAIResponsesLanguageModel` (`azure.responses`) |
| `azure.chat(deploymentId)` | `LanguageModelV4` | `OpenAIChatLanguageModel` (`azure.chat`) |
| `azure.deepseek(deploymentId)` | `LanguageModelV4` | `DeepSeekChatLanguageModel` (`azure.deepseek`) |
| `azure.embedding(deploymentId)` | `EmbeddingModelV4` | `OpenAIEmbeddingModel` (`azure.embedding`) |
| `azure.image(deploymentId)` | `ImageModelV4` | `OpenAIImageModel` (`azure.image`) |
| `azure.transcription(deploymentId)` | `TranscriptionModelV4` | `OpenAITranscriptionModel` (`azure.transcription`) |
| `azure.speech(deploymentId)` | `SpeechModelV4` | `OpenAISpeechModel` (`azure.speech`) |

Sources: [packages/azure/src/azure-openai-provider.ts:66-175](), [packages/azure/src/azure-openai-provider.test.ts:70-78]()

---

## 6. Azure-Specific Built-in Tools

The `azure.tools` property grants access to provider-executed built-in tools compatible with the Azure OpenAI Responses API (`[packages/azure/src/azure-openai-provider.ts:174]()`). These mirror OpenAI tool abstractions adapted for Azure deployments:

- `azure.tools.codeInterpreter`: Python sandbox execution environment (`[packages/azure/src/azure-openai-tools.ts:21]()`).
- `azure.tools.fileSearch`: Vector search over uploaded Azure file stores (`[packages/azure/src/azure-openai-tools.ts:22]()`).
- `azure.tools.imageGeneration`: DALL-E image generation tool (`[packages/azure/src/azure-openai-tools.ts:23]()`).
- `azure.tools.toolSearch`: Tool discovery mechanism (`[packages/azure/src/azure-openai-tools.ts:24]()`).
- `azure.tools.webSearch`: Bing-backed web search tool (`[packages/azure/src/azure-openai-tools.ts:25]()`).
- `azure.tools.webSearchPreview`: Preview variant of web search (`[packages/azure/src/azure-openai-tools.ts:26]()`).

Sources: [packages/azure/src/azure-openai-tools.ts:10-27](), [packages/azure/src/azure-openai-provider.ts:174]()

---

# Page: OpenAI-Compatible Providers (xAI, Fireworks, Cerebras, TogetherAI, DeepInfra, DeepSeek)

# OpenAI-Compatible Providers (xAI, Fireworks, Cerebras, TogetherAI, DeepInfra, DeepSeek)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/01-xai.mdx](content/providers/01-ai-sdk-providers/01-xai.mdx)
- [content/providers/01-ai-sdk-providers/06-open-responses.mdx](content/providers/01-ai-sdk-providers/06-open-responses.mdx)
- [content/providers/01-ai-sdk-providers/11-deepinfra.mdx](content/providers/01-ai-sdk-providers/11-deepinfra.mdx)
- [content/providers/01-ai-sdk-providers/24-togetherai.mdx](content/providers/01-ai-sdk-providers/24-togetherai.mdx)
- [content/providers/01-ai-sdk-providers/26-fireworks.mdx](content/providers/01-ai-sdk-providers/26-fireworks.mdx)
- [content/providers/01-ai-sdk-providers/30-deepseek.mdx](content/providers/01-ai-sdk-providers/30-deepseek.mdx)
- [content/providers/04-openai-compatible-providers/60-synthorai.mdx](content/providers/04-openai-compatible-providers/60-synthorai.mdx)
- [content/providers/04-openai-compatible-providers/index.mdx](content/providers/04-openai-compatible-providers/index.mdx)
- [examples/ai-e2e-next/agent/xai/web-search-agent.ts](examples/ai-e2e-next/agent/xai/web-search-agent.ts)
- [examples/ai-functions/src/generate-image/xai/imagine-image-pro.ts](examples/ai-functions/src/generate-image/xai/imagine-image-pro.ts)
- [examples/ai-functions/src/generate-text/deepinfra/output-object.ts](examples/ai-functions/src/generate-text/deepinfra/output-object.ts)
- [examples/ai-functions/src/generate-text/deepseek/message-names.ts](examples/ai-functions/src/generate-text/deepseek/message-names.ts)
- [examples/ai-functions/src/generate-text/fireworks/kimi-k2-6-thinking.ts](examples/ai-functions/src/generate-text/fireworks/kimi-k2-6-thinking.ts)
- [examples/ai-functions/src/generate-text/fireworks/kimi-k2-6-tool-call.ts](examples/ai-functions/src/generate-text/fireworks/kimi-k2-6-tool-call.ts)
- [examples/ai-functions/src/generate-text/open-responses/bare-extension.ts](examples/ai-functions/src/generate-text/open-responses/bare-extension.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-file-reference.ts](examples/ai-functions/src/generate-text/openai/compatible-file-reference.ts)
- [examples/ai-functions/src/generate-text/togetherai/output-object.ts](examples/ai-functions/src/generate-text/togetherai/output-object.ts)
- [examples/ai-functions/src/stream-text/deepinfra/output-object.ts](examples/ai-functions/src/stream-text/deepinfra/output-object.ts)
- [examples/ai-functions/src/stream-text/deepseek/multi-turn-reasoning-history.ts](examples/ai-functions/src/stream-text/deepseek/multi-turn-reasoning-history.ts)
- [examples/ai-functions/src/stream-text/fireworks/error-message.ts](examples/ai-functions/src/stream-text/fireworks/error-message.ts)
- [examples/ai-functions/src/stream-text/fireworks/kimi-k2-6-thinking.ts](examples/ai-functions/src/stream-text/fireworks/kimi-k2-6-thinking.ts)
- [examples/ai-functions/src/stream-text/fireworks/kimi-k2-6-tool-call.ts](examples/ai-functions/src/stream-text/fireworks/kimi-k2-6-tool-call.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-file-reference.ts](examples/ai-functions/src/stream-text/openai/compatible-file-reference.ts)
- [examples/ai-functions/src/stream-text/togetherai/output-object.ts](examples/ai-functions/src/stream-text/togetherai/output-object.ts)
- [packages/alibaba/src/__snapshots__/alibaba-chat-language-model.test.ts.snap](packages/alibaba/src/__snapshots__/alibaba-chat-language-model.test.ts.snap)
- [packages/alibaba/src/alibaba-chat-language-model.ts](packages/alibaba/src/alibaba-chat-language-model.ts)
- [packages/cerebras/CHANGELOG.md](packages/cerebras/CHANGELOG.md)
- [packages/cerebras/package.json](packages/cerebras/package.json)
- [packages/deepinfra/CHANGELOG.md](packages/deepinfra/CHANGELOG.md)
- [packages/deepinfra/package.json](packages/deepinfra/package.json)
- [packages/deepinfra/src/deepinfra-chat-language-model.test.ts](packages/deepinfra/src/deepinfra-chat-language-model.test.ts)
- [packages/deepinfra/src/deepinfra-chat-language-model.ts](packages/deepinfra/src/deepinfra-chat-language-model.ts)
- [packages/deepinfra/src/deepinfra-image-model.test.ts](packages/deepinfra/src/deepinfra-image-model.test.ts)
- [packages/deepinfra/src/deepinfra-image-model.ts](packages/deepinfra/src/deepinfra-image-model.ts)
- [packages/deepinfra/src/deepinfra-image-settings.ts](packages/deepinfra/src/deepinfra-image-settings.ts)
- [packages/deepinfra/src/deepinfra-provider.test.ts](packages/deepinfra/src/deepinfra-provider.test.ts)
- [packages/deepinfra/src/deepinfra-provider.ts](packages/deepinfra/src/deepinfra-provider.ts)
- [packages/deepseek/src/chat/__snapshots__/deepseek-chat-language-model.test.ts.snap](packages/deepseek/src/chat/__snapshots__/deepseek-chat-language-model.test.ts.snap)
- [packages/deepseek/src/chat/convert-to-deepseek-chat-messages.test.ts](packages/deepseek/src/chat/convert-to-deepseek-chat-messages.test.ts)
- [packages/deepseek/src/chat/convert-to-deepseek-chat-messages.ts](packages/deepseek/src/chat/convert-to-deepseek-chat-messages.ts)
- [packages/deepseek/src/chat/deepseek-chat-api-types.ts](packages/deepseek/src/chat/deepseek-chat-api-types.ts)
- [packages/deepseek/src/chat/deepseek-chat-language-model-options.test-d.ts](packages/deepseek/src/chat/deepseek-chat-language-model-options.test-d.ts)
- [packages/deepseek/src/chat/deepseek-chat-language-model-options.ts](packages/deepseek/src/chat/deepseek-chat-language-model-options.ts)
- [packages/deepseek/src/chat/deepseek-chat-language-model.test.ts](packages/deepseek/src/chat/deepseek-chat-language-model.test.ts)
- [packages/deepseek/src/chat/deepseek-chat-language-model.ts](packages/deepseek/src/chat/deepseek-chat-language-model.ts)
- [packages/deepseek/src/chat/deepseek-message-provider-options.test-d.ts](packages/deepseek/src/chat/deepseek-message-provider-options.test-d.ts)
- [packages/deepseek/src/chat/deepseek-raw-usage.test.ts](packages/deepseek/src/chat/deepseek-raw-usage.test.ts)
- [packages/deepseek/src/chat/is-deepseek-v4-model.test.ts](packages/deepseek/src/chat/is-deepseek-v4-model.test.ts)
- [packages/deepseek/src/chat/is-deepseek-v4-model.ts](packages/deepseek/src/chat/is-deepseek-v4-model.ts)
- [packages/deepseek/src/deepseek-provider.test-d.ts](packages/deepseek/src/deepseek-provider.test-d.ts)
- [packages/deepseek/src/deepseek-provider.ts](packages/deepseek/src/deepseek-provider.ts)
- [packages/deepseek/src/index.ts](packages/deepseek/src/index.ts)
- [packages/fireworks/CHANGELOG.md](packages/fireworks/CHANGELOG.md)
- [packages/fireworks/package.json](packages/fireworks/package.json)
- [packages/fireworks/src/fireworks-chat-options.ts](packages/fireworks/src/fireworks-chat-options.ts)
- [packages/fireworks/src/fireworks-provider.test.ts](packages/fireworks/src/fireworks-provider.test.ts)
- [packages/fireworks/src/fireworks-provider.ts](packages/fireworks/src/fireworks-provider.ts)
- [packages/groq/src/groq-chat-language-model.test.ts](packages/groq/src/groq-chat-language-model.test.ts)
- [packages/groq/src/groq-chat-language-model.ts](packages/groq/src/groq-chat-language-model.ts)
- [packages/open-responses/src/index.ts](packages/open-responses/src/index.ts)
- [packages/open-responses/src/open-responses-extension.test-d.ts](packages/open-responses/src/open-responses-extension.test-d.ts)
- [packages/open-responses/src/open-responses-extension.test.ts](packages/open-responses/src/open-responses-extension.test.ts)
- [packages/open-responses/src/open-responses-extension.ts](packages/open-responses/src/open-responses-extension.ts)
- [packages/open-responses/src/open-responses-provider.ts](packages/open-responses/src/open-responses-provider.ts)
- [packages/open-responses/src/responses/__fixtures__/openai-reasoning-summary-text.1.chunks.txt](packages/open-responses/src/responses/__fixtures__/openai-reasoning-summary-text.1.chunks.txt)
- [packages/open-responses/src/responses/__snapshots__/open-responses-language-model.test.ts.snap](packages/open-responses/src/responses/__snapshots__/open-responses-language-model.test.ts.snap)
- [packages/open-responses/src/responses/convert-to-open-responses-input.test.ts](packages/open-responses/src/responses/convert-to-open-responses-input.test.ts)
- [packages/open-responses/src/responses/convert-to-open-responses-input.ts](packages/open-responses/src/responses/convert-to-open-responses-input.ts)
- [packages/open-responses/src/responses/open-responses-api.ts](packages/open-responses/src/responses/open-responses-api.ts)
- [packages/open-responses/src/responses/open-responses-config.ts](packages/open-responses/src/responses/open-responses-config.ts)
- [packages/open-responses/src/responses/open-responses-language-model.test.ts](packages/open-responses/src/responses/open-responses-language-model.test.ts)
- [packages/open-responses/src/responses/open-responses-language-model.ts](packages/open-responses/src/responses/open-responses-language-model.ts)
- [packages/openai-compatible/CHANGELOG.md](packages/openai-compatible/CHANGELOG.md)
- [packages/openai-compatible/package.json](packages/openai-compatible/package.json)
- [packages/openai-compatible/src/chat/convert-to-openai-compatible-chat-messages.test.ts](packages/openai-compatible/src/chat/convert-to-openai-compatible-chat-messages.test.ts)
- [packages/openai-compatible/src/chat/convert-to-openai-compatible-chat-messages.ts](packages/openai-compatible/src/chat/convert-to-openai-compatible-chat-messages.ts)
- [packages/openai-compatible/src/chat/openai-compatible-api-types.ts](packages/openai-compatible/src/chat/openai-compatible-api-types.ts)
- [packages/openai-compatible/src/chat/openai-compatible-chat-language-model.test.ts](packages/openai-compatible/src/chat/openai-compatible-chat-language-model.test.ts)
- [packages/openai-compatible/src/chat/openai-compatible-chat-language-model.ts](packages/openai-compatible/src/chat/openai-compatible-chat-language-model.ts)
- [packages/openai-compatible/src/completion/openai-compatible-completion-language-model-options.ts](packages/openai-compatible/src/completion/openai-compatible-completion-language-model-options.ts)
- [packages/openai-compatible/src/completion/openai-compatible-completion-language-model.ts](packages/openai-compatible/src/completion/openai-compatible-completion-language-model.ts)
- [packages/openai-compatible/src/embedding/openai-compatible-embedding-model-options.ts](packages/openai-compatible/src/embedding/openai-compatible-embedding-model-options.ts)
- [packages/openai-compatible/src/embedding/openai-compatible-embedding-model.test.ts](packages/openai-compatible/src/embedding/openai-compatible-embedding-model.test.ts)
- [packages/openai-compatible/src/embedding/openai-compatible-embedding-model.ts](packages/openai-compatible/src/embedding/openai-compatible-embedding-model.ts)
- [packages/openai-compatible/src/image/openai-compatible-image-model-options.ts](packages/openai-compatible/src/image/openai-compatible-image-model-options.ts)
- [packages/openai-compatible/src/image/openai-compatible-image-model.test.ts](packages/openai-compatible/src/image/openai-compatible-image-model.test.ts)
- [packages/openai-compatible/src/image/openai-compatible-image-model.ts](packages/openai-compatible/src/image/openai-compatible-image-model.ts)
- [packages/openai-compatible/src/lazy-schemas.test.ts](packages/openai-compatible/src/lazy-schemas.test.ts)
- [packages/openai/src/chat/convert-to-openai-chat-messages.test.ts](packages/openai/src/chat/convert-to-openai-chat-messages.test.ts)
- [packages/openai/src/chat/convert-to-openai-chat-messages.ts](packages/openai/src/chat/convert-to-openai-chat-messages.ts)
- [packages/provider-utils/src/response-handler.test.ts](packages/provider-utils/src/response-handler.test.ts)
- [packages/provider-utils/src/response-handler.ts](packages/provider-utils/src/response-handler.ts)
- [packages/togetherai/CHANGELOG.md](packages/togetherai/CHANGELOG.md)
- [packages/togetherai/package.json](packages/togetherai/package.json)
- [packages/togetherai/src/togetherai-chat-options.ts](packages/togetherai/src/togetherai-chat-options.ts)
- [packages/togetherai/src/togetherai-image-model.test.ts](packages/togetherai/src/togetherai-image-model.test.ts)
- [packages/togetherai/src/togetherai-image-model.ts](packages/togetherai/src/togetherai-image-model.ts)
- [packages/togetherai/src/togetherai-image-settings.ts](packages/togetherai/src/togetherai-image-settings.ts)
- [packages/togetherai/src/togetherai-provider.test.ts](packages/togetherai/src/togetherai-provider.test.ts)
- [packages/togetherai/src/togetherai-provider.ts](packages/togetherai/src/togetherai-provider.ts)
- [packages/xai/CHANGELOG.md](packages/xai/CHANGELOG.md)
- [packages/xai/package.json](packages/xai/package.json)
- [packages/xai/src/index.ts](packages/xai/src/index.ts)
- [packages/xai/src/responses/__snapshots__/xai-responses-language-model.test.ts.snap](packages/xai/src/responses/__snapshots__/xai-responses-language-model.test.ts.snap)
- [packages/xai/src/responses/convert-to-xai-responses-input.test.ts](packages/xai/src/responses/convert-to-xai-responses-input.test.ts)
- [packages/xai/src/responses/convert-to-xai-responses-input.ts](packages/xai/src/responses/convert-to-xai-responses-input.ts)
- [packages/xai/src/responses/xai-responses-api.ts](packages/xai/src/responses/xai-responses-api.ts)
- [packages/xai/src/responses/xai-responses-language-model-options.ts](packages/xai/src/responses/xai-responses-language-model-options.ts)
- [packages/xai/src/responses/xai-responses-language-model.test.ts](packages/xai/src/responses/xai-responses-language-model.test.ts)
- [packages/xai/src/responses/xai-responses-language-model.ts](packages/xai/src/responses/xai-responses-language-model.ts)
- [packages/xai/src/responses/xai-responses-prepare-tools.test.ts](packages/xai/src/responses/xai-responses-prepare-tools.test.ts)
- [packages/xai/src/responses/xai-responses-prepare-tools.ts](packages/xai/src/responses/xai-responses-prepare-tools.ts)
- [packages/xai/src/supports-reasoning-effort.ts](packages/xai/src/supports-reasoning-effort.ts)
- [packages/xai/src/tool/index.ts](packages/xai/src/tool/index.ts)
- [packages/xai/src/tool/mcp-server.ts](packages/xai/src/tool/mcp-server.ts)
- [packages/xai/src/tool/web-search.ts](packages/xai/src/tool/web-search.ts)
- [packages/xai/src/tool/x-search.test.ts](packages/xai/src/tool/x-search.test.ts)
- [packages/xai/src/tool/x-search.ts](packages/xai/src/tool/x-search.ts)
- [packages/xai/src/xai-image-model.test.ts](packages/xai/src/xai-image-model.test.ts)
- [packages/xai/src/xai-image-model.ts](packages/xai/src/xai-image-model.ts)
- [packages/xai/src/xai-image-settings.ts](packages/xai/src/xai-image-settings.ts)
- [packages/xai/src/xai-model-catalog.ts](packages/xai/src/xai-model-catalog.ts)
- [packages/xai/src/xai-provider.test.ts](packages/xai/src/xai-provider.test.ts)
- [packages/xai/src/xai-provider.ts](packages/xai/src/xai-provider.ts)
- [packages/xai/src/xai-speech-model.ts](packages/xai/src/xai-speech-model.ts)
- [packages/xai/src/xai-transcription-model.ts](packages/xai/src/xai-transcription-model.ts)

</details>



## Purpose and Scope

This document details the OpenAI-compatible provider architecture in the AI SDK. This architecture enables a group of AI service providers to share a common implementation by conforming to OpenAI's API specification. The `@ai-sdk/openai-compatible` package serves as the foundational bridge that providers like **xAI**, **TogetherAI**, **Cerebras**, **Fireworks**, **DeepInfra**, and **DeepSeek** extend to implement their language models with minimal overhead, complemented by the specialized `@ai-sdk/open-responses` package.

Sources: [packages/openai-compatible/package.json:1-84](), [packages/xai/package.json:1-78](), [packages/togetherai/package.json:1-79](), [packages/cerebras/package.json:1-79](), [packages/fireworks/package.json:1-79](), [packages/deepinfra/package.json:1-79]()

---

## Architecture: The OpenAI Bridge

The system utilizes an adapter pattern where `@ai-sdk/openai-compatible` implements the OpenAI API protocol (Chat Completions and related endpoints), and individual provider packages customize the base URL, authentication, and specific feature flags.

### Provider Entity Space Mapping

The following diagram maps high-level provider concepts to specific code entities and files within the monorepo.

**Provider to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Core_Bridge_Package" ["package: @ai-sdk/openai-compatible"]
        Bridge["OpenAICompatibleProvider"]
        BridgeChat["OpenAICompatibleChatLanguageModel"]
        BridgeImg["OpenAICompatibleImageModel"]
    end

    subgraph "Provider_Implementations"
        XAI_Code["@ai-sdk/xai<br/>XaiResponsesLanguageModel<br/>XaiChatLanguageModel"]
        DeepSeek_Code["@ai-sdk/deepseek<br/>DeepSeekChatLanguageModel"]
        Together_Code["@ai-sdk/togetherai"]
        Cerebras_Code["@ai-sdk/cerebras"]
        Fireworks_Code["@ai-sdk/fireworks"]
        DeepInfra_Code["@ai-sdk/deepinfra"]
    end

    BridgeChat -->|"Extends"| Bridge
    BridgeImg -->|"Extends"| Bridge
    XAI_Code -->|"Uses Bridge"| BridgeChat
    XAI_Code -->|"Uses Bridge"| BridgeImg
    DeepSeek_Code -->|"Uses Bridge"| BridgeChat
    Together_Code -->|"Uses Bridge"| BridgeChat
    Cerebras_Code -->|"Uses Bridge"| BridgeChat
    Fireworks_Code -->|"Uses Bridge"| BridgeChat
    DeepInfra_Code -->|"Uses Bridge"| BridgeChat

    style BridgeChat stroke-dasharray: 5 5
    style BridgeImg stroke-dasharray: 5 5
```

Sources: [packages/xai/src/responses/xai-responses-language-model.ts:151-175](), [packages/openai-compatible/src/chat/openai-compatible-chat-language-model.ts:130-140]()

### Shared Streaming and Tool Logic

The bridge architecture handles the complexities of Server-Sent Events (SSE) and tool call chunking. This logic is centralized in the `openai-compatible` package to ensure consistent behavior across all compatible providers.

**Key Shared Logic:**
- **SSE Parsing:** Handling partial JSON chunks via `createEventSourceResponseHandler` [packages/xai/src/responses/xai-responses-language-model.ts:1-27]().
- **Workflow Serialization:** Compatible provider models implement `WORKFLOW_SERIALIZE` and `WORKFLOW_DESERIALIZE` static methods to allow models to cross workflow step boundaries [packages/xai/src/responses/xai-responses-language-model.ts:158-170](), [packages/openai-compatible/src/chat/openai-compatible-chat-language-model.ts:140-155]().
- **Error Normalization:** Providers like xAI use `createProviderStreamError` to normalize mid-stream provider error events into public stream error instances [packages/xai/src/responses/xai-responses-language-model.ts:57-82](), [packages/xai/CHANGELOG.md:160-161]().

Sources: [packages/xai/src/responses/xai-responses-language-model.ts:14-27](), [packages/xai/src/responses/xai-responses-language-model.ts:158-170](), [packages/openai-compatible/src/chat/openai-compatible-chat-language-model.ts:140-155](), [packages/xai/CHANGELOG.md:160-161]()

---

## Provider-Specific Features

While sharing a core bridge, each provider implements unique features via `providerOptions` or specialized model classes.

### xAI Grok (Agentic Tools & Responses API)

The xAI provider defaults to the **Responses API**, which supports server-side agentic capabilities beyond standard Chat Completions [content/providers/01-ai-sdk-providers/01-xai.mdx:187-194]().

**Specialized xAI Entities**
```mermaid
graph LR
    subgraph "xAI_Internal_Logic"
        XaiResponses["XaiResponsesLanguageModel"]
        XaiTools["prepareResponsesTools"]
    end

    subgraph "Server_Side_Tools"
        WebSearch["xai.web_search"]
        XSearch["xai.x_search"]
        CodeExec["xai.code_execution"]
        ViewImage["xai.view_image"]
        ViewXVideo["xai.view_x_video"]
    end

    XaiResponses --> XaiTools
    XaiTools --> WebSearch
    XaiTools --> XSearch
    XaiTools --> CodeExec
    XaiTools --> ViewImage
    XaiTools --> ViewXVideo
```

- **Responses API:** Enables autonomous orchestration of tools like `web_search`, `x_search`, `code_execution`, `view_image`, and `view_x_video` [content/providers/01-ai-sdk-providers/01-xai.mdx:195-201]().
- **Vision & File Support:** Supports image input and non-image file parts (PDF, text, CSV) via `input_file` + `file_url` [packages/xai/src/responses/xai-responses-language-model.ts:142-150]().
- **Reasoning Effort:** Maps AI SDK `reasoning` levels (`none`, `low`, `medium`, `high`, `xhigh`) to xAI provider `reasoning_effort` [content/providers/01-ai-sdk-providers/01-xai.mdx:107-117]().
- **Priority Processing:** `providerOptions.xai.serviceTier` allows requesting higher scheduling priority [content/providers/01-ai-sdk-providers/01-xai.mdx:133-148]().
- **Cost Metadata:** Exposes `costInUsdTicks` and prompt cache keys in provider metadata [packages/xai/src/responses/xai-responses-language-model.test.ts:159-180]().

Sources: [packages/xai/src/responses/xai-responses-language-model.ts:1-245](), [content/providers/01-ai-sdk-providers/01-xai.mdx:107-201](), [packages/xai/src/responses/xai-responses-language-model.test.ts:159-180](), [packages/xai/CHANGELOG.md:200-228]()

### Fireworks & Cerebras (Performance & Reasoning)

- **Fireworks:** Implements structured outputs support so `response_format` `json_schema` is forwarded instead of degrading to `json_object` [packages/fireworks/CHANGELOG.md:205-206]().
- **Cerebras:** Powered by **Wafer-Scale Engines** (CS-3 systems) for high-speed inference [packages/cerebras/package.json:78-78]().

Sources: [packages/fireworks/CHANGELOG.md:205-206](), [packages/cerebras/package.json:78-78]()

### TogetherAI, DeepInfra, DeepSeek, and Open-Responses

| Provider / Package | Key Features / Implementation Detail |
| :--- | :--- |
| **TogetherAI** | Forwards JSON schemas for structured outputs and integrates with `@ai-sdk/openai-compatible` [packages/togetherai/CHANGELOG.md:130-131](). |
| **DeepInfra** | Standard OpenAI-compatible implementation optimized for open-source model hosting [packages/deepinfra/package.json:44-48](). |
| **DeepSeek** | Provides specialized chat language models with custom message conversion logic [packages/deepseek/src/chat/deepseek-chat-language-model.ts:1-20](). |
| **Open-Responses (`@ai-sdk/open-responses`)** | Provides the `OpenResponsesLanguageModel` implementation and input conversion utilities for generic response-oriented endpoints [packages/open-responses/src/responses/open-responses-language-model.ts:1-30](). |

Sources: [packages/togetherai/CHANGELOG.md:130-131](), [packages/deepinfra/package.json:44-48](), [packages/deepseek/src/chat/deepseek-chat-language-model.ts:1-20](), [packages/open-responses/src/responses/open-responses-language-model.ts:1-30]()

---

## Configuration and Implementation

### Environment Variable Defaults

| Provider | API Key Variable | Default Base URL |
| :--- | :--- | :--- |
| **xAI** | `XAI_API_KEY` | `https://api.x.ai/v1` |
| **TogetherAI** | `TOGETHER_API_KEY` | `https://api.together.xyz/v1` |
| **Cerebras** | `CEREBRAS_API_KEY` | `https://api.cerebras.ai/v1` |
| **Fireworks** | `FIREWORKS_API_KEY` | `https://api.fireworks.ai/inference/v1` |
| **DeepInfra** | `DEEPINFRA_API_KEY` | `https://api.deepinfra.com/v1/openai` |
| **DeepSeek** | `DEEPSEEK_API_KEY` | `https://api.deepseek.com/v1` |

Sources: [content/providers/01-ai-sdk-providers/01-xai.mdx:36-46](), [packages/togetherai/package.json:44-48](), [packages/cerebras/package.json:44-48](), [packages/fireworks/package.json:44-48](), [packages/deepinfra/package.json:44-48]()

### Data Flow: Request Transformation

The bridge allows providers to intercept and modify the request body before it is sent to the API. In the xAI implementation, this involves converting AI SDK messages to the Responses API input format.

**Request Transformation Flow**
```mermaid
sequenceDiagram
    participant App as "AI SDK Core"
    participant Bridge as "@ai-sdk/openai-compatible"
    participant XAI as "@ai-sdk/xai"
    participant API as "x.ai API"

    App->>Bridge: doGenerate(options)
    Bridge->>XAI: getArgs(options)
    Note over XAI: convertToXaiResponsesInput()
    Note over XAI: prepareResponsesTools()
    XAI-->>Bridge: baseArgs + warnings
    Bridge->>API: POST /responses (JSON)
    API-->>Bridge: SSE Stream (Chunks)
    Bridge->>App: AsyncIterableStream<LanguageModelV4StreamPart>
```

Sources: [packages/xai/src/responses/xai-responses-language-model.ts:183-205]()

### Feature Propagation

The OpenAI-compatible bridge is regularly updated to support the latest V4 specification features, ensuring all dependent providers remain current.

| Feature | Implementation Note |
| :--- | :--- |
| **Error Normalization** | Providers normalize mid-stream error events into structured error handlers [packages/xai/CHANGELOG.md:160-161](). |
| **ESM-Only** | All compatible provider packages are ESM-only (`"type": "module"`) [packages/xai/package.json:4-4](). |
| **Node.js Version** | Minimum supported Node.js version set to >=22 across all compatible providers [packages/xai/package.json:59-61](). |

Sources: [packages/xai/package.json:1-78](), [packages/xai/CHANGELOG.md:160-161]()

---

# Page: Mistral, Cohere, Amazon Bedrock, and Additional Providers

# Mistral, Cohere, Amazon Bedrock, and Additional Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/08-amazon-bedrock.mdx](content/providers/01-ai-sdk-providers/08-amazon-bedrock.mdx)
- [content/providers/01-ai-sdk-providers/09-groq.mdx](content/providers/01-ai-sdk-providers/09-groq.mdx)
- [content/providers/01-ai-sdk-providers/10-fal.mdx](content/providers/01-ai-sdk-providers/10-fal.mdx)
- [content/providers/01-ai-sdk-providers/12-black-forest-labs.mdx](content/providers/01-ai-sdk-providers/12-black-forest-labs.mdx)
- [content/providers/01-ai-sdk-providers/20-mistral.mdx](content/providers/01-ai-sdk-providers/20-mistral.mdx)
- [content/providers/01-ai-sdk-providers/25-cohere.mdx](content/providers/01-ai-sdk-providers/25-cohere.mdx)
- [content/providers/01-ai-sdk-providers/31-moonshotai.mdx](content/providers/01-ai-sdk-providers/31-moonshotai.mdx)
- [content/providers/01-ai-sdk-providers/33-minimax.mdx](content/providers/01-ai-sdk-providers/33-minimax.mdx)
- [content/providers/01-ai-sdk-providers/85-bytedance.mdx](content/providers/01-ai-sdk-providers/85-bytedance.mdx)
- [content/providers/01-ai-sdk-providers/85-klingai.mdx](content/providers/01-ai-sdk-providers/85-klingai.mdx)
- [content/providers/01-ai-sdk-providers/90-elevenlabs.mdx](content/providers/01-ai-sdk-providers/90-elevenlabs.mdx)
- [examples/ai-functions/src/generate-image/black-forest-labs/flux-3-image-edit.ts](examples/ai-functions/src/generate-image/black-forest-labs/flux-3-image-edit.ts)
- [examples/ai-functions/src/generate-image/black-forest-labs/flux-3-image-klein.ts](examples/ai-functions/src/generate-image/black-forest-labs/flux-3-image-klein.ts)
- [examples/ai-functions/src/generate-image/black-forest-labs/flux-3-image.ts](examples/ai-functions/src/generate-image/black-forest-labs/flux-3-image.ts)
- [examples/ai-functions/src/generate-speech/elevenlabs/dialogue.ts](examples/ai-functions/src/generate-speech/elevenlabs/dialogue.ts)
- [examples/ai-functions/src/generate-speech/elevenlabs/music-timestamps.ts](examples/ai-functions/src/generate-speech/elevenlabs/music-timestamps.ts)
- [examples/ai-functions/src/generate-speech/elevenlabs/music.ts](examples/ai-functions/src/generate-speech/elevenlabs/music.ts)
- [examples/ai-functions/src/generate-speech/elevenlabs/sound-effects.ts](examples/ai-functions/src/generate-speech/elevenlabs/sound-effects.ts)
- [examples/ai-functions/src/generate-speech/elevenlabs/timestamps.ts](examples/ai-functions/src/generate-speech/elevenlabs/timestamps.ts)
- [examples/ai-functions/src/generate-text/cohere/citations.ts](examples/ai-functions/src/generate-text/cohere/citations.ts)
- [examples/ai-functions/src/generate-text/moonshot/dynamic-tools.ts](examples/ai-functions/src/generate-text/moonshot/dynamic-tools.ts)
- [examples/ai-functions/src/generate-text/moonshot/reasoning-effort.ts](examples/ai-functions/src/generate-text/moonshot/reasoning-effort.ts)
- [examples/ai-functions/src/generate-text/moonshot/structured-outputs.ts](examples/ai-functions/src/generate-text/moonshot/structured-outputs.ts)
- [examples/ai-functions/src/generate-text/moonshot/thinking.ts](examples/ai-functions/src/generate-text/moonshot/thinking.ts)
- [examples/ai-functions/src/generate-text/moonshot/tool-schema-normalization.ts](examples/ai-functions/src/generate-text/moonshot/tool-schema-normalization.ts)
- [examples/ai-functions/src/generate-video/black-forest-labs/basic.ts](examples/ai-functions/src/generate-video/black-forest-labs/basic.ts)
- [examples/ai-functions/src/generate-video/black-forest-labs/draft-enhance.ts](examples/ai-functions/src/generate-video/black-forest-labs/draft-enhance.ts)
- [examples/ai-functions/src/generate-video/black-forest-labs/first-last-frame.ts](examples/ai-functions/src/generate-video/black-forest-labs/first-last-frame.ts)
- [examples/ai-functions/src/generate-video/black-forest-labs/image-to-video.ts](examples/ai-functions/src/generate-video/black-forest-labs/image-to-video.ts)
- [examples/ai-functions/src/generate-video/black-forest-labs/keyframes-timed.ts](examples/ai-functions/src/generate-video/black-forest-labs/keyframes-timed.ts)
- [examples/ai-functions/src/generate-video/black-forest-labs/video-continuation.ts](examples/ai-functions/src/generate-video/black-forest-labs/video-continuation.ts)
- [examples/ai-functions/src/generate-video/bytedance/seedance-2-0-prompt-image-with-references.ts](examples/ai-functions/src/generate-video/bytedance/seedance-2-0-prompt-image-with-references.ts)
- [examples/ai-functions/src/generate-video/klingai/motion-control-v3.ts](examples/ai-functions/src/generate-video/klingai/motion-control-v3.ts)
- [examples/ai-functions/src/reproduction/amazon-bedrock-named-tool-choice.ts](examples/ai-functions/src/reproduction/amazon-bedrock-named-tool-choice.ts)
- [examples/ai-functions/src/reproduction/cohere-base64-document.ts](examples/ai-functions/src/reproduction/cohere-base64-document.ts)
- [examples/ai-functions/src/stream-speech/elevenlabs/basic.ts](examples/ai-functions/src/stream-speech/elevenlabs/basic.ts)
- [examples/ai-functions/src/stream-speech/elevenlabs/dialogue.ts](examples/ai-functions/src/stream-speech/elevenlabs/dialogue.ts)
- [examples/ai-functions/src/stream-speech/elevenlabs/stream-text.ts](examples/ai-functions/src/stream-speech/elevenlabs/stream-text.ts)
- [examples/ai-functions/src/stream-text/moonshot/thinking.ts](examples/ai-functions/src/stream-text/moonshot/thinking.ts)
- [examples/ai-functions/src/stream-transcribe/elevenlabs/basic.ts](examples/ai-functions/src/stream-transcribe/elevenlabs/basic.ts)
- [examples/ai-functions/src/transcribe/elevenlabs/timestamps.ts](examples/ai-functions/src/transcribe/elevenlabs/timestamps.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-anthropic-model-support.test.ts](packages/amazon-bedrock/src/amazon-bedrock-anthropic-model-support.test.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-anthropic-model-support.ts](packages/amazon-bedrock/src/amazon-bedrock-anthropic-model-support.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.test.ts](packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.test.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts](packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-native-structured-output.test.ts](packages/amazon-bedrock/src/amazon-bedrock-native-structured-output.test.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-prepare-tools.test.ts](packages/amazon-bedrock/src/amazon-bedrock-prepare-tools.test.ts)
- [packages/amazon-bedrock/src/amazon-bedrock-prepare-tools.ts](packages/amazon-bedrock/src/amazon-bedrock-prepare-tools.ts)
- [packages/amazon-bedrock/src/anthropic/amazon-bedrock-anthropic-provider.test.ts](packages/amazon-bedrock/src/anthropic/amazon-bedrock-anthropic-provider.test.ts)
- [packages/amazon-bedrock/src/anthropic/amazon-bedrock-anthropic-provider.ts](packages/amazon-bedrock/src/anthropic/amazon-bedrock-anthropic-provider.ts)
- [packages/anthropic/src/internal/index.ts](packages/anthropic/src/internal/index.ts)
- [packages/assemblyai/CHANGELOG.md](packages/assemblyai/CHANGELOG.md)
- [packages/assemblyai/package.json](packages/assemblyai/package.json)
- [packages/black-forest-labs/README.md](packages/black-forest-labs/README.md)
- [packages/black-forest-labs/src/black-forest-labs-api.ts](packages/black-forest-labs/src/black-forest-labs-api.ts)
- [packages/black-forest-labs/src/black-forest-labs-image-model-options.ts](packages/black-forest-labs/src/black-forest-labs-image-model-options.ts)
- [packages/black-forest-labs/src/black-forest-labs-image-model.test.ts](packages/black-forest-labs/src/black-forest-labs-image-model.test.ts)
- [packages/black-forest-labs/src/black-forest-labs-image-model.ts](packages/black-forest-labs/src/black-forest-labs-image-model.ts)
- [packages/black-forest-labs/src/black-forest-labs-image-settings.ts](packages/black-forest-labs/src/black-forest-labs-image-settings.ts)
- [packages/black-forest-labs/src/black-forest-labs-provider.test.ts](packages/black-forest-labs/src/black-forest-labs-provider.test.ts)
- [packages/black-forest-labs/src/black-forest-labs-provider.ts](packages/black-forest-labs/src/black-forest-labs-provider.ts)
- [packages/black-forest-labs/src/black-forest-labs-video-model-options.ts](packages/black-forest-labs/src/black-forest-labs-video-model-options.ts)
- [packages/black-forest-labs/src/black-forest-labs-video-model.test.ts](packages/black-forest-labs/src/black-forest-labs-video-model.test.ts)
- [packages/black-forest-labs/src/black-forest-labs-video-model.ts](packages/black-forest-labs/src/black-forest-labs-video-model.ts)
- [packages/black-forest-labs/src/index.ts](packages/black-forest-labs/src/index.ts)
- [packages/black-forest-labs/src/lazy-schemas.test.ts](packages/black-forest-labs/src/lazy-schemas.test.ts)
- [packages/bytedance/src/bytedance-video-model.test.ts](packages/bytedance/src/bytedance-video-model.test.ts)
- [packages/bytedance/src/bytedance-video-model.ts](packages/bytedance/src/bytedance-video-model.ts)
- [packages/cohere/src/cohere-chat-language-model.test.ts](packages/cohere/src/cohere-chat-language-model.test.ts)
- [packages/cohere/src/cohere-chat-language-model.ts](packages/cohere/src/cohere-chat-language-model.ts)
- [packages/cohere/src/cohere-chat-prompt.ts](packages/cohere/src/cohere-chat-prompt.ts)
- [packages/cohere/src/cohere-embedding-model.test.ts](packages/cohere/src/cohere-embedding-model.test.ts)
- [packages/cohere/src/cohere-embedding-model.ts](packages/cohere/src/cohere-embedding-model.ts)
- [packages/cohere/src/cohere-prepare-tools.test.ts](packages/cohere/src/cohere-prepare-tools.test.ts)
- [packages/cohere/src/cohere-prepare-tools.ts](packages/cohere/src/cohere-prepare-tools.ts)
- [packages/cohere/src/cohere-provider.ts](packages/cohere/src/cohere-provider.ts)
- [packages/cohere/src/convert-to-cohere-chat-prompt.test.ts](packages/cohere/src/convert-to-cohere-chat-prompt.test.ts)
- [packages/cohere/src/convert-to-cohere-chat-prompt.ts](packages/cohere/src/convert-to-cohere-chat-prompt.ts)
- [packages/cohere/src/map-cohere-finish-reason.ts](packages/cohere/src/map-cohere-finish-reason.ts)
- [packages/elevenlabs/src/elevenlabs-music-response.test.ts](packages/elevenlabs/src/elevenlabs-music-response.test.ts)
- [packages/elevenlabs/src/elevenlabs-music-response.ts](packages/elevenlabs/src/elevenlabs-music-response.ts)
- [packages/elevenlabs/src/elevenlabs-provider.ts](packages/elevenlabs/src/elevenlabs-provider.ts)
- [packages/elevenlabs/src/elevenlabs-speech-model-options.test-d.ts](packages/elevenlabs/src/elevenlabs-speech-model-options.test-d.ts)
- [packages/elevenlabs/src/elevenlabs-speech-model-options.ts](packages/elevenlabs/src/elevenlabs-speech-model-options.ts)
- [packages/elevenlabs/src/elevenlabs-speech-model.test.ts](packages/elevenlabs/src/elevenlabs-speech-model.test.ts)
- [packages/elevenlabs/src/elevenlabs-speech-model.ts](packages/elevenlabs/src/elevenlabs-speech-model.ts)
- [packages/elevenlabs/src/elevenlabs-speech-options.ts](packages/elevenlabs/src/elevenlabs-speech-options.ts)
- [packages/elevenlabs/src/elevenlabs-speech-stream.test.ts](packages/elevenlabs/src/elevenlabs-speech-stream.test.ts)
- [packages/elevenlabs/src/elevenlabs-speech-stream.ts](packages/elevenlabs/src/elevenlabs-speech-stream.ts)
- [packages/elevenlabs/src/elevenlabs-transcription-options.ts](packages/elevenlabs/src/elevenlabs-transcription-options.ts)
- [packages/fal/src/fal-api-types.ts](packages/fal/src/fal-api-types.ts)
- [packages/fal/src/fal-error.ts](packages/fal/src/fal-error.ts)
- [packages/fal/src/fal-image-model.test.ts](packages/fal/src/fal-image-model.test.ts)
- [packages/fal/src/fal-image-model.ts](packages/fal/src/fal-image-model.ts)
- [packages/fal/src/fal-image-settings.ts](packages/fal/src/fal-image-settings.ts)
- [packages/fal/src/fal-provider.ts](packages/fal/src/fal-provider.ts)
- [packages/fal/src/fal-speech-model-options.ts](packages/fal/src/fal-speech-model-options.ts)
- [packages/fal/src/fal-speech-model.ts](packages/fal/src/fal-speech-model.ts)
- [packages/fal/src/fal-transcription-model-options.ts](packages/fal/src/fal-transcription-model-options.ts)
- [packages/fal/src/fal-transcription-model.ts](packages/fal/src/fal-transcription-model.ts)
- [packages/fal/src/fal-video-model.ts](packages/fal/src/fal-video-model.ts)
- [packages/fal/src/lazy-schemas.test.ts](packages/fal/src/lazy-schemas.test.ts)
- [packages/fireworks/src/fireworks-image-model.test.ts](packages/fireworks/src/fireworks-image-model.test.ts)
- [packages/fireworks/src/fireworks-image-model.ts](packages/fireworks/src/fireworks-image-model.ts)
- [packages/gladia/CHANGELOG.md](packages/gladia/CHANGELOG.md)
- [packages/gladia/package.json](packages/gladia/package.json)
- [packages/groq/README.md](packages/groq/README.md)
- [packages/groq/src/__fixtures__/groq-transcription-text.json](packages/groq/src/__fixtures__/groq-transcription-text.json)
- [packages/groq/src/convert-to-groq-chat-messages.test.ts](packages/groq/src/convert-to-groq-chat-messages.test.ts)
- [packages/groq/src/convert-to-groq-chat-messages.ts](packages/groq/src/convert-to-groq-chat-messages.ts)
- [packages/groq/src/groq-api-types.ts](packages/groq/src/groq-api-types.ts)
- [packages/groq/src/groq-browser-search-models.ts](packages/groq/src/groq-browser-search-models.ts)
- [packages/groq/src/groq-prepare-tools.test.ts](packages/groq/src/groq-prepare-tools.test.ts)
- [packages/groq/src/groq-prepare-tools.ts](packages/groq/src/groq-prepare-tools.ts)
- [packages/groq/src/groq-provider.ts](packages/groq/src/groq-provider.ts)
- [packages/groq/src/groq-transcription-model.test.ts](packages/groq/src/groq-transcription-model.test.ts)
- [packages/groq/src/groq-transcription-model.ts](packages/groq/src/groq-transcription-model.ts)
- [packages/groq/src/index.ts](packages/groq/src/index.ts)
- [packages/groq/src/tool/browser-search.ts](packages/groq/src/tool/browser-search.ts)
- [packages/hume/CHANGELOG.md](packages/hume/CHANGELOG.md)
- [packages/hume/package.json](packages/hume/package.json)
- [packages/klingai/src/klingai-error.ts](packages/klingai/src/klingai-error.ts)
- [packages/klingai/src/klingai-video-model.test.ts](packages/klingai/src/klingai-video-model.test.ts)
- [packages/klingai/src/klingai-video-model.ts](packages/klingai/src/klingai-video-model.ts)
- [packages/klingai/src/klingai-video-settings.ts](packages/klingai/src/klingai-video-settings.ts)
- [packages/klingai/src/lazy-schemas.test.ts](packages/klingai/src/lazy-schemas.test.ts)
- [packages/luma/src/lazy-schemas.test.ts](packages/luma/src/lazy-schemas.test.ts)
- [packages/luma/src/luma-image-model.test.ts](packages/luma/src/luma-image-model.test.ts)
- [packages/luma/src/luma-image-model.ts](packages/luma/src/luma-image-model.ts)
- [packages/luma/src/luma-provider.ts](packages/luma/src/luma-provider.ts)
- [packages/minimax/src/lazy-schemas.test.ts](packages/minimax/src/lazy-schemas.test.ts)
- [packages/minimax/src/minimax-media-options.ts](packages/minimax/src/minimax-media-options.ts)
- [packages/minimax/src/minimax-video-model-options.ts](packages/minimax/src/minimax-video-model-options.ts)
- [packages/minimax/src/minimax-video-model.test.ts](packages/minimax/src/minimax-video-model.test.ts)
- [packages/minimax/src/minimax-video-model.ts](packages/minimax/src/minimax-video-model.ts)
- [packages/mistral/src/__snapshots__/convert-to-mistral-chat-messages.test.ts.snap](packages/mistral/src/__snapshots__/convert-to-mistral-chat-messages.test.ts.snap)
- [packages/mistral/src/convert-to-mistral-chat-messages.test.ts](packages/mistral/src/convert-to-mistral-chat-messages.test.ts)
- [packages/mistral/src/convert-to-mistral-chat-messages.ts](packages/mistral/src/convert-to-mistral-chat-messages.ts)
- [packages/mistral/src/lazy-schemas.test.ts](packages/mistral/src/lazy-schemas.test.ts)
- [packages/mistral/src/mistral-chat-language-model-options.ts](packages/mistral/src/mistral-chat-language-model-options.ts)
- [packages/mistral/src/mistral-chat-language-model.test.ts](packages/mistral/src/mistral-chat-language-model.test.ts)
- [packages/mistral/src/mistral-chat-language-model.ts](packages/mistral/src/mistral-chat-language-model.ts)
- [packages/mistral/src/mistral-chat-prompt.ts](packages/mistral/src/mistral-chat-prompt.ts)
- [packages/mistral/src/mistral-conversation-language-model-options.ts](packages/mistral/src/mistral-conversation-language-model-options.ts)
- [packages/mistral/src/mistral-error.ts](packages/mistral/src/mistral-error.ts)
- [packages/mistral/src/mistral-prepare-tools.ts](packages/mistral/src/mistral-prepare-tools.ts)
- [packages/moonshotai/README.md](packages/moonshotai/README.md)
- [packages/moonshotai/src/convert-moonshotai-chat-usage.test.ts](packages/moonshotai/src/convert-moonshotai-chat-usage.test.ts)
- [packages/moonshotai/src/convert-moonshotai-chat-usage.ts](packages/moonshotai/src/convert-moonshotai-chat-usage.ts)
- [packages/moonshotai/src/convert-to-moonshotai-chat-messages.test.ts](packages/moonshotai/src/convert-to-moonshotai-chat-messages.test.ts)
- [packages/moonshotai/src/convert-to-moonshotai-chat-messages.ts](packages/moonshotai/src/convert-to-moonshotai-chat-messages.ts)
- [packages/moonshotai/src/index.ts](packages/moonshotai/src/index.ts)
- [packages/moonshotai/src/moonshotai-chat-api-types.ts](packages/moonshotai/src/moonshotai-chat-api-types.ts)
- [packages/moonshotai/src/moonshotai-chat-language-model.test.ts](packages/moonshotai/src/moonshotai-chat-language-model.test.ts)
- [packages/moonshotai/src/moonshotai-chat-language-model.ts](packages/moonshotai/src/moonshotai-chat-language-model.ts)
- [packages/moonshotai/src/moonshotai-chat-options.test-d.ts](packages/moonshotai/src/moonshotai-chat-options.test-d.ts)
- [packages/moonshotai/src/moonshotai-chat-options.ts](packages/moonshotai/src/moonshotai-chat-options.ts)
- [packages/moonshotai/src/moonshotai-prepare-tools.ts](packages/moonshotai/src/moonshotai-prepare-tools.ts)
- [packages/moonshotai/src/moonshotai-provider.test-d.ts](packages/moonshotai/src/moonshotai-provider.test-d.ts)
- [packages/moonshotai/src/moonshotai-provider.test.ts](packages/moonshotai/src/moonshotai-provider.test.ts)
- [packages/moonshotai/src/moonshotai-provider.ts](packages/moonshotai/src/moonshotai-provider.ts)
- [packages/moonshotai/src/normalize-json-schema-for-mfjs.test.ts](packages/moonshotai/src/normalize-json-schema-for-mfjs.test.ts)
- [packages/moonshotai/src/normalize-json-schema-for-mfjs.ts](packages/moonshotai/src/normalize-json-schema-for-mfjs.ts)
- [packages/openai-compatible/src/chat/map-openai-compatible-finish-reason.ts](packages/openai-compatible/src/chat/map-openai-compatible-finish-reason.ts)
- [packages/openai-compatible/src/chat/openai-compatible-metadata-extractor.ts](packages/openai-compatible/src/chat/openai-compatible-metadata-extractor.ts)
- [packages/openai-compatible/src/chat/openai-compatible-prepare-tools.ts](packages/openai-compatible/src/chat/openai-compatible-prepare-tools.ts)
- [packages/openai-compatible/src/completion/convert-to-openai-compatible-completion-prompt.ts](packages/openai-compatible/src/completion/convert-to-openai-compatible-completion-prompt.ts)
- [packages/openai-compatible/src/completion/map-openai-compatible-finish-reason.ts](packages/openai-compatible/src/completion/map-openai-compatible-finish-reason.ts)
- [packages/openai-compatible/src/completion/openai-compatible-completion-language-model.test.ts](packages/openai-compatible/src/completion/openai-compatible-completion-language-model.test.ts)
- [packages/openai/src/chat/map-openai-finish-reason.ts](packages/openai/src/chat/map-openai-finish-reason.ts)
- [packages/openai/src/completion/convert-to-openai-completion-prompt.ts](packages/openai/src/completion/convert-to-openai-completion-prompt.ts)
- [packages/openai/src/completion/map-openai-finish-reason.ts](packages/openai/src/completion/map-openai-finish-reason.ts)
- [packages/openai/src/completion/openai-completion-language-model.test.ts](packages/openai/src/completion/openai-completion-language-model.test.ts)
- [packages/replicate/src/replicate-provider.ts](packages/replicate/src/replicate-provider.ts)
- [packages/revai/CHANGELOG.md](packages/revai/CHANGELOG.md)
- [packages/revai/package.json](packages/revai/package.json)

</details>



## Overview

This document covers provider packages in the Vercel AI SDK that feature unique implementations or compose existing functionalities for various AI platforms: Mistral AI, Cohere (including citations and reranking), Amazon Bedrock Converse API, Groq, Perplexity, Moonshot AI, and specialized media/audio providers such as fal, Replicate, AssemblyAI, Deepgram, ElevenLabs, KlingAI, MiniMax, ByteDance, among others.

These providers implement the **Provider-V4** specification and offer unified interfaces to their respective AI services while exposing provider-specific advanced features.

- **Mistral** (`@ai-sdk/mistral`): Native Mistral API integration featuring reasoning models, document OCR (PDF support), structured outputs, extended prompt caching options [packages/mistral/src/mistral-chat-language-model.ts:1-226](), [content/providers/01-ai-sdk-providers/20-mistral.mdx:6-204]().

- **Cohere** (`@ai-sdk/cohere`): Chat models supporting citations for RAG workflows, thinking tokens budget mapping, tool calls support, and null argument handling [packages/cohere/src/cohere-chat-language-model.ts:1-236](), [packages/cohere/src/cohere-chat-language-model.test.ts:1-235]().

- **Amazon Bedrock** (`@ai-sdk/amazon-bedrock`): Aggregates multiple foundation models including AWS Nova, Anthropic Claude, Mistral, and Cohere via AWS infrastructure with dual authentication modes and provider-specific reasoning mappings [content/providers/01-ai-sdk-providers/08-amazon-bedrock.mdx:6-170](), [packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts:1-229](), [packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.test.ts:1-214]().

- **Groq** (`@ai-sdk/groq`): Supports high-performance models with reasoning capabilities and performance tiers [packages/groq/CHANGELOG.md:1-40]().

- **Moonshot AI** (`@ai-sdk/moonshotai`): Implements Kimi chat models with native partial message support, dynamic system message tooling, and fixed sampling parameters for some models [packages/moonshotai/src/moonshotai-chat-language-model.ts:1-216](), [packages/moonshotai/src/moonshotai-chat-language-model.test.ts:1-218](), [content/providers/01-ai-sdk-providers/31-moonshotai.mdx:6-193]().

- **Perplexity** (`@ai-sdk/perplexity`): Search-grounded generation provider with cost metadata integrations [packages/perplexity/src/perplexity-language-model.ts:18-30]().

- **Media/Audio Providers** for transcription, speech synthesis, and image generation including fal, Replicate, AssemblyAI, Deepgram, ElevenLabs, KlingAI, MiniMax, ByteDance, with specialized models and interfaces [packages/fal/src/fal-image-model.ts:51-60](), [packages/assemblyai/package.json:2-6](), [packages/deepgram/package.json](), etc.

Sources:  
[packages/mistral/src/mistral-chat-language-model.ts:1-226](),  
[content/providers/01-ai-sdk-providers/20-mistral.mdx:6-204](),  
[packages/cohere/src/cohere-chat-language-model.ts:1-236](),  
[packages/cohere/src/cohere-chat-language-model.test.ts:1-235](),  
[content/providers/01-ai-sdk-providers/08-amazon-bedrock.mdx:6-170](),  
[packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts:1-229](),  
[packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.test.ts:1-214](),  
[packages/groq/CHANGELOG.md:1-40](),  
[packages/moonshotai/src/moonshotai-chat-language-model.ts:1-216](),  
[packages/moonshotai/src/moonshotai-chat-language-model.test.ts:1-218](),  
[content/providers/01-ai-sdk-providers/31-moonshotai.mdx:6-193](),  
[packages/perplexity/src/perplexity-language-model.ts:18-30](),  
[packages/fal/src/fal-image-model.ts:51-60](),  
[packages/assemblyai/package.json:2-6]()

## Provider Architecture and Implementation Details

These providers implement the `LanguageModelV4` interface defining `doGenerate`, `doStream` methods with extended provider-specific options via `providerOptions`. Each provider adapts request creation, response processing, error handling, and structured outputs per their API specifications.

### Core Class and Data Flows

Diagram: Provider Architecture and Class Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROVIDER["AI Provider"]
        MODEL["Language Model"]
        STREAM["Streaming Response"]
    end

    subgraph "CodeEntitySpace"
        LMV4["LanguageModelV4 (Interface)"]
        TOOL_PREP["prepareTools()"]
        PROMPT_CONV["convertTo*ChatMessages()"]
        USAGE_CONV["convert*Usage()"]
        FINISH_MAP["map*FinishReason()"]
        
        subgraph "Mistral"
            M_CLASS["MistralChatLanguageModel"]
            M_GETARGS["getArgs()"]
            M_DO_GEN["doGenerate()"]
            M_DO_STR["doStream()"]
        end

        subgraph "Cohere"
            C_CLASS["CohereChatLanguageModel"]
            C_GETARGS["getArgs()"]
            C_DO_GEN["doGenerate()"]
        end

        subgraph "AmazonBedrock"
            AB_CLASS["AmazonBedrockChatLanguageModel"]
            AB_GETARGS["getArgs()"]
            AB_DO_GEN["doGenerate()"]
            AB_PREP["prepareTools()"]
            AB_MSG_CONV["convertToAmazonBedrockChatMessages()"]
        end

        subgraph "MoonshotAI"
            MS_CLASS["MoonshotAIChatLanguageModel"]
            MS_GETARGS["getArgs()"]
            MS_DO_GEN["doGenerate()"]
            MS_PREP["prepareTools()"]
            MS_MSG_CONV["convertToMoonshotAIChatMessages()"]
        end
    end

    PROVIDER -.-> LMV4
    MODEL -.-> M_CLASS
    MODEL -.-> C_CLASS
    MODEL -.-> AB_CLASS
    MODEL -.-> MS_CLASS
    STREAM -.-> M_DO_STR

    M_CLASS --implements--> LMV4
    C_CLASS --implements--> LMV4
    AB_CLASS --implements--> LMV4
    MS_CLASS --implements--> LMV4

    M_DO_GEN --> M_GETARGS
    M_DO_STR --> M_GETARGS
    M_GETARGS --> PROMPT_CONV
    M_GETARGS --> TOOL_PREP

    C_DO_GEN --> C_GETARGS
    C_GETARGS --> PROMPT_CONV
    C_GETARGS --> TOOL_PREP

    AB_DO_GEN --> AB_GETARGS
    AB_GETARGS --> AB_MSG_CONV
    AB_GETARGS --> AB_PREP

    MS_DO_GEN --> MS_GETARGS
    MS_GETARGS --> MS_PREP
    MS_GETARGS --> MS_MSG_CONV

    LMV4 -. provides access to usage/finish mapping .-> USAGE_CONV
    LMV4 -. provides access to finish reason mapping .-> FINISH_MAP
```

Sources:  
[packages/mistral/src/mistral-chat-language-model.ts:1-226](),  
[packages/cohere/src/cohere-chat-language-model.ts:1-236](),  
[packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts:1-229](),  
[packages/moonshotai/src/moonshotai-chat-language-model.ts:1-216]()

---

## Mistral Provider

The Mistral provider enables integration with [Mistral AI's chat API](https://docs.mistral.ai/api/#operation/createChatCompletion). The `MistralChatLanguageModel` adapts calls per the Mistral parsing, streaming, and tool calling semantics.

### Setup and Usage

- Initialize using `createMistral()` with options like `apiKey` and `baseURL` (default `https://api.mistral.ai/v1`).
- Call `mistral('mistral-large-latest')` to instantiate models.

### Key Features

- **Reasoning Models:** Supports reasoning effort levels (e.g., `"high"`, `"none"`) mapped from the general `reasoning` parameter. Applies to known reasoning-capable model IDs (e.g., `"mistral-medium-3.5"`, `"magistral-medium-latest"`) [packages/mistral/src/mistral-chat-language-model.ts:53-102]().
- **Document OCR:** Supports PDF documents via chat message parts with `application/pdf` MIME type; limits on images/pages can be configured [packages/mistral/src/mistral-chat-language-model.ts:107-108, 195-200]().
- **Structured Outputs:** Supports JSON schema-based structured output with optional strict validation [packages/mistral/src/mistral-chat-language-model.ts:181-195]().
- **Prompt Cache Key:** Optionally improves cache affinity by specifying a stable prompt cache key [content/providers/01-ai-sdk-providers/20-mistral.mdx:120-152]().

### Data Flow in `getArgs`

1. Parses provider options under `mistral`.
2. Injects JSON instructions for schema-based outputs if applicable.
3. Converts SDK messages to Mistral API format with `convertToMistralChatMessages()`.
4. Incorporates reasoning, document settings, tool definitions, and stop sequences.
5. Warns for unsupported parameters such as `topK`.

Sources:  
[packages/mistral/src/mistral-chat-language-model.ts:1-226](),  
[content/providers/01-ai-sdk-providers/20-mistral.mdx:6-204]()

---

## Cohere Provider

The Cohere provider integrates with [Cohere's chat API](https://docs.cohere.com/reference/chat) with enhanced support for citations and thinking mode.

### Unique Features

- **Citations / RAG:** Extracts citations as `source` content with provider metadata in the content response [packages/cohere/src/cohere-chat-language-model.test.ts:228-233]().
- **Thinking Mode:** Maps `reasoning` levels to Cohere's `thinking` configuration:
  - `reasoning: 'high'` → `thinking: { type: 'enabled', token_budget: ... }`
  - `reasoning: 'none'` → `thinking: { type: 'disabled' }` [packages/cohere/src/cohere-chat-language-model.test.ts:180-216]().

### Implementation Highlights

- Converts user SDK message formats to Cohere chat prompt format via `convertToCohereChatPrompt()`.
- Prepares tool list and toolChoice using `prepareTools()`.
- Handles null tool call arguments by coercing string `"null"` to empty JSON `{}`.
- Annotates unsupported features as warnings, eg. unsupported `topK` [packages/cohere/src/cohere-chat-language-model.ts:1-236]().

Sources:  
[packages/cohere/src/cohere-chat-language-model.ts:1-236](),  
[packages/cohere/src/cohere-chat-language-model.test.ts:1-235]()

---

## Amazon Bedrock Provider

The Amazon Bedrock provider offers access to multiple foundation models via AWS Bedrock APIs: AWS Nova, Anthropic Claude, Mistral, and Cohere models.

### Authentication

Supports two modes [content/providers/01-ai-sdk-providers/08-amazon-bedrock.mdx:24-130]():

- **API key** (recommended, via `AWS_BEARER_TOKEN_BEDROCK` or `apiKey` config).
- **AWS SigV4** (using AWS SDK credentials chain or explicit access keys and tokens).

### Reasoning and Model Support

- Maps universal `reasoning` settings to provider-specific reasoning/thinking configurations per model:
  - Nova supports detailed reasoning effort and budget.
  - Anthropic models use budget tokens.
- Supports multi-model dispatch under a single provider interface (`AmazonBedrockChatLanguageModel`).

### Implementation Details

- Uses `convertToAmazonBedrockChatMessages()` to transform messages.
- `prepareTools()` adapts tool info to Amazon Bedrock specification.
- Handles provider-specific special cases (e.g., Mistral model support detection).
- Implements error and stream error translation for Bedrock APIs.

Sources:  
[content/providers/01-ai-sdk-providers/08-amazon-bedrock.mdx:6-170](),  
[packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts:1-229](),  
[packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.test.ts:1-214]()

---

## Groq Provider

Groq is a high-performance inference provider with the capability to run reasoning-enabled language models.

- Notable for different performance tiers and reasoning support.
- Package changelog hints at active dependency upgrades and reasoning-related fixes [packages/groq/CHANGELOG.md:1-40]().

Sources:  
[packages/groq/CHANGELOG.md:1-40]()

---

## Moonshot AI Provider

Moonshot AI provides models under the Kimi series with specialized support:

### Highlights

- **Partial Messages:** Supports partial mode for final assistant messages, allowing message continuation by setting `partial: true`.
- **Dynamic Tool Loading:** Can receive mid-conversation function definitions dynamically, embedding them into system messages.
- **Reasoning Options:** Supports `reasoningEffort` for Kimi K3 models and `thinking` modes for Kimi K2.x.
- **Sampling Constraints:** For some Kimi models, sampling parameters (temperature, topP, frequencyPenalty, etc.) are fixed; the provider omits these and warns if supplied.

### Implementation

- Uses `convertToMoonshotAIChatMessages` for message formatting.
- Uses `prepareTools()` for function/tool management.
- Parses and normalizes JSON schemas for MFJS consumption.
- Uses custom error response handlers with schema validation.

Sources:  
[packages/moonshotai/src/moonshotai-chat-language-model.ts:1-216](),  
[packages/moonshotai/src/moonshotai-chat-language-model.test.ts:1-218](),  
[content/providers/01-ai-sdk-providers/31-moonshotai.mdx:6-193]()

---

## Specialized Media and Audio Providers

The SDK hosts multiple packages specialized in media and audio tasks, often mapped to their respective input/output modalities:

| Provider       | Package              | Main Class/Function              | Modalities                       |
|----------------|----------------------|---------------------------------|---------------------------------|
| **fal**        | `@ai-sdk/fal`        | `FalImageModel`                 | Image generation                |
| **Replicate**  | `@ai-sdk/replicate`  | Various                        | Image generation, others       |
| **AssemblyAI** | `@ai-sdk/assemblyai` | `AssemblyAITranscriptionModel`  | Transcription                  |
| **Deepgram**   | `@ai-sdk/deepgram`   | Transcription model             | Transcription                  |
| **Gladia**     | `@ai-sdk/gladia`     | `GladiaTranscriptionModel`      | Transcription                  |
| **RevAI**      | `@ai-sdk/revai`      | `RevAITranscriptionModel`       | Transcription                  |
| **ElevenLabs** | `@ai-sdk/elevenlabs` | Speech model                   | Speech synthesis (TTS)          |
| **KlingAI**    | `@ai-sdk/klingai`    | Speech model                   | Speech synthesis                |
| **MiniMax**    | `@ai-sdk/minimax`    | Speech-related models           | Speech                        |
| **ByteDance**  | `@ai-sdk/bytedance`  | Various                        | Video, speech, other media     |

### Data Flow for Media Providers

Diagram: Media Providers Data Flow
```mermaid
graph LR
    subgraph "MediaProviders"
        FAL["@ai-sdk/fal"]
        REP["@ai-sdk/replicate"]
        ASSM["@ai-sdk/assemblyai"]
        DEEP["@ai-sdk/deepgram"]
        REV["@ai-sdk/revai"]
        ELEVEN["@ai-sdk/elevenlabs"]
        KLING["@ai-sdk/klingai"]
        MINIMAX["@ai-sdk/minimax"]
        BYTEDANCE["@ai-sdk/bytedance"]
    end

    subgraph "ImplementationClasses"
        FAL_M["FalImageModel"]
        ASSM_T["AssemblyAITranscriptionModel"]
        DEEP_T["DeepgramTranscriptionModel"]
        REV_T["RevAITranscriptionModel"]
        ELEVEN_S["ElevenLabsSpeechModel"]
        KLING_S["KlingAISpeechModel"]
    end

    subgraph "UserFacingFunctions"
        GEN_IMG["generateImage()"]
        TRANSCRIBE["transcribe()"]
        GEN_SPEECH["generateSpeech()"]
    end

    GEN_IMG --> FAL_M
    TRANSCRIBE --> ASSM_T
    TRANSCRIBE --> DEEP_T
    TRANSCRIBE --> REV_T
    GEN_SPEECH --> ELEVEN_S
    GEN_SPEECH --> KLING_S

    FAL_M -- "defined in" --> FAL
    ASSM_T -- "defined in" --> ASSM
    DEEP_T -- "defined in" --> DEEP
    REV_T -- "defined in" --> REV
    ELEVEN_S -- "defined in" --> ELEVEN
    KLING_S -- "defined in" --> KLING
```

Sources:  
[packages/fal/src/fal-image-model.ts:51-60](),  
[packages/assemblyai/package.json:2-6](),  
[packages/deepgram/package.json](),  
[packages/revai/package.json]()

---

## Summary Table of Provider-Specific Features

| Provider          | Package/Module          | Key Provider Option Keys | Unique Features                                              |
|-------------------|------------------------|--------------------------|--------------------------------------------------------------|
| **Mistral**       | `@ai-sdk/mistral`      | `mistral`                | Safe prompt, prompt cache keys, parallel tool calls, native document OCR, structured JSON outputs. |
| **Cohere**        | `@ai-sdk/cohere`       | `cohere`                 | RAG with citations, thinking mode budget mapping, null tool call arguments.             |
| **Amazon Bedrock**| `@ai-sdk/amazon-bedrock`| `amazonBedrock`          | Access to multiple foundation models (Nova, Anthropic, Mistral, Cohere), dual auth modes, reasoning mapping.      |
| **Moonshot AI**   | `@ai-sdk/moonshotai`   | `moonshotai`             | Partial assistant messages, dynamic tool injection, fixed sampling parameter warnings.  |
| **Groq**          | `@ai-sdk/groq`         | `groq`                   | Performance tiers, reasoning model support.                   |
| **Perplexity**    | `@ai-sdk/perplexity`   | N/A                      | Search-grounded generation with cost metadata.                 |
| **fal**           | `@ai-sdk/fal`          | N/A                      | Image generation, integrations with ControlNet.                 |
| **AssemblyAI**    | `@ai-sdk/assemblyai`   | N/A                      | Transcription.                                                |
| **Deepgram**      | `@ai-sdk/deepgram`     | N/A                      | Transcription.                                                |
| **ElevenLabs**    | `@ai-sdk/elevenlabs`   | N/A                      | Text-to-speech (TTS).                                        |

Sources:  
[packages/mistral/src/mistral-chat-language-model.ts:1-226](),  
[packages/cohere/src/cohere-chat-language-model.ts:1-236](),  
[packages/amazon-bedrock/src/amazon-bedrock-chat-language-model.ts:1-229](),  
[packages/moonshotai/src/moonshotai-chat-language-model.ts:1-216](),  
[packages/groq/CHANGELOG.md:1-40](),  
[packages/fal/src/fal-image-model.ts:51-60](),  
[packages/assemblyai/package.json:2-6]()

---

# Summary

The Vercel AI SDK offers advanced AI integrations spanning multiple providers with specialized adaptations per platform's native features. Providers like Mistral, Cohere, Amazon Bedrock, and Moonshot AI implement custom reasoning, citations, and tool call support. Media providers offer independent packages focused on transcription, speech synthesis, and image generation to complement the text-centric language models.

This modular architecture enables users to seamlessly incorporate diverse AI provider functionalities under a unified programming interface while tuning provider-specific options for optimized usage.

# End of 3.8 Mistral, Cohere, Amazon Bedrock, and Additional Providers

---

# Page: Provider-Utils and Common Infrastructure

# Provider-Utils and Common Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/06-advanced/11-secure-url-fetching.mdx](content/docs/06-advanced/11-secure-url-fetching.mdx)
- [content/docs/07-reference/01-ai-sdk-core/20-tool.mdx](content/docs/07-reference/01-ai-sdk-core/20-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx](content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx](content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx)
- [contributing/secure-url-handling.md](contributing/secure-url-handling.md)
- [examples/ai-e2e-next/tool/sandbox-shell-tool.ts](examples/ai-e2e-next/tool/sandbox-shell-tool.ts)
- [examples/ai-functions/src/sandbox/local-sandbox.ts](examples/ai-functions/src/sandbox/local-sandbox.ts)
- [examples/ai-functions/src/tools/sandbox-shell-tool.ts](examples/ai-functions/src/tools/sandbox-shell-tool.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/prompt/create-tool-model-output.test.ts](packages/ai/src/prompt/create-tool-model-output.test.ts)
- [packages/ai/src/prompt/create-tool-model-output.ts](packages/ai/src/prompt/create-tool-model-output.ts)
- [packages/ai/src/prompt/prepare-tools.test.ts](packages/ai/src/prompt/prepare-tools.test.ts)
- [packages/ai/src/prompt/prepare-tools.ts](packages/ai/src/prompt/prepare-tools.ts)
- [packages/ai/src/test/mock-sandbox.ts](packages/ai/src/test/mock-sandbox.ts)
- [packages/ai/src/util/download/download.test.ts](packages/ai/src/util/download/download.test.ts)
- [packages/ai/src/util/download/download.ts](packages/ai/src/util/download/download.ts)
- [packages/anthropic/src/tool/bash_20241022.test.ts](packages/anthropic/src/tool/bash_20241022.test.ts)
- [packages/anthropic/src/tool/bash_20250124.test.ts](packages/anthropic/src/tool/bash_20250124.test.ts)
- [packages/harness/src/utils/bridge-ready.test.ts](packages/harness/src/utils/bridge-ready.test.ts)
- [packages/provider-utils/src/cancel-response-body.test.ts](packages/provider-utils/src/cancel-response-body.test.ts)
- [packages/provider-utils/src/cancel-response-body.ts](packages/provider-utils/src/cancel-response-body.ts)
- [packages/provider-utils/src/download-blob.test.ts](packages/provider-utils/src/download-blob.test.ts)
- [packages/provider-utils/src/download-blob.ts](packages/provider-utils/src/download-blob.ts)
- [packages/provider-utils/src/fetch-with-validated-redirects.test.ts](packages/provider-utils/src/fetch-with-validated-redirects.test.ts)
- [packages/provider-utils/src/fetch-with-validated-redirects.ts](packages/provider-utils/src/fetch-with-validated-redirects.ts)
- [packages/provider-utils/src/get-from-api.test.ts](packages/provider-utils/src/get-from-api.test.ts)
- [packages/provider-utils/src/index.ts](packages/provider-utils/src/index.ts)
- [packages/provider-utils/src/read-response-with-size-limit.test.ts](packages/provider-utils/src/read-response-with-size-limit.test.ts)
- [packages/provider-utils/src/read-response-with-size-limit.ts](packages/provider-utils/src/read-response-with-size-limit.ts)
- [packages/provider-utils/src/sanitize-request-headers.ts](packages/provider-utils/src/sanitize-request-headers.ts)
- [packages/provider-utils/src/types/index.ts](packages/provider-utils/src/types/index.ts)
- [packages/provider-utils/src/types/sandbox.test-d.ts](packages/provider-utils/src/types/sandbox.test-d.ts)
- [packages/provider-utils/src/types/sandbox.ts](packages/provider-utils/src/types/sandbox.ts)
- [packages/provider-utils/src/types/tool-execute-function.test-d.ts](packages/provider-utils/src/types/tool-execute-function.test-d.ts)
- [packages/provider-utils/src/types/tool-execute-function.ts](packages/provider-utils/src/types/tool-execute-function.ts)
- [packages/provider-utils/src/types/tool.test-d.ts](packages/provider-utils/src/types/tool.test-d.ts)
- [packages/provider-utils/src/types/tool.ts](packages/provider-utils/src/types/tool.ts)
- [packages/provider-utils/src/validate-download-url.test.ts](packages/provider-utils/src/validate-download-url.test.ts)
- [packages/provider-utils/src/validate-download-url.ts](packages/provider-utils/src/validate-download-url.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.test.ts](packages/sandbox-vercel/src/vercel-sandbox-session.test.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.ts](packages/sandbox-vercel/src/vercel-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox.test-d.ts](packages/sandbox-vercel/src/vercel-sandbox.test-d.ts)
- [packages/valibot/CHANGELOG.md](packages/valibot/CHANGELOG.md)
- [packages/valibot/package.json](packages/valibot/package.json)

</details>



## Purpose and Scope

The `@ai-sdk/provider-utils` package provides shared infrastructure and utilities essential for building AI providers in the SDK. Positioned between the generic provider specification package `@ai-sdk/provider` and concrete provider implementations like `@ai-sdk/openai`, `@ai-sdk/anthropic`, and `@ai-sdk/google`, this package delivers essential building blocks including HTTP request utilities, response handlers, schema validation (notably via `@ai-sdk/valibot` integration), streaming logic, download and SSRF protection mechanisms, and common provider-side helper functions. This shared infrastructure ensures unified, secure, and maintainable development across the provider ecosystem.

Sources: [packages/provider-utils/src/index.ts:1-154](), [packages/provider-utils/src/schema.ts:1-112]()

---

## Architecture and Package Structure

### Provider Infrastructure Overview

The core role of `provider-utils` is to serve as functional middleware bridging low-level HTTP, streaming, and validation capabilities with the high-level AI model interfaces defined in `@ai-sdk/provider`.

```mermaid
graph TB
    subgraph "Provider_Implementations"
        OPENAI["@ai-sdk/openai<br/>OpenAIChatLanguageModel"]
        ANTHROPIC["@ai-sdk/anthropic<br/>AnthropicMessagesLanguageModel"]
        GOOGLE["@ai-sdk/google<br/>GoogleGenerativeAILanguageModel"]
    end
    
    subgraph "Provider-Utils_Package"
        HTTP["HTTP Utilities<br/>postJsonToApi()<br/>createJsonResponseHandler()"]
        SCHEMA["Schema Validation<br/>asSchema()<br/>zodSchema()"]
        JSON["JSON & Security<br/>secureJsonParse()<br/>validateDownloadUrl()"]
        DOWNLOAD["Download Utilities<br/>downloadBlob()<br/>fetchWithValidatedRedirects()"]
        STREAM["Stream Processing<br/>parseJsonEventStream()<br/>extractLines()"]
        TOOLS["Tool Infrastructure<br/>StreamingToolCallTracker<br/>createProviderDefinedToolFactory"]
    end
    
    subgraph "Provider_Interface"
        SPEC["@ai-sdk/provider<br/>LanguageModelV4<br/>EmbeddingModelV4"]
    end
    
    OPENAI --> HTTP
    OPENAI --> SCHEMA
    OPENAI --> TOOLS
    
    ANTHROPIC --> HTTP
    ANTHROPIC --> SCHEMA
    
    GOOGLE --> HTTP
    GOOGLE --> SCHEMA
    
    HTTP --> SPEC
    SCHEMA --> SPEC
    DOWNLOAD --> SPEC
    STREAM --> SPEC
```

Sources: [packages/provider-utils/src/index.ts:1-154]()

### Package Exports and Infrastructure

The package exports a broad set of utilities classified by category, facilitating widespread usage across providers. Key exports and their roles include:

| Export Category        | Key Entities                                                                                           |
|-----------------------|-----------------------------------------------------------------------------------------------------|
| **HTTP/API Utilities**  | `postJsonToApi`, `postMultipartStreamToApi`, `createJsonResponseHandler`, `loadApiKey`, `fetchWithValidatedRedirects` |
| **Response Handlers**   | `createJsonResponseHandler`, `createJsonErrorResponseHandler`, `createEventSourceResponseHandler`    |
| **Schema and Validation** | `asSchema()`, `zodSchema()`, `jsonSchema()`, `lazySchema()`, `FlexibleSchema`                     |
| **Security & Downloads** | `validateDownloadUrl()`, `downloadBlob()`, `readResponseWithSizeLimit()`, `cancelResponseBody()`   |
| **Streaming & Parsing** | `parseJsonEventStream()`, `extractLines()`                                                           |
| **Tool Support**        | `StreamingToolCallTracker`, `createProviderDefinedToolFactory()`, `createProviderExecutedToolFactory()` |
| **Miscellaneous**       | `serializeModelOptions()`, `generateId()`, `createIdGenerator()`                                     |

These exports are organized mainly in the package entry at `packages/provider-utils/src/index.ts` and support critical shared functionality needed by virtually all AI providers.

Sources: [packages/provider-utils/src/index.ts:1-154]()

---

## HTTP and API Utilities

### Request and Response Handling

The package centralizes HTTP API interactions for providers:

- **Sending Requests**: Functions like `postJsonToApi` allow sending JSON payloads safely to provider endpoints with features such as automatic header normalization, timeout and signal support, and user-agent injection reflecting environment and SDK version.
- **Multipart Streaming Support**: `postMultipartStreamToApi` supports streaming large payloads in deterministic multipart uploads with proper teardown semantics on failure.
- **Response Handlers**: Core response handling functions process HTTP responses and parse data according to schemas:
  - `createJsonResponseHandler` parses full JSON responses validating against flexible schemas.
  - `createJsonErrorResponseHandler` detects and reformats error responses from APIs, decoding error schemas into informative exceptions.
  - Streaming handlers like `createEventSourceResponseHandler` parse JSON event streams for server-sent event APIs.
  - A binary stream response handler supports streaming raw binary data for media or file downloads.
- **WebSocket Support**: Utilities like `connectToWebSocket` offer reusable logic to handle WebSocket connection lifecycle, stream reading, and integration into streaming API providers.
- **User-Agent Context**: `getRuntimeEnvironmentUserAgent` injects SDK version and runtime environment details into outbound requests.

These utilities aim to deliver robust, retry-friendly, and schema-aware communication for flexible data exchange with provider services.

Sources: [packages/provider-utils/src/index.ts:1-154]()

---

## Tool and Schema Infrastructure

### Flexible Schema System & Valibot Integration

A core provider-utils feature is its unified **Flexible Schema system** which supports multiple schema validation libraries under a common interface to describe and validate structured API data.

```mermaid
classDiagram
    class FlexibleSchema {
        <<Union>>
        +validate(value): ValidationResult
    }
    
    class Schema {
        +jsonSchema: JSONSchema7
        +validate(value): ValidationResult
    }
    
    class ZodSchema {
        <<External>>
    }
    
    class StandardSchema {
        <<StandardSchemaV1>>
    }
    
    class ValibotIntegration {
        <<@ai-sdk/valibot>>
    }
    
    FlexibleSchema <|-- Schema
    FlexibleSchema <|-- ZodSchema
    FlexibleSchema <|-- StandardSchema
    FlexibleSchema <|-- LazySchema
    StandardSchema <|-- ValibotIntegration
    
    Schema : +asSchema(flexible)
    Schema : +zodSchema(zod)
    Schema : +jsonSchema(raw)
```

Sources: [packages/provider-utils/src/schema.ts:1-112](), [packages/valibot/package.json:1-68]()

- **`asSchema()`**: Converts any supported schema object to the internal `Schema` interface, enabling flexible input such as JSON Schema, Zod, or Valibot validators [packages/provider-utils/src/schema.ts:103-112]().
- **`zodSchema()`**: Specifically converts Zod schemas to JSON Schema format and enables recursive schema references [packages/provider-utils/src/schema.ts:106-106]().
- **`lazySchema()`**: Defers schema initialization (useful for large schemas or performance-sensitive startup) [packages/provider-utils/src/schema.ts:105-105]().
- **Standard and Valibot Support**: Incorporates compatibility with Standard Schema V1 and experimental integration with the Valibot validation library (`@ai-sdk/valibot`) and its JSON schema generation plugin `@valibot/to-json-schema` [packages/valibot/package.json:33-48]().

This schema system enables providers to define and validate structured outputs, input validations, and error shapes interoperably.

### Tool Execution Infrastructure

The package also provides core utilities to enable tool calling and execution workflows within providers:

- **`StreamingToolCallTracker`**: A utility tracking partial streaming tool call data chunks, enabling accurate assembly of streaming tool call arguments and results irrespective of chunk indexing or missing parts [packages/provider-utils/src/index.ts:128-131]().
- **Provider Tool Factories**: Helper factory functions `createProviderDefinedToolFactory` and `createProviderExecutedToolFactory` streamline creation of provider-specific tool abstractions, supporting declarative tool definitions and execution tracking [packages/provider-utils/src/index.ts:82-90]().

Together, these features facilitate complex multi-step tool invocation patterns, especially streaming tool executions, which many providers now support.

Sources: [packages/provider-utils/src/index.ts:82-131]()

---

## Security and SSRF Protection

Given providers often need to download files or images specified by external URLs (e.g., for multimodal inputs), the SDK must robustly defend against Server-Side Request Forgery (SSRF) and unsafe downloads.

### Download and URL Validation Protections

- **`validateDownloadUrl()`**: Fully inspects and rejects unsafe URLs before download, blocking private IP ranges, loopback addresses, and link-local metadata IPs [packages/provider-utils/src/index.ts:144-144]().
- **`fetchWithValidatedRedirects()`**: Proxies fetch operations to manually follow redirects and validates each redirect target's URL is safe, preventing SSRF via redirect chains [packages/provider-utils/src/index.ts:40-42](), [packages/provider-utils/src/fetch-with-validated-redirects.test.ts:123-158]().
- **Response Size Limits**: `readResponseWithSizeLimit()` enforces a maximum download size (default 100 MiB) to avoid memory exhaustion from unbounded responses [packages/provider-utils/src/index.ts:93-95]().
- **Socket Cleanup**: `cancelResponseBody()` forcibly releases underlying network sockets when a response body stream is cancelled or abandoned, conserving resources and preventing leaks [packages/provider-utils/src/index.ts:91-91]().

These layers of defensive coding mitigate multiple vectors of SSRF and unsafe external content ingestion during provider operations.

Sources: [packages/provider-utils/src/index.ts:40-42, 91-95, 144](), [packages/provider-utils/src/fetch-with-validated-redirects.test.ts:1-220]()

---

## Common Infrastructure Logic

`provider-utils` also centralizes many reusable utilities and policies supporting provider implementation consistency and reliability:

- **Reasoning Parameter Mapping**: Functions like `mapReasoningToProviderBudget()` and `mapReasoningToProviderEffort()` transform abstract reasoning hints into provider-specific budget or effort parameters [packages/provider-utils/src/index.ts:68-71]().
- **Serialization Helpers**: To support durability and workflow serialization boundaries, utilities like `serializeModelOptions()` provide serializers compatible across provider calls [packages/provider-utils/src/index.ts:113-113]().
- **Media Type Detection**: Functions `detectMediaType()` and `resolveFullMediaType()` decode MIME types and file suffixes safely, used when processing file attachments or image data within language model calls [packages/provider-utils/src/index.ts:28-31, 98-98]().
- **ID Generation**: Utilities `generateId()` and `createIdGenerator()` produce consistent unique identifiers for requests, messages, and tool calls, enhancing traceability and debugging [packages/provider-utils/src/index.ts:49-49]().

These utilities provide foundational infrastructure enabling smooth, consistent, and extensible provider implementations across the SDK.

Sources: [packages/provider-utils/src/index.ts:28-31, 49, 68-71, 98, 113]()

---

## Component Mapping

```mermaid
flowchart चाहें
  subgraph Natural_Language_Concepts["Natural Language Space"]
    NL_Requests[""API Requests & HTTP interactions""]
    NL_Streaming[""Streaming responses & event parsing""]
    NL_Security[""Download validation & SSRF protection""]
    NL_Schemas[""Schema validation (structured output)""]
    NL_Tools[""Tool execution & streaming tool calls""]
  end

  subgraph Codebase_Entities["Code Entity Space"]
    CU_postJson["postJsonToApi()"]
    CU_responseHandler["createJsonResponseHandler()"]
    CU_eventStreamHandler["createEventSourceResponseHandler()"]
    CU_validateDownload["validateDownloadUrl()"]
    CU_fetchRedirects["fetchWithValidatedRedirects()"]
    CU_schemaSystem["asSchema(), zodSchema(), lazySchema()"]
    CU_streamingToolTracker["StreamingToolCallTracker"]
    CU_createProviderToolFactory["createProviderDefinedToolFactory()"]
  end
  
  NL_Requests --> CU_postJson
  NL_Requests --> CU_responseHandler
  NL_Streaming --> CU_eventStreamHandler
  NL_Security --> CU_validateDownload
  NL_Security --> CU_fetchRedirects
  NL_Schemas --> CU_schemaSystem
  NL_Tools --> CU_streamingToolTracker
  NL_Tools --> CU_createProviderToolFactory
```

```mermaid
flowchart TD
  PROVIDER_UTILS["@ai-sdk/provider-utils"]
  CORE_SDK["@ai-sdk/provider"]
  PROVIDER_OPENAI["@ai-sdk/openai"]
  PROVIDER_ANTHROPIC["@ai-sdk/anthropic"]
  PROVIDER_GOOGLE["@ai-sdk/google"]
  
  PROVIDER_UTILS -->|Implements HTTP, Schema, Security| CORE_SDK
  PROVIDER_OPENAI -->|Depends on Utils| PROVIDER_UTILS
  PROVIDER_ANTHROPIC -->|Depends on Utils| PROVIDER_UTILS
  PROVIDER_GOOGLE -->|Depends on Utils| PROVIDER_UTILS
```

Sources: [packages/provider-utils/src/index.ts:1-154]()

---

## References

- `packages/provider-utils/src/index.ts`
- `packages/provider-utils/src/schema.ts`
- `packages/provider-utils/src/fetch-with-validated-redirects.test.ts`
- `packages/valibot/package.json`

---

# Page: LangChain and LlamaIndex Adapters

# LangChain and LlamaIndex Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/06-adapters/01-langchain.mdx](content/providers/06-adapters/01-langchain.mdx)
- [examples/ai-functions/src/stream-text/langchain/suppress-lifecycle-chunks.ts](examples/ai-functions/src/stream-text/langchain/suppress-lifecycle-chunks.ts)
- [examples/next-langchain/.env.local.example](examples/next-langchain/.env.local.example)
- [examples/next-langchain/README.md](examples/next-langchain/README.md)
- [examples/next-langchain/app/api/image-generation/route.ts](examples/next-langchain/app/api/image-generation/route.ts)
- [examples/next-langchain/app/api/multimodal/route.ts](examples/next-langchain/app/api/multimodal/route.ts)
- [examples/next-langchain/app/constants.ts](examples/next-langchain/app/constants.ts)
- [examples/next-langchain/app/image-generation/page.tsx](examples/next-langchain/app/image-generation/page.tsx)
- [examples/next-langchain/app/layout.tsx](examples/next-langchain/app/layout.tsx)
- [examples/next-langchain/app/multimodal/page.tsx](examples/next-langchain/app/multimodal/page.tsx)
- [examples/next-langchain/components/message-parts/file.tsx](examples/next-langchain/components/message-parts/file.tsx)
- [examples/next-langchain/public/images/constitution.jpg](examples/next-langchain/public/images/constitution.jpg)
- [examples/next-langchain/public/images/empire-state-building.jpg](examples/next-langchain/public/images/empire-state-building.jpg)
- [packages/langchain/README.md](packages/langchain/README.md)
- [packages/langchain/src/__snapshots__/langgraph-hitl-request-1.json](packages/langchain/src/__snapshots__/langgraph-hitl-request-1.json)
- [packages/langchain/src/__snapshots__/langgraph-hitl-request-2.json](packages/langchain/src/__snapshots__/langgraph-hitl-request-2.json)
- [packages/langchain/src/__snapshots__/react-agent-tool-calling.json](packages/langchain/src/__snapshots__/react-agent-tool-calling.json)
- [packages/langchain/src/adapter.test-d.ts](packages/langchain/src/adapter.test-d.ts)
- [packages/langchain/src/adapter.test.ts](packages/langchain/src/adapter.test.ts)
- [packages/langchain/src/adapter.ts](packages/langchain/src/adapter.ts)
- [packages/langchain/src/index.ts](packages/langchain/src/index.ts)
- [packages/langchain/src/stream-callbacks.ts](packages/langchain/src/stream-callbacks.ts)
- [packages/langchain/src/types.ts](packages/langchain/src/types.ts)
- [packages/langchain/src/utils.test.ts](packages/langchain/src/utils.test.ts)
- [packages/langchain/src/utils.ts](packages/langchain/src/utils.ts)

</details>



## Purpose and Scope

The `@ai-sdk/langchain` and `@ai-sdk/llamaindex` packages provide adapter layers that bridge the LangChain, LangGraph, and LlamaIndex ecosystems with the AI SDK's UI framework layer. These adapters enable applications to consume streams from LangChain agents, LangGraph workflows, and LlamaIndex chat engines while using the AI SDK's `useChat`, `useCompletion`, and other UI hooks. They convert framework-specific stream formats into the standardized `UIMessageStream` format that AI SDK UI components expect.

Sources: [packages/langchain/README.md:1-20]()

---

## Package Overview

Both adapter packages follow a consistent structure and versioning scheme, aligned with the core `ai` package:

| Package | Version | Peer Dependencies |
|---------|---------|-------------------|
| `@ai-sdk/langchain` | `3.0.93` | `@langchain/core >=1.0.0`, `@langchain/langgraph >=0.2.0` (optional) |
| `@ai-sdk/llamaindex` | `3.0.93` | None specified |

Both packages depend on the core `ai` package (workspace dependency) and provide ESM and TypeScript declaration exports. All packages are ESM-only (`"type": "module"`).

Sources: [packages/langchain/src/adapter.test.ts:1-10]()

---

## LangChain Adapter Architecture

### Core Conversion Functions

The LangChain adapter provides bi-directional conversion between AI SDK and LangChain data structures.

#### 1. `toBaseMessages` and `convertModelMessages`
These functions transform AI SDK message formats into LangChain's `BaseMessage` objects (e.g., `SystemMessage`, `AIMessage`, `HumanMessage`, `ToolMessage`). 

- `toBaseMessages` first calls `convertToModelMessages` from the core `ai` package before performing the LangChain conversion [packages/langchain/src/adapter.ts:68-73]().
- `convertModelMessages` iterates through `ModelMessage` roles and maps them to corresponding LangChain classes [packages/langchain/src/adapter.ts:81-116]().
- `convertToolResultPart` handles the conversion of tool outputs, supporting text, JSON, and complex content blocks [packages/langchain/src/utils.ts:142-170]().

#### 2. `toUIMessageStream`
The primary bridge for streaming, accepting LangChain streams and converting them to the AI SDK's `UIMessageStream` format. It supports `ToUIMessageStreamOptions` extending `StreamCallbacks` with `sendStart` and `sendFinish` lifecycle toggles [packages/langchain/src/adapter.ts:31-47]().

The adapter supports several stream types:
- **Direct model streams**: Streams of `AIMessageChunk` [packages/langchain/src/adapter.test.ts:27-38]().
- **LangGraph streams**: Streams of event tuples (e.g., `['messages', [...]]`) [packages/langchain/src/adapter.test.ts:40-62]().
- **streamEvents streams**: Granular events from LangChain's `streamEvents()` API [packages/langchain/src/adapter.test.ts:64-86]().

Sources: [packages/langchain/src/adapter.ts:31-116](), [packages/langchain/src/utils.ts:142-170](), [packages/langchain/src/adapter.test.ts:25-86]()

### Stream Conversion Flow

Title: LangGraph and LangChain Stream Conversion Architecture
```mermaid
graph LR
    subgraph "Natural_Language_and_Framework_Space"
        LANGCHAIN["AIMessageChunk"]
        LANGGRAPH["LangGraphStreamEventTuples"]
        STREAMEVENTS["streamEventsAPI"]
    end
    
    subgraph "Code_Entity_Space_(@ai-sdk/langchain)"
        CONVERTER["toUIMessageStream"]
        CALLBACKS["StreamCallbacks"]
        PARSER["parseLangGraphEvent"]
        PROCEVENT["processStreamEventsEvent"]
        NAMESPACE["createLangGraphNamespaceController"]
    end
    
    subgraph "AI_SDK_UI_Space"
        UISTREAM["UIMessageStream"]
        USECHAT["useChat"]
    end
    
    LANGCHAIN --> CONVERTER
    LANGGRAPH --> PARSER
    PARSER --> CONVERTER
    STREAMEVENTS --> PROCEVENT
    PROCEVENT --> CONVERTER
    
    CONVERTER --> CALLBACKS
    CONVERTER --> UISTREAM
    UISTREAM --> USECHAT
    
    CONVERTER -.-> NAMESPACE
    
    CALLBACKS -.-> APP["ApplicationLogic"]
```
Sources: [packages/langchain/src/adapter.ts:31-47](), [packages/langchain/src/utils.ts:40-46](), [packages/langchain/src/utils.ts:102-135]()

---

### StreamCallbacks Interface and Callbacks Transformer

The adapter provides `StreamCallbacks` for monitoring stream lifecycle events, along with `createCallbacksTransformer` for transform-stream based text monitoring [packages/langchain/src/stream-callbacks.ts:4-46]().

| Callback | Signature | Description |
|----------|-----------|-------------|
| `onStart` | `() => void` | Called when the stream initializes [packages/langchain/src/stream-callbacks.ts:5-6](). |
| `onToken` | `(token: string) => void` | Called for each individual token chunk [packages/langchain/src/stream-callbacks.ts:8-9](). |
| `onText` | `(text: string) => void` | Called for each aggregated text chunk [packages/langchain/src/stream-callbacks.ts:11-12](). |
| `onFinal` | `(completion: string) => void` | Called when stream closes with aggregated text [packages/langchain/src/stream-callbacks.ts:14-15](). |
| `onFinish` | `(state?: TState) => void` | Called on successful completion. For LangGraph, includes the final state [packages/langchain/src/stream-callbacks.ts:17-21](). |
| `onError` | `(error: Error) => void` | Called when the stream encounters an error [packages/langchain/src/stream-callbacks.ts:23-24](). |
| `onAbort` | `() => void` | Called when the stream is aborted [packages/langchain/src/stream-callbacks.ts:26-27](). |

Sources: [packages/langchain/src/stream-callbacks.ts:1-28]()

---

### LangGraph and `streamEvents` Integration

#### parseLangGraphEvent Helper
The `parseLangGraphEvent` helper function normalizes LangGraph event tuples into a standard `[namespace, type, data]` format, handling both 2-element and 3-element variants [packages/langchain/src/utils.ts:40-46]().

#### Granular Event Streaming
The adapter supports LangChain's `streamEvents()` (v2), processing internal model events like `on_chat_model_start` and `on_chat_model_stream` [packages/langchain/src/adapter.ts:175-225](). Key capabilities include:
- **Reasoning Content**: Extracts thinking/reasoning blocks from chunks.
- **Tool Execution**: Maps tool lifecycle events to UI message chunks.
- **Custom Data**: LangChain tools can emit custom events via `config.writer()`, mapped to custom data events.
- **Citation Annotations**: Surfaced as spec-compliant source UI message parts with `NormalizedCitation` metadata [packages/langchain/src/types.ts:56-63]().
- **Human-in-the-Loop (HITL)**: Supports tool-approval responses and tracks emitted tool calls for interrupt handling [packages/langchain/src/types.ts:12-51]().

Title: LangGraph Event Processing Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Framework_Output"
        TUPLE["EventTupleEventTypeDataMetadata"]
        EVENT_OBJ["streamEventsObjectEventDataRunId"]
    end
    
    subgraph "Code_Entity_Processing"
        PARSE["parseLangGraphEvent"]
        PROCEV["processStreamEventsEvent"]
        REASON["extractReasoningFromContentBlocks"]
        NAMESPACE["getLangGraphProviderMetadata"]
    end
    
    subgraph "AI_SDK_Stream_Entities"
        EMIT["EmitUIMessageChunkTextDeltaReasoningDeltaDataCustomSourceUrlSourceDocument"]
    end
    
    TUPLE --> PARSE
    EVENT_OBJ --> PROCEV
    PARSE --> NAMESPACE
    NAMESPACE --> EMIT
    PROCEV --> REASON
    REASON --> EMIT
```
Sources: [packages/langchain/src/adapter.ts:145-225](), [packages/langchain/src/utils.ts:40-58](), [packages/langchain/src/types.ts:12-51]()

---

### Multimodal Support

The adapter provides extensive support for multimodal inputs and outputs:
- **User Content**: `convertUserContent` handles text, images (URL, base64, Uint8Array, ArrayBuffer), and files [packages/langchain/src/utils.ts:17-20]().
- **Image Conversion**: `convertImageToContentBlock` automatically formats images into LangChain's `ContentBlock.Multimodal.Image` structure [packages/langchain/src/utils.ts:218-256]().
- **Assistant Content**: `convertAssistantContent` handles text and tool calls [packages/langchain/src/utils.ts:177-205]().
- **Image Generation**: Supports handling image generation tool outputs via `ImageGenerationOutput` [packages/langchain/src/types.ts:85-107]().

Sources: [packages/langchain/src/utils.ts:177-256](), [packages/langchain/src/types.ts:85-107]()

---

### LangSmith Deployment Transport

The `LangSmithDeploymentTransport` class implements the `ChatTransport` interface, enabling direct browser-to-LangGraph communication without a dedicated backend proxy.

Sources: [examples/next-langchain/README.md:125-131]()

---

## LlamaIndex Adapter

The `@ai-sdk/llamaindex` package provides stream conversion for LlamaIndex `ChatEngine` and `QueryEngine` results, wrapping LlamaIndex streams for use with AI SDK UI components via `toUIMessageStream`.

Sources: [packages/langchain/README.md:1-20]()

---

## Integration Pattern

Both adapters follow a consistent integration pattern where framework-specific logic executes on the backend, while the AI SDK manages the streaming protocol and frontend state.

Title: End-to-End Integration Architecture
```mermaid
graph TD
    subgraph "Backend_Node_Runtime"
        AGENT["LangChainLlamaIndexEngine"]
        ADAPTER["toUIMessageStream"]
        PROTOCOL["createUIMessageStreamResponse"]
    end
    
    subgraph "Frontend_Browser"
        USECHAT["useChatuseCompletion"]
        UI["RenderedMessageList"]
    end
    
    AGENT -->|"NativeStream"| ADAPTER
    ADAPTER -->|"UIMessageStream"| PROTOCOL
    PROTOCOL -->|"HTTPStream"| USECHAT
    USECHAT --> UI
```
Sources: [packages/langchain/README.md:14-29](), [packages/langchain/src/adapter.ts:31-47]()

---

## Development and Testing

Both adapter packages include testing infrastructure for standard Node.js and Edge environments:
- **Unit Testing**: Tests verify conversion logic for messages, tool results, and stream chunks [packages/langchain/src/adapter.test.ts:25-130](), [packages/langchain/src/utils.test.ts:88-180]().
- **LangGraph Fixtures**: Complex fixtures ensure real-world compatibility with agents and interruptions [packages/langchain/src/adapter.test.ts:20-23]().

Sources: [packages/langchain/src/adapter.test.ts:25-130](), [packages/langchain/src/utils.test.ts:88-180]()

---

# Page: Vercel AI Gateway

# Vercel AI Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture/model-capabilities.md](architecture/model-capabilities.md)
- [content/docs/02-foundations/02-providers-and-models.mdx](content/docs/02-foundations/02-providers-and-models.mdx)
- [content/docs/07-reference/01-ai-sdk-core/12-stream-speech.mdx](content/docs/07-reference/01-ai-sdk-core/12-stream-speech.mdx)
- [content/providers/01-ai-sdk-providers/00-ai-gateway.mdx](content/providers/01-ai-sdk-providers/00-ai-gateway.mdx)
- [content/providers/01-ai-sdk-providers/index.mdx](content/providers/01-ai-sdk-providers/index.mdx)
- [packages/ai/scripts/check-bundle-size.ts](packages/ai/scripts/check-bundle-size.ts)
- [packages/ai/src/error/no-speech-generated-error.ts](packages/ai/src/error/no-speech-generated-error.ts)
- [packages/ai/src/generate-speech/index.ts](packages/ai/src/generate-speech/index.ts)
- [packages/ai/src/generate-speech/is-streaming-speech-model.ts](packages/ai/src/generate-speech/is-streaming-speech-model.ts)
- [packages/ai/src/generate-speech/stream-speech-result.ts](packages/ai/src/generate-speech/stream-speech-result.ts)
- [packages/gateway/CHANGELOG.md](packages/gateway/CHANGELOG.md)
- [packages/gateway/package.json](packages/gateway/package.json)
- [packages/gateway/scripts/generate-model-settings.ts](packages/gateway/scripts/generate-model-settings.ts)
- [packages/gateway/src/errors/as-gateway-error.test.ts](packages/gateway/src/errors/as-gateway-error.test.ts)
- [packages/gateway/src/errors/as-gateway-error.ts](packages/gateway/src/errors/as-gateway-error.ts)
- [packages/gateway/src/gateway-decision-model-settings.ts](packages/gateway/src/gateway-decision-model-settings.ts)
- [packages/gateway/src/gateway-embedding-model-settings.ts](packages/gateway/src/gateway-embedding-model-settings.ts)
- [packages/gateway/src/gateway-embedding-model.test.ts](packages/gateway/src/gateway-embedding-model.test.ts)
- [packages/gateway/src/gateway-embedding-model.ts](packages/gateway/src/gateway-embedding-model.ts)
- [packages/gateway/src/gateway-fetch-metadata.test.ts](packages/gateway/src/gateway-fetch-metadata.test.ts)
- [packages/gateway/src/gateway-fetch-metadata.ts](packages/gateway/src/gateway-fetch-metadata.ts)
- [packages/gateway/src/gateway-image-model-settings.ts](packages/gateway/src/gateway-image-model-settings.ts)
- [packages/gateway/src/gateway-image-model.test.ts](packages/gateway/src/gateway-image-model.test.ts)
- [packages/gateway/src/gateway-image-model.ts](packages/gateway/src/gateway-image-model.ts)
- [packages/gateway/src/gateway-language-model-settings.ts](packages/gateway/src/gateway-language-model-settings.ts)
- [packages/gateway/src/gateway-language-model.test.ts](packages/gateway/src/gateway-language-model.test.ts)
- [packages/gateway/src/gateway-language-model.ts](packages/gateway/src/gateway-language-model.ts)
- [packages/gateway/src/gateway-model-entry.ts](packages/gateway/src/gateway-model-entry.ts)
- [packages/gateway/src/gateway-provider-options.test-d.ts](packages/gateway/src/gateway-provider-options.test-d.ts)
- [packages/gateway/src/gateway-provider-options.test.ts](packages/gateway/src/gateway-provider-options.test.ts)
- [packages/gateway/src/gateway-provider-options.ts](packages/gateway/src/gateway-provider-options.ts)
- [packages/gateway/src/gateway-provider.test-d.ts](packages/gateway/src/gateway-provider.test-d.ts)
- [packages/gateway/src/gateway-provider.test.ts](packages/gateway/src/gateway-provider.test.ts)
- [packages/gateway/src/gateway-provider.ts](packages/gateway/src/gateway-provider.ts)
- [packages/gateway/src/gateway-realtime-auth.ts](packages/gateway/src/gateway-realtime-auth.ts)
- [packages/gateway/src/gateway-realtime-model-settings.ts](packages/gateway/src/gateway-realtime-model-settings.ts)
- [packages/gateway/src/gateway-reranking-model-settings.ts](packages/gateway/src/gateway-reranking-model-settings.ts)
- [packages/gateway/src/gateway-reranking-model.ts](packages/gateway/src/gateway-reranking-model.ts)
- [packages/gateway/src/gateway-speech-model-settings.ts](packages/gateway/src/gateway-speech-model-settings.ts)
- [packages/gateway/src/gateway-speech-model-stream.test.ts](packages/gateway/src/gateway-speech-model-stream.test.ts)
- [packages/gateway/src/gateway-speech-model.test.ts](packages/gateway/src/gateway-speech-model.test.ts)
- [packages/gateway/src/gateway-speech-model.ts](packages/gateway/src/gateway-speech-model.ts)
- [packages/gateway/src/gateway-stream-errors.ts](packages/gateway/src/gateway-stream-errors.ts)
- [packages/gateway/src/gateway-transcription-model-settings.ts](packages/gateway/src/gateway-transcription-model-settings.ts)
- [packages/gateway/src/gateway-transcription-model.test.ts](packages/gateway/src/gateway-transcription-model.test.ts)
- [packages/gateway/src/gateway-transcription-model.ts](packages/gateway/src/gateway-transcription-model.ts)
- [packages/gateway/src/gateway-video-model-settings.ts](packages/gateway/src/gateway-video-model-settings.ts)
- [packages/gateway/src/gateway-video-model.test.ts](packages/gateway/src/gateway-video-model.test.ts)
- [packages/gateway/src/gateway-video-model.ts](packages/gateway/src/gateway-video-model.ts)
- [packages/gateway/src/index.ts](packages/gateway/src/index.ts)
- [tools/generate-model-capabilities-docs.mjs](tools/generate-model-capabilities-docs.mjs)
- [tools/model-capabilities-docs/load-catalog.mjs](tools/model-capabilities-docs/load-catalog.mjs)
- [tools/model-capabilities-docs/providers.mjs](tools/model-capabilities-docs/providers.mjs)
- [tools/model-capabilities-docs/render-tables.mjs](tools/model-capabilities-docs/render-tables.mjs)

</details>



The `@ai-sdk/gateway` package provides a unified interface to access models from multiple AI providers—such as OpenAI, Anthropic, Google, Meta, and xAI—through a single entry point. It simplifies multi-provider architectures by standardizing authentication, routing, and observability, while offering advanced features like spend reporting, generation information retrieval, OIDC authentication, and server-side tool execution.

## Architecture and Data Flow

The `@ai-sdk/gateway` package implements the `ProviderV4` interface (`[packages/gateway/src/gateway-provider.ts:80-80]()`) and acts as a proxy that routes SDK requests to the remote Vercel AI Gateway service. It manages authentication complexities—supporting API keys, Vercel access tokens, and automatic OIDC authentication on Vercel deployments (`[content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:126-197]()`)—and translates standard AI SDK calls into the gateway's internal protocol for forwarding to upstream providers.

### System Architecture

The following diagram demonstrates how `GatewayProvider` bridges core SDK functions to the remote Vercel AI Gateway service and integrates authentication and HTTP request handling using code entities:

```mermaid
graph TD
    subgraph "Consumer Space"
        GenerateText["generateText / streamText"] --> LangModel["GatewayLanguageModel"]
        EmbedText["embed / embedMany"] --> EmbedModel["GatewayEmbeddingModel"]
        RerankDocs["rerank"] --> RerankModel["GatewayRerankingModel"]
        TextToSpeech["generateSpeech"] --> SpeechModel["GatewaySpeechModel"]
        TranscribeAudio["transcribe"] --> TranscriptionModel["GatewayTranscriptionModel"]
        GenerateImage["generateImage"] --> ImageModel["GatewayImageModel"]
        GenerateVideo["generateVideo"] --> VideoModel["GatewayVideoModel"]
    end

    subgraph "SDK Gateway Package (@ai-sdk/gateway)"
        LangModel --> PostApi["postJsonToApi"]
        EmbedModel --> PostApi
        RerankModel --> PostApi
        SpeechModel --> PostApi
        TranscriptionModel --> PostApi
        ImageModel --> PostApi
        VideoModel --> PostApi

        CreateGateway["createGateway"] --> GetAuthToken["getGatewayAuthToken"]
        GetAuthToken --> AuthMethod["Vercel OIDC / API Key"]
    end

    subgraph "Remote Service"
        PostApi -- "HTTPS /v4/ai" --> GatewayService["Vercel AI Gateway Service"]
        GatewayService -- "Routing" --> UpstreamProvider["Upstream Provider (OpenAI/Anthropic/etc.)"]
    end

    PostApi -.-> GetAuthToken
```

*Title: System Architecture of @ai-sdk/gateway*

Sources: [packages/gateway/src/gateway-provider.ts:1-79](), [packages/gateway/src/gateway-language-model.ts:75-113](), [content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:8-17,85-183]()

## GatewayProvider Interface

The `GatewayProvider` extends the standard AI SDK `ProviderV4` interface (`[packages/gateway/src/gateway-provider.ts:80-80]()`) and offers specialized methods for different model categories and administrative operations. It supports calling models by their gateway-specific model ID strings, which follow the `"creator/model-name"` format.

```typescript
export interface GatewayProvider extends ProviderV4 {
  (modelId: GatewayModelId): LanguageModelV4;

  chat(modelId: GatewayModelId): LanguageModelV4;
  languageModel(modelId: GatewayModelId): LanguageModelV4;

  experimental_batch(): BatchV4<{ text: GatewayModelId }>;

  getAvailableModels(): Promise<GatewayFetchMetadataResponse>;
  getCredits(): Promise<GatewayCreditsResponse>;
  getSpendReport(params: GatewaySpendReportParams): Promise<GatewaySpendReportResponse>;
  getGenerationInfo(params: GatewayGenerationInfoParams): Promise<GatewayGenerationInfo>;

  embedding(modelId: GatewayEmbeddingModelId): EmbeddingModelV4;
  embeddingModel(modelId: GatewayEmbeddingModelId): EmbeddingModelV4;

  image(modelId: GatewayImageModelId): ImageModelV4;
  imageModel(modelId: GatewayImageModelId): ImageModelV4;

  video(modelId: GatewayVideoModelId): Experimental_VideoModelV4;
  videoModel(modelId: GatewayVideoModelId): Experimental_VideoModelV4;

  reranking(modelId: GatewayRerankingModelId): RerankingModelV4;
  rerankingModel(modelId: GatewayRerankingModelId): RerankingModelV4;

  speech(modelId: GatewaySpeechModelId): SpeechModelV4;
  speechModel(modelId: GatewaySpeechModelId): SpeechModelV4;

  transcription(modelId: GatewayTranscriptionModelId): TranscriptionModelV4;
  transcriptionModel(modelId: GatewayTranscriptionModelId): TranscriptionModelV4;

  tools: typeof gatewayTools;
}
```

### Key Capabilities

- **Model Creation**: Provides methods to instantiate models for text generation (`chat`, `languageModel`), embedding, image, video, reranking, speech, and transcription types (`[packages/gateway/src/gateway-provider.ts:80-205]()`).
- **Batch Processing**: Offers experimental batch processing capabilities via `experimental_batch()` (`[packages/gateway/src/gateway-provider.ts:94-94]()`).
- **Administrative APIs**: Supports querying available models, user credits, spend reports, and detailed generation info (`[packages/gateway/src/gateway-provider.ts:99-120]()`).
- **Server Tools**: Exposes server-executed tools (`gatewayTools`) integrated into the gateway workflow (`[packages/gateway/src/gateway-provider.ts:59-59]`, `[packages/gateway/src/gateway-tools.ts:1-15]()`).

Sources: [packages/gateway/src/gateway-provider.ts:69-205](), [packages/gateway/src/gateway-tools.ts:1-15]()

## Routing and Generated Model Settings

The AI Gateway routes requests based on fully-qualified model identifiers following the `"creator/model-name"` format. The available model IDs span multiple providers and model types, and are maintained via generated model settings scripts (`[packages/gateway/package.json:30-30]()`).

### Model ID Types and Generated Settings

The package defines strongly-typed union types for each model category:
- **`GatewayModelId`**: Language model identifiers such as `alibaba/qwen-3-14b`, `anthropic/claude-sonnet-5`, `openai/gpt-4.1`, `deepseek/deepseek-r1`, etc. (`[packages/gateway/src/gateway-language-model-settings.ts:1-208]()`).
- **`GatewayImageModelId`**: Image model identifiers such as `bfl/flux-2-pro`, `openai/gpt-image-2`, `recraft/recraft-v4`, etc. (`[packages/gateway/src/gateway-image-model-settings.ts:1-39]()`).
- **`GatewayVideoModelId`**: Video model identifiers such as `alibaba/wan-v3.0-video`, `google/veo-3.1-generate-001`, `klingai/kling-v3.0-t2v`, etc. (`[packages/gateway/src/gateway-video-model-settings.ts:1-41]()`).

These settings files are automatically or semi-automatically regenerated using scripts like `pnpm generate-model-settings` (`[packages/gateway/package.json:30-30]()`) to keep the TypeScript types synchronized with the upstream Gateway service catalog.

Sources: [packages/gateway/src/gateway-language-model-settings.ts:1-208](), [packages/gateway/src/gateway-image-model-settings.ts:1-39](), [packages/gateway/src/gateway-video-model-settings.ts:1-41](), [packages/gateway/package.json:30-30]()

## Gateway Provider Configuration Options

The `GatewayProviderOptions` type defines advanced runtime options passed to customize request routing, behavior, and telemetry (`[packages/gateway/src/gateway-provider-options.ts:49-130]()`):

| Option | Type | Description |
| ------ | ---- | ----------- |
| `byok` | `Record<string, Array<Record<string, unknown>>>` | Request-scoped Bring Your Own Key credentials override (`[packages/gateway/src/gateway-provider-options.ts:57-57]()`). |
| `caching` | `'auto'` | Enables automatic implicit caching behavior when supported (`[packages/gateway/src/gateway-provider-options.ts:60-60]()`). |
| `disallowPromptTraining` | `boolean` | Filters to providers that do not train on prompt data (`[packages/gateway/src/gateway-provider-options.ts:63-63]()`). |
| `has` | `Array<...>` | Restricts routing to models supporting specific capabilities like `'vision'`, `'reasoning'`, `'tool-use'` (`[packages/gateway/src/gateway-provider-options.ts:77-85]()`). |
| `models` | `string[]` | Fallback model slugs for routing priority (`[packages/gateway/src/gateway-provider-options.ts:100-100]()`). |
| `only` | `string[]` | Restricts usage to specific provider slugs (`[packages/gateway/src/gateway-provider-options.ts:103-103]()`). |
| `order` | `string[]` | Specifies provider attempt ordering for failover (`[packages/gateway/src/gateway-provider-options.ts:105-105]()`). |
| `serviceTier` | `'flex'` \| `'priority'` | Unified service tier intent (`[packages/gateway/src/gateway-provider-options.ts:117-117]()`). |
| `sort` | `'cost'` \| `'tps'` \| `'ttft'` | Sorts providers by cost, throughput, or time to first token (`[packages/gateway/src/gateway-provider-options.ts:120-120]()`). |
| `zeroDataRetention` | `boolean` | Filters to providers with zero data retention agreements (`[packages/gateway/src/gateway-provider-options.ts:129-129]()`). |

Sources: [packages/gateway/src/gateway-provider-options.ts:49-130]()

## Authentication Mechanisms

The Gateway supports multiple authentication modes handled internally by the provider implementation:

### 1. API Key or Vercel Access Token
- Configured via the `AI_GATEWAY_API_KEY` environment variable or passed directly to `createGateway()` (`[content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:72-105]()`).
- Supports multi-team scoping via the `teamIdOrSlug` option, sending the `x-vercel-ai-gateway-team` header (`[content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:106-110]()`, `[packages/gateway/src/gateway-headers.ts:1-3]()`).

### 2. Vercel OIDC Authentication (OpenID Connect)
- Automatically used when deployed on Vercel infrastructure without manual configuration (`[content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:172-183]()`).
- Relies on `@vercel/oidc` (`[packages/gateway/package.json:49-49]()`) to acquire and refresh short-lived identity tokens.
- In local development, managed via `vercel dev` or refreshed using `vercel env pull` (`[content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:184-191]()`).
- Explicit API keys or access tokens always take precedence over OIDC tokens (`[content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:192-195]()`).

Sources: [packages/gateway/src/gateway-provider.ts:1-66](), [packages/gateway/src/gateway-headers.ts:1-3](), [content/providers/01-ai-sdk-providers/00-ai-gateway.mdx:114-197](), [packages/gateway/package.json:44-49]()

## Observability and Usage Reporting

The gateway provider exposes specialized functions to programmatically report telemetry, spend, and generation metadata:

- **Spend Reporting (`getSpendReport`)**: Aggregates spend, token usage, and request counts by dimension (`[packages/gateway/src/gateway-spend-report.ts:1-60]()`).
- **Generation Info (`getGenerationInfo`)**: Retrieves detailed performance, latency, and cost metadata for a specific generation ID (`[packages/gateway/src/gateway-generation-info.ts:1-32]()`).
- **Credits (`getCredits`)**: Queries available credit balances (`[packages/gateway/src/gateway-fetch-metadata.ts:1-50]()`).

```mermaid
classDiagram
    class GatewayProvider {
        +getSpendReport(params)
        +getGenerationInfo(params)
        +getCredits()
        +getAvailableModels()
    }
    class GatewaySpendReport {
        +getSpendReport(params)
    }
    class GatewayGenerationInfoFetcher {
        +getGenerationInfo(params)
    }
    class GatewayFetchMetadata {
        +getCredits()
        +getAvailableModels()
    }

    GatewayProvider --> GatewaySpendReport : "delegates to"
    GatewayProvider --> GatewayGenerationInfoFetcher : "delegates to"
    GatewayProvider --> GatewayFetchMetadata : "delegates to"
```

*Title: Observability Delegation Class Diagram*

Sources: [packages/gateway/src/gateway-provider.ts:82-120](), [packages/gateway/src/gateway-spend-report.ts:1-60](), [packages/gateway/src/gateway-generation-info.ts:1-32]()

## Implementation Details and Gateway Tools

Model implementations (`GatewayLanguageModel`, `GatewayEmbeddingModel`, etc.) proxy calls to `https://ai-gateway.vercel.sh/v4/ai` via `postJsonToApi` (`[packages/gateway/src/gateway-provider.ts:1-79]`, `[packages/gateway/src/gateway-language-model.ts:75-130]()`). 

Additionally, server-side tools are exposed via `gateway.tools` (`[packages/gateway/src/gateway-provider.ts:190-193]`, `[packages/gateway/src/gateway-tools.ts:1-15]()`), enabling seamless integration of gateway-managed server capabilities like web search and data retrieval without client-side execution overhead.

Sources: [packages/gateway/src/gateway-provider.ts:59-79,190-193](), [packages/gateway/src/gateway-language-model.ts:75-130](), [packages/gateway/src/gateway-tools.ts:1-15]()

---

# Page: Observability Integrations

# Observability Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/60-telemetry.mdx](content/docs/03-ai-sdk-core/60-telemetry.mdx)
- [packages/ai/src/telemetry/create-telemetry-dispatcher.test.ts](packages/ai/src/telemetry/create-telemetry-dispatcher.test.ts)
- [packages/ai/src/telemetry/create-telemetry-dispatcher.ts](packages/ai/src/telemetry/create-telemetry-dispatcher.ts)
- [packages/ai/src/telemetry/index.ts](packages/ai/src/telemetry/index.ts)
- [packages/ai/src/telemetry/telemetry.ts](packages/ai/src/telemetry/telemetry.ts)
- [packages/ai/src/telemetry/tracing-channel.test.ts](packages/ai/src/telemetry/tracing-channel.test.ts)
- [packages/ai/src/telemetry/tracing-channel.ts](packages/ai/src/telemetry/tracing-channel.ts)
- [packages/otel/CHANGELOG.md](packages/otel/CHANGELOG.md)
- [packages/otel/src/durable-span-ids.ts](packages/otel/src/durable-span-ids.ts)
- [packages/otel/src/gen-ai-format-messages.test.ts](packages/otel/src/gen-ai-format-messages.test.ts)
- [packages/otel/src/gen-ai-format-messages.ts](packages/otel/src/gen-ai-format-messages.ts)
- [packages/otel/src/index.ts](packages/otel/src/index.ts)
- [packages/otel/src/legacy-open-telemetry.test.ts](packages/otel/src/legacy-open-telemetry.test.ts)
- [packages/otel/src/legacy-open-telemetry.ts](packages/otel/src/legacy-open-telemetry.ts)
- [packages/otel/src/open-telemetry.test.ts](packages/otel/src/open-telemetry.test.ts)
- [packages/otel/src/open-telemetry.ts](packages/otel/src/open-telemetry.ts)
- [packages/otel/src/supplemental-attributes.ts](packages/otel/src/supplemental-attributes.ts)

</details>



## Purpose and Scope

This page documents third-party observability integrations—including Langfuse, Laminar, LangWatch, Braintrust, Helicone, PostHog, MLflow, Arize, Weave, Axiom, and Maxim—and explains how they connect to the AI SDK's OpenTelemetry-based telemetry infrastructure. It details the core interfaces, event dispatching mechanisms, and configuration options provided by `@ai-sdk/otel` and `ai`.

---

## 1. Core Architecture and Telemetry Foundations

The AI SDK decouples event generation from telemetry collection through the `Telemetry` interface [packages/ai/src/telemetry/telemetry.ts:191-230]() and `TelemetryDispatcher` [packages/ai/src/telemetry/telemetry.ts:138-185](). The `@ai-sdk/otel` package provides the `OpenTelemetry` implementation [packages/otel/src/open-telemetry.ts:164-180]() which translates lifecycle events into OpenTelemetry spans using the `@opentelemetry/api` tracer [packages/otel/src/open-telemetry.ts:173-178]().

### Natural Language to Code Entity Space: Architecture Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["TextGenerationCall"]
        NL2["ToolExecution"]
        NL3["ModelProviderRequest"]
    end

    subgraph "CodeEntitySpace"
        CE1["generateText / streamText"]
        CE2["OpenTelemetry.executeTool"]
        CE3["OpenTelemetry.executeLanguageModelCall"]
        CE4["createTelemetryDispatcher"]
        CE5["OpenTelemetry class"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> CE4
    CE4 --> CE5
    CE5 --> CE2
    CE5 --> CE3
```
*Sources: [content/docs/03-ai-sdk-core/60-telemetry.mdx:8-30](), [packages/ai/src/telemetry/telemetry.ts:191-230](), [packages/otel/src/open-telemetry.ts:164-180]()*

---

## 2. Third-Party Observability Integrations & Platform Mapping

Third-party observability platforms capture traces, metrics, and generations from the AI SDK either by registering OpenTelemetry span processors and exporters with the global OpenTelemetry SDK, or by integrating directly via the `Telemetry` interface.

### Integration Matrix

| Platform | Integration Mechanism | Key Telemetry Captured |
| :--- | :--- | :--- |
| **Langfuse** | `LangfuseSpanProcessor` / OTel Exporter | Traces, generations, scores, user IDs, cost |
| **Laminar** | OpenTelemetry SDK / `Laminar.initialize()` | Spans, prompts, evaluations, latency |
| **LangWatch** | LangWatch OTel Exporter / SDK | Evaluation guards, token usage, spans |
| **Braintrust** | Braintrust Span Processor | Logging, evals, prompt management |
| **Helicone** | Provider Wrapper / Gateway Proxy | Cost tracking, caching, rate limiting |
| **PostHog** | PostHog Trace Exporter | `$ai_generation` events, product analytics |
| **MLflow** | OpenTelemetry Tracing Integration | Traces, parameters, metrics |
| **Arize** | Phoenix / OpenTelemetry Exporter | Embeddings, evals, vector search traces |
| **Weave** | Weights & Biases Weave OTel Integration | Model lineage, dataset tracking, traces |
| **Axiom** | Axiom OpenTelemetry Collector | Structured logs, model spans, HTTP metrics |
| **Maxim** | Maxim AI OTel Exporter | Quality metrics, cost tracking, sessions |

*Sources: [content/docs/03-ai-sdk-core/60-telemetry.mdx:8-13]()*

---

## 3. Telemetry Dispatcher and Execution Contexts

When an AI SDK function executes, `createTelemetryDispatcher` instantiates a dispatcher that fans out lifecycle events to all registered integrations [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:119-144](). It coordinates wrappers such as `executeLanguageModelCall` [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:184-188]() and `executeTool` [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:190-193]() to establish active OpenTelemetry span contexts during provider calls and tool executions.

### Natural Language to Code Entity Space: Execution Flow

```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant Dispatcher as "createTelemetryDispatcher"
    participant OTel as "OpenTelemetry"
    participant Provider as "LanguageModelV4"

    App->>Dispatcher: "generateText({ model, telemetry })"
    Dispatcher->>OTel: "onStart(GenerateTextStartEvent)"
    OTel->>OTel: "Start Root Span (ai.generateText)"
    Dispatcher->>OTel: "executeLanguageModelCall({ callId, execute })"
    OTel->>Provider: "doGenerate() / doStream()"
    Provider-->>OTel: "Response / Stream"
    OTel->>OTel: "End Model Call Span"
    Dispatcher->>OTel: "onEnd(GenerateTextEndEvent)"
    OTel->>OTel: "End Root Span"
    OTel-->>App: "Result"
```
*Sources: [packages/ai/src/telemetry/create-telemetry-dispatcher.ts:119-213](), [packages/otel/src/open-telemetry.ts:164-180]()*

---

## 4. Configuration, Filtering, and Durable Workflows

Applications configure telemetry by installing `@ai-sdk/otel` and registering an instance via `registerTelemetry()` [content/docs/03-ai-sdk-core/60-telemetry.mdx:26-30]().

### Runtime and Tool Context Inclusion

Developers can filter sensitive runtime and tool properties so they are excluded from telemetry payloads while remaining available to application callbacks [content/docs/03-ai-sdk-core/60-telemetry.mdx:142-161]().

```ts
const result = await generateText({
  model: __MODEL__,
  prompt: 'Analyze data',
  runtimeContext: {
    userId: 'user_123',
    tenantId: 'tenant_abc',
  },
  telemetry: {
    includeRuntimeContext: {
      tenantId: true,
    },
  },
});
```

### Durable Telemetry Context

For advanced multi-step or durable workflows (such as `WorkflowAgent`), integrations leverage `experimental_durable` and `OpenTelemetryIdGenerator` to bridge parent trace context and preserve span structures across asynchronous execution boundaries [packages/otel/src/open-telemetry.ts:181-197]().

*Sources: [content/docs/03-ai-sdk-core/60-telemetry.mdx:142-161](), [packages/otel/src/open-telemetry.ts:181-197]()*

---

# Page: UI Framework Integrations

# UI Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/01-next/73-mcp-tools.mdx](content/cookbook/01-next/73-mcp-tools.mdx)
- [content/cookbook/05-node/54-mcp-tools.mdx](content/cookbook/05-node/54-mcp-tools.mdx)
- [content/docs/02-getting-started/01-navigating-the-library.mdx](content/docs/02-getting-started/01-navigating-the-library.mdx)
- [content/docs/03-ai-sdk-core/17-mcp-apps.mdx](content/docs/03-ai-sdk-core/17-mcp-apps.mdx)
- [content/docs/04-ai-sdk-ui/01-overview.mdx](content/docs/04-ai-sdk-ui/01-overview.mdx)
- [content/docs/04-ai-sdk-ui/50-stream-protocol.mdx](content/docs/04-ai-sdk-ui/50-stream-protocol.mdx)
- [content/docs/07-reference/01-ai-sdk-core/24-mcp-stdio-transport.mdx](content/docs/07-reference/01-ai-sdk-core/24-mcp-stdio-transport.mdx)
- [content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx](content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx](content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/48-mcp-app-renderer.mdx](content/docs/07-reference/02-ai-sdk-ui/48-mcp-app-renderer.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/index.mdx](content/docs/07-reference/02-ai-sdk-ui/index.mdx)
- [examples/ai-e2e-next/app/chat/mcp-apps/page.tsx](examples/ai-e2e-next/app/chat/mcp-apps/page.tsx)
- [examples/ai-functions/src/types/tool-output-error-ui-part.ts](examples/ai-functions/src/types/tool-output-error-ui-part.ts)
- [examples/mcp/src/mcp-prompts/client.ts](examples/mcp/src/mcp-prompts/client.ts)
- [examples/mcp/src/stdio/client.ts](examples/mcp/src/stdio/client.ts)
- [packages/ai/src/generate-text/to-response-messages.test.ts](packages/ai/src/generate-text/to-response-messages.test.ts)
- [packages/ai/src/generate-text/to-response-messages.ts](packages/ai/src/generate-text/to-response-messages.ts)
- [packages/ai/src/ui-message-stream/ui-message-chunks.ts](packages/ai/src/ui-message-stream/ui-message-chunks.ts)
- [packages/ai/src/ui/chat.test.ts](packages/ai/src/ui/chat.test.ts)
- [packages/ai/src/ui/chat.ts](packages/ai/src/ui/chat.ts)
- [packages/ai/src/ui/convert-to-model-messages.test.ts](packages/ai/src/ui/convert-to-model-messages.test.ts)
- [packages/ai/src/ui/convert-to-model-messages.ts](packages/ai/src/ui/convert-to-model-messages.ts)
- [packages/ai/src/ui/index.ts](packages/ai/src/ui/index.ts)
- [packages/ai/src/ui/process-ui-message-stream.test.ts](packages/ai/src/ui/process-ui-message-stream.test.ts)
- [packages/ai/src/ui/process-ui-message-stream.ts](packages/ai/src/ui/process-ui-message-stream.ts)
- [packages/ai/src/ui/ui-messages.test-d.ts](packages/ai/src/ui/ui-messages.test-d.ts)
- [packages/ai/src/ui/ui-messages.test.ts](packages/ai/src/ui/ui-messages.test.ts)
- [packages/ai/src/ui/ui-messages.ts](packages/ai/src/ui/ui-messages.ts)
- [packages/ai/src/ui/validate-ui-messages.test.ts](packages/ai/src/ui/validate-ui-messages.test.ts)
- [packages/ai/src/ui/validate-ui-messages.ts](packages/ai/src/ui/validate-ui-messages.ts)
- [packages/angular/src/lib/chat.ng.test.ts](packages/angular/src/lib/chat.ng.test.ts)
- [packages/angular/src/lib/chat.ng.ts](packages/angular/src/lib/chat.ng.ts)
- [packages/mcp/src/tool/mcp-stdio/index.ts](packages/mcp/src/tool/mcp-stdio/index.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-part.ts](packages/provider/src/language-model/v4/language-model-v4-stream-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-tool-call.ts](packages/provider/src/language-model/v4/language-model-v4-tool-call.ts)
- [packages/react/src/mcp-apps/index.ts](packages/react/src/mcp-apps/index.ts)
- [packages/react/src/use-chat.ts](packages/react/src/use-chat.ts)
- [packages/react/src/use-chat.ui.test.tsx](packages/react/src/use-chat.ui.test.tsx)
- [packages/svelte/src/chat.svelte.test.ts](packages/svelte/src/chat.svelte.test.ts)
- [packages/svelte/src/chat.svelte.ts](packages/svelte/src/chat.svelte.ts)
- [packages/vue/src/TestChatComponent.vue](packages/vue/src/TestChatComponent.vue)
- [packages/vue/src/TestChatReloadComponent.vue](packages/vue/src/TestChatReloadComponent.vue)
- [packages/vue/src/TestChatTextStreamComponent.vue](packages/vue/src/TestChatTextStreamComponent.vue)
- [packages/vue/src/TestChatToolInvocationsComponent.vue](packages/vue/src/TestChatToolInvocationsComponent.vue)
- [packages/vue/src/chat.vue.ui.test.tsx](packages/vue/src/chat.vue.ui.test.tsx)
- [packages/vue/src/use-chat.ts](packages/vue/src/use-chat.ts)

</details>



This document describes the UI Framework Layer of the AI SDK, which provides reactive chat interfaces for React, Vue, Svelte, Angular, Solid, and React Server Components. These packages build on the Core SDK (see [Core SDK Functionality](#2)) to deliver framework-specific hooks, composables, and classes for building conversational AI applications.

The UI Framework Layer uses a transport-based architecture that separates business logic (chat state management) from communication concerns [packages/ai/src/ui/chat.ts:238-260]().

Sources: [packages/ai/src/ui/chat.ts:238-260]()

---

## Architecture Overview

All framework integrations share a common foundation defined in the core `ai` package. This architecture bridges the "Natural Language Space" (user prompts, assistant replies, tool calls) to the "Code Entity Space" (reactive states, `AbstractChat`, `processUIMessageStream`).

### Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_CHAT["ConversationalChatSession"]
        NL_STREAM["StreamingAssistantResponse"]
    end
    
    subgraph "CodeEntitySpace"
        REACT_HOOK["useChat packages/react/src/use-chat.ts"]
        CORE_CHAT["AbstractChat packages/ai/src/ui/chat.ts"]
        PROCESSOR["processUIMessageStream packages/ai/src/ui/process-ui-message-stream.ts"]
    end
    
    NL_CHAT --> REACT_HOOK
    NL_STREAM --> PROCESSOR
    REACT_HOOK --> CORE_CHAT
    CORE_CHAT --> PROCESSOR
```

Sources: [packages/react/src/use-chat.ts:1-10](), [packages/ai/src/ui/chat.ts:238-260](), [packages/ai/src/ui/process-ui-message-stream.ts:117-150]()

---

## AbstractChat Foundation

The `AbstractChat` class [packages/ai/src/ui/chat.ts:238]() is the base for all framework-specific chat implementations. It manages the lifecycle of a conversation, including message history, streaming status, and tool interactions by delegating I/O to `ChatTransport` [packages/ai/src/ui/chat.ts:13]().

### AbstractChat State and Transport Binding

```mermaid
classDiagram
    class AbstractChat["AbstractChat packages/ai/src/ui/chat.ts"] {
        +string id
        +ChatStatus status
        +UIMessage[] messages
        +sendMessage(message, options)
        +regenerate(options)
        +stop()
    }
    
    class ChatState["ChatState packages/ai/src/ui/chat.ts"] {
        +pushMessage(message)
        +replaceMessage(index, message)
    }
    
    class DefaultChatTransport["DefaultChatTransport packages/ai/src/ui/default-chat-transport.ts"] {
        +sendMessages(params)
        +reconnectToStream(params)
    }

    AbstractChat --> ChatState : "updates"
    AbstractChat --> DefaultChatTransport : "delegates"
```

Sources: [packages/ai/src/ui/chat.ts:12-15](), [packages/ai/src/ui/chat.ts:152-163](), [packages/ai/src/ui/chat.ts:238-260]()

### Key Components

- `ChatState`: Interface for managing the reactive message list and status [packages/ai/src/ui/chat.ts:152-163]().
- `ChatTransport`: Abstraction for sending messages and receiving streams [packages/ai/src/ui/chat.ts:13]().
- `processUIMessageStream`: Utility that parses incoming `UIMessageChunk` events and updates message parts [packages/ai/src/ui/process-ui-message-stream.ts:117-150]().
- `SerialJobExecutor`: Ensures state updates are processed in order without race conditions [packages/ai/src/ui/chat.ts:10]().

For details, see [Framework-Agnostic Chat Architecture](#4.1).

Sources: [packages/ai/src/ui/chat.ts:10-15](), [packages/ai/src/ui/chat.ts:152-163](), [packages/ai/src/ui/process-ui-message-stream.ts:117-150]()

---

## Framework-Specific Implementations

### React Integration (@ai-sdk/react)

The React integration centers around the `useChat` hook [packages/react/src/use-chat.ts:189](). It utilizes `useSyncExternalStore` to connect the framework-agnostic `Chat` instance to React's rendering lifecycle.

- **Key Features**: Support for `experimental_throttle` (and `throttle`) to limit UI re-renders during high-frequency streaming [packages/react/src/use-chat.ts:52](), file attachments, `sendAutomaticallyWhen` hooks, and automatic stream resumption.
- **Peer Dependencies**: Requires matching React versions.

For details, see [React Integration (@ai-sdk/react)](#4.2).

Sources: [packages/react/src/use-chat.ts:44-63](), [packages/react/src/use-chat.ts:189-195]()

### Vue and Svelte Integrations

- **Vue**: Provides a `useChat` composable via the `@ai-sdk/vue` package [packages/vue/src/use-chat.ts:1](). It uses `shallowRef` and custom throttling logic to manage reactive message state efficiently [packages/vue/src/use-chat.ts:83-100]().
- **Svelte**: Implements a `Chat` class that leverages Svelte 5 `$state` runes for fine-grained reactivity, handling streaming responses and error states natively.

For details, see [Vue and Svelte Integrations](#4.3).

Sources: [packages/vue/src/use-chat.ts:1-20](), [packages/vue/src/use-chat.ts:83-100]()

### Angular and Solid Integrations

- **Angular**: Integrates with Angular Signals and Dependency Injection, providing structured-object helpers and chat management classes.
- **Solid**: Uses Solid's reactive primitives (signals and stores) to synchronize chat state without heavy re-renders.

For details, see [Angular and Solid Integrations](#4.4).

Sources: [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx:20-41]()

### React Server Components (@ai-sdk/rsc)

The `@ai-sdk/rsc` package enables streaming UI components and values directly from the server. This allows developers to move complex logic to the server while maintaining a responsive client-side experience using Next.js App Router features like Server Actions and `createStreamableUI`.

For details, see [React Server Components (@ai-sdk/rsc)](#4.5).

Sources: [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx:1-10]()

---

## Versioning and Dependencies

The UI framework packages are part of a monorepo and are kept in sync with the core `ai` package.

| Package | Peer Dependency | Internal Dependency |
|---------|-----------------|---------------------|
| `@ai-sdk/react` | `react ^18 \|\| ~19.0.1` | `ai: workspace:*` |
| `@ai-sdk/vue` | `vue ^3.3.4` | `ai: workspace:*` |
| `@ai-sdk/svelte` | `svelte ^5.31.0` | `ai: workspace:*` |
| `@ai-sdk/rsc` | `react ^18 \|\| ~19.0.1` | `ai: workspace:*` |

Sources: [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx:20-41]()

---

# Page: Framework-Agnostic Chat Architecture

# Framework-Agnostic Chat Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/02-foundations/01-overview.mdx](content/docs/02-foundations/01-overview.mdx)
- [content/docs/03-ai-sdk-core/50-error-handling.mdx](content/docs/03-ai-sdk-core/50-error-handling.mdx)
- [content/docs/04-ai-sdk-ui/02-chatbot.mdx](content/docs/04-ai-sdk-ui/02-chatbot.mdx)
- [content/docs/04-ai-sdk-ui/03-chatbot-message-persistence.mdx](content/docs/04-ai-sdk-ui/03-chatbot-message-persistence.mdx)
- [content/docs/04-ai-sdk-ui/03-chatbot-resume-streams.mdx](content/docs/04-ai-sdk-ui/03-chatbot-resume-streams.mdx)
- [content/docs/04-ai-sdk-ui/03-chatbot-tool-usage.mdx](content/docs/04-ai-sdk-ui/03-chatbot-tool-usage.mdx)
- [content/docs/04-ai-sdk-ui/20-streaming-data.mdx](content/docs/04-ai-sdk-ui/20-streaming-data.mdx)
- [content/docs/04-ai-sdk-ui/25-message-metadata.mdx](content/docs/04-ai-sdk-ui/25-message-metadata.mdx)
- [content/docs/04-ai-sdk-ui/50-stream-protocol.mdx](content/docs/04-ai-sdk-ui/50-stream-protocol.mdx)
- [content/docs/05-ai-sdk-rsc/01-overview.mdx](content/docs/05-ai-sdk-rsc/01-overview.mdx)
- [content/docs/06-advanced/02-stopping-streams.mdx](content/docs/06-advanced/02-stopping-streams.mdx)
- [content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx](content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx)
- [content/docs/07-reference/01-ai-sdk-core/32-validate-ui-messages.mdx](content/docs/07-reference/01-ai-sdk-core/32-validate-ui-messages.mdx)
- [content/docs/07-reference/01-ai-sdk-core/33-safe-validate-ui-messages.mdx](content/docs/07-reference/01-ai-sdk-core/33-safe-validate-ui-messages.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx](content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/40-create-ui-message-stream.mdx](content/docs/07-reference/02-ai-sdk-ui/40-create-ui-message-stream.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/41-create-ui-message-stream-response.mdx](content/docs/07-reference/02-ai-sdk-ui/41-create-ui-message-stream-response.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/42-pipe-ui-message-stream-to-response.mdx](content/docs/07-reference/02-ai-sdk-ui/42-pipe-ui-message-stream-to-response.mdx)
- [content/docs/08-migration-guides/25-migration-guide-5-0-data.mdx](content/docs/08-migration-guides/25-migration-guide-5-0-data.mdx)
- [content/docs/08-migration-guides/26-migration-guide-5-0.mdx](content/docs/08-migration-guides/26-migration-guide-5-0.mdx)
- [content/docs/08-migration-guides/index.mdx](content/docs/08-migration-guides/index.mdx)
- [content/docs/09-troubleshooting/12-typescript-performance-zod.mdx](content/docs/09-troubleshooting/12-typescript-performance-zod.mdx)
- [content/docs/09-troubleshooting/15-abort-breaks-resumable-streams.mdx](content/docs/09-troubleshooting/15-abort-breaks-resumable-streams.mdx)
- [content/docs/09-troubleshooting/15-stream-text-not-working.mdx](content/docs/09-troubleshooting/15-stream-text-not-working.mdx)
- [examples/ai-functions/src/types/tool-output-error-ui-part.ts](examples/ai-functions/src/types/tool-output-error-ui-part.ts)
- [examples/ai-functions/src/ui-message/migrate-deprecated-raw-input.ts](examples/ai-functions/src/ui-message/migrate-deprecated-raw-input.ts)
- [packages/ai/src/generate-text/to-response-messages.test.ts](packages/ai/src/generate-text/to-response-messages.test.ts)
- [packages/ai/src/generate-text/to-response-messages.ts](packages/ai/src/generate-text/to-response-messages.ts)
- [packages/ai/src/ui-message-stream/create-sse-stream-with-keep-alive.test.ts](packages/ai/src/ui-message-stream/create-sse-stream-with-keep-alive.test.ts)
- [packages/ai/src/ui-message-stream/create-sse-stream-with-keep-alive.ts](packages/ai/src/ui-message-stream/create-sse-stream-with-keep-alive.ts)
- [packages/ai/src/ui-message-stream/create-ui-message-stream.test.ts](packages/ai/src/ui-message-stream/create-ui-message-stream.test.ts)
- [packages/ai/src/ui-message-stream/create-ui-message-stream.ts](packages/ai/src/ui-message-stream/create-ui-message-stream.ts)
- [packages/ai/src/ui-message-stream/handle-ui-message-stream-finish.test.ts](packages/ai/src/ui-message-stream/handle-ui-message-stream-finish.test.ts)
- [packages/ai/src/ui-message-stream/handle-ui-message-stream-finish.ts](packages/ai/src/ui-message-stream/handle-ui-message-stream-finish.ts)
- [packages/ai/src/ui-message-stream/index.ts](packages/ai/src/ui-message-stream/index.ts)
- [packages/ai/src/ui-message-stream/to-ui-message-chunk.test.ts](packages/ai/src/ui-message-stream/to-ui-message-chunk.test.ts)
- [packages/ai/src/ui-message-stream/to-ui-message-chunk.ts](packages/ai/src/ui-message-stream/to-ui-message-chunk.ts)
- [packages/ai/src/ui-message-stream/to-ui-message-stream.test.ts](packages/ai/src/ui-message-stream/to-ui-message-stream.test.ts)
- [packages/ai/src/ui-message-stream/to-ui-message-stream.ts](packages/ai/src/ui-message-stream/to-ui-message-stream.ts)
- [packages/ai/src/ui-message-stream/ui-message-chunks.ts](packages/ai/src/ui-message-stream/ui-message-chunks.ts)
- [packages/ai/src/ui-message-stream/ui-message-stream-on-end-callback.ts](packages/ai/src/ui-message-stream/ui-message-stream-on-end-callback.ts)
- [packages/ai/src/ui-message-stream/ui-message-stream-outcome.ts](packages/ai/src/ui-message-stream/ui-message-stream-outcome.ts)
- [packages/ai/src/ui-message-stream/ui-message-stream-writer.test-d.ts](packages/ai/src/ui-message-stream/ui-message-stream-writer.test-d.ts)
- [packages/ai/src/ui-message-stream/ui-message-stream-writer.ts](packages/ai/src/ui-message-stream/ui-message-stream-writer.ts)
- [packages/ai/src/ui/call-completion-api.test.ts](packages/ai/src/ui/call-completion-api.test.ts)
- [packages/ai/src/ui/call-completion-api.ts](packages/ai/src/ui/call-completion-api.ts)
- [packages/ai/src/ui/chat.test.ts](packages/ai/src/ui/chat.test.ts)
- [packages/ai/src/ui/chat.ts](packages/ai/src/ui/chat.ts)
- [packages/ai/src/ui/convert-to-model-messages.test.ts](packages/ai/src/ui/convert-to-model-messages.test.ts)
- [packages/ai/src/ui/convert-to-model-messages.ts](packages/ai/src/ui/convert-to-model-messages.ts)
- [packages/ai/src/ui/http-chat-transport.test.ts](packages/ai/src/ui/http-chat-transport.test.ts)
- [packages/ai/src/ui/http-chat-transport.ts](packages/ai/src/ui/http-chat-transport.ts)
- [packages/ai/src/ui/index.ts](packages/ai/src/ui/index.ts)
- [packages/ai/src/ui/process-ui-message-stream.test.ts](packages/ai/src/ui/process-ui-message-stream.test.ts)
- [packages/ai/src/ui/process-ui-message-stream.ts](packages/ai/src/ui/process-ui-message-stream.ts)
- [packages/ai/src/ui/ui-messages.test-d.ts](packages/ai/src/ui/ui-messages.test-d.ts)
- [packages/ai/src/ui/ui-messages.test.ts](packages/ai/src/ui/ui-messages.test.ts)
- [packages/ai/src/ui/ui-messages.ts](packages/ai/src/ui/ui-messages.ts)
- [packages/ai/src/ui/validate-ui-messages.test.ts](packages/ai/src/ui/validate-ui-messages.test.ts)
- [packages/ai/src/ui/validate-ui-messages.ts](packages/ai/src/ui/validate-ui-messages.ts)
- [packages/angular/src/lib/chat.ng.test.ts](packages/angular/src/lib/chat.ng.test.ts)
- [packages/angular/src/lib/chat.ng.ts](packages/angular/src/lib/chat.ng.ts)
- [packages/provider-utils/src/types/tool-approval-response.ts](packages/provider-utils/src/types/tool-approval-response.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-part.ts](packages/provider/src/language-model/v4/language-model-v4-stream-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-tool-call.ts](packages/provider/src/language-model/v4/language-model-v4-tool-call.ts)
- [packages/react/src/use-chat.ts](packages/react/src/use-chat.ts)
- [packages/react/src/use-chat.ui.test.tsx](packages/react/src/use-chat.ui.test.tsx)
- [packages/svelte/src/chat.svelte.test.ts](packages/svelte/src/chat.svelte.test.ts)
- [packages/svelte/src/chat.svelte.ts](packages/svelte/src/chat.svelte.ts)
- [packages/vue/src/TestChatComponent.vue](packages/vue/src/TestChatComponent.vue)
- [packages/vue/src/TestChatReloadComponent.vue](packages/vue/src/TestChatReloadComponent.vue)
- [packages/vue/src/TestChatTextStreamComponent.vue](packages/vue/src/TestChatTextStreamComponent.vue)
- [packages/vue/src/TestChatToolInvocationsComponent.vue](packages/vue/src/TestChatToolInvocationsComponent.vue)
- [packages/vue/src/chat.vue.ui.test.tsx](packages/vue/src/chat.vue.ui.test.tsx)
- [packages/vue/src/use-chat.ts](packages/vue/src/use-chat.ts)

</details>



## Purpose and Scope

This page documents the framework-agnostic core architecture that underpins all UI framework integrations in the AI SDK. It thoroughly details the `AbstractChat` base class (`packages/ai/src/ui/chat.ts`), the `ChatState` interface for reactive state synchronization, the `ChatTransport` abstraction layer, the `ChatInit` initialization interface, the default transport implementations (`DefaultChatTransport`, `TextStreamChatTransport`), the `SerialJobExecutor` utility, the UI message stream protocol, and the HTTP/direct transport implementations.

The architecture cleanly separates concerns:  
- `ChatTransport` manages communication with backend or local AI models,  
- `AbstractChat` encapsulates chat session logic, message lifecycle, and tool-call handling,  
- `ChatState` acts as the reactive bridge customized per UI framework,  
- Transport implementations handle different data protocols and streaming strategies.

This enables consistent chat behavior across React, Vue, Svelte, Angular, Solid, and more.

Sources: [`packages/ai/src/ui/chat.ts:1-234`](), [`packages/react/src/use-chat.ts:2-8`](), [`packages/vue/src/use-chat.ts:23-182`](), [`packages/ai/src/ui/http-chat-transport.ts:1-221`]()

---

## Core Architecture Overview

The AI SDK chat system follows a layered pattern connecting high-level concepts to underlying TypeScript classes and functions.

Title: "Core Chat Architecture and Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ChatSession["Chat Session Coordinator"]
        StateBridge["Reactive State Bridge"]
        TransportLayer["Network/Local Transport"]
        JobQueue["Job Execution Serializer"]
        StreamProcessor["Chunk Stream Processor"]
    end
    
    subgraph "CodeEntitySpace"
        AbstractChat["packages/ai/src/ui/chat.ts:AbstractChat"]
        ChatState["packages/ai/src/ui/chat.ts:ChatState"]
        ChatTransport["packages/ai/src/ui/chat-transport.ts:ChatTransport"]
        SerialJobExecutor["packages/ai/src/util/serial-job-executor.ts:SerialJobExecutor"]
        ProcessUIMessageStream["packages/ai/src/ui/process-ui-message-stream.ts:processUIMessageStream"]
        DefaultChatTransport["packages/ai/src/ui/default-chat-transport.ts:DefaultChatTransport"]
    end
    
    ChatSession --> AbstractChat
    StateBridge --> ChatState
    TransportLayer --> ChatTransport
    JobQueue --> SerialJobExecutor
    StreamProcessor --> ProcessUIMessageStream
    DefaultChatTransport -.-> ChatTransport
```

- **`AbstractChat`** (`packages/ai/src/ui/chat.ts`) contains generic chat flow logic independent of the UI framework or transport implementation.  
- **`ChatTransport`** (`packages/ai/src/ui/chat-transport.ts`) abstracts how messages are sent and streamed—either via HTTP API or directly.  
- **`ChatState`** (`packages/ai/src/ui/chat.ts`) defines an interface that UI framework layers implement to bridge internal chat data with reactive UI updates.  
- Framework-specific classes like React's `Chat` extend `AbstractChat` tying into their reactive state system via `ChatState`.  
- `SerialJobExecutor` (`packages/ai/src/util/serial-job-executor.ts`) serializes message sending and streaming to avoid race conditions.  
- `processUIMessageStream` (`packages/ai/src/ui/process-ui-message-stream.ts`) turns raw streamed chunks into meaningful UI message updates.

Sources: [`packages/ai/src/ui/chat.ts:1-100`](), [`packages/ai/src/util/serial-job-executor.ts:1-10`]()

---

## AbstractChat Base Class

The `AbstractChat` class (`packages/ai/src/ui/chat.ts`) is the cornerstone managing chat sessions, message lifecycle, tool calls, and stream processing.

### Class Properties Overview

| Property         | Type                          | Description                                |
|------------------|-------------------------------|--------------------------------------------|
| `id`             | `string`                      | Unique ID for the chat session.            |
| `state`          | `ChatState<UI_MESSAGE>`       | Framework reactive state bridge.           |
| `generateId`     | `IdGenerator`                 | Function to generate unique IDs.           |
| `transport`      | `ChatTransport<UI_MESSAGE>`   | Transport layer for sending/receiving data.|

### Key Methods and Responsibilities

- `sendMessage()`: Enqueues a job via `SerialJobExecutor` to send user messages and receive streaming AI responses.  
- `resumeStream()`: Attempts to reconnect to a streaming response if interrupted.  
- `addToolOutput()`, `addToolApprovalResponse()`: Append tool outputs and approvals during multi-step execution flows.  
- Internally tracks message states via `ChatState`.  
- Processes streamed chunk data using `processUIMessageStream()` (`packages/ai/src/ui/process-ui-message-stream.ts`).  
- Uses `SerialJobExecutor` to serialize network/send operations and avoid overlapping streams or state conflicts.

### Lifecycle Data Flow

Title: "Chat Message Lifecycle and Component Interaction Sequence"
```mermaid
sequenceDiagram
    participant UI as "packages/react/src/use-chat.ts:useChat"
    participant AC as "packages/ai/src/ui/chat.ts:AbstractChat"
    participant SJE as "packages/ai/src/util/serial-job-executor.ts:SerialJobExecutor"
    participant CT as "packages/ai/src/ui/chat-transport.ts:ChatTransport"
    participant PUS as "packages/ai/src/ui/process-ui-message-stream.ts:processUIMessageStream"

    UI->>AC: "sendMessage()"
    AC->>SJE: "runUpdateMessageJob()"
    SJE->>CT: "sendMessages()"
    CT-->>AC: "ReadableStream<UIMessageChunk>"
    AC->>PUS: "processUIMessageStream()"
    loop Streaming Chunks
      PUS->>AC: "state update"
      AC->>UI: "sync state via ChatState"
    end
```

This pipeline ensures message additions, updates, tool calls, and streaming content are consistently integrated into the reactive UI state.

Sources: [`packages/ai/src/ui/chat.ts:130-180`](), [`packages/ai/src/ui/process-ui-message-stream.ts:15-70`]()

---

## ChatState and Reactive Synchronization

`ChatState` (`packages/ai/src/ui/chat.ts`) is a framework-agnostic interface that delegates real reactive data mutation to framework-specific implementations.

### Interface Requirements

- `messages: UI_MESSAGE[]`: Current conversation messages.  
- `status: ChatStatus`: Chat status with values: `'submitted'`, `'streaming'`, `'ready'`, `'error'`.  
- `error: Error | undefined`: Error state.  
- Reactive mutation methods:  
  - `pushMessage(message)`: Add message to list.  
  - `popMessage()`: Remove last message.  
  - `replaceMessage(index, message)`: Update message at an index.  
  - `snapshot<T>(value: T): T`: Immutable snapshot helper.

### Framework-Specific Implementations

| Framework | Reactive Implementation Details                                                                                                                                   |
|-----------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| React     | Custom `Chat` class keeps internal state; `useChat` hook uses `useSyncExternalStore` to subscribe and trigger rerenders on `ChatState` updates. [`packages/react/src/use-chat.ts:159-190`]() |
| Vue       | Uses shallow refs and a `VueChatState` proxy forwarding state changes to Vue refs. [`packages/vue/src/use-chat.ts:61-180`]()            |
| Svelte    | Uses `$state` runes for reactive arrays/objects wrapping messages, status, and error. [`packages/svelte/src/chat.svelte.ts:22-50`]()                       |

### State Synchronization Pattern

Frameworks implement `ChatState` to bridge `AbstractChat`'s actions into reactive state updates that the UI reacts to automatically.

Sources: [`packages/ai/src/ui/chat.ts:140-155`](), [`packages/react/src/use-chat.ts:70-191`](), [`packages/vue/src/use-chat.ts:20-183`](), [`packages/svelte/src/chat.svelte.ts:22-50`]()

---

## ChatTransport Abstraction

`ChatTransport<UI_MESSAGE>` defines the interface for sending messages and receiving streamed updates as `UIMessageChunk` streams.

### Interface Methods

| Method               | Description                                                                                |
|----------------------|--------------------------------------------------------------------------------------------|
| `sendMessages(options)`   | Sends message array to the backend or local model, returns a `ReadableStream` of chunks.   |
| `reconnectToStream(options)` | Attempts to reconnect to a message generation stream if interrupted.                     |

### Key Transport Implementations

| Class                   | Description                                                                                                  |
|-------------------------|--------------------------------------------------------------------------------------------------------------|
| `DefaultChatTransport`  | HTTP transport sending JSON POST to `/api/chat` (or custom URL), returning protocol-conformant stream. [`packages/ai/src/ui/default-chat-transport.ts:1-71`] |
| `TextStreamChatTransport` | Handles legacy plain-text streaming endpoints for basic text-only AI responses instead of chunked protocol. |
| `DirectChatTransport`   | Runs AI streaming locally or directly inside the client environment without server HTTP calls.                |

### UI Data Protocol Chunks

The transport expects the backend to stream chunks that conform to the AI SDK UI message data protocol (`packages/ai/src/ui-message-stream/ui-message-chunks.ts`):

- `text-start`, `text-delta`, `text-end`: Incremental assistant text output.  
- `tool-input-start`, `tool-input-delta`, `tool-input-available`: Tool call input accumulation and finalization.  
- `finish`: Marks generation completion.  
- `error`: Server-side error notification.  
- Additional chunk types support multi-step reasoning, tool calls, and data parts.

### HTTP Transport Details

`HttpChatTransport` (`packages/ai/src/ui/http-chat-transport.ts`) is the base for `DefaultChatTransport`. It supports:  
- custom API path, headers, credentials, and request body,  
- request preparation hooks (`prepareSendMessagesRequest`, `prepareReconnectToStreamRequest`),  
- error handling for HTTP and empty response bodies.

Sources: [`packages/ai/src/ui/http-chat-transport.ts:10-220`](), [`packages/ai/src/ui/default-chat-transport.ts:1-71`](), [`packages/ai/src/ui-message-stream/ui-message-chunks.ts:1-40`]()

---

## SerialJobExecutor: Sequential Job Queueing

To avoid concurrent mutations and race conditions, `AbstractChat` uses `SerialJobExecutor` (`packages/ai/src/util/serial-job-executor.ts`).

### Features

- **Job queueing**: Ensures chat operations (send, regenerate) execute sequentially.  
- **Resettable**: Jobs can be aborted if the user cancels or a new input arrives.  
- **State sync**: Guarantees predictable status transitions in chat sessions.

Sources: [`packages/ai/src/util/serial-job-executor.ts:1-10`](), [`packages/ai/src/ui/chat.ts:130-180`]()

---

## UI Message Stream Protocol and `processUIMessageStream`

The AI SDK defines a rich streaming protocol to progressively deliver content from generative AI backends.

### Protocol Overview

The stream sends chunks of different types describing partial and complete messages, tool calls, reasoning steps, and finish signals. These chunks are parsed and accumulated into `UIMessage` objects (`packages/ai/src/ui/ui-messages.ts`).

### `processUIMessageStream` Function

- Accepts a readable stream of `UIMessageChunk` objects (`packages/ai/src/ui/process-ui-message-stream.ts`).  
- Creates a `StreamingUIMessageState` to hold partial texts, tool call states, etc.  
- Returns a transform stream that runs an update job callback on every chunk to mutate the state.  
- This update callback triggers UI framework reactive updates via `ChatState`.

Sources: [`packages/ai/src/ui/process-ui-message-stream.ts:12-130`](), [`packages/ai/src/ui/chat.ts:25-50`]()

---

## Initialization: ChatInit Interface

The `ChatInit` interface (`packages/ai/src/ui/chat.ts`) defines initialization options for any chat instance:

| Option                  | Type                                       | Description                                                  |
|-------------------------|--------------------------------------------|--------------------------------------------------------------|
| `id`                    | `string`                                   | Unique chat session ID (auto-generated if omitted).          |
| `messages`              | `UI_MESSAGE[]`                             | Initial message history (empty by default).                   |
| `generateId`            | `IdGenerator`                              | Custom ID generator for messages and chat ID.                |
| `transport`             | `ChatTransport<UI_MESSAGE>`                | Transport layer to send and receive message streams.         |
| `messageMetadataSchema` | `FlexibleSchema`                           | Validation schema for message metadata.                       |
| `dataPartSchemas`       | Mapping to FlexibleSchema for data parts  | Validation schemas for message data parts.                    |
| `onError`               | `(error: Error) => void \| Promise<void>` | Callback on error during chat interactions.                   |
| `onToolCall`            | Callback when a tool call is received      | Enables automatic local execution of tools invoked by AI.    |
| `onFinish`              | Callback on completion of assistant stream | Called when an AI assistant response finishes streaming.     |
| `onData`                | Callback on every data chunk received      | For observing incremental data parts during streaming.       |
| `sendAutomaticallyWhen` | Predicate to decide when to send next step | E.g., to send tool output responses automatically.           |

Sources: [`packages/ai/src/ui/chat.ts:180-234`](), [`packages/react/src/use-chat.ts:2-6`]()

---

## Summary Table: Key Classes and Interfaces

| Name                    | Type              | Primary Role                                               |
|-------------------------|-------------------|------------------------------------------------------------|
| `AbstractChat`          | Class             | Core logic for chat session and message streaming.         |
| `ChatState`             | Interface         | Reactive state management bridge.                           |
| `ChatTransport`         | Interface         | Abstract message transport layer.                           |
| `DefaultChatTransport`  | Class             | HTTP POST to `/api/chat` API transport implementation.     |
| `TextStreamChatTransport`| Class             | Plain text stream transport (alternative protocol).        |
| `DirectChatTransport`   | Class             | Local direct in-memory transport for running AI client-side.|
| `SerialJobExecutor`     | Class             | Serializes async chat jobs to avoid race conditions.        |
| `processUIMessageStream`| Function          | Converts chunk stream to message stream with updates.       |
| `ChatInit`              | Interface         | Initialization options for chat instances.                  |

Sources: [`packages/ai/src/ui/chat.ts:1-234`](), [`packages/ai/src/ui/http-chat-transport.ts:1-221`]()

---

# Page: React Integration (@ai-sdk/react)

# React Integration (@ai-sdk/react)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/01-next/25-markdown-chatbot-with-memoization.mdx](content/cookbook/01-next/25-markdown-chatbot-with-memoization.mdx)
- [content/docs/04-ai-sdk-ui/05-completion.mdx](content/docs/04-ai-sdk-ui/05-completion.mdx)
- [content/docs/04-ai-sdk-ui/08-object-generation.mdx](content/docs/04-ai-sdk-ui/08-object-generation.mdx)
- [content/docs/04-ai-sdk-ui/50-stream-protocol.mdx](content/docs/04-ai-sdk-ui/50-stream-protocol.mdx)
- [content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx](content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx](content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/02-use-completion.mdx](content/docs/07-reference/02-ai-sdk-ui/02-use-completion.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/03-use-object.mdx](content/docs/07-reference/02-ai-sdk-ui/03-use-object.mdx)
- [content/docs/09-troubleshooting/50-react-maximum-update-depth-exceeded.mdx](content/docs/09-troubleshooting/50-react-maximum-update-depth-exceeded.mdx)
- [examples/ai-e2e-next/app/api/chat/throttle/route.ts](examples/ai-e2e-next/app/api/chat/throttle/route.ts)
- [examples/ai-e2e-next/app/api/use-completion-throttle/route.ts](examples/ai-e2e-next/app/api/use-completion-throttle/route.ts)
- [examples/ai-e2e-next/app/chat/throttle/page.tsx](examples/ai-e2e-next/app/chat/throttle/page.tsx)
- [examples/ai-e2e-next/app/use-completion-throttle/page.tsx](examples/ai-e2e-next/app/use-completion-throttle/page.tsx)
- [examples/ai-functions/src/types/tool-output-error-ui-part.ts](examples/ai-functions/src/types/tool-output-error-ui-part.ts)
- [examples/nuxt-openai/pages/use-object/index.vue](examples/nuxt-openai/pages/use-object/index.vue)
- [packages/ai/src/generate-text/to-response-messages.test.ts](packages/ai/src/generate-text/to-response-messages.test.ts)
- [packages/ai/src/generate-text/to-response-messages.ts](packages/ai/src/generate-text/to-response-messages.ts)
- [packages/ai/src/ui-message-stream/ui-message-chunks.ts](packages/ai/src/ui-message-stream/ui-message-chunks.ts)
- [packages/ai/src/ui/chat.test.ts](packages/ai/src/ui/chat.test.ts)
- [packages/ai/src/ui/chat.ts](packages/ai/src/ui/chat.ts)
- [packages/ai/src/ui/convert-to-model-messages.test.ts](packages/ai/src/ui/convert-to-model-messages.test.ts)
- [packages/ai/src/ui/convert-to-model-messages.ts](packages/ai/src/ui/convert-to-model-messages.ts)
- [packages/ai/src/ui/index.ts](packages/ai/src/ui/index.ts)
- [packages/ai/src/ui/process-ui-message-stream.test.ts](packages/ai/src/ui/process-ui-message-stream.test.ts)
- [packages/ai/src/ui/process-ui-message-stream.ts](packages/ai/src/ui/process-ui-message-stream.ts)
- [packages/ai/src/ui/ui-messages.test-d.ts](packages/ai/src/ui/ui-messages.test-d.ts)
- [packages/ai/src/ui/ui-messages.test.ts](packages/ai/src/ui/ui-messages.test.ts)
- [packages/ai/src/ui/ui-messages.ts](packages/ai/src/ui/ui-messages.ts)
- [packages/ai/src/ui/use-completion.ts](packages/ai/src/ui/use-completion.ts)
- [packages/ai/src/ui/validate-ui-messages.test.ts](packages/ai/src/ui/validate-ui-messages.test.ts)
- [packages/ai/src/ui/validate-ui-messages.ts](packages/ai/src/ui/validate-ui-messages.ts)
- [packages/angular/src/lib/chat.ng.test.ts](packages/angular/src/lib/chat.ng.test.ts)
- [packages/angular/src/lib/chat.ng.ts](packages/angular/src/lib/chat.ng.ts)
- [packages/angular/src/lib/completion.ng.test-d.ts](packages/angular/src/lib/completion.ng.test-d.ts)
- [packages/angular/src/lib/completion.ng.ts](packages/angular/src/lib/completion.ng.ts)
- [packages/angular/src/lib/structured-object.ng.test.ts](packages/angular/src/lib/structured-object.ng.test.ts)
- [packages/angular/src/lib/structured-object.ng.ts](packages/angular/src/lib/structured-object.ng.ts)
- [packages/provider/src/language-model/v4/language-model-v4-stream-part.ts](packages/provider/src/language-model/v4/language-model-v4-stream-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-tool-call.ts](packages/provider/src/language-model/v4/language-model-v4-tool-call.ts)
- [packages/react/src/setup-test-component.tsx](packages/react/src/setup-test-component.tsx)
- [packages/react/src/use-chat.ts](packages/react/src/use-chat.ts)
- [packages/react/src/use-chat.ui.test.tsx](packages/react/src/use-chat.ui.test.tsx)
- [packages/react/src/use-completion.test-d.ts](packages/react/src/use-completion.test-d.ts)
- [packages/react/src/use-completion.ts](packages/react/src/use-completion.ts)
- [packages/react/src/use-completion.ui.test.tsx](packages/react/src/use-completion.ui.test.tsx)
- [packages/react/src/use-object.ts](packages/react/src/use-object.ts)
- [packages/react/src/use-object.ui.test.tsx](packages/react/src/use-object.ui.test.tsx)
- [packages/svelte/src/chat.svelte.test.ts](packages/svelte/src/chat.svelte.test.ts)
- [packages/svelte/src/chat.svelte.ts](packages/svelte/src/chat.svelte.ts)
- [packages/svelte/src/completion.svelte.test-d.ts](packages/svelte/src/completion.svelte.test-d.ts)
- [packages/svelte/src/completion.svelte.test.ts](packages/svelte/src/completion.svelte.test.ts)
- [packages/svelte/src/completion.svelte.ts](packages/svelte/src/completion.svelte.ts)
- [packages/svelte/src/structured-object.svelte.test.ts](packages/svelte/src/structured-object.svelte.test.ts)
- [packages/svelte/src/structured-object.svelte.ts](packages/svelte/src/structured-object.svelte.ts)
- [packages/vue/src/TestChatComponent.vue](packages/vue/src/TestChatComponent.vue)
- [packages/vue/src/TestChatReloadComponent.vue](packages/vue/src/TestChatReloadComponent.vue)
- [packages/vue/src/TestChatTextStreamComponent.vue](packages/vue/src/TestChatTextStreamComponent.vue)
- [packages/vue/src/TestChatToolInvocationsComponent.vue](packages/vue/src/TestChatToolInvocationsComponent.vue)
- [packages/vue/src/TestUseObjectComponent.vue](packages/vue/src/TestUseObjectComponent.vue)
- [packages/vue/src/TestUseObjectCustomTransportComponent.vue](packages/vue/src/TestUseObjectCustomTransportComponent.vue)
- [packages/vue/src/chat.vue.ui.test.tsx](packages/vue/src/chat.vue.ui.test.tsx)
- [packages/vue/src/index.ts](packages/vue/src/index.ts)
- [packages/vue/src/setup-test-component.ts](packages/vue/src/setup-test-component.ts)
- [packages/vue/src/use-chat.ts](packages/vue/src/use-chat.ts)
- [packages/vue/src/use-chat.ui.test.ts](packages/vue/src/use-chat.ui.test.ts)
- [packages/vue/src/use-completion.test-d.ts](packages/vue/src/use-completion.test-d.ts)
- [packages/vue/src/use-completion.ts](packages/vue/src/use-completion.ts)
- [packages/vue/src/use-completion.ui.test.ts](packages/vue/src/use-completion.ui.test.ts)
- [packages/vue/src/use-object.ts](packages/vue/src/use-object.ts)
- [packages/vue/src/use-object.ui.test.tsx](packages/vue/src/use-object.ui.test.tsx)

</details>



This page documents the `@ai-sdk/react` package: the `useChat` hook, `UseChatHelpers`, `useObject`, `useCompletion`, `useSyncExternalStore` subscription integration, throttling (`throttle` and `experimental_throttle`), file attachments, the MCP apps renderer / custom content parts, and automatic message submission via `sendAutomaticallyWhen`.

For the underlying framework-agnostic `AbstractChat` class and the `ChatTransport` interface that all UI integrations share, see [Framework-Agnostic Chat Architecture](#4.1). For Vue and Svelte equivalents, see [Vue and Svelte Integrations](#4.3). For React Server Components (`@ai-sdk/rsc`), see [React Server Components (@ai-sdk/rsc)](#4.5).

---

## Package Overview

`@ai-sdk/react` is located at `packages/react/` and published as `@ai-sdk/react`. It wraps the shared `AbstractChat` class from the `ai` package with React-idiomatic subscriptions via `useSyncExternalStore`.

| Property | Value |
|---|---|
| Package name | `@ai-sdk/react` |
| Peer dependency | `react` `^18 || ^19` |
| Key Hooks | `useChat`, `useObject`, `useCompletion` |

Sources: [packages/react/src/use-chat.ts:1-15](), [packages/react/src/use-object.ts:17-18]()

---

## Architecture and Data Flow

**Diagram: Bridging Natural Language Concepts to Code Entities (Package & Class Dependencies)**
```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    ChatUserInterface["Chat User Interface"]
    StructuredData["Structured Object Streaming"]
    TextCompletion["Text Completion Streaming"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    useChat["useChat() in packages/react/src/use-chat.ts"]
    useObject["useObject() in packages/react/src/use-object.ts"]
    useCompletion["useCompletion() in packages/react/src/use-completion.ts"]
    Chat_react["Chat in packages/react/src/chat.react.ts"]
    AbstractChat["AbstractChat in packages/ai/src/ui/chat.ts"]
    ChatTransport["ChatTransport in packages/ai/src/ui/chat-transport.ts"]
    DefaultChatTransport["DefaultChatTransport in packages/ai/src/ui/default-chat-transport.ts"]
    useSyncExternalStore["useSyncExternalStore (React)"]
  end

  ChatUserInterface --> useChat
  StructuredData --> useObject
  TextCompletion --> useCompletion
  useChat -->|"creates/holds ref to"| Chat_react
  useChat -->|"subscribes via"| useSyncExternalStore
  Chat_react -->|"extends"| AbstractChat
  AbstractChat -->|"configured by"| ChatInit["ChatInit<UI_MESSAGE>"]
  AbstractChat -->|"uses"| ChatTransport
  ChatTransport -->|"default impl"| DefaultChatTransport
```
Sources: [packages/react/src/use-chat.ts:1-120](), [packages/ai/src/ui/chat.ts:188-207]()

**Diagram: Bridging Chat Lifecycle Concepts to Code Entities (useChat Hook Internals)**
```mermaid
flowchart TD
  subgraph NaturalLanguage["Natural Language Space"]
    Component["React Component Rendering"]
    EventCallbacks["User Event Callbacks"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    useChat["useChat() in packages/react/src/use-chat.ts"]
    chatRef["chatRef = useRef<Chat<UI_MESSAGE>>"]
    latestRef["latestRef = useRef(ChatInit callbacks)"]
    subscribeMessages["~registerMessagesCallback()"]
    subscribeStatus["~registerStatusCallback()"]
    subscribeError["~registerErrorCallback()"]
    messages["messages (via useSyncExternalStore)"]
    status["status (via useSyncExternalStore)"]
    error["error (via useSyncExternalStore)"]
  end

  Component --> useChat
  EventCallbacks --> latestRef
  useChat --> chatRef
  useChat --> latestRef
  useChat --> subscribeMessages --> messages
  useChat --> subscribeStatus --> status
  useChat --> subscribeError --> error
```
Sources: [packages/react/src/use-chat.ts:77-219]()

The `useChat` hook stores the `Chat` instance in a `useRef` [packages/react/src/use-chat.ts:131-137](). On every render it refreshes a `latestRef` so that `onToolCall`, `onData`, `onFinish`, `onError`, and `sendAutomaticallyWhen` callbacks always use the latest closure values without recreating the `Chat` object [packages/react/src/use-chat.ts:77-106](). Reactivity is driven by `useSyncExternalStore`, which subscribes to internal registration methods on the `Chat` instance [packages/react/src/use-chat.ts:187-219]().

Sources: [packages/react/src/use-chat.ts:77-219]()

---

## `useChat` Hook and `UseChatHelpers`

Exported from `packages/react/src/use-chat.ts`.

### Signature

```typescript
function useChat<UI_MESSAGE extends UIMessage = UIMessage>(
  options?: UseChatOptions<UI_MESSAGE>
): UseChatHelpers<UI_MESSAGE>
```

Sources: [packages/react/src/use-chat.ts:71-76]()

### `UseChatOptions`

`UseChatOptions` is either `{ chat: Chat<UI_MESSAGE> }` (pass an existing `Chat` instance) or `ChatInit<UI_MESSAGE>` combined with React-specific parameters [packages/react/src/use-chat.ts:44-63]().

| Option | Type | Default | Description |
|---|---|---|---|
| `throttle` | `number` | `undefined` | Milliseconds to throttle message/data re-renders [packages/react/src/use-chat.ts:48-52](). |
| `experimental_throttle` | `number` | `undefined` | Deprecated alias for `throttle` [packages/react/src/use-chat.ts:54-58](). |
| `resume` | `boolean` | `false` | If `true`, automatically resumes an ongoing chat generation stream [packages/react/src/use-chat.ts:60-63](). |

Core options from `ChatInit<UI_MESSAGE>`:
- `id`: Unique chat session identifier [packages/ai/src/ui/chat.ts:196-202]().
- `messages`: Initial message history [packages/ai/src/ui/chat.ts:206-206]().
- `transport`: Custom `ChatTransport` instance (defaults to `DefaultChatTransport`) [packages/ai/src/ui/chat.ts:214-214]().
- `onFinish`: Callback invoked when assistant response completes [packages/ai/src/ui/chat.ts:187-194]().
- `sendAutomaticallyWhen`: Function determining whether to resubmit messages automatically [packages/ai/src/ui/chat.ts:126]().

### `UseChatHelpers` Return Values

`useChat` returns `UseChatHelpers<UI_MESSAGE>`, providing reactive state and control methods [packages/react/src/use-chat.ts:14-42]().

| Property / Method | Type | Description |
|---|---|---|
| `id` | `string` | The chat's unique identifier [packages/react/src/use-chat.ts:16-18](). |
| `setMessages` | `Function` | Updates messages state locally [packages/react/src/use-chat.ts:25-27](). |
| `messages` | `UI_MESSAGE[]` | Current reactive message array [packages/react/src/use-chat.ts:40](). |
| `status` | `ChatStatus` | `'submitted'`, `'streaming'`, `'ready'`, or `'error'` [packages/ai/src/ui/chat.ts:134](). |
| `error` | `Error \| undefined` | Last transport or stream error [packages/react/src/use-chat.ts:29](). |
| `sendMessage` | `Function` | Appends a message and triggers generation [packages/ai/src/ui/chat.ts:38](). |
| `stop` | `() => void` | Aborts the active stream [packages/ai/src/ui/chat.ts:34](). |
| `regenerate` | `Function` | Regenerates the last assistant message [packages/ai/src/ui/chat.ts:33](). |
| `resumeStream` | `Function` | Resumes a disconnected stream [packages/ai/src/ui/chat.ts:35](). |
| `addToolOutput` | `Function` | Supplies a tool result to the chat [packages/ai/src/ui/chat.ts:37](). |
| `addToolApprovalResponse` | `Function` | Approves or denies a tool call [packages/ai/src/ui/chat.ts:38](). |

Sources: [packages/react/src/use-chat.ts:14-43](), [packages/ai/src/ui/chat.ts:134-230]()

---

## `useObject` and `useCompletion` Hooks

### `useObject`
`useObject` enables streaming structured objects validated against a schema. It relies on SWR for underlying caching and handles partial JSON parsing via `parsePartialJson`.

**Diagram: useObject Hook Internals**
```mermaid
graph TD
  ReactComponent["ReactComponent"]
  useObject["useObject(options)"]
  useId["useId()"]
  useSWR["useSWR(key, null, { fallbackData })"]
  submit["submit(input)"]
  fetchAPI["fetch(api, options)"]
  parsePartialJson["parsePartialJson(accumulatedText)"]
  mutateSWR["mutate(currentObject)"]
  safeValidateTypes["safeValidateTypes(value, schema)"]

  ReactComponent --> useObject
  useObject --> useId
  useObject --> useSWR
  useObject --> submit
  submit --> fetchAPI
  fetchAPI --> parsePartialJson
  parsePartialJson --> mutateSWR
  parsePartialJson --> safeValidateTypes
```
Sources: [packages/react/src/use-object.ts:1-250]()

### `useCompletion`
`useCompletion` manages text completion text streams (single prompt-response text generation rather than multi-turn chats). It handles loading state, abort controllers, error handling, and completion submission.

Sources: [packages/react/src/use-completion.ts:1-150]()

---

## Throttling and `useSyncExternalStore` Integration

`useChat` uses `useSyncExternalStore` to synchronize the mutable `Chat` state class with React's concurrency model [packages/react/src/use-chat.ts:187-219]().

### `throttle` and `experimental_throttle`
When `throttle` or `experimental_throttle` is provided, update notifications are throttled using the specified millisecond wait interval [packages/react/src/use-chat.ts:48-58](). This prevents excessive re-rendering during high-frequency token streaming.

### Callback Refs Pattern
To avoid stale closures in user callbacks (`onFinish`, `onToolCall`, etc.), `useChat` keeps a `latestRef` updated on every render cycle [packages/react/src/use-chat.ts:202-225]().

Sources: [packages/react/src/use-chat.ts:187-225]()

---

## File Attachments and `sendAutomaticallyWhen`

### File Attachments
User messages support multi-modal file attachments using `FileUIPart` structures [packages/ai/src/ui/ui-messages.ts:189-228](). Browser file selections can be converted using `convertFileListToFileUIParts` [packages/ai/src/ui/chat.ts:14]().

### `sendAutomaticallyWhen`
The `sendAutomaticallyWhen` callback determines when messages should be automatically resubmitted (e.g. after a client-side tool execution or tool approval response) [packages/ai/src/ui/chat.ts:126]().

### MCP Apps Renderer and Custom Content Parts
The UI message architecture supports custom content parts (`CustomContentUIPart`) and Model Context Protocol (MCP) tool integrations, allowing specialized UI renderers (such as MCP apps widgets) to render within message part arrays based on `kind` or tool metadata [packages/ai/src/ui/ui-messages.ts:120-134]().

Sources: [packages/ai/src/ui/ui-messages.ts:120-228](), [packages/ai/src/ui/chat.ts:126]()

---

# Page: Vue and Svelte Integrations

# Vue and Svelte Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/04-ai-sdk-ui/08-object-generation.mdx](content/docs/04-ai-sdk-ui/08-object-generation.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/03-use-object.mdx](content/docs/07-reference/02-ai-sdk-ui/03-use-object.mdx)
- [examples/nuxt-openai/pages/use-object/index.vue](examples/nuxt-openai/pages/use-object/index.vue)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/angular/src/lib/structured-object.ng.test.ts](packages/angular/src/lib/structured-object.ng.test.ts)
- [packages/angular/src/lib/structured-object.ng.ts](packages/angular/src/lib/structured-object.ng.ts)
- [packages/langchain/CHANGELOG.md](packages/langchain/CHANGELOG.md)
- [packages/langchain/package.json](packages/langchain/package.json)
- [packages/llamaindex/CHANGELOG.md](packages/llamaindex/CHANGELOG.md)
- [packages/llamaindex/package.json](packages/llamaindex/package.json)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/react/src/use-object.ts](packages/react/src/use-object.ts)
- [packages/react/src/use-object.ui.test.tsx](packages/react/src/use-object.ui.test.tsx)
- [packages/rsc/CHANGELOG.md](packages/rsc/CHANGELOG.md)
- [packages/rsc/package.json](packages/rsc/package.json)
- [packages/rsc/tests/e2e/next-server/CHANGELOG.md](packages/rsc/tests/e2e/next-server/CHANGELOG.md)
- [packages/svelte/CHANGELOG.md](packages/svelte/CHANGELOG.md)
- [packages/svelte/package.json](packages/svelte/package.json)
- [packages/svelte/src/completion.svelte.test.ts](packages/svelte/src/completion.svelte.test.ts)
- [packages/svelte/src/structured-object.svelte.test.ts](packages/svelte/src/structured-object.svelte.test.ts)
- [packages/svelte/src/structured-object.svelte.ts](packages/svelte/src/structured-object.svelte.ts)
- [packages/vue/CHANGELOG.md](packages/vue/CHANGELOG.md)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/vue/src/TestUseObjectComponent.vue](packages/vue/src/TestUseObjectComponent.vue)
- [packages/vue/src/TestUseObjectCustomTransportComponent.vue](packages/vue/src/TestUseObjectCustomTransportComponent.vue)
- [packages/vue/src/index.ts](packages/vue/src/index.ts)
- [packages/vue/src/use-chat.ui.test.ts](packages/vue/src/use-chat.ui.test.ts)
- [packages/vue/src/use-object.ts](packages/vue/src/use-object.ts)
- [packages/vue/src/use-object.ui.test.tsx](packages/vue/src/use-object.ui.test.tsx)

</details>



This page covers the Vue (`@ai-sdk/vue`) and Svelte (`@ai-sdk/svelte`) integration packages within the Vercel AI SDK. These packages provide framework-specific wrappers around the `AbstractChat` conversational core from the core `ai` package. While React uses a hook-based pattern (`useChat`) with subscriptions to mutable state [packages/react/src/use-chat.ts:71-242](), Vue and Svelte leverage their native reactive state management systems — Vue uses the Composition API (`shallowRef`, `computed`) and Svelte uses its 5.x `$state` rune system — for seamless UI synchronization.

These integrations facilitate bi-directional reactive synchronization with chat state, handling message streaming, error states, and completion statuses, all routed through the common `AbstractChat` architecture.

For foundational chat architecture details, see [4.1 Framework-Agnostic Chat Architecture]().

---

## Architecture Overview

Both Vue and Svelte integrations extend the `AbstractChat` class from the core `ai` package, implementing the `ChatState` interface with framework-native reactivity primitives. This design enables `AbstractChat` to mutate state while relying on the framework's reactive system to update the UI.

Title: "Vue and Svelte Architecture"
```mermaid
graph TD
    subgraph CoreSDK["Core SDK packages/ai/src/ui/chat.ts"]
        AbstractChat["AbstractChat"]
        ChatState["ChatState"]
        ProcessStream["processUIMessageStream()"]
    end

    subgraph VueIntegration["Vue Integration packages/vue/src/use-chat.ts"]
        useChatVue["useChat()"]
        VueChat["VueChat"]
        chatStateWrapper["chatStateWrapper"]
        ShallowRef["shallowRef"]
    end

    subgraph SvelteIntegration["Svelte Integration packages/svelte/src/chat.svelte.ts"]
        SvelteChatClass["Chat"]
        SvelteState["$state"]
    end

    VueChat --> chatStateWrapper
    chatStateWrapper --> ShallowRef
    SvelteChatClass --> SvelteState
    VueChat --> AbstractChat
    SvelteChatClass --> AbstractChat
    AbstractChat --> ChatState
    AbstractChat --> ProcessStream
```
Sources: [packages/ai/src/ui/chat.ts:133-155](), [packages/vue/src/use-chat.ts:23-143](), [packages/svelte/src/chat.svelte.ts:11-50]()

---

## Vue Integration (`@ai-sdk/vue`)

### `useChat` Composable

The Vue integration exposes a `useChat` composable function that returns reactive references for chat state and proxy methods from an underlying `VueChat` instance, which extends `AbstractChat` [packages/vue/src/use-chat.ts:23-182]().

- Accepts a reactive or static initialization object (`BaseChatInit`) with optional starting messages, transport, and callbacks [packages/vue/src/use-chat.ts:90-182]().
- Initializes `shallowRef` reactive variables:
  - `messages: ShallowRef<UI_MESSAGE[]>`
  - `status: ShallowRef<ChatStatus>`
  - `error: ShallowRef<Error | undefined>`
- The `chatStateWrapper` object implements the `ChatState` interface, reading and writing these refs and triggering Vue reactivity explicitly via `triggerRef(messages)` when message arrays mutate [packages/vue/src/use-chat.ts:100-143]().

### `VueChat` Class

`VueChat` is a subclass of `AbstractChat`, constructed with `chatStateWrapper` as its `state` provider [packages/vue/src/use-chat.ts:23-37]().

Sources: [packages/vue/src/use-chat.ts:23-182]()

---

## Svelte Integration (`@ai-sdk/svelte`)

The Svelte integration is designed for **Svelte 5** and leverages its rune-based reactive state system (`$state`) for fine-grained automatic state synchronization [packages/svelte/src/chat.svelte.ts:1-50]().

### `Chat` Class

- The exported `Chat` class extends `AbstractChat` and uses a custom `SvelteChatState` implementation of `ChatState` [packages/svelte/src/chat.svelte.ts:11-20]().
- `SvelteChatState` stores `messages`, `status`, and `error` properties as `$state` runes:
  - `messages` is initialized as `$state([])`.
  - `status` is a `$state<ChatStatus>('ready')` rune.
  - `error` is a `$state<Error | undefined>(undefined)` rune.
- State-modifying methods mutate these runes directly, triggering Svelte's reactivity automatically [packages/svelte/src/chat.svelte.ts:22-50]().

Title: "Svelte Rune State Flow"
```mermaid
graph LR
    subgraph SvelteState["Svelte Chat State"]
        MSC["messages = $state([])"]
        SST["status = $state('ready')"]
        SERR["error = $state(undefined)"]
    end

    subgraph Getters["Chat Class Getters"]
        GM["get messages()"]
        GS["get status()"]
        GE["get error()"]
    end

    MSC --> GM
    SST --> GS
    SERR --> GE
```
Sources: [packages/svelte/src/chat.svelte.ts:11-50](), [packages/svelte/src/structured-object.svelte.ts:1-20]()

---

## Reactive State Synchronization Differences from React

| Aspect | React (`useChat`) | Vue (`useChat`) | Svelte (`Chat` class) |
|---|---|---|---|
| State primitives | `useSyncExternalStore` | `shallowRef` + manual `triggerRef()` | `$state` runes |
| State mutation | Imperative `Chat` mutates internal state | `chatStateWrapper` sets refs and triggers ref | Direct mutation of `$state` arrays |
| Subscription model | Explicit subscription & snapshot comparison | Dependency tracking, reactive refs | Compiler + run-time reactive runes |
| Error propagation | Via React state | Stored in ref, updated via wrapper | Stored in `$state` rune |

Sources: [packages/react/src/use-chat.ts:140-180](), [packages/vue/src/use-chat.ts:100-143](), [packages/svelte/src/chat.svelte.ts:22-50](), [packages/ai/src/ui/chat.ts:230-246]()

---

## Natural Language to Code Entities Mapping

Title: "Natural Language to Code Entities"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLVue["Vue useChat() composable"]
        NLSvelte["Svelte Chat class with $state"]
        NLObjectHelpers["Structured Object Helpers"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        VueFile["packages/vue/src/use-chat.ts"]
        SvelteFile["packages/svelte/src/chat.svelte.ts"]
        AbstractChatClass["AbstractChat packages/ai/src/ui/chat.ts"]
        ChatStateInterface["ChatState interface"]
        VueStateWrapper["chatStateWrapper"]
        SvelteChatStateClass["SvelteChatState"]
    end

    NLVue --> VueFile
    NLSvelte --> SvelteFile
    NLObjectHelpers --> VueFile
    NLObjectHelpers --> SvelteFile
    VueFile --> VueStateWrapper
    VueStateWrapper --> ChatStateInterface
    SvelteFile --> SvelteChatStateClass
    SvelteChatStateClass --> ChatStateInterface
    VueFile --> AbstractChatClass
    SvelteFile --> AbstractChatClass
```
Sources: [packages/vue/src/use-chat.ts:1-182](), [packages/svelte/src/chat.svelte.ts:1-50](), [packages/ai/src/ui/chat.ts:120-180]()

---

## Data Flow for Chat State Synchronization

Title: "Chat State Synchronization Data Flow"
```mermaid
sequenceDiagram
    participant API as AI Provider API
    participant Transport as ChatTransport
    participant AbstractChat as AbstractChat
    participant FrameworkState as VueRef or Svelte $state
    participant UI as Framework Component

    API->>Transport: Stream response chunks
    Transport->>AbstractChat: Receive raw chunks
    AbstractChat->>AbstractChat: processUIMessageStream()
    AbstractChat->>FrameworkState: Mutate messages, status, error
    FrameworkState->>UI: Reactive UI updates
    UI->>AbstractChat: sendMessage() / addToolOutput()
    AbstractChat->>Transport: Send API requests
```
Sources: [packages/ai/src/ui/chat.ts:200-246](), [packages/vue/src/use-chat.ts:90-182](), [packages/svelte/src/chat.svelte.ts:22-50]()

---

## References

- Vue `useChat` implementation and `VueChat` class: [packages/vue/src/use-chat.ts:23-182]()
- Svelte `Chat` class and `SvelteChatState`: [packages/svelte/src/chat.svelte.ts:11-50]()
- Core `AbstractChat` and `ChatState` interface: [packages/ai/src/ui/chat.ts:133-155]()
- Svelte structured object helpers: [packages/svelte/src/structured-object.svelte.ts]()
- Vue structured object helpers: [packages/vue/src/use-object.ts]()

---

# Page: Angular and Solid Integrations

# Angular and Solid Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/angular/package.json](examples/angular/package.json)
- [packages/angular/CHANGELOG.md](packages/angular/CHANGELOG.md)
- [packages/angular/package.json](packages/angular/package.json)

</details>



This page documents the Angular and Solid.js framework integrations for the AI SDK. These packages provide reactive UI components and services for building AI-powered chat and object generation interfaces using framework-specific patterns. Angular integration leverages Angular's signals and dependency injection system, while Solid integration uses Solid's reactive primitives.

For React integration patterns, see [React Integration (4.2)](). For Vue and Svelte integrations, see [Vue and Svelte Integrations (4.3)](). For the underlying framework-agnostic architecture, see [Framework-Agnostic Chat Architecture (4.1)]().

---

## Package Overview

The Angular and Solid integrations exist as separate packages in the monorepo structure. The Angular package tracks the core SDK's release cycles and has specific requirements for the Angular framework version.

| Package | Version | Peer Dependencies | Purpose |
|---------|---------|-------------------|---------|
| `@ai-sdk/angular` | `3.0.162` | `@angular/core >=16.0.0` | Angular services and components using signals and DI |
| `@ai-sdk/solid` | (Integrated via core) | TBD | Solid.js reactive primitives integration |

Sources: `[packages/angular/package.json:2-3]()`, `[packages/angular/package.json:50-52]()`, `[packages/angular/CHANGELOG.md:3-12]()`

---

## Angular Integration Architecture

### Package Structure and Dependencies

The Angular integration is built to be lean, relying on Angular's built-in signals rather than external state management libraries. It depends on the core `ai` package and `@ai-sdk/provider-utils`.

### Entity Mapping Diagram
This diagram maps the Angular package entities to their respective roles in the build and dependency system.

```mermaid
graph TB
    subgraph "Angular_Package_Entity_Space"
        ANGULAR_PKG["@ai-sdk/angular<br/>(packages/angular)"]
        ANGULAR_CORE_PEER["@angular/core<br/>>=16.0.0"]
        AI_CORE_DEP["ai<br/>workspace:*"]
        PROV_UTILS["@ai-sdk/provider-utils<br/>workspace:*"]
    end
    
    subgraph "Build_Artifacts"
        DIST_JS["dist/index.js<br/>(ESM)"]
        DIST_DTS["dist/index.d.ts<br/>(Types)"]
    end
    
    ANGULAR_PKG -- "peerDependencies" --> ANGULAR_CORE_PEER
    ANGULAR_PKG -- "dependencies" --> AI_CORE_DEP
    ANGULAR_PKG -- "dependencies" --> PROV_UTILS
    
    ANGULAR_PKG -- "exports" --> DIST_JS
    ANGULAR_PKG -- "exports" --> DIST_DTS
```

Sources: `[packages/angular/package.json:18-25]()`, `[packages/angular/package.json:36-39]()`, `[packages/angular/package.json:50-52]()`

---

### Angular-Specific Patterns

Angular integration utilizes the framework's native Dependency Injection (DI) and Signal APIs. Unlike React's `useChat`, the Angular implementation is designed to fit into the Angular service lifecycle.

| Feature | Angular Pattern | Implementation Detail |
|---------|----------------|-----------------------|
| **Reactivity** | Signals (`signal()`, `computed()`) | Requires `@angular/core >=16.0.0` |
| **Dependency Management** | Dependency Injection | Services provided in `'root'` or component level |
| **State Management** | Internal Signals | No external SWR/State libraries required |
| **Module Support** | ESM-only | `"type": "module"` in package.json |
| **Runtime Requirements** | Node.js >= 22 | Enforced by engine constraints |

The requirement for `@angular/core >=16.0.0` ensures that the integration can leverage the `Signal` type for reactive state, which provides a more synchronous and predictable update cycle compared to RxJS for UI state.

Sources: `[packages/angular/package.json:4-4]()`, `[packages/angular/package.json:50-55]()`, `[packages/angular/CHANGELOG.md:3-12]()`

---

## Implementation and Data Flow

### Structured Object Generation

The Angular integration provides specialized support for streaming structured JSON objects using the `experimental_useObject` pattern. This allows developers to define a Zod schema and receive partial updates as the model streams JSON.

### Object Streaming Data Flow
This diagram bridges the Natural Language request to the reactive Signal state updates in an Angular component.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PROMPT["'Generate 3 notifications'"]
    end

    subgraph "Code_Entity_Space"
        UI_COMP["Angular Component<br/>(examples/angular/src/app/app.component.ts)"]
        OBJ_SERVICE["useObject<br/>(@ai-sdk/angular)"]
        ZOD_SCHEMA["notificationSchema (Zod)"]
        PARSE_JSON["parsePartialJson()<br/>(ai)"]
        SIGNAL_STATE["object: Signal<DeepPartial<T>>"]
    end

    PROMPT --> UI_COMP
    UI_COMP -- "Uses" --> OBJ_SERVICE
    OBJ_SERVICE -- "Configured with" --> ZOD_SCHEMA
    OBJ_SERVICE -- "Fetch Stream & Pipe" --> PARSE_JSON
    PARSE_JSON -- "Updates internal state" --> SIGNAL_STATE
    SIGNAL_STATE -- "Reactive Bind" --> UI_COMP
```

Key aspects of the implementation:
- **Signals**: State is exposed as Angular `Signal` objects, allowing for fine-grained reactivity in templates.
- **Proxy Configuration**: Angular examples often use a `proxy.conf.json` to route AI requests to a local server (e.g., Express) to avoid CORS issues and handle environment variables securely.
- **Server Integration**: The Angular integration typically communicates with a backend running the AI SDK Core (e.g., `streamText` or `streamObject`).

Sources: `[packages/angular/package.json:36-39]()`, `[examples/angular/package.json:6-6]()`, `[examples/angular/package.json:14-29]()`

### Signal-Based State Mapping

The integration maps the internal chat and completion state to Angular Signals. This allows templates to bind directly to AI state with optimal change detection.

```mermaid
graph LR
    subgraph "Core_AI_SDK"
        ABSTRACT_CHAT["AbstractChat<br/>(Logic & Transport)"]
    end

    subgraph "Angular_Integration"
        CHAT_SERVICE["useChat Service<br/>(@ai-sdk/angular)"]
        MESSAGES_SIG["messages: Signal<Message[]>"]
        INPUT_SIG["input: WritableSignal<string>"]
        LOADING_SIG["isLoading: Signal<boolean>"]
    end

    subgraph "Angular_UI_Space"
        TEMPLATE["Component Template<br/>*ngFor='let m of messages()'"]
    end

    ABSTRACT_CHAT -- "updates" --> CHAT_SERVICE
    CHAT_SERVICE -- "writes to" --> MESSAGES_SIG
    CHAT_SERVICE -- "writes to" --> INPUT_SIG
    MESSAGES_SIG -- "binds" --> TEMPLATE
    INPUT_SIG -- "two-way bind" --> TEMPLATE
```

Sources: `[packages/angular/package.json:36-39]()`, `[examples/angular/package.json:14-24]()`

---

## Solid Integration

The AI SDK provides integration for Solid.js, leveraging its reactive primitives for efficient UI updates. While the monorepo primarily highlights React, Vue, Svelte, and Angular, the framework-agnostic core SDK can be integrated with Solid's reactive system. This involves wrapping the core SDK's streaming utilities with Solid's `createSignal` and `createResource` to manage state reactively.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PROMPT_SOLID["'Generate a task list'"]
    end

    subgraph "Code_Entity_Space"
        SOLID_COMP["Solid.js Component"]
        CREATE_SIGNAL["createSignal()<br/>(Solid.js)"]
        AI_CORE_STREAM["streamText()<br/>(ai)"]
        PARSE_JSON_SOLID["parsePartialJson()<br/>(ai)"]
        OBJECT_SIGNAL["object: Signal<DeepPartial<T>>"]
        LOADING_SIGNAL["isLoading: Signal<boolean>"]
    end

    PROMPT_SOLID --> SOLID_COMP
    SOLID_COMP -- "Calls" --> AI_CORE_STREAM
    AI_CORE_STREAM -- "Streams data" --> PARSE_JSON_SOLID
    PARSE_JSON_SOLID -- "Updates" --> OBJECT_SIGNAL
    SOLID_COMP -- "Manages" --> LOADING_SIGNAL
    OBJECT_SIGNAL -- "Renders in" --> SOLID_COMP
    LOADING_SIGNAL -- "Renders in" --> SOLID_COMP
```

Sources: `[packages/angular/package.json:36-39]()`, `[examples/angular/package.json:14-29]()`

---

## Version Coordination and Peer Dependencies

The Angular package is part of the coordinated release cycle. It tracks closely with the core `ai` package to ensure feature parity for streaming and tool calling.

### Dependency Chain
- **ai**: `workspace:*` (currently tracking v7)
- **@ai-sdk/provider-utils**: `workspace:*`
- **@angular/core**: `>=16.0.0` (Peer)

Sources: `[packages/angular/package.json:36-52]()`, `[packages/angular/CHANGELOG.md:3-12]()`

---

## Testing and Quality Infrastructure

The package uses `vitest` with `jsdom` to simulate the browser environment during testing.

| Script | Command | Purpose |
|--------|---------|---------|
| `test` | `vitest --config vitest.config.ts --run` | Executes the test suite once. |
| `type-check` | `tsc --build` | Validates TypeScript types across the package. |
| `build` | `tsdown` | Bundles the package into `dist/`. |

Sources: `[packages/angular/package.json:9-17]()`, `[packages/angular/package.json:40-50]()`

---

# Page: React Server Components (@ai-sdk/rsc)

# React Server Components (@ai-sdk/rsc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/42-batch.mdx](content/docs/03-ai-sdk-core/42-batch.mdx)
- [content/docs/07-reference/01-ai-sdk-core/80-smooth-stream.mdx](content/docs/07-reference/01-ai-sdk-core/80-smooth-stream.mdx)
- [content/docs/07-reference/03-ai-sdk-rsc/01-stream-ui.mdx](content/docs/07-reference/03-ai-sdk-rsc/01-stream-ui.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-invalid-prompt-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-invalid-prompt-error.mdx)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/batch/batch-types.test-d.ts](packages/ai/src/batch/batch-types.test-d.ts)
- [packages/ai/src/batch/batch-types.ts](packages/ai/src/batch/batch-types.ts)
- [packages/ai/src/batch/batch.test.ts](packages/ai/src/batch/batch.test.ts)
- [packages/ai/src/batch/batch.ts](packages/ai/src/batch/batch.ts)
- [packages/ai/src/batch/index.ts](packages/ai/src/batch/index.ts)
- [packages/ai/src/generate-object/validate-object-generation-input.ts](packages/ai/src/generate-object/validate-object-generation-input.ts)
- [packages/ai/src/generate-speech/stream-speech.test.ts](packages/ai/src/generate-speech/stream-speech.test.ts)
- [packages/ai/src/generate-speech/stream-speech.ts](packages/ai/src/generate-speech/stream-speech.ts)
- [packages/ai/src/generate-text/smooth-stream.test.ts](packages/ai/src/generate-text/smooth-stream.test.ts)
- [packages/ai/src/generate-text/smooth-stream.ts](packages/ai/src/generate-text/smooth-stream.ts)
- [packages/ai/src/prompt/prompt.ts](packages/ai/src/prompt/prompt.ts)
- [packages/ai/src/prompt/standardize-prompt.test.ts](packages/ai/src/prompt/standardize-prompt.test.ts)
- [packages/ai/src/prompt/standardize-prompt.ts](packages/ai/src/prompt/standardize-prompt.ts)
- [packages/langchain/CHANGELOG.md](packages/langchain/CHANGELOG.md)
- [packages/langchain/package.json](packages/langchain/package.json)
- [packages/llamaindex/CHANGELOG.md](packages/llamaindex/CHANGELOG.md)
- [packages/llamaindex/package.json](packages/llamaindex/package.json)
- [packages/provider/src/batch/v4/batch-v4.ts](packages/provider/src/batch/v4/batch-v4.ts)
- [packages/provider/src/batch/v4/index.ts](packages/provider/src/batch/v4/index.ts)
- [packages/provider/src/language-model/v4/index.ts](packages/provider/src/language-model/v4/index.ts)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/package.json](packages/react/package.json)
- [packages/rsc/CHANGELOG.md](packages/rsc/CHANGELOG.md)
- [packages/rsc/package.json](packages/rsc/package.json)
- [packages/rsc/tests/e2e/next-server/CHANGELOG.md](packages/rsc/tests/e2e/next-server/CHANGELOG.md)
- [packages/svelte/CHANGELOG.md](packages/svelte/CHANGELOG.md)
- [packages/svelte/package.json](packages/svelte/package.json)
- [packages/vue/CHANGELOG.md](packages/vue/CHANGELOG.md)
- [packages/vue/package.json](packages/vue/package.json)

</details>



## Purpose and Scope

The `@ai-sdk/rsc` package provides React Server Components (RSC) integration for the AI SDK, enabling server-side streaming of AI-generated content directly to React Server Components in Next.js applications [packages/rsc/package.json:2-5](). This package allows developers to execute AI generation logic on the server and stream UI components or structured data back to the client without traditional API routes or client-side fetching [packages/rsc/package.json:2-5]().

It leverages Next.js App Router features like Server Actions and streaming to provide a seamless developer experience when building AI-powered interfaces that require complex UI state transitions, bridging the framework-agnostic `ai` core and React's server-side rendering capabilities [packages/rsc/package.json:46-51]().

**Sources:** [packages/rsc/package.json:2-5](), [packages/rsc/package.json:46-51]()

---

## Package Architecture and Dual Build System

The package employs a conditional exports strategy to provide separate implementations for server and client environments [packages/rsc/package.json:28-33](). This ensures that server-only logic (such as model invocation wrappers and Node.js-specific utilities) remains on the server, while client-side hooks and stream consumption logic are packaged for browser execution [packages/rsc/package.json:28-33]().

### Package Exports Mapping

| Export Condition | File | Environment | Purpose |
|-----------------|------|-------------|---------|
| `react-server` | `./dist/rsc-server.js` | Server Components | Streaming creation, AI actions, `streamUI`, `createStreamableUI` [packages/rsc/package.json:28-33]() |
| `import` / `default` | `./dist/rsc-client.js` | Client Components | Stream consumption, `useStreamableValue` [packages/rsc/package.json:28-33]() |

### Entity Space to Code Space: Architecture

The following diagram bridges the conceptual "Natural Language Space" of RSC integration to the actual "Code Entity Space" found in the package exports and key functions.

Title: "RSC Export Architecture Diagram"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        RSC_INT["RSC Integration Layer"]
        SERVER_ENV["Server Environment"]
        CLIENT_ENV["Client Environment"]
    end
    
    subgraph "CodeEntitySpace"["Code Entity Space (@ai-sdk/rsc)"]
        subgraph "Exports"["Exports (package.json)"]
            EXP_ROOT["."]
            COND_RS["react-server"]
            COND_MOD["import/default"]
        end
        
        subgraph "ImplementationFiles"["Implementation Files"]
            FILE_SERVER["dist/rsc-server.js"]
            FILE_CLIENT["dist/rsc-client.js"]
        end
        
        subgraph "KeyEntities"["Key Entities"]
            FUNC_SUI["streamUI"]
            FUNC_CSUI["createStreamableUI"]
            FUNC_CSV["createStreamableValue"]
            HOOK_USV["useStreamableValue"]
        end
    end
    
    RSC_INT --> EXP_ROOT
    SERVER_ENV --> COND_RS
    CLIENT_ENV --> COND_MOD
    
    COND_RS --> FILE_SERVER
    COND_MOD --> FILE_CLIENT
    
    FILE_SERVER --> FUNC_SUI
    FILE_SERVER --> FUNC_CSUI
    FILE_SERVER --> FUNC_CSV
    
    FILE_CLIENT --> HOOK_USV
```

**Sources:** [packages/rsc/package.json:2-33]()

---

## Server-Side Streaming with streamUI

`streamUI` is a specialized function designed to create streamable UI directly from LLMs [packages/rsc/src/stream-ui/stream-ui.tsx](). It executes within a Next.js Server Action and returns a result that can include React nodes updating dynamically as the model generates content.

### Key Features
- **Tool-to-UI Mapping:** Maps LLM tool calls directly to React components rendered on the server and streamed to the client [packages/rsc/src/stream-ui/stream-ui.tsx]().
- **Progressive Updates:** Supports generators to provide intermediate UI states before the final component is ready [packages/rsc/src/stream-ui/stream-ui.tsx]().
- **Core Integration:** Integrates with the `ai` core package to interact with multiple model providers [packages/rsc/package.json:46-51]().

### Data Flow: Server Action to Client UI

Title: "RSC Data Flow Diagram"
```mermaid
sequenceDiagram
    participant Browser as "Client Component (use client)"
    participant Action as "Server Action (actions.tsx)"
    participant SUI as "streamUI()"
    participant Model as "LanguageModelV4 (ai)"
    participant StreamUI as "createStreamableUI"
    
    Browser->>Action: "Invoke Action (submitPrompt)"
    Action->>SUI: "Call streamUI({ model, tools, prompt })"
    SUI->>StreamUI: "Initialize Streamable UI"
    SUI->>Model: "Invoke doStream()"
    
    loop Streaming Chunks
        Model-->>SUI: "Text Delta / Tool Call"
        SUI->>StreamUI: ".update(<Component />)"
        StreamUI-->>Browser: "RSC Payload (Incremental)"
    end
    
    SUI->>StreamUI: ".done(<FinalComponent />)"
    StreamUI-->>Browser: "Final RSC Payload"
```

**Sources:** [packages/rsc/package.json:46-51](), [packages/ai/package.json:60](), [packages/rsc/src/stream-ui/stream-ui.tsx]()

---

## Streamable UI Pattern and createStreamableUI()

`createStreamableUI` is the underlying primitive allowing developers to push React components from the server to the client [packages/rsc/src/stream-ui/stream-ui.tsx]().

1.  **Initialization:** The server creates a UI stream container [packages/rsc/src/stream-ui/stream-ui.tsx]().
2.  **Updates:** As the AI processes or async data arrives, the server calls `.update()` with new React elements [packages/rsc/src/stream-ui/stream-ui.tsx]().
3.  **Completion:** The server calls `.done()` to close the stream and finalize the UI state [packages/rsc/src/stream-ui/stream-ui.tsx]().

This pattern is fundamental for Generative UI implementations where the model determines component presentation based on runtime context.

**Sources:** [packages/rsc/src/stream-ui/stream-ui.tsx]()

---

## Next.js App Router Integration

The package integrates natively with the Next.js `react-server` environment, leveraging internal module resolution for serializing components over the wire [packages/rsc/package.json:65]().

### Dependencies and Compatibility
- **React Version:** Requires React 18 or 19 (including canary releases for full RSC support) [packages/rsc/package.json:71]().
- **AI Core:** Built on top of `ai` and `@ai-sdk/provider` to ensure provider interoperability [packages/rsc/package.json:47-49]().
- **State Synchronization:** Utilizes `jsondiffpatch` internally for efficient payload diffing between server and client [packages/rsc/package.json:50]().

**Sources:** [packages/rsc/package.json:28-33](), [packages/rsc/package.json:47-51](), [packages/rsc/package.json:65](), [packages/rsc/package.json:71]()

---

# Page: AI SDK Harnesses

# AI SDK Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx](content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx)
- [content/docs/03-ai-sdk-harnesses/03-tools.mdx](content/docs/03-ai-sdk-harnesses/03-tools.mdx)
- [packages/harness-claude-code/CHANGELOG.md](packages/harness-claude-code/CHANGELOG.md)
- [packages/harness-claude-code/package.json](packages/harness-claude-code/package.json)
- [packages/harness-codex/CHANGELOG.md](packages/harness-codex/CHANGELOG.md)
- [packages/harness-codex/package.json](packages/harness-codex/package.json)
- [packages/harness-pi/CHANGELOG.md](packages/harness-pi/CHANGELOG.md)
- [packages/harness-pi/package.json](packages/harness-pi/package.json)
- [packages/harness/CHANGELOG.md](packages/harness/CHANGELOG.md)
- [packages/harness/package.json](packages/harness/package.json)
- [packages/harness/src/agent/harness-agent-session.ts](packages/harness/src/agent/harness-agent-session.ts)
- [packages/harness/src/agent/harness-agent-settings.test-d.ts](packages/harness/src/agent/harness-agent-settings.test-d.ts)
- [packages/harness/src/agent/harness-agent-settings.ts](packages/harness/src/agent/harness-agent-settings.ts)
- [packages/harness/src/agent/harness-agent.test.ts](packages/harness/src/agent/harness-agent.test.ts)
- [packages/harness/src/agent/harness-agent.ts](packages/harness/src/agent/harness-agent.ts)
- [packages/harness/src/agent/index.ts](packages/harness/src/agent/index.ts)
- [packages/harness/src/agent/internal/deferred-sandbox-setup.ts](packages/harness/src/agent/internal/deferred-sandbox-setup.ts)
- [packages/harness/src/agent/internal/denied-tool-output.test.ts](packages/harness/src/agent/internal/denied-tool-output.test.ts)
- [packages/harness/src/agent/internal/harness-stream-text-result.ts](packages/harness/src/agent/internal/harness-stream-text-result.ts)
- [packages/harness/src/agent/internal/lifecycle-state-validation.ts](packages/harness/src/agent/internal/lifecycle-state-validation.ts)
- [packages/harness/src/agent/internal/run-prompt.test.ts](packages/harness/src/agent/internal/run-prompt.test.ts)
- [packages/harness/src/agent/internal/run-prompt.ts](packages/harness/src/agent/internal/run-prompt.ts)
- [packages/harness/src/agent/internal/sandbox-operations.ts](packages/harness/src/agent/internal/sandbox-operations.ts)
- [packages/harness/src/agent/internal/strip-work-dir.test.ts](packages/harness/src/agent/internal/strip-work-dir.test.ts)
- [packages/harness/src/agent/internal/strip-work-dir.ts](packages/harness/src/agent/internal/strip-work-dir.ts)
- [packages/harness/src/agent/internal/translate-stream-part.test.ts](packages/harness/src/agent/internal/translate-stream-part.test.ts)
- [packages/harness/src/agent/internal/translate-stream-part.ts](packages/harness/src/agent/internal/translate-stream-part.ts)
- [packages/harness/src/agent/internal/turn-telemetry.test.ts](packages/harness/src/agent/internal/turn-telemetry.test.ts)
- [packages/harness/src/agent/internal/turn-telemetry.ts](packages/harness/src/agent/internal/turn-telemetry.ts)
- [packages/harness/src/agent/internal/validate-tool-call.test.ts](packages/harness/src/agent/internal/validate-tool-call.test.ts)
- [packages/harness/src/agent/telemetry-integration.test.ts](packages/harness/src/agent/telemetry-integration.test.ts)
- [packages/harness/src/bridge/disk-replay.integration.test.ts](packages/harness/src/bridge/disk-replay.integration.test.ts)
- [packages/harness/src/bridge/index.test.ts](packages/harness/src/bridge/index.test.ts)
- [packages/harness/src/bridge/index.ts](packages/harness/src/bridge/index.ts)
- [packages/harness/src/bridge/reconnect.integration.test.ts](packages/harness/src/bridge/reconnect.integration.test.ts)
- [packages/harness/src/utils/sandbox-channel.test.ts](packages/harness/src/utils/sandbox-channel.test.ts)
- [packages/harness/src/utils/sandbox-channel.ts](packages/harness/src/utils/sandbox-channel.ts)
- [packages/harness/src/v1/harness-v1-builtin-tool.test-d.ts](packages/harness/src/v1/harness-v1-builtin-tool.test-d.ts)
- [packages/harness/src/v1/harness-v1-lifecycle-state.ts](packages/harness/src/v1/harness-v1-lifecycle-state.ts)
- [packages/harness/src/v1/harness-v1-session.ts](packages/harness/src/v1/harness-v1-session.ts)
- [packages/harness/src/v1/harness-v1-stream-part.test-d.ts](packages/harness/src/v1/harness-v1-stream-part.test-d.ts)
- [packages/harness/src/v1/harness-v1-stream-part.ts](packages/harness/src/v1/harness-v1-stream-part.ts)
- [packages/harness/src/v1/index.ts](packages/harness/src/v1/index.ts)
- [packages/harness/tsconfig.json](packages/harness/tsconfig.json)
- [packages/sandbox-just-bash/CHANGELOG.md](packages/sandbox-just-bash/CHANGELOG.md)
- [packages/sandbox-just-bash/package.json](packages/sandbox-just-bash/package.json)
- [packages/sandbox-vercel/CHANGELOG.md](packages/sandbox-vercel/CHANGELOG.md)
- [packages/sandbox-vercel/package.json](packages/sandbox-vercel/package.json)

</details>



The AI SDK Harnesses provide an experimental system designed to integrate and run well-established agent runtimes—such as **Claude Code**, **Codex**, **Pi**, **DeepAgents**, **OpenCode**, **Grok Build**, **ACP**, **Cline**, **Cursor**, and **fx**—through a unified interface. This system abstracts the diverse complexities of interacting with multiple agent environments, offering a consistent model for managing agent sessions, executing tools, and processing outputs. It effectively bridges external agent runtimes with the AI SDK’s core capabilities, including streaming output and UI integration, enabling uniform handling of agents across providers and environments.

This page offers a high-level overview of the harness system architecture, main components, and how they relate. For in-depth information on specific parts of the system, please refer to the child pages linked below.

---

## Harness Architecture and HarnessAgent

Central to the harness system is the `HarnessV1` specification, defining a uniform protocol to interact with various agent runtimes and sessions [packages/harness/src/agent/internal/run-prompt.ts:4-15](). The `HarnessAgent` class implements this specification as the main entry point for running harnessed agents inside sandboxed environments [packages/harness/package.json:40-44](). 

The `HarnessAgent` manages the lifecycle of harness sessions, supporting operations such as session creation, detachment, stopping, and destruction. It separates the harness runtime abstraction from underlying provider and model details. It supports stream translation layers (notably via the `toHarnessStream` utility) to convert harness-native event streams into the AI SDK's streaming message formats, enabling easy integration with hooks like `useChat` and the UI message stream.

The harness architecture is designed to track lifecycle callbacks, telemetry, tool execution, and prompt/response streaming, ensuring robust end-to-end control over the interaction with complex agent runtimes.

For full technical details on the specification, lifecycle, and integration, see the child page [Harness Architecture and HarnessAgent](#5.1).

### Harness Execution and Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Session Initialization"] --> B["Turn Execution & Prompt Streaming"]
        B --> C["Tool Resolution & Stream Translation"]
    end

    subgraph "CodeEntitySpace"
        D["HarnessAgent (packages/harness/src/agent/harness-agent.ts)"] --> E["runPrompt (packages/harness/src/agent/internal/run-prompt.ts)"]
        E --> F["HarnessV1Session (packages/harness/src/v1/harness-v1-session.ts)"]
        F --> G["toHarnessStream (packages/harness/src/agent/internal/to-harness-stream.ts)"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```

Sources:  
[packages/harness/src/agent/harness-agent.ts:1-50](),  
[packages/harness/src/agent/internal/run-prompt.ts:4-16](),  
[packages/harness/src/v1/harness-v1-session.ts:1-40]()

---

## Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)

Harness adapters are specialized adapter packages enabling the AI SDK to communicate with individual external agent runtimes by implementing and adapting the harness protocol to those runtimes. 

Examples include:  
- `@ai-sdk/harness-claude-code` [packages/harness-claude-code/package.json:47-48](),
- `@ai-sdk/harness-codex` [packages/harness-codex/package.json:47-47](),
- `@ai-sdk/harness-pi` [packages/harness-pi/package.json:40-41](),

along with others for DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, and fx environments.

These adapters handle runtime-specific configuration, authentication, credential forwarding, bridge communication protocols (including WebSocket bridges), lifecycle and session resume behaviors, and model management. They operate under three main runtime placements: bridge-backed (using a dedicated sandbox bridge), host-driven (running locally or in-host), and ACP (Agent Control Plane) runtime patterns.

For full coverage of harness adapters, configuration, bridge protocols, and authentication, see the child page [Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)](#5.2).

### Harness Adapter Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        X["Adapter Configuration & Handshake"] --> Y["Bridge or Host Runtime Connection"]
        Y --> Z["Agent SDK Execution"]
    end

    subgraph "CodeEntitySpace"
        HarnessAgent["HarnessAgent (packages/harness)"] --> ClaudeCodeAdapter["@ai-sdk/harness-claude-code"]
        HarnessAgent --> CodexAdapter["@ai-sdk/harness-codex"]
        HarnessAgent --> PiAdapter["@ai-sdk/harness-pi"]
        ClaudeCodeAdapter --> ClaudeSDK["@anthropic-ai/claude-agent-sdk"]
        CodexAdapter --> CodexSDK["@openai/codex-sdk"]
        PiAdapter --> PiSDK["@earendil-works/pi-coding-agent"]
    end

    X -.-> ClaudeCodeAdapter
    Y -.-> ClaudeSDK
```

Sources:  
[packages/harness/package.json:33-55](),  
[packages/harness-claude-code/package.json:47-48](),  
[packages/harness-codex/package.json:47-47](),  
[packages/harness-pi/package.json:40-41]()

---

## Sandbox Providers and Terminal UI

Sandbox providers are responsible for managing isolated runtime environments where harnessed agents execute. The AI SDK supplies sandbox implementations including `@ai-sdk/sandbox-vercel` and `@ai-sdk/sandbox-just-bash` that conform to the `HarnessV1SandboxProvider` interface [packages/sandbox-vercel/package.json:37-41](), [packages/sandbox-just-bash/package.json:37-41](). They handle workspace mirroring (syncing files between the host and sandbox), sandbox lifecycle, filesystem operations, and network port exposure for the bridge-backed runtime mode.

These sandbox providers abstract the environment details and enable agent processes to run securely and reproducibly.

In addition, the `@ai-sdk/tui` package offers a terminal user interface for observing and interacting with harness sessions. It supports interactive tool approval workflows (e.g. when agents request permission to perform actions), markdown rendering, real-time telemetry display, and stepping through sessions interactively.

For more information on sandbox providers, mirroring, port exposure, and the terminal UI, see [Sandbox Providers and Terminal UI](#5.3).

### Sandbox Implementation Architecture

```mermaid
graph TD
    subgraph "Harness-Interface-Space"
        HAgent["HarnessAgent (packages/harness)"] --> IProvider["HarnessV1SandboxProvider"]
    end

    subgraph "Provider-Package-Space"
        IProvider --> VercelSB["@ai-sdk/sandbox-vercel"]
        IProvider --> BashSB["@ai-sdk/sandbox-just-bash"]
    end

    subgraph "Runtime-Dependency-Space"
        VercelSB --> VSDK["@vercel/sandbox"]
        BashSB --> JBash["just-bash"]
    end
```

Sources:  
[packages/sandbox-vercel/package.json:37-41](),  
[packages/sandbox-just-bash/package.json:37-41](),  
[packages/harness/package.json:33-55]()

---

## Policy-Based Tool Approvals (@ai-sdk/policy-opa)

The AI SDK leverages policy-as-code for controlling tool execution approvals through the `@ai-sdk/policy-opa` package. This package uses the **Open Policy Agent (OPA)** to author and enforce authorization policies dynamically when an agent attempts to run tools.

Key functions include:  
- `opaPolicy` and `optionalOpaPolicy` for policy evaluation,  
- `opaCapabilityMiddleware` to integrate policy enforcement transparently into tool call workflows,  
- Shadow mode to observe policy effects without blocking,  
- Wrappers like `wrapMcpTools` to enable OPA in MCP (Model Control Plane) tool sets,  
- Support for both WASM and HTTP OPA backends,  
- Facilities for writing custom Rego policies authoring authorization logic.

For full documentation on configuring and leveraging OPA for tool approval, see [Policy-Based Tool Approvals (@ai-sdk/policy-opa)](#5.4).

Sources: [packages/policy-opa/package.json:1-50]()

---

## Workflow Harness and Durable Execution

The AI SDK harness system integrates with the durable workflow framework through the `@ai-sdk/workflow` and `@ai-sdk/workflow-harness` packages. These packages enable multi-step, stateful agent workflows by composing harness agent executions into serializable steps.

Highlights include:  
- `WorkflowAgent` class for running harnesses within workflow steps,  
- Utilities like `do-stream-step` and `stream-text-iterator` for streaming step execution,  
- Serializable schemas for harness state and results,  
- `runHarnessAgent` slices to encapsulate harness execution as workflow jobs,  
- Support for model serialization via the `WORKFLOW_SERIALIZE` metadata.

This facility allows for durable orchestration of agent runs with persistence, failover, and complex branching logic.

For details, see [Workflow Harness and Durable Execution](#5.5).

Sources: [packages/workflow/package.json:1-50](),  
[packages/workflow-harness/package.json:1-50]()

---

# Summary

The AI SDK Harness system modularizes and normalizes interactions across multiple AI agent runtimes through:  
- A common specification (HarnessV1) and `HarnessAgent` core class managing lifecycle and streaming,  
- Adapter packages bridging the AI SDK to specific agent runtimes,  
- Sandbox providers running agent code securely in isolated environments,  
- Terminal-based UI support for interactive workflows,  
- Policy-based tool execution approval via OPA,  
- Integration with durable workflow orchestration for robust multi-step agent scenarios.

Together, these components empower the AI SDK to support a wide ecosystem of agent environments in a consistent, extensible, and observable manner.

For deep technical dives, see the linked child pages:  
- [Harness Architecture and HarnessAgent](#5.1)  
- [Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)](#5.2)  
- [Sandbox Providers and Terminal UI](#5.3)  
- [Policy-Based Tool Approvals (@ai-sdk/policy-opa)](#5.4)  
- [Workflow Harness and Durable Execution](#5.5)  

---

Sources:  
- [packages/harness/src/agent/internal/run-prompt.ts:4-15, 16-189](),  
- [packages/harness/package.json:33-55](),  
- [packages/harness-claude-code/package.json:2-77](),  
- [packages/harness-codex/package.json:2-76](),  
- [packages/harness-pi/package.json:2-76](),  
- [packages/sandbox-vercel/package.json:2-69](),  
- [packages/sandbox-just-bash/package.json:2-69](),  
- [packages/policy-opa/package.json:1-50](),  
- [packages/workflow/package.json:1-50](),  
- [packages/workflow-harness/package.json:1-50]()

---

# Page: Harness Architecture and HarnessAgent

# Harness Architecture and HarnessAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx](content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx)
- [content/docs/03-ai-sdk-harnesses/03-tools.mdx](content/docs/03-ai-sdk-harnesses/03-tools.mdx)
- [packages/harness/src/agent/harness-agent-session.ts](packages/harness/src/agent/harness-agent-session.ts)
- [packages/harness/src/agent/harness-agent-settings.test-d.ts](packages/harness/src/agent/harness-agent-settings.test-d.ts)
- [packages/harness/src/agent/harness-agent-settings.ts](packages/harness/src/agent/harness-agent-settings.ts)
- [packages/harness/src/agent/harness-agent.test.ts](packages/harness/src/agent/harness-agent.test.ts)
- [packages/harness/src/agent/harness-agent.ts](packages/harness/src/agent/harness-agent.ts)
- [packages/harness/src/agent/index.ts](packages/harness/src/agent/index.ts)
- [packages/harness/src/agent/internal/deferred-sandbox-setup.ts](packages/harness/src/agent/internal/deferred-sandbox-setup.ts)
- [packages/harness/src/agent/internal/denied-tool-output.test.ts](packages/harness/src/agent/internal/denied-tool-output.test.ts)
- [packages/harness/src/agent/internal/harness-stream-text-result.ts](packages/harness/src/agent/internal/harness-stream-text-result.ts)
- [packages/harness/src/agent/internal/lifecycle-state-validation.ts](packages/harness/src/agent/internal/lifecycle-state-validation.ts)
- [packages/harness/src/agent/internal/run-prompt.test.ts](packages/harness/src/agent/internal/run-prompt.test.ts)
- [packages/harness/src/agent/internal/run-prompt.ts](packages/harness/src/agent/internal/run-prompt.ts)
- [packages/harness/src/agent/internal/sandbox-operations.ts](packages/harness/src/agent/internal/sandbox-operations.ts)
- [packages/harness/src/agent/internal/strip-work-dir.test.ts](packages/harness/src/agent/internal/strip-work-dir.test.ts)
- [packages/harness/src/agent/internal/strip-work-dir.ts](packages/harness/src/agent/internal/strip-work-dir.ts)
- [packages/harness/src/agent/internal/translate-stream-part.test.ts](packages/harness/src/agent/internal/translate-stream-part.test.ts)
- [packages/harness/src/agent/internal/translate-stream-part.ts](packages/harness/src/agent/internal/translate-stream-part.ts)
- [packages/harness/src/agent/internal/turn-telemetry.test.ts](packages/harness/src/agent/internal/turn-telemetry.test.ts)
- [packages/harness/src/agent/internal/turn-telemetry.ts](packages/harness/src/agent/internal/turn-telemetry.ts)
- [packages/harness/src/agent/internal/validate-tool-call.test.ts](packages/harness/src/agent/internal/validate-tool-call.test.ts)
- [packages/harness/src/agent/telemetry-integration.test.ts](packages/harness/src/agent/telemetry-integration.test.ts)
- [packages/harness/src/bridge/disk-replay.integration.test.ts](packages/harness/src/bridge/disk-replay.integration.test.ts)
- [packages/harness/src/bridge/index.test.ts](packages/harness/src/bridge/index.test.ts)
- [packages/harness/src/bridge/index.ts](packages/harness/src/bridge/index.ts)
- [packages/harness/src/bridge/reconnect.integration.test.ts](packages/harness/src/bridge/reconnect.integration.test.ts)
- [packages/harness/src/utils/sandbox-channel.test.ts](packages/harness/src/utils/sandbox-channel.test.ts)
- [packages/harness/src/utils/sandbox-channel.ts](packages/harness/src/utils/sandbox-channel.ts)
- [packages/harness/src/v1/harness-v1-builtin-tool.test-d.ts](packages/harness/src/v1/harness-v1-builtin-tool.test-d.ts)
- [packages/harness/src/v1/harness-v1-lifecycle-state.ts](packages/harness/src/v1/harness-v1-lifecycle-state.ts)
- [packages/harness/src/v1/harness-v1-session.ts](packages/harness/src/v1/harness-v1-session.ts)
- [packages/harness/src/v1/harness-v1-stream-part.test-d.ts](packages/harness/src/v1/harness-v1-stream-part.test-d.ts)
- [packages/harness/src/v1/harness-v1-stream-part.ts](packages/harness/src/v1/harness-v1-stream-part.ts)
- [packages/harness/src/v1/index.ts](packages/harness/src/v1/index.ts)
- [packages/harness/tsconfig.json](packages/harness/tsconfig.json)

</details>



## Purpose and Scope

This page details the architecture of the AI SDK's experimental harness system, focusing on the `HarnessV1` specification, the `HarnessAgent` class, sandbox lifecycles, session management, turn telemetry, stream translation, and integration with UI frameworks via `useChat` and `toUIMessageStream`.

Sources:
- [content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx:1-40]()
- [packages/harness/src/agent/harness-agent.ts:1-170]()

## HarnessV1 Specification

The `HarnessV1` specification defines a standardized interface for integrating third-party agent runtimes through a uniform contract. This abstraction accommodates diverse agent runtimes by specifying consistent lifecycle methods, event streaming, and state management.

Key entities include:

- **`HarnessV1`**: The core adapter interface representing a harness (e.g., Claude Code adapter). It declares `harnessId`, `builtinTools`, and the asynchronous `doStart()` method which initiates a new session [packages/harness/src/agent/harness-agent.ts:1-182]().
- **`HarnessV1Session`**: Represents an active runtime session associated with a specific harness. Core session methods include `doPromptTurn()`, `doContinueTurn()`, `doCompact()`, `doDetach()`, `doStop()`, `doDestroy()`, and `doSuspendTurn()`.
- **`HarnessV1StreamPart`**: A union type representing discrete event chunks emitted by the harness runtime during processing (e.g., `text-delta`, `reasoning-delta`, `tool-call`, `tool-result`, `finish-step`).

Sources:
- [packages/harness/src/v1/index.ts:1-20]()
- [packages/harness/src/v1/harness-v1-session.ts:1-50]()
- [packages/harness/src/v1/harness-v1-stream-part.ts:1-100]()
- [packages/harness/src/agent/internal/run-prompt.ts:1-166]()

Title: Harness System Architecture Overview
```mermaid
graph TD
    User["UserApplication"] -->|run(prompt)| Agent["HarnessAgent"]
    Agent -->|createSession()| Session["HarnessAgentSession"]
    Session -->|doStart()| Adapter["HarnessAgentAdapter"]
    Adapter -->|spawn bridge| Sandbox["SandboxSession"]
    
    subgraph SandboxEnvironment
        Bridge["runBridge (packages/harness/src/bridge/index.ts)"]
        Runtime["AgentRuntime (CLI)"]
        Bridge <--> Runtime
    end

    Sandbox -->|WebSocket| Bridge
    Bridge -->|HarnessV1StreamPart| Adapter
    Adapter -->|TextStreamPart| Agent
```
Sources:
- [packages/harness/src/agent/harness-agent.ts:1-182]()
- [packages/harness/src/agent/harness-agent-session.ts:1-150]()
- [packages/harness/src/bridge/index.ts:1-30]()

## HarnessAgent Class and Sandbox Lifecycle

The `HarnessAgent` class is the primary AI SDK `Agent` implementation communicating with a harness adapter [packages/harness/src/agent/harness-agent.ts:1-182](). It manages configuration and spawn workflows while delegating live session execution to `HarnessAgentSession` [packages/harness/src/agent/harness-agent-session.ts:88-150]().

### Sandbox Provisioning and Isolation

- **Provisioning**: `createSession` provisions or reuses a sandbox session via a `HarnessV1SandboxProvider` or caller-supplied sandbox session, then invokes the harness adapter's `doStart` [packages/harness/src/agent/harness-agent.ts:1-182]().
- **Workspace Isolation**: Working directories are isolated per session (e.g., under `/vercel/sandbox/...`). The agent strips absolute working directory prefixes from tool inputs and results using `stripWorkDir()` to ensure clean relative paths [packages/harness/src/agent/internal/strip-work-dir.ts:1-64]().

Sources:
- [packages/harness/src/agent/harness-agent.ts:1-182]()
- [packages/harness/src/agent/harness-agent-session.ts:88-190]()
- [packages/harness/src/agent/internal/strip-work-dir.ts:1-64]()

### Harness vs. Provider/Model Distinction

| Aspect | Provider/Model | Harness |
| :--- | :--- | :--- |
| **Interface** | Stateless, request-response | Stateful, session-oriented |
| **Backend** | Language Model (e.g., OpenAI GPT-4) | Agent Runtime in sandbox (e.g., Claude Code) |
| **Communication** | One-off API calls | Persistent session, streaming event protocol |
| **Tool Calling** | Separate tool calls | Tool calls integrated into turn streaming |
| **Session State** | No internal state | Runtime and workspace state managed inside sandbox |
| **Use with AI SDK** | `generateText`, `streamText` | `HarnessAgent` sessions with explicit lifecycle |

Sources:
- [packages/harness/src/agent/harness-agent.ts:1-182]()
- [content/docs/03-ai-sdk-harnesses/02-harness-agent.mdx:1-100]()

## Stream Integration and `runPrompt`

`runPrompt` is the core internal driver coordinating a single prompt turn end-to-end [packages/harness/src/agent/internal/run-prompt.ts:113-166](). It invokes `session.doPromptTurn`, translates events via `translateStreamPart`, executes host-side tools, and pipes data into a `HarnessStreamTextResult` instance [packages/harness/src/agent/internal/harness-stream-text-result.ts:91-165]().

Sources:
- [packages/harness/src/agent/internal/run-prompt.ts:1-166]()
- [packages/harness/src/agent/internal/harness-stream-text-result.ts:91-165]()

Title: Natural Language Space to Code Entity Space - Turn Initialization
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Prompt["User Prompt: 'Create a TODO file'"]
        NL_Turn["Session Turn Execution"]
    end

    subgraph "CodeEntitySpace"
        HP["HarnessV1Prompt (src/v1/harness-v1.ts)"]
        DP["doPromptTurn (src/v1/harness-v1-session.ts)"]
        RP["runPrompt (src/agent/internal/run-prompt.ts)"]
        SR["HarnessStreamTextResult (src/agent/internal/harness-stream-text-result.ts)"]

        NL_Prompt --> HP
        HP --> DP
        DP --> RP
        RP --> SR
    end
```
Sources:
- [packages/harness/src/agent/internal/run-prompt.ts:113-166]()
- [packages/harness/src/agent/internal/harness-stream-text-result.ts:91-165]()
- [packages/harness/src/v1/index.ts:1-20]()

Title: Natural Language Space to Code Entity Space - Event Translation
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Delta["Stream Text Delta / Tool Call"]
        NL_Result["Host Tool Execution Result"]
    end

    subgraph "CodeEntitySpace"
        TSP["translateStreamPart (src/agent/internal/translate-stream-part.ts)"]
        EX["executeTool (src/provider-utils)"]
        HSTR["HarnessStreamTextResult (src/agent/internal/harness-stream-text-result.ts)"]

        NL_Delta --> TSP
        TSP --> HSTR
        NL_Result --> EX
        EX --> HSTR
    end
```
Sources:
- [packages/harness/src/agent/internal/run-prompt.ts:1-166]()
- [packages/harness/src/agent/internal/translate-stream-part.ts:1-50]()
- [packages/harness/src/agent/internal/harness-stream-text-result.ts:91-165]()

---

# Page: Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)

# Harness Adapters (Claude Code, Codex, Pi, DeepAgents, OpenCode, Grok Build, ACP, Cline, Cursor, fx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/nice-news-sneeze.md](.changeset/nice-news-sneeze.md)
- [.github/konsistent.json](.github/konsistent.json)
- [content/docs/03-ai-sdk-harnesses/05-harness-adapters.mdx](content/docs/03-ai-sdk-harnesses/05-harness-adapters.mdx)
- [content/providers/02-ai-sdk-harnesses/01-claude-code.mdx](content/providers/02-ai-sdk-harnesses/01-claude-code.mdx)
- [content/providers/02-ai-sdk-harnesses/02-codex.mdx](content/providers/02-ai-sdk-harnesses/02-codex.mdx)
- [content/providers/02-ai-sdk-harnesses/03-pi.mdx](content/providers/02-ai-sdk-harnesses/03-pi.mdx)
- [content/providers/02-ai-sdk-harnesses/04-opencode.mdx](content/providers/02-ai-sdk-harnesses/04-opencode.mdx)
- [content/providers/02-ai-sdk-harnesses/06-acp.mdx](content/providers/02-ai-sdk-harnesses/06-acp.mdx)
- [examples/ai-functions/src/harness-agent/pi/mcp-dispose-reconnect.ts](examples/ai-functions/src/harness-agent/pi/mcp-dispose-reconnect.ts)
- [examples/ai-functions/src/harness-agent/pi/with-mcp.ts](examples/ai-functions/src/harness-agent/pi/with-mcp.ts)
- [examples/ai-functions/src/lib/codex-acp-harness.ts](examples/ai-functions/src/lib/codex-acp-harness.ts)
- [examples/harness-e2e-next/agent/harness/acp-codex/harness.ts](examples/harness-e2e-next/agent/harness/acp-codex/harness.ts)
- [examples/harness-e2e-next/agent/harness/acp-grok-build/harness.ts](examples/harness-e2e-next/agent/harness/acp-grok-build/harness.ts)
- [packages/harness-acp/CHANGELOG.md](packages/harness-acp/CHANGELOG.md)
- [packages/harness-acp/README.md](packages/harness-acp/README.md)
- [packages/harness-acp/package.json](packages/harness-acp/package.json)
- [packages/harness-acp/src/acp-harness.test-d.ts](packages/harness-acp/src/acp-harness.test-d.ts)
- [packages/harness-acp/src/acp-harness.test.ts](packages/harness-acp/src/acp-harness.test.ts)
- [packages/harness-acp/src/acp-harness.ts](packages/harness-acp/src/acp-harness.ts)
- [packages/harness-acp/src/index.ts](packages/harness-acp/src/index.ts)
- [packages/harness-acp/src/v1/acp-v1-harness.ts](packages/harness-acp/src/v1/acp-v1-harness.ts)
- [packages/harness-acp/src/v1/acp-v1-settings.ts](packages/harness-acp/src/v1/acp-v1-settings.ts)
- [packages/harness-acp/src/v1/index.ts](packages/harness-acp/src/v1/index.ts)
- [packages/harness-claude-code/src/bridge/claude-code-system-prompt.test.ts](packages/harness-claude-code/src/bridge/claude-code-system-prompt.test.ts)
- [packages/harness-claude-code/src/bridge/claude-code-system-prompt.ts](packages/harness-claude-code/src/bridge/claude-code-system-prompt.ts)
- [packages/harness-claude-code/src/bridge/create-emit-stream-event.test.ts](packages/harness-claude-code/src/bridge/create-emit-stream-event.test.ts)
- [packages/harness-claude-code/src/bridge/create-emit-stream-event.ts](packages/harness-claude-code/src/bridge/create-emit-stream-event.ts)
- [packages/harness-claude-code/src/bridge/index.test.ts](packages/harness-claude-code/src/bridge/index.test.ts)
- [packages/harness-claude-code/src/bridge/index.ts](packages/harness-claude-code/src/bridge/index.ts)
- [packages/harness-claude-code/src/bridge/permission-paths.test.ts](packages/harness-claude-code/src/bridge/permission-paths.test.ts)
- [packages/harness-claude-code/src/bridge/permission-paths.ts](packages/harness-claude-code/src/bridge/permission-paths.ts)
- [packages/harness-claude-code/src/claude-code-bridge-protocol.test.ts](packages/harness-claude-code/src/claude-code-bridge-protocol.test.ts)
- [packages/harness-claude-code/src/claude-code-bridge-protocol.ts](packages/harness-claude-code/src/claude-code-bridge-protocol.ts)
- [packages/harness-claude-code/src/claude-code-harness.test-d.ts](packages/harness-claude-code/src/claude-code-harness.test-d.ts)
- [packages/harness-claude-code/src/claude-code-harness.test.ts](packages/harness-claude-code/src/claude-code-harness.test.ts)
- [packages/harness-claude-code/src/claude-code-harness.ts](packages/harness-claude-code/src/claude-code-harness.ts)
- [packages/harness-codex/src/bridge/codex-app-server-driver.test.ts](packages/harness-codex/src/bridge/codex-app-server-driver.test.ts)
- [packages/harness-codex/src/bridge/codex-app-server-driver.ts](packages/harness-codex/src/bridge/codex-app-server-driver.ts)
- [packages/harness-codex/src/bridge/index.test.ts](packages/harness-codex/src/bridge/index.test.ts)
- [packages/harness-codex/src/bridge/index.ts](packages/harness-codex/src/bridge/index.ts)
- [packages/harness-codex/src/codex-bridge-protocol.test.ts](packages/harness-codex/src/codex-bridge-protocol.test.ts)
- [packages/harness-codex/src/codex-bridge-protocol.ts](packages/harness-codex/src/codex-bridge-protocol.ts)
- [packages/harness-codex/src/codex-harness.test.ts](packages/harness-codex/src/codex-harness.test.ts)
- [packages/harness-codex/src/codex-harness.ts](packages/harness-codex/src/codex-harness.ts)
- [packages/harness-codex/src/codex-instructions.test.ts](packages/harness-codex/src/codex-instructions.test.ts)
- [packages/harness-cursor/CHANGELOG.md](packages/harness-cursor/CHANGELOG.md)
- [packages/harness-cursor/package.json](packages/harness-cursor/package.json)
- [packages/harness-cursor/src/cursor-harness.test-d.ts](packages/harness-cursor/src/cursor-harness.test-d.ts)
- [packages/harness-cursor/src/cursor-harness.test.ts](packages/harness-cursor/src/cursor-harness.test.ts)
- [packages/harness-cursor/src/cursor-harness.ts](packages/harness-cursor/src/cursor-harness.ts)
- [packages/harness-deepagents/CHANGELOG.md](packages/harness-deepagents/CHANGELOG.md)
- [packages/harness-deepagents/package.json](packages/harness-deepagents/package.json)
- [packages/harness-deepagents/src/deepagents-harness.test.ts](packages/harness-deepagents/src/deepagents-harness.test.ts)
- [packages/harness-deepagents/src/deepagents-harness.ts](packages/harness-deepagents/src/deepagents-harness.ts)
- [packages/harness-fx/CHANGELOG.md](packages/harness-fx/CHANGELOG.md)
- [packages/harness-fx/package.json](packages/harness-fx/package.json)
- [packages/harness-github-copilot/CHANGELOG.md](packages/harness-github-copilot/CHANGELOG.md)
- [packages/harness-github-copilot/package.json](packages/harness-github-copilot/package.json)
- [packages/harness-grok-build/CHANGELOG.md](packages/harness-grok-build/CHANGELOG.md)
- [packages/harness-grok-build/package.json](packages/harness-grok-build/package.json)
- [packages/harness-grok-build/src/grok-build-harness.test.ts](packages/harness-grok-build/src/grok-build-harness.test.ts)
- [packages/harness-grok-build/src/grok-build-harness.ts](packages/harness-grok-build/src/grok-build-harness.ts)
- [packages/harness-opencode/CHANGELOG.md](packages/harness-opencode/CHANGELOG.md)
- [packages/harness-opencode/README.md](packages/harness-opencode/README.md)
- [packages/harness-opencode/package.json](packages/harness-opencode/package.json)
- [packages/harness-opencode/src/bridge/create-emit-stream-event.test.ts](packages/harness-opencode/src/bridge/create-emit-stream-event.test.ts)
- [packages/harness-opencode/src/bridge/create-emit-stream-event.ts](packages/harness-opencode/src/bridge/create-emit-stream-event.ts)
- [packages/harness-opencode/src/bridge/index.test.ts](packages/harness-opencode/src/bridge/index.test.ts)
- [packages/harness-opencode/src/bridge/index.ts](packages/harness-opencode/src/bridge/index.ts)
- [packages/harness-opencode/src/bridge/opencode-events.test.ts](packages/harness-opencode/src/bridge/opencode-events.test.ts)
- [packages/harness-opencode/src/bridge/opencode-events.ts](packages/harness-opencode/src/bridge/opencode-events.ts)
- [packages/harness-opencode/src/bridge/opencode-finish-step.ts](packages/harness-opencode/src/bridge/opencode-finish-step.ts)
- [packages/harness-opencode/src/bridge/opencode-project-isolation.test.ts](packages/harness-opencode/src/bridge/opencode-project-isolation.test.ts)
- [packages/harness-opencode/src/bridge/opencode-project-isolation.ts](packages/harness-opencode/src/bridge/opencode-project-isolation.ts)
- [packages/harness-opencode/src/bridge/opencode-prompt.test.ts](packages/harness-opencode/src/bridge/opencode-prompt.test.ts)
- [packages/harness-opencode/src/bridge/opencode-prompt.ts](packages/harness-opencode/src/bridge/opencode-prompt.ts)
- [packages/harness-opencode/src/bridge/opencode-types.ts](packages/harness-opencode/src/bridge/opencode-types.ts)
- [packages/harness-opencode/src/bridge/opencode-usage.test.ts](packages/harness-opencode/src/bridge/opencode-usage.test.ts)
- [packages/harness-opencode/src/bridge/opencode-usage.ts](packages/harness-opencode/src/bridge/opencode-usage.ts)
- [packages/harness-opencode/src/opencode-bridge-protocol.test.ts](packages/harness-opencode/src/opencode-bridge-protocol.test.ts)
- [packages/harness-opencode/src/opencode-bridge-protocol.ts](packages/harness-opencode/src/opencode-bridge-protocol.ts)
- [packages/harness-opencode/src/opencode-harness.test.ts](packages/harness-opencode/src/opencode-harness.test.ts)
- [packages/harness-opencode/src/opencode-harness.ts](packages/harness-opencode/src/opencode-harness.ts)
- [packages/harness-pi/README.md](packages/harness-pi/README.md)
- [packages/harness-pi/src/index.ts](packages/harness-pi/src/index.ts)
- [packages/harness-pi/src/pi-events.ts](packages/harness-pi/src/pi-events.ts)
- [packages/harness-pi/src/pi-file-tool-path-policy.integration.test.ts](packages/harness-pi/src/pi-file-tool-path-policy.integration.test.ts)
- [packages/harness-pi/src/pi-harness.test-d.ts](packages/harness-pi/src/pi-harness.test-d.ts)
- [packages/harness-pi/src/pi-harness.test.ts](packages/harness-pi/src/pi-harness.test.ts)
- [packages/harness-pi/src/pi-harness.ts](packages/harness-pi/src/pi-harness.ts)
- [packages/harness-pi/src/pi-paths.test.ts](packages/harness-pi/src/pi-paths.test.ts)
- [packages/harness-pi/src/pi-paths.ts](packages/harness-pi/src/pi-paths.ts)
- [packages/harness-pi/src/pi-remote-ops.test.ts](packages/harness-pi/src/pi-remote-ops.test.ts)
- [packages/harness-pi/src/pi-remote-ops.ts](packages/harness-pi/src/pi-remote-ops.ts)
- [packages/harness-pi/src/pi-session.test.ts](packages/harness-pi/src/pi-session.test.ts)
- [packages/harness-pi/src/pi-session.ts](packages/harness-pi/src/pi-session.ts)
- [packages/harness-pi/src/pi-translate.test.ts](packages/harness-pi/src/pi-translate.test.ts)
- [packages/harness-pi/src/pi-translate.ts](packages/harness-pi/src/pi-translate.ts)

</details>



## Purpose and Scope

This page provides full technical documentation for the harness adapter packages within the AI SDK monorepo: `@ai-sdk/harness-claude-code`, `@ai-sdk/harness-codex`, `@ai-sdk/harness-pi`, `@ai-sdk/harness-deepagents`, `@ai-sdk/harness-opencode`, `@ai-sdk/harness-grok-build`, `@ai-sdk/harness-acp`, `@ai-sdk/harness-cline`, `@ai-sdk/harness-cursor`, and `@ai-sdk/harness-fx`. These adapters conform to the `HarnessV1` specification exported by `@ai-sdk/harness`, translating unified agent calls into the native protocols, CLIs, and SDKs of external agent runtimes.

Sources:
- [packages/harness-claude-code/package.json:2-3]()
- [packages/harness-codex/package.json:2-3]()
- [packages/harness-pi/package.json:2-3]()
- [packages/harness-deepagents/package.json:2-3]()
- [packages/harness-opencode/package.json:2-3]()

---

## Architecture and Runtime Placement (Bridge-Backed vs. Host-Driven vs. ACP)

Harness adapters execute under three distinct runtime placement strategies depending on process isolation requirements and protocol design:

1.  **Bridge-Backed**: Adapters such as `createClaudeCode` (`@ai-sdk/harness-claude-code`), `createCodex` (`@ai-sdk/harness-codex`), and OpenCode (`@ai-sdk/harness-opencode`) spin up an isolated sandbox environment, bootstrap a bridge script (`runBridge`), and communicate over WebSockets (`ws`) using `SandboxChannel`.
2.  **Host-Driven**: Adapters such as `@ai-sdk/harness-pi` and `@ai-sdk/harness-cline` execute the underlying agent SDK directly within the host Node.js process without an intermediate sandbox bridge.
3.  **ACP Runtime**: The Agent Communication Protocol adapter (`createACPV1` in `@ai-sdk/harness-acp`) implements a standardized JSON-RPC or message-based bridge (`createACPBootstrap`, `createACPV1Implementation`) for interoperable multi-agent systems.

```mermaid
graph TD
    subgraph "Natural_Language_Space_Host_Application"
        HarnessAgent["HarnessAgent"]
        ClaudeAdapter["createClaudeCode()"]
        CodexAdapter["createCodex()"]
        ACPAdapter["createACPV1()"]
        PiAdapter["createPi()"]
        OpenCodeAdapter["createOpenCode()"]
        DeepAgentsAdapter["createDeepAgents()"]
    end

    subgraph "Code_Entity_Space_Sandbox_Runtime_Placements"
        SandboxChannel["SandboxChannel"]
        BridgeProcess["runBridge()"]
        ToolRelay["startAuthorizedToolRelay()"]
        HostProcess["Host_Node_Process"]
        ClaudeAgentSdk["@anthropic-ai/claude-agent-sdk"]
        OpenCodeSdk["@opencode-ai/sdk/v2"]
        PiCodingAgentSdk["@earendil-works/pi-coding-agent"]
        DeepAgentsSdk["deepagents"]
    end

    HarnessAgent --> ClaudeAdapter
    HarnessAgent --> CodexAdapter
    HarnessAgent --> ACPAdapter
    HarnessAgent --> PiAdapter
    HarnessAgent --> OpenCodeAdapter
    HarnessAgent --> DeepAgentsAdapter

    ClaudeAdapter -- "WebSocket ws" --> SandboxChannel
    CodexAdapter -- "WebSocket ws" --> SandboxChannel
    OpenCodeAdapter -- "WebSocket ws" --> SandboxChannel
    DeepAgentsAdapter -- "WebSocket ws" --> SandboxChannel

    SandboxChannel --> BridgeProcess
    BridgeProcess --> ToolRelay
    BridgeProcess --> ClaudeAgentSdk
    BridgeProcess --> OpenCodeSdk
    BridgeProcess --> DeepAgentsSdk

    PiAdapter --> HostProcess
    HostProcess --> PiCodingAgentSdk

    ACPAdapter -- "Bridge Protocol" --> BridgeProcess
```
**Diagram: Runtime Placement Architecture Bridging Natural Language to Code Entities**

Sources:
- [packages/harness-claude-code/src/claude-code-harness.ts:48-52]()
- [packages/harness-codex/src/codex-harness.ts:42-46]()
- [packages/harness-acp/src/v1/acp-v1-harness.ts:127-145]()
- [packages/harness-opencode/src/bridge/index.ts:139-145]()
- [packages/harness-pi/src/pi-session.ts:96-102]()

---

## Configuration Options and Bridge Protocols

Each harness adapter exposes a typed settings structure that configures model selection, authentication modes, credential forwarding, and built-in tools. For example, `ClaudeCodeHarnessSettings` and `CodexHarnessSettings` define properties like `auth`, `credentialForwarding`, `mcpServers`, `model`, and `env`.

```mermaid
graph TD
    subgraph "Code_Entity_Space_Bridge_Protocol_Flow"
        StartMsg["StartMessage"]
        BridgeTurn["BridgeTurn.emit()"]
        OutboundMsg["OutboundMessage"]
        InboundMsg["InboundMessage"]
        SandboxChannel["SandboxChannel"]
        RunBridge["runBridge()"]
    end

    StartMsg -- "Initialize Turn" --> RunBridge
    RunBridge -- "Turn Handler" --> BridgeTurn
    BridgeTurn -- "Send Event" --> OutboundMsg
    OutboundMsg -- "WS Transport" --> SandboxChannel
    SandboxChannel -- "Receive" --> InboundMsg
```
**Diagram: Bridge Protocol Data Flow via SandboxChannel**

Sources:
- [packages/harness-claude-code/src/claude-code-harness.ts:89-188]()
- [packages/harness-codex/src/codex-harness.ts:97-151]()
- [packages/harness-opencode/src/bridge/index.ts:192-198]()

---

## Detailed Adapter Implementation Highlights

### Claude Code (`@ai-sdk/harness-claude-code`)
The Claude Code harness (`createClaudeCode`) integrates with Anthropic's `claude` CLI via `@ai-sdk/harness-claude-code`. It maps native tools like `Read`, `Write`, and `Bash` through built-in definitions using `commonTool`. The bridge (`packages/harness-claude-code/src/bridge/index.ts`) handles communication with the `claude-agent-sdk` and translates events. It uses mapping tables to map native tool names to common harness names [packages/harness-claude-code/src/bridge/index.ts:84-93](). Stream events are processed by the stream helper [packages/harness-claude-code/src/bridge/create-emit-stream-event.ts:1-56]() to emit lifecycle and tool events.

Sources:
- [packages/harness-claude-code/src/claude-code-harness.ts:175-188]()
- [packages/harness-claude-code/src/bridge/index.ts:84-93]()
- [packages/harness-claude-code/src/bridge/create-emit-stream-event.ts:1-56]()

### Codex (`@ai-sdk/harness-codex`)
The Codex harness (`createCodex`) integrates with OpenAI's Codex SDK. It defaults to `DEFAULT_CODEX_MODEL` (`gpt-5.5`) to ensure compatibility with Responses Lite tool execution models and supports a tool relay mechanism for routing MCP and host-defined tools. The bridge (`packages/harness-codex/src/bridge/index.ts`) manages interaction with the Codex SDK, including session creation and message processing.

Sources:
- [packages/harness-codex/src/codex-harness.ts:90-95]()
- [packages/harness-codex/src/codex-harness.ts:162-194]()

### Pi (`@ai-sdk/harness-pi`)
The Pi harness (`createPi`) runs the `@earendil-works/pi-coding-agent` directly in the host Node.js process. It uses the sandbox primarily as a remote filesystem and shell. `createPiSession` is the core function for creating and managing Pi sessions [packages/harness-pi/src/pi-session.ts:1-40](). It handles skill creation (`createHarnessPiSkills` [packages/harness-pi/src/pi-session.ts:131-148]()), tool filtering (`resolveActivePiBuiltinNames` [packages/harness-pi/src/pi-session.ts:188-204]()), and environment resolution (`resolvePiEnv` [packages/harness-pi/src/pi-auth.ts:1-61]()).

Sources:
- [packages/harness-pi/src/pi-session.ts:1-40]()
- [packages/harness-pi/src/pi-session.ts:131-148]()
- [packages/harness-pi/src/pi-session.ts:188-204]()
- [packages/harness-pi/src/pi-auth.ts:1-61]()

### DeepAgents (`@ai-sdk/harness-deepagents`)
The DeepAgents harness (`createDeepAgents`) integrates with the `deepagents` SDK. It is bridge-backed, running the DeepAgents runtime within a sandbox environment and coordinating event streams across the WebSocket channel.

Sources:
- [packages/harness-deepagents/package.json:1-85]()

### OpenCode (`@ai-sdk/harness-opencode`)
The OpenCode harness (`createOpenCode`) integrates with `@opencode-ai/sdk/v2`. It is bridge-backed, with the bridge (`packages/harness-opencode/src/bridge/index.ts`) managing the OpenCode server and client. It handles session management (`ensureSession`), model switching (`switchSessionModel`), and compaction (`runCompaction`). The `runTurn` function orchestrates the turn lifecycle [packages/harness-opencode/src/bridge/index.ts:200-223]().

Sources:
- [packages/harness-opencode/src/bridge/index.ts:1-85]()
- [packages/harness-opencode/src/bridge/index.ts:200-223]()

### ACP (`@ai-sdk/harness-acp`)
The Agent Communication Protocol harness (`createACPV1`) validates implementation constraints (`validateACPV1Implementation`), sets up bootstrap commands, and coordinates permission modes across distributed agent runtimes.

Sources:
- [packages/harness-acp/src/v1/acp-v1-harness.ts:1-185]()

---

## Authentication Patterns and Credential Brokering

Adapters handle authentication by resolving environment variables or custom auth modes (e.g., `ClaudeCodeAuthenticationMode`, `CodexAuthenticationMode`, or `ACPAuthenticationProfileIdentity`). They employ secure credential forwarding (`applyCredentialForwarding`, `createSandboxCredentialEnvironment`) and ephemeral bridge tokens (`createBridgeToken`) to protect sensitive API keys within sandboxed execution environments.

Sources:
- [packages/harness-claude-code/src/claude-code-harness.ts:25-52]()
- [packages/harness-codex/src/codex-harness.ts:25-48]()

---

## Lifecycle, Resume, and Compaction Behavior

Harness adapters manage session persistence and state restoration across turns using adapter-specific state schemas:

| Adapter | Resume State Key | Storage / Mechanism |
| :--- | :--- | :--- |
| **Claude Code** | `claudeSessionId` | Bridge Meta File / Workspace |
| **Codex** | `threadId` | `codexResumeStateSchema` |
| **OpenCode** | `openCodeSessionId` | Bridge Stop Event / State Dir |
| **Pi** | `sessionId` | In-Memory `parkedPiSessions` [packages/harness-pi/src/pi-session.ts:121-128]() |
| **DeepAgents** | `deepAgentsSessionId` | Bridge Stop Event / State Dir |

OpenCode specifically handles compaction operations, emitting `compaction` events to the host [packages/harness-opencode/src/bridge/index.ts:213-214]().

Sources:
- [packages/harness-claude-code/src/bridge/index.ts:153-162]()
- [packages/harness-opencode/src/bridge/index.ts:192-198]()
- [packages/harness-pi/src/pi-session.ts:121-128]()

---

# Page: Sandbox Providers and Terminal UI

# Sandbox Providers and Terminal UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/07-reference/01-ai-sdk-core/20-tool.mdx](content/docs/07-reference/01-ai-sdk-core/20-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx](content/docs/07-reference/01-ai-sdk-core/22-dynamic-tool.mdx)
- [content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx](content/docs/07-reference/01-ai-sdk-core/34-sandbox.mdx)
- [examples/ai-e2e-next/tool/sandbox-shell-tool.ts](examples/ai-e2e-next/tool/sandbox-shell-tool.ts)
- [examples/ai-functions/src/sandbox/local-sandbox.ts](examples/ai-functions/src/sandbox/local-sandbox.ts)
- [examples/ai-functions/src/tools/sandbox-shell-tool.ts](examples/ai-functions/src/tools/sandbox-shell-tool.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/prompt/create-tool-model-output.test.ts](packages/ai/src/prompt/create-tool-model-output.test.ts)
- [packages/ai/src/prompt/create-tool-model-output.ts](packages/ai/src/prompt/create-tool-model-output.ts)
- [packages/ai/src/prompt/prepare-tools.test.ts](packages/ai/src/prompt/prepare-tools.test.ts)
- [packages/ai/src/prompt/prepare-tools.ts](packages/ai/src/prompt/prepare-tools.ts)
- [packages/ai/src/test/mock-sandbox.ts](packages/ai/src/test/mock-sandbox.ts)
- [packages/anthropic/src/tool/bash_20241022.test.ts](packages/anthropic/src/tool/bash_20241022.test.ts)
- [packages/anthropic/src/tool/bash_20250124.test.ts](packages/anthropic/src/tool/bash_20250124.test.ts)
- [packages/harness-claude-code/CHANGELOG.md](packages/harness-claude-code/CHANGELOG.md)
- [packages/harness-claude-code/package.json](packages/harness-claude-code/package.json)
- [packages/harness-codex/CHANGELOG.md](packages/harness-codex/CHANGELOG.md)
- [packages/harness-codex/package.json](packages/harness-codex/package.json)
- [packages/harness-pi/CHANGELOG.md](packages/harness-pi/CHANGELOG.md)
- [packages/harness-pi/package.json](packages/harness-pi/package.json)
- [packages/harness/CHANGELOG.md](packages/harness/CHANGELOG.md)
- [packages/harness/package.json](packages/harness/package.json)
- [packages/harness/src/utils/bridge-ready.test.ts](packages/harness/src/utils/bridge-ready.test.ts)
- [packages/provider-utils/src/types/index.ts](packages/provider-utils/src/types/index.ts)
- [packages/provider-utils/src/types/sandbox.test-d.ts](packages/provider-utils/src/types/sandbox.test-d.ts)
- [packages/provider-utils/src/types/sandbox.ts](packages/provider-utils/src/types/sandbox.ts)
- [packages/provider-utils/src/types/tool-execute-function.test-d.ts](packages/provider-utils/src/types/tool-execute-function.test-d.ts)
- [packages/provider-utils/src/types/tool-execute-function.ts](packages/provider-utils/src/types/tool-execute-function.ts)
- [packages/provider-utils/src/types/tool.test-d.ts](packages/provider-utils/src/types/tool.test-d.ts)
- [packages/provider-utils/src/types/tool.ts](packages/provider-utils/src/types/tool.ts)
- [packages/sandbox-just-bash/CHANGELOG.md](packages/sandbox-just-bash/CHANGELOG.md)
- [packages/sandbox-just-bash/package.json](packages/sandbox-just-bash/package.json)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.test.ts)
- [packages/sandbox-just-bash/src/just-bash-sandbox-session.ts](packages/sandbox-just-bash/src/just-bash-sandbox-session.ts)
- [packages/sandbox-vercel/CHANGELOG.md](packages/sandbox-vercel/CHANGELOG.md)
- [packages/sandbox-vercel/package.json](packages/sandbox-vercel/package.json)
- [packages/sandbox-vercel/src/vercel-sandbox-session.test.ts](packages/sandbox-vercel/src/vercel-sandbox-session.test.ts)
- [packages/sandbox-vercel/src/vercel-sandbox-session.ts](packages/sandbox-vercel/src/vercel-sandbox-session.ts)
- [packages/sandbox-vercel/src/vercel-sandbox.test-d.ts](packages/sandbox-vercel/src/vercel-sandbox.test-d.ts)
- [packages/tui/CHANGELOG.md](packages/tui/CHANGELOG.md)
- [packages/tui/package.json](packages/tui/package.json)

</details>



This page details the sandbox providers available within the AI SDK, specifically `@ai-sdk/sandbox-vercel` and `@ai-sdk/sandbox-just-bash`. It covers the `HarnessV1SandboxProvider` interface, workspace mirroring mechanisms, network sandbox session management, port exposure for bridge-backed runtimes, and the `@ai-sdk/tui` terminal user interface package.

## Sandbox Providers

Sandbox providers are responsible for executing agent code, terminal commands, and tool calls within isolated, secure execution environments. The AI SDK implements a unified abstraction via the `HarnessV1SandboxProvider` interface, which standardizes how sandbox sessions are created, managed, and torn down across different underlying compute backends.

### @ai-sdk/sandbox-vercel

The `@ai-sdk/sandbox-vercel` package provides a production-grade cloud sandbox environment leveraging Vercel's infrastructure. It integrates directly with `@vercel/sandbox` [packages/sandbox-vercel/package.json:40](), supplying scalable execution containers for agent runtimes. It supports `@vercel/sandbox` v3 while defaulting to the Node 24 runtime environment [packages/sandbox-vercel/CHANGELOG.md:1-70](), and handles credential brokering and error propagation securely.

Sources:
- [packages/sandbox-vercel/package.json:1-69]()
- [packages/sandbox-vercel/CHANGELOG.md:1-70]()

### @ai-sdk/sandbox-just-bash

The `@ai-sdk/sandbox-just-bash` package implements a lightweight local sandbox environment powered by `just-bash` [packages/sandbox-just-bash/package.json:40](). It is tailored for local development, testing, and offline execution contexts where cloud sandboxes are unnecessary. It ensures that command execution, file modifications, and per-command environment variables are appropriately isolated and handled by `run` and `spawn` operations [packages/sandbox-just-bash/CHANGELOG.md:1-70]().

Sources:
- [packages/sandbox-just-bash/package.json:1-69]()
- [packages/sandbox-just-bash/CHANGELOG.md:1-70]()

### HarnessV1SandboxProvider Interface

The `HarnessV1SandboxProvider` interface defines the core contract implemented by both `@ai-sdk/sandbox-vercel` and `@ai-sdk/sandbox-just-bash`. It abstracts session provisioning, workspace mounting, lifecycle state management (detaching versus destroying), and network configuration.

```mermaid
graph TD
    subgraph "Code Entity Space"
        HarnessAgent["HarnessAgent"]
        HarnessV1SandboxProvider["HarnessV1SandboxProvider"]
        VercelSandbox["@ai-sdk/sandbox-vercel"]
        BashSandbox["@ai-sdk/sandbox-just-bash"]
        HarnessV1NetworkSandboxSession["HarnessV1NetworkSandboxSession"]
    end

    subgraph "Natural Language Space"
        CreateSession["Provision isolated execution context"]
        Lifecycle["Manage session lifecycle and teardown"]
        PortMgmt["Expose ports and manage endpoints"]
    end

    HarnessAgent -- "invokes" --> HarnessV1SandboxProvider
    VercelSandbox -- "implements" --> HarnessV1SandboxProvider
    BashSandbox -- "implements" --> HarnessV1SandboxProvider
    HarnessV1SandboxProvider -- "returns" --> HarnessV1NetworkSandboxSession
    HarnessV1NetworkSandboxSession -- "handles" --> PortMgmt
```
**Diagram: HarnessV1SandboxProvider Architecture**

Sources:
- [packages/harness/CHANGELOG.md:1-50]()
- [packages/sandbox-vercel/package.json:1-69]()
- [packages/sandbox-just-bash/package.json:1-69]()

---

## Workspace Mirroring

When executing agentic workflows in remote or isolated sandboxes, the local project files, configurations, and environment assets must be synchronized into the sandbox filesystem. Workspace mirroring handles this synchronization. 

In packages like `@ai-sdk/harness-pi`, workspace mirroring mechanisms transfer project configurations and directory structures into the sandbox [packages/harness-pi/CHANGELOG.md:63-76](). Recent optimizations allow transferring workspace mirrors efficiently and support mirroring project settings even in sandboxes where file operations have strict symlink handling limitations [packages/harness-pi/CHANGELOG.md:6-7]().

Sources:
- [packages/harness-pi/CHANGELOG.md:6-7]()
- [packages/harness-pi/CHANGELOG.md:63-76]()

---

## Network Sandbox Sessions and Port Exposure

Bridge-backed runtimes (such as `@ai-sdk/harness-claude-code` and `@ai-sdk/harness-codex`) rely on secure WebSocket communication channels between the host environment and the sandbox [packages/harness-claude-code/package.json:38-43](), [packages/harness-codex/package.json:38-43](). 

The `HarnessV1NetworkSandboxSession` abstraction manages this by exposing ports and establishing secure conduits. 

| Feature / API | Description | Source |
| :--- | :--- | :--- |
| `getPortEndpoint()` | Comprehensive method to retrieve accessible endpoints for sandbox ports. | [packages/sandbox-just-bash/CHANGELOG.md:1-50]() |
| `credentialForwarding` | Provides granular control for bridge-backed adapters to securely forward host credentials. | [packages/harness-codex/CHANGELOG.md:1-50]() |
| `createBridgeToken()` | Helper to generate tokens for secure WebSocket handshakes in bridge-backed adapters. | [packages/harness-claude-code/CHANGELOG.md:1-50]() |
| WebSocket Relay | Underlying transport (`ws`) used by agents to stream bridge events out of the sandbox. | [packages/harness-codex/package.json:42]() |

Sources:
- [packages/harness-claude-code/package.json:38-43]()
- [packages/harness-codex/package.json:38-43]()
- [packages/harness-codex/CHANGELOG.md:1-50]()
- [packages/harness-claude-code/CHANGELOG.md:1-50]()
- [packages/sandbox-just-bash/CHANGELOG.md:1-50]()

---

## Terminal UI (@ai-sdk/tui)

The `@ai-sdk/tui` package provides a terminal user interface for monitoring and interacting with agent execution loops, tool calls, and user approval workflows.

### runAgentTUI and Execution Flow

The primary entry point, `runAgentTUI`, orchestrates terminal rendering, capturing event streams from `HarnessAgent` and mapping them to visual UI components [packages/harness/package.json:56-60](). It handles multi-step agent loops, displaying intermediate reasoning blocks and tool execution states.

```mermaid
graph TD
    subgraph "Code Entity Space"
        HarnessAgentStream["HarnessAgent Stream"]
        RunAgentTUI["runAgentTUI()"]
        ToolCard["Tool Cards Component"]
        ApprovalFlow["Approval Flow Handler"]
        MarkdownRenderer["Markdown Renderer"]
    end

    subgraph "Natural Language Space"
        StreamEvents["Stream agent events & thoughts"]
        InteractivePrompt["Prompt user for tool approval"]
        RenderOutput["Display formatted terminal output"]
    end

    HarnessAgentStream -- "emits events to" --> RunAgentTUI
    RunAgentTUI -- "renders text via" --> MarkdownRenderer
    RunAgentTUI -- "proposes tool via" --> ToolCard
    ToolCard -- "triggers" --> ApprovalFlow
    ApprovalFlow -- "Accept / Deny" --> RunAgentTUI
```
**Diagram: Terminal UI Execution and Approval Flow**

Sources:
- [packages/harness/package.json:56-60]()
- [packages/harness/CHANGELOG.md:1-50]()

### Tool Cards, Approval Flows, and Markdown Rendering

The TUI renders interactive "tool cards" when an agent requests tool execution. If a tool requires user consent, the TUI intercepts execution and prompts the user interactively. Recent updates ensure that independent host tool calls run concurrently and that every individual host approval request is surfaced even when a step emits multiple tool calls [packages/harness-pi/CHANGELOG.md:1-50](). Additionally, `@ai-sdk/tui` formats agent responses and reasoning traces using Markdown rendering for enhanced legibility within terminal environments.

Sources:
- [packages/harness-pi/CHANGELOG.md:1-50]()
- [packages/harness/CHANGELOG.md:1-50]()

---

# Page: Policy-Based Tool Approvals (@ai-sdk/policy-opa)

# Policy-Based Tool Approvals (@ai-sdk/policy-opa)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/00-guides/03-slackbot.mdx](content/cookbook/00-guides/03-slackbot.mdx)
- [content/cookbook/00-guides/06-agent-skills.mdx](content/cookbook/00-guides/06-agent-skills.mdx)
- [content/cookbook/00-guides/08-agent-context-compaction.mdx](content/cookbook/00-guides/08-agent-context-compaction.mdx)
- [content/cookbook/00-guides/index.mdx](content/cookbook/00-guides/index.mdx)
- [content/docs/03-agents/01-overview.mdx](content/docs/03-agents/01-overview.mdx)
- [content/docs/03-agents/02-building-agents.mdx](content/docs/03-agents/02-building-agents.mdx)
- [content/docs/03-agents/04-loop-control.mdx](content/docs/03-agents/04-loop-control.mdx)
- [content/docs/03-agents/06-tool-approvals.mdx](content/docs/03-agents/06-tool-approvals.mdx)
- [content/docs/03-agents/09-chat-platforms.mdx](content/docs/03-agents/09-chat-platforms.mdx)
- [content/docs/03-agents/10-eve.mdx](content/docs/03-agents/10-eve.mdx)
- [content/docs/03-agents/index.mdx](content/docs/03-agents/index.mdx)
- [content/docs/04-ai-sdk-ui/21-transport.mdx](content/docs/04-ai-sdk-ui/21-transport.mdx)
- [content/docs/06-advanced/10-vercel-deployment-guide.mdx](content/docs/06-advanced/10-vercel-deployment-guide.mdx)
- [packages/ai/src/generate-text/collect-tool-approvals.test.ts](packages/ai/src/generate-text/collect-tool-approvals.test.ts)
- [packages/ai/src/generate-text/collect-tool-approvals.ts](packages/ai/src/generate-text/collect-tool-approvals.ts)
- [packages/ai/src/generate-text/tool-approval-follow-up.test.ts](packages/ai/src/generate-text/tool-approval-follow-up.test.ts)
- [packages/ai/src/generate-text/validate-tool-approvals.node.test.ts](packages/ai/src/generate-text/validate-tool-approvals.node.test.ts)
- [packages/ai/src/generate-text/validate-tool-approvals.test.ts](packages/ai/src/generate-text/validate-tool-approvals.test.ts)
- [packages/ai/src/generate-text/validate-tool-approvals.ts](packages/ai/src/generate-text/validate-tool-approvals.ts)
- [packages/mcp/CHANGELOG.md](packages/mcp/CHANGELOG.md)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/workflow/src/workflow-agent-approval.test.ts](packages/workflow/src/workflow-agent-approval.test.ts)

</details>



This page documents the technical implementation, architecture, and usage of policy-as-code tool authorization using Open Policy Agent (OPA) via the `@ai-sdk/policy-opa` package within the AI SDK ecosystem.

## Overview of Policy-Based Tool Approvals

AI agents executing dynamic tools require strict authorization boundaries to prevent unauthorized actions, data exfiltration, or unintended system modifications. While the core AI SDK supports manual or procedural tool approval via `ToolLoopAgent` configuration [content/docs/03-agents/01-overview.mdx](), the `@ai-sdk/policy-opa` package introduces declarative policy-as-code authorization using Open Policy Agent (OPA).

OPA evaluates JSON-formatted requests representing tool calls against declarative policies written in Rego, returning structured authorization decisions. This isolates security logic from core application code, improving maintainability and auditability.

Key features of `@ai-sdk/policy-opa` include:

- **`opaPolicy` and `optionalOpaPolicy`**: Factory functions producing `toolApproval` handlers that integrate OPA decisions into the agent lifecycle.

- **`opaCapabilityMiddleware`**: Middleware that annotates language model calls with active tool capabilities, enabling OPA to evaluate contextual permissions.

- **Shadow Mode**: Via `optionalOpaPolicy`, allows policies to be evaluated for audit and testing without blocking execution.

- **`wrapMcpTools`**: Adapter that wraps Model Context Protocol (MCP)-discovered tools with OPA enforcement.

- **WASM and HTTP backends**: Supports both local WASM in-process evaluation and remote HTTP OPA server sidecars.

### High-Level Authorization Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User_Input_or_Intent"]
    end

    subgraph "Code Entity Space"
        Agent["ToolLoopAgent"]
        ToolCall["ToolCallPart"]
        PolicyEval["opaPolicy_or_optionalOpaPolicy"]
        OPAClient["OPA_Backend_WASM_HTTP"]

        UserIntent -.-> Agent
        Agent --> ToolCall
        ToolCall --> PolicyEval
        PolicyEval --> OPAClient
    end
```

**Explanation:** A `ToolLoopAgent` receives user input and generates tool call proposals. Before dispatch, each tool call is evaluated by the OPA client via the `opaPolicy` handler, which queries the compiled Rego policy to approve, deny, or require manual approval for the call [content/docs/03-agents/01-overview.mdx:33-35](), [content/docs/03-agents/06-policy-tool-approvals.mdx]().

Sources:  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  
- `content/docs/03-agents/01-overview.mdx`  

---

## Tool Approvals and `ToolLoopAgent`

The `ToolLoopAgent` executes tools in response to language model-generated tool call parts. The `toolApproval` configuration on `ToolLoopAgent` lets you intercept and control tool execution [packages/ai/src/generate-text/validate-tool-approvals.ts:167-188]().

- It accepts callbacks or maps that evaluate tool calls *before* execution.
- Possible outcomes:
  - **`approved`**: Execute the tool immediately.
  - **`denied`**: Abort execution and return a denial result to the model.
  - **`user-approval`**: Emit an approval request and pause execution awaiting explicit human decision.
  - **`not-applicable`**: No opinion — usually means allow.

### Tool Approval Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["Run_Production_Migration"]
    end

    subgraph "Code Entity Space"
        Agent["ToolLoopAgent"]
        ToolCall["ToolCallPart"]
        PolicyCheck["opaPolicy_Invocation"]
        OPACli["OPA_Client_WASM_or_HTTP"]

        Agent -- "processes" --> UserIntent
        Agent -- "proposes tool call" --> ToolCall
        ToolCall -- "checked by" --> PolicyCheck
        PolicyCheck -- "queries" --> OPACli
    end
```

Here, `ToolLoopAgent` receives user instructions and generates a `ToolCallPart`. Before executing the tool, it requests a decision from the `opaPolicy` function which consults the `OPA_Client` backend for approval, denial, or user confirmation [content/docs/03-agents/06-policy-tool-approvals.mdx]().

Sources:  
- `content/docs/03-agents/01-overview.mdx:33-35`  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  
- `packages/ai/src/generate-text/validate-tool-approvals.ts:167-188`  

---

## `opaPolicy` and `optionalOpaPolicy`

The core interface to policy-based approvals is via `opaPolicy` and `optionalOpaPolicy`, which conform to the AI SDK's `toolApproval` callback specification.

### `opaPolicy`

- **Purpose**: Strictly enforces policy decisions.
- Evaluates OPA policies on every tool call using a configured OPA client.
- Returns statuses mapped from Rego decision results (`allow` → `approved`, `deny` → `denied`, `requires-approval` → `user-approval`, others → `not-applicable`).
- Automatically denies on OPA errors or policy misconfigurations ("fail-closed" approach).

### `optionalOpaPolicy` (Shadow Mode)

- Acts like `opaPolicy` but does **not** block tool execution regardless of policy decision.
- Instead, calls a logging callback (`onDecision`) for audit or telemetry.
- Useful for safely rolling out policies in production without disrupting behavior.

### Parameters

| Parameter    | Description                                                                              |
|--------------|------------------------------------------------------------------------------------------|
| `client`     | OPA client instance for policy evaluation (WASM or HTTP).                               |
| `path`       | Rego policy decision path, e.g., `'agent/call/decision'`. Defaults if omitted.          |
| `toInput`    | Function mapping tool call and context to JSON input payload for OPA.                    |
| `onDecision` | Callback invoked with normalized policy decisions in shadow mode (only for `optionalOpaPolicy`). |

Sources:  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  

---

## OPA Backends: WASM and HTTP

`@ai-sdk/policy-opa` supports two backends for policy evaluation:

### WASM Backend

- Uses `@open-policy-agent/opa-wasm` to run compiled Rego policies as WebAssembly modules locally.
- Policies can be compiled to WASM bundles ahead of time using `opa build`.
- Low latency and no external service required.
- Example integration via `wasmPolicyClient()` factory.

### HTTP Backend

- Uses `@open-policy-agent/opa` to query a running Open Policy Agent server over HTTP.
- Suitable for centralized authorization architectures or shared cluster policies.
- Example integration via `httpPolicyClient()` factory.

```mermaid
graph LR
    WASMClient["WASM_OPA_Client"]
    HTTPClient["HTTP_OPA_Client"]
    PolicyAgent["ToolLoopAgent"]
    OPAHttpServer["OPA_Server_HTTP"]
    LocalRegoWasmModule["Compiled_WASM_Policy"]

    PolicyAgent -->|Queries| WASMClient
    PolicyAgent -->|Queries| HTTPClient
    HTTPClient -.->|External Service| OPAHttpServer
    WASMClient -.->|Local Eval| LocalRegoWasmModule
```

Sources:  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  

---

## `opaCapabilityMiddleware`

The `opaCapabilityMiddleware` injects runtime information about active tools (their names and schemas) to the language model interaction pipeline.

- It wraps `LanguageModelV4` calls like `doGenerate`.
- Annotates input prompts or metadata with structured descriptions of allowed tools.
- Allows OPA policies to make more informed decisions considering the total capability surface exposed to the model at each inference step.
- Promotes fine-grained authorization by linking actual usage possibilities back to policy rules.

### Middleware Sequence Diagram

```mermaid
sequenceDiagram
    participant Agent as ToolLoopAgent
    participant Middleware as opaCapabilityMiddleware
    participant Model as LanguageModelV4
    participant OPA as OPA_Client

    Agent->>Middleware: doGenerate(params)
    Middleware->>Middleware: Extract tools from params
    Middleware->>Model: doGenerate(params + capabilities)
    Model-->>Agent: Returns ToolCall results
    Agent->>OPA: Evaluate tool call permission with opaPolicy
    OPA-->>Agent: approvalDecision
```

Sources:  
- `content/docs/03-agents/01-overview.mdx:24-29`  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  

---

## `wrapMcpTools`: Integrating Dynamic Tool Surfaces with OPA

Model Context Protocol (MCP) servers provide dynamic tool registries exposing workflows and tools during runtime.

- `wrapMcpTools` decorates MCP-discovered `ToolSet` with OPA policy enforcement.
- Ensures dynamic tools benefit from the same policy gating as statically registered tools.
- Works by wrapping each tool's `execute` function with a policy check via `opaPolicy`.

### Diagram: MCP Tools Wrapping Pipeline

```mermaid
graph LR
    MCPServer["MCP_Server"]
    MCPClient["MCPClient"]
    DiscoveredTools["Dynamic_ToolSet"]
    WrappedTools["wrapMcpTools"]
    OPA["opaPolicy_Engine"]
    Agent["ToolLoopAgent"]

    MCPServer --> MCPClient
    MCPClient --> DiscoveredTools
    DiscoveredTools --> WrappedTools
    Agent --> WrappedTools
    WrappedTools --> OPA
```

Sources:  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  
- `packages/mcp/package.json:1-84`  

---

## Rego Policy Authoring Patterns

Rego policy code defines authorization logic evaluating tool name, arguments, agent runtime context, and conversation history.

- The input shape provides structured fields:

```json
{
  "tool": { "name": "git" },
  "args": { "args": ["push", "origin", "main"] },
  "messages": [],
  "runtimeContext": {}
}
```

- Policies must set a `decision` with one of:

  - `"allow"`: tool execution permitted.
  - `"deny"`: immediate denial with a reason.
  - `"requires-approval"`: emits a manual approval request.

- Unmatched conditions default to `"not-applicable"` (SDK treats as allow unless overridden).

### Sample Rego Snippet

```rego
package agent.call

default decision := { "decision": "not-applicable" }

decision := { "decision": "deny", "reason": "pushes require human review" } {
  input.tool.name == "git"
  input.args.args[0] == "push"
}

decision := { "decision": "allow" } {
  input.tool.name == "git"
  input.args.args[0] in {"status", "log", "diff", "show"}
}

decision := { "decision": "requires-approval", "reason": "kubectl by oncall" } {
  input.tool.name == "kubectl"
  input.runtimeContext.role == "sre-oncall"
}
```

### Policy Evaluation Flow

```mermaid
graph TD
    subgraph AI_SDK_Agent
        AgentCore["ToolLoopAgent"] --> ToolCallProposal["ToolCallPart Proposed"]
        ToolCallProposal --> ApprovalHandler["toolApproval_using_opaPolicy"]
    end

    subgraph OPA_Policy_Framework
        ApprovalHandler --> InputAssembler["Construct_JSON_Input"]
        InputAssembler --> OPAClient["OPA_Client_WASM_HTTP"]
        OPAClient --> RegoEngine["Rego_Policy_Evaluator"]
        RegoEngine --> OutputParser["Parse_Decision_Object"]
    end

    OutputParser --> ApprovalDecision["Decision_allow_deny_requires_approval"]
    ApprovalDecision -- allow --> ToolExecution["Execute_Tool"]
    ApprovalDecision -- deny --> ToolDenied["Return_Denied_Result"]
    ApprovalDecision -- requires-approval --> HumanLoop["Emit_Approval_Request"]
```

Sources:  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  
- `content/docs/03-agents/01-overview.mdx:33-35`  

---

## Summary

The `@ai-sdk/policy-opa` package provides a robust, declarative, policy-as-code layer for tool call authorization in AI SDK agents. By leveraging Open Policy Agent with both WASM and HTTP evaluation backends, it enables:

- Fine-grained, auditable, and reviewable tool call permissions.
- Integration with existing AI SDK workflows via `toolApproval`.
- Human-in-the-loop gating with standardized approval request/response cycles.
- Safe policy rollout with shadow mode.
- Dynamic tool surface enforcement for MCP-discovered tools.
- Easy authoring and CI testing of policy rules in Rego.

This architecture maintains the AI SDK's modular, layered design while strengthening security and compliance boundaries in AI-powered agents.

Sources:  
- `content/docs/03-agents/06-policy-tool-approvals.mdx`  
- `packages/ai/src/generate-text/validate-tool-approvals.ts:26-53`

---

# Page: Workflow Harness and Durable Execution

# Workflow Harness and Durable Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-agents/07-workflow-agent.mdx](content/docs/03-agents/07-workflow-agent.mdx)
- [content/docs/07-reference/04-ai-sdk-workflow/01-workflow-agent.mdx](content/docs/07-reference/04-ai-sdk-workflow/01-workflow-agent.mdx)
- [examples/ai-functions/src/workflow-agent/openai/compaction.ts](examples/ai-functions/src/workflow-agent/openai/compaction.ts)
- [packages/workflow-harness/CHANGELOG.md](packages/workflow-harness/CHANGELOG.md)
- [packages/workflow-harness/package.json](packages/workflow-harness/package.json)
- [packages/workflow/CHANGELOG.md](packages/workflow/CHANGELOG.md)
- [packages/workflow/package.json](packages/workflow/package.json)
- [packages/workflow/src/build-model-step-result.ts](packages/workflow/src/build-model-step-result.ts)
- [packages/workflow/src/do-generate-step.test.ts](packages/workflow/src/do-generate-step.test.ts)
- [packages/workflow/src/do-generate-step.ts](packages/workflow/src/do-generate-step.ts)
- [packages/workflow/src/do-stream-step.test.ts](packages/workflow/src/do-stream-step.test.ts)
- [packages/workflow/src/do-stream-step.ts](packages/workflow/src/do-stream-step.ts)
- [packages/workflow/src/index.ts](packages/workflow/src/index.ts)
- [packages/workflow/src/model-call-iterator.test.ts](packages/workflow/src/model-call-iterator.test.ts)
- [packages/workflow/src/model-call-iterator.ts](packages/workflow/src/model-call-iterator.ts)
- [packages/workflow/src/model-call-telemetry.ts](packages/workflow/src/model-call-telemetry.ts)
- [packages/workflow/src/model-call.ts](packages/workflow/src/model-call.ts)
- [packages/workflow/src/serializable-schema.test.ts](packages/workflow/src/serializable-schema.test.ts)
- [packages/workflow/src/serializable-schema.ts](packages/workflow/src/serializable-schema.ts)
- [packages/workflow/src/test/agent-e2e-workflows.ts](packages/workflow/src/test/agent-e2e-workflows.ts)
- [packages/workflow/src/test/telemetry-workflows.ts](packages/workflow/src/test/telemetry-workflows.ts)
- [packages/workflow/src/workflow-agent-compat.test.ts](packages/workflow/src/workflow-agent-compat.test.ts)
- [packages/workflow/src/workflow-agent-content-retention.test.ts](packages/workflow/src/workflow-agent-content-retention.test.ts)
- [packages/workflow/src/workflow-agent-e2e.integration.test.ts](packages/workflow/src/workflow-agent-e2e.integration.test.ts)
- [packages/workflow/src/workflow-agent-telemetry.integration.test.ts](packages/workflow/src/workflow-agent-telemetry.integration.test.ts)
- [packages/workflow/src/workflow-agent.test-d.ts](packages/workflow/src/workflow-agent.test-d.ts)
- [packages/workflow/src/workflow-agent.test.ts](packages/workflow/src/workflow-agent.test.ts)
- [packages/workflow/src/workflow-agent.ts](packages/workflow/src/workflow-agent.ts)

</details>



## Purpose and Scope

This page documents the architecture and implementation of durable, resumable AI agents using the packages `@ai-sdk/workflow` and `@ai-sdk/workflow-harness`. It covers the core `WorkflowAgent` class, the multi-step model execution loop via `streamTextIterator` [packages/workflow/src/model-call-iterator.ts:140-210](), discrete model step execution as workflow steps via `doStreamStep` [packages/workflow/src/do-stream-step.ts:53-75](), serialization of tool schemas across workflow boundaries via `serializeToolSet` and `resolveSerializableTools` [packages/workflow/src/serializable-schema.ts](), harness workflow state management (`HarnessWorkflowState`), run slice-based harness execution (`runHarnessAgentSlice`), and model-level workflow serialization support for preserving multi-turn state.

These components enable resilient, pause-and-resume AI workflows with tooling approval, long-lived state persistence, crash recovery, and integration with the Workflow DevKit.

---

## 1. `WorkflowAgent` and the Durable Agent Loop

### Overview

The `WorkflowAgent` class is the core orchestrator for building durable AI agents that execute inside a workflow runtime [packages/workflow/src/workflow-agent.ts:1-218](). Unlike ephemeral, in-memory agents like `ToolLoopAgent` from the `ai` package, `WorkflowAgent` runs on workflow runtimes with persistence and resumability.

It encapsulates the agent conversation state, tool execution, lifecycle callbacks, and durable step boundaries by delegating generation calls and tool handling to streaming steps. Each step operates as an isolated durable unit (`'use step'`), supporting reliable retries, tooling approvals, and context preservation.

### Data Flow

```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space (User Prompts & Agent Instructions)"]
      direction TB
      userInput["User_Input_or_Prompt"]
      instructions["Agent_Instructions"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      direction TB
      workflowAgent["WorkflowAgent.stream()"]
      streamIterator["modelCallIterator()"]
      doStreamStep["doStreamStep()"]
      workflowRuntime["Workflow_Runtime_with_Step_API"]
    end

    userInput --> workflowAgent
    instructions --> workflowAgent
    workflowAgent --> streamIterator --> doStreamStep --> workflowRuntime
```
Sources: [packages/workflow/src/workflow-agent.ts:1-218](), [packages/workflow/src/model-call-iterator.ts:140-210](), [packages/workflow/src/do-stream-step.ts:53-75]()

### Key Components

- **`WorkflowAgent`**:
  - Configured with a language model, toolset, instructions, and optional lifecycle hooks such as `prepareStep` and `prepareCall`.
  - Manages `runtimeContext` (shared state) and `toolsContext` (per-tool context), both of which must be serializable to cross durable boundaries [packages/workflow/src/workflow-agent.ts:1-218]().
  - Stream interface is primary; it receives model messages and writes `ModelCallStreamPart` chunks to a provided writable stream [packages/workflow/src/workflow-agent.ts:50-215]().
  
- **`modelCallIterator` (Stream Text Iterator)**:
  - An async generator that implements the multi-turn agent loop.
  - Coordinates prompt evolution, partial tool execution, and stop conditions.
  - Calls `doStreamStep` each iteration to perform a durable, atomic model generation step [packages/workflow/src/model-call-iterator.ts:140-210]().

- **`doStreamStep`**:
  - Marked `'use step'` function that executes a single prompt generation model call [packages/workflow/src/do-stream-step.ts:53-60]().
  - Reconstructs tool definitions from serialized JSON schemas at step runtime and executes the model call [packages/workflow/src/do-stream-step.ts:112-129]().
  - Manages abort signals, timeouts, captures partial results, tool call events, and provider metadata [packages/workflow/src/do-stream-step.ts:89-110]().

Sources: [packages/workflow/src/workflow-agent.ts:1-218](), [packages/workflow/src/model-call-iterator.ts:140-210](), [packages/workflow/src/do-stream-step.ts:53-75]()

---

## 2. Serializable Schemas and Step Boundaries

### Challenge

Workflow runtimes persist state by serializing data passed between steps. JavaScript class instances, Zod schema objects, and functions are not serializable and cannot pass directly through step boundaries.

To solve this, the `@ai-sdk/workflow` package serializes tool definitions to durable JSON schema representations before crossing step boundaries and restores executable tools at step runtime.

### Schema Serialization Workflow

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space (Tool Descriptions)"]
      direction TB
      toolDesc["Tool_Descriptions_and_Zod_Schemas"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      direction TB
      serializeToolSet["serializeToolSet()"]
      serializedDefs["SerializableToolDef"]
      workflowStep["Workflow_Step_Boundary"]
      resolveSerializableTools["resolveSerializableTools()"]
      toolInstances["Ajv_Validated_Tool_Instances"]
    end

    toolDesc --> serializeToolSet
    serializeToolSet --> serializedDefs --> workflowStep --> resolveSerializableTools --> toolInstances
```
Sources: [packages/workflow/src/serializable-schema.ts](), [packages/workflow/src/do-stream-step.ts:112-129]()

- **`serializeToolSet`** converts each configured tool into a serializable JSON schema object, stripping non-serializable runtime parts [packages/workflow/src/serializable-schema.ts]().
- These serialized representations cross the workflow step boundary as stable JSON.
- At the beginning of a durable step, **`resolveSerializableTools`** uses the serialized JSON schemas to reconstruct executable tools with Ajv schema validation [packages/workflow/src/do-stream-step.ts:112-129]().

Sources: [packages/workflow/src/serializable-schema.ts](), [packages/workflow/src/do-stream-step.ts:112-129]()

---

## 3. Harness Workflow State and Slice Execution

### Overview

The package `@ai-sdk/workflow-harness` provides infrastructure for executing experimental harness adapters that implement runtime AI agents through isolated execution slices inside durable workflows.

Harnesses allow modular, encapsulated AI agents to run turns that can suspend for human tool approvals or resume after failure.

### Architecture Diagram

```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space (Agent Session Prompts)"]
        direction TB
        agentSession["Agent_Session_Prompts_and_Goals"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        direction TB
        runHarnessAgent["runHarnessAgent()"]
        workflowState["HarnessWorkflowState"]
        sliceExecutor["runHarnessAgentSlice()"]
        runtime["Sandbox_or_ACP_Runtime"]
    end

    agentSession --> runHarnessAgent
    runHarnessAgent --> workflowState
    workflowState --> sliceExecutor
    sliceExecutor --> runtime
```
Sources: [packages/workflow-harness/src/index.ts]()

### Key Concepts

- **`HarnessWorkflowState`**:
  - A durable state container holding the entire conversation history for an agent, sandbox session info, environment variables, turn metrics, and internal state.
  - Allows reconstruction of agent state after workflow suspension or crash.

- **`runHarnessAgentSlice`**:
  - Executes a single turn or operation for a harness agent.
  - Supports durable abort and suspend semantics, allowing turns to persist their partial progress and resume later.
  - Acts as a bridge between harness code and workflow runtime slices.

Sources: [packages/workflow-harness/src/index.ts]()

---

## 4. Model `WORKFLOW_SERIALIZE` Support and Multi-Turn Continuity

### Meaning

The AI models integrated with `WorkflowAgent` and the workflow system leverage special model metadata fields and serialization patterns to preserve complex multi-turn state and tool information across workflow step boundaries.

### Key Details

- **Propagation of Provider Metadata**:
  - Model responses include metadata such as thought signatures, caching headers, or provider-specific information.
  - The model call iterator ensures this metadata is extracted and injected back as part of subsequent prompt context to maintain continuity across turns and tool calls [packages/workflow/src/model-call-iterator.ts:140-210]().

- **Abort and Timeout Handling**:
  - Absolute timeouts and abort signals are translated inside `doStreamStep` to step-aware deadlines [packages/workflow/src/do-stream-step.ts:89-105]().
  - This prevents requests from hanging during workflow retries or aborted executions.

- **Durable Step Isolation**:
  - Each model call runs inside a `'use step'` async function, isolated by the workflow runtime to make the multi-turn agent loop reliable and restartable [packages/workflow/src/do-stream-step.ts:53-60]().

Sources: [packages/workflow/src/do-stream-step.ts:53-110](), [packages/workflow/src/model-call-iterator.ts:140-210]()

---

## Summary Table of Key Classes and Functions

| Name                     | Description                                                                                          | Location                                         |
|--------------------------|--------------------------------------------------------------------------------------------------|-------------------------------------------------|
| `WorkflowAgent`          | Durable, resumable AI agent class for workflows. Manages tool sets, contexts, lifecycle hooks.   | `packages/workflow/src/workflow-agent.ts:1-218`   |
| `modelCallIterator`      | Async generator implementing the agent loop. Iteratively calls durable model steps.              | `packages/workflow/src/model-call-iterator.ts:140-210` |
| `doStreamStep`           | Workflow step function that makes a single model call, handles abort/timeouts/tool calls.        | `packages/workflow/src/do-stream-step.ts:53-75`   |
| `serializeToolSet`       | Serializes tools to durable JSON schema to cross workflow step boundaries.                        | `packages/workflow/src/serializable-schema.ts`  |
| `resolveSerializableTools` | Reconstructs tool definitions from JSON schema at step runtime with Ajv validation.            | `packages/workflow/src/do-stream-step.ts:112-129` |
| `HarnessWorkflowState`   | Stores durable ramified harness agent state for crash recovery and suspensions.                  | `packages/workflow-harness/src/index.ts`        |
| `runHarnessAgentSlice`   | Executes harness agent turns or slices as workflow units with suspend/resume semantics.          | `packages/workflow-harness/src/index.ts`        |

Sources: [packages/workflow/src/workflow-agent.ts:1-218](), [packages/workflow/src/model-call-iterator.ts:140-210](), [packages/workflow/src/do-stream-step.ts:53-75](), [packages/workflow/src/serializable-schema.ts](), [packages/workflow-harness/src/index.ts]()

---

# Page: Examples and Getting Started

# Examples and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/00-guides/04-natural-language-postgres.mdx](content/cookbook/00-guides/04-natural-language-postgres.mdx)
- [content/docs/02-getting-started/00-choosing-a-provider.mdx](content/docs/02-getting-started/00-choosing-a-provider.mdx)
- [content/docs/02-getting-started/02-nextjs-app-router.mdx](content/docs/02-getting-started/02-nextjs-app-router.mdx)
- [content/docs/02-getting-started/04-svelte.mdx](content/docs/02-getting-started/04-svelte.mdx)
- [content/docs/02-getting-started/05-nuxt.mdx](content/docs/02-getting-started/05-nuxt.mdx)
- [content/docs/02-getting-started/06-nodejs.mdx](content/docs/02-getting-started/06-nodejs.mdx)
- [content/docs/02-getting-started/07-expo.mdx](content/docs/02-getting-started/07-expo.mdx)
- [content/docs/02-getting-started/08-tanstack-start.mdx](content/docs/02-getting-started/08-tanstack-start.mdx)
- [content/docs/06-advanced/06-rate-limiting.mdx](content/docs/06-advanced/06-rate-limiting.mdx)
- [content/docs/06-advanced/07-rendering-ui-with-language-models.mdx](content/docs/06-advanced/07-rendering-ui-with-language-models.mdx)
- [content/docs/06-advanced/08-model-as-router.mdx](content/docs/06-advanced/08-model-as-router.mdx)
- [content/docs/06-advanced/09-multistep-interfaces.mdx](content/docs/06-advanced/09-multistep-interfaces.mdx)
- [content/providers/05-community-providers/index.mdx](content/providers/05-community-providers/index.mdx)
- [examples/express/package.json](examples/express/package.json)
- [examples/fastify/package.json](examples/fastify/package.json)
- [examples/hono/package.json](examples/hono/package.json)
- [examples/nest/package.json](examples/nest/package.json)
- [examples/next-fastapi/package.json](examples/next-fastapi/package.json)
- [examples/next-langchain/package.json](examples/next-langchain/package.json)
- [examples/next-openai-kasada-bot-protection/package.json](examples/next-openai-kasada-bot-protection/package.json)
- [examples/next-openai-pages/package.json](examples/next-openai-pages/package.json)
- [examples/next-openai-telemetry-sentry/package.json](examples/next-openai-telemetry-sentry/package.json)
- [examples/next-openai-telemetry/package.json](examples/next-openai-telemetry/package.json)
- [examples/next-openai-upstash-rate-limits/package.json](examples/next-openai-upstash-rate-limits/package.json)
- [examples/node-http-server/package.json](examples/node-http-server/package.json)
- [examples/nuxt-openai/package.json](examples/nuxt-openai/package.json)
- [examples/sveltekit-openai/package.json](examples/sveltekit-openai/package.json)

</details>



This page provides a high-level overview of over 50 runnable example applications and getting-started guides within the `vercel/ai` repository. It categorizes them by framework, backend architecture, and production features, linking to detailed child pages for each domain.

For core SDK APIs like `streamText` and `generateText`, see page [2. Core SDK Functionality](). For provider setups, see page [3. Provider Ecosystem](). For frontend integrations, see page [4. UI Framework Integrations]().

---

## Structure Overview

The repository organizes learning materials into quickstart guides for rapid setup and self-contained runnable examples in the workspace `examples/` directory [examples/sveltekit-openai/package.json:1-4](). 

| Type | Location | Purpose |
|---|---|---|
| Quickstart Guides | `content/docs/02-getting-started/` | Step-by-step instructions for initial setup |
| Runnable Examples | `examples/` | Fully wired applications spanning frameworks and features |

Sources: [examples/sveltekit-openai/package.json:1-4]()

---

## Quickstart Guides and Execution Flow

Quickstart guides demonstrate minimal patterns using route handlers, core functions like `streamText`, and UI hooks from packages such as `@ai-sdk/react` [examples/next-openai-pages/package.json:11-14](). 

Diagram: Quickstart Data Flow (Code Entities)

```mermaid
flowchart LR
    subgraph "Browser / Client"
        UC["useChat"]
        IN["handleSubmit"]
    end

    subgraph "Server Route"
        ST["streamText"]
        CM["convertToModelMessages"]
        RES["toUIMessageStreamResponse"]
    end

    subgraph "Provider Integration"
        GW["openai"]
    end

    IN -->|"POST /api/chat"| CM
    CM -->|"ModelMessage[]"| ST
    GW --> ST
    ST --> RES
    RES -->|"UI message stream"| UC
```

Sources: [examples/next-openai-pages/package.json:11-19]()

---

## Next.js Examples

Next.js examples form the largest category in the repository, supporting both App Router and Pages Router patterns. They illustrate basic chat interfaces, multi-step agent execution, tool calling, file attachments, and advanced integrations like LangChain [examples/next-langchain/package.json:13-27]().

For detailed cataloging and implementation patterns, see [Next.js Examples](#6.1).

Sources: [examples/next-langchain/package.json:13-27](), [examples/next-openai-pages/package.json:11-19]()

---

## SvelteKit, Nuxt, and Other Frontend Examples

The AI SDK provides first-class framework packages for non-React ecosystems, including `@ai-sdk/svelte` for SvelteKit and `@ai-sdk/vue` for Nuxt [examples/sveltekit-openai/package.json:16-18](), [examples/nuxt-openai/package.json:13-14](). These examples demonstrate framework-specific reactivity, routing, and state management.

For framework-specific details, see [SvelteKit, Nuxt, and Other Frontend Examples](#6.2).

Sources: [examples/sveltekit-openai/package.json:16-18](), [examples/nuxt-openai/package.json:13-14]()

---

## Server Framework Examples (Express, Fastify, Hono, NestJS)

For backend-only architectures without React or frontend bindings, the repository provides server framework examples using Express, Fastify, Hono, and NestJS [examples/express/package.json:10-15](), [examples/fastify/package.json:5-10](), [examples/hono/package.json:5-11](), [examples/nest/package.json:15-23](). These illustrate API route patterns and streaming responses over standard Node.js HTTP servers.

For comprehensive examples and setup guides, see [Server Framework Examples (Express, Fastify, Hono, NestJS)](#6.3).

Sources: [examples/express/package.json:10-15](), [examples/fastify/package.json:5-10](), [examples/hono/package.json:5-11](), [examples/nest/package.json:15-23]()

---

## Production Feature Examples

Production feature examples layer enterprise concerns such as rate limiting, bot protection, and distributed tracing onto AI applications.

Diagram: Production Integration Flow

```mermaid
flowchart TD
    REQ["IncomingRequest"] --> RL["Ratelimit\n(@upstash/ratelimit)"]
    RL --> KB["BotProtection\n(@vercel/functions)"]
    KB --> ST["streamText\n(ai core)"]
    
    subgraph "Observability Layer"
        OTEL["otel\n(@vercel/otel)"]
        SENTRY["sentry\n(@sentry/nextjs)"]
        ST -.->|"TelemetryEvents"| OTEL
        OTEL -.-> SENTRY
    end
    
    ST --> RES["toUIMessageStreamResponse"]
```

For detailed guides on telemetry, rate limiting, and security integrations, see [Production Feature Examples](#6.4).

Sources: [examples/next-openai-upstash-rate-limits/package.json:11-21](), [examples/next-openai-kasada-bot-protection/package.json:11-20](), [examples/next-openai-telemetry/package.json:11-22](), [examples/next-openai-telemetry-sentry/package.json:11-25]()

---

## Sub-pages

| Page | Content |
|---|---|
| [Next.js Examples](#6.1) | App Router, Pages Router, tools, agents, file attachments, and test applications |
| [SvelteKit, Nuxt, and Other Frontend Examples](#6.2) | Framework-specific patterns for SvelteKit, Nuxt, and Angular |
| [Server Framework Examples (Express, Fastify, Hono, NestJS)](#6.3) | Backend API route implementations using Express, Fastify, Hono, and NestJS |
| [Production Feature Examples](#6.4) | Telemetry, rate limiting, bot protection, and MCP client demonstrations |

---

# Page: Next.js Examples

# Next.js Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/00-guides/23-gpt-5.mdx](content/cookbook/00-guides/23-gpt-5.mdx)
- [content/cookbook/01-next/10-generate-text.mdx](content/cookbook/01-next/10-generate-text.mdx)
- [content/cookbook/01-next/11-generate-text-with-chat-prompt.mdx](content/cookbook/01-next/11-generate-text-with-chat-prompt.mdx)
- [content/cookbook/01-next/12-generate-image-with-chat-prompt.mdx](content/cookbook/01-next/12-generate-image-with-chat-prompt.mdx)
- [content/cookbook/01-next/20-stream-text.mdx](content/cookbook/01-next/20-stream-text.mdx)
- [content/cookbook/01-next/21-stream-text-with-chat-prompt.mdx](content/cookbook/01-next/21-stream-text-with-chat-prompt.mdx)
- [content/cookbook/01-next/22-stream-text-with-image-prompt.mdx](content/cookbook/01-next/22-stream-text-with-image-prompt.mdx)
- [content/cookbook/01-next/30-generate-object.mdx](content/cookbook/01-next/30-generate-object.mdx)
- [content/cookbook/01-next/70-call-tools.mdx](content/cookbook/01-next/70-call-tools.mdx)
- [content/cookbook/01-next/72-call-tools-multiple-steps.mdx](content/cookbook/01-next/72-call-tools-multiple-steps.mdx)
- [content/cookbook/01-next/75-human-in-the-loop.mdx](content/cookbook/01-next/75-human-in-the-loop.mdx)
- [content/cookbook/01-next/80-send-custom-body-from-use-chat.mdx](content/cookbook/01-next/80-send-custom-body-from-use-chat.mdx)
- [content/cookbook/01-next/90-render-visual-interface-in-chat.mdx](content/cookbook/01-next/90-render-visual-interface-in-chat.mdx)
- [content/cookbook/05-node/11-generate-text-with-chat-prompt.mdx](content/cookbook/05-node/11-generate-text-with-chat-prompt.mdx)
- [content/cookbook/05-node/21-stream-text-with-chat-prompt.mdx](content/cookbook/05-node/21-stream-text-with-chat-prompt.mdx)
- [content/cookbook/05-node/80-local-caching-middleware.mdx](content/cookbook/05-node/80-local-caching-middleware.mdx)
- [content/cookbook/05-node/85-repair-json-with-jsonrepair.mdx](content/cookbook/05-node/85-repair-json-with-jsonrepair.mdx)
- [content/cookbook/20-rsc/61-restore-messages-from-database.mdx](content/cookbook/20-rsc/61-restore-messages-from-database.mdx)
- [content/docs/09-troubleshooting/17-use-chat-stale-body-data.mdx](content/docs/09-troubleshooting/17-use-chat-stale-body-data.mdx)
- [examples/ai-e2e-next/package.json](examples/ai-e2e-next/package.json)
- [examples/next-agent/package.json](examples/next-agent/package.json)
- [examples/next/package.json](examples/next/package.json)

</details>



This page catalogs the Next.js example applications in the AI SDK repository, demonstrating integration patterns for chat interfaces, tool usage, multi-step agents, file attachments, OpenAI Responses API, Kasada bot protection, Upstash rate limiting, telemetry instrumentation, next-workflow integration, and the `ai-e2e-next` test app that covers a broad range of features.

These examples primarily use the Next.js App Router (React Server Components) pattern introduced in Next.js 13+, but also include legacy Pages Router variants and production-ready integrations. Workspace dependencies ensure consistent versions of the core SDK (`ai`), React integration (`@ai-sdk/react`), and provider packages across examples.

---

## 1. Example Repository Structure and Organization

The Next.js examples reside in the `examples/` directory, each in an isolated package configured with independent dependencies. They leverage workspace references to consume core packages like `ai`, `@ai-sdk/react`, and various provider modules.

### Next.js Examples Organization
```mermaid
graph TB
    subgraph "Next.js Examples"
        BASIC["examples/next"]
        AGENT["examples/next-agent"]
        E2E["examples/ai-e2e-next"]
        KASADA["examples/next-openai-kasada-bot-protection"]
        RATELIMIT["examples/next-openai-upstash-rate-limits"]
        TELEMETRY["examples/next-openai-telemetry"]
        WORKFLOW["examples/next-workflow"]
    end

    subgraph "Core Packages"
        REACT["@ai-sdk/react"]
        AI["ai"]
        PROVIDERS["@ai-sdk/openai"]
    end
    
    BASIC --> REACT
    BASIC --> AI
    AGENT --> REACT
    AGENT --> AI
    E2E --> REACT
    E2E --> PROVIDERS
    KASADA --> REACT
    RATELIMIT --> REACT
    TELEMETRY --> REACT
    WORKFLOW --> REACT
```
Sources: [examples/next/package.json:1-22](), [examples/next-agent/package.json:1-32](), [examples/ai-e2e-next/package.json:1-57]()

---

## 2. Basic Chat Example (`examples/next`)

This example demonstrates a foundational chat interface using the `useChat` hook from `@ai-sdk/react` and Next.js App Router API routes to stream chat completions with persistence.

### Implementation Details
- **API Route (`app/api/chat/route.ts`)**: Receives `UIMessage` arrays, runs `validateUIMessages`, converts messages via `convertToModelMessages`, and invokes `streamText` with provider models. Supports resumable streaming via `resumable-stream` and Redis.
- **Client Component (`app/chat/[chatId]/chat.tsx`)**: Manages UI state via `useChat`, utilizing `DefaultChatTransport` and file attachment capabilities via `@vercel/blob`.
- **Store Utilities (`util/chat-store.ts`)**: Handles saving and reading chat history locally on disk per session ID.

### Natural Language to Code Entity Space: Basic Chat Flow
```mermaid
graph TD
    UserQuery["User Natural Language Input"] -->|"Browser Event"| UseChatHook["useChat() (@ai-sdk/react)"]
    UseChatHook -->|"HTTP POST"| ApiRoute["POST() (/api/chat/route.ts)"]
    ApiRoute -->|"Parse & Validate"| ValidateFn["validateUIMessages()"]
    ValidateFn -->|"Convert Formats"| ConvertFn["convertToModelMessages()"]
    ConvertFn -->|"Execute Stream"| StreamTextFn["streamText() (ai)"]
    StreamTextFn -->|"Token Chunks"| ApiRoute
    ApiRoute -->|"StreamResponse"| UseChatHook
    UseChatHook -->|"DOM Render"| UIResponse["Assistant Natural Language Output"]
```
Sources: [examples/next/package.json:1-32](), [examples/ai-e2e-next/package.json:1-74]()

---

## 3. Agent and Tool Calling Examples (`examples/next-agent`)

The `examples/next-agent` package demonstrates multi-step agent workflows where the model autonomously invokes server-side tools or triggers client-side interaction loops.

### Key Architectural Concepts
- **Server-Side Tool Execution**: Tools are defined in the route handler via the `tools` configuration parameter in `streamText` [content/cookbook/01-next/70-call-tools.mdx:97-151]().
- **Client-Side Tool Call Handling**: Handled via the `onToolCall` callback in `useChat` where the UI interacts with user actions and submits outputs back using `addToolOutput` [content/cookbook/01-next/90-render-visual-interface-in-chat.mdx:44-185]().
- **Custom Transport Optimization**: Customizing `prepareSendMessagesRequest` within `DefaultChatTransport` allows sending only the incremental payload instead of the full state [content/cookbook/01-next/80-send-custom-body-from-use-chat.mdx:33-79]().

### Natural Language to Code Entity Space: Agent Tool Execution Loop
```mermaid
graph TD
    UserPrompt["User Prompt: 'Get weather in Paris'"] -->|"sendMessage()"| ChatHook["useChat()"]
    ChatHook -->|"POST request"| RouteHandler["POST() (route.ts)"]
    RouteHandler -->|"streamText({ tools })"| LLMModel["LanguageModelV4"]
    LLMModel -->|"Tool Call Intent"| ToolExecutor["tool({ execute })"]
    ToolExecutor -->|"Returns Data"| RouteHandler
    RouteHandler -->|"Stream Output"| ChatHook
    ChatHook -->|"Client UI Update"| RenderWidget["Render Tool Output / UI Widget"]
```
Sources: [examples/next-agent/package.json:1-32](), [content/cookbook/01-next/70-call-tools.mdx:97-151]()

---

## 4. Comprehensive E2E Test Application (`examples/ai-e2e-next`)

The `ai-e2e-next` workspace serves as an extensive test suite and integration sandbox exercising nearly every provider and experimental feature in the SDK.

### Monolithic Feature Integration
- **Multi-Provider Support**: Integrates `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`, `@ai-sdk/amazon-bedrock`, `@ai-sdk/azure`, `@ai-sdk/cohere`, `@ai-sdk/deepseek`, `@ai-sdk/fireworks`, `@ai-sdk/groq`, `@ai-sdk/mistral`, `@ai-sdk/perplexity`, and `@ai-sdk/xai`.
- **Code Mode Sandbox**: Uses `@ai-sdk/code-mode` for QuickJS code execution environments [examples/ai-e2e-next/package.json:1-74]().
- **MCP Client Integration**: Connects via `@ai-sdk/mcp` and `@modelcontextprotocol/sdk` [examples/ai-e2e-next/package.json:38]().
- **Observability**: Configured with `@ai-sdk/otel`, OpenTelemetry SDK, and Langfuse tracing [@ai-sdk/otel] [examples/ai-e2e-next/package.json:27-37]().

Sources: [examples/ai-e2e-next/package.json:1-74]()

---

## 5. Advanced Production Features (Bot Protection, Rate Limiting, and Telemetry)

Specialized examples demonstrate hardening production Next.js deployments:
- **Kasada Bot Protection (`examples/next-openai-kasada-bot-protection`)**: Integrates Kasada verification tokens to secure AI API routes against bot traffic.
- **Upstash Rate Limiting (`examples/next-openai-upstash-rate-limits`)**: Utilizes `redis` and Upstash storage adapters to enforce quota limits per user session.
- **Telemetry (`examples/next-openai-telemetry`)**: Implements OpenTelemetry trace collection, capturing token generation metrics and span attributes for debugging.

Sources: [examples/ai-e2e-next/package.json:1-74]()

---

# Page: SvelteKit, Nuxt, and Other Frontend Examples

# SvelteKit, Nuxt, and Other Frontend Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/angular/package.json](examples/angular/package.json)
- [examples/express/package.json](examples/express/package.json)
- [examples/fastify/package.json](examples/fastify/package.json)
- [examples/hono/package.json](examples/hono/package.json)
- [examples/nest/package.json](examples/nest/package.json)
- [examples/next-fastapi/package.json](examples/next-fastapi/package.json)
- [examples/next-langchain/package.json](examples/next-langchain/package.json)
- [examples/next-openai-kasada-bot-protection/package.json](examples/next-openai-kasada-bot-protection/package.json)
- [examples/next-openai-pages/package.json](examples/next-openai-pages/package.json)
- [examples/next-openai-telemetry-sentry/package.json](examples/next-openai-telemetry-sentry/package.json)
- [examples/next-openai-telemetry/package.json](examples/next-openai-telemetry/package.json)
- [examples/next-openai-upstash-rate-limits/package.json](examples/next-openai-upstash-rate-limits/package.json)
- [examples/node-http-server/package.json](examples/node-http-server/package.json)
- [examples/nuxt-openai/package.json](examples/nuxt-openai/package.json)
- [examples/sveltekit-openai/package.json](examples/sveltekit-openai/package.json)

</details>



This page documents the SvelteKit, Nuxt, and Angular example applications provided in the AI SDK repository. These examples illustrate framework-specific integration patterns for building AI-powered chat interfaces using the AI SDK's dedicated framework bindings along with routing and state management paradigms native to each frontend framework.

For details on framework packages (`@ai-sdk/svelte`, `@ai-sdk/vue`, `@ai-sdk/angular`), see their respective integration documentation pages. For Next.js examples and additional frontend integrations, see [Next.js Examples]().

Sources: [examples/sveltekit-openai/package.json:1-37](), [examples/nuxt-openai/package.json:1-34](), [examples/angular/package.json:1-40]()

---

## Overview and Common Architecture

The SvelteKit, Nuxt, and Angular examples share core AI conversational capabilities but adapt the reactive state primitives, routing systems, and server-side API routing to their respective frameworks.

| Feature                 | SvelteKit                  | Nuxt                            | Angular                  |
|-------------------------|----------------------------|--------------------------------|--------------------------|
| Framework Version       | Svelte 5.x                  | Nuxt 3.x / Vue 3               | Angular 19.x             |
| AI SDK Package          | `@ai-sdk/svelte`            | `@ai-sdk/vue`                  | `@ai-sdk/angular`        |
| Routing & API           | SvelteKit file-based routes | Nuxt Nitro server/api routes   | Separate Express server  |
| State Management        | Svelte runes (`$state`)     | Vue Composition API (`ref()`)  | Angular signals          |
| Tool Execution          | Server-side in API routes   | Mixed: client-side & server-side | Server-side via Express  |

Sources: [examples/sveltekit-openai/package.json:1-37](), [examples/nuxt-openai/package.json:1-34](), [examples/angular/package.json:1-40]()

---

## SvelteKit Example Architecture

The SvelteKit example (`@example/sveltekit-openai`) leverages the `@ai-sdk/svelte` package to integrate AI features via Svelte 5 rune syntax and server-side API routes powered by SvelteKit.

### Project Structure

```
examples/sveltekit-openai/
├── src/
│   ├── routes/
│   │   ├── +page.svelte              # Primary app entry and navigation
│   │   ├── chat/
│   │   │   └── +page.svelte          # Chat UI component using `useChat()`
│   │   └── api/
│   │       ├── chat/
│   │       │   └── +server.ts         # Chat API endpoint with tools & streaming
│   │       └── completion/
│   │           └── +server.ts         # Standalone completion endpoint
├── package.json
└── vite.config.ts
```

### Chat Flow and Components

- The frontend chat page imports the `useChat()` composable from `@ai-sdk/svelte` which provides reactive `$state` for message streams.
- Server-side routes implement API handlers (`+server.ts`) that invoke `streamText` from the core SDK using the OpenAI provider (`openai('gpt-4o')`).
- Multi-step tool execution is configured on the server-side API, allowing complex interactions with multiple tool calls.

### Diagram: SvelteKit Natural Language to Code Entity Mapping

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    NL_UserPrompt["UserPromptInput"]
    NL_ToolRequest["ToolExecutionRequest"]
  end

  subgraph "CodeEntitySpace"
    SveltePage["+page.svelte"]
    UseChat["useChat() (@ai-sdk/svelte)"]
    ServerEndpoint["+server.ts"]
    StreamText["streamText() (ai)"]
    OpenAIModel["openai('gpt-4o') (@ai-sdk/openai)"]
  end

  NL_UserPrompt --> SveltePage
  SveltePage --> UseChat
  UseChat -- "POST /api/chat" --> ServerEndpoint
  ServerEndpoint --> StreamText
  StreamText --> OpenAIModel
  OpenAIModel --> StreamText
  StreamText -- "toUIMessageStreamResponse()" --> ServerEndpoint
  ServerEndpoint --> UseChat
  UseChat --> NL_ToolRequest
```

Sources: [examples/sveltekit-openai/package.json:1-37]()

---

## Nuxt Example Architecture

The Nuxt example (`@example/nuxt-openai`) utilizes the Vue 3 Composition API with Nuxt 3's Nitro backend server, integrating AI streaming through Vue reactive primitives and Nitro route handlers.

### Project Structure

```
examples/nuxt-openai/
├── pages/
│   ├── index.vue                      # Basic chat with Chat class from @ai-sdk/vue
│   ├── use-chat-tools/                # Demonstrates custom tool usage with onToolCall
│   └── use-chat-request/              # Example of custom request handling
├── server/
│   └── api/
│       ├── chat.ts                   # Standard chat API route with streaming
│       ├── use-chat-tools.ts         # Server-side tools handler
│       └── completion.ts             # Basic text completion endpoint
├── nuxt.config.ts                    # Nitro and TailwindCSS config
```

### Chat Flow and Components

- Frontend Vue components instantiate a `Chat` class from `@ai-sdk/vue` that encapsulates message state with refs and computed reactive primitives.
- Server-side routes use Nuxt Nitro's `defineEventHandler` to handle chat requests, invoke `streamText` with OpenAI models, and stream responses.
- Client-side `onToolCall` handlers enable executing tools interactively before or after sending prompts.

### Diagram: Nuxt Example Data Flow

```mermaid
graph TB
  subgraph "Frontend_Vue3"
    NuxtPage["pages/index.vue"]
    ChatClass["Chat class (@ai-sdk/vue)"]
    VueReactivity["ref() and computed()"]
    Transport["DefaultChatTransport"]
    NuxtPage --> ChatClass
    ChatClass --> VueReactivity
    ChatClass --> Transport
  end

  subgraph "Backend_Nitro"
    EventHandler["defineEventHandler(server/api/chat.ts)"]
    OpenAIModel["openai('gpt-4o') instance"]
    StreamText["streamText() call"]
    EventHandler --> OpenAIModel
    EventHandler --> StreamText
  end

  Transport -- "POST /api/chat" --> EventHandler
  StreamText -- "toUIMessageStreamResponse()" --> EventHandler
  EventHandler -- "Stream Response" --> Transport
```

Sources: [examples/nuxt-openai/package.json:1-34]()

---

## Angular Example Architecture

The Angular example (`@example/angular`) demonstrates a decoupled architecture with Angular 19 frontend using signals and a standalone Node/Express server handling AI endpoints.

### Project Structure

```
examples/angular/
├── src/
│   ├── app/
│   │   └── app.component.ts           # Main component using Angular signals and useChat()
│   └── server.ts                      # Express server exposing /api/chat endpoint
├── proxy.conf.json                    # Dev proxy for API requests
└── package.json                      # Scripts for concurrent frontend/backend execution
```

### Chat Flow and Components

- Frontend uses the `useChat()` hook from `@ai-sdk/angular` which syncs AI message state to Angular signals.
- Backend Express server defines a `/api/chat` route invoking `streamText` with OpenAI-compatible models.
- The architecture exemplifies an external backend process serving AI requests separately from Angular client.

### Diagram: Angular Example Architecture

```mermaid
graph TB
  subgraph "Frontend_Angular"
    AngularComp["app.component.ts"]
    UseChatHook["useChat() from @ai-sdk/angular"]
    Signals["Angular signals"]
    AngularComp --> UseChatHook
    UseChatHook --> Signals
  end

  subgraph "Backend_Express"
    ExpressServer["src/server.ts (Express)"]
    ChatRoute["POST /api/chat handler"]
    StreamText["streamText() invocation"]
    ExpressServer --> ChatRoute
    ChatRoute --> StreamText
  end

  UseChatHook -- "POST /api/chat" --> ChatRoute
  StreamText -- "toUIMessageStreamResponse()" --> ChatRoute
```

Sources: [examples/angular/package.json:1-40]()

---

## Comparison of Framework-Specific Patterns

| Feature                 | SvelteKit                      | Nuxt / Vue                       | Angular                     |
|-------------------------|--------------------------------|---------------------------------|-----------------------------|
| Framework Version       | Svelte 5.x                     | Nuxt 3.x, Vue 3                 | Angular 19.x                |
| AI SDK Package          | `@ai-sdk/svelte`               | `@ai-sdk/vue`                   | `@ai-sdk/angular`           |
| State Management        | Svelte runes (`$state`, `$derived`) | Vue reactive refs/computed   | Angular signals             |
| API Routing             | SvelteKit filesystem routes    | Nitro event handlers            | Express standalone server   |
| Tool Execution          | Server-side `execute` in API   | Client-side auto + server tools | Server-side `streamText`    |
| Development Tooling     | Vite with SvelteKit            | Nuxt CLI + Nitro                | Angular + Express with proxy|

### State Management Approaches

| Framework | State Primitive                  | Integration Example             |
|-----------|--------------------------------|--------------------------------|
| **SvelteKit** | `$state` runes               | `useChat()` from `@ai-sdk/svelte` [examples/sveltekit-openai/package.json:16-27]() |
| **Nuxt/Vue**  | `ref()`, `computed()`       | `Chat` class from `@ai-sdk/vue` [examples/nuxt-openai/package.json:12-30]() |
| **Angular**   | `signal()`                  | `useChat()` from `@ai-sdk/angular` [examples/angular/package.json:1-40]() |

### Tool Execution Patterns

| Execution Pattern   | Description                                                          |
|---------------------|----------------------------------------------------------------------|
| **Server-side**      | Tools implemented as `execute` functions in the server API handler  |
| **Client-side (Auto)** | `onToolCall` hook configured on frontend Chat/`useChat` instance  |
| **Client-side (Manual)** | Tools manually invoked from UI components via APIs like `chat.addToolOutput` |

Sources: [examples/sveltekit-openai/package.json:16-27](), [examples/nuxt-openai/package.json:12-30](), [examples/angular/package.json:1-40]()

---

## Integration Into Natural Language Space

### Diagram: Mapping Natural Language Concepts to AI SDK Code Entities

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    NL_UX["User Input (Chat UI)"]
    NL_Prompt["Prompt Engineering"]
    NL_Tools["Tool Invocation/Call"]
    NL_Message["Message Stream"]
  end

  subgraph "CodeEntitySpace"
    FE_UseChat["useChat() / Chat class"]
    BE_StreamText["streamText()"]
    BE_Execute["tools.execute() function"]
    API_Route["API Route (+server.ts / defineEventHandler / Express POST)"]
  end

  NL_UX --> FE_UseChat
  FE_UseChat --> NL_Tools
  FE_UseChat --> NL_Message
  NL_Tools --> BE_Execute
  BE_Execute --> BE_StreamText
  BE_StreamText --> API_Route
  API_Route --> FE_UseChat
```

Sources: [examples/sveltekit-openai/package.json:1-37](), [examples/nuxt-openai/package.json:1-34](), [examples/angular/package.json:1-40]()

---

## Summary

These frontend examples demonstrate:

- Utilizing **framework-specific reactive primitives** and bindings (`$state` runes in SvelteKit, `ref` in Vue/Nuxt, `signal` in Angular) integrated through `useChat` or `Chat` bindings from the AI SDK.
- Leveraging **framework routing and backend runtimes**: SvelteKit API endpoints, Nuxt Nitro backend routes, and standalone Express servers.
- Employing **streaming architectures via `streamText`** to serve AI chat completions and tool call outputs as `ReadableStream`s.
- Illustrating **tool execution patterns** either directly on server via `execute` implementations or hybrid client-server approaches with `onToolCall`.
- Coordinating **state synchronization and streaming response handling** uniformly across diverse frameworks.

Sources: [examples/sveltekit-openai/package.json:1-37](), [examples/nuxt-openai/package.json:1-34](), [examples/angular/package.json:1-40]()

---

# Page: Server Framework Examples (Express, Fastify, Hono, NestJS)

# Server Framework Examples (Express, Fastify, Hono, NestJS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/cookbook/00-guides/04-natural-language-postgres.mdx](content/cookbook/00-guides/04-natural-language-postgres.mdx)
- [content/docs/02-getting-started/00-choosing-a-provider.mdx](content/docs/02-getting-started/00-choosing-a-provider.mdx)
- [content/docs/02-getting-started/02-nextjs-app-router.mdx](content/docs/02-getting-started/02-nextjs-app-router.mdx)
- [content/docs/02-getting-started/04-svelte.mdx](content/docs/02-getting-started/04-svelte.mdx)
- [content/docs/02-getting-started/05-nuxt.mdx](content/docs/02-getting-started/05-nuxt.mdx)
- [content/docs/02-getting-started/06-nodejs.mdx](content/docs/02-getting-started/06-nodejs.mdx)
- [content/docs/02-getting-started/07-expo.mdx](content/docs/02-getting-started/07-expo.mdx)
- [content/docs/02-getting-started/08-tanstack-start.mdx](content/docs/02-getting-started/08-tanstack-start.mdx)
- [content/docs/06-advanced/06-rate-limiting.mdx](content/docs/06-advanced/06-rate-limiting.mdx)
- [content/docs/06-advanced/07-rendering-ui-with-language-models.mdx](content/docs/06-advanced/07-rendering-ui-with-language-models.mdx)
- [content/docs/06-advanced/08-model-as-router.mdx](content/docs/06-advanced/08-model-as-router.mdx)
- [content/docs/06-advanced/09-multistep-interfaces.mdx](content/docs/06-advanced/09-multistep-interfaces.mdx)
- [content/providers/05-community-providers/index.mdx](content/providers/05-community-providers/index.mdx)
- [examples/express/package.json](examples/express/package.json)
- [examples/fastify/package.json](examples/fastify/package.json)
- [examples/hono/package.json](examples/hono/package.json)
- [examples/nest/package.json](examples/nest/package.json)
- [examples/next-fastapi/package.json](examples/next-fastapi/package.json)
- [examples/next-langchain/package.json](examples/next-langchain/package.json)
- [examples/next-openai-kasada-bot-protection/package.json](examples/next-openai-kasada-bot-protection/package.json)
- [examples/next-openai-pages/package.json](examples/next-openai-pages/package.json)
- [examples/next-openai-telemetry-sentry/package.json](examples/next-openai-telemetry-sentry/package.json)
- [examples/next-openai-telemetry/package.json](examples/next-openai-telemetry/package.json)
- [examples/next-openai-upstash-rate-limits/package.json](examples/next-openai-upstash-rate-limits/package.json)
- [examples/node-http-server/package.json](examples/node-http-server/package.json)
- [examples/nuxt-openai/package.json](examples/nuxt-openai/package.json)
- [examples/sveltekit-openai/package.json](examples/sveltekit-openai/package.json)

</details>



## Purpose and Scope

This document covers the server-only framework examples in the Vercel AI SDK repository, demonstrating how to integrate AI text generation and streaming capabilities with backend frameworks including Express, Hono, Fastify, NestJS, and Node.js HTTP servers. These examples focus on creating API endpoints that serve AI-generated content without frontend framework integration.

For frontend framework examples (SvelteKit, Nuxt), see [SvelteKit, Nuxt, and Other Frontend Examples](). For Next.js examples with both frontend and backend integration, see [Next.js Examples](). For production features like telemetry and rate limiting, see [Production Feature Examples]().

Sources: [examples/express/package.json:1-22](), [examples/hono/package.json:1-23](), [examples/fastify/package.json:1-20](), [examples/nest/package.json:1-58](), [examples/node-http-server/package.json:1-20]()

## Overview of Server Framework Examples

The repository contains several server framework examples, each demonstrating backend-only usage patterns for AI SDK integration:

| Example Directory | Framework | Server Type | Primary Use Case |
|----------------|---|---|---|
| `examples/express` | Express | Traditional middleware-based | RESTful API endpoints |
| `examples/hono` | Hono | Modern lightweight | Edge-compatible streaming |
| `examples/fastify` | Fastify | High-performance | Low-latency APIs |
| `examples/nest` | NestJS | Enterprise architecture | Modular service structure |
| `examples/node-http-server` | Node.js `http` | Minimal dependency | Basic HTTP endpoints |

All examples share common core dependencies: `@ai-sdk/openai` and `ai`, with TypeScript support via `tsx` or `ts-node` for development.

Sources: [examples/express/package.json:10-15](), [examples/hono/package.json:5-11](), [examples/fastify/package.json:5-10](), [examples/nest/package.json:15-23](), [examples/node-http-server/package.json:5-9]()

## Common Architecture Patterns

The following diagram bridges the Natural Language concepts of "Streaming" and "Generation" to the specific Code Entities used across these server frameworks.

### AI SDK Server Integration Map

```mermaid
graph TB
    subgraph "ClientLayer"
        HTTP_CLIENT[""HTTP Client (curl, fetch)""]
    end
    
    subgraph "ServerFrameworkLayer"
        EXPRESS[""Express Server (examples/express/src/server.ts)""]
        HONO[""Hono Server (examples/hono/src/server.ts)""]
        FASTIFY[""Fastify Server (examples/fastify/src/server.ts)""]
        NEST[""NestJS Controller (examples/nest/src/app.controller.ts)""]
        NODE_HTTP[""Node HTTP Server (examples/node-http-server/src/server.ts)""]
    end
    
    subgraph "AISDKCoreEntitySpace"
        STREAM_TEXT[""streamText()""]
        GENERATE_TEXT[""generateText()""]
        TO_DATA_STREAM[""StreamTextResult.toDataStreamResponse()""]
        PIPE_TO_RES[""pipeDataStreamToResponse()""]
    end
    
    subgraph "ProviderEntitySpace"
        OPENAI_MODEL[""openai('gpt-4o')""]
    end
    
    subgraph "ResponseProtocolSpace"
        SSE[""Server-Sent Events (text/event-stream)""]
        DATA_STREAM[""Data Stream Protocol""]
        JSON_RESP[""JSON Response (application/json)""]
    end
    
    HTTP_CLIENT --> EXPRESS
    HTTP_CLIENT --> HONO
    HTTP_CLIENT --> FASTIFY
    HTTP_CLIENT --> NEST
    HTTP_CLIENT --> NODE_HTTP
    
    EXPRESS --> STREAM_TEXT
    HONO --> STREAM_TEXT
    FASTIFY --> STREAM_TEXT
    NEST --> STREAM_TEXT
    NODE_HTTP --> STREAM_TEXT
    
    STREAM_TEXT --> OPENAI_MODEL
    GENERATE_TEXT --> OPENAI_MODEL
    
    STREAM_TEXT --> TO_DATA_STREAM
    STREAM_TEXT --> PIPE_TO_RES
    
    TO_DATA_STREAM --> DATA_STREAM
    PIPE_TO_RES --> SSE
    GENERATE_TEXT --> JSON_RESP
```

Sources: [examples/express/package.json:7](), [examples/hono/package.json:13-14](), [examples/fastify/package.json:12](), [examples/nest/package.json:8-14](), [examples/node-http-server/package.json:13]()

All server framework examples follow a consistent pattern:
1. HTTP endpoint receives request with prompt or message payloads.
2. `streamText()` or `generateText()` is invoked with a provider model instance.
3. Response is streamed using the AI SDK Data Stream protocol or returned as a JSON payload.
4. Framework-specific response handlers manage HTTP headers and stream piping.

Sources: [examples/express/package.json:7](), [examples/hono/package.json:13-14](), [examples/fastify/package.json:12](), [examples/nest/package.json:8-14](), [examples/node-http-server/package.json:13]()

## Express Example Architecture

The Express example (`examples/express/`) demonstrates traditional middleware-based routing using Express 5 with TypeScript support via `tsx`.

### Express Request Flow

```mermaid
graph LR
    subgraph "ExpressApp"
        SERVER[""src/server.ts""]
        EXPRESS_APP[""express()""]
        MIDDLEWARE[""express.json()""]
    end
    
    subgraph "RouteHandlers"
        POST_CHAT[""POST /api/chat""]
    end
    
    subgraph "AISDKCore"
        STREAM_TEXT_CALL[""streamText()""]
        TO_DATA_STREAM_CALL[""toDataStreamResponse()""]
    end
    
    SERVER --> EXPRESS_APP
    EXPRESS_APP --> MIDDLEWARE
    EXPRESS_APP --> POST_CHAT
    
    POST_CHAT --> STREAM_TEXT_CALL
    STREAM_TEXT_CALL --> TO_DATA_STREAM_CALL
    
    TO_DATA_STREAM_CALL --> SSE_RESPONSE[""HTTP Response (Data Stream)""]
```

Sources: [examples/express/package.json:1-22]()

**Key Implementation Details:**
- **Entry point:** `tsx src/server.ts` runs the server [examples/express/package.json:7]().
- **Streaming:** Uses `toDataStreamResponse()` for handling streaming response with proper SSE headers and format.
- **Type Safety:** Uses `@types/express` to provide strong typings for `req` and `res` objects [examples/express/package.json:17]().
- **Environment:** Uses `dotenv` to load environment variables, including OpenAI API keys [examples/express/package.json:13]().

Sources: [examples/express/package.json:1-22]()

## Hono Example Architecture

The Hono example (`examples/hono/`) showcases a lightweight, edge-compatible framework running on Node.js.

- **Dual Entrypoints:** There is a standard server file `src/server.ts` and a streaming-focused entry `src/hono-streaming.ts`, allowing experimentation with streaming in different contexts [examples/hono/package.json:13-14]().
- **Node.js Hosting:** The app uses the `@hono/node-server` adapter to run on Node.js seamlessly [examples/hono/package.json:7]().
- **Streaming Integration:** Implements streaming API routes using `streamText()` combined with the AI SDK's streaming response helpers.
- **Development:** Uses `tsx` with watch mode for rapid iteration, and provides a convenient `curl` script to test the text endpoint [examples/hono/package.json:13-15]().

Sources: [examples/hono/package.json:1-23]()

## Fastify Example Architecture

The Fastify example (`examples/fastify/`) demonstrates high-performance, low-overhead API endpoints for AI generation.

- **Entry Point:** Server started with `tsx src/server.ts` [examples/fastify/package.json:12]().
- **Performance Optimizations:** Fastify's lightweight HTTP handling and async hooks enable low-latency streaming.
- **Streaming:** The SDK's `streamText()` is used, and the readable stream is piped to Fastify's reply object to flush chunked SSE-compatible responses efficiently.
- **Validation & Typing:** Utilizes TypeScript with Fastify request and reply types for enhanced correctness.

Sources: [examples/fastify/package.json:1-20]()

## NestJS Example Architecture

The NestJS example (`examples/nest/`) implements an enterprise-grade service-oriented structure with dependency injection.

### NestJS Code Entity Space

```mermaid
graph TB
    subgraph "NestJSApplication"
        MAIN[""main.ts""]
        APP_MODULE[""AppModule""]
        APP_CONTROLLER[""AppController""]
        APP_SERVICE[""AppService""]
    end
    
    subgraph "RouteDecorators"
        POST_CHAT[""@Post('chat')""]
        BODY_DECORATOR[""@Body()""]
    end
    
    subgraph "AILogic"
        OPENAI_INST[""openai('gpt-4o')""]
        STREAM_TEXT_NEST[""streamText()""]
    end
    
    MAIN --> APP_MODULE
    APP_MODULE --> APP_CONTROLLER
    APP_CONTROLLER --> APP_SERVICE
    
    APP_CONTROLLER --> POST_CHAT
    POST_CHAT --> BODY_DECORATOR
    
    APP_SERVICE --> OPENAI_INST
    APP_SERVICE --> STREAM_TEXT_NEST
```

Sources: [examples/nest/package.json:1-58]()

**Architectural Features:**
- **Modular Architecture:** Uses decorators and providers (`@nestjs/common`, `@nestjs/core`) to organize controller and service logic [examples/nest/package.json:17-18]().
- **Express Platform:** Runs on the Express platform adapter internally (`@nestjs/platform-express`) for HTTP server support [examples/nest/package.json:19]().
- **Dependency Injection:** Business logic invoking OpenAI models and `streamText()` lives in a service injected into the controller.
- **Build & Development:** Uses Nest CLI commands to build (`nest build`), start in dev mode (`nest start --watch`), and production start (`node dist/main`) [examples/nest/package.json:9-14]().
- **Testing:** Jest and `@nestjs/testing` enable component testing [examples/nest/package.json:27-57]().

Sources: [examples/nest/package.json:1-58]()

## Node.js HTTP Server Example

The Node.js HTTP server example (`examples/node-http-server/`) provides a minimal framework-free implementation using native APIs.

- **Core:** Manually creates a native HTTP server that listens and responds.
- **Streaming:** Uses `streamText()` to obtain a stream of AI-generated chunks and `pipeDataStreamToResponse()` to write this stream to the raw HTTP response.
- **Validation:** Uses `zod` to parse and validate incoming JSON payloads ensuring safety [examples/node-http-server/package.json:9]().
- **Zero Dependency:** Free from Express or Fastify; suitable for environments demanding minimal dependencies or ultra-low latency [examples/node-http-server/package.json:5-9]().

Sources: [examples/node-http-server/package.json:1-20]()

## Streaming Response Patterns

Across all server frameworks, the SDK provides two primary delivery patterns for server-to-client streaming:

| Method | Best For | Behavior |
|---|---|---|
| `toDataStreamResponse()` | Express, Hono, Fastify | Returns a Web Standard `Response` object with pre-configured SSE headers. |
| `pipeDataStreamToResponse()` | NestJS, Node.js `http` | Pipes the stream directly into a writable stream, typically the response. |

### Common HTTP Headers Set for Streaming Responses

- `Content-Type: text/event-stream; charset=utf-8`
- `Cache-Control: no-cache`
- `Connection: keep-alive`
- `X-Vercel-AI-Data-Stream: v1`

These headers are critical to inform clients (e.g., browsers, curl) that the response is a server-sent event stream and to maintain an open connection for incremental content delivery.

Sources: [examples/express/package.json:10-15](), [examples/hono/package.json:5-11](), [examples/node-http-server/package.json:5-9]()

---

# Page: Production Feature Examples

# Production Feature Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/providers/01-ai-sdk-providers/230-parallel.mdx](content/providers/01-ai-sdk-providers/230-parallel.mdx)
- [content/providers/06-adapters/01-langchain.mdx](content/providers/06-adapters/01-langchain.mdx)
- [examples/ai-functions/.env.example](examples/ai-functions/.env.example)
- [examples/ai-functions/package.json](examples/ai-functions/package.json)
- [examples/ai-functions/src/decide/parallel/basic.ts](examples/ai-functions/src/decide/parallel/basic.ts)
- [examples/ai-functions/src/embed-many/openai/compatible-togetherai.ts](examples/ai-functions/src/embed-many/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/embed/openai/compatible-togetherai.ts](examples/ai-functions/src/embed/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai-output-object.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai-output-object.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai-tool-call.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai-tool-call.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/stream-text/langchain/suppress-lifecycle-chunks.ts](examples/ai-functions/src/stream-text/langchain/suppress-lifecycle-chunks.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai-output-object.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai-output-object.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai-tool-call.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai-tool-call.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai.ts)
- [examples/ai-functions/tsconfig.json](examples/ai-functions/tsconfig.json)
- [examples/mcp/package.json](examples/mcp/package.json)
- [examples/next-langchain/.env.local.example](examples/next-langchain/.env.local.example)
- [examples/next-langchain/README.md](examples/next-langchain/README.md)
- [examples/next-langchain/app/api/image-generation/route.ts](examples/next-langchain/app/api/image-generation/route.ts)
- [examples/next-langchain/app/api/multimodal/route.ts](examples/next-langchain/app/api/multimodal/route.ts)
- [examples/next-langchain/app/constants.ts](examples/next-langchain/app/constants.ts)
- [examples/next-langchain/app/image-generation/page.tsx](examples/next-langchain/app/image-generation/page.tsx)
- [examples/next-langchain/app/layout.tsx](examples/next-langchain/app/layout.tsx)
- [examples/next-langchain/app/multimodal/page.tsx](examples/next-langchain/app/multimodal/page.tsx)
- [examples/next-langchain/components/message-parts/file.tsx](examples/next-langchain/components/message-parts/file.tsx)
- [examples/next-langchain/public/images/constitution.jpg](examples/next-langchain/public/images/constitution.jpg)
- [examples/next-langchain/public/images/empire-state-building.jpg](examples/next-langchain/public/images/empire-state-building.jpg)
- [packages/langchain/README.md](packages/langchain/README.md)
- [packages/langchain/src/__snapshots__/langgraph-hitl-request-1.json](packages/langchain/src/__snapshots__/langgraph-hitl-request-1.json)
- [packages/langchain/src/__snapshots__/langgraph-hitl-request-2.json](packages/langchain/src/__snapshots__/langgraph-hitl-request-2.json)
- [packages/langchain/src/__snapshots__/react-agent-tool-calling.json](packages/langchain/src/__snapshots__/react-agent-tool-calling.json)
- [packages/langchain/src/adapter.test-d.ts](packages/langchain/src/adapter.test-d.ts)
- [packages/langchain/src/adapter.test.ts](packages/langchain/src/adapter.test.ts)
- [packages/langchain/src/adapter.ts](packages/langchain/src/adapter.ts)
- [packages/langchain/src/index.ts](packages/langchain/src/index.ts)
- [packages/langchain/src/stream-callbacks.ts](packages/langchain/src/stream-callbacks.ts)
- [packages/langchain/src/types.ts](packages/langchain/src/types.ts)
- [packages/langchain/src/utils.test.ts](packages/langchain/src/utils.test.ts)
- [packages/langchain/src/utils.ts](packages/langchain/src/utils.ts)
- [packages/parallel/README.md](packages/parallel/README.md)
- [packages/parallel/src/__fixtures__/decisions.json](packages/parallel/src/__fixtures__/decisions.json)
- [packages/parallel/src/index.ts](packages/parallel/src/index.ts)
- [packages/parallel/src/parallel-decision-api.ts](packages/parallel/src/parallel-decision-api.ts)
- [tsconfig.json](tsconfig.json)
- [turbo.json](turbo.json)

</details>



This page details example applications and integrations that showcase production-ready features for AI-powered applications in the AI SDK monorepo. These include advanced observability (OpenTelemetry, Sentry, Langfuse), rate limiting, bot protection, FastAPI integration, LangChain/LangGraph interoperability, Model Context Protocol (MCP) clients, and the `@example/ai-functions` script gallery.

---

## 1. Observability and Telemetry Architecture

Production monitoring in the AI SDK is driven by OpenTelemetry (OTEL) integration, allowing deep tracing of `streamText()`, `generateText()`, and tool execution lifecycles. The `@ai-sdk/otel` package and third-party exporters (such as Sentry and Langfuse via `@langfuse/otel`) hook into the core telemetry registration layer to emit standardized spans for token consumption, latency, and step transitions.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_REQ["UserChatRequest"]
    end
    
    subgraph "CodeEntitySpace"
        ST["streamText()"]
        REG["TelemetryIntegrationRegistry"]
        OTEL_NODE["@opentelemetry/sdk-node"]
        LANGFUSE["@langfuse/otel"]
    end
    
    NL_REQ --> ST
    ST --> REG
    REG --> OTEL_NODE
    OTEL_NODE --> LANGFUSE
```

Sources: [examples/ai-functions/package.json:57-93]()

### Implementation Details

- **OpenTelemetry SDK Node**: Configured using `@opentelemetry/sdk-node` and `@opentelemetry/sdk-trace-node` to capture runtime spans associated with AI SDK operations [examples/ai-functions/package.json:88-93]().
- **Langfuse OTEL Integration**: Utilizes `@langfuse/otel` exporter to forward OpenTelemetry traces from AI SDK operations into Langfuse monitoring dashboards [examples/ai-functions/package.json:86-87]().
- **Sentry Integration**: Sentry receives telemetry via OpenTelemetry SDK exporters or direct SDK instrumentation for error tracking.

Sources: [examples/ai-functions/package.json:57-93]()

---

## 2. Rate Limiting and Bot Protection

Securing AI endpoints from abuse and controlling token consumption are critical in production environments.

- **Rate Limiting**: Implemented using `@upstash/ratelimit` combined with Redis or `@vercel/kv` backends to enforce request quotas based on user identifiers or IP addresses.
- **Bot Protection**: Integrates Kasada bot detection scripts and Vercel Edge Functions to intercept automated or malicious traffic before requests hit expensive LLM routes.

Sources: [turbo.json:1-80]()

---

## 3. Python FastAPI Integration

While the AI SDK provides native server examples for Node.js frameworks (Express, Fastify, Hono, NestJS), Python FastAPI backends can be implemented by mirroring the SDK's HTTP API usage. FastAPI async endpoints accept JSON payloads containing message histories and stream chunked responses back to clients using standard Server-Sent Events (SSE).

Sources: [examples/mcp/package.json:39-48]()

---

## 4. LangChain and LangGraph Interoperability

The AI SDK supports robust interoperability with LangChain and LangGraph ecosystems through the `@ai-sdk/langchain` adapter package, enabling seamless translation between UI message streams and LangChain message types (`BaseMessage`) [packages/langchain/README.md:1-12]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UI_CHAT["ChatUIStream"]
    end
    
    subgraph "CodeEntitySpace"
        UI["UIMessage[]"]
        CONV["convertToModelMessages()"]
        ADAP["toBaseMessages()"]
        BASE["BaseMessage[]"]
        GRAPH["ChatOpenAI.invoke()"]
    end
    
    UI_CHAT --> UI
    UI --> CONV
    CONV --> ADAP
    ADAP --> BASE
    BASE --> GRAPH
```

Sources: [packages/langchain/src/adapter.ts:68-73](), [packages/langchain/README.md:14-29]()

### Message Transformation and Event Streaming

- **`toBaseMessages()`**: Converts AI SDK `UIMessage[]` arrays into LangChain `BaseMessage[]` objects via `convertToModelMessages()` [packages/langchain/src/adapter.ts:68-73]().
- **`toUIMessageStream()`**: Converts LangGraph and model streams into AI SDK `UIMessageChunk` formats, supporting custom lifecycle options (`sendStart`, `sendFinish`) [packages/langchain/src/adapter.ts:31-47](), [packages/langchain/src/adapter.test.ts:118-128]().
- **`parseLangGraphEvent()`**: Parses raw LangGraph event tuples into `[namespace, type, data]` structures [packages/langchain/src/utils.ts:40-46]().
- **`LangGraphEventState`**: Tracks message seen states, message namespaces, and step progress during graph execution [packages/langchain/src/types.ts:12-51]().

Sources: [packages/langchain/src/adapter.ts:1-116](), [packages/langchain/src/utils.ts:1-58](), [packages/langchain/src/types.ts:12-51]()

---

## 5. Model Context Protocol (MCP) Clients and Servers

The Model Context Protocol (`@ai-sdk/mcp`) enables interoperable agent tooling via networked MCP servers supporting multiple transports like standard IO streams, Server-Sent Events (SSE), and HTTP.

```mermaid
graph TD
    subgraph "ClientApp [examples/mcp]"
        CLI["client:sse / client:http"]
        MCP_SDK["@ai-sdk/mcp"]
    end
    
    subgraph "TransportLayer"
        SSE["src/sse/server.ts"]
        HTTP["src/http/server.ts"]
        AUTH["src/mcp-with-auth/server.ts"]
    end
    
    subgraph "ServerRuntime [@modelcontextprotocol/server]"
        SRV["MCPServerInstance"]
        TOOLS["ToolRegistry"]
    end
    
    CLI -->|"initializes"| MCP_SDK
    MCP_SDK -->|"connects via transport"| SSE
    MCP_SDK -->|"connects via transport"| HTTP
    MCP_SDK -->|"authenticates via"| AUTH
    SSE -->|"routes requests"| SRV
    HTTP -->|"routes requests"| SRV
    AUTH -->|"validates tokens"| SRV
    SRV -->|"executes"| TOOLS
```

Sources: [examples/mcp/package.json:1-38]()

### MCP Features

- **Bearer Token Authentication**: Validates custom headers and auth tokens in server routes [examples/mcp/package.json:14-15]()
- **Multi-Transport Support**: Includes working server/client scripts for SSE, HTTP, stdio, and custom transports [examples/mcp/package.json:6-36]()
- **Prompt and Resource Metadata**: Exposes MCP prompts, resources, and tool annotations through standardized interfaces [examples/mcp/package.json:16-32]()

Sources: [examples/mcp/package.json:1-56]()

---

## 6. The `ai-functions` Script Gallery

The `examples/ai-functions` package showcases a comprehensive script gallery demonstrating integrations across nearly every AI SDK provider and extension package.

### Ecosystem Coverage

- **Provider Integrations**: Scripts covering OpenAI, Anthropic, Google, DeepSeek, Mistral, Cohere, Azure, and more [examples/ai-functions/package.json:7-81]()
- **Sandbox Environments**: Sandboxed code execution scripts utilizing `@ai-sdk/sandbox-vercel` and `@ai-sdk/sandbox-just-bash` [examples/ai-functions/package.json:69-70]()
- **Schema Validation**: Demonstrates schema conversion and type safety using Zod, Valibot, ArkType, and Effect [examples/ai-functions/package.json:94-112]()

Sources: [examples/ai-functions/package.json:1-115]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1.support_request.yml](.github/ISSUE_TEMPLATE/1.support_request.yml)
- [.github/ISSUE_TEMPLATE/2.community_feedback.yml](.github/ISSUE_TEMPLATE/2.community_feedback.yml)
- [.github/actions/notify-released/action.yml](.github/actions/notify-released/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/notify-released/index.mjs](.github/scripts/notify-released/index.mjs)
- [.github/scripts/notify-released/notify-snapshot.mjs](.github/scripts/notify-released/notify-snapshot.mjs)
- [.github/scripts/notify-released/notify-snapshot.test.mjs](.github/scripts/notify-released/notify-snapshot.test.mjs)
- [.github/scripts/notify-released/package.json](.github/scripts/notify-released/package.json)
- [.github/workflows/actions/verify-changesets/index.js](.github/workflows/actions/verify-changesets/index.js)
- [.github/workflows/actions/verify-changesets/package.json](.github/workflows/actions/verify-changesets/package.json)
- [.github/workflows/actions/verify-changesets/test.js](.github/workflows/actions/verify-changesets/test.js)
- [.github/workflows/ai-provider-api-changes.yml](.github/workflows/ai-provider-api-changes.yml)
- [.github/workflows/ai-provider-models.yml](.github/workflows/ai-provider-models.yml)
- [.github/workflows/assign-team-pull-request.yml](.github/workflows/assign-team-pull-request.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-notifications.yml](.github/workflows/release-notifications.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/slack-team-review-notification.yml](.github/workflows/slack-team-review-notification.yml)
- [.github/workflows/slack-workflow-failure-notification.yml](.github/workflows/slack-workflow-failure-notification.yml)
- [.github/workflows/update-model-settings.yml](.github/workflows/update-model-settings.yml)
- [.github/workflows/verify-changesets.yml](.github/workflows/verify-changesets.yml)
- [.husky/.gitignore](.husky/.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [contributing/codemods.md](contributing/codemods.md)
- [package.json](package.json)
- [skills/add-function-examples/SKILL.md](skills/add-function-examples/SKILL.md)
- [skills/add-provider-package/SKILL.md](skills/add-provider-package/SKILL.md)
- [skills/capture-api-response-test-fixture/SKILL.md](skills/capture-api-response-test-fixture/SKILL.md)
- [skills/develop-ai-functions-example/SKILL.md](skills/develop-ai-functions-example/SKILL.md)
- [skills/list-npm-package-content/SKILL.md](skills/list-npm-package-content/SKILL.md)
- [skills/list-npm-package-content/scripts/list-package-files.sh](skills/list-npm-package-content/scripts/list-package-files.sh)
- [tools/worktree-setup.sh](tools/worktree-setup.sh)

</details>



This document provides a high-level guide for contributors to the AI SDK repository, covering the monorepo development environment, build infrastructure, testing workflows, release processes, and documentation site. For details on any of these sub-topics, please refer to the dedicated child pages.

For information about the overall architecture and package structure, see [Architecture and Design Principles](#1.1) and [Package Structure and Organization](#1.2). For example applications demonstrating SDK usage, see [Examples and Getting Started](#6).

---

## Monorepo Structure and Workspace Management

The AI SDK uses a **pnpm workspace-based monorepo** configured via `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-5]() and orchestrated by **Turborepo** [package.json:5-11](). The repository includes over 20 SDK packages in the `packages/` directory, numerous example applications under `examples/`, shared internal tools in `tools/`, and agentic automation scripts in `skills/`.

Packages use the `workspace:*` protocol to declare dependencies on local packages, enabling efficient development linking and seamless transition to published versions during releases.

### Workspace Architecture Illustration

```mermaid
graph TD
    ROOT["ai/ repository root"]

    ROOT --> PACKAGES["packages/**"]
    ROOT --> EXAMPLES["examples/**"]
    ROOT --> TOOLS["tools/**"]
    ROOT --> CONTENT["content/**"]

    PACKAGES --> CORE["ai<br/>Core SDK"]
    PACKAGES --> PROVIDER_PKG["@ai-sdk/provider<br/>Provider Interfaces"]
    PACKAGES --> PROVIDER_UTILS["@ai-sdk/provider-utils<br/>Shared Utilities"]

    PACKAGES --> PROVIDERS_GROUP["Provider Packages"]
    PROVIDERS_GROUP --> OPENAI["@ai-sdk/openai"]
    PROVIDERS_GROUP --> ANTHROPIC["@ai-sdk/anthropic"]
    PROVIDERS_GROUP --> GOOGLE["@ai-sdk/google"]
    PROVIDERS_GROUP --> BEDROCK["@ai-sdk/amazon-bedrock"]

    PACKAGES --> UI_GROUP["UI Framework Packages"]
    UI_GROUP --> REACT["@ai-sdk/react"]
    UI_GROUP --> VUE["@ai-sdk/vue"]
    UI_GROUP --> SVELTE["@ai-sdk/svelte"]

    EXAMPLES --> FUNCTIONS["ai-functions"]
    EXAMPLES --> NEXT_EXAMPLES["next-openai"]

    TOOLS --> TSCONFIG["@vercel/ai-tsconfig"]
```

Sources: [AGENTS.md:13-31](), [package.json:1-74](), [pnpm-workspace.yaml:1-5](), [AGENTS.md:32-38](), [package.json:42]()

For detailed information, see [Monorepo Structure and Workspace Management](#7.1).

---

## Environment Setup and Development Workflow

### Prerequisites

- **Node.js**: Supported versions 22.13+, 24, or 26; v22.13 recommended during development [package.json:59](), [AGENTS.md:44]().
- **pnpm**: Version 11+ for workspace management and package installs [package.json:73](), [CONTRIBUTING.md:67]().
- **Git**: For version control and code submission, including signed commits [CONTRIBUTING.md:112-113](), [.github/pull_request_template.md:49]().

### Local Setup

To prepare your development environment:

```bash
# Install dependencies and setup Git hooks (via Husky)
pnpm install

# Build all packages in the monorepo using Turborepo
pnpm build

# Run all unit and integration tests (excluding examples)
pnpm test
```

### Working with Git Worktrees

For parallel branch development using git worktrees, run:

```bash
pnpm worktree:setup
```

This automates symlinking `.env` files from the main workspace and ensures necessary dependencies are installed in each worktree [package.json:29](), [CONTRIBUTING.md:71-75]().

Sources: [CONTRIBUTING.md:58-70](), [AGENTS.md:40-68](), [package.json:4-30]()

---

## Build, Test, and Quality Infrastructure

The project utilizes modern tools for building, testing, and ensuring quality:

- **Build**: `tsup` and `tsdown` bundle packages.
- **Testing**: `vitest` runs unit, node, and edge runtime tests alongside `@ai-sdk/test-server` and `__fixtures__`.
- **Linting/Formatting**: `ultracite` combines `oxlint` (linter) and `oxfmt` (formatter) [package.json:23-56](), [AGENTS.md:120-136]().

### Quality Pipeline Overview

```mermaid
graph TD
    PRECOMMIT["git commit"] --> HUSKY["Husky Git Hook"]
    HUSKY --> LINTSTAGED["lint-staged"]
    LINTSTAGED --> FIX["pnpm fix (ultracite fix)"]

    CI["CI Workflow"] --> CHECK["pnpm check (ultracite check)"]
    CHECK --> TYPECHECK["pnpm type-check:full"]
    TYPECHECK --> TEST["pnpm test"]
    TEST --> BUILD["pnpm build:packages"]
```

This pipeline ensures code style and typing consistency before and during continuous integration.

For full details, see [Build, Test, and Quality Infrastructure](#7.2).

Sources: [package.json:23-35](), [AGENTS.md:120-136](), [CONTRIBUTING.md:92-97]()

---

## Release Process and Version Management

Releases are managed via the `@changesets/cli` system, complemented by automated GitHub Actions workflows that run on `main` and `release-v*` branches to version, build, and publish packages [package.json:37](), [.github/workflows/release.yml:1-137]().

### High-Level Release Flow

```mermaid
graph TD
    PUSH["Push to main branch and .changeset files"] --> RELEASE_WF["Release GitHub Actions Workflow"]
    RELEASE_WF --> VERSION["Run pnpm ci:version"]
    VERSION --> PR["Create Release Pull Request"]
    PR --"Merge PR" --> PUBLISH["Publish packages with pnpm ci:release"]
    PUBLISH --> NPM["Packages published to npm registry"]
    PUBLISH --> PROVENANCE["Attach SLSA provenance to GitHub Releases"]
```

Backporting patches is supported via a dedicated GitHub Actions workflow triggered by PR labels or merge events [.github/workflows/backport.yml:1-183]().

For full release and versioning details, see [Release Process and Version Management](#7.3).

Sources: [package.json:20-21](), [.github/workflows/release.yml:60-137](), [.github/workflows/backport.yml:1-183]()

---

## Migration Guides

This repository contains migration guides and tools to help upgrade major SDK versions, including breaking changes in provider specifications and deprecated APIs. The `@ai-sdk/codemod` package provides automated transformations to simplify migrations.

For comprehensive upgrade instructions and codemod usage, see [Migration Guides](#7.4).

Sources: [AGENTS.md:26]()

---

## Documentation Site and Content Authoring

The AI SDK documentation is hosted as a Next.js application in the `apps/docs` directory, built on `fumadocs` and `geistdocs` frameworks. It draws from a rich content tree in `content/` including guides, cookbooks, provider docs, and tools registries.

The tooling also generates auxiliary files like `llms.txt` for language model registry and stores architecture and ADR notes to document design decisions.

For authoring workflow, site building, and content structure, see [Documentation Site and Content Authoring](#7.5).

Sources: [.github/workflows/ci.yml:128-192](), [AGENTS.md:28]()

---

# Supplementary Diagrams Bridging Natural Language Concepts to Code Structure

### Diagram 1: Natural Language Concepts Map to Core Code Entities

```mermaid
graph LR
    NL_Generation["Text Generation (generateText/streamText)"]
    NL_StructuredOutput["Structured Output (generateObject/streamObject)"]
    NL_ToolCalling["Tool Calling (ToolLoopAgent, createAgentUIStream)"]
    NL_MessageProcessing["Message Processing (UIMessage, convertToModelMessages)"]
    NL_Middleware["Middleware System (wrapLanguageModel, simulateStreamingMiddleware)"]

    NL_Generation -->|Implemented in| AI_Core["`packages/ai/src/generate.ts`"]
    NL_StructuredOutput -->|Implemented in| AI_Core_Output["`packages/ai/src/output.ts`"]
    NL_ToolCalling -->|Implemented in| AI_Core_Tools["`packages/ai/src/tools.ts`"]
    NL_MessageProcessing -->|Implemented in| AI_Core_Message["`packages/ai/src/message.ts`"]
    NL_Middleware -->|Implemented in| AI_Core_Middleware["`packages/ai/src/middleware.ts`"]
```

Sources: [AGENTS.md:97-109]()

### Diagram 2: Development Workflow from Contributor Actions to Automated Processes

```mermaid
flowchart TD
    Dev_Start["Contributor clones repo and sets up environment"]
    Code_Change["Makes code changes in packages/ or examples/"]
    PreCommit["Pre-commit hook via Husky triggers lint-staged runs"]
    Dev_Test["Runs `pnpm test` and builds locally"]
    PR_Submit["Submits pull request with a changeset (`pnpm changeset` command)"]
    CI_Check["GitHub Actions CI runs lint, type-check, test, build"]
    Review_Merge["Maintainers review and merge PR"]
    Release_Run["Release workflow triggers version bump and publish"]
    Backport["Backport workflow handles patches to release branches"]

    Dev_Start --> Code_Change --> PreCommit --> Dev_Test --> PR_Submit --> CI_Check --> Review_Merge --> Release_Run --> Backport
```

Sources: [CONTRIBUTING.md:58-100](), [.github/workflows/ci.yml:1-127](), [.github/workflows/release.yml:1-68]()

---

This page introduces the main development and contribution pathways to the AI SDK monorepo. For deep dives into each topic, use the links to child pages below:

- [Monorepo Structure and Workspace Management](#7.1)  
- [Build, Test, and Quality Infrastructure](#7.2)  
- [Release Process and Version Management](#7.3)  
- [Migration Guides](#7.4)  
- [Documentation Site and Content Authoring](#7.5)  

Sources: [CONTRIBUTING.md:1-105](), [AGENTS.md:13-152](), [package.json:1-74](), [.github/workflows/ci.yml:1-202](), [.github/workflows/release.yml:1-137](), [.github/workflows/backport.yml:1-183](), [.github/workflows/verify-changesets.yml:1-56](), [pnpm-workspace.yaml:1-39]()

---

# Page: Monorepo Structure and Workspace Management

# Monorepo Structure and Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1.support_request.yml](.github/ISSUE_TEMPLATE/1.support_request.yml)
- [.github/ISSUE_TEMPLATE/2.community_feedback.yml](.github/ISSUE_TEMPLATE/2.community_feedback.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.husky/.gitignore](.husky/.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [content/providers/01-ai-sdk-providers/230-parallel.mdx](content/providers/01-ai-sdk-providers/230-parallel.mdx)
- [contributing/codemods.md](contributing/codemods.md)
- [examples/ai-functions/.env.example](examples/ai-functions/.env.example)
- [examples/ai-functions/package.json](examples/ai-functions/package.json)
- [examples/ai-functions/src/decide/parallel/basic.ts](examples/ai-functions/src/decide/parallel/basic.ts)
- [examples/ai-functions/src/embed-many/openai/compatible-togetherai.ts](examples/ai-functions/src/embed-many/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/embed/openai/compatible-togetherai.ts](examples/ai-functions/src/embed/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai-output-object.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai-output-object.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai-tool-call.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai-tool-call.ts)
- [examples/ai-functions/src/generate-text/openai/compatible-togetherai.ts](examples/ai-functions/src/generate-text/openai/compatible-togetherai.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai-output-object.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai-output-object.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai-tool-call.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai-tool-call.ts)
- [examples/ai-functions/src/stream-text/openai/compatible-togetherai.ts](examples/ai-functions/src/stream-text/openai/compatible-togetherai.ts)
- [examples/ai-functions/tsconfig.json](examples/ai-functions/tsconfig.json)
- [packages/parallel/README.md](packages/parallel/README.md)
- [packages/parallel/src/__fixtures__/decisions.json](packages/parallel/src/__fixtures__/decisions.json)
- [packages/parallel/src/index.ts](packages/parallel/src/index.ts)
- [packages/parallel/src/parallel-decision-api.ts](packages/parallel/src/parallel-decision-api.ts)
- [skills/add-function-examples/SKILL.md](skills/add-function-examples/SKILL.md)
- [skills/add-provider-package/SKILL.md](skills/add-provider-package/SKILL.md)
- [skills/capture-api-response-test-fixture/SKILL.md](skills/capture-api-response-test-fixture/SKILL.md)
- [skills/develop-ai-functions-example/SKILL.md](skills/develop-ai-functions-example/SKILL.md)
- [skills/list-npm-package-content/SKILL.md](skills/list-npm-package-content/SKILL.md)
- [skills/list-npm-package-content/scripts/list-package-files.sh](skills/list-npm-package-content/scripts/list-package-files.sh)
- [tools/analyze-downloads/package.json](tools/analyze-downloads/package.json)
- [tools/analyze-downloads/src/analyze-market.ts](tools/analyze-downloads/src/analyze-market.ts)
- [tools/analyze-downloads/src/analyze-providers.ts](tools/analyze-downloads/src/analyze-providers.ts)
- [tools/analyze-downloads/src/analyze-ui-frameworks.ts](tools/analyze-downloads/src/analyze-ui-frameworks.ts)
- [tools/analyze-downloads/src/analyze-versions.ts](tools/analyze-downloads/src/analyze-versions.ts)
- [tools/generate-llms-txt/package.json](tools/generate-llms-txt/package.json)
- [tools/generate-llms-txt/src/generate-llms-txt.ts](tools/generate-llms-txt/src/generate-llms-txt.ts)
- [tools/worktree-setup.sh](tools/worktree-setup.sh)
- [tsconfig.json](tsconfig.json)
- [turbo.json](turbo.json)

</details>



This page explains the organization and management of the `vercel/ai` monorepo. It covers pnpm workspace configuration, how internal dependencies use the `workspace:*` specifier, key package conventions in `package.json` files, Turborepo orchestration for task execution, TypeScript project references, and the purpose of the `skills/` and `tools/` directories for agentic development automation.

Sources: [package.json:1-74](), [pnpm-workspace.yaml:1-7](), [examples/ai-functions/package.json:1-125](), [tsconfig.json:1-266](), [turbo.json:1-117](), [AGENTS.md:1-38](), [CONTRIBUTING.md:63-76]()

---

## Repository Layout and Workspace Configuration

The repository is structured as a pnpm workspace that groups development packages, tooling, examples, apps, and agentic development skills [AGENTS.md:13-31](). 

| Directory | Description |
| --- | --- |
| `packages/` | Publishable SDK packages such as the core `ai` package (`packages/ai`), provider interface specifications (`packages/provider`), shared provider utilities (`packages/provider-utils`), AI providers (`packages/openai`, etc.), and UI framework integrations (`packages/react`, etc.) [AGENTS.md:17-31](). |
| `tools/` | Internal developer tooling, memory benchmarkers, download analyzers (`tools/analyze-downloads`), and consistency checkers [AGENTS.md:30](), [tools/analyze-downloads/src/analyze-providers.ts:1-42](). |
| `examples/` | Example projects demonstrating SDK and provider functionality (e.g., `examples/ai-functions`) [AGENTS.md:27](), [examples/ai-functions/package.json:1-125](). |
| `skills/` | Agentic development automation scripts and instructions, such as `skills/develop-ai-functions-example/SKILL.md` [skills/develop-ai-functions-example/SKILL.md:1-6](). |
| `content/` | MDX documentation source files for the website docs [AGENTS.md:28](). |

Development requires pnpm v11+ and Node.js v22.13, v24, or v26 [CONTRIBUTING.md:63-64](). The monorepo uses Turborepo (`turbo.json`) to orchestrate task execution and TypeScript project references (`tsconfig.json`) for incremental compilation [turbo.json:1-117](), [tsconfig.json:1-266]().

Sources: [AGENTS.md:13-31](), [CONTRIBUTING.md:63-64](), [turbo.json:1-117](), [tsconfig.json:1-266]()

---

## Workspace Package Topology and `workspace:*` Dependencies

Internal dependencies between packages and examples use the special `workspace:*` or `workspace:^` specifier in `package.json` [examples/ai-functions/package.json:1-82](). This instructs pnpm to symlink the local version during development and replace it with the released version number upon publishing.

For example, `examples/ai-functions/package.json` depends on `@ai-sdk/openai`, `ai`, and `@ai-sdk/provider-utils` using `workspace:*` [examples/ai-functions/package.json:1-82]().

```mermaid
---
title: "Workspace Package Topology"
---
flowchart TD
    AI["packages/ai (ai)"]
    PROV["packages/provider (@ai-sdk/provider)"]
    UTILS["packages/provider-utils (@ai-sdk/provider-utils)"]
    OAI["packages/openai (@ai-sdk/openai)"]
    ANT["packages/anthropic (@ai-sdk/anthropic)"]
    EX["examples/ai-functions (@example/ai-functions)"]

    OAI -->|"workspace:*"| UTILS
    ANT -->|"workspace:*"| UTILS
    AI -->|"workspace:*"| UTILS
    UTILS -->|"workspace:*"| PROV
    EX -->|"workspace:*"| AI
    EX -->|"workspace:*"| OAI
    EX -->|"workspace:*"| ANT
```

Sources: [AGENTS.md:32-38](), [examples/ai-functions/package.json:1-82]()

---

## Package Structure and TypeScript References

Each package and tooling folder is configured as an independent TypeScript project with explicit project references registered in the root `tsconfig.json` [tsconfig.json:1-266](). This enables strict module boundaries and incremental compilation via `tsc --build` [AGENTS.md:66]().

### Package Conventions
- Packages declare `"type": "module"` to opt into ESM semantics [examples/ai-functions/package.json:5]().
- Entry points are specified via `"main"` and `"types"` pointing to compiled `dist/` outputs [turbo.json:72-79]().
- The `"sideEffects": false` flag enables tree-shaking by bundlers.

Sources: [tsconfig.json:1-266](), [turbo.json:72-79](), [examples/ai-functions/package.json:1-5]()

---

## Turborepo Task Orchestration

Turborepo (`turbo.json`) manages task execution dependencies, caching, and environment variables across the workspace [turbo.json:1-117]().

Key characteristics:
- The `build` task depends on upstream package builds via `"dependsOn": ["^build"]` [turbo.json:5-6]().
- It exposes environment variables like `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `VERCEL_OIDC_TOKEN` during build/test [turbo.json:7-71]().
- Output paths (`dist/**`, `.next/**`, `.nuxt/**`, `.svelte-kit/**`) are cached [turbo.json:72-79]().
- Tasks like `test`, `type-check`, `publint`, and `clean` are orchestrated with specific dependency hooks [turbo.json:81-116]().

```mermaid
---
title: "Turborepo Task Orchestration Pipeline"
---
sequenceDiagram
    participant T as "Turbo (turbo.json)"
    participant P as "pnpm Workspace (pnpm-workspace.yaml)"
    participant TS as "TypeScript Project References (tsconfig.json)"
    participant B as "Build Orchestrator (tsup, vitest)"

    T->>P: "Executes pnpm lifecycle scripts (e.g. pnpm build)"
    P->>TS: "Resolves project references defined in root tsconfig.json"
    TS->>B: "Runs compile commands via tsup or test commands via vitest"
    B->>T: "Caches outputs (dist/, .next/, .svelte-kit/, etc.) as defined in turbo.json"
    T->>T: "Runs dependent tasks based on dependency graph (e.g. ^build)"
```

Sources: [turbo.json:1-117](), [tsconfig.json:1-266]()

---

## Development Automation: `skills/` and `tools/` Directories

The monorepo contains dedicated directories for developer automation:

### `skills/`
- Contains agentic development workflows, such as `skills/develop-ai-functions-example/SKILL.md`, defining usage constraints and file conventions for AI coding assistants [skills/develop-ai-functions-example/SKILL.md:1-48]().

### `tools/`
- Contains CLI tools and internal analysis utilities like `tools/analyze-downloads/src/analyze-providers.ts` for gathering npm download telemetry [tools/analyze-downloads/src/analyze-providers.ts:1-42]().

Sources: [skills/develop-ai-functions-example/SKILL.md:1-48](), [tools/analyze-downloads/src/analyze-providers.ts:1-42]()

---

## Summary Diagram: Natural Language Space to Code Entity Space Mapping

```mermaid
---
title: "Natural Language to Code Entity Space Mapping"
---
graph TD
    NL_AIProvider["NaturalLanguage: AI Provider"]
    NL_SDKPackage["NaturalLanguage: SDK Package"]
    NL_ExampleApp["NaturalLanguage: Example App"]
    NL_AgentSkill["NaturalLanguage: Agent Skill"]

    CE_ProviderPackage["CodeEntity: packages/@ai-sdk/openai"]
    CE_CorePackage["CodeEntity: packages/ai"]
    CE_ExampleAiFunctions["CodeEntity: examples/ai-functions"]
    CE_SkillDevelop["CodeEntity: skills/develop-ai-functions-example/SKILL.md"]
    CE_ToolsDir["CodeEntity: tools/analyze-downloads/"]

    NL_AIProvider --> CE_ProviderPackage
    NL_SDKPackage --> CE_CorePackage
    NL_ExampleApp --> CE_ExampleAiFunctions
    NL_AgentSkill --> CE_SkillDevelop
    NL_AgentSkill --> CE_ToolsDir
```

Sources: [AGENTS.md:17-31](), [skills/develop-ai-functions-example/SKILL.md:1-15](), [tools/analyze-downloads/src/analyze-providers.ts:1-10]()

---

# Page: Build, Test, and Quality Infrastructure

# Build, Test, and Quality Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/notify-released/action.yml](.github/actions/notify-released/action.yml)
- [.github/scripts/notify-released/index.mjs](.github/scripts/notify-released/index.mjs)
- [.github/scripts/notify-released/notify-snapshot.mjs](.github/scripts/notify-released/notify-snapshot.mjs)
- [.github/scripts/notify-released/notify-snapshot.test.mjs](.github/scripts/notify-released/notify-snapshot.test.mjs)
- [.github/scripts/notify-released/package.json](.github/scripts/notify-released/package.json)
- [.github/workflows/actions/verify-changesets/index.js](.github/workflows/actions/verify-changesets/index.js)
- [.github/workflows/actions/verify-changesets/package.json](.github/workflows/actions/verify-changesets/package.json)
- [.github/workflows/actions/verify-changesets/test.js](.github/workflows/actions/verify-changesets/test.js)
- [.github/workflows/ai-provider-api-changes.yml](.github/workflows/ai-provider-api-changes.yml)
- [.github/workflows/ai-provider-models.yml](.github/workflows/ai-provider-models.yml)
- [.github/workflows/assign-team-pull-request.yml](.github/workflows/assign-team-pull-request.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-notifications.yml](.github/workflows/release-notifications.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/slack-team-review-notification.yml](.github/workflows/slack-team-review-notification.yml)
- [.github/workflows/slack-workflow-failure-notification.yml](.github/workflows/slack-workflow-failure-notification.yml)
- [.github/workflows/update-model-settings.yml](.github/workflows/update-model-settings.yml)
- [.github/workflows/verify-changesets.yml](.github/workflows/verify-changesets.yml)
- [content/cookbook/01-next/122-caching-middleware.mdx](content/cookbook/01-next/122-caching-middleware.mdx)
- [content/docs/03-ai-sdk-core/55-testing.mdx](content/docs/03-ai-sdk-core/55-testing.mdx)
- [content/docs/06-advanced/04-caching.mdx](content/docs/06-advanced/04-caching.mdx)
- [content/docs/07-reference/01-ai-sdk-core/29-filter-active-tools.mdx](content/docs/07-reference/01-ai-sdk-core/29-filter-active-tools.mdx)
- [content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx](content/docs/07-reference/01-ai-sdk-core/60-wrap-language-model.mdx)
- [content/docs/07-reference/01-ai-sdk-core/index.mdx](content/docs/07-reference/01-ai-sdk-core/index.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-invalid-tool-input-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-invalid-tool-input-error.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/ai-tool-call-repair-error.mdx](content/docs/07-reference/05-ai-sdk-errors/ai-tool-call-repair-error.mdx)
- [content/docs/07-reference/05-ai-sdk-errors/index.mdx](content/docs/07-reference/05-ai-sdk-errors/index.mdx)
- [package.json](package.json)
- [packages/ai/src/error/index.ts](packages/ai/src/error/index.ts)
- [packages/ai/test/index.ts](packages/ai/test/index.ts)

</details>



This page documents the tooling, automated checks, and infrastructure used to build, test, lint, validate, and release every package in the `vercel/ai` monorepo. It covers monorepo task orchestration via Turbo [package.json:5](), package compilation and bundle-size monitoring (`tsup` and bundle verification scripts), testing with Vitest and `@ai-sdk/test-server`, quality gates (`ultracite`, `oxlint`, `oxfmt`, `konsistent`), and GitHub Actions workflows for CI/CD, changesets, and backporting.

---

## 1. Monorepo Build Orchestration and Workspace Configuration

The repository uses pnpm workspaces and [Turbo](https://turbo.build/) to orchestrate tasks across more than 20 SDK packages, documentation apps, tools, and examples [package.json:5](), [pnpm-workspace.yaml:1-5](). The root `package.json` defines lifecycle scripts that route through Turbo with explicit filtering and concurrency settings [package.json:4-30]().

| Root Script | Command | Purpose |
| --- | --- | --- |
| `pnpm build` | `turbo build --concurrency 16` | Full repository build including packages and examples [package.json:5]() |
| `pnpm build:packages` | `turbo build --filter=@ai-sdk/* --filter=ai` | Builds only core `ai` and provider packages [package.json:7]() |
| `pnpm test` | `turbo test --concurrency 16 --filter=!@example/*` | Executes unit and integration tests across packages [package.json:17]() |
| `pnpm check` | `ultracite check` | Runs fast oxlint-based linting and oxfmt formatting checks [package.json:24]() |
| `pnpm type-check` | `tsc --build` | Incremental TypeScript project reference compilation [package.json:14]() |

### Diagram: Monorepo Orchestration Pipeline

```mermaid
graph TD
    RootScript["pnpm build"] --> TurboOrchestrator["Turbo"]
    TurboOrchestrator --> PkgBuild["turbo build --filter=@ai-sdk/*"]
    TurboOrchestrator --> TestRunner["turbo test --filter=!@example/*"]
    TurboOrchestrator --> TypeChecker["tsc --build"]
    
    subgraph WorkspaceConfiguration
        WorkspaceYaml["pnpm-workspace.yaml"]
        RootPkg["package.json"]
    end

    WorkspaceYaml --> RootPkg
    RootPkg --> TurboOrchestrator
```

Sources: [package.json:4-30](), [pnpm-workspace.yaml:1-7]()

---

## 2. Package Compilation, Distribution, and Bundle-Size Checks

Individual packages compile TypeScript sources into optimized ESM artifacts via `tsup`. The compilation pipeline ensures performance and modular distribution across the monorepo workspace.

To guarantee that client-side bundles remain lightweight, the core `ai` package runs an automated bundle-size verification script using `esbuild` [packages/ai/scripts/check-bundle-size.ts:1-119]().

- **Bundle Constraints**: The verification script bundles `src/index.ts` for both Node and browser conditions and fails the build if the size exceeds `470 KB` (`LIMIT = 470 * 1024`) [packages/ai/scripts/check-bundle-size.ts:6-61]().
- **Metafile Export & Analysis**: It generates `node-meta.json` and `browser-meta.json` summaries into `dist-bundle-check/`, enabling investigation of bundle composition on bundle analysis tools [packages/ai/scripts/check-bundle-size.ts:15-58, 96]().
- **Publishing Validation**: The `publint` tool (invoked by `pnpm publint`) verifies package export accuracy, type correctness, and conditional import integrity before publishing packages [package.json:16]().

### Diagram: Bundle Size Verification Flow

```mermaid
flowchart LR
    IndexTs["packages/ai/src/index.ts"] --> Esbuild["esbuild"]
    
    subgraph BundleTargets
        NodeBuild["Node ESM Bundle"]
        BrowserBuild["Browser ESM Bundle"]
    end

    Esbuild --> NodeBuild
    Esbuild --> BrowserBuild
    
    NodeBuild --> StatCheck["statSync Size Check"]
    BrowserBuild --> StatCheck
    
    StatCheck --> LimitEval["Evaluate against 470KB Limit"]
```

Sources: [packages/ai/scripts/check-bundle-size.ts:1-119](), [package.json:16]()

---

## 3. Testing Infrastructure and Benchmarks

The codebase uses [Vitest](https://vitest.dev/) as the primary test runner and framework across all packages [package.json:61]().

- **Test Execution**: Tests are executed with `pnpm test`, running all unit and integration tests except within example packages [package.json:17](). The CI runs a filtered test suite with `pnpm test:ci` to exclude certain packages like examples, `ai`, and `@ai-sdk/codemod` for faster execution [package.json:19]().
- **Test Server and Fixtures**: Integration tests against AI providers rely on `@ai-sdk/test-server`, which mocks provider APIs and interaction flows. Static JSON fixtures used for predictable responses in tests reside in `__fixtures__` directories located alongside test files [.github/konsistent.json:67]().
- **Memory Benchmarking**: Memory usage under continuous workloads is analyzed with a dedicated benchmark tool: the script `tools/memory-benchmark/src/cli.mjs` can be run independently to profile memory consumption [package.json:8]().

### Diagram: Testing and Benchmark Entity Association

```mermaid
graph TD
    VitestRunner["Vitest Runner"] --> PkgTests["*.test.ts files"]
    PkgTests --> TestServer["@ai-sdk/test-server"]
    PkgTests --> Fixtures["__fixtures__/*.json"]
    
    subgraph BenchmarkTools
        MemoryCli["tools/memory-benchmark/src/cli.mjs"]
    end

    MemoryCli --> Containerfile["tools/memory-benchmark/Containerfile"]
```

Sources: [package.json:8, 17-19, 61](), [.github/konsistent.json:67]()

---

## 4. Quality Gates, Linting, and Type Checking

To enforce high code quality and consistency, the repository employs several tooling layers before code is merged or released:

- **Linting and Formatting**: The `ultracite` tool wraps around `oxlint` and `oxfmt` to run advanced linting and formatting checks [package.json:24-25, 50-51, 59](). It is executed on source files and integrated into git hooks via Husky and `lint-staged` to ensure staged files are formatted and linted before commits [package.json:12, 36-40]().
- **Konsistent Monorepo Validation**: The `konsistent` tool runs custom conventions to verify package structure, exports, and presence of required files per package type [package.json:31-33](). It includes checks for AI SDK provider packages to confirm proper exports and versioning under workspace packages [.github/konsistent.json:1-176]().
- **TypeScript Type Checking**: Full type-checking occurs via `tsc --build` commands across all referenced packages [package.json:14](). The `pnpm type-check:full` script also validates example applications alongside packages for type correctness [package.json:15]().
- **Git Hook Integration**: Husky manages git hooks like pre-commit that call `lint-staged` to run formatting and lint fixes instantly on changed files, preventing low-quality code from entering the repository [package.json:12, 36-40]().

### Diagram: Quality Gates Execution

```mermaid
graph TD
    CommitAction["git commit / PR push"] --> HuskyHook["Husky pre-commit"]
    HuskyHook --> LintStaged["lint-staged"]
    LintStaged --> UltraciteFix["ultracite fix"]
    
    subgraph CIQualityCheck
        CiCheck["pnpm run check"]
        KonsistentCheck["pnpm konsistent"]
        TypeCheck["pnpm run type-check:full"]
    end
    
    UltraciteFix --> CiCheck
    CiCheck --> KonsistentCheck
    KonsistentCheck --> TypeCheck
```

Sources: [package.json:12, 14-15, 24-25, 31-33, 36-40, 50-51, 59](), [.github/workflows/ci.yml:37-144](), [.github/konsistent.json:1-176]()

---

## 5. CI/CD Workflows, Changesets, and Automation

GitHub Actions workflows orchestrate continuous integration, verification, release, versioning, and backporting pipelines for the repository:

- **CI Pipeline**: The `.github/workflows/ci.yml` configures parallel jobs to run linting, code consistency, example builds (sharded by framework subset), TypeScript type checking, and documentation site validation [.github/workflows/ci.yml:1-199]().
- **Changesets for Versioning and Releases**: The repository uses `@changesets/cli` to manage changelogs, version bumps, and publishing workflows, triggered via `.github/workflows/release.yml` [package.json:9, 42](). This workflow supports both normal stable releases and snapshot beta releases with appropriate tagging [.github/workflows/release.yml:1-146]().
- **Backport Automation**: Backporting of bug fixes or features to previous release branches is automated with `.github/workflows/backport.yml`, which listens to PR merges labeled with `backport` and runs cherry-pick commands safely [.github/workflows/backport.yml:1-183]().
- **Model Settings Synchronization**: Weekly scheduled jobs regenerate and sync gateway model settings to keep provider model configurations up to date automatically [.github/workflows/update-model-settings.yml:1-177]().

### Diagram: CI/CD Pipeline & Automation

```mermaid
graph TD
    PRorPush["GitHub PR / Push Event"] --> CIWorkflow["CI Workflow"]
    CIWorkflow --> LintJob["Lint & Format"]
    CIWorkflow --> KonsistentJob["Code Consistency"]
    CIWorkflow --> ExamplesJob["Build Examples"]
    CIWorkflow --> TypeJob["TypeScript"]
    
    PRMerged["PR Merged with changesets"] --> ReleaseWorkflow["Release Workflow"]
    ReleaseWorkflow --> NpmPublish["Changeset Publish with Provenance"]

    CronSchedule["Weekday Schedule"] --> ModelSettings["Update Gateway Models"]
    ModelSettings --> GatewayFiles["packages/gateway/src/gateway-*-model-settings.ts"]
```

Sources: [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-146](), [.github/workflows/backport.yml:1-183](), [.github/workflows/verify-changesets.yml:1-57](), [.github/workflows/update-model-settings.yml:1-177](), [package.json:9, 42]()

---

## 6. Integration and Benchmark Tooling

Beyond basic test coverage, the repository includes specialized tooling for integration testing and benchmarking AI workloads:

- **Integration Test Server**: The package `@ai-sdk/test-server` provides a mock server framework to facilitate provider integration testing by simulating API responses and interactions, ensuring regression safety and repeatability [.github/konsistent.json:67]().
- **JSON Fixtures**: Stable input/output test cases and API responses are stored as versioned fixtures in `__fixtures__` folders adjacent to tests, enabling reliable and fast test runs without external network calls [.github/konsistent.json:67]().
- **Memory Benchmark CLI**: The script at `tools/memory-benchmark/src/cli.mjs` runs memory benchmarks simulating AI model interactions to measure and track usage over time across SDK versions [package.json:8]().

Sources: [package.json:8](), [.github/konsistent.json:67]()

---

# Summary

The `vercel/ai` repository’s build, test, and quality infrastructure is designed for robustness, scalability, and automation through:

- Turbo orchestration managing TypeScript compilation, linting, formatting, and tests across the monorepo [package.json:4-30]().
- Esbuild-based bundle size checks maintaining slim client-side package delivery [packages/ai/scripts/check-bundle-size.ts:1-119]().
- Vitest-powered test suites supported by a custom test server and JSON fixtures for broad coverage [package.json:61](), [.github/konsistent.json:67]().
- Quality gates using `ultracite`, `konsistent`, and type-checking to uphold code correctness and style [package.json:14, 24, 31]().
- GitHub Actions pipelines automating CI jobs, publishing releases with changesets, backports, and model updates [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-146](), [.github/workflows/backport.yml:1-183]().
- Dedicated tools and workflows for integration accuracy and performance benchmarking, maintaining SDK health [package.json:8]().

Sources: [package.json:4-30, 61](), [.github/workflows/ci.yml:1-199](), [.github/workflows/release.yml:1-146](), [.github/workflows/backport.yml:1-183](), [.github/konsistent.json:1-176](), [packages/ai/scripts/check-bundle-size.ts:1-119](), [package.json:8](), [package.json:14, 24, 31](), [.github/workflows/update-model-settings.yml:1-177]()

---

# Page: Release Process and Version Management

# Release Process and Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/notify-released/action.yml](.github/actions/notify-released/action.yml)
- [.github/scripts/notify-released/index.mjs](.github/scripts/notify-released/index.mjs)
- [.github/scripts/notify-released/notify-snapshot.mjs](.github/scripts/notify-released/notify-snapshot.mjs)
- [.github/scripts/notify-released/notify-snapshot.test.mjs](.github/scripts/notify-released/notify-snapshot.test.mjs)
- [.github/scripts/notify-released/package.json](.github/scripts/notify-released/package.json)
- [.github/workflows/actions/verify-changesets/index.js](.github/workflows/actions/verify-changesets/index.js)
- [.github/workflows/actions/verify-changesets/package.json](.github/workflows/actions/verify-changesets/package.json)
- [.github/workflows/actions/verify-changesets/test.js](.github/workflows/actions/verify-changesets/test.js)
- [.github/workflows/ai-provider-api-changes.yml](.github/workflows/ai-provider-api-changes.yml)
- [.github/workflows/ai-provider-models.yml](.github/workflows/ai-provider-models.yml)
- [.github/workflows/assign-team-pull-request.yml](.github/workflows/assign-team-pull-request.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-notifications.yml](.github/workflows/release-notifications.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/slack-team-review-notification.yml](.github/workflows/slack-team-review-notification.yml)
- [.github/workflows/slack-workflow-failure-notification.yml](.github/workflows/slack-workflow-failure-notification.yml)
- [.github/workflows/update-model-settings.yml](.github/workflows/update-model-settings.yml)
- [.github/workflows/verify-changesets.yml](.github/workflows/verify-changesets.yml)
- [architecture/provider-abstraction.md](architecture/provider-abstraction.md)
- [contributing/add-new-provider.md](contributing/add-new-provider.md)
- [contributing/naming-conventions.md](contributing/naming-conventions.md)
- [contributing/packages.md](contributing/packages.md)
- [contributing/pre-release-cycle.md](contributing/pre-release-cycle.md)
- [contributing/project-philosophies.md](contributing/project-philosophies.md)
- [contributing/provider-architecture.md](contributing/provider-architecture.md)
- [contributing/releases.md](contributing/releases.md)
- [examples/ai-functions/README.md](examples/ai-functions/README.md)
- [package.json](package.json)
- [packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.2.json](packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.2.json)
- [packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.error.json](packages/anthropic/src/__fixtures__/anthropic-web-fetch-tool.error.json)
- [skills/use-ai-sdk/SKILL.md](skills/use-ai-sdk/SKILL.md)

</details>



This page details the release engineering practices, automated versioning workflows, version synchronization across packages, CHANGELOG maintenance, backport procedures, and GitHub Actions CI/CD pipelines for the `vercel/ai` monorepo.

---

## Versioning Policy and Changesets Workflow

The monorepo uses [Changesets](https://github.com/changesets/action) (`@changesets/cli`) to manage automated versioning and changelog generation across workspaces [package.json:9,42](), [contributing/releases.md:3](). Unlike strict semantic versioning, the project employs a customized versioning convention:

| Bump Type | Usage Scenario |
|-----------|----------------|
| `patch` | **Default.** Used for both bug fixes and features [contributing/releases.md:8](). |
| `minor` | Reserved exclusively for "Marketing Releases" accompanied by a blog post and migration guide [.github/workflows/verify-changesets.yml:2-3](). |
| `major` | Reserved for breaking architectural changes or provider specification updates [contributing/releases.md:9](). |

Enforcement is handled by `.github/workflows/verify-changesets.yml` and `.github/workflows/actions/verify-changesets/index.js`, which inspects `.changeset/*.md` files and validates that public packages under `packages/*` are covered by a changeset entry [`.github/workflows/verify-changesets.yml:1-16]`, [.github/workflows/actions/verify-changesets/index.js:134-222]().

### Changesets Verification Workflow

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Developer & PR Space"]
        PR["PullRequestEvent with Code Changes"]
    end

    subgraph CodeEntitySpace["Verification Script Space"]
        V_JS["verifyChangesets() in index.js"]
        READ_CS["readChangeset() parses .changeset/*.md"]
        IS_CODE["isCodeFile() checks packages/"]
        VAL_BUMP["Verify allowed versionBumps"]
    end

    PR -->|Triggers workflow| V_JS
    V_JS -->|Inspects| READ_CS
    V_JS -->|Validates modified| IS_CODE
    READ_CS -->|Checks frontmatter| VAL_BUMP
    VAL_BUMP -->|Enforces patch/bypass label| PASS["Changeset Verification Passed"]
```

Sources: [.github/workflows/verify-changesets.yml:1-57](), [.github/workflows/actions/verify-changesets/index.js:1-222](), [contributing/releases.md:1-10]()

---

## Release Workflows

The repository uses GitHub Actions to automate versioning, building, and publishing npm packages [package.json:21](), [$.github/workflows/release.yml:1-147]().

### 1. Regular Releases

Triggered upon pushing to `main` or maintenance branches (`release-v*`) when changes occur within the `.changeset/` directory [$.github/workflows/release.yml:4-10]().

- **Version Bump & Lockfile Update:** Executed via `pnpm ci:version`, which invokes `changeset version`, runs `.github/scripts/cleanup-examples-changesets.mjs`, and reinstalls dependencies [package.json:22]() [$.github/workflows/release.yml:61]().
- **Build & Publish:** Executed via `pnpm ci:release`, cleaning the workspace, running Turborepo builds across packages (`npm run build:packages`), and executing `changeset publish` [package.json:7,21]() [$.github/workflows/release.yml:62]().
- **Provenance:** All packages publish with npm provenance enabled via `publishConfig.provenance: true` and OIDC trust bindings [contributing/releases.md:46-53]().

### 2. Snapshot Releases

For testing unreleased code or downstream PR integrations, maintainers manually dispatch the release workflow with `snapshot: true` [$.github/workflows/release.yml:11-16,101-137]() [contributing/releases.md:34-39]().
- Removes `.changeset/pre.json` if present [$.github/workflows/release.yml:106-108]().
- Invokes `changeset version --snapshot <short-sha>` [$.github/workflows/release.yml:110-112]().
- Publishes packages with the `--tag snapshot` flag [$.github/workflows/release.yml:124-126]().

### Release Pipeline Automation

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Release Execution Space"]
        DISPATCH["Workflow Dispatch / Push to main"]
    end

    subgraph CodeEntitySpace["CI Script & Actions Space"]
        REL_YML[".github/workflows/release.yml"]
        CI_VERSION["pnpm ci:version (Changeset version)"]
        CLEAN_SCRIPT["node .github/scripts/cleanup-examples-changesets.mjs"]
        CI_RELEASE["pnpm ci:release (Turborepo + Publish)"]
        PUB["changeset publish"]
    end

    DISPATCH --> REL_YML
    REL_YML -->|Normal Release| CI_VERSION
    CI_VERSION --> CLEAN_SCRIPT
    CLEAN_SCRIPT --> CI_RELEASE
    CI_RELEASE --> PUB
    PUB --> NPM["Published npm packages"]
```

Sources: [.github/workflows/release.yml:1-146](), [package.json:21-22](), [contributing/releases.md:11-41]()

---

## Pre-Release (Beta) Mode

Major pre-release cycles (such as beta or RC channels) use Changeset's pre-release tracking:

- **Entering Beta Mode:** `pnpm changeset pre enter beta` [contributing/releases.md:30]()
- **Exiting Beta Mode:** `pnpm changeset pre exit` [contributing/releases.md:31]()
- **State File:** `.changeset/pre.json` tracks the active pre-release state, ensuring version increments include appropriate beta tags.

Sources: [.github/workflows/release.yml:106-108](), [contributing/releases.md:24-33]()

---

## CHANGELOG Maintenance and Version Synchronization

Each workspace package manages its own `CHANGELOG.md` generated automatically by Changesets during versioning cycles.

- **Changelog Generation:** Changesets extracts commit messages from associated pull requests and aggregates them into package-level changelogs.
- **Version Synchronization:** Because packages in the monorepo (such as core `ai` and provider adapters like `@ai-sdk/openai`, `@ai-sdk/anthropic`, and `@ai-sdk/google`) share tightly coupled dependency contracts, `changeset version` synchronizes version adjustments across workspace boundaries.

Sources: [contributing/releases.md:1-23](), package.json files in `packages/*`

---

## Backport Workflow

Critical bug fixes and patches on `main` can be backported to older maintenance branches (e.g., `release-v6.0`) via the automated backport pipeline [$.github/workflows/backport.yml:1-13]() [contributing/releases.md:16-23]().

- **Trigger:** Adding the `backport` label to an already-merged pull request triggers `.github/workflows/backport.yml` [$.github/workflows/backport.yml:1-5]().
- **Safety Checks:** Verifies PR authorship and target branches. Fork PRs require manual invocation via `workflow_dispatch` due to security hardening [$.github/workflows/backport.yml:34-47,120-169]().

Sources: [.github/workflows/backport.yml:1-189](), [contributing/releases.md:16-23]()

---

## GitHub Actions CI/CD Pipelines

The repository utilizes multiple automated workflows to guarantee code quality, verify document structures, and orchestrate releases.

### Core CI Pipeline (`.github/workflows/ci.yml`)

Runs on pushes to `main` or `release-v*` branches and pull requests [$.github/workflows/ci.yml:1-10](). It consists of several parallel jobs:
- **`check`**: Runs `pnpm run check` (ultracite), documentation property table validation (`validate:docs`), model capability docs verification, and README checks [$.github/workflows/ci.yml:23-51]().
- **`konsistent`**: Executes codebase consistency rules via `pnpm konsistent` [$.github/workflows/ci.yml:52-77]().
- **`build-examples`**: Builds example applications in sharded Turborepo matrices [$.github/workflows/ci.yml:78-127]().
- **`types`**: Performs full TypeScript type checking (`pnpm run type-check:full`) [$.github/workflows/ci.yml:128-144]().
- **`docs-site`**: Conditionally tests documentation builds if documentation contents change [$.github/workflows/ci.yml:145-191]().

### Additional Quality and Maintenance Workflows
- **`update-model-settings.yml`**: Automatically regenerates gateway model settings (`packages/gateway/src/gateway-*-model-settings.ts`) via weekday cron schedules and opens maintenance PRs [$.github/workflows/update-model-settings.yml:1-42]().
- **`slack-workflow-failure-notification.yml`**: Dispatches alert payloads to Slack channels upon CI, release, or backport workflow failures [$.github/workflows/slack-workflow-failure-notification.yml:1-93]().

### CI Quality Gates Architecture

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["GitHub CI Pipeline Space"]
        TRIGGER["Push or Pull Request Event"]
    end

    subgraph CodeEntitySpace["CI Job and Script Space"]
        CI_YML[".github/workflows/ci.yml"]
        CHECK_JOB["check job (ultracite check)"]
        KONS_JOB["konsistent job (konsistent)"]
        BUILD_JOB["build-examples job (turbo build)"]
        TYPE_JOB["types job (tsc --build)"]
        DOCS_JOB["docs-site job (test:site)"]
    end

    TRIGGER --> CI_YML
    CI_YML --> CHECK_JOB
    CI_YML --> KONS_JOB
    CI_YML --> BUILD_JOB
    CI_YML --> TYPE_JOB
    CI_YML --> DOCS_JOB
```

Sources: [.github/workflows/ci.yml:1-214](), [.github/workflows/update-model-settings.yml:1-42](), [.github/workflows/slack-workflow-failure-notification.yml:1-92]()

---

# Page: Migration Guides

# Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/02-foundations/01-overview.mdx](content/docs/02-foundations/01-overview.mdx)
- [content/docs/03-ai-sdk-core/50-error-handling.mdx](content/docs/03-ai-sdk-core/50-error-handling.mdx)
- [content/docs/04-ai-sdk-ui/03-chatbot-message-persistence.mdx](content/docs/04-ai-sdk-ui/03-chatbot-message-persistence.mdx)
- [content/docs/04-ai-sdk-ui/03-chatbot-resume-streams.mdx](content/docs/04-ai-sdk-ui/03-chatbot-resume-streams.mdx)
- [content/docs/05-ai-sdk-rsc/01-overview.mdx](content/docs/05-ai-sdk-rsc/01-overview.mdx)
- [content/docs/06-advanced/02-stopping-streams.mdx](content/docs/06-advanced/02-stopping-streams.mdx)
- [content/docs/07-reference/01-ai-sdk-core/32-validate-ui-messages.mdx](content/docs/07-reference/01-ai-sdk-core/32-validate-ui-messages.mdx)
- [content/docs/07-reference/01-ai-sdk-core/33-safe-validate-ui-messages.mdx](content/docs/07-reference/01-ai-sdk-core/33-safe-validate-ui-messages.mdx)
- [content/docs/08-migration-guides/24-migration-guide-6-0.mdx](content/docs/08-migration-guides/24-migration-guide-6-0.mdx)
- [content/docs/08-migration-guides/25-migration-guide-5-0-data.mdx](content/docs/08-migration-guides/25-migration-guide-5-0-data.mdx)
- [content/docs/08-migration-guides/26-migration-guide-5-0.mdx](content/docs/08-migration-guides/26-migration-guide-5-0.mdx)
- [content/docs/08-migration-guides/index.mdx](content/docs/08-migration-guides/index.mdx)
- [content/docs/09-troubleshooting/12-typescript-performance-zod.mdx](content/docs/09-troubleshooting/12-typescript-performance-zod.mdx)
- [content/docs/09-troubleshooting/15-abort-breaks-resumable-streams.mdx](content/docs/09-troubleshooting/15-abort-breaks-resumable-streams.mdx)
- [content/docs/09-troubleshooting/15-stream-text-not-working.mdx](content/docs/09-troubleshooting/15-stream-text-not-working.mdx)
- [examples/ai-functions/src/ui-message/migrate-deprecated-raw-input.ts](examples/ai-functions/src/ui-message/migrate-deprecated-raw-input.ts)
- [packages/ai/src/ui/call-completion-api.test.ts](packages/ai/src/ui/call-completion-api.test.ts)
- [packages/ai/src/ui/call-completion-api.ts](packages/ai/src/ui/call-completion-api.ts)
- [packages/ai/src/ui/http-chat-transport.test.ts](packages/ai/src/ui/http-chat-transport.test.ts)
- [packages/ai/src/ui/http-chat-transport.ts](packages/ai/src/ui/http-chat-transport.ts)
- [packages/codemod/CHANGELOG.md](packages/codemod/CHANGELOG.md)
- [packages/codemod/README.md](packages/codemod/README.md)
- [packages/codemod/package.json](packages/codemod/package.json)
- [packages/codemod/scripts/generate-readme.ts](packages/codemod/scripts/generate-readme.ts)
- [packages/codemod/src/bin/codemod.ts](packages/codemod/src/bin/codemod.ts)
- [packages/codemod/src/codemods/lib/add-await-fn.ts](packages/codemod/src/codemods/lib/add-await-fn.ts)
- [packages/codemod/src/codemods/v6/add-await-converttomodelmessages.ts](packages/codemod/src/codemods/v6/add-await-converttomodelmessages.ts)
- [packages/codemod/src/codemods/v6/rename-mock-v2-to-v3.ts](packages/codemod/src/codemods/v6/rename-mock-v2-to-v3.ts)
- [packages/codemod/src/codemods/v6/rename-text-embedding-to-embedding.ts](packages/codemod/src/codemods/v6/rename-text-embedding-to-embedding.ts)
- [packages/codemod/src/lib/transform.ts](packages/codemod/src/lib/transform.ts)
- [packages/codemod/src/lib/upgrade.ts](packages/codemod/src/lib/upgrade.ts)
- [packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-alias.input.ts](packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-alias.input.ts)
- [packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-alias.output.ts](packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-alias.output.ts)
- [packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-not-ai.input.ts](packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-not-ai.input.ts)
- [packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-not-ai.output.ts](packages/codemod/src/test/__testfixtures__/add-await-converttomodelmessages-not-ai.output.ts)
- [packages/codemod/src/test/__testfixtures__/rename-mock-v2-to-v3.input.ts](packages/codemod/src/test/__testfixtures__/rename-mock-v2-to-v3.input.ts)
- [packages/codemod/src/test/__testfixtures__/rename-mock-v2-to-v3.output.ts](packages/codemod/src/test/__testfixtures__/rename-mock-v2-to-v3.output.ts)
- [packages/codemod/src/test/__testfixtures__/rename-text-embedding-to-embedding.input.ts](packages/codemod/src/test/__testfixtures__/rename-text-embedding-to-embedding.input.ts)
- [packages/codemod/src/test/__testfixtures__/rename-text-embedding-to-embedding.output.ts](packages/codemod/src/test/__testfixtures__/rename-text-embedding-to-embedding.output.ts)

</details>



This section provides technical migration guides covering major AI SDK version transitions from 2.x through 7.0 beta, breaking changes in provider specifications, deprecated APIs, and the automated codemod tooling (`@ai-sdk/codemod`) [content/docs/08-migration-guides/index.mdx:9-19](), [packages/codemod/package.json:2-3]().

---

## Version History and Scope

Migration documentation is located in `content/docs/08-migration-guides/` [content/docs/08-migration-guides/index.mdx:1-23]() and spans multiple major architectural generations:

| Source Version | Target Version | Breaking Changes | Codemods Available | Guide File                                           |
|----------------|----------------|------------------|--------------------|-----------------------------------------------------|
| 3.x            | 4.0            | Significant      | Yes (`v4`)         | [packages/codemod/README.md:58-83]()                |
| 4.x            | 5.0            | Significant      | Yes (`v5`)         | [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:6-153]() |
| 5.x            | 6.0            | Moderate         | Yes (`v6`)         | [content/docs/08-migration-guides/24-migration-guide-6-0.mdx:6-150]() |
| 6.x            | 7.0            | Significant      | Yes (`v7`)         | [packages/codemod/src/lib/upgrade.ts:132-132]()     |

**SDK Version Progression**

```mermaid
flowchart LR
    v30["v3.0\n(render, legacy providers)"]
    v40["v4.0\n(factory fns, maxSteps,\nstreamText sync)"]
    v50["v5.0\n(UIMessage, stopWhen,\ncreateUIMessageStream)"]
    v60["v6.0\n(ToolLoopAgent, Output API,\nAsync conversion)"]
    v70["v7.0 beta\n(ESM Only, @ai-sdk/otel,\nSystem rejection)"]

    v30 --> v40 --> v50 --> v60 --> v70
```

Sources: [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:6-17](), [content/docs/08-migration-guides/24-migration-guide-6-0.mdx:6-14](), [packages/codemod/CHANGELOG.md:55-79](), [packages/codemod/src/lib/upgrade.ts:129-132]()

---

## Codemod Tooling (`@ai-sdk/codemod`)

The AI SDK provides automated code transformations known as **codemods** to help rewrite your source code for API changes introduced between major versions. These codemods use the `jscodeshift` tool internally to parse, transform, and rewrite TypeScript/JavaScript syntax trees programmatically [packages/codemod/package.json:71-72]().

The codemod package `@ai-sdk/codemod` is configured with multiple versioned transformation scripts organized by SDK version migrations (`v4`, `v5`, `v6`, `v7`) [packages/codemod/src/lib/upgrade.ts:129-133](). It exposes CLI commands to run all or specific codemods [packages/codemod/README.md:9-40]().

### Codemod Architecture and Execution Flow

The diagram below bridges natural language migration commands to code entities within `@ai-sdk/codemod` (`packages/codemod/src/bin/codemod.ts`, `packages/codemod/src/lib/upgrade.ts`, and `packages/codemod/src/lib/transform.ts`).

```mermaid
graph TD
    CLI["CLI Command\n(packages/codemod/src/bin/codemod.ts)"] -->|"upgrade"| ALL["upgrade()\n(packages/codemod/src/lib/upgrade.ts)"]
    CLI -->|"v4"| V4["upgradeV4()\n(packages/codemod/src/lib/upgrade.ts)"]
    CLI -->|"v5"| V5["upgradeV5()\n(packages/codemod/src/lib/upgrade.ts)"]
    CLI -->|"v6"| V6["upgradeV6()\n(packages/codemod/src/lib/upgrade.ts)"]
    CLI -->|"v7"| V7["upgradeV7()\n(packages/codemod/src/lib/upgrade.ts)"]
    
    ALL --> BUNDLE["bundle array\n(packages/codemod/src/lib/upgrade.ts)"]
    V4 --> V4B["v4Bundle\n(packages/codemod/src/lib/upgrade.ts)"]
    V5 --> V5B["v5Bundle\n(packages/codemod/src/lib/upgrade.ts)"]
    V6 --> V6B["v6Bundle\n(packages/codemod/src/lib/upgrade.ts)"]
    V7 --> V7B["v7Bundle\n(packages/codemod/src/lib/upgrade.ts)"]
    
    BUNDLE --> TRANS["transform()\n(packages/codemod/src/lib/transform.ts)"]
    V4B --> TRANS
    V5B --> TRANS
    V6B --> TRANS
    V7B --> TRANS
    
    TRANS --> JSCH["jscodeshift Engine\n(packages/codemod/src/lib/transform.ts)"]
```

Sources: [packages/codemod/src/lib/upgrade.ts:6-132](), [packages/codemod/src/lib/transform.ts:1-50](), [packages/codemod/src/bin/codemod.ts:1-100]()

### Running Codemods

You can run codemods from your project root:

```sh
# Run all codemods for all applicable versions (recommended)
npx @ai-sdk/codemod upgrade

# Run codemods for a specific target version
npx @ai-sdk/codemod v6 

# Run a specific codemod on a directory or file
npx @ai-sdk/codemod v6/rename-text-embedding-to-embedding src/
```

Sources: [packages/codemod/README.md:9-40](), [content/docs/08-migration-guides/24-migration-guide-6-0.mdx:40-62]()

---

## 6.x → 7.0 Breaking Changes (Beta)

The v7 release introduces important breaking changes related to telemetry stabilization, configuration standardization, and removal of deprecated experimental APIs. It supports only the ESM module system.

### Notable Breaking Changes in v7

- Removal of experimental custom provider interfaces.
- Renaming lifecycle callback events: `onFinish` → `onEnd`, and related renamings for step and tool execution callbacks.
- Standardization of system prompt field from `system` to `instructions`.
- Migration of experimental structured output parsing to the stable `Output` API.
- Removal of deprecated helper exports for image generation and audio transcription labeled as experimental.
- Renaming Google Generative AI references to the stable Google Vertex AI provider.
- Removal of media content part type, replaced by file parts.

### Select v7 Codemods

| Codemod Name                                  | Description                                      |
|-----------------------------------------------|------------------------------------------------|
| `remove-experimental-custom-provider`          | Removes legacy custom provider interfaces       |
| `rename-system-to-instructions`                 | Renames system prompt key to instructions       |
| `rename-on-finish-to-on-end`                     | Renames lifecycle callback `onFinish` to `onEnd` |
| `replace-experimental-output-with-output`       | Migrates experimental output API to stable Output API |
| `remove-experimental-generate-image`             | Removes experimental image generation helpers   |
| `rename-google-generative-ai-to-google`           | Aligns Google provider imports and keys         |
| `rename-experimental-telemetry-to-telemetry`     | Stabilizes telemetry configuration keys         |

Sources: [packages/codemod/src/lib/upgrade.ts:91-123](), [packages/codemod/CHANGELOG.md:7-18]()

---

## 5.x → 6.0 Breaking Changes

### 1. `Experimental_Agent` → `ToolLoopAgent`

The experimental agent class `Experimental_Agent` was replaced by the stable `ToolLoopAgent` class. Key API changes include:

- Parameter `system` renamed to `instructions`.
- Default stopping condition changed from `isStepCount(1)` to `isStepCount(20)`.

```tsx
// AI SDK 5
import { Experimental_Agent as Agent, isStepCount } from 'ai';

const agent = new Agent({
  model: __MODEL__,
  system: 'You are a helpful assistant.',
  tools: { /* your tools */ },
  stopWhen: isStepCount(20),
});

const result = await agent.generate({ prompt: 'What is the weather?' });
```

```tsx
// AI SDK 6
import { ToolLoopAgent } from 'ai';

const agent = new ToolLoopAgent({
  model: __MODEL__,
  instructions: 'You are a helpful assistant.',
  tools: { /* your tools */ },
  // stopWhen defaults to isStepCount(20)
});

const result = await agent.generate({ prompt: 'What is the weather?' });
```

### 2. Async `convertToModelMessages`

The function `convertToModelMessages` became asynchronous to support advanced serialization pipelines and must now be awaited:

```tsx
// v5 (sync)
import { convertToModelMessages } from 'ai';
const messages = convertToModelMessages(rawMessages);
```

```tsx
// v6 (async)
import { convertToModelMessages } from 'ai';
const messages = await convertToModelMessages(rawMessages);
```

### 3. Deprecation of `generateObject` / `streamObject`

The `generateObject` and `streamObject` APIs are deprecated in favor of `generateText` and `streamText` with structured output parsing via the new `Output` API:

```tsx
// v5
import { generateObject } from 'ai';

const { object } = await generateObject({
  model: __MODEL__,
  schema: z.object({ name: z.string() }),
  prompt: 'Generate a person object.',
});
```

```tsx
// v6
import { generateText, Output } from 'ai';

const { output } = await generateText({
  model: __MODEL__,
  output: Output.object({ schema: z.object({ name: z.string() }) }),
  prompt: 'Generate a person object.',
});
```

### v6 Codemod Highlights

| Codemod Name                             | Description |
|-----------------------------------------|-------------|
| `rename-text-embedding-to-embedding`    | Renames textual embedding model keys on providers |
| `rename-mock-v2-to-v3`                   | Updates mock test classes for v3 |
| `add-await-converttomodelmessages`      | Adds required `await` before `convertToModelMessages` calls |
| `wrap-tomodeloutput-parameter`           | Wraps `toModelOutput` params in object destructuring |

Sources: [content/docs/08-migration-guides/24-migration-guide-6-0.mdx:72-196](), [packages/codemod/src/lib/upgrade.ts:83-90](), [packages/codemod/CHANGELOG.md:104-109]()

---

## 4.x → 5.0 Breaking Changes

### AI SDK 5 Migration MCP Server

Cursor and other MCP-compatible coding agents can utilize the AI SDK 5 Migration MCP Server to automate migration tasks [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:19-43](). Configure your `.cursor/mcp.json` to add:

```json
{
  "mcpServers": {
    "ai-sdk-5-migration": {
      "url": "https://ai-sdk-5-migration-mcp-server.vercel.app/api/mcp"
    }
  }
}
```

### Changes to `UIMessage` Structure

In v5, the message structure `UIMessage` replaces `Message` and uses a `parts` array instead of a single `content` string [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:190-216](). This change enables richer message content types (text, reasoning, tools).

The following diagram bridges message representation concepts to the class entities `UIMessage` and `UIPart`.

```mermaid
classDiagram
    class V4_Message {
        +string id
        +string role
        +string content
        +string reasoning
        +ToolInvocation[] toolInvocations
    }
    class V5_UIMessage {
        +string id
        +string role
        +UIPart[] parts
    }
    class UIPart {
        +string type
    }
    UIPart <|-- TextPart
    UIPart <|-- ReasoningPart
    UIPart <|-- ToolPart
    V5_UIMessage *-- UIPart
```

Sources: [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:141-216](), [content/docs/04-ai-sdk-ui/03-chatbot-message-persistence.mdx:80-87]()

### Key Renames and Replacements in v5

| Old Identifier                | New Identifier                | Description                               |
|------------------------------|------------------------------|-------------------------------------------|
| `CoreMessage`                | `ModelMessage`                | Core message type rename                   |
| `Message`                   | `UIMessage`                   | UI message type rename                    |
| `convertToCoreMessages`      | `convertToModelMessages`      | Message conversion function rename       |
| `maxTokens` (param)          | `maxOutputTokens`             | Parameter rename for clarity              |
| `parameters` (tool schema)   | `inputSchema`                 | Tool parameter schema rename              |
| `addToolResult`             | `addToolOutput`               | Tool result renaming                      |
| `IDGenerator`               | `IdGenerator`                 | Type rename                              |

Sources: [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:123-216](), [packages/codemod/src/lib/upgrade.ts:31-82]()

---

## 3.x → 4.0 Migration Highlights

Version 4.0 introduced the unified `streamText` and `generateText` APIs and the factory function provider pattern replacing legacy provider facades [packages/codemod/README.md:58-83]().

### Key Changes

- **Removal of Legacy Facades**: Provider classes such as `OpenAI` (v3) replaced by factory functions like `openai('gpt-4')`.
- **Unified Token Usage Properties**: Standardization of token usage properties across providers.
- **Tool Execution Model Adjustment**: Deprecated and removed the `experimental_tool` API in favor of a standardized `tools` block [packages/codemod/README.md:68-68]().

Sources: [packages/codemod/src/lib/upgrade.ts:7-30](), [packages/codemod/README.md:58-83]()

---

## Troubleshooting

### TypeScript Performance Issues (Zod Related)

In AI SDK v5 onwards, upgrading to `zod` version `4.1.8` or later is recommended to avoid TypeScript performance degradation related to deep type instantiation during schema validation [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:54-70]().

If performance issues persist, adjust your `tsconfig.json` with:

```json
{
  "compilerOptions": {
    "moduleResolution": "nodenext"
  }
}
```

See [TypeScript performance troubleshooting](content/docs/09-troubleshooting/12-typescript-performance-zod.mdx) for detailed guidance.

Sources: [content/docs/08-migration-guides/26-migration-guide-5-0.mdx:54-70](), [content/docs/09-troubleshooting/12-typescript-performance-zod.mdx:23-46]()

---

This concludes the Migration Guides for major AI SDK versions up to the current 7.0 beta. Use the codemod tooling and detailed migration steps to efficiently upgrade your codebases [packages/codemod/README.md:3-7]().

---

# Page: Documentation Site and Content Authoring

# Documentation Site and Content Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/AGENTS.md](apps/docs/AGENTS.md)
- [apps/docs/CLAUDE.md](apps/docs/CLAUDE.md)
- [apps/docs/README.md](apps/docs/README.md)
- [apps/docs/app/[lang]/[...not-found]/route.ts](apps/docs/app/[lang]/[...not-found]/route.ts)
- [apps/docs/app/[lang]/layout.tsx](apps/docs/app/[lang]/layout.tsx)
- [apps/docs/app/[lang]/not-found.tsx](apps/docs/app/[lang]/not-found.tsx)
- [apps/docs/app/api/search/route.ts](apps/docs/app/api/search/route.ts)
- [apps/docs/components/docs/marketing-cards.tsx](apps/docs/components/docs/marketing-cards.tsx)
- [apps/docs/components/docs/model-cards.tsx](apps/docs/components/docs/model-cards.tsx)
- [apps/docs/components/docs/provider.tsx](apps/docs/components/docs/provider.tsx)
- [apps/docs/components/docs/resolve-href.ts](apps/docs/components/docs/resolve-href.ts)
- [apps/docs/geistdocs.tsx](apps/docs/geistdocs.tsx)
- [apps/docs/lib/geistdocs/source.ts](apps/docs/lib/geistdocs/source.ts)
- [apps/docs/lib/geistdocs/version-paths.ts](apps/docs/lib/geistdocs/version-paths.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/proxy.ts](apps/docs/proxy.ts)
- [apps/docs/scripts/search.e2e.mjs](apps/docs/scripts/search.e2e.mjs)
- [apps/docs/scripts/sync-content.mjs](apps/docs/scripts/sync-content.mjs)
- [apps/docs/source.config.ts](apps/docs/source.config.ts)
- [content/cookbook/05-node/22-stream-text-with-image-prompt.mdx](content/cookbook/05-node/22-stream-text-with-image-prompt.mdx)
- [content/cookbook/05-node/23-stream-text-with-file-prompt.mdx](content/cookbook/05-node/23-stream-text-with-file-prompt.mdx)
- [content/cookbook/05-node/56-web-search-agent.mdx](content/cookbook/05-node/56-web-search-agent.mdx)
- [content/docs/02-foundations/03-prompts.mdx](content/docs/02-foundations/03-prompts.mdx)
- [content/docs/02-foundations/04-tools.mdx](content/docs/02-foundations/04-tools.mdx)
- [content/docs/02-getting-started/08-angular.mdx](content/docs/02-getting-started/08-angular.mdx)
- [content/docs/02-getting-started/10-nextjs-pages-router.mdx](content/docs/02-getting-started/10-nextjs-pages-router.mdx)
- [content/docs/02-getting-started/index.mdx](content/docs/02-getting-started/index.mdx)
- [content/docs/04-ai-sdk-ui/04-generative-user-interfaces.mdx](content/docs/04-ai-sdk-ui/04-generative-user-interfaces.mdx)
- [content/docs/05-ai-sdk-rsc/10-migrating-to-ui.mdx](content/docs/05-ai-sdk-rsc/10-migrating-to-ui.mdx)
- [content/docs/09-troubleshooting/10-use-chat-tools-no-response.mdx](content/docs/09-troubleshooting/10-use-chat-tools-no-response.mdx)
- [content/tools-registry/registry.ts](content/tools-registry/registry.ts)
- [contributing/add-new-tool-to-registry.md](contributing/add-new-tool-to-registry.md)
- [examples/ai-e2e-next/app/chat/test-perplexity/page.tsx](examples/ai-e2e-next/app/chat/test-perplexity/page.tsx)
- [examples/ai-functions/src/stream-text/perplexity/finance-search.ts](examples/ai-functions/src/stream-text/perplexity/finance-search.ts)
- [tools/analyze-downloads/package.json](tools/analyze-downloads/package.json)
- [tools/analyze-downloads/src/analyze-market.ts](tools/analyze-downloads/src/analyze-market.ts)
- [tools/analyze-downloads/src/analyze-providers.ts](tools/analyze-downloads/src/analyze-providers.ts)
- [tools/analyze-downloads/src/analyze-ui-frameworks.ts](tools/analyze-downloads/src/analyze-ui-frameworks.ts)
- [tools/analyze-downloads/src/analyze-versions.ts](tools/analyze-downloads/src/analyze-versions.ts)
- [tools/generate-llms-txt/package.json](tools/generate-llms-txt/package.json)
- [tools/generate-llms-txt/src/generate-llms-txt.ts](tools/generate-llms-txt/src/generate-llms-txt.ts)

</details>



This leaf page covers the technical architecture of the AI SDK documentation site (`apps/docs`), its content authoring model (`content/`), the automated content synchronization and transformation scripts, the typed tools registry (`content/tools-registry/registry.ts`), and the automated tooling used to generate developer-facing assets such as `llms.txt` files for AI coding agents.

---

## 1. Documentation Site Architecture (`apps/docs`)

The documentation site is a Next.js application located in the monorepo under `apps/docs`. It is built using **Next.js** (`next` v16.4.1), **Fumadocs** (`fumadocs-core`, `fumadocs-mdx`, `fumadocs-ui`), and **Geist UI** design tokens via `@vercel/geistdocs` for styling and layout [apps/docs/package.json:1-42]().

### Layout, Dependencies, and Scripts

The documentation site uses the Next.js App Router and relies on a series of build and sync scripts defined in its package configuration:

- `sync-content`: Executes `node scripts/sync-content.mjs` to synchronize and transform markdown content [apps/docs/package.json:6-7]().
- `dev:site`: Runs content synchronization in development mode followed by `fumadocs-mdx` compilation and Next.js dev server [apps/docs/package.json:8]().
- `build:site`: Prepares content, compiles MDX, and builds the static production application [apps/docs/package.json:9]().
- `type-check:site`: Validates TypeScript types across the documentation site [apps/docs/package.json:11]().

```mermaid
%% Documentation Site Architecture and Rendering Flow
graph TD
    subgraph "Content Space"
        MDX["content/docs/**/*.mdx"]
        Reg["content/tools-registry/registry.ts"]
    end
    
    subgraph "Framework Space [apps/docs]"
        SyncScript["apps/docs/scripts/sync-content.mjs"]
        Router["Next.js App Router\napp/[slug]/page.tsx"]
        Fuma["Fumadocs Engine\nfumadocs-ui & geistdocs"]
        MDXRenderer["fumadocs-mdx Processor"]
    end
    
    subgraph "Output Space"
        HTML["Rendered HTML & Interactive Components"]
    end

    MDX --> SyncScript
    SyncScript --> MDXRenderer
    Reg --> Router
    MDXRenderer --> Fuma
    Router --> Fuma
    Fuma --> HTML
```

Sources: `apps/docs/package.json:1-42`, `apps/docs/scripts/sync-content.mjs:1-35`

---

## 2. Content Syncing and Transformation Pipeline (`apps/docs/scripts/sync-content.mjs`)

The documentation content pipeline relies on `apps/docs/scripts/sync-content.mjs` to ingest, transform, and structure documentation from multiple version refs (`v5`, `v6`, `v7`) into a format consumable by Fumadocs [apps/docs/scripts/sync-content.mjs:1-48].

### Core Transformations

When executing content synchronization, the pipeline performs several key transformations:
1. **Numeric Prefix Stripping:** Strips numeric ordering prefixes (e.g., `NN-`) from path segments to clean up routing URLs [apps/docs/scripts/sync-content.mjs:15-16].
2. **Meta Generation:** Automatically generates a `meta.json` file per directory ordered by the original numeric prefixes [apps/docs/scripts/sync-content.mjs:17-19].
3. **Heading Normalization:** Strips the first in-body `# H1` tag since Geistdocs and Fumadocs render the frontmatter title natively [apps/docs/scripts/sync-content.mjs:20-21].
4. **Code-Fence Rewriting:** Rewrites code-fence metadata (e.g., translating `filename="x"` to `title="x"` and converting highlight syntax via `transformerMetaHighlight`) [apps/docs/scripts/sync-content.mjs:22-24].

```mermaid
%% Content Synchronization and Transformation Pipeline
graph TD
    GitRefs["Git Refs (v5, v6, v7)"] --> Fetcher["apps/docs/scripts/sync-content.mjs (fetchRef)"]
    Fetcher --> Transform["Transform Directory\n(transformDir)"]
    Transform --> Strip["Strip NN- Prefixes & H1"]
    Transform --> Meta["Generate meta.json"]
    Transform --> CodeMeta["Rewrite Code-Fence Metadata"]
    Strip --> Out["apps/docs/content/"]
    Meta --> Out
    CodeMeta --> Out
```

Sources: `apps/docs/scripts/sync-content.mjs:1-146`

---

## 3. Content Tree Organization (`content/`)

All documentation, cookbook recipes, provider documentation, and tools metadata reside in the top-level `content/` directory.

### Directory Layout

| Directory                | Description                                                          |
|-------------------------|----------------------------------------------------------------------|
| `content/docs/`         | Core documentation including foundations (`02-foundations/`), AI SDK Core, and UI modules. |
| `content/cookbook/`      | Practical recipes and guides organized by environment (e.g., Node.js `05-node/`). |
| `content/providers/`     | Detailed documentation for AI provider packages and integrations.    |
| `content/tools-registry/`| Typed registry dataset of AI tools for integration.                  |

Sources: `content/docs/02-foundations/04-tools.mdx:1-64`, `content/cookbook/05-node/56-web-search-agent.mdx:1-20`

---

## 4. The Tools Registry (`content/tools-registry/registry.ts`)

The tools registry defines metadata for third-party and official tool integrations in a centralized TypeScript module [content/tools-registry/registry.ts:1-23].

### Tool Interface

```typescript
export interface Tool {
  slug: string;
  name: string;
  description: string;
  packageName: string;
  tags?: string[];
  apiKeyEnvName?: string;
  installCommand: {
    pnpm: string;
    npm: string;
    yarn: string;
    bun: string;
  };
  codeExample: string;
  docsUrl?: string;
  apiKeyUrl?: string;
  websiteUrl?: string;
  npmUrl?: string;
}
```

The registry includes entries such as `code-execution`, `exa`, `parallel`, `ctx-zip`, and `perplexity-search` [content/tools-registry/registry.ts:24-194].

Sources: `content/tools-registry/registry.ts:1-194`

---

## 5. Automated `llms.txt` Generation Tooling

To support AI coding agents, the monorepo includes automated script tooling in `tools/generate-llms-txt/` that scans the `content/` tree and tools registry to compile structured Markdown reference files (`llms.txt`, `llms-full.txt`).

```mermaid
%% llms.txt Generation Pipeline
graph TD
    Docs["content/docs/**/*.mdx"] --> Generator["tools/generate-llms-txt/src/generate-llms-txt.ts"]
    Cookbook["content/cookbook/**/*.mdx"] --> Generator
    Registry["content/tools-registry/registry.ts"] --> Generator
    Generator --> Output["llms.txt & llms-full.txt"]
```

Sources: `tools/generate-llms-txt/src/generate-llms-txt.ts:1-50`, `content/tools-registry/registry.ts:1-23`

---

## 6. Contribution and Authoring Guidelines

1. **Frontmatter Metadata:** Every MDX document must include YAML frontmatter specifying `title` and `description` [content/docs/02-foundations/04-tools.mdx:1-5].
2. **Code Example Integrity:** Code snippets must reflect current APIs like `generateText()` and `streamText()` [content/docs/02-foundations/04-tools.mdx:21-23].
3. **Type-checked Content:** Documentation builds and example applications are verified using root TypeScript configuration [apps/docs/package.json:11()].

Sources: `content/docs/02-foundations/04-tools.mdx:1-64`, `apps/docs/package.json:1-42`

---

# Summary Diagrams Bridging Natural Language Concepts to Code Entities

```mermaid
%% Concept to Code Entity Mapping: Documentation Site and Content Authoring
graph LR
    "Natural Language Docs" --> "content/docs/"
    "Cookbook Recipes" --> "content/cookbook/"
    "Provider Docs" --> "content/providers/"
    "Tools Metadata" --> "content/tools-registry/registry.ts"
    "Content Sync Pipeline" --> "apps/docs/scripts/sync-content.mjs"
    "Site Dependencies" --> "apps/docs/package.json"
    "llms.txt Generation" --> "tools/generate-llms-txt/src/generate-llms-txt.ts"
```

```mermaid
%% System Components and Their Code Entities for Content Pipeline
graph TD
    MDX_Files["content/docs/**/*.mdx"]
    Cookbook_Files["content/cookbook/**/*.mdx"]
    Registry_File["content/tools-registry/registry.ts"]

    Sync_Script["apps/docs/scripts/sync-content.mjs"]
    Docs_Package["apps/docs/package.json"]
    MDX_Processor["fumadocs-mdx Processor"]
    LLMS_Generator["tools/generate-llms-txt/src/generate-llms-txt.ts"]

    MDX_Files --> Sync_Script
    Cookbook_Files --> Sync_Script
    Sync_Script --> MDX_Processor
    Docs_Package --> MDX_Processor
    Registry_File --> LLMS_Generator
    MDX_Files --> LLMS_Generator
    LLMS_Generator --> "llms.txt and llms-full.txt files"
```

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx](content/docs/03-ai-sdk-core/15-tools-and-tool-calling.mdx)
- [content/docs/04-ai-sdk-ui/50-stream-protocol.mdx](content/docs/04-ai-sdk-ui/50-stream-protocol.mdx)
- [content/docs/07-reference/01-ai-sdk-core/01-generate-text.mdx](content/docs/07-reference/01-ai-sdk-core/01-generate-text.mdx)
- [content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx](content/docs/07-reference/01-ai-sdk-core/02-stream-text.mdx)
- [content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx](content/docs/07-reference/01-ai-sdk-core/16-tool-loop-agent.mdx)
- [content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx](content/docs/07-reference/01-ai-sdk-core/31-ui-message.mdx)
- [content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx](content/docs/07-reference/02-ai-sdk-ui/01-use-chat.mdx)
- [content/docs/08-migration-guides/23-migration-guide-7-0.mdx](content/docs/08-migration-guides/23-migration-guide-7-0.mdx)
- [examples/ai-functions/src/types/tool-output-error-ui-part.ts](examples/ai-functions/src/types/tool-output-error-ui-part.ts)
- [examples/next-google-vertex/package.json](examples/next-google-vertex/package.json)
- [packages/ai/src/generate-text/__snapshots__/generate-text.test.ts.snap](packages/ai/src/generate-text/__snapshots__/generate-text.test.ts.snap)
- [packages/ai/src/generate-text/__snapshots__/stream-text.test.ts.snap](packages/ai/src/generate-text/__snapshots__/stream-text.test.ts.snap)
- [packages/ai/src/generate-text/content-part.ts](packages/ai/src/generate-text/content-part.ts)
- [packages/ai/src/generate-text/generate-text-result.ts](packages/ai/src/generate-text/generate-text-result.ts)
- [packages/ai/src/generate-text/generate-text.test-d.ts](packages/ai/src/generate-text/generate-text.test-d.ts)
- [packages/ai/src/generate-text/generate-text.test.ts](packages/ai/src/generate-text/generate-text.test.ts)
- [packages/ai/src/generate-text/generate-text.ts](packages/ai/src/generate-text/generate-text.ts)
- [packages/ai/src/generate-text/index.ts](packages/ai/src/generate-text/index.ts)
- [packages/ai/src/generate-text/prepare-step.ts](packages/ai/src/generate-text/prepare-step.ts)
- [packages/ai/src/generate-text/step-result.ts](packages/ai/src/generate-text/step-result.ts)
- [packages/ai/src/generate-text/stream-language-model-call.test.ts](packages/ai/src/generate-text/stream-language-model-call.test.ts)
- [packages/ai/src/generate-text/stream-language-model-call.ts](packages/ai/src/generate-text/stream-language-model-call.ts)
- [packages/ai/src/generate-text/stream-text-result.ts](packages/ai/src/generate-text/stream-text-result.ts)
- [packages/ai/src/generate-text/stream-text.test-d.ts](packages/ai/src/generate-text/stream-text.test-d.ts)
- [packages/ai/src/generate-text/stream-text.test.ts](packages/ai/src/generate-text/stream-text.test.ts)
- [packages/ai/src/generate-text/stream-text.ts](packages/ai/src/generate-text/stream-text.ts)
- [packages/ai/src/generate-text/to-response-messages.test.ts](packages/ai/src/generate-text/to-response-messages.test.ts)
- [packages/ai/src/generate-text/to-response-messages.ts](packages/ai/src/generate-text/to-response-messages.ts)
- [packages/ai/src/ui-message-stream/ui-message-chunks.ts](packages/ai/src/ui-message-stream/ui-message-chunks.ts)
- [packages/ai/src/ui/chat.test.ts](packages/ai/src/ui/chat.test.ts)
- [packages/ai/src/ui/chat.ts](packages/ai/src/ui/chat.ts)
- [packages/ai/src/ui/convert-to-model-messages.test.ts](packages/ai/src/ui/convert-to-model-messages.test.ts)
- [packages/ai/src/ui/convert-to-model-messages.ts](packages/ai/src/ui/convert-to-model-messages.ts)
- [packages/ai/src/ui/index.ts](packages/ai/src/ui/index.ts)
- [packages/ai/src/ui/process-ui-message-stream.test.ts](packages/ai/src/ui/process-ui-message-stream.test.ts)
- [packages/ai/src/ui/process-ui-message-stream.ts](packages/ai/src/ui/process-ui-message-stream.ts)
- [packages/ai/src/ui/ui-messages.test-d.ts](packages/ai/src/ui/ui-messages.test-d.ts)
- [packages/ai/src/ui/ui-messages.test.ts](packages/ai/src/ui/ui-messages.test.ts)
- [packages/ai/src/ui/ui-messages.ts](packages/ai/src/ui/ui-messages.ts)
- [packages/ai/src/ui/validate-ui-messages.test.ts](packages/ai/src/ui/validate-ui-messages.test.ts)
- [packages/ai/src/ui/validate-ui-messages.ts](packages/ai/src/ui/validate-ui-messages.ts)
- [packages/amazon-bedrock/CHANGELOG.md](packages/amazon-bedrock/CHANGELOG.md)
- [packages/amazon-bedrock/package.json](packages/amazon-bedrock/package.json)
- [packages/angular/src/lib/chat.ng.test.ts](packages/angular/src/lib/chat.ng.test.ts)
- [packages/angular/src/lib/chat.ng.ts](packages/angular/src/lib/chat.ng.ts)
- [packages/anthropic/CHANGELOG.md](packages/anthropic/CHANGELOG.md)
- [packages/anthropic/package.json](packages/anthropic/package.json)
- [packages/azure/CHANGELOG.md](packages/azure/CHANGELOG.md)
- [packages/azure/package.json](packages/azure/package.json)
- [packages/google-vertex/CHANGELOG.md](packages/google-vertex/CHANGELOG.md)
- [packages/google-vertex/package.json](packages/google-vertex/package.json)
- [packages/google/CHANGELOG.md](packages/google/CHANGELOG.md)
- [packages/google/package.json](packages/google/package.json)
- [packages/mistral/CHANGELOG.md](packages/mistral/CHANGELOG.md)
- [packages/mistral/package.json](packages/mistral/package.json)
- [packages/openai/CHANGELOG.md](packages/openai/CHANGELOG.md)
- [packages/openai/package.json](packages/openai/package.json)
- [packages/provider-utils/CHANGELOG.md](packages/provider-utils/CHANGELOG.md)
- [packages/provider-utils/package.json](packages/provider-utils/package.json)
- [packages/provider/src/language-model/v4/language-model-v4-stream-part.ts](packages/provider/src/language-model/v4/language-model-v4-stream-part.ts)
- [packages/provider/src/language-model/v4/language-model-v4-tool-call.ts](packages/provider/src/language-model/v4/language-model-v4-tool-call.ts)
- [packages/react/src/use-chat.ts](packages/react/src/use-chat.ts)
- [packages/react/src/use-chat.ui.test.tsx](packages/react/src/use-chat.ui.test.tsx)
- [packages/svelte/src/chat.svelte.test.ts](packages/svelte/src/chat.svelte.test.ts)
- [packages/svelte/src/chat.svelte.ts](packages/svelte/src/chat.svelte.ts)
- [packages/vue/src/TestChatComponent.vue](packages/vue/src/TestChatComponent.vue)
- [packages/vue/src/TestChatReloadComponent.vue](packages/vue/src/TestChatReloadComponent.vue)
- [packages/vue/src/TestChatTextStreamComponent.vue](packages/vue/src/TestChatTextStreamComponent.vue)
- [packages/vue/src/TestChatToolInvocationsComponent.vue](packages/vue/src/TestChatToolInvocationsComponent.vue)
- [packages/vue/src/chat.vue.ui.test.tsx](packages/vue/src/chat.vue.ui.test.tsx)
- [packages/vue/src/use-chat.ts](packages/vue/src/use-chat.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working on the AI SDK monorepo. It bridges high-level architectural concepts with their concrete implementations across packages like `ai`, `@ai-sdk/provider`, `@ai-sdk/react`, and various provider modules.

---

## Core Domain Concepts

### Provider
A **Provider** is a package that implements the AI SDK specification to interface with a specific AI service (e.g., OpenAI, Anthropic, Google). Providers abstract underlying REST or RPC APIs into a unified TypeScript interface that enables consistent interaction with language models and other modalities. Each provider implements versioned specifications, such as `LanguageModelV4`, to adhere to a uniform API masked over heterogeneous backends.

**Key files/classes:**
- Provider implementations are found under provider packages (e.g., `@ai-sdk/openai`, `@ai-sdk/anthropic`, `@ai-sdk/google`).
- Interface: `LanguageModelV4` type in `@ai-sdk/provider` [packages/ai/src/generate-text/stream-text.ts:4-6]().

Sources: [packages/ai/src/generate-text/stream-text.ts:4-6]()

### LanguageModelV4
`LanguageModelV4` is the current standard interface for text generation and related capabilities such as tool calling. It defines a contract that providers must follow, including core async methods like `doGenerate` and `doStream` for full-text generation and streaming respectively. It supports rich typing of prompts, response parts, warnings, and tool interaction.

**Key files/classes:**
- Core interface `LanguageModelV4` in the provider package.
- Used extensively in `streamText` and `generateText` functions [packages/ai/src/generate-text/stream-text.ts:4-6]().

Sources: [packages/ai/src/generate-text/stream-text.ts:4-6]()

### Tool
A **Tool** is an object that a language model can call to perform an action during generation. Tools have:
- `description`: Either a static string or a dynamic function returning a tool description string.
- `inputSchema`: A Zod or JSON schema validating the tool's input parameters. This schema guides model prompt instructions and validates tool calls.
- `execute` (optional): An async function that actually performs the tool’s action and returns a result.

Tools can be composed into a `ToolSet` which is passed to generation functions to enable model-initiated tool usage with approval workflows (`toolApproval`). Strict modes allow providers that support it to only accept valid tool calls.

Sources: [packages/ai/src/generate-text/stream-text.ts:18-25]()

### Multi-Step Agent
Multi-step agents extend the text generation process to allow multiple generations and tool calls in sequence without user intervention. If the model emits a tool call, the SDK executes it, then feeds the result back to the model in the next generation step. This loop continues until a stopping condition is met (`stopWhen`).

**Key concepts:**
- `stopWhen`: A stop condition checker, e.g., counting steps.
- Iterative calls return aggregated outputs and per-step performance.
- Works with `generateText` and `streamText`.

Sources: [packages/ai/src/generate-text/stream-text.ts:146-150]()

---

## Technical Terms & Abbreviations

| Term                 | Definition                                                                                                                                                                         | Code Pointer                                 |
|----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------|
| **UIMessage**         | A framework-agnostic chat message structure used by frontend UI hooks (`useChat`) to manage chat state. Contains an `id`, `role`, and an array of typed parts (`text`, `image`, etc). | [packages/ai/src/generate-text/stream-text.ts:67-67]() |
| **ModelMessage**      | The internal standardized format of messages that conform to the `LanguageModelV4` interface, including roles like `system`, `user`, `assistant`, and `tool`.                        | [packages/ai/src/generate-text/stream-text.ts:18-25]() |
| **ToolCallId**        | Unique identifier generated for each tool call instance initiated by the model, essential for tracing and matching calls to results.                                             | [packages/ai/src/generate-text/stream-text.ts:173-173]() |
| **FinishReason**      | The reason why a generation stopped, mapped to unified values like `'stop'`, `'length'`, or `'tool-calls'`, with raw provider-specific strings preserved.                           | [packages/ai/src/generate-text/stream-text.ts:56-59]() |
| **Telemetry**         | OpenTelemetry-based tracing and metrics for generation and tool-execution spans, including root spans for generation and nested spans for tool calls.                               | [packages/ai/src/generate-text/stream-text.ts:47-49]() |
| **GatewayModelId**    | Union type of all supported model names accessible through the Vercel AI Gateway, enumerating models from many providers for routing and model selection purposes.                   | [packages/google/package.json:1-85]() |
| **AbstractChat**      | Abstract base class for UI framework integrations implementing chat state management, message synchronization, and reactive data flow.                                            | [packages/ai/src/generate-text/stream-text.ts:67-72]() |
| **Stitchable Stream** | Utility to concatenate multiple async streams into a single readable stream, enabling multi-step streaming generation with tools.                                                  | [packages/ai/src/generate-text/stream-text.ts:81-81]() |
| **Reasoning Part**    | A type of UI message or stream part representing explicit internal model chain-of-thought (reasoning) output, distinct from normal text.                                           | [packages/ai/src/generate-text/stream-text.ts:131-131]() |
| **Tool Approval Flow**| The process controlling whether a tool call is executed automatically or requires user approval, with statuses such as `'approved'`, `'denied'`, or `'user-approval'`.              | [packages/ai/src/generate-text/stream-text.ts:91-91]() |

Sources: [packages/ai/src/generate-text/stream-text.ts:4-177]()

---

## Implementation Diagrams

### NaturalLanguageSpaceToCodeEntitySpace: Generation Lifecycle Overview

This diagram maps the lifecycle of a generation request from a user's natural language prompt down through the internal SDK calling sequence into the provider's implementation.

```mermaid
graph TD
    User["UserInputPrompt"] --> streamText["streamText()"]
    streamText --> standardizePrompt["standardizePrompt()"]
    standardizePrompt --> prepareTools["prepareTools()"]
    prepareTools --> toolSearchState["createToolSearchState()"]
    prepareTools --> streamLanguageModelCall["streamLanguageModelCall()"]
    streamLanguageModelCall --> LanguageModelV4["LanguageModelV4.doStream()"]

    subgraph ProviderImpl["Provider Implementation"]
        LanguageModelV4 --> ProviderLM["SpecificProviderLMImplementation"]
        ProviderLM --> ProviderAPI["RESTAndgRPCProviderAPICalls"]
    end

    ProviderAPI --> ProviderResponseStream["ProviderResponseStream"]
    ProviderResponseStream --> StreamTextResult["StreamTextResult"]
    StreamTextResult --> streamText
```
Sources: [packages/ai/src/generate-text/stream-text.ts:4-177]()

---

### NaturalLanguageSpaceToCodeEntitySpace: UI State Management Flow

Illustrates the flow of state and message management from UI framework hook to core chat transport and server communication.

```mermaid
graph LR
    subgraph FrameworkLayer["FrameworkLayerReact"]
        useChat["useChat() hook"] --> AbstractChat["AbstractChat class"]
    end
    
    subgraph CoreLayer["Core SDK ai package"]
        AbstractChat --> DefaultChatTransport["DefaultChatTransport"]
        DefaultChatTransport --> MessageStream["UIMessageStream"]
        MessageStream --> ServerAPI["ServerAPIEndpoint"]
    end

    ServerAPI --> LanguageModel["LanguageModelV4Implementation"]
    LanguageModel --> GenerationResponse["GenerationResponseMessages"]
    GenerationResponse --> MessageStream
    MessageStream --> AbstractChat
    AbstractChat --> useChat
```
Sources: [packages/ai/src/generate-text/stream-text.ts:67-72]()

---

## Codebase Jargon and Domain-Specific Terms

### Provider Metadata
Provider metadata carries provider-specific information attached to outputs, warnings, or reasoning tokens. It allows SDK telemetry and tooling to access detailed backend information while maintaining a generic interface.

Sources: [packages/ai/src/generate-text/stream-text.ts:61-61]()

### Tool Execution Approval
Tools can be flagged for approval before execution. The lifecycle includes emitting approval request parts (for UI display), awaiting user approval, and later sending approval response parts. Statuses include `'not-applicable'`, `'approved'`, `'user-approval'`, and `'denied'`.

Sources: [packages/ai/src/generate-text/stream-text.ts:91-91]()

### Stitchable Stream
A utility stream that concatenates multiple smaller asynchronous streams into one continuous readable stream. Essential for multi-step agent workflows where several generation steps producing streams are transparently combined.

Sources: [packages/ai/src/generate-text/stream-text.ts:81-81]()

### Reasoning Effort
A parameter used specifically by reasoning-capable models to set the internal budget for thought processes. It controls how much reasoning the model performs, impacting cost and latency.

Sources: [packages/ai/src/generate-text/stream-text.ts:131-131]()

---

## Telemetry Spans

The AI SDK leverages OpenTelemetry spans for detailed observability across the generation lifecycle:

| Span Name                | Description                                                                         |
|--------------------------|-------------------------------------------------------------------------------------|
| `ai.generateText`        | Root span for synchronous (non-streaming) text generation                           |
| `ai.streamText`          | Root span for streaming generation requests                                        |
| `ai.toolCall`            | Span around each tool execution (function or provider tool call)                   |

Sources: [packages/ai/src/generate-text/stream-text.ts:47-49]()

---

# Summary Table of Key Symbols and Their Roles

| Symbol                        | Role/Responsibility                                    | File/Lines Reference                      |
|-------------------------------|-------------------------------------------------------|-------------------------------------------|
| `streamText()`                | Stream text generation with multi-step tool support   | [packages/ai/src/generate-text/stream-text.ts:1-177]()      |
| `LanguageModelV4`             | Provider interface defining generation & streaming    | [packages/ai/src/generate-text/stream-text.ts:4-6]()        |
| `UIMessage`                  | Framework-agnostic chat message format                 | [packages/ai/src/generate-text/stream-text.ts:67-67]()     |
| `StitchableStream`            | Stream stitching utility for multi-step execution      | [packages/ai/src/generate-text/stream-text.ts:81-81]()     |

Sources: [packages/ai/src/generate-text/stream-text.ts:1-177]()