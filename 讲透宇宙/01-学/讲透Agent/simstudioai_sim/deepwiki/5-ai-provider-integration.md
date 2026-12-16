<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 5 AI Provider Integration · fetched 2026-11-13 -->

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/workflows/blocks/agent.mdx](apps/docs/content/docs/workflows/blocks/agent.mdx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/combobox/combobox.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/combobox/combobox.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/selector-combobox/selector-combobox.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/selector-combobox/selector-combobox.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/selector-input/selector-input.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/selector-input/selector-input.tsx)
- [apps/sim/blocks/blocks/agent.ts](apps/sim/blocks/blocks/agent.ts)
- [apps/sim/blocks/blocks/evaluator.ts](apps/sim/blocks/blocks/evaluator.ts)
- [apps/sim/blocks/blocks/router.ts](apps/sim/blocks/blocks/router.ts)
- [apps/sim/blocks/blocks/translate.ts](apps/sim/blocks/blocks/translate.ts)
- [apps/sim/executor/constants.ts](apps/sim/executor/constants.ts)
- [apps/sim/executor/handlers/agent/agent-handler.test.ts](apps/sim/executor/handlers/agent/agent-handler.test.ts)
- [apps/sim/executor/handlers/agent/agent-handler.ts](apps/sim/executor/handlers/agent/agent-handler.ts)
- [apps/sim/executor/handlers/agent/types.ts](apps/sim/executor/handlers/agent/types.ts)
- [apps/sim/executor/handlers/evaluator/evaluator-handler.test.ts](apps/sim/executor/handlers/evaluator/evaluator-handler.test.ts)
- [apps/sim/executor/handlers/evaluator/evaluator-handler.ts](apps/sim/executor/handlers/evaluator/evaluator-handler.ts)
- [apps/sim/executor/handlers/router/router-handler.test.ts](apps/sim/executor/handlers/router/router-handler.test.ts)
- [apps/sim/executor/handlers/router/router-handler.ts](apps/sim/executor/handlers/router/router-handler.ts)
- [apps/sim/executor/utils/credential-token.ts](apps/sim/executor/utils/credential-token.ts)
- [apps/sim/executor/utils/vertex-credential.test.ts](apps/sim/executor/utils/vertex-credential.test.ts)
- [apps/sim/executor/utils/vertex-credential.ts](apps/sim/executor/utils/vertex-credential.ts)
- [apps/sim/lib/tokenization/constants.ts](apps/sim/lib/tokenization/constants.ts)
- [apps/sim/providers/anthropic/core.ts](apps/sim/providers/anthropic/core.ts)
- [apps/sim/providers/attachments.ts](apps/sim/providers/attachments.ts)
- [apps/sim/providers/cost-policy.test.ts](apps/sim/providers/cost-policy.test.ts)
- [apps/sim/providers/cost-policy.ts](apps/sim/providers/cost-policy.ts)
- [apps/sim/providers/index.test.ts](apps/sim/providers/index.test.ts)
- [apps/sim/providers/index.ts](apps/sim/providers/index.ts)
- [apps/sim/providers/models.test.ts](apps/sim/providers/models.test.ts)
- [apps/sim/providers/models.ts](apps/sim/providers/models.ts)
- [apps/sim/providers/openai/usage.test.ts](apps/sim/providers/openai/usage.test.ts)
- [apps/sim/providers/registry.ts](apps/sim/providers/registry.ts)
- [apps/sim/providers/types.ts](apps/sim/providers/types.ts)
- [apps/sim/providers/utils.test.ts](apps/sim/providers/utils.test.ts)
- [apps/sim/providers/utils.ts](apps/sim/providers/utils.ts)
- [apps/sim/tools/llm/chat.ts](apps/sim/tools/llm/chat.ts)
- [packages/emcn/src/components/wizard/wizard.tsx](packages/emcn/src/components/wizard/wizard.tsx)

</details>



