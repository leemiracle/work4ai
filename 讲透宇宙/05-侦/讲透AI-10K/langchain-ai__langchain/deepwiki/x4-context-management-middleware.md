<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page Context Management Middleware · fetched 2026-11-19 -->

# Context Management Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/middleware/_retry.py](libs/langchain_v1/langchain/agents/middleware/_retry.py)
- [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py](libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py)
- [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py](libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py)
- [libs/langchain_v1/langchain/agents/middleware/model_retry.py](libs/langchain_v1/langchain/agents/middleware/model_retry.py)
- [libs/langchain_v1/langchain/agents/middleware/pii.py](libs/langchain_v1/langchain/agents/middleware/pii.py)
- [libs/langchain_v1/langchain/agents/middleware/summarization.py](libs/langchain_v1/langchain/agents/middleware/summarization.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py](libs/langchain_v1/langchain/agents/middleware/tool_emulator.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_retry.py](libs/langchain_v1/langchain/agents/middleware/tool_retry.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_overrides.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_overrides.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_model_call.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_model_call.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_tool_call.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_tool_call.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_call_limit.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_call_limit.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_retry.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_retry.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_call_limit.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_call_limit.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_emulator.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_emulator.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_retry.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_retry.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py](libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py](libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py)

</details>



## Purpose and Scope

This document specifies the technical architecture and implementation details of the context management middleware subsystem in the `langchain_v1` package (`libs/langchain_v1/langchain/agents/middleware/`) [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). The context management middleware suite encompasses modules for conversation summarization, context editing, todo list handling, dynamic tool selection, model fallback, and sensitive information (PII) redaction [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35]().

These middleware intercept key agent lifecycle hooks (such as `before_model`, `wrap_model_call`, and `wrap_tool_call`) as well as manipulate streaming protocol events via `StreamTransformer` implementations [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115](). Their coordinated functions include regulating conversation length, redacting sensitive data in-flight, pruning or emulating available tools, isolating auxiliary internal model calls from public telemetry, and adapting model invocation requests depending on runtime conditions [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]().

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](), [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35]()

---

## 1. Summarization Middleware (`SummarizationMiddleware`)

The summarization middleware manages conversation history length by monitoring token usage [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). When conversation length surpasses a configured threshold (`trigger`), it compresses older messages into a structured AI-generated summary [libs/langchain_v1/langchain/agents/middleware/summarization.py:43-88](). This summary replaces obsolete conversation segments, preserving a configurable amount of recent context [libs/langchain_v1/langchain/agents/middleware/summarization.py:101-103]().

### Implementation and Data Flow

`SummarizationMiddleware` is implemented in `libs/langchain_v1/langchain/agents/middleware/summarization.py` [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). It registers as an agent middleware component and hooks into the agent runtime via the `before_model` lifecycle method to decide if summarization should trigger [libs/langchain_v1/langchain/agents/middleware/summarization.py:31-38]().

Title: SummarizationMiddleware Lifecycle Data Flow
```mermaid
graph TD
    A["AgentStateMessages"] --> B["CountTokensUsingTokenCounter"]
    B --> C{"IsTokenCountGreaterThanTriggerThreshold"}
    C -->|No| D["ReturnNoneNoSummarization"]
    C -->|Yes| E["PartitionMessagesToSummarizeAndPreserved"]
    E --> F["PreparePromptWithDefaultSummaryPrompt"]
    F --> G["InvokeAuxiliarySummarizationModel"]
    G --> H["ReceiveSummarizedAIMessage"]
    H --> I["ConstructRemoveMessageEvents"]
    I --> J["ReturnPartialAgentStateUpdate"]
```
**Diagram 1: SummarizationMiddleware Lifecycle Data Flow**

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:33-195]()

