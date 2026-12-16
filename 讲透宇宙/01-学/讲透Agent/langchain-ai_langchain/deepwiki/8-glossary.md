<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/messages/ai.py](libs/core/langchain_core/messages/ai.py)
- [libs/core/langchain_core/messages/base.py](libs/core/langchain_core/messages/base.py)
- [libs/core/langchain_core/messages/chat.py](libs/core/langchain_core/messages/chat.py)
- [libs/core/langchain_core/messages/function.py](libs/core/langchain_core/messages/function.py)
- [libs/core/langchain_core/messages/human.py](libs/core/langchain_core/messages/human.py)
- [libs/core/langchain_core/messages/modifier.py](libs/core/langchain_core/messages/modifier.py)
- [libs/core/langchain_core/messages/system.py](libs/core/langchain_core/messages/system.py)
- [libs/core/langchain_core/messages/tool.py](libs/core/langchain_core/messages/tool.py)
- [libs/core/langchain_core/messages/utils.py](libs/core/langchain_core/messages/utils.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/langchain_core/utils/_merge.py](libs/core/langchain_core/utils/_merge.py)
- [libs/core/langchain_core/utils/formatting.py](libs/core/langchain_core/utils/formatting.py)
- [libs/core/tests/unit_tests/messages/test_ai.py](libs/core/tests/unit_tests/messages/test_ai.py)
- [libs/core/tests/unit_tests/messages/test_utils.py](libs/core/tests/unit_tests/messages/test_utils.py)
- [libs/core/tests/unit_tests/prompts/__snapshots__/test_chat.ambr](libs/core/tests/unit_tests/prompts/__snapshots__/test_chat.ambr)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/test_messages.py](libs/core/tests/unit_tests/test_messages.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)
- [libs/core/tests/unit_tests/utils/test_formatting.py](libs/core/tests/unit_tests/utils/test_formatting.py)
- [libs/langchain_v1/langchain/agents/factory.py](libs/langchain_v1/langchain/agents/factory.py)
- [libs/langchain_v1/langchain/agents/middleware/__init__.py](libs/langchain_v1/langchain/agents/middleware/__init__.py)
- [libs/langchain_v1/langchain/agents/middleware/context_editing.py](libs/langchain_v1/langchain/agents/middleware/context_editing.py)
- [libs/langchain_v1/langchain/agents/middleware/todo.py](libs/langchain_v1/langchain/agents/middleware/todo.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_selection.py](libs/langchain_v1/langchain/agents/middleware/tool_selection.py)
- [libs/langchain_v1/langchain/agents/middleware/types.py](libs/langchain_v1/langchain/agents/middleware/types.py)
- [libs/langchain_v1/langchain/agents/structured_output.py](libs/langchain_v1/langchain/agents/structured_output.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format.py)
- [libs/model-profiles/langchain_model_profiles/cli.py](libs/model-profiles/langchain_model_profiles/cli.py)
- [libs/model-profiles/tests/unit_tests/test_cli.py](libs/model-profiles/tests/unit_tests/test_cli.py)
- [libs/partners/anthropic/langchain_anthropic/data/_profiles.py](libs/partners/anthropic/langchain_anthropic/data/_profiles.py)
- [libs/partners/deepseek/langchain_deepseek/data/_profiles.py](libs/partners/deepseek/langchain_deepseek/data/_profiles.py)
- [libs/partners/fireworks/langchain_fireworks/data/_profiles.py](libs/partners/fireworks/langchain_fireworks/data/_profiles.py)
- [libs/partners/groq/langchain_groq/data/_profiles.py](libs/partners/groq/langchain_groq/data/_profiles.py)
- [libs/partners/huggingface/langchain_huggingface/data/_profiles.py](libs/partners/huggingface/langchain_huggingface/data/_profiles.py)
- [libs/partners/mistralai/langchain_mistralai/data/_profiles.py](libs/partners/mistralai/langchain_mistralai/data/_profiles.py)
- [libs/partners/openai/langchain_openai/data/_profiles.py](libs/partners/openai/langchain_openai/data/_profiles.py)
- [libs/partners/openrouter/langchain_openrouter/data/_profiles.py](libs/partners/openrouter/langchain_openrouter/data/_profiles.py)
- [libs/partners/perplexity/langchain_perplexity/data/_profiles.py](libs/partners/perplexity/langchain_perplexity/data/_profiles.py)
- [libs/partners/xai/langchain_xai/data/_profiles.py](libs/partners/xai/langchain_xai/data/_profiles.py)