This document provides a high-level overview of Sim Studio's AI Provider Integration system, which enables seamless multi-provider support across 30+ AI models from over 15 vendors. The system unifies these diverse AI model providers under a consistent interface for workflow execution and agent operations. Integration includes key areas such as provider abstraction, model routing, capability detection, cost calculation, streaming response handling, tool execution, and secure API key management including Bring Your Own Key (BYOK).

For implementation specifics and detailed technical information, refer to the linked child pages.

---

## Provider Architecture Overview

Sim Studio adopts a plugin-based AI provider architecture. Each AI provider implements a standardized `ProviderConfig` interface, defined in `apps/sim/providers/types.ts` [apps/sim/providers/types.ts:53-64](), which abstracts away provider-specific details such as API payload formats, authentication, and feature differences. This abstraction allows the workflow execution engine and Agent blocks to interact uniformly with multiple providers.

Requests are issued via the central `executeProviderRequest` function defined in `apps/sim/providers/index.ts`, which internally uses the `getProviderExecutor` registry from `apps/sim/providers/registry.ts` to locate the appropriate provider implementation [apps/sim/providers/registry.ts:1-21](). This design enables flexible model-to-provider routing and makes it easy to integrate new providers.

```mermaid
graph TB
    subgraph "Workflow Layer"
        AgentBlockHandler["AgentBlockHandler<br>(apps/sim/executor/handlers/agent/agent-handler.ts)"]
        ProviderRequest["ProviderRequest<br>(apps/sim/providers/types.ts)"]
    end

    subgraph "Unified Provider Interface"
        ExecuteProviderRequest["executeProviderRequest()<br>(apps/sim/providers/index.ts)"]
        ProviderRegistry["getProviderExecutor()<br>(apps/sim/providers/registry.ts)"]
    end

    subgraph "Provider Implementations"
        OpenAIProvider["openaiProvider<br>(apps/sim/providers/openai/index.ts)"]
        AnthropicProvider["anthropicProvider<br>(apps/sim/providers/anthropic/core.ts)"]
        VLLMProvider["vllmProvider<br>(apps/sim/providers/vllm/index.ts)"]
        AzureProvider["azureOpenAIProvider<br>(apps/sim/providers/azure-openai/index.ts)"]
    end

    AgentBlockHandler --> ProviderRequest
    ProviderRequest --> ExecuteProviderRequest
    ExecuteProviderRequest --> ProviderRegistry
    ProviderRegistry --> OpenAIProvider
    ProviderRegistry --> AnthropicProvider
    ProviderRegistry --> VLLMProvider
    ProviderRegistry --> AzureProvider
```

Sources: [apps/sim/providers/types.ts:53-64](), [apps/sim/providers/registry.ts:1-21](), [apps/sim/executor/handlers/agent/agent-handler.ts:1-171]()

---

## Supported Providers

Sim Studio supports a comprehensive set of AI providers, each wrapping vendor-specific SDKs or APIs under a unified interface. Supported vendors include OpenAI, Anthropic, Google Gemini, Vertex AI, Azure (OpenAI and Anthropic deployments), Bedrock, Mistral, Ollama, vLLM, and more.

Provider adapters translate the canonical `ProviderRequest` schemas into their native calls [apps/sim/providers/types.ts:193-221](). For example, OpenAI and Anthropic adapters utilize official SDKs, while Ollama and vLLM providers use custom HTTP or OpenAI-compatible transports.

```mermaid
graph LR
    ProviderRequest["ProviderRequest<br>(apps/sim/providers/types.ts)"] --> ProviderRegistry["getProviderExecutor()<br>(apps/sim/providers/registry.ts)"]

    ProviderRegistry --> OpenAI["OpenAI SDK<br>(openaiProvider)"]
    ProviderRegistry --> Anthropic["Anthropic SDK<br>(anthropicProvider)"]
    ProviderRegistry --> VLLM["OpenAI-Compatible Transport<br>(vllmProvider)"]
    ProviderRegistry --> Ollama["Ollama HTTP API<br>(ollamaProvider)"]
```

