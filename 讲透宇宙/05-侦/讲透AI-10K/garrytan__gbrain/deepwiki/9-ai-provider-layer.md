<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 9 AI Provider Layer · fetched 2026-11-19 -->

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ai-providers/claude-cli.md](docs/ai-providers/claude-cli.md)
- [docs/architecture/key-files/core-ai-continued.md](docs/architecture/key-files/core-ai-continued.md)
- [docs/architecture/key-files/core-ai.md](docs/architecture/key-files/core-ai.md)
- [scripts/check-recipe-pricing.ts](scripts/check-recipe-pricing.ts)
- [src/core/ai/errors.ts](src/core/ai/errors.ts)
- [src/core/ai/gateway.ts](src/core/ai/gateway.ts)
- [src/core/ai/providers/claude-cli-continuation.ts](src/core/ai/providers/claude-cli-continuation.ts)
- [src/core/ai/providers/claude-cli-language-model.ts](src/core/ai/providers/claude-cli-language-model.ts)
- [src/core/ai/recipes/claude-cli.ts](src/core/ai/recipes/claude-cli.ts)
- [src/core/ai/recipes/dashscope-rerank.ts](src/core/ai/recipes/dashscope-rerank.ts)
- [src/core/ai/recipes/index.ts](src/core/ai/recipes/index.ts)
- [src/core/ai/recipes/minimax.ts](src/core/ai/recipes/minimax.ts)
- [src/core/ai/recipes/moonshot.ts](src/core/ai/recipes/moonshot.ts)
- [src/core/ai/recipes/nan.ts](src/core/ai/recipes/nan.ts)
- [src/core/ai/types.ts](src/core/ai/types.ts)
- [test/ai/recipe-dashscope-rerank.test.ts](test/ai/recipe-dashscope-rerank.test.ts)
- [test/ai/recipe-minimax.test.ts](test/ai/recipe-minimax.test.ts)
- [test/ai/recipe-moonshot.test.ts](test/ai/recipe-moonshot.test.ts)
- [test/claude-cli-continuation-6791.test.ts](test/claude-cli-continuation-6791.test.ts)
- [test/claude-cli-oauth-expired-6817.test.ts](test/claude-cli-oauth-expired-6817.test.ts)
- [test/claude-cli-recipe.test.ts](test/claude-cli-recipe.test.ts)
- [test/claude-cli-stop-reason.test.ts](test/claude-cli-stop-reason.test.ts)
- [test/claude-cli-thinking-floor-6918.test.ts](test/claude-cli-thinking-floor-6918.test.ts)

</details>



The AI Provider Layer acts as the unified integration seam for all AI calls GBrain makes, encompassing embeddings, chat, query expansion, reranking, transcription, chunking, enrichment, and improvement [src/core/ai/gateway.ts:1-22](). It abstracts the complexity of multiple AI service providers by routing requests through a single gateway interface configured once per process [src/core/ai/gateway.ts:15-22](). This layer enables flexible model selection, provider switching, and consistent error handling across diverse AI backends.

---

## High-Level Architecture

GBrain organizes AI interactions into distinct `TouchpointKind` categories—such as `embedding`, `chat`, `expansion`, `reranker`, `transcription`, and others—that map to specific AI service capabilities [src/core/ai/types.ts:11-20](). The AI Gateway implements async functions like `embed()`, `embedOne()`, and `expand()` which serve as the main entrypoints for requests across these touchpoints [src/core/ai/gateway.ts:4-11](). Behind the scenes, the gateway uses the concept of **Recipes**—pure data objects describing each provider’s API surface, authentication, supported models, and routing details—to select and invoke the correct provider implementation dynamically [src/core/ai/types.ts:1-10]().

A single `configureGateway(config: AIGatewayConfig)` call initializes the gateway with environment data and provider credentials [src/core/ai/gateway.ts:4-6](). This explicit configuration prevents scattered environment variable lookups at runtime, ensuring thread-safety and easier testing [src/core/ai/gateway.ts:15-17](). The gateway normalizes all SDK errors to common error classes (`AIConfigError`, `AITransientError`) and enforces strict budget tracking and request timeouts to protect pipeline stability [src/core/ai/gateway.ts:18-21]().