</details>



## Purpose and Scope

This page defines selected LangChain terms and connects them to the code entities shown in the source excerpts. It focuses on runnable execution, messages, agent middleware, model-profile vocabulary, output compatibility versions, and testing infrastructure. Where implementation details vary across packages, entries cite the relevant core or partner files. `[libs/core/langchain_core/runnables/base.py:134-178]()`

Sources: `[libs/core/langchain_core/runnables/base.py:134-178]()`

---

## 1. Core Abstractions & LCEL

### Runnable

A `Runnable[Input, Output]` is the core abstraction for a unit of work that can be invoked, batched, streamed, transformed, and composed. Its interface includes synchronous and asynchronous methods (`invoke`/`ainvoke`, `batch`/`abatch`, `stream`/`astream`, `astream_log`), and runnable instances expose input, output, and configuration schemas. The base class describes `RunnableSequence` and `RunnableParallel` as the principal composition primitives. `[libs/core/langchain_core/runnables/base.py:197-214]()`

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]()`

### LCEL (LangChain Expression Language)

LCEL is the common name for composing runnable work declaratively. In the implementation excerpt, sequential composition is represented by `RunnableSequence`; the `|` operator connects runnable outputs to the next runnable’s input. `RunnableParallel` provides concurrent fan-out, sending the same input to multiple runnables. A dictionary in a sequence is also described as a way to construct parallel work. `[libs/core/langchain_core/runnables/base.py:162-178]()`

Sources: `[libs/core/langchain_core/runnables/base.py:162-178]()`

### RunnableConfig

`RunnableConfig` is a partial-configuration `TypedDict` for runnable calls. Its fields include `tags`, `metadata`, `callbacks`, `run_name`, `max_concurrency`, `recursion_limit`, `configurable`, and `run_id`. Partial configs can be merged, and child runnables can inherit configuration through `var_child_runnable_config`, a `ContextVar`; the config module also defines `ensure_config`, `merge_configs`, and `set_config_context`. `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]`, `[libs/core/langchain_core/runnables/base.py:52-64]()`

Sources: `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]`, `[libs/core/langchain_core/runnables/base.py:52-64]()`

### Runnable events

`astream_events` exposes a stream of structured events for runnable execution. The v2 tests demonstrate events such as `on_chain_start`, `on_chain_stream`, `on_chain_end`, `on_tool_start`, and `on_tool_end`, with fields including the event name, run ID, parent IDs, tags, metadata, and event data. `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:101-193]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:101-193]()`

### RunnableWithMessageHistory

`RunnableWithMessageHistory` is a runnable wrapper that reads and updates chat message history for another runnable. Its documented default is to use a `session_id` in the `configurable` section of `RunnableConfig` to select history; configurable history-factory fields can also be supplied. `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:59-65]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:59-65]()`

### Runnable composition and config flow

This diagram maps familiar execution concepts to concrete identifiers shown in the runnable implementation. `[libs/core/langchain_core/runnables/base.py:197-214]`, `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]()`

**Diagram: Runnable composition and inherited configuration**

```mermaid
flowchart LR
    Request["Single input"] --> Invoke["Runnable.invoke"]
    Invoke --> Sequence["RunnableSequence"]
    Sequence --> First["Runnable step"]
    First --> Next["Next runnable receives output"]
    Sequence --> Parallel["RunnableParallel"]
    Parallel --> BranchA["Runnable branch"]
    Parallel --> BranchB["Runnable branch"]

    Config["RunnableConfig"] --> Ensure["ensure_config"]
    Ensure --> Context["var_child_runnable_config"]
    Context --> Child["Child runnable config"]
    Config --> Merge["merge_configs"]
    Merge --> Child
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]`, `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]()`

---

## 2. Messages & Content

### AIMessageChunk

`AIMessageChunk` represents a chunk of an AI message during streaming. Tests demonstrate addition of chunks to accumulate text, merge `additional_kwargs`, combine tool-call chunks, and add token usage metadata (`UsageMetadata`, `InputTokenDetails`, `OutputTokenDetails`). The message utilities module imports `AIMessageChunk` alongside the other message and chunk classes. `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-124]`, `[libs/core/tests/unit_tests/test_messages.py:194-206]`, `[libs/core/langchain_core/messages/utils.py:35-49]`, `[libs/core/langchain_core/messages/ai.py:104-181]()`

Sources: `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-124]`, `[libs/core/tests/unit_tests/test_messages.py:194-206]`, `[libs/core/langchain_core/messages/utils.py:35-49]`, `[libs/core/langchain_core/messages/ai.py:104-181]()`

### ContentBlock

`ContentBlock` is imported from `langchain_core.messages.content` in message tests and associated with `KNOWN_BLOCK_TYPES`. Message utilities include logic that formats dictionary-shaped content blocks as XML, handling types such as `text`, `reasoning`, `image`, `image_url`, and `audio`. `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

