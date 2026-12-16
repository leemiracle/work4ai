<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 6 Flow Patterns and Examples · fetched 2026-11-13 -->

# Flow Patterns and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/base/langflow/initial_setup/starter_projects/Basic Prompting.json](src/backend/base/langflow/initial_setup/starter_projects/Basic Prompting.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json](src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Custom Component Generator.json](src/backend/base/langflow/initial_setup/starter_projects/Custom Component Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json](src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Financial Report Parser.json](src/backend/base/langflow/initial_setup/starter_projects/Financial Report Parser.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json](src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Image Sentiment Analysis.json](src/backend/base/langflow/initial_setup/starter_projects/Image Sentiment Analysis.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json](src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Meeting Summary.json](src/backend/base/langflow/initial_setup/starter_projects/Meeting Summary.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json](src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Portfolio Website Code Generator.json](src/backend/base/langflow/initial_setup/starter_projects/Portfolio Website Code Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/SEO Keyword Generator.json](src/backend/base/langflow/initial_setup/starter_projects/SEO Keyword Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json](src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Twitter Thread Generator.json](src/backend/base/langflow/initial_setup/starter_projects/Twitter Thread Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json](src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json)
- [src/backend/tests/unit/components/files_and_knowledge/test_file_component.py](src/backend/tests/unit/components/files_and_knowledge/test_file_component.py)
- [src/lfx/src/lfx/_assets/component_index.json](src/lfx/src/lfx/_assets/component_index.json)
- [src/lfx/src/lfx/components/files_and_knowledge/file.py](src/lfx/src/lfx/components/files_and_knowledge/file.py)

</details>



## Purpose and Scope

This page surveys common flow patterns represented by Langflow starter projects. It connects user-facing patterns—chat, tool use, retrieval, prompting, and sequential processing—to component names and connections in the starter-flow JSON. As a parent wiki page, this overview outlines high-level architectures; for detailed implementations and configuration guides, refer to the child pages:
- For agent backbones and tool attachments, see [Agent and Tool Flow Patterns](#6.1).
- For vector store and hybrid search RAG architectures, see [RAG Patterns](#6.2).
- For basic prompting, prompt chaining, and memory integration, see [Basic Prompting Patterns](#6.3).
- For multi-agent orchestrations, sequential tasks, and looping flows, see [Multi-Agent Workflows](#6.4).

Starter projects are serialized as JSON graph data containing `nodes` and `edges`, mapping specific component class identifiers and input/output handles [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:1-30]().

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:1-30]()

---

## Flow JSON Structure

Starter-flow JSON records component instances in `nodes` and their connections in `edges`. Edge metadata explicitly names the source output and target input, including their data types. For instance, `ChatInput.message` can feed a prompt's `question` field, while a parser's `parsed_text` output feeds a prompt's `context` field [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json:3-31](), [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json:33-60]().

**Diagram: Starter JSON entities mapped to a RAG flow**

```mermaid
graph LR
    ChatInput["ChatInput"]
    Knowledge["Knowledge"]
    Parser["parser"]
    Prompt["Prompt"]
    Agent["Agent"]
    ChatOutput["ChatOutput"]
    ChatInput -->|"message to search_query"| Knowledge
    Knowledge -->|"retrieve_data to input_data"| Parser
    Parser -->|"parsed_text to context"| Prompt
    ChatInput -->|"message to question"| Prompt
    Prompt -->|"prompt to input_value"| Agent
    Agent -->|"response to input_value"| ChatOutput
```

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json:3-31](), [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json:33-60](), [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json:121-177]()

---

## Common Component Types

This table maps flow responsibilities to component names, handles, and examples in the provided starter-project files.

| Component or entity | Example responsibility or connection | Starter-project evidence |
|---|---|---|
| `ChatInput` | Provides a `message` output for a user's chat input. | [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:93-149]() |
| `Agent` | Accepts chat input and can receive tools through its `tools` field; its `response` can feed `ChatOutput`. | [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:1-90]() |
| `ChatOutput` | Receives the agent's response for chat output. | [src/backend/base/langflow/initial_setup/starter_projects/Portfolio Website Code Generator.json:35-63]() |
| `Prompt` | Combines question and retrieved context before passing a prompt to an agent. | [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:63-148]() |
| `Knowledge` | Accepts a `search_query` and exposes retrieved results through `retrieve_data`. | [src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json:3-61]() |
| `Parser` | Converts retrieved table-like data into `parsed_text` for downstream use. | [src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json:32-93]() |
| `SplitText` | Produces a `Table` from `data_inputs` for ingestion into `AstraDB`. | [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json:1-65]() |
| `AMapComponent` | Described in the component index as augmenting input dataframes with schema-defined columns. | [src/lfx/src/lfx/_assets/component_index.json:6-15]() |

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:1-149](), [src/backend/base/langflow/initial_setup/starter_projects/Portfolio Website Code Generator.json:35-63](), [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:63-148](), [src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json:3-93](), [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json:1-65](), [src/lfx/src/lfx/_assets/component_index.json:6-15]()

---

## Pattern 1: Basic Chat and Prompting

A basic chat flow connects a chat input component (`ChatInput`) to an agent (`Agent`) and routes the agent's response to a chat output component (`ChatOutput`). Prompt components can add a separate prompt-construction step; the `Document Q&A` starter project shows a `Prompt` receiving both a chat question and parsed context before sending its output to an `Agent`. For details, see [Basic Prompting Patterns](#6.3) [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:1-90](), [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:63-148]().

**Diagram: Chat input through prompt and agent**

```mermaid
graph LR
    ChatInput["ChatInput"]
    Prompt["Prompt"]
    Agent["Agent"]
    ChatOutput["ChatOutput"]
    ChatInput -->|"message"| Prompt
    Prompt -->|"prompt"| Agent
    Agent -->|"response"| ChatOutput
```

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:1-90](), [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:63-148]()

