<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 4 Context Management Capabilities · fetched 2026-11-25 -->

# Context Management Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compaction.md](docs/compaction.md)
- [docs/tool-output-limits.md](docs/tool-output-limits.md)
- [pydantic_ai_harness/compaction/README.md](pydantic_ai_harness/compaction/README.md)
- [pydantic_ai_harness/compaction/_shared.py](pydantic_ai_harness/compaction/_shared.py)
- [pydantic_ai_harness/compaction/_summarizing_compaction.py](pydantic_ai_harness/compaction/_summarizing_compaction.py)
- [pydantic_ai_harness/tool_output_limits/README.md](pydantic_ai_harness/tool_output_limits/README.md)
- [pydantic_ai_harness/tool_output_limits/__init__.py](pydantic_ai_harness/tool_output_limits/__init__.py)
- [pydantic_ai_harness/tool_output_limits/_bands.py](pydantic_ai_harness/tool_output_limits/_bands.py)
- [pydantic_ai_harness/tool_output_limits/_capability.py](pydantic_ai_harness/tool_output_limits/_capability.py)
- [pydantic_ai_harness/tool_output_limits/_payload.py](pydantic_ai_harness/tool_output_limits/_payload.py)
- [tests/compaction/test_compaction.py](tests/compaction/test_compaction.py)
- [tests/compaction/test_context_budget.py](tests/compaction/test_context_budget.py)
- [tests/compaction/test_durable_summarizing_compaction.py](tests/compaction/test_durable_summarizing_compaction.py)
- [tests/tool_output_limits/test_keep_tail_lines.py](tests/tool_output_limits/test_keep_tail_lines.py)
- [tests/tool_output_limits/test_shell_composition.py](tests/tool_output_limits/test_shell_composition.py)
- [tests/tool_output_limits/test_tool_output_limits.py](tests/tool_output_limits/test_tool_output_limits.py)

</details>



This section provides a high-level overview of how the Pydantic AI Harness manages the context window of the language model. Effective context management is crucial for long-running agent conversations, preventing context window overflow, and maintaining coherent interactions. The harness employs various strategies to compact message history, limit tool output sizes, enable search over dropped conversation turns, and protect the prompt cache.

For detailed information on each topic, please refer to the linked child pages.

## Compaction Strategies

The harness includes a robust compaction subsystem designed to keep the agent's conversation history within the model's context window. This is achieved through a menu of strategies, each with different costs and approaches to reducing context size. These strategies are implemented as `Capability` classes that modify the message history before it is sent to the model. A key invariant across all strategies is the preservation of tool-call/tool-return pairing, which is essential for the model's ability to correctly interpret tool interactions. The compaction process is persistent, meaning any trims, clears, or summaries carry forward to subsequent steps of the run.

