<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Memory and Context Budget · fetched 2026-11-13 -->

# Memory and Context Budget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



## Purpose and Scope
This document details the memory management subsystems, context window bounding mechanisms, declaration compaction pipelines, and memory adapters within the Long-Horizon Harness (`long-horizon-harness`) core recipe (`core/python/long-horizon-harness/`) [core/python/long-horizon-harness/docs/context-budget.md:1-14](). Because a single complex user turn executes 10 to 20 model calls, any payload added to the fixed prefix or prompt history is multiplied across every call [core/python/long-horizon-harness/docs/context-budget.md:1-5](). This page describes how memory is abstracted, preloaded, pruned, compacted, and structurally constrained to fit within strict context budgets.

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:1-14`

---

## 1. The Memory Adapter Pattern

The harness interacts with underlying memory persistence layers through a unified abstraction protocol called `MemoryAdapter` (`core/python/long-horizon-harness/horizon/memory/adapter.py`) [core/python/long-horizon-harness/horizon/memory/adapter.py:116-133](). This decouples business logic (such as user profiles, dream reviews, and memory lists) from concrete backend implementations [core/python/long-horizon-harness/horizon/memory/adapter.py:15-23]().

The adapter layer supports three backend variants:
- `NoopMemoryAdapter`: Used when no structured memory or list-all surface is available [core/python/long-horizon-harness/horizon/memory/adapter.py:135-162]().
- `InMemoryMemoryAdapter`: Wraps ADK's in-memory session service (`InMemoryMemoryService`), extracting tagged markers from internal session events [core/python/long-horizon-harness/horizon/memory/adapter.py:164-198]().
- `VertexMemoryAdapter`: Interfaces directly with Vertex AI Memory Bank services and reasoning engine resources (`horizon/memory/adapter.py`) [core/python/long-horizon-harness/horizon/memory/adapter.py:200-205]().

```mermaid
graph TD
  A["ClientCode"] --> B["MemoryAdapter"]
  B --> C["NoopMemoryAdapter"]
  B --> D["InMemoryMemoryAdapter"]
  B --> E["VertexMemoryAdapter"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for memory backends via `MemoryAdapter`.*

Sources:
- `core/python/long-horizon-harness/horizon/memory/adapter.py:15-205`

---

## 2. Preload Memory and Bounded Recall

ADK's stock `PreloadMemoryTool` invokes `search_memory` without a `top_k` parameter, causing historical recall blocks to grow indefinitely as sessions accumulate memories [core/python/long-horizon-harness/horizon/memory/preload.py:15-22](). The harness implements `HorizonPreloadMemoryTool` (`core/python/long-horizon-harness/horizon/memory/preload.py`) to enforce explicit count and character bounds [core/python/long-horizon-harness/horizon/memory/preload.py:55-123]().

### Configuration and Implementation
- `LHA_PRELOAD_MAX_MEMORIES`: Defaults to `20`, capping the maximum number of retrieved memory entries injected per turn [core/python/long-horizon-harness/docs/configuration.md:108-110](), [core/python/long-horizon-harness/horizon/memory/preload.py:43-88]().
- `LHA_PRELOAD_MAX_CHARS`: Defaults to `4,000` characters, applied as a post-truncation boundary on the aggregated `<PAST_CONVERSATIONS>` body [core/python/long-horizon-harness/docs/configuration.md:108-110](), [core/python/long-horizon-harness/horizon/memory/preload.py:102-106]().

To protect the model's static system prompt cache, memory blocks are injected via ADK's transient user content mechanism (`LlmRequest._insert_transient_user_content`) rather than mutating `system_instruction` [core/python/long-horizon-harness/docs/context-budget.md:49-57](), [core/python/long-horizon-harness/horizon/memory/preload.py:110-122](). This prevents per-turn similarity searches from invalidating the cached prefix token count [core/python/long-horizon-harness/docs/context-budget.md:36-44]().

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:36-57`
- `core/python/long-horizon-harness/docs/configuration.md:108-110`
- `core/python/long-horizon-harness/horizon/memory/preload.py:15-123`

---

## 3. Context Budget Growth Bounds

To prevent unconstrained expansion during long sessions, the harness combines four distinct bounding mechanisms operating at different layers of the execution loop [core/python/long-horizon-harness/docs/context-budget.md:59-72]().

| Mechanism | Code Location | Bounded Entity | Description |
|---|---|---|---|
| Source Caps | `tools/_output_overflow.py`, `tools/file_ops.py` | Single tool invocation | Truncates large file reads or terminal outputs at `TERMINAL_OUTPUT_LIMIT` / `_MAX_READ_CHARS`, spilling overflow to disk [core/python/long-horizon-harness/docs/context-budget.md:63-65](). |
| Retroactive Pruning | `context/tool_output_pruning.py` | Cumulative mid-sized results | Zeroes old large tool-result bodies before model evaluation above `DEFAULT_MIN_PART_TOKENS`, while preserving protected substrings like subagents or clarification prompts [core/python/long-horizon-harness/docs/context-budget.md:63-66](). |
| Compaction | `context/summarizer.py`, `context/compaction_threshold.py` | Total conversation history | Triggers when session tokens cross `LHA_COMPACTION_WINDOW_FRACTION` of the active model window, replacing older turns with a summarized reference banner [core/python/long-horizon-harness/docs/context-budget.md:63-67](). |
| Preload Caps | `memory/preload.py` | Retrieved memory context | Enforces `LHA_PRELOAD_MAX_MEMORIES` and `LHA_PRELOAD_MAX_CHARS` on recalled memory strings [core/python/long-horizon-harness/docs/context-budget.md:63-68](). |

```mermaid
graph TD
  A["UserTurn"] --> B["SourceCaps"]
  B --> C["RetroactivePruning"]
  C --> D["MemoryPreloadCaps"]
  D --> E["HorizonSummarizerCompaction"]
  E --> F["VertexAIModelInference"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Data flow architecture mapping prompt lifecycle checks from source boundaries to model inference.*

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:59-73`

---

## 4. Declaration Compaction and Schema Normalization

Tool declarations represent a significant portion of the fixed prompt prefix overhead [core/python/long-horizon-harness/docs/context-budget.md:74-89](). 

- **Legacy Schema Path**: The Pydantic-based tool schema generator emits verbose descriptors (`title`, `default: null`, `anyOf[X, null]`) for every parameter [core/python/long-horizon-harness/docs/context-budget.md:78-81](). The harness implements `compact_tool_declarations()` in `horizon/context/declaration_compaction.py` to target the root agent's tools and invoke ADK's legacy schema pathway via a thread-safe `temporary_feature_override` (`FeatureName.JSON_SCHEMA_FOR_FUNC_DECL`) [core/python/long-horizon-harness/horizon/context/declaration_compaction.py:28-76]().
- **Scoped Application**: To avoid process-wide side effects that would re-render child agents (`delegate_builder`, memory forks, `web_research`), compaction is restricted strictly to the root tool set list passed to the builder [core/python/long-horizon-harness/docs/context-budget.md:78-84](), [core/python/long-horizon-harness/horizon/context/declaration_compaction.py:15-24]().
- **Normalization**: `context/schema_normalization.py` applies `inspect.cleandoc` over tool docstrings to strip raw indentation bloat from the prompt surface [core/python/long-horizon-harness/docs/context-budget.md:85-87]().

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:74-90`
- `core/python/long-horizon-harness/horizon/context/declaration_compaction.py:15-77`

---

## 5. Background Flush and Review Forks

Asynchronous maintenance forks handle session cleanup, profile consolidation, and background memory reviews without blocking active inference turns [core/python/long-horizon-harness/docs/configuration.md:82-94]().

- **Review Fork (`LHA_REVIEW_FORK`)**: Enabled by default (`1`), triggers post-turn judge tasks responsible for background memory extraction and skill curation (`horizon/memory/review_fork.py`) [core/python/long-horizon-harness/docs/configuration.md:91-91](), [core/python/long-horizon-harness/horizon/agent.py:64-66]().
- **Pre-Compress Flush (`LHA_PRE_COMPRESS_FLUSH`)**: Enabled by default (`1`), forces a memory flush immediately prior to history compaction events to preserve transient insights before summarization [core/python/long-horizon-harness/docs/configuration.md:92-92]().
- **Fork Cooldown (`LHA_FORK_COOLDOWN`)**: Enforces a default interval of `120` seconds between successive background forks within the same session [core/python/long-horizon-harness/docs/configuration.md:93-93]().

Sources:
- `core/python/long-horizon-harness/docs/configuration.md:82-94`
- `core/python/long-horizon-harness/horizon/agent.py:63-67`

---