Sources: `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

### Message chunks and merging

A message chunk is an incremental message representation that can be combined with another chunk. Tests show `AIMessageChunk` addition preserving the left-hand message’s class, concatenating content, and combining tool-call argument fragments when their indexes match. `merge_message_runs` is a separate utility that combines adjacent messages of the same kind; tests cover text, structured content, tool calls, and preservation of original inputs. `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-174]`, `[libs/core/tests/unit_tests/messages/test_utils.py:35-65]`, `[libs/core/tests/unit_tests/messages/test_utils.py:87-128]()`

Sources: `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-174]`, `[libs/core/tests/unit_tests/messages/test_utils.py:35-65]`, `[libs/core/tests/unit_tests/messages/test_utils.py:87-128]()`

### Message and content flow

This diagram links message-streaming terms to the classes and functions named in the source excerpts. `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

**Diagram: Streaming chunks and structured content**

```mermaid
flowchart LR
    Stream["Incremental AI output"] --> Chunk["AIMessageChunk"]
    Chunk --> Combine["AIMessageChunk addition"]
    Combine --> Message["Combined message content"]
    Structured["Content block data"] --> XML["_format_content_block_xml"]
    XML --> Rendered["XML representation or skipped block"]
    Types["KNOWN_BLOCK_TYPES"] --> Content["ContentBlock"]
```

Sources: `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

---

## 3. Model Profiles & Metadata

### ModelProfile

`ModelProfile` defines capability metadata for language models, derived from projects like `models.dev` and managed via the `langchain-profiles` CLI tool. Partner integration packages bundle generated profile data dictionaries (`_PROFILES`) in modules such as `libs/partners/openai/langchain_openai/data/_profiles.py` and `libs/partners/fireworks/langchain_fireworks/data/_profiles.py`. `[libs/partners/openai/langchain_openai/data/_profiles.py:18-45]`, `[libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-32]()`

Sources: `[libs/partners/openai/langchain_openai/data/_profiles.py:18-45]`, `[libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-32]()`

### `output_version`

`output_version` is a parameter used in provider compatibility layers (such as OpenAI integration) to govern response structure formatting, tool call serialization, and handling of streaming chunks across API schema updates. `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()`

Sources: `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()`

### Augmentations

Augmentations refer to provider or model specific override configurations defined via TOML files that supplement or customize auto-generated model profiles before they are compiled into `_profiles.py` modules by the profile generation tool. `[libs/partners/openai/langchain_openai/data/_profiles.py:1-14]()`

Sources: `[libs/partners/openai/langchain_openai/data/_profiles.py:1-14]()`

---

## 4. Agents & Execution

### Middleware

Middleware is an agent extension mechanism represented by `AgentMiddleware` and related hook functions and request/response types. `ModelRequest` carries the model, messages, system message, tool choice, tools, response format, agent state, runtime context, and model settings. The middleware package exports middleware implementations and hooks, including `before_agent`, `before_model`, `after_model`, `after_agent`, `wrap_model_call`, and `wrap_tool_call`. `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]`, `[libs/langchain_v1/langchain/agents/middleware/__init__.py:31-51]()`

Sources: `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]`, `[libs/langchain_v1/langchain/agents/middleware/__init__.py:31-51]()`

### `tool_node`

`ToolNode` is imported from `langgraph.prebuilt.tool_node` in the agent factory and handles execution semantics for tool calls generated by models within agent graphs. The middleware type module also imports `ToolCallRequest` and `ToolCallWrapper` from the same LangGraph module. `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:27-31]()`

Sources: `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:27-31]()`

### Middleware and tool-node identifiers

This diagram connects agent-interception language to the corresponding symbols visible in the factory and middleware modules. `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]()`

**Diagram: Agent middleware and tool-node vocabulary**

```mermaid
flowchart LR
    Interception["Agent request interception"] --> AgentMiddleware["AgentMiddleware"]
    AgentMiddleware --> ModelRequest["ModelRequest"]
    ModelRequest --> ModelCall["wrap_model_call"]
    ModelRequest --> ToolCall["wrap_tool_call"]
    Execution["Tool execution node"] --> ToolNode["ToolNode"]
    ToolNode --> ToolRequest["ToolCallRequest"]
    ToolNode --> ToolWrapper["ToolCallWrapper"]
