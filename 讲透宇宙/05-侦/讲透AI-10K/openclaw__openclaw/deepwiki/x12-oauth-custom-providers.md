<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page OAuth & Custom Providers · fetched 2026-11-19 -->

# OAuth & Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/sse-error-observation.txt](config/test-lines-allocations/sse-error-observation.txt)
- [config/test-lines-allocations/sse-pending-suffix.txt](config/test-lines-allocations/sse-pending-suffix.txt)
- [docs/ci/capacity.md](docs/ci/capacity.md)
- [docs/gateway/cli-backends.md](docs/gateway/cli-backends.md)
- [docs/plugins/cli-backend-plugins.md](docs/plugins/cli-backend-plugins.md)
- [extensions/anthropic/cli-backend.ts](extensions/anthropic/cli-backend.ts)
- [extensions/anthropic/cli-runtime-tasks.ts](extensions/anthropic/cli-runtime-tasks.ts)
- [extensions/anthropic/cli-runtime.protocol.test-support.ts](extensions/anthropic/cli-runtime.protocol.test-support.ts)
- [extensions/anthropic/cli-runtime.task-ownership.test.ts](extensions/anthropic/cli-runtime.task-ownership.test.ts)
- [extensions/anthropic/cli-runtime.test-support.ts](extensions/anthropic/cli-runtime.test-support.ts)
- [extensions/anthropic/cli-runtime.test.ts](extensions/anthropic/cli-runtime.test.ts)
- [extensions/anthropic/cli-runtime.yield.test.ts](extensions/anthropic/cli-runtime.yield.test.ts)
- [extensions/anthropic/cli-transport.ts](extensions/anthropic/cli-transport.ts)
- [extensions/anthropic/cli.runtime.ts](extensions/anthropic/cli.runtime.ts)
- [extensions/radius/stream.ts](extensions/radius/stream.ts)
- [packages/ai/src/transports/anthropic-sse-framing.test.ts](packages/ai/src/transports/anthropic-sse-framing.test.ts)
- [packages/ai/src/transports/openai-completions-replay.google-signatures.test.ts](packages/ai/src/transports/openai-completions-replay.google-signatures.test.ts)
- [packages/ai/src/transports/openai-responses-client.compact-http.test.ts](packages/ai/src/transports/openai-responses-client.compact-http.test.ts)
- [packages/ai/src/transports/openai-responses-client.ts](packages/ai/src/transports/openai-responses-client.ts)
- [packages/ai/src/transports/openai-responses-prompt-observer.test-support.ts](packages/ai/src/transports/openai-responses-prompt-observer.test-support.ts)
- [packages/ai/src/transports/openai-responses-prompt-role.test.ts](packages/ai/src/transports/openai-responses-prompt-role.test.ts)
- [packages/ai/src/transports/openai-responses-replay-internal.test.ts](packages/ai/src/transports/openai-responses-replay-internal.test.ts)
- [packages/ai/src/transports/openai-responses-replay-internal.ts](packages/ai/src/transports/openai-responses-replay-internal.ts)
- [packages/ai/src/transports/openai-responses-service-tier.test.ts](packages/ai/src/transports/openai-responses-service-tier.test.ts)
- [packages/ai/src/transports/openai-responses-stream-internal.ts](packages/ai/src/transports/openai-responses-stream-internal.ts)
- [packages/ai/src/transports/openai-responses-stream-observer-internal.test.ts](packages/ai/src/transports/openai-responses-stream-observer-internal.test.ts)
- [packages/ai/src/transports/openai-responses-stream-observer-internal.ts](packages/ai/src/transports/openai-responses-stream-observer-internal.ts)
- [packages/ai/src/transports/openai-responses-stream-parity.test.ts](packages/ai/src/transports/openai-responses-stream-parity.test.ts)
- [packages/ai/src/transports/openai-responses-stream-slots-internal.ts](packages/ai/src/transports/openai-responses-stream-slots-internal.ts)
- [packages/ai/src/transports/openai-responses-terminal-drain.test.ts](packages/ai/src/transports/openai-responses-terminal-drain.test.ts)
- [packages/ai/src/transports/transport-stream-shared.test.ts](packages/ai/src/transports/transport-stream-shared.test.ts)
- [packages/ai/src/transports/transport-stream-shared.ts](packages/ai/src/transports/transport-stream-shared.ts)
- [packages/ai/src/utils/llm-request-activity.test.ts](packages/ai/src/utils/llm-request-activity.test.ts)
- [packages/ai/src/utils/llm-request-activity.ts](packages/ai/src/utils/llm-request-activity.ts)
- [packages/llm-core/src/index.ts](packages/llm-core/src/index.ts)
- [packages/llm-core/src/utils/observe-async-iterator.test.ts](packages/llm-core/src/utils/observe-async-iterator.test.ts)
- [packages/llm-core/src/utils/observe-async-iterator.ts](packages/llm-core/src/utils/observe-async-iterator.ts)
- [scripts/bench-control-ui-dev-loop.mts](scripts/bench-control-ui-dev-loop.mts)
- [scripts/lib/build-artifact-cache.mts](scripts/lib/build-artifact-cache.mts)
- [scripts/lib/ci-node-test-capacity.mts](scripts/lib/ci-node-test-capacity.mts)
- [scripts/perf/agent-stream-update-layers.ts](scripts/perf/agent-stream-update-layers.ts)
- [scripts/perf/agent-stream-update-measure.md](scripts/perf/agent-stream-update-measure.md)
- [scripts/perf/model-stream-scheduler-measure.ts](scripts/perf/model-stream-scheduler-measure.ts)
- [scripts/perf/openai-sdk-stream-measure.ts](scripts/perf/openai-sdk-stream-measure.ts)
- [scripts/perf/openai-sse-decode-measure.ts](scripts/perf/openai-sse-decode-measure.ts)
- [src/agents/agent-bundle-mcp-materialize.lifecycle.test.ts](src/agents/agent-bundle-mcp-materialize.lifecycle.test.ts)
- [src/agents/agent-bundle-mcp-tools.request-boundary.test.ts](src/agents/agent-bundle-mcp-tools.request-boundary.test.ts)
- [src/agents/agent-tools.browser-loopback.test.ts](src/agents/agent-tools.browser-loopback.test.ts)
- [src/agents/cli-backends.ts](src/agents/cli-backends.ts)
- [src/agents/cli-runner/bundle-mcp.ts](src/agents/cli-runner/bundle-mcp.ts)
- [src/agents/cli-runner/execute-plugin-iterator.ts](src/agents/cli-runner/execute-plugin-iterator.ts)
- [src/agents/cli-runner/execute-plugin.policy.test.ts](src/agents/cli-runner/execute-plugin.policy.test.ts)
- [src/agents/cli-runner/execute-plugin.steered-transcript.ts](src/agents/cli-runner/execute-plugin.steered-transcript.ts)
- [src/agents/cli-runner/execute-plugin.steering.test.ts](src/agents/cli-runner/execute-plugin.steering.test.ts)
- [src/agents/cli-runner/execute-plugin.test.ts](src/agents/cli-runner/execute-plugin.test.ts)
- [src/agents/cli-runner/execute-plugin.ts](src/agents/cli-runner/execute-plugin.ts)
- [src/agents/cli-runner/prepare-tool-policy.ts](src/agents/cli-runner/prepare-tool-policy.ts)
- [src/agents/cli-runner/prepare.completion-tools.test.ts](src/agents/cli-runner/prepare.completion-tools.test.ts)
- [src/agents/cli-runner/prepare.existing-session.test.ts](src/agents/cli-runner/prepare.existing-session.test.ts)
- [src/agents/embedded-agent-runner/run/attempt.model-diagnostic-events.iterator.test.ts](src/agents/embedded-agent-runner/run/attempt.model-diagnostic-events.iterator.test.ts)
- [src/agents/embedded-agent-runner/run/llm-idle-timeout.codex-ws-chain.test.ts](src/agents/embedded-agent-runner/run/llm-idle-timeout.codex-ws-chain.test.ts)
- [src/agents/embedded-agent-runner/stream-resolution.ts](src/agents/embedded-agent-runner/stream-resolution.ts)
- [src/agents/model-runtime-aliases.test.ts](src/agents/model-runtime-aliases.test.ts)
- [src/agents/model-runtime-aliases.ts](src/agents/model-runtime-aliases.ts)
- [src/auto-reply/heartbeat-filter.test.ts](src/auto-reply/heartbeat-filter.test.ts)
- [src/auto-reply/heartbeat-filter.ts](src/auto-reply/heartbeat-filter.ts)
- [src/cli/capability-cli/model.auth-status.test.ts](src/cli/capability-cli/model.auth-status.test.ts)
- [src/cron/isolated-agent/run.cli-ownership.test.ts](src/cron/isolated-agent/run.cli-ownership.test.ts)
- [src/gateway/cli-session-history.claude-input.test.ts](src/gateway/cli-session-history.claude-input.test.ts)
- [src/gateway/cli-session-history.claude.ts](src/gateway/cli-session-history.claude.ts)
- [src/gateway/cli-session-history.paging.test.ts](src/gateway/cli-session-history.paging.test.ts)
- [src/gateway/cli-session-history.ts](src/gateway/cli-session-history.ts)
- [src/plugins/cli-backend.types.ts](src/plugins/cli-backend.types.ts)
- [src/plugins/management-service.policy-imports.test.ts](src/plugins/management-service.policy-imports.test.ts)
- [src/plugins/provider-auth-choices.test.ts](src/plugins/provider-auth-choices.test.ts)
- [src/plugins/provider-auth-input.test.ts](src/plugins/provider-auth-input.test.ts)
- [src/plugins/provider-auth-persistence.test.ts](src/plugins/provider-auth-persistence.test.ts)
- [src/plugins/provider-catalog.test.ts](src/plugins/provider-catalog.test.ts)
- [src/sessions/input-provenance.ts](src/sessions/input-provenance.ts)
- [src/sessions/session-controller.message-injection.ts](src/sessions/session-controller.message-injection.ts)
- [test/scripts/build-all.test.ts](test/scripts/build-all.test.ts)
- [test/scripts/ci-node-test-capacity.test.ts](test/scripts/ci-node-test-capacity.test.ts)
- [test/scripts/docker-e2e-observability.test.ts](test/scripts/docker-e2e-observability.test.ts)
- [ui/src/pages/config/route.test.ts](ui/src/pages/config/route.test.ts)

