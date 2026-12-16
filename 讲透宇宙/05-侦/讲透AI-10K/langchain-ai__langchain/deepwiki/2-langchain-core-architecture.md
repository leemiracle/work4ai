<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 2 langchain-core Architecture · fetched 2026-11-19 -->

# langchain-core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/runnables/__init__.py](libs/core/langchain_core/runnables/__init__.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/tools/__init__.py](libs/core/langchain_core/tools/__init__.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_imports.py](libs/core/tests/unit_tests/runnables/test_imports.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/test_imports.py](libs/core/tests/unit_tests/test_imports.py)
- [libs/core/tests/unit_tests/test_pydantic_imports.py](libs/core/tests/unit_tests/test_pydantic_imports.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)

</details>



## Purpose and Scope

The `langchain-core` package serves as blueprinted foundational abstraction layer for the entire LangChain ecosystem. It defines a modular, decoupled set of interfaces that enable seamless interoperability between model providers, tool developers, and framework components. This architecture abstracts core concepts such as execution units (`Runnable` [libs/core/langchain_core/runnables/base.py:197-212]()), conversational messages, language models, prompts, tools, outputs, tracing, and retrieval primitives, providing a stable contract for the rest of LangChain.

This page offers a high-level overview of these core abstractions and their relationships. Detailed technical content is available on dedicated child pages.

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`

---

## 2.1. Runnables and LCEL

At the core is the `Runnable` interface (`Runnable`, `RunnableSequence`, `RunnableParallel`), representing units of executable logic that can be invoked synchronously, asynchronously, in batches, or as streams [libs/core/langchain_core/runnables/base.py:197-212](). This abstraction supports functional composition and orchestration with operators such as `|` and dictionary mappings.

Configurable execution contexts are encapsulated by `RunnableConfig`, handling concurrency, callbacks, tracing metadata, and recursion limits [libs/core/langchain_core/runnables/config.py:57-130](). Advanced control structures include retry mechanisms (`RunnableRetry`) and fallback chains (`RunnableWithFallbacks` [libs/core/langchain_core/runnables/fallbacks.py:37-87]()), along with dynamic fields for behavior customization (`DynamicRunnable` [libs/core/langchain_core/runnables/configurable.py:50-55]()).

Runnables support introspection for constructing runnable execution graphs, facilitating visualization and debugging. For details, see [Runnables and LCEL](#2.1).

### LCEL Execution Flow Architecture

```mermaid
graph TD
    UserInput["UserInput"] --> RunnableSequence["RunnableSequence"]
    RunnableSequence --> RunnableParallel["RunnableParallel"]
    RunnableParallel --> BranchA["BaseChatModel"]
    RunnableParallel --> BranchB["BaseTool"]
    BranchA --> RunnableWithFallbacks["RunnableWithFallbacks"]
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/langchain_core/runnables/passthrough.py:74-133]()`, `[libs/core/langchain_core/runnables/config.py:57-130]()`, `[libs/core/langchain_core/runnables/fallbacks.py:37-87]()`, `[libs/core/langchain_core/runnables/configurable.py:50-55]()`

### 2.1.1. Graph Rendering and Visualization

Runnables can expose their composed structure to render execution graphs in Mermaid, ASCII, or PNG formats, aiding visualization of complex runnable pipelines. For details, see [Graph Rendering and Visualization](#2.1.1).

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`

### 2.1.2. Streaming, Events and Chat History Runnables

