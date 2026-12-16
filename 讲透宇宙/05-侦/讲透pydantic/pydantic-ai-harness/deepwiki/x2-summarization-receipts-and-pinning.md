<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · extra page Summarization, Receipts and Pinning · fetched 2026-11-25 -->

# Summarization, Receipts and Pinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compaction.md](docs/compaction.md)
- [pydantic_ai_harness/compaction/README.md](pydantic_ai_harness/compaction/README.md)
- [pydantic_ai_harness/compaction/_pinning.py](pydantic_ai_harness/compaction/_pinning.py)
- [pydantic_ai_harness/compaction/_receipts.py](pydantic_ai_harness/compaction/_receipts.py)
- [pydantic_ai_harness/compaction/_shared.py](pydantic_ai_harness/compaction/_shared.py)
- [pydantic_ai_harness/compaction/_summarizing_compaction.py](pydantic_ai_harness/compaction/_summarizing_compaction.py)
- [tests/compaction/test_compaction.py](tests/compaction/test_compaction.py)
- [tests/compaction/test_context_budget.py](tests/compaction/test_context_budget.py)
- [tests/compaction/test_durable_summarizing_compaction.py](tests/compaction/test_durable_summarizing_compaction.py)

</details>



This page details the advanced context management features within the `pydantic-ai-harness` compaction subsystem, focusing on `SummarizingCompaction`. It covers anchored incremental summarization, the cross-model bridge note, compaction receipts for transparency, and the pinning mechanism (`pin`, `is_pinned`, `reinject_pinned`) for preserving durable state. It also touches upon the durable execution behavior of summarizing compaction.

## Anchored Incremental Summarization

`SummarizingCompaction` is an LLM-powered strategy that compresses older messages into a structured summary when the conversation history exceeds a defined token limit [docs/compaction.md:30-30](). This summary then replaces the original messages, ensuring that important context is retained while reducing the overall token count. The key innovation here is "anchored incremental summarization."

Instead of generating a completely new summary each time, `SummarizingCompaction` can update an existing summary. This is achieved by feeding the previous summary back to the summarizer model as an anchor, along with the new messages to be summarized [pydantic_ai_harness/compaction/_summarizing_compaction.py:97-104](). This approach helps prevent "summary-of-summary decay," where repeated summarization of summaries can lead to loss of detail and coherence.

The default prompt used for summarization is designed to extract specific types of information, organized under headings like "Intent," "Key decisions," "Artifacts," "Current state," "Next steps," and "Open questions" [pydantic_ai_harness/compaction/_summarizing_compaction.py:58-89](). This structured output ensures that the summary is useful for the agent to continue its task.

### Cross-Model Bridge Note

When the model used for summarization (`SummarizingCompaction` can use a different model than the main agent) differs from the model continuing the task, a "cross-model bridge note" is prepended to the summary [pydantic_ai_harness/compaction/_summarizing_compaction.py:106-109](). This note, such as "This summary was produced by a different model than the one continuing the task," informs the resuming model that the summary is a handoff from another model family. This helps the agent interpret the summary correctly and avoids potential confabulation or misinterpretation due to differing model characteristics.

The model family is determined by a heuristic that extracts a coarse token (e.g., "gpt" from "openai:gpt-4o") from the model name [pydantic_ai_harness/compaction/_summarizing_compaction.py:141-157]().

```mermaid
graph TD
    A[Agent Conversation History] --> B{Token Limit Exceeded?};
    B -- Yes --> C[SummarizingCompaction Triggered];
    C --> D{Previous Summary Exists?};
    D -- Yes --> E[Feed Previous Summary as Anchor];
    D -- No --> F[Generate New Summary];
    E --> G[Summarizer Model];
    F --> G;
    G --> H[New/Updated Summary];
    H --> I{Summarizer Model != Agent Model?};
    I -- Yes --> J[Prepend Cross-Model Bridge Note];
    J --> K[Insert Summary into History];
    I -- No --> K;
    K --> L[Agent Continues with Compacted History];
```
**Diagram 1: Anchored Incremental Summarization Flow**
Sources: [pydantic_ai_harness/compaction/_summarizing_compaction.py:97-104](), [pydantic_ai_harness/compaction/_summarizing_compaction.py:106-109](), [pydantic_ai_harness/compaction/_summarizing_compaction.py:141-157]()

## Compaction Receipts

Compaction receipts provide transparency about the compaction process. After a compaction strategy (like `SummarizingCompaction` or `SlidingWindowCompaction`) modifies the conversation history by summarizing or dropping messages, it can append a standard receipt to the surviving history [pydantic_ai_harness/compaction/_receipts.py:1-13](). This receipt informs the model that its memory of the history before that point is "secondhand" or has been dropped, prompting it to re-verify critical facts rather than confabulate.

A receipt is a `UserPromptPart` with special metadata (`_RECEIPT_METADATA`) that distinguishes it from a regular user turn [pydantic_ai_harness/compaction/_receipts.py:94-104](). The content of the receipt is deterministic, meaning it's a pure function of its inputs (dropped messages, dropped tokens, strategy name, and an optional transcript handle), ensuring testability and consistency [pydantic_ai_harness/compaction/_receipts.py:74-91]().