Key implementation points:
- Uses customizable `trigger` and `keep` configurations to control when summarization activates [libs/langchain_v1/langchain/agents/middleware/summarization.py:125-170]().
- Accepts either a model instance or model name string, supporting lazy initialization via `init_chat_model` [libs/langchain_v1/langchain/agents/middleware/summarization.py:37]().
- Maintains a token counter callable (default uses approximate counting heuristics), with the ability to plug in model-specific counters [libs/langchain_v1/langchain/agents/middleware/summarization.py:19-23]().
- Implements message partitioning logic to select which messages to summarize vs. which are preserved [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]().
- Summarization prompt, `DEFAULT_SUMMARY_PROMPT`, defines structured sections (SESSION INTENT, SUMMARY, ARTIFACTS, NEXT STEPS), enforcing a standardized summary format [libs/langchain_v1/langchain/agents/middleware/summarization.py:43-88]().
- Effects updates on the conversation by creating remove commands to delete old messages and inserting the summary message [libs/langchain_v1/langchain/agents/middleware/summarization.py:10-17]().
- Uses LangGraph `RemoveMessage` primitives for message removal to maintain graph state consistency [libs/langchain_v1/langchain/agents/middleware/summarization.py:15]().

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:33-195](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]()

### Key Classes and Concepts

| Concept | Description | File Reference |
|---|---|---|
| `ContextSize` Union | Type supporting context size specifications via fraction of max tokens, absolute tokens, or number of messages [libs/langchain_v1/langchain/agents/middleware/summarization.py:125-170](). | [libs/langchain_v1/langchain/agents/middleware/summarization.py:125-170]() |
| `DEFAULT_SUMMARY_PROMPT` | The fixed prompt template used for instructing the summarization model with explicit sections to populate [libs/langchain_v1/langchain/agents/middleware/summarization.py:43-88](). | [libs/langchain_v1/langchain/agents/middleware/summarization.py:40-96]() |
| `_partition_messages` method | Internal helper to split messages between those to summarize and those to preserve according to the `keep` parameter count. | [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]() |

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:40-195](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]()

---

## 2. PII Redaction and Safety Middleware (`PIIMiddleware`)

The PII middleware continuously scans conversational messages, tool inputs/outputs, and state snapshots to detect and redact sensitive personally identifiable information (PII) such as emails, credit cards, IP addresses, MAC addresses, and URLs [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35]().

### Detection and Redaction Engine

PII detection combines regex-based scanning with semantic validations (e.g., Luhn checksum for credit cards) implemented in the `_redaction.py` module [libs/langchain_v1/langchain/agents/middleware/_redaction.py:1-45](). Identified instances generate `PIIMatch` records which the middleware then applies configured redaction strategies to [libs/langchain_v1/langchain/agents/middleware/_redaction.py:12-23]().

Title: PII Detection and Redaction Pipeline
```mermaid
graph TD
    A["InputTextContent"] --> B["PIIDetectorFunctions"]
    B --> C["detect_email"]
    B --> D["detect_credit_card"]
    B --> E["detect_ip"]
    B --> F["detect_mac_address"]
    B --> G["detect_url"]
    C & D & E & F & G --> H["ListOfPIIMatchObjects"]
    H --> I["ApplySelectedRedactionStrategies"]
```
**Diagram 2: PII Detection and Redaction Pipeline**

Sources: [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py:33-43]()

### Streaming Redaction Transformer: `_PIIStreamTransformer`

- Implemented in `libs/langchain_v1/langchain/agents/middleware/pii.py`, `_PIIStreamTransformer` subclasses LangGraph’s `StreamTransformer` [libs/langchain_v1/langchain/agents/middleware/pii.py:50-63]().
- It intercepts protocol events of types `messages`, `tools`, and `values` in flight, mutating the streamed content blocks by applying redaction to sensitive data before downstream processing [libs/langchain_v1/langchain/agents/middleware/pii.py:65-115]().
- Maintains a sliding buffer per `(run_id, content_block_index)` keyed partition to handle PII patterns that span across chunk boundaries, using a configurable trailing buffer size (`_DEFAULT_STREAM_LOOKBACK`, default 128 characters) [libs/langchain_v1/langchain/agents/middleware/pii.py:39-84]().
- Handles and redacts PII in tool inputs, tool output deltas, and conversation message streams, ensuring no sensitive data leaks into logs or external telemetry [libs/langchain_v1/langchain/agents/middleware/pii.py:90-170]().

Sources: [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115]()

---

## 3. Tool Selection and Emulation Middleware