</details>



This page covers the OAuth plugin architecture, provider extensions, and authentication strategies in OpenClaw [docs/plugins/sdk-provider-plugins.md:1-12](). It details how OpenClaw interacts with external model providers (such as Google Gemini CLI, Qwen, Venice, OpenAI, xAI, Amazon Bedrock, LM Studio, Ollama, `llama.cpp`, and Anthropic) via normalized runtime hooks, dynamic model catalogs, and authentication resolution hierarchies [docs/providers/anthropic.md:9-13](), [src/agents/sessions/model-registry.ts:1-3]().

---

## Authentication & Provider Architecture

OpenClaw supports multiple authentication strategies for model providers, ranging from static API keys and setup tokens to OAuth profiles and CLI-backed native execution [docs/providers/anthropic.md:9-13]().

### Authentication Modes

*   **API Key**: Standard bearer token or header-based key resolved from environment variables or configuration profiles (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) [docs/providers/anthropic.md:11-12]().
*   **OAuth & Setup Tokens**: Handled via secure profile storage (`AuthProfileStore`) and credential import pipelines [docs/plugins/sdk-provider-plugins.md:31-45](), [docs/providers/anthropic.md:159-164]().
*   **CLI-Backed Auth**: Integration with external execution binaries such as `claude-cli` or Google Gemini CLI. These tools manage their own token refresh cycles while OpenClaw interfaces through JSON-RPC or direct process transport [docs/providers/anthropic.md:12-19]().
*   **Synthetic Auth**: Local model runtimes (such as Ollama or local inference runners) use synthetic authentication markers when operating in trusted local environments [extensions/ollama/src/stream.runtime.ts:19-20]().

