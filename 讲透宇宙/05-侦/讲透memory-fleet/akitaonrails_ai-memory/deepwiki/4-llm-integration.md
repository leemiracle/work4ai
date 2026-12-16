<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 4 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/bootstrap.rs](crates/ai-memory-cli/src/commands/bootstrap.rs)
- [crates/ai-memory-cli/src/commands/llm_test.rs](crates/ai-memory-cli/src/commands/llm_test.rs)
- [crates/ai-memory-consolidate/prompts/batch_consolidate_system.md](crates/ai-memory-consolidate/prompts/batch_consolidate_system.md)
- [crates/ai-memory-consolidate/prompts/bootstrap_system.md](crates/ai-memory-consolidate/prompts/bootstrap_system.md)
- [crates/ai-memory-consolidate/prompts/lint_system.md](crates/ai-memory-consolidate/prompts/lint_system.md)
- [crates/ai-memory-consolidate/prompts/single_consolidate_system.md](crates/ai-memory-consolidate/prompts/single_consolidate_system.md)
- [crates/ai-memory-consolidate/src/bootstrap.rs](crates/ai-memory-consolidate/src/bootstrap.rs)
- [crates/ai-memory-consolidate/src/consolidator.rs](crates/ai-memory-consolidate/src/consolidator.rs)
- [crates/ai-memory-consolidate/src/lib.rs](crates/ai-memory-consolidate/src/lib.rs)
- [crates/ai-memory-llm/src/factory.rs](crates/ai-memory-llm/src/factory.rs)
- [crates/ai-memory-llm/src/lib.rs](crates/ai-memory-llm/src/lib.rs)
- [crates/ai-memory-llm/src/openai_compat.rs](crates/ai-memory-llm/src/openai_compat.rs)
- [crates/ai-memory-llm/src/opencode.rs](crates/ai-memory-llm/src/opencode.rs)
- [docs/llm-providers.md](docs/llm-providers.md)

</details>



The `ai-memory` system relies on Large Language Models (LLMs) for high-level reasoning tasks that transform raw agent activity into a structured knowledge base. This integration is handled by primary subsystems: a provider abstraction layer that normalizes different API dialects [crates/ai-memory-llm/src/lib.rs:1-9](), a consolidation pipeline that synthesizes session logs into wiki pages [crates/ai-memory-consolidate/src/consolidator.rs:1-6](), and a bootstrap system for seeding new wikis from project history [crates/ai-memory-consolidate/src/bootstrap.rs:1-16]().