For details on the various compaction strategies, their triggers, and how they preserve tool-call/return invariants, see [Compaction Strategies](#4.1).

### Compaction Strategy Overview

The following table summarizes the available compaction strategies:

| Component | Cost | What it does | Reach for it when |
|---|---|---|---|
| `ClampOversizedMessages` | zero-LLM | Head/tail-truncates a single oversized part (response text, tool-call args) | One runaway generation blew past the context cap and no other strategy can reach it |
| `SlidingWindowCompaction` | zero-LLM | Drops the oldest whole messages down to a tail | You only need the recent turns and can discard old context entirely |
| `ClearToolResults` | zero-LLM | Blanks the content of old tool *results* in place, keeping the last `keep_pairs` | Tool outputs dominate context and can be re-fetched on demand (the cheap first tier) |
| `DeduplicateFileReads` | zero-LLM | Blanks every file read superseded by a newer read of the same file | The agent re-reads files and only the latest version matters |
| `SummarizingCompaction` | one LLM call | Summarizes older messages into a structured summary, keeping the recent tail | Old context still matters but must be compressed; use behind the cheap tiers |
| `TieredCompaction` | escalates | Runs cheap passes first, summarizes only if still over `target_tokens` | You want a sensible default: spend the expensive summary only when needed |
| `FallbackCompaction` | depends on chain | Tries the next strategy when one raises | Summarization can fail and deterministic truncation must keep the run alive |
| `WarnNearLimits` | zero-LLM | Injects an URGENT/CRITICAL warning as limits approach | You want the agent to wrap up rather than have its history rewritten |
| `ReportContextUsage` | zero-LLM | Reports context usage to your application; never edits history | You want a live context gauge in a UI |

Sources:
- [docs/compaction.md:20-35]()
- [pydantic_ai_harness/compaction/README.md:19-31]()

### Token Budget Resolution

Compaction strategies can be configured using `max_messages`, `max_tokens`, or `max_fraction`. The `max_fraction` setting is particularly useful as it resolves against the model's real context window, allowing for a single configuration to work across different models. This resolution relies on the `genai-prices` library to determine the model's context window. If a model's context window cannot be resolved (e.g., for local or bespoke models), a `fallback_context_window` is used.

Sources:
- [docs/compaction.md:40-74]()
- [pydantic_ai_harness/compaction/README.md:37-111]()
- [pydantic_ai_harness/compaction/_shared.py:41]()
- [pydantic_ai_harness/compaction/_context_window.py]()
- [tests/compaction/test_context_budget.py:171-194]()

## Tool Output Limits

The `ToolOutputLimits` capability addresses the issue of oversized tool returns that can quickly consume the context window. Instead of allowing large tool outputs to persist in their entirety, this capability intercepts them at the point of production and applies reduction strategies. This ensures that the token cost of large outputs is paid only once, if at all, and the reduced form is what persists in the message history.

For a deep dive into the different reduction modes, size bands, and how to configure them, see [Tool Output Limits](#4.2).

### Tool Output Reduction Modes

The `ToolOutputLimits` capability offers three primary modes for reducing tool output:

| Mode | Cost | Lossy? | What the model gets |
|---|---|---|---|
| `Truncate` | zero-LLM | yes | A head / tail / head+tail clamp of the text |
| `Spill` | zero-LLM | no | A handle + preview + shape sketch; full payload read back on demand |
| `Summarize` | one LLM call | yes | A size-gated summary (inherits the run's model by default) |

Sources:
- [docs/tool-output-limits.md:29-35]()
- [pydantic_ai_harness/tool_output_limits/README.md:17-21]()

### Tool Output Limits Workflow

The following diagram illustrates the process of how `ToolOutputLimits` intercepts and processes tool returns.

```mermaid
graph TD
    A[Tool Execution] --> B{Tool Return Produced};
    B --> C{Is Tool Output Limits Enabled?};
    C -- No --> D[Tool Return Persists in History];
    C -- Yes --> E[ToolOutputLimits.after_tool_execute];
    E --> F{Select Action based on Size Bands};

    F -- Passthrough --> D;
    F -- Truncate --> G[Truncate Output];
    F -- Spill --> H[Spill Output to OverflowStore];
    F -- Summarize --> I[Summarize Output with LLM];

    G --> J[Reduced Output Persists];
    H --> K[Handle + Preview + Sketch Persist];
    I --> J;

    J --> D;
    K --> D;

    subgraph "Code Entity Space"
        E["ToolOutputLimits.after_tool_execute()"]
        H["OverflowStore (e.g., LocalFileStore)"]
        I["Summarize (uses ctx.model or specified model)"]
        F["_select_action()"]
        G["truncate_text()"]
        K["read_tool_result() tool"]
    end

    subgraph "Natural Language Space"
        A[Tool Execution]
        B[Tool Return Produced]
        C[Is Tool Output Limits Enabled?]
        D[Tool Return Persists in History]
        J[Reduced Output Persists]
    end
```

Sources:
- [pydantic_ai_harness/tool_output_limits/_capability.py:76-123]()
- [pydantic_ai_harness/tool_output_limits/_bands.py:31-101]()
- [pydantic_ai_harness/tool_output_limits/_payload.py:160-176]()
- [pydantic_ai_harness/tool_output_limits/_store.py]()
- [tests/tool_output_limits/test_tool_output_limits.py:117-125]()

## Conversation Search and Cache Stability

Beyond managing the active context window, the harness also provides mechanisms for searching through conversation history, including turns that have been dropped due to compaction. This allows the agent to retrieve relevant information even if it's no longer in the immediate context. Additionally, the system includes features to detect and warn about prompt-cache prefix collapse, ensuring the stability of the prompt cache and preventing unexpected behavior from model provider changes.

For more information on how conversation history is searched and prompt cache stability is maintained, see [Conversation Search and Cache Stability](#4.3).

### Conversation Search and Prompt Cache Protection

```mermaid
graph TD
    A[Agent Conversation History] --> B{Compaction Strategies};
    B -- Dropped Turns --> C[Stored History (including dropped turns)];
    B -- Retained Turns --> D[Active Context Window];

    C --> E[Conversation Search (BM25)];
    E --> F[Relevant History for Agent];

    G[Model Provider] --> H[Prompt Cache];
    H --> I{Cache Stability Checks};
    I -- Warn on Collapse --> J[Agent Warned of Cache Bust];
    I -- Stable --> K[Prompt Cache Used];

    subgraph "Code Entity Space"
        C["pydantic_ai_harness.compaction._receipts"]
        E["pydantic_ai_harness.conversation_search"]
        I["pydantic_ai_harness.cache_stability"]
    end

    subgraph "Natural Language Space"
        A[Agent Conversation History]
        B[Compaction Strategies]
        D[Active Context Window]
        F[Relevant History for Agent]
        G[Model Provider]
        H[Prompt Cache]
        J[Agent Warned of Cache Bust]
        K[Prompt Cache Used]
    end
```

Sources:
- [pydantic_ai_harness/compaction/_receipts.py]()
- [pydantic_ai_harness/conversation_search/README.md]() (not provided, but implied by TOC)
- [pydantic_ai_harness/cache_stability/README.md]() (not provided, but implied by TOC)

---