### Auth Resolution Flow

The agent runtime resolves model requests into authenticated transports using provider-specific resolution hooks and credential stores.

**Code Entity Space: Auth & Provider Mapping**

| System Name | Code Entity | File |
| :--- | :--- | :--- |
| **Model Provider Plugin** | `ProviderPlugin` | [src/agents/model-auth-provider.ts:1-15]() |
| **Auth Profile Storage** | `AuthProfileStore` / `ensureAuthProfileStore` | [src/agents/models-config.providers.implicit.ts:31-32]() |
| **Claude CLI Status Probe** | `probeClaudeCliAuthStatus` | [extensions/anthropic/index.test.ts:17-25]() |
| **Model Registry** | `ModelRegistry` | [src/agents/sessions/model-registry.ts:184-184]() |

**Provider Auth Resolution Diagram**
```mermaid
graph TD
    subgraph "Auth_Resolution_Pipeline"
        resolveImplicitProviders["resolveImplicitProviders()"]
        ensureAuthProfileStore["ensureAuthProfileStore()"]
        ModelRegistry["ModelRegistry"]
    end

    subgraph "Credential_Storage"
        ApiKey["Environment Keys"]
        OAuthToken["AuthProfileStore"]
        CLICreds["CLI Backend (Claude/Gemini)"]
    end

    subgraph "Execution_Transports"
        ProviderStream["ProviderStreamFn"]
        AnthropicStream["streamAnthropic()"]
        BedrockStream["streamBedrock()"]
    end

    resolveImplicitProviders --> ensureAuthProfileStore
    ensureAuthProfileStore --> OAuthToken
    ModelRegistry --> ApiKey
    ApiKey --> ProviderStream
    OAuthToken --> AnthropicStream
    CLICreds --> BedrockStream
```
Sources: [src/agents/models-config.providers.implicit.ts:27-32](), [src/agents/sessions/model-registry.ts:184-190](), [extensions/anthropic/index.test.ts:17-30]()

