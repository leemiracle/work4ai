<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 6 LLM Provider Layer · fetched 2026-11-16 -->

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/catalog.go](internal/llm/catalog.go)
- [internal/llm/provider.go](internal/llm/provider.go)
- [internal/llm/types.go](internal/llm/types.go)

</details>



This page provides a high-level overview of BINNY's provider-agnostic LLM layer. BINNY abstracts away individual vendor wire formats so that core analysis and agent loops interact with a single internal message representation, regardless of whether the underlying model is hosted on OpenAI, Anthropic, AWS Bedrock, or a local inference server (e.g., Ollama, LM Studio, vLLM). 

For detailed technical breakdowns, see the following child pages:
- [OpenAI-Compatible Providers](#6.1) — Chat Completions wire format, SSE streaming, tool-call accumulation, stop reason mapping, and local servers.
- [Anthropic & Bedrock Providers](#6.2) — Anthropic messages API, prompt caching, and AWS Bedrock ambient credentials.
- [Model Catalog, Endpoints & Retry](#6.3) — Model listing, default base URLs, and retry/backoff policies.

---

## 1. Provider Abstraction & Message Translation

The core design principle of BINNY's LLM layer is strict decoupling between the agent loop and provider wire protocols. Defined in `internal/llm/types.go`, the system communicates via normalized `Message`, `Block`, and `Tool` structures [internal/llm/types.go:56-72](). 

The `Provider` interface exposes a single `Stream` method [internal/llm/types.go:155-160]():

```go
type Provider interface {
	Name() string
	Stream(ctx context.Context, req Request, onText func(string)) (*Response, error)
}
```

The factory function `New()` in `internal/llm/provider.go` inspects the configuration kind and instantiates the appropriate adapter (`openAIProvider`, `anthropicProvider`, or `bedrockProvider`) [internal/llm/provider.go:14-33](). BYOK (Bring Your Own Key) credentials are dynamically resolved at runtime.

Title: Provider Abstraction and Request Flow
```mermaid
graph TD
    A["AgentEngineLoop"] -->|Calls Stream| B["ProviderInterface internal/llm/types.go:155"]
    B --> C["openAIProvider internal/llm/provider.go:21"]
    B --> D["anthropicProvider internal/llm/provider.go:27"]
    B --> E["bedrockProvider internal/llm/provider.go:29"]
    C -->|Translate| F["OpenAIWireFormat"]
    D -->|Translate| G["AnthropicWireFormat"]
    E -->|Translate| H["BedrockRuntimeAPI"]
```
Sources: [internal/llm/types.go:56-160](), [internal/llm/provider.go:14-33]()

---

## 2. Model Catalog & Live Discovery

To prevent hardcoded model allowlists from going stale, BINNY implements live model discovery mirroring backend catalogs [internal/llm/catalog.go:15-26](). 

The `ListModels` function queries the provider's standard `/models` endpoint using the user's BYOK key and caches responses for 30 minutes (`modelCacheTTL`) [internal/llm/catalog.go:27-68](). If a live discovery request fails or returns an empty list, the system gracefully falls back to the static configuration models without blocking initialization.

Title: Model Catalog Discovery and Cache Flow
```mermaid
graph TD
    A["UIModelPicker"] -->|Calls ListModels internal/llm/catalog.go:44| B{"IsBedrock?"}
    B -->|Yes| C["ReturnCuratedModels internal/llm/catalog.go:45"]
    B -->|No| D{"CheckCache internal/llm/catalog.go:54"}
    D -->|Hit| E["ReturnCachedModels internal/llm/catalog.go:56"]
    D -->|Miss| F["fetchModels internal/llm/catalog.go:72"]
    F -->|GET /models| G["ProviderAPI internal/llm/catalog.go:83"]
    G -->|Parse JSON| H["parseModelList internal/llm/catalog.go:117"]
```
Sources: [internal/llm/catalog.go:15-136]()

For details on model listing endpoints, default base URLs, and retry/backoff behavior, see [Model Catalog, Endpoints & Retry](#6.3).

---

## 3. Token Accounting & Usage

Budget enforcement and spend tracking rely on the normalized `Usage` structure returned with every completion response [internal/llm/types.go:86-91](). 

The `Usage` struct distinguishes between standard input tokens, output tokens, and prompt caching metrics (`CacheReadTokens` and `CacheCreationTokens`), allowing precise cost calculation for providers that support cached system prompts and prefixes [internal/llm/types.go:86-91]().

Sources: [internal/llm/types.go:86-91]()

For details on how token accounting integrates with agent spend caps and budget pauses, see [Agent Run Control in the TUI](#3.2) and [Model Catalog, Endpoints & Retry](#6.3).

---

