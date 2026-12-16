<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 3 Design Patterns · fetched 2026-11-19 -->

# Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_config.yml](docs/_config.yml)
- [docs/core_abstraction/index.md](docs/core_abstraction/index.md)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/index.md](docs/design_pattern/index.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)
- [docs/utility_function/index.md](docs/utility_function/index.md)

</details>



Design patterns in PocketFlow are implementation strategies for LLM applications built on the core `Node`, `Flow`, and shared store abstractions defined in [pocketflow/__init__.py](). This page documents the fundamental patterns with concrete class implementations and data flow specifications.

For core abstractions, see [Core Abstractions](#2). For working examples, see [Cookbook Examples](#6).

## Pattern Catalog

PocketFlow implements LLM application patterns through composition of `Node` subclasses and `Flow` orchestration. Each pattern addresses specific computational requirements.

| Pattern | Primary Classes | Routing Mechanism | State Management |
|---------|----------------|-------------------|------------------|
| Agent | `Node` with action returns | Conditional `- "action" >>` | Context accumulation in `shared` |
| Workflow | `Node` chain | Sequential `>>` | Pipeline state in `shared` |
| RAG | `BatchNode`, `Node` | Sequential `>>` | Document index in `shared` |
| Map-Reduce | `BatchNode`, `Node` | Sequential `>>` | List aggregation in `shared` |
| Multi-Agent | `AsyncNode` | Self-loops `>>` | `asyncio.Queue` messaging |
| Structured Output | `Node` with validation | N/A | Schema enforcement in `exec()` |

Sources: [docs/design_pattern/agent.md:1-150](), [docs/design_pattern/workflow.md:1-51](), [docs/design_pattern/rag.md:1-161](), [docs/design_pattern/mapreduce.md:1-73](), [docs/design_pattern/multi_agent.md:1-186](), [docs/design_pattern/structure.md:1-114]()

## Core Abstraction to Pattern Mapping

**Diagram: Pattern Implementation Using Core Classes**

```mermaid
graph TB
    subgraph Core["pocketflow/__init__.py"]
        Node["Node<br/>+ retry logic"]
        BatchNode["BatchNode<br/>+ list iteration"]
        AsyncNode["AsyncNode<br/>+ async methods"]
        Flow["Flow<br/>orchestration"]
    end
    
    subgraph Patterns["Pattern Implementations"]
        AgentP["Agent Pattern<br/>DecideAction.post() returns action<br/>Conditional routing via - operator"]
        WorkflowP["Workflow Pattern<br/>Node chain via >> operator<br/>Linear state pipeline"]
        RAGP["RAG Pattern<br/>BatchNode for chunking/embedding<br/>Node for retrieval/generation"]
        MapReduceP["Map-Reduce Pattern<br/>BatchNode.exec() per item<br/>Node.exec() aggregation"]
        MultiAgentP["Multi-Agent Pattern<br/>AsyncNode.prep_async() on Queue<br/>Self-loop with >> operator"]
        StructureP["Structured Output<br/>Node.exec() with assert<br/>YAML parsing + validation"]
    end
    
    Node -.used by.-> AgentP
    Node -.used by.-> WorkflowP
    Node -.used by.-> RAGP
    BatchNode -.used by.-> RAGP
    BatchNode -.used by.-> MapReduceP
    AsyncNode -.used by.-> MultiAgentP
    Node -.used by.-> StructureP
    Flow -.orchestrates.-> AgentP
    Flow -.orchestrates.-> RAGP
    Flow -.orchestrates.-> WorkflowP
```

Sources: [docs/design_pattern/agent.md:16-19](), [docs/design_pattern/workflow.md:10-14](), [docs/design_pattern/rag.md:20-26](), [docs/design_pattern/mapreduce.md:20-21](), [docs/design_pattern/multi_agent.md:10-12](), [docs/design_pattern/structure.md:52-55]()

## Agent Pattern

The Agent Pattern uses LLM-generated action strings in `Node.post()` to implement conditional routing. The agent decides its next step based on a provided action space and current context.

For details, see [Agent Pattern](#3.1).

**Diagram: Agent Pattern Node Graph**

```mermaid
graph TB
    Start["Flow.run(shared)"]
    DecideAction["DecideAction(Node)<br/>prep: read shared['query'], shared['context']<br/>exec: call_llm(prompt) → YAML<br/>post: return exec_res['action']"]
    SearchWeb["SearchWeb(Node)<br/>prep: read shared['search_term']<br/>exec: search_web(term)<br/>post: append to shared['context']<br/>return 'decide'"]
    DirectAnswer["DirectAnswer(Node)<br/>prep: read shared['query'], shared['context']<br/>exec: call_llm(f'Context: {context}...')<br/>post: write shared['answer']"]
    
    Start --> DecideAction
    DecideAction -->|"decide - 'search' >> search"| SearchWeb
    DecideAction -->|"decide - 'answer' >> answer"| DirectAnswer
    SearchWeb -->|"search - 'decide' >> decide"| DecideAction
```

Sources: [docs/design_pattern/agent.md:16-150]()

## Workflow Pattern

Real-world tasks are often decomposed into a fixed chain of multiple nodes. This pattern is ideal for sequential task decomposition where the pipeline structure is known in advance.

For details, see [Workflow Pattern](#3.2).

**Diagram: Workflow Sequential Chain**

```mermaid
graph LR
    Start["Flow.run(shared={'topic': 'AI Safety'})"]
    GenerateOutline["GenerateOutline(Node)<br/>prep: return shared['topic']<br/>exec: call_llm(f'Outline for {topic}')<br/>post: shared['outline'] = exec_res"]
    WriteSection["WriteSection(Node)<br/>prep: return shared['outline']<br/>exec: call_llm(f'Write content: {outline}')<br/>post: shared['draft'] = exec_res"]
    ReviewAndRefine["ReviewAndRefine(Node)<br/>prep: return shared['draft']<br/>exec: call_llm(f'Review: {draft}')<br/>post: shared['final_article'] = exec_res"]
    
    Start --> GenerateOutline
    GenerateOutline -->|"outline >> write"| WriteSection
    WriteSection -->|"write >> review"| ReviewAndRefine
```

Sources: [docs/design_pattern/workflow.md:10-51]()

## RAG Pattern

Retrieval Augmented Generation (RAG) uses a two-stage pipeline: an offline stage for document indexing (chunking, embedding, and storing) and an online stage for query retrieval and generation.

For details, see [RAG Pattern](#3.3).

**Diagram: RAG Two-Stage Pipeline**

```mermaid
graph TB
    subgraph OfflineFlow["OfflineFlow (Indexing)"]
        Files["shared['files']<br/>list of file paths"]
        ChunkDocs["ChunkDocs(BatchNode)<br/>prep: return shared['files']<br/>exec: read file, chunk text<br/>post: flatten to shared['all_chunks']"]
        EmbedDocs["EmbedDocs(BatchNode)<br/>prep: return shared['all_chunks']<br/>exec: get_embedding(chunk)<br/>post: write shared['all_embeds']"]
        StoreIndex["StoreIndex(Node)<br/>prep: return shared['all_embeds']<br/>exec: create_index(embeds)<br/>post: write shared['index']"]
        
        Files --> ChunkDocs
        ChunkDocs --> EmbedDocs
        EmbedDocs --> StoreIndex
    end
    
    subgraph OnlineFlow["OnlineFlow (Query)"]
        Query["shared['question']<br/>user query string"]
        EmbedQuery["EmbedQuery(Node)<br/>prep: return shared['question']<br/>exec: get_embedding(question)<br/>post: write shared['q_emb']"]
        RetrieveDocs["RetrieveDocs(Node)<br/>prep: return shared['q_emb'], shared['index']<br/>exec: search_index(index, q_emb)<br/>post: write shared['retrieved_chunk']"]
        GenerateAnswer["GenerateAnswer(Node)<br/>prep: return shared['question'], shared['retrieved_chunk']<br/>exec: call_llm(f'Context: {chunk}...')<br/>post: write shared['answer']"]
        
        Query --> EmbedQuery
        EmbedQuery --> RetrieveDocs
        RetrieveDocs --> GenerateAnswer
    end
```

Sources: [docs/design_pattern/rag.md:10-161]()

## Map-Reduce Pattern

Map-Reduce is used for processing large datasets by breaking tasks into independent parts. It utilizes `BatchNode` for the map phase and a standard `Node` for the reduce (aggregation) phase.

For details, see [Map-Reduce Pattern](#3.4).

**Implementation Highlights:**
- **Map Phase**: `BatchNode.prep()` returns a list of items; `exec()` processes each item.
- **Reduce Phase**: `Node.exec()` aggregates the `exec_res_list` from the map phase.

Sources: [docs/design_pattern/mapreduce.md:10-73]()

## Multi-Agent Systems

Multiple agents coordinate via message passing, often using `asyncio.Queue` within the shared store. This allows concurrent execution and complex interactions like debates or games.

For details, see [Multi-Agent Systems](#3.5).

**Diagram: Multi-Agent Message Passing**

```mermaid
graph TB
    subgraph HinterFlow["hinter_flow = AsyncFlow(start=hinter)"]
        AsyncHinter["AsyncHinter(AsyncNode)<br/>prep_async: await shared['hinter_queue'].get()<br/>post_async: await shared['guesser_queue'].put(hint)"]
        AsyncHinter -->|"hinter >> hinter"| AsyncHinter
    end
    
    subgraph GuesserFlow["guesser_flow = AsyncFlow(start=guesser)"]
        AsyncGuesser["AsyncGuesser(AsyncNode)<br/>prep_async: await shared['guesser_queue'].get()<br/>post_async: await shared['hinter_queue'].put(guess)"]
        AsyncGuesser -->|"guesser >> guesser"| AsyncGuesser
    end
    
    SharedQueues["Shared Message Queues"]
    AsyncHinter -.->|"put"| SharedQueues
    AsyncGuesser -.->|"put"| SharedQueues
    SharedQueues -.->|"get"| AsyncHinter
    SharedQueues -.->|"get"| AsyncGuesser
```

Sources: [docs/design_pattern/multi_agent.md:10-186]()

## Structured Output

Structured output patterns ensure LLMs return data in specific formats (JSON/YAML). PocketFlow emphasizes using YAML for its better handling of multiline strings and fewer escaping requirements.

For details, see [Structured Output](#3.7).

**Key Techniques:**
- **Prompt Engineering**: Wrapping schemas in code fences.
- **Validation**: Using `assert` or Pydantic in `Node.exec()` to trigger retries on invalid formats.

Sources: [docs/design_pattern/structure.md:8-114]()

## Memory Management

Memory management involves handling short-term conversation history and long-term persistent storage. Agents typically accumulate context in the `shared` store, which can be trimmed or summarized to fit context windows.

For details, see [Memory Management](#3.8).

Sources: [docs/design_pattern/agent.md:55-58](), [docs/core_abstraction/node.md:16-33]()

---