Sources: [apps/sim/providers/types.ts:193-221](), [apps/sim/providers/registry.ts:1-21]()

---

## Model Registry & Capabilities

The single source of truth regarding models and providers is the `PROVIDER_DEFINITIONS` object in `apps/sim/providers/models.ts`. It includes comprehensive metadata for each provider and its models: model IDs, pricing information, context windows, release dates, deprecation/sunset status, and detailed capabilities flags such as temperature ranges, tool usage control, prompt caching, reasoning effort levels, verbosity, memory support, and native structured output support [apps/sim/providers/models.ts:40-121]().

This metadata drives UI model pickers, feature gating, cost calculation, and capability detection.

```mermaid
graph TB
    PROVIDER_DEFINITIONS["PROVIDER_DEFINITIONS<br>(apps/sim/providers/models.ts)"] --> ModelCapabilities["ModelCapabilities<br>{temperature, toolUsageControl, thinking, memory}"]
    PROVIDER_DEFINITIONS --> PricingInfo["ModelPricing<br>{input, output, cachedInput, tieredPricing}"]
    PROVIDER_DEFINITIONS --> SunsetStatus["Sunset Status<br>{legacy, deprecated}"]
```

Sources: [apps/sim/providers/models.ts:40-121](), [apps/sim/providers/utils.ts:29-43]()

---

## Cost Calculation & Billing

Token usage and cost calculation are fundamental for billing and cost management. The system dynamically calculates cost using token counts (input, output, cache reads/writes) in combination with pricing tiers defined per model in `PROVIDER_DEFINITIONS` [apps/sim/providers/models.ts:101-121]().

The `calculateCost` utility (found in provider utils and tested in `apps/sim/providers/utils.test.ts`) converts token usage into monetary and credit costs [apps/sim/providers/utils.test.ts:25-41](). Specific rules account for BYOK usage to exempt platform billing, and fallback pricing when model details are unavailable [apps/sim/providers/types.ts:112-118]().

```mermaid
graph LR
    ProviderResponse["ProviderResponse<br>{tokens: {input, output, cacheRead}}"] --> CostCalculation["calculateCost()<br>(apps/sim/providers/utils.ts)"]
    ModelPricing["ModelPricing<br>(apps/sim/providers/models.ts)"] --> CostCalculation
    CostCalculation --> BillingAttribution["Credit Conversion<br/>(apps/sim/lib/billing/credits/conversion.ts)"]
```

Sources: [apps/sim/providers/models.ts:101-121](), [apps/sim/providers/utils.test.ts:25-41](), [apps/sim/providers/types.ts:112-118]()

---

## Streaming & Response Handling

To support low-latency and interactive workflows, Sim Studio providers can return streaming executions. The `executeRequest` interface supports synchronous responses (`ProviderResponse`) or asynchronous streaming via a `StreamingExecution` wrapper [apps/sim/providers/types.ts:60-64]().

Streaming uses Server-Sent Events (SSE) or reactive streams to deliver incremental responses, tooling event signals, and timing information. The platform normalizes varied streaming data into uniform content blocks, token counts, and timing segments for consistent consumption by the execution engine and UI [apps/sim/providers/types.ts:85-121]().

```mermaid
graph LR
    executeRequest["executeRequest()<br>(apps/sim/providers/types.ts)"] --> StreamingCheck{"Stream Enabled?"}
    StreamingCheck -->|Yes| StreamingExecution["StreamingExecution<br/>{stream, eventHandlers}"]
    StreamingCheck -->|No| StdResponse["ProviderResponse<br/>{content, tokens, cost}"]
```

Sources: [apps/sim/providers/types.ts:60-64](), [apps/sim/providers/types.ts:85-121]()

---

