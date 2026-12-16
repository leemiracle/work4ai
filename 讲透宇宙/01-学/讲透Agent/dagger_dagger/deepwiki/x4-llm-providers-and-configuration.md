<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page LLM Providers and Configuration · fetched 2026-11-13 -->

# LLM Providers and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Changed-20261002-193000.yaml](.changes/unreleased/Changed-20261002-193000.yaml)
- [.changes/unreleased/Fixed-20260930-180000.yaml](.changes/unreleased/Fixed-20260930-180000.yaml)
- [core/llm_anthropic.go](core/llm_anthropic.go)
- [core/llm_anthropic_test.go](core/llm_anthropic_test.go)
- [core/llm_auth_test.go](core/llm_auth_test.go)
- [core/llm_credential.go](core/llm_credential.go)
- [core/llm_credential_test.go](core/llm_credential_test.go)
- [core/llm_google.go](core/llm_google.go)
- [core/llm_google_test.go](core/llm_google_test.go)
- [core/llm_modelcatalog.go](core/llm_modelcatalog.go)
- [core/llm_modelcatalog_test.go](core/llm_modelcatalog_test.go)
- [core/llm_openai.go](core/llm_openai.go)
- [core/llm_openai_cache_test.go](core/llm_openai_cache_test.go)
- [core/llm_openai_codex.go](core/llm_openai_codex.go)
- [core/llm_otel.go](core/llm_otel.go)
- [core/llm_otel_test.go](core/llm_otel_test.go)
- [core/llm_router.go](core/llm_router.go)
- [core/llm_test.go](core/llm_test.go)
- [core/modelcatalog/modelcatalog.go](core/modelcatalog/modelcatalog.go)
- [core/modelcatalog/modelcatalog_test.go](core/modelcatalog/modelcatalog_test.go)
- [core/schema/llm_auth_test.go](core/schema/llm_auth_test.go)
- [engine/client/secretprovider/env.go](engine/client/secretprovider/env.go)
- [engine/client/secretprovider/env_test.go](engine/client/secretprovider/env_test.go)
- [engine/client/secretprovider/llmconfig.go](engine/client/secretprovider/llmconfig.go)
- [engine/llm_config.go](engine/llm_config.go)
- [hack/designs/llm-config-transport.md](hack/designs/llm-config-transport.md)
- [internal/cmd/dagger/llm_config.go](internal/cmd/dagger/llm_config.go)
- [internal/cmd/dagger/llm_config_test.go](internal/cmd/dagger/llm_config_test.go)
- [internal/cmd/dagger/llmconfig/config.go](internal/cmd/dagger/llmconfig/config.go)
- [internal/cmd/dagger/llmconfig/config_test.go](internal/cmd/dagger/llmconfig/config_test.go)
- [internal/cmd/dagger/llmconfig/models.go](internal/cmd/dagger/llmconfig/models.go)
- [internal/cmd/dagger/llmconfig/models_test.go](internal/cmd/dagger/llmconfig/models_test.go)
- [internal/cmd/dagger/llmconfig/oauth.go](internal/cmd/dagger/llmconfig/oauth.go)
- [internal/cmd/dagger/llmconfig/oauth_openai.go](internal/cmd/dagger/llmconfig/oauth_openai.go)
- [internal/cmd/dagger/llmconfig/oauth_refresh_test.go](internal/cmd/dagger/llmconfig/oauth_refresh_test.go)
- [internal/cmd/dagger/llmconfig/oauth_server.go](internal/cmd/dagger/llmconfig/oauth_server.go)
- [internal/cmd/dagger/llmconfig/setup.go](internal/cmd/dagger/llmconfig/setup.go)
- [internal/cmd/dagger/llmconfig/wire.go](internal/cmd/dagger/llmconfig/wire.go)
- [internal/cmd/dagger/llmconfig/wire_test.go](internal/cmd/dagger/llmconfig/wire_test.go)
- [sdk/elixir/lib/dagger/gen/agent.ex](sdk/elixir/lib/dagger/gen/agent.ex)
- [sdk/elixir/lib/dagger/gen/llm.ex](sdk/elixir/lib/dagger/gen/llm.ex)
- [sdk/elixir/lib/dagger/gen/llm_message_origin.ex](sdk/elixir/lib/dagger/gen/llm_message_origin.ex)
- [sdk/elixir/lib/dagger/gen/llm_message_origin_input.ex](sdk/elixir/lib/dagger/gen/llm_message_origin_input.ex)
- [sdk/php/generated/Agent.php](sdk/php/generated/Agent.php)
- [sdk/php/generated/LLM.php](sdk/php/generated/LLM.php)
- [sdk/php/generated/LLMMessageOrigin.php](sdk/php/generated/LLMMessageOrigin.php)
- [sdk/php/generated/LLMMessageOriginInput.php](sdk/php/generated/LLMMessageOriginInput.php)