For comprehensive details on each component, refer to the child pages:
- [LLM Provider Abstraction](#4.1) — The `LlmProvider` trait, factory, and provider implementations [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-llm/src/provider.rs:1-20]().
- [Consolidation Pipeline](#4.2) — Observation synthesis, routing, and frontmatter assembly [docs/llm-providers.md:37-46]().
- [Bootstrap & Backfill](#4.3) — Seeding from project history and doctor commands [docs/llm-providers.md:69-77]().
- [Auto-Improvement Loop](#4.4) — Background session reviews and proposal staging [docs/llm-providers.md:8-20]().

### System Overview: From Observations to Wiki

The following diagram illustrates how the LLM integration bridges the gap between raw "Natural Language Space" (user prompts, tool outputs) and the structured "Code Entity Space" (Markdown files, SQLite records), mapping system components to code entities (`ai_memory_llm`, `LlmProvider`, `factory::build_provider`).

**LLM Data Flow Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentHookIngress"] -- "HookEnvelope" --> B["HookIngestionPipeline"]
        B -- "Observation" --> C[("SQLiteStore")]
    end

    subgraph "LLMIntegrationLayer"
        D["Consolidator"] -- "FetchObservations" --> C
        D -- "build_batch_request()" --> E["Arc<dyn LlmProvider>"]
        E -- "complete_structured()" --> F["ConsolidationPipeline"]
    end

    subgraph "CodeEntitySpace"
        F -- "WritePageRequest" --> G["WikiFilesystem"]
        F -- "IndexPage" --> C
        H["Bootstrap"] -- "SeedFromGitAndDocs" --> F
    end

    style E stroke-width:2px
    style F stroke-width:2px
    style H stroke-width:2px
```
**Sources:** [crates/ai-memory-llm/src/lib.rs:1-34](), [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-consolidate/src/consolidator.rs:1-172]()

---

## LLM Provider Abstraction (#4.1)

To avoid vendor lock-in and handle the varied dialects of modern LLM APIs, `ai-memory` uses the `LlmProvider` trait [crates/ai-memory-llm/src/provider.rs:1-20](). Each provider (such as `OpenAiProvider`, `AnthropicProvider`, `GeminiProvider`, `OpenAiCompatProvider`, and `OpenCodeProvider`) ships with a native, typed `reqwest` client to ensure schema strictness and prevent silent field dropping [crates/ai-memory-llm/src/lib.rs:1-9]().

Key architectural aspects:
*   **Provider Choice & Factory**: The `ProviderChoice` enum lists available backends (Anthropic, OpenAI, Gemini, Codex, Copilot, OpenCode, etc.), mapped via `factory::build_provider` and `ProviderConfig` [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-llm/src/factory.rs:115-155]().
*   **Embedder Trait**: A parallel `Embedder` trait handles vector embeddings through implementations like `OpenAiEmbedder`, `VoyageEmbedder`, `GoogleEmbedder`, and local candle embeddings (`LocalEmbedder`) [crates/ai-memory-llm/src/embedding.rs:38-88](), [crates/ai-memory-llm/src/factory.rs:158-198]().
*   **Reasoning and Normalization**: Providers support `ReasoningEffort` configuration, and compatibility wrappers handle normalization such as stripping `<think>` blocks from local engines [crates/ai-memory-llm/src/openai.rs:119-122](), [crates/ai-memory-llm/src/factory.rs:115-155]().

For deep technical details, OAuth/OIDC flows, fallback chains, and local embeddings, see [LLM Provider Abstraction](#4.1).

**Sources:** [crates/ai-memory-llm/src/lib.rs:1-34](), [crates/ai-memory-llm/src/factory.rs:27-155](), [crates/ai-memory-llm/src/embedding.rs:38-88](), [crates/ai-memory-llm/src/openai.rs:119-122]()

---

## Consolidation Pipeline (#4.2)

The consolidation pipeline transforms ephemeral session observations into durable wiki entries via the `Consolidator` structure [crates/ai-memory-consolidate/src/consolidator.rs:158-172](). When consolidation is triggered (on pre-compact, manually via `memory_consolidate`, or opt-in at session end), the system queries observations and formats prompt requests [docs/llm-providers.md:8-16]().

Key components covered in the child page:
*   **Prompt Customization**: Projects can define `_prompts/consolidation.md` to tailor consolidation style and preferences [docs/llm-providers.md:37-46]().
*   **Page Routing & Synthesis**: Classifying observations into `PageKind` categories, handling single vs multi-page consolidation, typed edges, and OKF frontmatter assembly [docs/ai-memory-consolidate/prompts/batch_consolidate_system.md:1-115]().
*   **Linting and Contradictions**: Subsystem checking for contradiction and enforcing faithfulness rules [docs/llm-providers.md:34-39]().

For details on prompt templates, routing, and validation, see [Consolidation Pipeline](#4.2).

**Sources:** [docs/llm-providers.md:8-46](), [crates/ai-memory-consolidate/src/consolidator.rs:158-172](), [docs/ai-memory-consolidate/prompts/batch_consolidate_system.md:1-115]()

---

## Bootstrap & Backfill (#4.3)

The bootstrap subsystem allows initializing an empty wiki from project history (git log, README, documentation files, and module headers) through the `Bootstrap` engine [crates/ai-memory-consolidate/src/bootstrap.rs:1-31](). It manages token budgeting, chunked LLM calls, idempotency via manifests, and dry-run modes [crates/ai-memory-consolidate/src/bootstrap.rs:17-31]().

Key aspects:
*   **Project Seeding**: Ingests repository documentation and history to produce initial structured wiki files using `BootstrapSource` and `SourceKind` classifications [crates/ai-memory-consolidate/src/bootstrap.rs:107-162]().
*   **Repair and Maintenance**: Provides backfill and doctor commands for repairing and reindexing existing data structures.

For complete coverage of token budgeting, idempotency, and backfill execution, see [Bootstrap & Backfill](#4.3).

**Sources:** [docs/llm-providers.md:69-77](), [crates/ai-memory-consolidate/src/bootstrap.rs:1-162]()

---

## Auto-Improvement Loop (#4.4)

The auto-improvement loop reviews completed agent sessions to propose background wiki edits. It operates on phased token budgets, stages proposals, logs pending writes to an audit trail, and respects the `require_approval` setting or scheduled background runner configuration [docs/llm-providers.md:8-20]().

**Auto-Improvement Workflow**
```mermaid
graph TD
    subgraph "BackgroundTaskSpace"
        A["AutoImproveScheduler"] -- "SelectSessions" --> B["LlmProvider::complete"]
        B -- "IdentifyGaps" --> C["AutoImproveProposal"]
    end

    subgraph "StagingAndAudit"
        C -- "ApplyBudget" --> D["ProposalProjection"]
        D -- "AuditTrail" --> E["PendingWritesStore"]
    end

    subgraph "CommitPhase"
        E -- "RequireApproval" --> F["WikiFilesystemCommit"]
        E -- "AutoApprove" --> F
    end
```
**Sources:** [docs/llm-providers.md:8-20](), [crates/ai-memory-consolidate/src/lib.rs:33-51]()

For details on phased budgets, proposal staging, projection, and the background runner, see [Auto-Improvement Loop](#4.4).

**Sources:** [docs/llm-providers.md:8-20](), [crates/ai-memory-consolidate/src/lib.rs:33-51]()

---