---

## Pattern 2: Agent-Based Flows

An agent flow can attach a component that exposes a `Tool` output to the agent's `tools` input. The `Blog Writer` starter project connects `URLComponent.component_as_tool` to `Agent.tools`; the `Memory Chatbot` project similarly attaches `MemoryBase.component_as_tool`. For details, see [Agent and Tool Flow Patterns](#6.1) [src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json:1-30](), [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:32-59]().

**Diagram: Tool attachment using starter-project entities**

```mermaid
graph LR
    ChatInput["ChatInput"]
    URLComponent["URLComponent"]
    Agent["Agent"]
    ChatOutput["ChatOutput"]
    ChatInput -->|"message"| Agent
    URLComponent -->|"component_as_tool to tools"| Agent
    Agent -->|"response"| ChatOutput
```

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json:1-62]()

---

## Pattern 3: Retrieval Augmented Generation (RAG)

RAG starter projects connect a user query to retrieval, transform retrieved data into prompt context, and pass the resulting prompt to an agent. `Document Q&A` and `Vector Store RAG` both exhibit this general shape. The `Hybrid Search RAG` project additionally shows an ingestion path from `File` through `SplitText` to `AstraDB`, alongside a query path. For details, see [RAG Patterns](#6.2) [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json:1-148](), [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json:1-120]().

**Diagram: Retrieval and ingestion entities in the starter projects**

```mermaid
graph LR
    File["File"]
    SplitText["SplitText"]
    AstraDBIngest["AstraDB"]
    ChatInput["ChatInput"]
    Agent["Agent"]
    AstraDBSearch["AstraDB"]
    Parser["ParserComponent"]
    ChatOutput["ChatOutput"]
    File -->|"data_inputs"| SplitText
    SplitText -->|"dataframe to ingest_data"| AstraDBIngest
    ChatInput -->|"message to search_query"| AstraDBSearch
    ChatInput -->|"message to input_value"| Agent
    Agent -->|"response to lexical_terms"| AstraDBSearch
    AstraDBSearch -->|"dataframe"| Parser
    Parser -->|"parsed_text"| ChatOutput
```

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json:1-120]()

---

## Pattern 4: Multi-Agent Workflows

A multi-step workflow can use several agents and prompts to transform intermediate results. The `Text Sentiment Analysis` starter project includes multiple `Agent` nodes connected through a `Prompt`, illustrating a sequential processing shape. The details of broader orchestration patterns—including the travel-planning and market-research examples—belong in [Multi-Agent Workflows](#6.4) [src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json:1-59]().

**Diagram: Sequential agent and prompt entities**

```mermaid
graph LR
    File["File"]
    AgentA["Agent-tsa-a"]
    Prompt["Prompt-zNjqy"]
    AgentB["Agent-tsa-b"]
    AgentC["Agent-tsa-c"]
    ChatOutput["ChatOutput"]
    File -->|"message"| AgentA
    AgentA -->|"response to summary"| Prompt
    Prompt -->|"prompt"| AgentB
    File -->|"message"| AgentC
    AgentC -->|"response"| ChatOutput
```

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json:1-59](), [src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json:60-118]()

---

## Pattern 5: Semantic Data Mapping (Agentics)

The component index describes `AMapComponent` as augmenting an input dataframe with columns defined by an input schema, processing rows independently and in parallel using LLMs. This is a data-transformation pattern rather than a direct chat-response pattern [src/lfx/src/lfx/_assets/component_index.json:6-15]().

Sources: [src/lfx/src/lfx/_assets/component_index.json:6-15]()

---

## Pattern Summary Table

| Pattern | Starter project | High-level shape |
|---|---|---|
| Tool-augmented agent | `Blog Writer.json` | `URLComponent.component_as_tool` connects to `Agent.tools`; the agent response connects to `ChatOutput`. |
| Vector-store RAG | `Vector Store RAG.json` | Chat query and retrieved data feed a prompt, then an agent and chat output. |
| Hybrid search and ingestion | `Hybrid Search RAG.json` | `File` → `SplitText` → `AstraDB` ingestion, with a separate chat query path. |
| Conversation memory tool | `Memory Chatbot.json` | `MemoryBase.component_as_tool` connects to an agent, between chat input and output. |
| Sequential processing | `Text Sentiment Analysis.json` | Multiple agents and a prompt appear in a connected processing pattern. |
| Dataframe augmentation | Component index entry for `AMapComponent` | Schema-guided dataframe augmentation using LLM processing. |

Sources: [src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json:1-62](), [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json:1-177](), [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json:1-120](), [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json:1-90](), [src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json:1-59](), [src/lfx/src/lfx/_assets/component_index.json:6-15]()

---