---

## Custom Provider Implementations

OpenClaw allows plugins to define custom provider behaviors, including dynamic model discovery, custom stream wrappers, and specialized protocol handlers.

### OpenAI
The OpenAI extension manages standard API keys, ChatGPT session authentication, and Codex responses [src/agents/model-auth-provider.ts:1-20](), [packages/ai/src/providers/openai-chatgpt-responses.ts:66-67]().
*   **Model Catalog & Discovery**: Dynamically queries endpoint providers and caches models with configurable TTLs.
*   **Reasoning & Effort Mapping**: Supports advanced reasoning effort configuration across supported model families [packages/ai/src/providers/openai-chatgpt-responses.ts:110-113]().

### Anthropic
The Anthropic extension supports direct API keys, setup tokens (`sk-ant-oat01-`), and native Claude CLI reuse [docs/providers/anthropic.md:9-13](), [docs/providers/anthropic.md:159-164]().
*   **CLI Integration**: Interfaces with the installed `claude` executable (`claude-cli`) using non-secret route markers without persisting native login tokens [docs/providers/anthropic.md:112-118]().
*   **Cost & Usage Tracking**: Detects admin keys (`ANTHROPIC_ADMIN_KEY`) to fetch organization cost metrics from Anthropic's Usage and Cost API [docs/providers/anthropic.md:20-23]().

### Google Gemini CLI
The Google Gemini CLI integration allows OpenClaw to leverage local Gemini tool execution and CLI-managed credentials, integrating through runtime discovery hooks.

### Qwen
The Qwen provider integrates Alibaba Cloud's Qwen model family, normalizing schemas and endpoint payloads into OpenClaw's canonical model catalog.

### Venice
The Venice provider supports custom base URLs and specialized API endpoint configurations for Venice-hosted models.

### xAI
The xAI provider integrates Grok models and supports reasoning features alongside web search extensions.

### Amazon Bedrock
The Amazon Bedrock extension uses the Bedrock Converse API (`BedrockRuntimeClient`, `ConverseStreamCommand`) to stream text, tool calls, caching points, and reasoning output [extensions/amazon-bedrock/stream.runtime.ts:5-20]().

### LM Studio
The LM Studio extension provides local server setup and model discovery via `/api/v1/models`, enabling seamless connection to locally hosted weights (such as GGUF or MLX models) with fallback token counting from `timings` metadata [docs/providers/lmstudio.md:9-126]().

### Ollama
The Ollama provider supports native `/api/chat` transport as well as a legacy OpenAI-compatible mode, managing model-specific context windows (`num_ctx`), streaming options, and thinking configuration [docs/providers/ollama/advanced.md:19-110](), [extensions/ollama/src/stream.runtime.ts:178-189]().

