<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/ai · page 2 Core SDK Functionality · fetched 2026-11-19 -->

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