</details>



## Purpose and Scope

This document details the multi-provider LLM integration layer within Dagger. It covers how Dagger abstracts large language model providers (Anthropic, OpenAI, OpenAI Responses/Codex, Google Gemini, and local/custom engines), routes conversations based on model names and configuration preferences, resolves credentials and subscription OAuth tokens via the `llmconfig` subsystem, and maps universal content blocks (including multimodal media) to provider-specific wire formats.

---

## 1. Provider Architecture and Client Implementations

Dagger implements a unified `LLMClient` interface across multiple backend provider SDKs. Each provider encapsulates authentication, streaming/non-streaming execution, telemetry wrapping, and format conversion.

### Anthropic
Implemented in `core/llm_anthropic.go`, the Anthropic client wraps the official Anthropic SDK (`github.com/anthropics/anthropic-sdk-go`) [core/llm_anthropic.go:11-12](). It supports standard API keys and subscription OAuth tokens (Claude Code identity headers, beta flags `anthropic-beta: claude-code-20250219,oauth-2025-04-20`, and specific user-agents) [core/llm_anthropic.go:42-64](). Extended thinking and prompt caching (`cache_control`) are natively integrated into its query pipeline [core/llm_anthropic.go:79-151]().

### OpenAI and OpenAI Responses (Codex)
OpenAI integration is split into standard chat completions and the newer Responses API:
* **OpenAI Chat Client (`core/llm_openai.go`)**: Wraps `github.com/openai/openai-go/v3` [core/llm_openai.go:11] for chat completions, supporting Azure OpenAI endpoints and streaming toggles [core/llm_openai.go:35-58]().
* **OpenAI Responses / Codex Client (`core/llm_openai_codex.go`)**: Implements `OpenAIResponsesClient` for the OpenAI Responses API and ChatGPT backend (`chatgpt.com/backend-api/codex/responses`) using bearer tokens, `chatgpt-account-id` extraction from JWTs, and turn-state tracking (`x-codex-turn-state` headers for prompt cache sticky routing) [core/llm_openai_codex.go:25-103]().

### Google Gemini
Implemented in `core/llm_google.go`, the Google client wraps the official Google GenAI SDK (`google.golang.org/genai`) [core/llm_google.go:21]. It converts universal Dagger tools into `genai.FunctionDeclaration` objects and maps historical content blocks and tool execution results into `genai.Content` slices [core/llm_google.go:44-209]().

### Local and Custom Providers
Local engines (such as Ollama or vLLM running locally) are routed through OpenAI-compatible or Anthropic-compatible protocol layers by specifying `api_compat = "openai"` or `"anthropic"` alongside a local `base_url` [core/llm_test.go:84-90, internal/cmd/dagger/llmconfig/config.go:105-108]().

```mermaid
graph TD
    subcode[Code Entity Space]
    LC[LLMClient interface] --> AC[AnthropicClient core/llm_anthropic.go]
    LC --> OAC[OpenAIClient core/llm_openai.go]
    LC --> ORC[OpenAIResponsesClient core/llm_openai_codex.go]
    LC --> GC[GenaiClient core/llm_google.go]
    
    AC -->|anthropic-sdk-go| ANTH[Anthropic API]
    OAC -->|openai-go| OAI[OpenAI API / Azure]
    ORC -->|openai-go/responses| CODEX[Codex / Responses API]
    GC -->|google.golang.org/genai| GEM[Google Gemini API]
```
Sources: [core/llm_anthropic.go:11-77](), [core/llm_openai.go:19-58](), [core/llm_openai_codex.go:25-130](), [core/llm_google.go:24-42]()

---

## 2. Model Catalog and Router

The LLM Router (`core/llm_router.go`) manages provider selection, fallback configurations, default models, and credential endpoints.

### `NewLLMRouter` and Routing Logic
`NewLLMRouter` initializes the routing table from `engine.LLMConfig` [core/llm_test.go:41-46]. When a conversation executes a query, `LLMRouter.Route` matches the requested model name against configured provider namespaces or model catalogs (`core/modelcatalog/modelcatalog.go`) to select the appropriate `LLMEndpoint`.