To avoid hangs on half-open network sockets—especially when calling external providers that may stall—the gateway wraps all provider calls with explicit abort signals and default wall-clock timeouts (e.g., 5 minutes for chat and expansion calls, 1 minute for embedding sub-batches) [src/core/ai/gateway.ts:84-108](). These abort signals honor upstream caller timeouts when present [src/core/ai/gateway.ts:113-118]().

### AI Provider Layer Architecture Diagram

```mermaid
graph TD
    subgraph Core_Subsystems
        BE["BrainEngine"]
        HS["hybridSearch"]
        CLI["cli.ts"]
    end

    subgraph AI_Provider_Layer
        Gateway["src/core/ai/gateway.ts"]
        ModelResolver["src/core/ai/model-resolver.ts"]
        RecipeRegistry["src/core/ai/recipes/index.ts"]
    end

    subgraph External_Implementations
        NativeOpenAI["native-openai"]
        NativeAnthropic["native-anthropic"]
        OpenAICompatible["openai-compatible"]
        ClaudeCLI["claude-cli"]
    end

    BE-- "configureGateway()" -->Gateway
    HS-- "embedQuery()" -->Gateway
    CLI-- "connectEngine()" -->Gateway

    Gateway-- "resolveRecipe()" -->ModelResolver
    ModelResolver-- "listRecipes()" -->RecipeRegistry

    RecipeRegistry-- "implementation" -->NativeOpenAI
    RecipeRegistry-- "implementation" -->NativeAnthropic
    RecipeRegistry-- "implementation" -->OpenAICompatible
    RecipeRegistry-- "implementation" -->ClaudeCLI
```

Sources: [src/core/ai/gateway.ts:1-22](), [src/core/ai/recipes/index.ts:35-61](), [src/core/ai/types.ts:11-20]()

---

## 9.1 AI Gateway & Provider Recipes

The AI Gateway exposes a unified API that client subsystems call for AI functionality:

- `embed(texts: string[], opts?): Promise<Embedding[]>` for generating embeddings during import and indexing [src/core/ai/gateway.ts:4-6]()
- `embedOne(text: string)` for convenience single-text calls [src/core/ai/gateway.ts:7-7]()
- `expand(query: string)` for query expansion supporting hybrid search [src/core/ai/gateway.ts:8-8]()
- `chat()` for conversational interactions with chat models
- `isAvailable(touchpoint: TouchpointKind)` to dynamically check if configured models/providers support a given feature [src/core/ai/gateway.ts:9-9]()

The gateway reads the configured providers, their credentials, and routing rules from the configured gateway object. It consults the Recipe Registry—a static, Bun-compile-safe collection of recipes—to discover metadata about every registered provider, such as model lists, base URLs, authentication environment variables, and endpoint paths [src/core/ai/recipes/index.ts:1-6]().

The Registry includes a wide ecosystem of providers including:

- Native SDK providers: OpenAI, Anthropic, Google Generative AI [src/core/ai/recipes/index.ts:9-11]()
- OpenAI-compatible providers: Voyage, DashScope, OpenRouter, DeepSeek, Together, Groq, Mistral, Azure OpenAI, Minimax, Moonshot, Nan, Nvidia, Perplexity, Typesafe, Zhipu [src/core/ai/recipes/index.ts:14-33]()
- Local or networked servers: Ollama, LlamaServer, LM Studio [src/core/ai/recipes/index.ts:13-21]()
- CLI subprocess-based: `claude-cli` (which routes calls through the installed `claude` binary) [src/core/ai/recipes/claude-cli.ts:1-25]()

Each provider encapsulates details about token limits, batch sizes, embed dimensions, and policy constraints [src/core/ai/types.ts:28-115](). This design enables calls to the gateway API to remain provider-agnostic while dynamically selecting the best-fit backend based on brain configuration or CLI model tier settings.

