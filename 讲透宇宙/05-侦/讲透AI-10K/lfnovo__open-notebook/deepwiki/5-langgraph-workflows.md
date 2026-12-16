<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 5 LangGraph Workflows · fetched 2026-11-19 -->

# LangGraph Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/routers/chat.py](api/routers/chat.py)
- [api/routers/search.py](api/routers/search.py)
- [api/routers/source_chat.py](api/routers/source_chat.py)
- [open_notebook/graphs/ask.py](open_notebook/graphs/ask.py)
- [open_notebook/graphs/chat.py](open_notebook/graphs/chat.py)
- [open_notebook/graphs/prompt.py](open_notebook/graphs/prompt.py)
- [open_notebook/graphs/source_chat.py](open_notebook/graphs/source_chat.py)
- [open_notebook/graphs/transformation.py](open_notebook/graphs/transformation.py)
- [open_notebook/utils/graph_utils.py](open_notebook/utils/graph_utils.py)
- [open_notebook/utils/text_utils.py](open_notebook/utils/text_utils.py)
- [prompts/ask/entry.jinja](prompts/ask/entry.jinja)
- [prompts/ask/final_answer.jinja](prompts/ask/final_answer.jinja)
- [prompts/ask/query_process.jinja](prompts/ask/query_process.jinja)
- [prompts/chat/system.jinja](prompts/chat/system.jinja)
- [prompts/pattern/generic.jinja](prompts/pattern/generic.jinja)
- [prompts/source_chat/system.jinja](prompts/source_chat/system.jinja)
- [prompts/transformation/execute.jinja](prompts/transformation/execute.jinja)
- [tests/test_empty_model_reply.py](tests/test_empty_model_reply.py)

</details>



This document provides a high-level overview of the LangGraph-based state machine workflows that orchestrate complex AI operations in Open Notebook, such as multi-turn conversations, RAG-enhanced retrieval, multi-stage question answering, and content transformations. 

