<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 4 langchain-classic (Legacy Package) · fetched 2026-11-13 -->

# langchain-classic (Legacy Package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py](libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py)
- [libs/langchain/langchain_classic/base_memory.py](libs/langchain/langchain_classic/base_memory.py)
- [libs/langchain/langchain_classic/chains/base.py](libs/langchain/langchain_classic/chains/base.py)
- [libs/langchain/langchain_classic/chains/conversation/base.py](libs/langchain/langchain_classic/chains/conversation/base.py)
- [libs/langchain/langchain_classic/embeddings/__init__.py](libs/langchain/langchain_classic/embeddings/__init__.py)
- [libs/langchain/langchain_classic/memory/buffer.py](libs/langchain/langchain_classic/memory/buffer.py)
- [libs/langchain/langchain_classic/memory/chat_memory.py](libs/langchain/langchain_classic/memory/chat_memory.py)
- [libs/langchain/langchain_classic/memory/combined.py](libs/langchain/langchain_classic/memory/combined.py)
- [libs/langchain/langchain_classic/memory/readonly.py](libs/langchain/langchain_classic/memory/readonly.py)
- [libs/langchain/langchain_classic/memory/simple.py](libs/langchain/langchain_classic/memory/simple.py)
- [libs/langchain/langchain_classic/memory/vectorstore.py](libs/langchain/langchain_classic/memory/vectorstore.py)
- [libs/langchain/langchain_classic/schema/__init__.py](libs/langchain/langchain_classic/schema/__init__.py)
- [libs/langchain/tests/integration_tests/embeddings/__init__.py](libs/langchain/tests/integration_tests/embeddings/__init__.py)
- [libs/langchain/tests/integration_tests/embeddings/test_base.py](libs/langchain/tests/integration_tests/embeddings/test_base.py)
- [libs/langchain/tests/unit_tests/agents/test_types.py](libs/langchain/tests/unit_tests/agents/test_types.py)
- [libs/langchain/tests/unit_tests/chains/test_base.py](libs/langchain/tests/unit_tests/chains/test_base.py)
- [libs/langchain/tests/unit_tests/chains/test_conversation.py](libs/langchain/tests/unit_tests/chains/test_conversation.py)
- [libs/langchain/tests/unit_tests/chains/test_llm_math.py](libs/langchain/tests/unit_tests/chains/test_llm_math.py)
- [libs/langchain/tests/unit_tests/embeddings/test_base.py](libs/langchain/tests/unit_tests/embeddings/test_base.py)
- [libs/langchain/tests/unit_tests/embeddings/test_imports.py](libs/langchain/tests/unit_tests/embeddings/test_imports.py)
- [libs/langchain/tests/unit_tests/test_imports.py](libs/langchain/tests/unit_tests/test_imports.py)

</details>



The `langchain-classic` package houses the legacy orchestration primitives, pre-LCEL (LangChain Expression Language) execution chains, memory abstractions, legacy agents, evaluation utilities, and backward-compatibility import shims from earlier versions of LangChain. This package supports older workflows and facilitates gradual migration toward the newer LangGraph and LCEL-based architectures used in `langchain v1` and beyond.

While new development should use the modern `langchain.agents.create_agent` infrastructure and `langchain-core` runnables, the `langchain-classic` package remains important for maintaining and evolving existing deployments that depend on classic chains, memory models, and agent tooling.

