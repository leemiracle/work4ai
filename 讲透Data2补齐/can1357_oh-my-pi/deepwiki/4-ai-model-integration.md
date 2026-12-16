<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 4 AI Model Integration · fetched 2026-11-22 -->

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/providers/anthropic.ts](packages/ai/src/providers/anthropic.ts)
- [packages/ai/src/providers/azure-openai-responses.ts](packages/ai/src/providers/azure-openai-responses.ts)
- [packages/ai/src/providers/claude-code-fingerprint.ts](packages/ai/src/providers/claude-code-fingerprint.ts)
- [packages/ai/src/providers/google-vertex.ts](packages/ai/src/providers/google-vertex.ts)
- [packages/ai/src/providers/google.ts](packages/ai/src/providers/google.ts)
- [packages/ai/src/providers/openai-codex-responses.ts](packages/ai/src/providers/openai-codex-responses.ts)
- [packages/ai/src/providers/openai-completions.ts](packages/ai/src/providers/openai-completions.ts)
- [packages/ai/src/providers/openai-responses.ts](packages/ai/src/providers/openai-responses.ts)
- [packages/ai/src/providers/openai-shared.ts](packages/ai/src/providers/openai-shared.ts)
- [packages/ai/src/registry/oauth/anthropic-constants.ts](packages/ai/src/registry/oauth/anthropic-constants.ts)
- [packages/ai/src/registry/oauth/anthropic.ts](packages/ai/src/registry/oauth/anthropic.ts)
- [packages/ai/src/registry/oauth/index.ts](packages/ai/src/registry/oauth/index.ts)
- [packages/ai/src/registry/oauth/types.ts](packages/ai/src/registry/oauth/types.ts)
- [packages/ai/src/stream.ts](packages/ai/src/stream.ts)
- [packages/ai/src/types.ts](packages/ai/src/types.ts)
- [packages/ai/test/alibaba-endpoint-selection.test.ts](packages/ai/test/alibaba-endpoint-selection.test.ts)
- [packages/ai/test/anthropic-alignment.test.ts](packages/ai/test/anthropic-alignment.test.ts)
- [packages/ai/test/anthropic-oauth.test.ts](packages/ai/test/anthropic-oauth.test.ts)
- [packages/ai/test/anthropic-stream-envelope.test.ts](packages/ai/test/anthropic-stream-envelope.test.ts)
- [packages/ai/test/apply-patch-freeform.test.ts](packages/ai/test/apply-patch-freeform.test.ts)
- [packages/ai/test/azure-openai-responses-stream.test.ts](packages/ai/test/azure-openai-responses-stream.test.ts)
- [packages/ai/test/fixtures/oauth-barrel-import.ts](packages/ai/test/fixtures/oauth-barrel-import.ts)
- [packages/ai/test/google-reasoning-off.test.ts](packages/ai/test/google-reasoning-off.test.ts)
- [packages/ai/test/oauth-barrel-import.test.ts](packages/ai/test/oauth-barrel-import.test.ts)
- [packages/ai/test/openai-codex-stream.test.ts](packages/ai/test/openai-codex-stream.test.ts)
- [packages/ai/test/openai-responses-stream-terminal.test.ts](packages/ai/test/openai-responses-stream-terminal.test.ts)
- [packages/ai/test/requires-effort.test.ts](packages/ai/test/requires-effort.test.ts)
- [packages/ai/test/transform-messages-dedup.test.ts](packages/ai/test/transform-messages-dedup.test.ts)
- [packages/coding-agent/test/fixtures/models-config-validator-construction-probe.ts](packages/coding-agent/test/fixtures/models-config-validator-construction-probe.ts)
- [packages/coding-agent/test/models-config-lazy-validator.test.ts](packages/coding-agent/test/models-config-lazy-validator.test.ts)

</details>



## Purpose and scope

The AI abstraction layer connects model metadata and provider-specific APIs to a common streaming interface. The `packages/ai` provider implementations use shared types and utilities for requests, events, message transformation, reasoning, and compatibility behavior, while `packages/catalog` supplies model and compatibility metadata. This page outlines how these pieces fit together and links to the detailed child pages. [packages/ai/src/providers/anthropic.ts:31-68](), [packages/ai/src/providers/openai-completions.ts:19-60](), [packages/ai/src/types.ts:1-3](), [packages/ai/src/stream.ts:47-64]()

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-completions.ts](), [packages/ai/src/types.ts](), [packages/ai/src/stream.ts]()