```mermaid
graph TD
    subcode[Code Entity Space]
    RQ[Query.LLM / LLM.withModel] --> NR[NewLLMRouter core/llm_router.go]
    NR --> RT[LLMRouter.Route model, provider]
    RT -->|Anthropic Model| AC[AnthropicClient]
    RT -->|OpenAI Model| OAC[OpenAIClient]
    RT -->|Codex / ChatGPT| ORC[OpenAIResponsesClient]
    RT -->|Gemini Model| GC[GenaiClient]
```
Sources: [core/llm_test.go:39-46](), [core/modelcatalog/modelcatalog.go:1]()

---

## 3. Configuration Assembly and `llmconfig` Wiring

LLM configuration is aggregated from three primary sources: environment variables, local project `.env` files, and the user-level configuration file (`~/.config/dagger/config.toml`) [internal/cmd/dagger/llm_config.go:27-48]().

### Configuration Assembly (`llmconfig.Assemble`)
`assembleLLMConfig` invokes `llmconfig.Assemble(cwd)`, which parses project-level `.env` overrides and user config settings into an `engine.LLMConfig` struct sent to the engine during client session establishment [internal/cmd/dagger/llm_config.go:27-49]().

```mermaid
graph TD
    subcode[Code Entity Space]
    CLI[dagger cli] --> ALC[assembleLLMConfig internal/cmd/dagger/llm_config.go]
    ALC --> LA[llmconfig.Assemble internal/cmd/dagger/llmconfig/config.go]
    LA -->|Reads| ENV[/.env File]
    LA -->|Reads| UCF[~/.config/dagger/config.toml]
    LA -->|Reads| EV[Environment Variables]
    ALC -->|Returns| ECF[engine.LLMConfig]
```
Sources: [internal/cmd/dagger/llm_config.go:27-49](), [internal/cmd/dagger/llmconfig/config.go:121-142]()

---

## 4. Credentials, Secrets, and Subscription OAuth

Dagger supports API keys and subscription OAuth tokens (such as Claude Code and OpenAI Codex credentials) [internal/cmd/dagger/llm_config.go:23-25]().

### Credential Resolution via `llmconfig://`
Secrets are not stored in plain text inside the engine configuration payload; instead, configuration fields reference URIs like `llmconfig://anthropic/auth_token` or `env://ANTHROPIC_API_KEY` [core/llm_test.go:50-93](). The engine resolves these dynamically via the client's secret provider using `newCredentialTransport` [core/llm_otel.go:35-43]().

### Background OAuth Token Refresh
To prevent long-running operations (like `dagger shell` or `dagger agent` sessions) from failing due to expired access tokens, `startOAuthTokenRefresher` runs a background worker [internal/cmd/dagger/llm_config.go:76-126](). It wakes up proactively before token expiry (`oauthRefreshLead`), calls the provider's token refresh endpoint, and persists the rotated tokens atomically to `config.toml` [internal/cmd/dagger/llm_config.go:53-73, internal/cmd/dagger/llmconfig/config.go:144-163]().

Sources: [internal/cmd/dagger/llm_config.go:53-144](), [internal/cmd/dagger/llmconfig/config.go:144-163](), [core/llm_otel.go:35-49]()

---

## 5. Media and Content-Block Handling

Dagger models conversations as a sequence of structured `LLMMessage` objects containing typed content blocks (`LLMContentText`, `LLMContentImage`, `LLMContentAudio`, `LLMContentDocument`, `LLMContentToolCall`, `LLMContentToolResult`) [core/llm_anthropic.go:154-173]().

### Provider-Specific Translation
Each provider client transforms these universal blocks into native structures:
* **Anthropic**: Mapped via block validators and converted into Anthropic content part params with prompt caching annotations [core/llm_anthropic.go:154-182]().
* **OpenAI**: Converted via `convertHistoryToOpenAI`, organizing multimodal content and tool result arrays into chat completion parameter unions [core/llm_openai.go:98-163]().
* **Google**: Prepared via `prepareGenaiHistory`, aligning multi-part responses, function declarations, and thought signatures for Gemini models [core/llm_google.go:73-208]().

Sources: [core/llm_anthropic.go:154-182](), [core/llm_openai.go:98-163](), [core/llm_google.go:73-208]()

---