This collection of middleware components manages the set of tools available to models dynamically, either restricting tools based on selection models or emulating tool execution responses using dedicated language models for testing and fault tolerance [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]().

### Tool Emulation: `LLMToolEmulator`

`LLMToolEmulator` middleware intercepts calls to configured tools and substitutes actual tool execution with generated responses from an auxiliary language model [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]().

Title: Tool Emulation Middleware Execution Flow
```mermaid
graph TD
    A["ToolCallRequest"] --> B{"ShouldEmulateTool"}
    B -->|No| C["ExecuteToolNormallyViaHandler"]
    B -->|Yes| D["FormPromptWithToolDetails"]
    D --> E["InvokeEmulatorLLMModel"]
    E --> F["ReturnToolMessageWithEmulatedOutput"]
```
**Diagram 3: Tool Emulation Middleware Execution Flow**

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]()

- Initialized with an optional list of tools to emulate (by name or instance). When the list is `None`, all tools are emulated [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:80-121]().
- Uses a configurable emulator LLM model, defaulting to `anthropic:claude-sonnet-4-5-20250929` [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:26-144]().
- Applies `InternalCallTransformer` to mark these auxiliary emulator calls as internal, preventing pollution of public message logs [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:73-78]().
- If a non-emulated tool call is encountered, the middleware defers execution to the original handler unmodified [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:145-167]().

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]()

### Dynamic Tool Selection: `LLMToolSelectorMiddleware`

This middleware dynamically filters the active toolset before the primary model invocation by running a lightweight selection policy or model [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172](). It tailors which tools are exposed to the main model based on the current conversational context or state.

- Fine-grained tool pruning supports improved performance and relevance by hiding unnecessary or irrelevant tools at runtime [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]().
- Tested via unit test implementations in `tests/unit_tests/agents/middleware/implementations/test_tool_selection.py` [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]().

Sources: [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]()

---

## 4. Model Fallback Middleware (`ModelRetryMiddleware`)

The `ModelRetryMiddleware` enables retrying alternate language models transparently if the primary model fails or returns unhandled exceptions [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-28](). This middleware is primarily focused on retrying the *same* model call, but its `on_failure` parameter can be configured to raise an error, which could then be caught by an external fallback mechanism [libs/langchain_v1/langchain/agents/middleware/model_retry.py:162-170]().

- It supports configurable `max_retries`, `retry_on` exception types, and exponential backoff parameters (`backoff_factor`, `initial_delay`, `max_delay`, `jitter`) [libs/langchain_v1/langchain/agents/middleware/model_retry.py:135-144]().
- The `wrap_model_call` method intercepts model invocations, retrying them if an exception matching `retry_on` occurs [libs/langchain_v1/langchain/agents/middleware/model_retry.py:200-208]().
- On exhaustion of retries, `on_failure` dictates behavior: `'continue'` (return an error message), `'error'` (re-raise the exception), or a custom callable to format the error [libs/langchain_v1/langchain/agents/middleware/model_retry.py:162-170]().

Sources: [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-28](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_retry.py:100-111]()

---

## 5. Internal Call Suppression (`InternalCallTransformer`)