```

Sources: `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]()`

---

## 5. Testing & Infrastructure

### Standard tests

Standard tests (`langchain-tests`) provide conformance test suites and pytest plugins to validate chat models, tools, vector stores, retrievers, and key-value stores against consistent behavioral contracts. `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]()`

### Cassette

A cassette refers to a recorded network interaction file (typically VCR-based) used in partner integration test suites (such as OpenAI streaming tests) to replay deterministic API responses without hitting live external endpoints. `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]()`

### Test snapshots and event assertions

The runnable tests use `pytest` and `SnapshotAssertion`; v2 event tests collect `StreamEvent` values and compare event data. The runnable test module also defines `FakeTracer`, which replaces run identifiers with deterministic UUIDs for snapshotting. `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]()`

---

## Summary Table of Key Terms and Locations

| Term | Summary | Source pointer |
|---|---|---|
| `Runnable` | Unit of work supporting invocation, batching, streaming, and composition. | `[libs/core/langchain_core/runnables/base.py:197-214]()` |
| LCEL | Declarative runnable composition using sequence and parallel primitives. | `[libs/core/langchain_core/runnables/base.py:162-178]()` |
| `RunnableConfig` | Partial configuration for runnable calls, including tracing and execution settings. | `[libs/core/langchain_core/runnables/config.py:57-128]()` |
| `AIMessageChunk` | Incremental AI message chunk that tests demonstrate merging with other chunks. | `[libs/core/tests/unit_tests/test_messages.py:50-93]()` |
| `ContentBlock` | Symbol imported from `langchain_core.messages.content` associated with `KNOWN_BLOCK_TYPES`. | `[libs/core/tests/unit_tests/test_messages.py:33-35]()` |
| `ModelProfile` | Capability metadata for language models derived from models.dev and CLI tool. | `[libs/partners/openai/langchain_openai/data/_profiles.py:18-45]()` |
| `output_version` | Parameter governing response structure formatting and tool call serialization. | `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()` |
| Augmentations | Override TOML files supplementing auto-generated model profiles. | `[libs/partners/openai/langchain_openai/data/_profiles.py:1-14]()` |
| Middleware | Agent extension API with `AgentMiddleware`, request/response types, and hooks. | `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]()` |
| `tool_node` | LangGraph node executing tool calls generated by models within agent graphs. | `[libs/langchain_v1/langchain/agents/factory.py:30-36]()` |
| Standard tests | Conformance test suites for models, tools, and vector stores (`langchain-tests`). | `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]()` |
| Cassette | Recorded network interaction file used for deterministic API response replay in tests. | `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]()` |

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]`, `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/factory.py:30-36]`