Streaming support enables intermediate results to be emitted progressively during execution using `astream_events` v1/v2 [libs/core/langchain_core/runnables/base.py:88-90](). Stateful wrappers like `RunnableWithMessageHistory` manage chat interaction histories alongside runnable executions [libs/core/langchain_core/runnables/history.py:40-100](). For details, see [Streaming, Events and Chat History Runnables](#2.1.2).

Sources: `[libs/core/langchain_core/runnables/base.py:88-90]()`, `[libs/core/langchain_core/runnables/history.py:40-100]()`

---

## 2.2. Messages and Content Blocks

The conversational state is modeled using the `BaseMessage` class hierarchy, with concrete subclasses including `HumanMessage`, `SystemMessage`, `AIMessage`, and `ToolMessage` [libs/core/tests/unit_tests/runnables/test_runnable.py:49-50](). These classes support features such as message chunk merging (`AIMessageChunk` [libs/core/langchain_core/runnables/base.py:52]()), token usage metadata, and utility methods for transformations.

Content within messages is organized as structured content blocks to facilitate handling of multi-modal or compound inputs. For detailed information, refer to [Messages and Content Blocks](#2.2).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:49-50]()`, `[libs/core/langchain_core/runnables/base.py:52]()`

### 2.2.1. Block Translators for Providers

Standardized content block translators provide cross-provider normalization of message content, tool call representations, and multi-modal inputs, supporting major model providers. For details, see [Block Translators for Providers](#2.2.1).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:49-50]()`

---

## 2.3. Language Model Base Classes

Language model interfaces are defined via `BaseChatModel` and the more general `BaseLLM` [libs/core/tests/unit_tests/runnables/test_runnable.py:41-42](). These classes abstract lifecycle operations such as prompt invocation, caching, streaming output bridging, fakes (`FakeListChatModel`, `GenericFakeChatModel` [libs/core/tests/unit_tests/runnables/test_runnable.py:43-46]()), and management of model profiles and metadata. For details, see [Language Model Base Classes](#2.3).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:41-46]()`

---

## 2.4. Tools and Function Calling

Tools encapsulate external functionality and world interaction in classes such as `BaseTool` and `StructuredTool` [libs/core/tests/unit_tests/runnables/test_runnable.py:95](). The `@tool` decorator enables Python callables to be converted into tools with automatic argument schema validation, injected arguments, and structured outputs to support reliable function calling from language models.

Tools integrate seamlessly with the runnable and messaging abstractions. For details, see [Tools and Function Calling](#2.4).

### Model and Tool Integration Mapping

```mermaid
graph TD
    UserPrompt["UserPrompt"] --> BaseChatModel["BaseChatModel"]
    BaseChatModel --> ToolCall["StructuredTool"]
    ToolCall --> ToolMessage["ToolMessage"]
    ToolMessage --> BaseChatModel
```

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:95]()`

---

## 2.5. Prompts and Example Selectors

Prompt templates are handled by `PromptTemplate` and `ChatPromptTemplate` [libs/core/tests/unit_tests/runnables/test_runnable.py:62-67](). These classes manage formatting via mustache or Python f-string syntax and support features like few-shot prompting and selectors to curate examples dynamically, facilitating complex prompt engineering constructs. For details, see [Prompts and Example Selectors](#2.5).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:62-67]()`

---

## 2.6. Outputs, Output Parsers and Callbacks

Model outputs return structured types such as `Generation` and `ChatResult` [libs/core/tests/unit_tests/runnables/test_runnable.py:57-58](). Output parsers (e.g., JSON, XML, Pydantic, and tool parsers like `StrOutputParser` [libs/core/tests/unit_tests/runnables/test_runnable.py:53-55]()) convert these results into usable formats. Callback handlers enable telemetry, usage tracking, and logging integration [libs/core/tests/unit_tests/runnables/test_runnable.py:31](). For details, see [Outputs, Output Parsers and Callbacks](#2.6).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:31]()`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:53-58]()`

---

## 2.7. Tracing and LangSmith Integration

Tracing infrastructure uses abstractions like `BaseTracer` and `LangChainTracer` to capture schema-validated run metadata, context propagation tokens, and additional gateway execution data, supporting export and analysis in LangSmith [libs/core/tests/unit_tests/runnables/test_runnable.py:140](). For details, see [Tracing and LangSmith Integration](#2.7).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:140]()`

---

## 2.8. Retrieval Primitives: Documents, Vector Stores, Indexing

The retrieval layer standardizes `Document` and `Blob` data types, abstract loaders, embeddings interfaces, vector stores (including `InMemoryVectorStore`), retrievers (`BaseRetriever` [libs/core/tests/unit_tests/runnables/test_runnable.py:68]()), and indexing APIs, building the foundation for search and memory. For details, see [Retrieval Primitives: Documents, Vector Stores, Indexing](#2.8).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:68]()`

---

## 2.9. Core Infrastructure: Serialization, Caches, Utils, Security

This infrastructure layer encompasses load/dump serialization with versioning (`dumps`, `loads` [libs/core/tests/unit_tests/runnables/test_runnable.py:47-48]()), caching stores and global state management, Pydantic utilities, deprecation and beta decorators [libs/core/langchain_core/runnables/base.py:44](), SSRF protection, and environment/system info gathering (`sys_info`). For details, see [Core Infrastructure: Serialization, Caches, Utils, Security](#2.9).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:47-48]()`, `[libs/core/langchain_core/runnables/base.py:44]()`

---

## Bridging Natural Language Space to Code Entities

To contextualize how LangChain concepts map from natural language to code symbols, the following diagrams illustrate key relationships.

### Conceptual Mapping from Natural Language Interaction to Runnable Execution

```mermaid
graph TD
    UserInputNL["UserInput:NL_Message"] --> RunnableSequenceTemplate["RunnableSequence:ChatPromptTemplate"]
    RunnableSequenceTemplate --> RunnableParallelBranch["RunnableParallel:ToolBranch"]
    RunnableParallelBranch --> StructuredToolEntity["StructuredTool:BaseTool"]
    RunnableSequenceTemplate --> BaseChatModelEntity["BaseChatModel:GenericFakeChatModel"]
    BaseChatModelEntity --> RunnableWithFallbacksEntity["RunnableWithFallbacks:RunnableWithFallbacks"]
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:38-95]()`

### Provider Messaging Flow in Code

```mermaid
graph TD
    UserPromptHuman["UserPrompt:HumanMessage"] --> BaseChatModelCall["BaseChatModel:_call_methods"]
    BaseChatModelCall --> ToolCallEntity["StructuredTool:tool"]
    ToolCallEntity --> ToolMessageEntity["ToolMessage:ToolMessage"]
    ToolMessageEntity --> BaseChatModelStream["BaseChatModel:_streaming_call"]
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:49-95]()`

---

For each detailed topic, please consult the child pages:

- [Runnables and LCEL](#2.1)
- [Messages and Content Blocks](#2.2)
- [Language Model Base Classes](#2.3)
- [Tools and Function Calling](#2.4)
- [Prompts and Example Selectors](#2.5)
- [Outputs, Output Parsers and Callbacks](#2.6)
- [Tracing and LangSmith Integration](#2.7)
- [Retrieval Primitives: Documents, Vector Stores, Indexing](#2.8)
- [Core Infrastructure: Serialization, Caches, Utils, Security](#2.9)

---