For details on how to configure the gateway, register providers and models, route calls per touchpoint, and work with pricing tiers, see [AI Gateway & Provider Recipes](#9.1).

Sources: [src/core/ai/gateway.ts:4-11](), [src/core/ai/recipes/index.ts:1-61](), [src/core/ai/recipes/claude-cli.ts:1-25](), [src/core/ai/types.ts:28-115]()

---

## 9.2 Eval Framework & Benchmarks

To maintain high retrieval accuracy, embedding quality, and logical consistency, GBrain provides an evaluation and benchmarking framework targeting core AI provider functionality. This includes:

- Capture and replay of retrieval requests to create reproducible test cases
- Support for LongMemEval adapters to simulate long-term memory and session state
- BrainBench fixture sets offering gold-standard answers for comparison
- Cross-modal evals scoring quality of embeddings and retrievals across modalities
- Takes-quality and contradiction evals verifying logical soundness of AI outputs
- Functional-area resolver evals validating knowledge graph resolutions

The eval framework enables automated regression testing of AI provider performance as well as comparative benchmarking across model tiers and providers. It integrates tightly with the gateway and provider layers for consistent instrumentation and usage reporting.

For comprehensive usage and how to extend the benchmarks, see [Eval Framework & Benchmarks](#9.2).

Sources: [src/core/ai/gateway.ts:4-14]()

---

## Technical Mapping: Natural Language to Code Entity Space

The following diagrams bridge natural language concepts of the AI Provider Layer with their corresponding code entities for easier developer navigation.

### Diagram: Semantic Touchpoints to Gateway Modules

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Embed["Embedding Generation"]
        Expand["Query Expansion"]
        Chat["Conversational Chat"]
        Rerank["Document Reranking"]
    end

    subgraph "Code_Entity_Space"
        GatewayEmbed["gateway.ts: embed()"]
        GatewayExpand["gateway.ts: expand()"]
        GatewayChat["gateway.ts: chat()"]
        GatewayRerank["gateway.ts: rerank()"]
        TypesTouchpoint["types.ts: TouchpointKind"]
    end

    Embed --> GatewayEmbed
    Expand --> GatewayExpand
    Chat --> GatewayChat
    Rerank --> GatewayRerank
    GatewayEmbed --> TypesTouchpoint
    GatewayExpand --> TypesTouchpoint
    GatewayChat --> TypesTouchpoint
    GatewayRerank --> TypesTouchpoint
```

Sources: [src/core/ai/gateway.ts:4-14](), [src/core/ai/types.ts:11-20]()

---

### Diagram: Provider Recipes to Implementation Adapters

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RecipeRegistry["Recipe Registry"]
        ClaudeCLIIntegration["Claude CLI Integration"]
        OpenAICompatibleAPI["OpenAI-Compatible Providers"]
    end

    subgraph "Code_Entity_Space"
        RecipesIndex["recipes/index.ts: RECIPES"]
        ClaudeRecipe["recipes/claude-cli.ts: claudeCli"]
        ClaudeModel["providers/claude-cli-language-model.ts: ClaudeCliLanguageModel"]
        DashscopeRerank["recipes/dashscope-rerank.ts: dashscopeRerank"]
    end

    RecipeRegistry --> RecipesIndex
    ClaudeCLIIntegration --> ClaudeRecipe
    ClaudeRecipe --> ClaudeModel
    OpenAICompatibleAPI --> DashscopeRerank
```

Sources: [src/core/ai/recipes/index.ts:35-61](), [src/core/ai/recipes/claude-cli.ts:1-124](), [src/core/ai/recipes/dashscope-rerank.ts:3-34](), [src/core/ai/providers/claude-cli-language-model.ts:1-36]()

---

For detailed configuration instructions, recipe metadata, model tiers, pricing, and CLI tooling, see the companion page titled [AI Gateway & Provider Recipes](#9.1).

For evaluation harnesses, benchmarks, and quality scoring mechanisms, refer to the [Eval Framework & Benchmarks](#9.2) page.

---

