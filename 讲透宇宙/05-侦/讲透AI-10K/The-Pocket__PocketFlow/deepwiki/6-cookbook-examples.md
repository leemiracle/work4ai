<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 6 Cookbook Examples · fetched 2026-11-19 -->

# Cookbook Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/README.md](cookbook/README.md)
- [cookbook/pocketflow-tracing/.env.example](cookbook/pocketflow-tracing/.env.example)
- [cookbook/pocketflow-tracing/README.md](cookbook/pocketflow-tracing/README.md)
- [cookbook/pocketflow-tracing/examples/async_example.py](cookbook/pocketflow-tracing/examples/async_example.py)
- [cookbook/pocketflow-tracing/examples/basic_example.py](cookbook/pocketflow-tracing/examples/basic_example.py)
- [cookbook/pocketflow-tracing/requirements.txt](cookbook/pocketflow-tracing/requirements.txt)
- [cookbook/pocketflow-tracing/screenshots/chrome_2025-06-27_12-05-28.png](cookbook/pocketflow-tracing/screenshots/chrome_2025-06-27_12-05-28.png)
- [cookbook/pocketflow-tracing/screenshots/chrome_2025-06-27_12-07-56.png](cookbook/pocketflow-tracing/screenshots/chrome_2025-06-27_12-07-56.png)
- [cookbook/pocketflow-tracing/setup.py](cookbook/pocketflow-tracing/setup.py)
- [cookbook/pocketflow-tracing/test_tracing.py](cookbook/pocketflow-tracing/test_tracing.py)
- [cookbook/pocketflow-tracing/tracing/__init__.py](cookbook/pocketflow-tracing/tracing/__init__.py)

</details>



The PocketFlow Cookbook provides 30+ complete example applications demonstrating how to implement various LLM patterns using the framework's minimalist core. These examples are organized into four difficulty levels, providing a progressive learning path from basic chat interfaces to complex multi-agent systems with real-time web integration and observability.

## Example Directory Structure

All cookbook examples are located in the `cookbook/` directory at the repository root. Each example is self-contained with its own dependencies, setup instructions, and runnable code.

**Cookbook Organization**

```mermaid
graph TB
    subgraph "cookbook/ [Natural Language Space]"
        dummy["Dummy Level ☆☆☆<br/>Basic Patterns"]
        beginner["Beginner Level ★☆☆<br/>Integrated Systems"]
        medium["Medium Level ★★☆<br/>Production Use Cases"]
        advanced["Advanced Level ★★★<br/>Complex Agents"]
    end
    
    subgraph "Code Entity Space"
        main_py["main.py<br/>Entry point"]
        flow_py["flow.py<br/>Flow definition"]
        nodes_py["nodes.py<br/>Node implementations"]
        utils["utils/<br/>Helper functions"]
        readme["README.md<br/>Documentation"]
    end
    
    dummy --> main_py
    beginner --> main_py
    medium --> main_py
    advanced --> main_py
    
    main_py --> flow_py
    main_py --> nodes_py
    main_py --> utils
```

Sources: [cookbook/README.md:1-36]()

## Learning Path Overview

The examples form a structured curriculum designed to move developers from fundamental concepts to production-grade applications. This path covers everything from simple sequential workflows to advanced human-in-the-loop (HITL) systems.