## Tool Execution in Agents

Agent blocks orchestrate complex workflows involving multiple tool calls. Tools embedded within an agent block are resolved into `ProviderToolConfig` schemas that define parameter structure, usage control, and JSON decoding [apps/sim/providers/types.ts:125-165]().

During execution (`AgentBlockHandler` in `apps/sim/executor/handlers/agent/agent-handler.ts`), models can emit tool invocation requests via special `tool_calls` arrays in responses. The platform executes these via `executeProviderTool` (in `apps/sim/providers/runtime-context.ts`), then feeds back the results as context to the model, iterating up to `MAX_TOOL_ITERATIONS` to complete multi-turn tool interactions [apps/sim/executor/handlers/agent/agent-handler.ts:107-114](), [apps/sim/providers/anthropic/core.ts:7-38]().

```mermaid
graph TB
    AgentBlockHandler["AgentBlockHandler<br>(apps/sim/executor/handlers/agent/agent-handler.ts)"] --> ModelToolCalls["LLM emits tool_calls<br/>(ProviderResponse.toolCalls)"]
    ModelToolCalls --> ToolExecution["executeProviderTool()<br>(apps/sim/providers/runtime-context.ts)"]
    ToolExecution --> FeedbackLoop["Feed tool output back into model context<br>(Iterate until MAX_TOOL_ITERATIONS)"]
```

Sources: [apps/sim/providers/types.ts:125-165](), [apps/sim/executor/handlers/agent/agent-handler.ts:107-114](), [apps/sim/providers/anthropic/core.ts:7-38]()

---

## API Key Management & BYOK

API key management supports both platform-hosted key rotation and user-supplied keys, with special logic for Bring Your Own Key (BYOK) workflows that exclude executions from platform billing.

The `getApiKey` function in `apps/sim/providers/utils.ts` centralizes API key resolution. In hosted deployments, keys for primary providers like OpenAI and Anthropic can be rotated automatically on the server side, while user keys override rotation or are required for other providers [apps/sim/providers/utils.test.ts:47-120](). Model and provider metadata determine whether a rotated key is required or optional.

```mermaid
graph LR
    Request["ProviderRequest<br/>{apiKey, BYOK flag}"] --> HostedCheck{"Is Hosted Environment?"}
    HostedCheck -->|Yes| KeyRotation["getRotatingApiKey()<br>(Server-rotated keys)"]
    HostedCheck -->|No| UserKey["Use user-provided API key or fallback"]
```

Sources: [apps/sim/providers/utils.test.ts:47-120](), [apps/sim/providers/types.ts:193-221]()

---

## Child Pages

For detailed technical explanations and implementation specifics, please visit the following child pages:

- [Provider System Architecture](#5.1) — Provider abstraction layer, model routing, and execution interface.
- [Supported Providers](#5.2) — Documentation of each provider adapter, including OpenAI, Anthropic, Gemini, Azure, Bedrock, Mistral, Ollama, and vLLM.
- [Model Registry & Capabilities](#5.3) — The `PROVIDER_DEFINITIONS` registry, model feature detection, and lifecycle statuses.
- [Cost Calculation & Billing](#5.4) — Token-based cost calculation, pricing tiers, BYOK billing policies.
- [Streaming & Response Handling](#5.5) — Streaming execution mechanics, SSE events, response normalization.
- [Tool Execution in Agents](#5.6) — Agent tool calling strategies, schema generation, usage control.
- [API Key Management & BYOK](#5.7) — API key rotation, load balancing, bring-your-own-key.

---

Sources Summary:  
[apps/sim/providers/types.ts:53-64](), [apps/sim/providers/registry.ts:1-21](), [apps/sim/executor/handlers/agent/agent-handler.ts:1-171](), [apps/sim/providers/models.ts:40-121](), [apps/sim/providers/utils.test.ts:25-120](), [apps/sim/providers/utils.ts:29-43]()

---