### `llama.cpp`
The `llama.cpp` integration supports managed local servers or external `llama-server` instances via OpenAI-compatible endpoints, handling automated model downloads, hardware-based model recommendations, and backend execution mapping [docs/plugins/llama-cpp.md:13-113]().

Sources: [docs/providers/anthropic.md:9-165](), [extensions/amazon-bedrock/stream.runtime.ts:1-30](), [docs/providers/lmstudio.md:9-130](), [docs/providers/ollama/advanced.md:15-115](), [docs/plugins/llama-cpp.md:13-115]()

---

## Transport Implementations in `packages/ai`

The `packages/ai` package hosts core transport and provider execution code.

*   **Anthropic Messages Transport**: Implements native SSE stream parsing, compaction replay protocols, thinking budget mapping, and prompt cache control headers [packages/ai/src/transports/anthropic-transport-stream.ts:10-67](), [packages/ai/src/providers/anthropic.ts:133-163](). The `createAnthropicMessagesTransportStreamFn` function [packages/ai/src/transports/anthropic-transport-stream.test.ts:79-79]() is responsible for creating the streaming transport. It handles various aspects like `RequestTransportConfig` [packages/ai/src/transports/anthropic-transport-stream.test.ts:98-103]() for proxy and TLS settings, and `MODEL_PROVIDER_REQUEST_TRANSPORT_SYMBOL` [packages/ai/src/transports/anthropic-transport-stream.test.ts:104-106]() for attaching transport configurations to models. The transport also manages SSE event serialization and deserialization, including `anthropicMessageStart`, `anthropicMessageDelta`, `anthropicContentBlockStart`, and `anthropicContentBlockDelta` [packages/ai/src/transports/anthropic-transport-stream.test.ts:130-147]().
*   **Bedrock Converse Runtime**: Maps messages, cache tokens, and tools into Bedrock-native structures while handling streaming error mitigation [extensions/amazon-bedrock/stream.runtime.ts:1-57]().
*   **OpenAI Completions Stream**: Processes standard OpenAI-compatible chunks, recovering token counts, tool calls, and structured reasoning outputs via `processCompletionsStream()` [packages/ai/src/transports/openai-completions-stream.ts:101-115]().
*   **Prompt Caching Frameworks**: Manages cache retention policies (`cacheRetention: "short" | "long" | "none"`) and header optimizations for cost and latency reduction [docs/reference/prompt-caching.md:39-58]().

Sources: [packages/ai/src/transports/anthropic-transport-stream.ts:1-25](), [extensions/amazon-bedrock/stream.runtime.ts:1-40](), [docs/reference/prompt-caching.md:39-66](), [packages/ai/src/transports/anthropic-transport-stream.test.ts:79-147](), [packages/ai/src/transports/openai-completions-stream.ts:101-120]()

---

## Event Bridge & Transcript Projection

Custom providers map external streaming responses and non-standard event payloads into canonical `AssistantMessage` structures and streaming deltas.

**Code Entity Space: Event Mapping**

| Source Event | OpenClaw Projection | File |
| :--- | :--- | :--- |
| `assistant.message` | `AssistantMessage` | [extensions/amazon-bedrock/stream.runtime.ts:171-187]() |
| `usage` | `AssistantUsageSnapshot` | [packages/ai/src/transports/anthropic-transport-stream.ts:1-5]() |
| `model.catalog` | `ProviderRuntimeModel` | [src/agents/model-auth-provider.ts:1-5]() |

**Custom Provider Execution Flow**
```mermaid
sequenceDiagram
    participant AR as "embedded-agent-runner"
    participant TS as "streamAnthropic()"
    participant EX as "External Model API / CLI"
    
    AR->>TS: streamAnthropic(model, context, options)
    TS->>EX: HTTP POST /v1/messages or Subprocess
    EX-->>TS: Server-Sent Events (SSE)
    
    loop Stream Deltas
        EX-->>TS: content_block_delta
        TS->>AR: AssistantMessageEventStream.push(delta)
    end
    
    EX-->>TS: message_stop
    TS->>TS: finalizeTransportStream()
    TS-->>AR: AssistantMessage (Complete)
```
Sources: [packages/ai/src/transports/anthropic-transport-stream.ts:1-15](), [packages/ai/src/providers/anthropic.ts:133-185](), [extensions/anthropic/index.test.ts:139-150]()

---