---

## Architecture Overview

The integration separates model and compatibility data from provider wire protocols. Provider modules such as `anthropic.ts`, `openai-completions.ts`, and `openai-codex-responses.ts` work with shared concepts including `Model`, `Context`, `StreamOptions`, and `AssistantMessageEventStream`, while also handling provider-specific request and response details. [packages/ai/src/providers/anthropic.ts:31-68](), [packages/ai/src/providers/openai-completions.ts:19-60](), [packages/ai/src/providers/openai-codex-responses.ts:31-66]()

The catalog describes model attributes and compatibility rules. At a high level, model selection and configuration feed provider-specific request handling; provider output is translated into shared assistant-message and event types for the rest of the application. For details on each part of this flow, see the child pages below. [packages/ai/src/types.ts:1-3](), [packages/ai/src/stream.ts:50-64](), [packages/ai/src/providers/anthropic.ts:42-68]()

### Diagram: From a model request to provider code entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Prompt["User prompt and conversation context"]
    end

    subgraph "Code Entity Space"
        Context["Context"]
        Model["Model"]
        Options["StreamOptions"]
        Anthropic["packages/ai/src/providers/anthropic.ts"]
        Completions["packages/ai/src/providers/openai-completions.ts"]
        Codex["packages/ai/src/providers/openai-codex-responses.ts"]
        EventStream["AssistantMessageEventStream"]
    end

    Prompt --> Context
    Context --> Anthropic
    Context --> Completions
    Context --> Codex
    Model --> Anthropic
    Model --> Completions
    Model --> Codex
    Options --> Anthropic
    Options --> Completions
    Options --> Codex
    Anthropic --> EventStream
    Completions --> EventStream
    Codex --> EventStream
```

Sources: [packages/ai/src/providers/anthropic.ts:31-68](), [packages/ai/src/providers/openai-completions.ts:19-60](), [packages/ai/src/providers/openai-codex-responses.ts:31-66]()

---

## 4.1 Model Registry and Discovery

The catalog contains model metadata and compatibility dimensions, while provider-model code handles discovery for OpenAI-compatible endpoints. For example, `provider-models/openai-compat.ts` imports model descriptors, discovery helpers, identity resolution, and compatibility policies; it also maintains catalog-session state associated with a fetch implementation. [packages/ai/src/types.ts:1-3](), [packages/ai/src/stream.ts:47-64]()

For details on `ModelRegistry`, built-in models, dynamic discovery, custom `models.yml`, caching, and runtime providers, see [Model Registry and Discovery](#4.1).

Sources: [packages/ai/src/types.ts](), [packages/ai/src/stream.ts]()

---

## 4.2 Provider Implementations

Provider modules adapt shared model and request concepts to distinct protocols. The supplied implementations include Anthropic Messages, OpenAI-compatible chat completions, and OpenAI Codex Responses; their imports show shared message, tool, stream, and usage types alongside provider-specific wire and transformation modules. [packages/ai/src/providers/anthropic.ts:31-68](), [packages/ai/src/providers/openai-completions.ts:19-78](), [packages/ai/src/providers/openai-codex-responses.ts:31-50]()

### Diagram: Provider names mapped to implementation entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Request["Prompt, context, and selected model"]
    end

    subgraph "Code Entity Space"
        AnthropicModule["packages/ai/src/providers/anthropic.ts"]
        CompletionsModule["packages/ai/src/providers/openai-completions.ts"]
        CodexModule["packages/ai/src/providers/openai-codex-responses.ts"]
        AnthropicWire["anthropic-wire"]
        ChatWire["openai-chat-wire"]
        ResponsesWire["openai-responses-wire"]
        Events["AssistantMessageEventStream"]
    end

    Request --> AnthropicModule
    Request --> CompletionsModule
    Request --> CodexModule
    AnthropicModule --> AnthropicWire
    CompletionsModule --> ChatWire
    CodexModule --> ResponsesWire
    AnthropicModule --> Events
    CompletionsModule --> Events
    CodexModule --> Events
```

Sources: [packages/ai/src/providers/anthropic.ts:90-137](), [packages/ai/src/providers/openai-completions.ts:41-78](), [packages/ai/src/providers/openai-codex-responses.ts:63-79](), [packages/ai/src/providers/openai-codex-responses.ts:117-127]()