For details, see [Learning Path Overview](#6.1).

## Research Agent with Tools

The `pocketflow-agent` example serves as the primary demonstration of the Agent pattern. It features an LLM-driven decision loop that can call external tools like web search before synthesizing a final answer.

For details, see [Research Agent with Tools](#6.2).

**Agent Execution Logic**
```mermaid
graph LR
    subgraph "Code Entity: AgentFlow"
        Start["Start"] --> PlanNode["PlanNode<br/>LLM chooses action"]
        PlanNode -->|"action='search'"| SearchNode["SearchNode<br/>Execute Tool"]
        PlanNode -->|"action='answer'"| AnswerNode["AnswerNode<br/>Synthesize"]
        SearchNode --> PlanNode
        AnswerNode --> End["End"]
    end
```
Sources: [cookbook/README.md:11-11]()

## RAG System Implementation

The `pocketflow-rag` and `pocketflow-agentic-rag` examples demonstrate how to build Retrieval-Augmented Generation systems. They cover document chunking, FAISS indexing, and context-aware generation.

For details, see [RAG System Implementation](#6.3).

Sources: [cookbook/README.md:12-12](), [cookbook/README.md:26-26]()

## Chain-of-Thought Reasoning

Complex problem solving is addressed in the `pocketflow-thinking` example. This implementation uses a self-looping flow where the LLM refines its plan and executes steps iteratively until a solution is reached.

For details, see [Chain-of-Thought Reasoning](#6.4).

Sources: [cookbook/README.md:20-20]()

## FastAPI Web Integration

Real-world deployment patterns are covered in examples like `pocketflow-llm-streaming` and external FastAPI integrations. These demonstrate how to bridge PocketFlow's graph execution with WebSocket streaming and background task processing.

For details, see [FastAPI Web Integration](#6.5).

Sources: [cookbook/README.md:14-14]()

## Parallel Batch Processing

Performance optimization is a core feature of the framework. The `pocketflow-parallel-batch` example showcases the `AsyncParallelBatchNode`, which allows for concurrent LLM calls, achieving significant speedups (e.g., 5.4x) in tasks like bulk translation.

For details, see [Parallel Batch Processing](#6.6).

Sources: [cookbook/README.md:18-19]()

## Human-in-the-Loop (HITL) Patterns

Interactive oversight is demonstrated through various interfaces including CLI, Streamlit, and Gradio. These patterns allow humans to approve or edit agent decisions before they are finalized.

For details, see [Human-in-the-Loop (HITL) Patterns](#6.7).

## Advanced Applications and Observability

The cookbook concludes with high-complexity applications like the `pocketflow-coding-agent` and comprehensive observability via the `pocketflow-tracing` module.

**Tracing Implementation (Langfuse)**
The tracing example demonstrates how to use the `@trace_flow` decorator to automatically capture `prep`, `exec`, and `post` phases for every node in a flow [cookbook/pocketflow-tracing/tracing/decorator.py:1-20]().

```mermaid
graph TD
    subgraph "pocketflow-tracing [Code Entities]"
        Decorator["@trace_flow"] --> Tracer["LangfuseTracer"]
        Tracer --> Config["TracingConfig"]
        
        Flow["TestSyncFlow"] --> Node1["TestNode"]
        Node1 --> P["prep()"]
        Node1 --> E["exec()"]
        Node1 --> PO["post()"]
    end
    
    subgraph "Observability Space"
        Dashboard["Langfuse Dashboard"]
        Span1["Span: prep"]
        Span2["Span: exec"]
        Span3["Span: post"]
    end
    
    P -.-> Span1
    E -.-> Span2
    PO -.-> Span3
    Span1 & Span2 & Span3 --> Dashboard
```

For details, see [Advanced Applications](#6.8).

Sources: [cookbook/README.md:23-23](), [cookbook/pocketflow-tracing/README.md:1-68](), [cookbook/pocketflow-tracing/test_tracing.py:62-75]()

## Example Pattern Matrix

| Category | Examples | Core Classes Used |
| :--- | :--- | :--- |
| **Basic** | Chat, Workflow, Structured Output | `Node`, `Flow` |
| **Performance** | Parallel, Parallel Flow | `AsyncParallelBatchNode`, `AsyncFlow` |
| **Multi-Agent** | Multi-Agent, Debate, Supervisor | `AsyncNode`, `asyncio.Queue` |
| **Reliability** | Chat Guardrail, Judge, Self-Healing | `Node` with retry/routing |
| **Observability** | Tracing | `trace_flow` decorator |

Sources: [cookbook/README.md:6-34]()

---