LangGraph coordinates AI model calls, manages conversation history, and handles persistence via state graphs. For deep technical details, refer to the child pages:
- **Workflow Architecture & StateGraph**: For core patterns, nodes, edges, prompt templates, tools, and `SqliteSaver` state management. For details, see [Workflow Architecture & StateGraph](#5.1).
- **Chat Workflows**: For `open_notebook/graphs/chat.py` and `open_notebook/graphs/source_chat.py`, including `ThreadState`, `ContextBuilder`, and message handling. For details, see [Chat Workflows](#5.2).
- **Question Answering Workflow**: For `open_notebook/graphs/ask.py` featuring multi-step strategy generation, parallel vector searches, and answer synthesis. For details, see [Question Answering Workflow](#5.3).
- **Transformation Workflow**: For `open_notebook/graphs/transformation.py` applying AI transformations to sources and generating insights using Jinja prompt templates. For details, see [Transformation Workflow](#5.4).
- **Source Processing Workflow**: For `open_notebook/graphs/source.py` covering content extraction via `content-core`, chunking, transformations, and embeddings. For details, see [Source Processing Workflow](#5.5).

---

## 1. LangGraph Architecture Overview

Open Notebook uses `StateGraph` from LangGraph to construct directed graphs where nodes represent execution steps (such as calling an LLM or running a search) and edges define control flow [open_notebook/graphs/chat.py:9-11](). 

### Core Concepts

- **StateGraph & TypedDict**: Workflows define strict data contracts using `TypedDict` classes (e.g., `ThreadState` in `open_notebook/graphs/chat.py:22-28]`).
- **Model Provisioning**: Models are dynamically provisioned via `provision_langchain_model()` in `open_notebook/ai/provision.py`, allowing workflows to remain agnostic to underlying AI providers [open_notebook/graphs/chat.py:13]().
- **Checkpointing**: Conversations and persistent threads leverage `SqliteSaver` backed by SQLite to maintain state across invocations [open_notebook/graphs/chat.py:8-9]().

### Workflow Catalog

| Workflow | Module | Purpose | Checkpointing |
|----------|--------|---------|---------------|
| `graph` | `open_notebook/graphs/chat.py` | General notebook chat with RAG context | ✓ |
| `graph` | `open_notebook/graphs/source_chat.py` | Source-specific chat with insights | ✓ |
| `graph` | `open_notebook/graphs/ask.py` | Multi-stage Q&A with parallel searches | ✗ |
| `graph` | `transformation.py` | Content transformation and insight generation | ✗ |
| `graph` | `source.py` | Source content extraction and processing | ✗ |

Sources: [open_notebook/graphs/chat.py:9-105](), [open_notebook/graphs/source_chat.py:26-34](), [open_notebook/graphs/ask.py:55-62](), [open_notebook/graphs/transformation.py:20-111]()

---

## 2. State Management & Checkpointing

Workflows use reducers (such as `add_messages`) to accumulate state changes across graph transitions. Persistent workflows (`chat.py` and `source_chat.py`) utilize `SqliteSaver` to store execution checkpoints [open_notebook/graphs/chat.py:8-10]().

Diagram: Checkpointing & State Persistence Flow

```mermaid
graph TB
    subgraph "Execution Space"
        API["api/routers/chat.py"]
        Graph["open_notebook/graphs/chat.py:StateGraph"]
        Node["call_model_with_messages"]
    end
    
    subgraph "Persistence Space"
        Saver["langgraph.checkpoint.sqlite.SqliteSaver"]
        DB["sqlite3.Connection (LANGGRAPH_CHECKPOINT_FILE)"]
    end
    
    API -->|"invoke(input, config)"| Graph
    Graph -->|"get_state / update_state"| Saver
    Saver -->|"SQLite queries"| DB
    Graph --> Node
    Node -->|"Return state delta"| Graph
```

Sources: [open_notebook/graphs/chat.py:8-10](), [open_notebook/graphs/chat.py:95-105](), [open_notebook/config.py:14]()

---

## 3. Workflow Summaries

### Chat & Source Chat Workflows
General chat (`open_notebook/graphs/chat.py`) processes notebook messages against optional user context [open_notebook/graphs/chat.py:22-28](). Source chat (`open_notebook/graphs/source_chat.py`) injects specific source text and insight context built via `build_source_context()` [open_notebook/graphs/source_chat.py:18-21](). Both workflows automatically discard unanswered messages if a generation fails, ensuring clean thread histories [open_notebook/utils/graph_utils.py:24-42]().
For details, see [Chat Workflows](#5.2).

Sources: [open_notebook/graphs/chat.py:30-93](), [open_notebook/graphs/source_chat.py:48-67](), [open_notebook/utils/graph_utils.py:24-42]()

### Question Answering (Ask) Workflow
The `open_notebook/graphs/ask.py` workflow operates in three distinct phases:
1. **Strategy Generation**: The `call_model_with_messages` node analyzes the user question and returns a `Strategy` containing search terms [open_notebook/graphs/ask.py:65-104]().
2. **Parallel Retrieval**: The `trigger_queries` node fans out queries using LangGraph `Send` to execute `vector_search` operations concurrently [open_notebook/graphs/ask.py:112-140]().
3. **Synthesis**: The `write_final_answer` node combines partial responses into a final synthesized answer [open_notebook/graphs/ask.py:169-180]().
For details, see [Question Answering Workflow](#5.3).

Sources: [open_notebook/graphs/ask.py:65-180]()

### Transformation & Source Processing Workflows
Transformations (`open_notebook/graphs/transformation.py`) apply AI prompts to source content and save the output as `SourceInsight` records [open_notebook/graphs/transformation.py:27-96](). Source processing (`open_notebook/graphs/source.py`) coordinates document parsing, chunking, and embedding generation.
For details, see [Transformation Workflow](#5.4) and [Source Processing Workflow](#5.5).

Sources: [open_notebook/graphs/transformation.py:27-111]()

---

## 4. Async-Sync Bridge & Error Handling

Because LangGraph nodes often execute synchronously while Open Notebook's underlying AI provisioning and database clients are asynchronous, workflows employ bridge helpers [open_notebook/graphs/chat.py:38-51]() and utility functions [open_notebook/utils/text_utils.py:106-125]() to clean model outputs and handle extended thinking tags (``).

Diagram: Natural Language Space to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Chat["Notebook Chat Operation"]
        NL_Ask["Multi-Stage Ask / Search"]
        NL_Trans["Document Transformation"]
    end
    
    subgraph "Code Entity Space"
        GChat["open_notebook/graphs/chat.py:call_model_with_messages"]
        GAsk["open_notebook/graphs/ask.py:call_model_with_messages"]
        GTrans["open_notebook/graphs/transformation.py:run_transformation"]
        Provision["open_notebook/ai/provision.py:provision_langchain_model"]
        CleanUtils["open_notebook/utils/text_utils.py:clean_thinking_content"]
    end
    
    NL_Chat --> GChat
    NL_Ask --> GAsk
    NL_Trans --> GTrans
    
    GChat --> Provision
    GChat --> CleanUtils
    GAsk --> Provision
    GTrans --> Provision
    GTrans --> CleanUtils
```

Sources: [open_notebook/graphs/chat.py:30-93](), [open_notebook/graphs/ask.py:65-104](), [open_notebook/graphs/transformation.py:27-105](), [open_notebook/ai/provision.py](), [open_notebook/utils/text_utils.py:106-125]()

---

