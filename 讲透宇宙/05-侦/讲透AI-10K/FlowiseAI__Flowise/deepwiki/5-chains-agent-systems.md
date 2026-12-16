<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 5 Chains & Agent Systems · fetched 2026-11-19 -->

# Chains & Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts](packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts)
- [packages/components/nodes/chains/ConversationChain/ConversationChain.ts](packages/components/nodes/chains/ConversationChain/ConversationChain.ts)
- [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts](packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts)
- [packages/components/nodes/chains/LLMChain/LLMChain.ts](packages/components/nodes/chains/LLMChain/LLMChain.ts)
- [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts](packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts)
- [packages/components/src/multiModalUtils.ts](packages/components/src/multiModalUtils.ts)

</details>



This document covers Flowise's chain patterns and agent systems, which orchestrate interactions between language models, tools, and memory. Chains provide structured, deterministic flows for LLM interactions, while agents enable dynamic, multi-step reasoning with tool selection. Sequential agent flows extend this with complex conditional branching and state management.

For details on individual chain implementations, see [LLM Chains](#5.1). For traditional agent architectures, see [Conversational Agents](#5.2). For graph-based multi-agent orchestration, see [Sequential Agent Flows](#5.3). For memory persistence, see [Memory Management](#5.4).

## Chain Architecture Overview

Flowise implements two primary orchestration patterns: **chains** (deterministic, LangChain-based) and **agents** (dynamic, tool-using). The newer agentflow system combines both paradigms with graph-based execution.

### Chain vs Agent Execution Models

The following diagram bridges the conceptual "Natural Language Space" (User Input/Intent) to the "Code Entity Space" (specific classes and interfaces).

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["User Query / Prompt"]
    end

    subgraph "Code Entity Space: Chains"
        Input --> LLMChain["LLMChain_Chains.run()"]
        LLMChain --> LC_Chain["LLMChain (langchain/classic)"]
        LC_Chain --> PromptTpl["PromptTemplate / ChatPromptTemplate"]
    end
    
    subgraph "Code Entity Space: Agents"
        Input --> AgentExec["AgentExecutor.invoke()"]
        AgentExec --> ConvAgent["ConversationalAgent_Agents"]
        ConvAgent --> Scratchpad["agent_scratchpad (formatted log)"]
        Scratchpad --> Tools["Tool (langchain/core/tools)"]
        Tools --> Decision{"Action or Final?"}
        Decision -->|"Action"| Tools
        Decision -->|"Final Answer"| Output["Response"]
    end
```
Sources: [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-89](), [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-105]()

### Node Category Structure

| Category | Node Type | Execution Model | Primary Class |
|----------|-----------|----------------|---------------|
| **Chains** | `llmChain` | Single LLM call with template | `LLMChain_Chains` [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-25]() |
| | `conversationChain` | Chain with managed memory | `ConversationChain_Chains` [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-36]() |
| | `conversationalRetrievalQAChain` | RAG with history rephrasing | `ConversationalRetrievalQAChain_Chains` [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-43]() |
| **Agents** | `conversationalAgent` | ReAct loop (Deprecated) | `ConversationalAgent_Agents` [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-58]() |

Sources: [packages/components/nodes/chains/LLMChain/LLMChain.ts:22-25](), [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:33-36](), [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:36-43](), [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:36-58]()

## LLM Chains

### LLMChain Implementation

The `LLMChain` class provides the simplest chain pattern: a prompt template combined with an LLM. It supports output parsing, input moderation, and streaming. It is primarily used for deterministic tasks where the prompt structure is known in advance.

- **Variable Resolution:** Maps user `input` to `inputVariables` defined in the prompt [packages/components/nodes/chains/LLMChain/LLMChain.ts:119-123]().
- **Multi-Modal Support:** Uses `addImagesToMessages` to inject base64 images into the prompt if the model supports vision [packages/components/src/multiModalUtils.ts:4-41](), [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]().
- **Output Parsing:** Integrates with `BaseLLMOutputParser` and supports `OutputFixingParser` for automatic error correction [packages/components/nodes/chains/LLMChain/LLMChain.ts:96-103]().

For details, see [LLM Chains](#5.1).

Sources: [packages/components/nodes/chains/LLMChain/LLMChain.ts:91-141](), [packages/components/src/multiModalUtils.ts:4-41](), [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]()

## Conversational Agents

### Agent Execution Lifecycle

Agents use an `AgentExecutor` to manage a loop where the LLM decides which tool to call. Flowise extends the standard LangChain executor with specialized handlers for streaming and artifact tracking.

```mermaid
graph LR
    subgraph "Execution Flow"
        User["User Input"] --> Prep["prepareAgent()"]
        Prep --> Invoke["AgentExecutor.invoke()"]
        Invoke --> Model["BaseChatModel (e.g. ChatOpenAI)"]
        Model --> Decision{"Tool Call?"}
        Decision -->|"Yes"| Tool["Tool.call()"]
        Tool --> Scratchpad["Update Scratchpad"]
        Scratchpad --> Model
        Decision -->|"No"| Final["Final Answer"]
    end

    subgraph "Components"
        Model --- ChatOpenAI["FlowiseChatOpenAI"]
        Tool --- Calculator["Calculator Tool"]
    end
```
Sources: [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:107-140](), [packages/components/nodes/chatmodels/ChatOpenAI/FlowiseChatOpenAI.ts:4-25]()

- **Tool Selection:** Agents accept a list of tools which are converted into model-specific tool calling schemas.
- **Scratchpad:** A temporary memory of the current reasoning chain used to store intermediate agent steps.
- **Detailed Streaming:** Streams intermediate tool steps and thoughts back to the user interface via server-sent events.

For details, see [Conversational Agents](#5.2).

Sources: [packages/components/nodes/agents/ConversationalAgent/ConversationalAgent.ts:107-140]()

## Sequential Agent Flows

Sequential agents represent a transition from simple chains to stateful graphs. Unlike traditional agents that loop internally, sequential agents are nodes in a larger graph that can branch and loop based on logic.

- **Conversational Retrieval:** Combines document retrieval with history rephrasing before generating answers or selecting tools [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:82-102]().
- **Rephrase Logic:** Uses specialized prompt templates to transform user queries into standalone context-aware questions.

For details, see [Sequential Agent Flows](#5.3).

Sources: [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:82-102]()

## Memory Management

Memory allows chains and agents to persist state across multiple turns. Flowise supports several memory strategies that integrate directly into execution contexts.

### History Handling
- **`ConversationChain`:** Explicitly adds user and API messages to memory after each chain invocation [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:151-163]().
- **`ConversationalRetrievalQAChain`:** Uses `chat_history` as a variable in rephrase prompts to maintain conversation context during retrieval [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:29-32]().

For details, see [Memory Management](#5.4).

Sources: [packages/components/nodes/chains/ConversationChain/ConversationChain.ts:151-163](), [packages/components/nodes/chains/ConversationalRetrievalQAChain/ConversationalRetrievalQAChain.ts:29-32]()

---