Middleware that makes auxiliary model invocations (such as for summarization, tool emulation, or tool selection) must isolate these internal calls from the public event log and message history streams [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().

### Implementation Details

- `InternalCallTransformer` is a LangGraph `StreamTransformer` registered before built-in transformers to intercept `messages` events [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().
- It checks for the presence of internal call metadata tags inserted using `internal_call_metadata()` [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:32-35]().
- Events tagged as internal calls are dropped from the `run.messages` projection and raw event logs, preventing these intermediate calls from polluting user-visible history or telemetry [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().

Title: Internal Call Suppression Pipeline
```mermaid
graph TD
    A["AuxiliaryModelCallFromMiddleware"] --> B["AttachInternalCallMetadata"]
    B --> C["InternalCallTransformerProcess"]
    C --> D{"IsCallTaggedAsInternal"}
    D -->|Yes| E["DropEventFromLogs"]
    D -->|No| F["ForwardEventUnchanged"]
```
**Diagram 4: Internal Call Suppression Pipeline**

Sources: [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]()

- Registered only when context management middleware components require it, ensuring minimal overhead [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:73-78]().
- Supports telemetry hygiene by cleanly isolating internal LLM invocations [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().

Sources: [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]()

---

## Summary Table of Middleware Components

| Middleware | Purpose | Key Classes / Functions | File Location |
|---|---|---|---|
| `SummarizationMiddleware` | Compress conversation history by summarizing when token/message limits exceeded | `SummarizationMiddleware`, `DEFAULT_SUMMARY_PROMPT`, `_partition_messages` | libs/langchain_v1/langchain/agents/middleware/summarization.py |
| `PIIMiddleware` | Detect and redact sensitive personal data in streamed messages and state | `_PIIStreamTransformer`, redaction detectors (`detect_email`, `detect_credit_card` etc.) | libs/langchain_v1/langchain/agents/middleware/pii.py |
| `LLMToolEmulator` | Emulate tool responses via auxiliary LLM calls during testing or selective tool invocation | `LLMToolEmulator.wrap_tool_call`, uses `InternalCallTransformer` | libs/langchain_v1/langchain/agents/middleware/tool_emulator.py |
| `LLMToolSelectorMiddleware` | Dynamically select/narrow available tools based on context and policies | Model selection logic tested in unit tests | libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py |
| `ModelRetryMiddleware` | Retry LLM model calls on failure with configurable backoff | `ModelRetryMiddleware.wrap_model_call`, `should_retry_exception` | libs/langchain_v1/langchain/agents/middleware/model_retry.py |
| `InternalCallTransformer` | Suppress internal auxiliary LLM call events from public message logs | `InternalCallTransformer.process`, `internal_call_metadata` | libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py |

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-195](), [libs/langchain_v1/langchain/agents/middleware/pii.py:1-115]()

---

## Detailed Data Flow: Bridging Natural Language Space to Code Entities

Title: Natural Language Space to Code Entities - Summarization and Model Retry
```mermaid
graph LR
    NL["NaturalLanguageInput"] --> Summarize["SummarizationMiddleware"]
    Summarize --> SummModel["BaseChatModelInvoked"]
    SummModel --> SummaryAI["AIMessageSummarizedContext"]
    SummaryAI --> RemoveOld["RemoveMessageEvents"]
    RemoveOld --> AgentState["AgentStateMessagesUpdated"]

    AgentState --> ModelCall["ModelCall"]
    ModelCall -wrap_model_call-> ModelRetry["ModelRetryMiddleware"]
    ModelRetry -retries-> ModelCaller["BaseChatModelInvoke"]
```
**Diagram 5: Flow from Conversational Input through Summarization and Model Retry**

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:10-195](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:200-208]()

Title: Tool Call Processing and PII Redaction Integration
```mermaid
graph LR
    AgentCall["AgentEvaluatorCallsTool"] --> ToolCall["WrapToolCallLLMToolEmulatorOrReal"]
    ToolCall -->|Emulate| EmuModel["EmulatorBaseChatModel"]
    EmuModel --> ToolResponse["GeneratedToolMessage"]
    ToolCall -->|Real| RunTool["ExecuteActualBaseTool"]
    ToolResponse & RunTool --> AgentResponse["ToolMessageToAgent"]

    AgentResponse --> StateUpdate["AgentStateUpdated"]
    StateUpdate --> PIIRedactor["_PIIStreamTransformerInStream"]
    PIIRedactor --> SanitizedLogs["RedactedPublicLogsAndMessages"]
```
**Diagram 6: Tool Call Processing and PII Redaction Integration**

Sources: [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115](), [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:145-185]()

---

## Closing Notes

The context management middleware suite in `langchain_v1` is designed for extensibility and robustness [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). By leveraging composable agent middleware, granular stream transformers, and auxiliary model invocations tagged for internal isolation, it provides a rich ecosystem for managing conversation context dynamically while safeguarding privacy and facilitating complex agent workflows [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115]().

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](), [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115]()

---

## References

- [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-195]()
- [libs/langchain_v1/langchain/agents/middleware/pii.py:1-170]()
- [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]()
- [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]()
- [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-28]()
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]()

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-195]()

---

