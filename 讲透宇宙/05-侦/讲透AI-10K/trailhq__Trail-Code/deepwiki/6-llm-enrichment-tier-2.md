<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 6 LLM Enrichment (Tier-2) · fetched 2026-11-19 -->

# LLM Enrichment (Tier-2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ai/crux.ts](src/ai/crux.ts)
- [src/ai/failure.ts](src/ai/failure.ts)
- [src/ai/providers.ts](src/ai/providers.ts)
- [src/engine.ts](src/engine.ts)
- [src/graph/enrich.ts](src/graph/enrich.ts)
- [src/index.ts](src/index.ts)
- [test/graph-enrich-pending.test.ts](test/graph-enrich-pending.test.ts)
- [test/graph-enrich-quality.test.ts](test/graph-enrich-quality.test.ts)

</details>



## Purpose and Scope

The Tier-2 LLM enrichment layer transforms the deterministic, structure-only code graph (`graph.json`) into a semantic context asset [src/engine.ts:87-102]. While Tier-1 relies strictly on tree-sitter AST parsing and lexical wiring, Tier-2 introduces optional meaning components: business-logic summaries, focal code cruxes [src/ai/crux.ts:1-16], monorepo scope fusion, and compiler-grade edge resolution via language servers [src/engine.ts:49-50]. 

This page provides a high-level overview of the ingestion pipeline, provider adapters, and LSP integration. For detailed technical implementations, checkpointing semantics, adapter factories, and language server protocols, see the respective child pages:
- [Enrichment and Crux Pipeline](#6.1)
- [LLM Providers and Adapters](#6.2)
- [LSP Enrichment](#6.3)

---

## 6.1 Enrichment and Crux Pipeline

The enrichment pipeline is orchestrating diff-driven updates across source symbols using `enrichGraph` [src/graph/enrich.ts:74-79]. Instead of regenerating all metadata on every build, the engine compares current `body_hash` values against prior checkpoints, sorting nodes into cached, stale, or pending states [src/graph/enrich.ts:93-109]. Unchanged nodes retain their semantic annotations with zero LLM cost, while dirty symbols are batched per file for parallel evaluation via `ChatCruxSummarizer` [src/ai/crux.ts:43-47].

Failure resilience is managed by a shared `LlmFailureGate` [src/ai/failure.ts:49-91] that differentiates between content-quality misses (such as empty tool outputs) and terminal provider failures (such as `401 Unauthorized` or depleted token quotas) [src/ai/failure.ts:31-40]. Intermediate results are periodically flushed to disk via durability checkpoints to ensure long-running monorepo passes never lose completed work [src/graph/enrich.ts:41-47].

For detailed information on checkpointing mechanics, prompt construction, line-number slicing, failure thresholds, and quality tests, see [Enrichment and Crux Pipeline](#6.1).

```mermaid
graph TD
  A["Graft.graph() src/engine.ts:92"] --> B["enrichGraph src/graph/enrich.ts:74"]
  B --> C{"Body Hash Match?"}
  C -- "Yes" --> D["Cache Hit src/graph/enrich.ts:95"]
  C -- "No / Stale" --> E["ChatCruxSummarizer.describeFile src/ai/crux.ts:44"]
  E --> F["LlmFailureGate src/ai/failure.ts:49"]
  F --> G["Checkpoint Flush src/graph/enrich.ts:46"]
```
*Figure 1: High-level flow of the Tier-2 graph enrichment pass.*

Sources: `src/engine.ts:87-102`, `src/graph/enrich.ts:74-109`, `src/ai/crux.ts:43-47`, `src/ai/failure.ts:31-91`.

---

## 6.2 LLM Providers and Adapters

Graft is vendor-neutral, treating configuration providers as wire-format definitions rather than bound corporate SDKs [src/ai/providers.ts:11-16]. The `resolveConfig` function merges environment variables (`GRAFT_PROVIDER`, `GRAFT_API_KEY`, `GRAFT_MODEL`, `GRAFT_BASE_URL`) with user options to produce a fully resolved runtime configuration [src/ai/providers.ts:76-117]. Supported provider kinds include native integrations like `anthropic`, standard OpenAI-compatible endpoints (`openai`), proxy aggregators (`litellm`), and specialized routing gateways (`orcarouter`) [src/ai/providers.ts:61-68].

To safeguard against gateway non-compliance (such as models that ignore forced tool choices and serialize JSON payloads directly into text responses), the adapter layer incorporates robust fallback parsers like `recoverToolArgsFromContent` [src/ai/crux.ts:152-158]. This prevents silent parsing failures and ensures reliable symbol extraction across diverse third-party model deployments.

For detailed information on provider selection, factory patterns, specific adapter implementations, and tool recovery strategies, see [LLM Providers and Adapters](#6.2).

```mermaid
graph TD
  H["EngineConfig src/ai/providers.ts:17"] --> I["resolveConfig src/ai/providers.ts:76"]
  I --> J{"ProviderKind src/ai/providers.ts:5"}
  J -- "openai" --> K["OpenAIChatModel src/index.ts:35"]
  J -- "anthropic" --> L["AnthropicChatModel src/index.ts:36"]
  J -- "litellm" --> M["LiteLLMChatModel src/index.ts:37"]
  J -- "orcarouter" --> N["OrcaRouterChatModel src/index.ts:38"]
  K --> O["recoverToolArgsFromContent src/ai/crux.ts:152"]
  L --> O
  M --> O
  N --> O
```
*Figure 2: Resolution path from configuration inputs to concrete model adapters and tool recovery.*

Sources: `src/ai/providers.ts:11-117`, `src/ai/crux.ts:152-158`, `src/index.ts:33-38`.

---

## 6.3 LSP Enrichment

While Tier-1 static resolution relies on heuristic name indexing and import matching, the optional LSP enrichment tier integrates compiler-grade language servers (`src/graph/lsp`) to resolve precise cross-file references, type hierarchies, and method implementations. Activated via the `--lsp` flag during graph building [src/engine.ts:49-50], this phase queries active language servers to overlay compiler-verified edges onto the structural wiring graph.

Because language servers require language-specific runtimes and workspace indexing, LSP enrichment operates as an optional layer that enhances precision in complex monorepo environments without blocking standard offline builds.

For detailed information on language server bootstrapping, lifecycle management, protocol adapters, and edge injection metrics, see [LSP Enrichment](#6.3).

Sources: `src/engine.ts:49-50`.

---