The receipt includes:
*   The number of `dropped_messages`.
*   The estimated `dropped_tokens`.
*   The `by` field, indicating which strategy performed the compaction.
*   An optional `handle` for the persisted run history, discovered via `TranscriptHandleProvider` [pydantic_ai_harness/compaction/_receipts.py:38-59](). `StepPersistence` implements this by returning its `run_id`.

Receipts are recorded as `ReceiptInfo` objects within a `ContextVar` scope and drained onto the compaction span as an OpenTelemetry event named `compaction.receipt` [pydantic_ai_harness/compaction/_receipts.py:121-158]().

```mermaid
graph TD
    A[Compaction Strategy] --> B{History Modified?};
    B -- Yes --> C[Calculate Dropped Messages/Tokens];
    C --> D[Discover Transcript Handle (Optional)];
    D --> E[Format Receipt String];
    E --> F[Create UserPromptPart with _RECEIPT_METADATA];
    F --> G[Append Receipt to Surviving History];
    F --> H[Record ReceiptInfo as OTel Event];
    G --> I[Agent Continues with Receipted History];
```
**Diagram 2: Compaction Receipt Flow**
Sources: [pydantic_ai_harness/compaction/_receipts.py:1-13](), [pydantic_ai_harness/compaction/_receipts.py:38-59](), [pydantic_ai_harness/compaction/_receipts.py:74-91](), [pydantic_ai_harness/compaction/_receipts.py:94-104](), [pydantic_ai_harness/compaction/_receipts.py:121-158]()

## Pinning (`pin`, `is_pinned`, `reinject_pinned`)

Pinning is a mechanism to mark specific message content as load-bearing, ensuring that it is never summarized away or dropped by any compaction strategy [pydantic_ai_harness/compaction/_pinning.py:1-8](). This is crucial for maintaining durable task state or scratchpad content that the model needs to guarantee will persist across compaction events.

*   **`pin(content: str) -> UserPromptPart`**: This function marks a string `content` with model-invisible `TextContent.metadata` (`_PIN_METADATA`) and wraps it in a `UserPromptPart` [pydantic_ai_harness/compaction/_pinning.py:28-34](). When this `UserPromptPart` is added to the message history, compaction strategies are instructed to preserve it.
*   **`is_pinned(part: object) -> bool`**: This utility function checks if a given message part carries the `_PIN_METADATA` marker, indicating it is pinned [pydantic_ai_harness/compaction/_pinning.py:37-44]().
*   **`reinject_pinned(original: Sequence[ModelMessage], compacted: list[ModelMessage]) -> list[ModelMessage]`**: This function ensures that any pinned parts from the `original` message history that were inadvertently dropped during compaction are re-injected into the `compacted` history [pydantic_ai_harness/compaction/_pinning.py:66-73](). It collects all pinned parts from the original history, identifies which ones are missing from the compacted history, and then re-inserts them. Missing pinned parts are gathered into a single `ModelRequest` and placed right after any leading system/summary messages in the compacted history, ensuring they are near the top of the surviving context [pydantic_ai_harness/compaction/_pinning.py:74-90](). This function is a no-op if no pins were dropped or if the original history contained no pinned messages, making it safe to call unconditionally.

```mermaid
graph TD
    A[Original Message History] --> B{Compaction Strategy};
    B --> C[Compacted Message History];
    A -- "Collect Pinned Parts" --> D[Pinned Parts from Original];
    C -- "Collect Pinned Parts" --> E[Pinned Parts from Compacted];
    D --> F{Compare D and E};
    F -- Missing Pins Found --> G[Create New ModelRequest for Missing Pins];
    G --> H[Re-inject Missing Pins into Compacted History];
    F -- No Missing Pins --> C;
    H --> I[Final Compacted History with Re-injected Pins];
```
**Diagram 3: Pinning and Re-injection Flow**
Sources: [pydantic_ai_harness/compaction/_pinning.py:1-8](), [pydantic_ai_harness/compaction/_pinning.py:28-34](), [pydantic_ai_harness/compaction/_pinning.py:37-44](), [pydantic_ai_harness/compaction/_pinning.py:66-73](), [pydantic_ai_harness/compaction/_pinning.py:74-90]()

## Durable Execution of Summarizing Compaction

When `SummarizingCompaction` is used in a durable execution environment (e.g., with DBOS or Temporal), its behavior is designed to be robust and replay-safe. The `summarize` operation within `SummarizingCompaction` is marked as a `durable_operation` [pydantic_ai_harness/compaction/_summarizing_compaction.py:12-12](). This means that if the workflow is replayed, the summarization step will not be re-executed if it has already completed successfully. Instead, the previously recorded result (the summary) will be retrieved and used, ensuring determinism and avoiding redundant LLM calls.

For example, in a DBOS workflow, if `SummarizingCompaction` is triggered, the `summarize` method will be called. If the workflow is later replayed from a checkpoint, DBOS will recognize the `durable_operation` and return the cached summary result without invoking the LLM again [tests/compaction/test_durable_summarizing_compaction.py:109-122](). This is critical for cost efficiency and consistent behavior in long-running, fault-tolerant agent runs. The `id` of the `SummarizingCompaction` capability is used to identify the durable operation, ensuring stability across replays [tests/compaction/test_durable_summarizing_compaction.py:104-106]().

Sources: [pydantic_ai_harness/compaction/_summarizing_compaction.py:12-12](), [tests/compaction/test_durable_summarizing_compaction.py:104-106](), [tests/compaction/test_durable_summarizing_compaction.py:109-122]()

---