For details, see the child pages:
- [Chains and Memory](#4.1)
- [Legacy Agents, Output Parsers and Evaluation](#4.2)
- [Serialization Compatibility and Import Surface](#4.3)

---

## Architecture and Component Mapping

This diagram maps natural language concepts and classic conceptual workflows to their primary code entities in the `langchain-classic` package, emphasizing the core legacy classes for chain orchestration, memory management, and agents.

```mermaid
graph TD
    NL_StatefulConversation["StatefulConversationWorkflow"] -->|ImplementedBy| ConversationChain["ConversationChain(langchain_classic/chains/conversation/base.py)"]
    NL_ExecutionPipeline["ExecutionPipelineBase"] -->|ImplementedBy| Chain["Chain(langchain_classic/chains/base.py)"]
    NL_ShortTermMemory["ShortTermChatHistory"] -->|Uses| BaseChatMemory["BaseChatMemory(langchain_classic/memory/chat_memory.py)"]
    NL_VectorRetrievalMemory["VectorStoreRetrieverMemory"] -->|Uses| VectorStoreRetrieverMemory["VectorStoreRetrieverMemory(langchain_classic/memory/vectorstore.py)"]
    NL_BufferMemory["BufferMemory"] -->|Uses| ConversationBufferMemory["ConversationBufferMemory(langchain_classic/memory/buffer.py)"]
```
*Figure 1: Natural language workflows mapped to legacy core code entities.*

Sources:
[libs/langchain/langchain_classic/chains/base.py:52-73]()
[libs/langchain/langchain_classic/chains/conversation/base.py:23-114]()
[libs/langchain/langchain_classic/base_memory.py:30-60]()
[libs/langchain/langchain_classic/memory/chat_memory.py:28-37]()
[libs/langchain/langchain_classic/memory/buffer.py:24-32]()
[libs/langchain/langchain_classic/memory/vectorstore.py:26-31]()

---

## 4.1 Chains and Memory

The fundamental orchestration abstraction in `langchain-classic` is the `Chain` base class. This abstract class defines the primary interface for chaining individual components—such as LLMs, document retrievers, or other chains—together in sequence [libs/langchain/langchain_classic/chains/base.py:52-73](). Chains manage input and output keys, invoke callback handlers, validate inputs, and support synchronous and asynchronous execution [libs/langchain/langchain_classic/chains/base.py:131-185]().

A prominent specialized chain is the `ConversationChain`, which couples an LLM, a prompt template, and a memory module to produce stateful conversational workflows [libs/langchain/langchain_classic/chains/conversation/base.py:23-114](). It leverages classic memory stores like `ConversationBufferMemory` to maintain context throughout chat sessions.

Memory abstractions derive from `BaseMemory`, an abstract interface representing stateful persistence across chain runs [libs/langchain/langchain_classic/base_memory.py:30-60](). Memories load variables to enrich chain inputs and capture outputs to retain history or context. Implementations range from simple in-memory buffers (`ConversationBufferMemory`, `ConversationStringBufferMemory`) [libs/langchain/langchain_classic/memory/buffer.py:24-125](), base chat memory (`BaseChatMemory`) [libs/langchain/langchain_classic/memory/chat_memory.py:28-37](), to vector-store-backed retrievers (`VectorStoreRetrieverMemory`) that embed conversation fragments and retrieve relevant prior turns [libs/langchain/langchain_classic/memory/vectorstore.py:26-31]().

For details, see [Chains and Memory](#4.1).

Sources:
[libs/langchain/langchain_classic/chains/base.py:52-185]()
[libs/langchain/langchain_classic/chains/conversation/base.py:23-114]()
[libs/langchain/langchain_classic/base_memory.py:30-60]()
[libs/langchain/langchain_classic/memory/buffer.py:24-125]()
[libs/langchain/langchain_classic/memory/chat_memory.py:28-37]()
[libs/langchain/langchain_classic/memory/vectorstore.py:26-31]()

---

## 4.2 Legacy Agents, Output Parsers and Evaluation

The `langchain-classic` package also includes legacy agent execution tools, specialized conversation retrieval agent factories (such as `create_conversational_retrieval_agent`) [libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py:27-36](), output parser wrappers, and evaluation utilities. These components coordinate tool-driven executions and responses in classical agent workflows.

```mermaid
graph TD
    Agent_Factory["create_conversational_retrieval_agent(langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py)"] -->|Initializes| Agent_Executor["AgentExecutor"]
    Agent_Executor -->|Manages| Legacy_Agents["LegacyAgentExecution"]
```
*Figure 2: Legacy agent creation and execution components.*

For details, see [Legacy Agents, Output Parsers and Evaluation](#4.2).

Sources:
[libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py:27-36]()

---

## 4.3 Serialization Compatibility and Import Surface

To maintain backwards compatibility, `langchain-classic` exposes import compatibility layers, load/dump snapshots for serialization, and strict test verification scripts to ensure proper deprecation handling and re-export shims. The `DEPRECATED_LOOKUP` dictionary in `langchain_classic/embeddings/__init__.py` [libs/langchain/langchain_classic/embeddings/__init__.py:82-137]() and the `test_no_more_changes_to_proxy_community` test function in `libs/langchain/tests/unit_tests/test_imports.py` [libs/langchain/tests/unit_tests/test_imports.py:78-108]() are examples of mechanisms used to manage these deprecated imports, ensuring that new imports from `langchain_community` into `langchain` are caught and prevented.

For details, see [Serialization Compatibility and Import Surface](#4.3).

Sources:
[libs/langchain/langchain_classic/embeddings/__init__.py:82-137]()
[libs/langchain/tests/unit_tests/test_imports.py:78-108]()

---

This overview bridges the classic orchestration, memory, agent, and evaluation sub-domains to their current legacy code entities. For in-depth explanations, usage examples, and API details, please consult the dedicated child pages listed above.

---

