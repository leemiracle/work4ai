<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 1 Introduction to PocketFlow · fetched 2026-11-19 -->

# Introduction to PocketFlow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)
- [docs/index.md](docs/index.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level overview of PocketFlow: a 100-line minimalist LLM framework for building agentic applications. It covers the framework's core philosophy, positioning in the LLM ecosystem, fundamental abstractions, and development methodology.

For installation and setup instructions, see [Installation and Setup](#1.1). For detailed framework comparisons, see [Framework Philosophy and Positioning](#1.2). For core technical abstractions, see [Core Abstractions](#2). For design pattern implementations, see [Design Patterns](#3). For the Agentic Coding development process, see [Agentic Coding Methodology](#4).

---

## What is PocketFlow?

PocketFlow is a minimalist LLM framework that provides the foundational abstractions for building complex AI applications in just 100 lines of code. The entire core framework is implemented in `pocketflow/__init__.py`, with zero external dependencies and zero vendor lock-in [pocketflow/__init__.py:1-100]().

The framework enables developers to build:
- **Agents**: LLM-driven decision-making systems with tool calling [docs/index.md:39-39]()
- **Workflows**: Sequential task decomposition pipelines [docs/index.md:40-40]()
- **RAG Systems**: Retrieval-augmented generation architectures [docs/index.md:41-41]()
- **Multi-Agent Systems**: Coordinated agent collaboration [docs/index.md:44-44]()
- **Batch Processing**: Map-reduce patterns for data-intensive tasks [docs/index.md:42-42]()

**Key Statistics:**

| Metric | Value |
|--------|-------|
| Core framework size | 100 lines |
| Package size | 56 KB |
| External dependencies | 0 |
| Supported languages | 7 (Python, TypeScript, Java, C++, Go, Rust, PHP) |
| Current version | 0.0.3 |

Sources: [README.md:15-44](), [docs/index.md:9-13](), [setup.py:5-11]()

---

## The 100-Line Core

### Repository Structure

```mermaid
graph TB
    subgraph "Core Framework [pocketflow/__init__.py]"
        BaseNode["BaseNode class<br/>prep/exec/post lifecycle"]
        Node["Node class<br/>retry logic"]
        Flow["Flow class<br/>orchestration"]
        AsyncNode["AsyncNode class<br/>async support"]
        BatchNode["BatchNode class<br/>batch processing"]
    end
    
    subgraph "Package Distribution [setup.py]"
        PyPI["pip install pocketflow<br/>v0.0.3"]
    end
    
    subgraph "Documentation System [docs/]"
        IndexMD["index.md<br/>Graph + Shared Store"]
        Patterns["design_pattern/<br/>Agent, RAG, Workflow"]
    end
    
    subgraph "Cookbook Examples [cookbook/]"
        Chat["pocketflow-chat<br/>Basic conversation"]
        Agent["pocketflow-agent<br/>Research agent"]
        RAG["pocketflow-rag<br/>Retrieval-augmented"]
        MultiAgent["pocketflow-multi-agent<br/>Async coordination"]
    end
    
    BaseNode --> Node
    BaseNode --> Flow
    Node --> AsyncNode
    Node --> BatchNode
    
    PyPI -. installs .-> BaseNode
    
    IndexMD --> Patterns
    
    BaseNode --> Chat
    BaseNode --> Agent
    BaseNode --> RAG
    BaseNode --> MultiAgent
```

**Figure 1: PocketFlow Repository Structure - Mapping to Actual Files**

The framework consists of a single source file containing all core abstractions. The `BaseNode` class provides the three-phase execution lifecycle (prep → exec → post) [pocketflow/__init__.py:5-21](), while specialized subclasses add retry logic (`Node`) [pocketflow/__init__.py:23-35](), async capabilities (`AsyncNode`) [pocketflow/__init__.py:37-45](), and batch processing (`BatchNode`) [pocketflow/__init__.py:47-55](). The `Flow` class orchestrates node execution using action-based routing [pocketflow/__init__.py:67-80]().

Sources: [README.md:15-24](), [docs/index.md:22-29](), [pocketflow/__init__.py:1-100]()

---

## Core Philosophy: Graph + Shared Store

### The Mental Model

```mermaid
graph LR
    subgraph "Conceptual Model [docs/index.md]"
        Graph["Graph<br/>Execution structure"]
        Shared["Shared Store<br/>Communication channel"]
    end
    
    subgraph "Code Implementation [pocketflow/__init__.py]"
        BaseNodeClass["BaseNode<br/>prep/exec/post methods"]
        FlowClass["Flow<br/>node routing"]
        SharedDict["shared: dict<br/>Global state"]
        ParamsDict["params: dict<br/>Local config"]
    end
    
    subgraph "Node Lifecycle [cookbook_demo.ipynb]"
        PrepMethod["prep(shared)<br/>Read state"]
        ExecMethod["exec(prep_res)<br/>Core logic"]
        PostMethod["post(shared, prep, exec)<br/>Write state"]
    end
    
    Graph --> BaseNodeClass
    Graph --> FlowClass
    Shared --> SharedDict
    Shared --> ParamsDict
    
    BaseNodeClass --> PrepMethod
    BaseNodeClass --> ExecMethod
    BaseNodeClass --> PostMethod
```

**Figure 2: Graph + Shared Store Model - Code Mapping**

The framework models LLM workflows as directed graphs where:

1. **Nodes** represent computational units (LLM calls, tools) [docs/index.md:24-24]()
2. **Flows** connect nodes through **Actions** (labeled edges) [docs/index.md:25-25]()
3. **Shared Store** is a dictionary enabling communication between nodes [docs/index.md:26-26]()

**Three-Phase Node Lifecycle:**

| Phase | Method | Purpose | Code Location |
|-------|--------|---------|---------------|
| Preparation | `prep(shared)` | Read/preprocess data from shared store | [pocketflow/__init__.py:10-11]() |
| Execution | `exec(prep_res)` | Execute core logic (LLM call, API) | [pocketflow/__init__.py:13-14]() |
| Post-processing | `post(shared, prep, exec)` | Write to shared store, return action | [pocketflow/__init__.py:16-18]() |

Sources: [docs/index.md:22-26](), [pocketflow/__init__.py:1-100](), [cookbook/pocketflow_demo.ipynb:88-129]()

---

## Framework Positioning

### Comparison with Heavy Frameworks

PocketFlow intentionally avoids providing built-in utilities like vendor-specific LLM wrappers or vector database clients to prevent API volatility and vendor lock-in [docs/index.md:52-66]().

| Framework | Lines of Code | Package Size | Abstractions | Vendor Wrappers |
|-----------|---------------|--------------|--------------|-----------------|
| LangChain | 405,000 | +166 MB | Agent, Chain | Many |
| CrewAI | 18,000 | +173 MB | Agent, Chain | Many |
| LangGraph | 37,000 | +51 MB | Agent, Graph | Some |
| **PocketFlow** | **100** | **+56 KB** | **Graph only** | **None** |

**Philosophical Differences:**
- **Zero Dependencies**: PocketFlow has no mandatory external requirements [README.md:17-17]().
- **Custom Utilities**: Users are encouraged to implement their own `call_llm` or `get_embedding` functions [cookbook/pocketflow_demo.ipynb:32-77]().

Sources: [README.md:29-46](), [docs/index.md:62-66]()

---

## Design Patterns Enabled

### Core Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes [pocketflow/__init__.py]"
        BaseNode["BaseNode<br/>lines 5-21"]
        Node["Node<br/>lines 23-35"]
        Flow["Flow<br/>lines 67-80"]
    end
    
    subgraph "Async Extensions"
        AsyncNode["AsyncNode<br/>lines 37-45"]
        AsyncFlow["AsyncFlow<br/>lines 82-88"]
    end
    
    subgraph "Batch Extensions"
        BatchNode["BatchNode<br/>lines 47-55"]
        BatchFlow["BatchFlow<br/>lines 90-96"]
    end
    
    subgraph "Parallel Extensions"
        AsyncParallelBatchNode["AsyncParallelBatchNode<br/>lines 60-65"]
    end
    
    BaseNode --> Node
    BaseNode --> Flow
    Node --> AsyncNode
    Node --> BatchNode
    AsyncNode --> AsyncParallelBatchNode
    BatchNode --> AsyncParallelBatchNode
    
    Flow --> AsyncFlow
    Flow --> BatchFlow
```

**Figure 3: Core Class Hierarchy - Line Numbers in pocketflow/__init__.py**

Sources: [pocketflow/__init__.py:1-100](), [docs/index.md:24-29]()

---

## Development Methodology: Agentic Coding

PocketFlow promotes a development paradigm where humans design the architecture and AI agents (like Cursor AI) implement the specific node logic and utilities [README.md:21-21]().

**The Process:**
1. **Utility Implementation**: Ask AI to create `call_llm` or `get_embedding` helpers [cookbook/pocketflow_demo.ipynb:44-71]().
2. **Node Definition**: Define `prep`, `exec`, and `post` logic for each step [cookbook/pocketflow_demo.ipynb:88-129]().
3. **Flow Orchestration**: Connect nodes into a graph using the `Flow` class [docs/index.md:25-25]().

For detailed guidance, see [Agentic Coding Methodology](#4).

Sources: [README.md:21-21](), [docs/index.md:67-69](), [cookbook/pocketflow_demo.ipynb:19-131]()

---

## Installation and Quick Start

### Installation Options

**Option 1: Install via pip**
```bash
pip install pocketflow
```

**Option 2: Copy source code directly**
The entire framework is just 100 lines in `pocketflow/__init__.py`. You can copy this single file into your project [README.md:24-24]().

For detailed setup, see [Installation and Setup](#1.1).

Sources: [README.md:23-24](), [setup.py:1-11](), [cookbook/pocketflow_demo.ipynb:9-11]()

---