For supported providers and protocol differences, see [Provider Implementations](#4.2).

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-completions.ts](), [packages/ai/src/providers/openai-codex-responses.ts]()

---

## 4.3 Streaming and Events

Provider implementations import `AssistantMessageEventStream` and shared assistant-message event types, giving stream handling a common event representation across different wire protocols. The Anthropic and OpenAI-compatible implementations also use idle-iterator utilities; the Codex Responses implementation uses its own event and response-conversion helpers. [packages/ai/src/providers/anthropic.ts:42-68](), [packages/ai/src/providers/anthropic.ts:90-97](), [packages/ai/src/providers/openai-completions.ts:19-48](), [packages/ai/src/providers/openai-codex-responses.ts:63-79]()

For event types, timeouts, stream processing, and markup healing, see [Streaming and Events](#4.3).

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-completions.ts](), [packages/ai/src/providers/openai-codex-responses.ts]()

---

## 4.4 Message Transformation and Schema Normalization

Provider requests may require different message formats and tool schemas. The supplied modules reference message transformation and tool-call ID normalization, while OpenAI-compatible completions also imports schema adaptation and sanitization utilities. [packages/ai/src/providers/anthropic.ts:69-75](), [packages/ai/src/providers/anthropic.ts:152-157](), [packages/ai/src/providers/openai-completions.ts:52-60](), [packages/ai/src/providers/openai-completions.ts:124-129]()

For transformation pipelines, strict-mode schema handling, argument coercion, and vision guards, see [Message Transformation and Schema Normalization](#4.4).

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-completions.ts]()

---

## 4.5 Thinking and Reasoning

Reasoning behavior is represented through shared options and catalog metadata, then adapted to provider-specific request formats. The Anthropic provider imports effort-mapping utilities; the Codex Responses provider exposes reasoning and reasoning-summary options and uses catalog-supported effort information. [packages/ai/src/providers/anthropic.ts:8-12](), [packages/ai/src/providers/openai-codex-responses.ts:1-4](), [packages/ai/src/providers/openai-codex-responses.ts:165-180]()

For effort levels, automatic thinking classification, reasoning budgets, and signature preservation, see [Thinking and Reasoning](#4.5).

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-codex-responses.ts]()

---

## 4.6 Prompt Caching and Compatibility Rules

Prompt-caching behavior and compatibility are represented across provider utilities and catalog metadata. The catalog's generated model data includes prompt-cache fields, and compatibility rules identify the validation and adjustment paths used during request planning. Provider code imports cache-related helpers where needed. [packages/ai/src/providers/anthropic.ts:69-75](), [packages/ai/src/providers/openai-completions.ts:94-123](), [packages/ai/src/providers/openai-shared.ts:174-178]()

For cache retention, affinity, and the compatibility rules engine, see [Prompt Caching and Compatibility Rules](#4.6).

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-completions.ts](), [packages/ai/src/providers/openai-shared.ts]()

---

## 4.7 Authentication, Credentials and Usage Tracking

Provider modules import shared authentication and usage-related types and helpers. For example, the Anthropic provider references API-key lookup, OAuth-token detection, usage types, and provider-response handling; the OpenAI-compatible implementation also imports API-key lookup and usage-accounting helpers. [packages/ai/src/providers/anthropic.ts:12-28](), [packages/ai/src/providers/anthropic.ts:42-68](), [packages/ai/src/providers/openai-completions.ts:18-36](), [packages/ai/src/providers/openai-completions.ts:94-103]()

For credential stores, OAuth flows, ranking and blocking, usage providers, and gateway or broker servers, see [Authentication, Credentials and Usage Tracking](#4.7).

Sources: [packages/ai/src/providers/anthropic.ts](), [packages/ai/src/providers/openai-completions.ts]()

---

## Child Pages for Detail

- [Model Registry and Discovery](#4.1)
- [Provider Implementations](#4.2)
- [Streaming and Events](#4.3)
- [Message Transformation and Schema Normalization](#4.4)
- [Thinking and Reasoning](#4.5)
- [Prompt Caching and Compatibility Rules](#4.6)
- [Authentication, Credentials and Usage Tracking](#4.7)

Sources: [packages/ai/src/providers/anthropic.ts:31-68](), [packages/ai/src/providers/openai-completions.ts:19-60](), [packages/ai/src/stream.ts:47-64]()

---

