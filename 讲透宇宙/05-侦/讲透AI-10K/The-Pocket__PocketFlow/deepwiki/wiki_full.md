# Page: Introduction to PocketFlow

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)
- [setup.py](setup.py)

</details>



This page covers installing PocketFlow and setting up your development environment for building LLM applications. PocketFlow is a minimalist 100-line framework designed with zero dependencies, making it highly portable across different environments and languages.

## Overview

PocketFlow captures the core abstraction of LLM frameworks—the **Graph**—in approximately 100 lines of code [README.md:15-17](). It serves as a foundation for implementing design patterns like RAG, Multi-Agent systems, and sequential workflows without the bloat of traditional frameworks [README.md:57-61]().

## Installation Methods

### Package Installation via pip

The quickest way to get started is via PyPI:

```bash
pip install pocketflow
```

The current stable version is `0.0.3` [setup.py:5](). This installation provides the core classes: `BaseNode`, `Node`, `BatchNode`, `Flow`, `AsyncFlow`, `BatchFlow`, and `AsyncParallelBatchFlow`.

**Installation Flow:**

```mermaid
graph TD
    subgraph "External Registry"
        PyPI["PyPI Repository<br/>'pocketflow'"]
    end

    subgraph "Local Environment"
        pip["'pip install' process"]
        PythonEnv["Python site-packages"]
        PF_Core["'pocketflow' module<br/>(~56KB)"]
    end
    
    PyPI -->|"Download"| pip
    pip -->|"Install"| PythonEnv
    PythonEnv --> PF_Core
```
Sources: [setup.py:1-11](), [README.md:24](), [README.md:44]()

### Direct Source Copy

Because the framework is contained within a single 100-line file, you can bypass package managers by copying the source directly into your project [README.md:24]().

```bash
# Copy the core implementation
curl -O https://raw.githubusercontent.com/The-Pocket/PocketFlow/main/pocketflow/__init__.py
```

This approach is ideal for projects requiring "zero vendor lock-in" or environments where installing external packages is restricted [README.md:17]().

## System Requirements

PocketFlow is designed to be extremely lightweight compared to other frameworks:

| Feature | PocketFlow | LangChain | CrewAI |
| :--- | :--- | :--- | :--- |
| **Lines of Code** | **~100** [README.md:44]() | 405K [README.md:39]() | 18K [README.md:40]() |
| **Size** | **+56KB** [README.md:44]() | +166MB [README.md:39]() | +173MB [README.md:40]() |
| **Dependencies** | **Zero** [README.md:17]() | Many [README.md:39]() | Many [README.md:40]() |

**Supported Environments:**
* **Python:** 3.6+
* **Cross-Language:** Ports available for TypeScript, Java, C++, Go, Rust, and PHP [README.md:27]().

## Verifying Installation

To verify the installation, ensure you can import the primary orchestration and processing classes.

```python
from pocketflow import Node, Flow, SharedStore

# Verify the minimalist core is present
print("PocketFlow core initialized.")
```

**Code Entity Mapping: Core Classes**

```mermaid
graph LR
    subgraph "pocketflow/__init__.py"
        BaseNode_C["class BaseNode"]
        Node_C["class Node"]
        BatchNode_C["class BatchNode"]
        Flow_C["class Flow"]
        AsyncFlow_C["class AsyncFlow"]
    end

    subgraph "Usage Space"
        Logic["Custom Logic<br/>(prep/exec/post)"]
        Graph["Workflow Graph<br/>(>> operator)"]
    end

    BaseNode_C --> Node_C
    Node_C -.-> Logic
    Flow_C -.-> Graph
```
Sources: [README.md:50](), [README.md:89-127]()

## Development Environment Setup

### External Utilities
PocketFlow does not provide built-in wrappers for LLMs or databases [README.md:44](). You must install the specific SDKs for the tools you intend to use.

Common requirements for the `cookbook` examples [cookbook/pocketflow_demo.ipynb:9-11]():
```bash
pip install openai faiss-cpu
```

### Environment Configuration
Most implementations require API keys for LLM providers. It is recommended to use a `.env` file (which is ignored by the default `.gitignore` [ .gitignore:23]()).

```bash
# .env file
OPENAI_API_KEY="your_key_here"
```

### Project Structure Conventions
Following the "Agentic Coding" methodology, projects are typically structured to separate orchestration from implementation [README.md:101-132]():

1.  **`main.py`**: Entry point for the application.
2.  **`flow.py`**: Defines the graph structure using the `>>` operator.
3.  **`nodes.py`**: Contains `Node` subclasses implementing `prep`, `exec`, and `post`.
4.  **`utils/`**: Helper functions for `call_llm` or `get_embedding` [cookbook/pocketflow_demo.ipynb:56-70]().

**Entity Relationship: Development Workflow**

```mermaid
graph TD
    subgraph "Design Space"
        DesignDoc["docs/design.md"]
    end

    subgraph "Implementation Space"
        FlowFile["flow.py<br/>(Graph Definition)"]
        NodesFile["nodes.py<br/>(Node Logic)"]
        UtilsFile["utils/llm.py<br/>(External Calls)"]
    end

    DesignDoc -->|"Human Design"| FlowFile
    FlowFile -->|"AI Implementation"| NodesFile
    NodesFile -->|"AI Implementation"| UtilsFile
    UtilsFile -->|"External API"| OpenAI["OpenAI/Anthropic"]
```
Sources: [README.md:21](), [README.md:101-132](), [cookbook/pocketflow_demo.ipynb:32-36]()

## Next Steps
* **Explore the Core**: Read [Core Abstractions](2) to understand the `prep -> exec -> post` lifecycle.
* **Run a Demo**: Check out the [Chat](https://github.com/The-Pocket/PocketFlow/tree/main/cookbook/pocketflow-chat) or [Workflow](https://github.com/The-Pocket/PocketFlow/tree/main/cookbook/pocketflow-workflow) examples in the cookbook [README.md:69-71]().

---

# Page: Framework Philosophy and Positioning

# Framework Philosophy and Positioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)
- [docs/guide.md](docs/guide.md)
- [docs/index.md](docs/index.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)

</details>



This page explains PocketFlow's design philosophy and its position in the LLM framework ecosystem. The framework's zero-dependency, minimal-abstraction approach represents a deliberate alternative to mainstream frameworks like LangChain, CrewAI, and LangGraph.

PocketFlow provides only the **Graph abstraction** in [pocketflow/__init__.py:1-100]() (100 lines, 56KB), requiring users to implement their own vendor-specific utilities. This trades convenience for simplicity, control, and vendor neutrality.

Sources: [README.md:15-17](), [README.md:44-44](), [docs/index.md:9-13]()

## The Three Zeros Philosophy

PocketFlow is built around three core principles that distinguish it from existing LLM frameworks:

### Zero Bloat

The entire framework is contained in exactly [100 lines of code](pocketflow/__init__.py:1-100)(). This constraint forces ruthless prioritization of only the most essential abstractions needed for LLM applications.

```mermaid
graph TD
    subgraph "PocketFlow Core [pocketflow/__init__.py]"
        BaseNode["BaseNode<br/>(Lifecycle)"]
        Node["Node<br/>(Standard)"]
        BatchNode["BatchNode<br/>(Map)"]
        AsyncNode["AsyncNode<br/>(Non-blocking)"]
        Flow["Flow<br/>(Orchestrator)"]
    end
    
    subgraph "Framework Size Comparison"
        PF["PocketFlow<br/>100 lines<br/>+56KB"]
        AutoGen["AutoGen<br/>7K lines<br/>+26MB"]
        LangGraph["LangGraph<br/>37K lines<br/>+51MB"]
        LangChain["LangChain<br/>405K lines<br/>+166MB"]
    end
    
    BaseNode --> PF
    Node --> PF
    BatchNode --> PF
    AsyncNode --> PF
    Flow --> PF
```

**Framework Size Comparison**

| Framework | Core Abstraction | App-Specific Wrappers | Vendor-Specific Wrappers | Lines of Code | Package Size |
|-----------|------------------|----------------------|-------------------------|---------------|--------------|
| **PocketFlow** | **Graph** | **None** | **None** | **100** | **+56KB** |
| AutoGen | Agent | Some (Tool Agent, Chat Agent) | Many [Optional] (OpenAI, Pinecone, etc.) | 7K (core-only) | +26MB (core-only) |
| SmolAgent | Agent | Some (CodeAgent, VisitWebTool) | Some (DuckDuckGo, Hugging Face, etc.) | 8K | +198MB |
| CrewAI | Agent, Chain | Many (FileReadTool, SerperDevTool) | Many (OpenAI, Anthropic, Pinecone, etc.) | 18K | +173MB |
| LangGraph | Agent, Graph | Some (Semantic Search) | Some (PostgresStore, SqliteSaver, etc.) | 37K | +51MB |
| LangChain | Agent, Chain | Many (QA, Summarization) | Many (OpenAI, Pinecone, etc.) | 405K | +166MB |

The key distinction: PocketFlow provides **only the Graph abstraction** with no application-specific wrappers (QA helper, FileReadTool) or vendor-specific clients (OpenAI, Pinecone). Users must implement `call_llm()`, `search_web()`, and other utilities themselves.

Sources: [README.md:37-44](), [docs/index.md:9-11]()

### Zero Dependencies

PocketFlow requires no external Python packages beyond the standard library (`typing`, `abc`, `asyncio`). The entire [pocketflow/__init__.py:1-100]() imports only standard library modules, eliminating dependency hell, version conflicts, and supply chain vulnerabilities.

**Dependency Comparison**

```mermaid
graph TB
    subgraph stdlib["Python Standard Library"]
        typing["typing"]
        abc["abc"]
        asyncio["asyncio"]
    end
    
    subgraph pocketflow["pocketflow/__init__.py"]
        BaseNode["BaseNode"]
        Node["Node"]
        Flow["Flow"]
        BatchNode["BatchNode"]
        AsyncNode["AsyncNode"]
    end
    
    typing --> pocketflow
    abc --> pocketflow
    asyncio --> pocketflow
    
    subgraph comparison["Heavy Framework Dependencies"]
        langchain["LangChain<br/>+166MB"]
        crewai["CrewAI<br/>+173MB"]
        smolagent["SmolAgent<br/>+198MB"]
        langgraph["LangGraph<br/>+51MB"]
        autogen["AutoGen<br/>+26MB (core-only)"]
    end
    
    pocketflow -.->|"vs"| langchain
    pocketflow -.->|"vs"| crewai
    pocketflow -.->|"vs"| smolagent
```

Users implement optional vendor integrations in their own utility modules (e.g., `utils/call_llm.py`), maintaining full control over dependencies.

Sources: [README.md:17](), [docs/index.md:11](), [pocketflow/__init__.py:1-5](), [docs/guide.md:74-84]()

### Zero Vendor Lock-in

Rather than providing built-in integrations with specific vendors, PocketFlow expects users to implement their own utility functions. This design choice prevents vendor lock-in and maintains flexibility.

```mermaid
graph LR
    subgraph "PocketFlow Approach"
        Framework["PocketFlow Core<br/>(vendor-agnostic)"]
        UserUtils["User-Defined Utils<br/>(your choice of vendors)"]
    end
    
    subgraph "User Implementation Options"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Local["Local Models (Ollama)"]
        Custom["Custom Solutions"]
    end
    
    Framework --> UserUtils
    UserUtils --> OpenAI
    UserUtils --> Anthropic
    UserUtils --> Local
    UserUtils --> Custom
    
    subgraph "Vendor Lock-in Problems"
        APIVolatility["API Volatility<br/>(frequent changes)"]
        Inflexibility["Inflexibility<br/>(hardcoded choices)"]
        Optimization["Optimization Barriers<br/>(caching, batching)"]
    end
    
    Framework -.->|"avoids"| APIVolatility
    Framework -.->|"avoids"| Inflexibility
    Framework -.->|"avoids"| Optimization
```

Sources: [docs/index.md:62-66](), [README.md:52-65](), [docs/utility_function/llm.md:13-93]()

## Framework Positioning in the Ecosystem

### Abstraction Philosophy: Graph vs. Agent/Chain

PocketFlow's core differentiator is its **Graph-only abstraction**. While other frameworks provide high-level concepts like `Agent` and `Chain`, PocketFlow provides only graph primitives (`BaseNode`, `Flow`) and expects users to implement patterns themselves.

**Abstraction Layer Comparison**

```mermaid
graph TB
    subgraph heavy["Heavy Frameworks"]
        highlevel["High-Level Abstractions<br/>(Agent, Chain, QA)"]
        appwrappers["App-Specific Wrappers<br/>(Summarization, FileReadTool)"]
        vendorwrappers["Vendor Wrappers<br/>(OpenAI client, Pinecone client)"]
    end
    
    subgraph pocketflow["PocketFlow"]
        graphonly["Graph Abstraction Only"]
        basenodeclass["BaseNode class"]
        flowclass["Flow class"]
        userpattern["Users implement patterns<br/>(Agent, RAG, Map-Reduce)"]
        userutils["Users implement utils<br/>(call_llm, get_embedding)"]
    end
    
    highlevel --> appwrappers
    appwrappers --> vendorwrappers
    
    graphonly --> basenodeclass
    graphonly --> flowclass
    basenodeclass --> userpattern
    flowclass --> userpattern
    userpattern --> userutils
```

**What PocketFlow Does NOT Provide:**

| Category | Examples | Rationale |
|----------|----------|-----------|
| **High-level abstractions** | `AgentExecutor`, `Chain`, `QARetrieval` | Users build these patterns from `Node` + `Flow` |
| **App-specific wrappers** | `FileReadTool`, `SerperDevTool`, `Summarization` | Application logic should be explicit, not hidden |
| **Vendor wrappers** | `OpenAI()`, `Pinecone()`, `DuckDuckGo()` | Prevents vendor lock-in and API volatility |

This minimalist approach enables the 100-line core and makes the framework portable across 6+ languages.

Sources: [README.md:27-27](), [README.md:37-44](), [docs/index.md:52-66]()

### Core Classes and Their Roles

**Graph Abstraction Implementation in Code**

```mermaid
graph TD
    subgraph coreclasses["pocketflow/__init__.py Classes"]
        BaseNode["BaseNode<br/>prep/exec/post lifecycle"]
        Node["Node<br/>+ retry logic<br/>+ exec_fallback"]
        Flow["Flow<br/>Node graph orchestration<br/>Action-based routing"]
        BatchNode["BatchNode<br/>Collection processing"]
        AsyncNode["AsyncNode<br/>Non-blocking operations"]
    end
    
    subgraph lifecycle["Node Lifecycle Methods"]
        prep["prep(shared)"]
        exec["exec(prep_res)"]
        post["post(shared, ...)"]
    end
    
    subgraph floworchestration["Flow Orchestration"]
        addnode["flow.add_node(node)"]
        transition["node1 - 'action' >> node2"]
        defaulttrans["node1 >> node2"]
        flowrun["flow.run(shared_store)"]
    end
    
    BaseNode --> Node
    Node --> BatchNode
    Node --> AsyncNode
    BaseNode --> prep
    BaseNode --> exec
    BaseNode --> post
    
    Flow --> addnode
    Flow --> transition
    Flow --> defaulttrans
    Flow --> flowrun
```

The `BaseNode` class in [pocketflow/__init__.py:7-26]() defines the three-phase lifecycle (`prep` -> `exec` -> `post`). The `Flow` class in [pocketflow/__init__.py:60-75]() orchestrates nodes using action-based routing with the `>>` operator.

Sources: [pocketflow/__init__.py:1-100](), [docs/index.md:22-29](), [cookbook/pocketflow_demo.ipynb:89-130]()

### Shared Store: The Communication Mechanism

PocketFlow uses a **shared dictionary** passed through the flow for inter-node communication. This is a data contract that all nodes agree upon to retrieve and store data.

**Shared Store Architecture in Code**

```mermaid
graph LR
    subgraph flowclass["Flow class [pocketflow/__init__.py]"]
        sharedstore["self.shared_store: dict"]
        runmethod["run(shared_store)"]
    end
    
    subgraph nodeclass["BaseNode class [pocketflow/__init__.py]"]
        prepmethod["prep(shared)"]
        execmethod["exec(prep_res)"]
        postmethod["post(shared, exec_res, prep_res)"]
    end
    
    runmethod --> sharedstore
    sharedstore --> prepmethod
    prepmethod --> execmethod
    execmethod --> postmethod
    postmethod --> sharedstore
    
    subgraph communication["Communication Pattern"]
        nodewrite["Node A:<br/>shared['results'] = output"]
        noderead["Node B:<br/>input = shared['results']"]
    end
    
    postmethod --> nodewrite
    prepmethod --> noderead
```

Example usage in code:
- Node reads: `text = shared.get("text")` in `prep()` [docs/guide.md:116-116]()
- Node writes: Results are stored back to `shared` in `post()` [docs/guide.md:121-125]()

Sources: [pocketflow/__init__.py:60-75](), [docs/index.md:26](), [docs/guide.md:94-111]()

## Implementation Philosophy

### Minimal Core, Maximum Extensibility

The 100-line core provides just enough abstraction to be useful while remaining small enough to understand completely.

```mermaid
graph TB
    subgraph "Core Abstractions (100 lines)"
        BaseNode["Node<br/>(lifecycle pattern)"]
        BaseFlow["Flow<br/>(orchestration pattern)"]
        BatchExtensions["Batch variants<br/>(BatchNode)"]
        AsyncExtensions["Async variants<br/>(AsyncNode)"]
    end
    
    subgraph "Extension Points"
        CustomNodes["Custom Node Types<br/>(e.g. SummarizeNode)"]
        UtilityFunctions["Utility Functions<br/>(e.g. call_llm)"]
        DesignPatterns["Design Patterns<br/>(e.g. RAG, Agent)"]
    end
    
    subgraph "Real-World Applications"
        Agents["Agent Applications"]
        RAG["RAG Systems"]
        Workflows["Multi-step Workflows"]
        MultiAgent["Multi-Agent Systems"]
    end
    
    BaseNode --> CustomNodes
    BaseFlow --> UtilityFunctions
    BatchExtensions --> DesignPatterns
    AsyncExtensions --> DesignPatterns
    
    CustomNodes --> Agents
    UtilityFunctions --> RAG
    DesignPatterns --> Workflows
    DesignPatterns --> MultiAgent
```

### User-Defined Utilities Philosophy

Instead of providing vendor-specific wrappers, PocketFlow expects users to implement their own utility functions. This approach offers several advantages:

| Aspect | Built-in Utilities | User-Defined Utilities |
|--------|-------------------|-------------------------|
| **API Volatility** | Framework must track vendor changes | Users adapt to their specific needs |
| **Flexibility** | Limited to framework's choices | Full control over implementation |
| **Optimization** | Generic implementations | Tailored (e.g., prompt caching) |
| **Dependencies** | Forced external dependencies | Optional, user-controlled |
| **Maintenance** | Framework team responsibility | User responsibility |

Sources: [docs/index.md:52-66](), [docs/utility_function/llm.md:96-145]()

## Benefits and Trade-offs

### Benefits

1. **Simplicity**: 100 lines means the entire framework can be understood in minutes [README.md:15-17]()
2. **Reliability**: Minimal code surface area reduces bugs and maintenance burden
3. **Flexibility**: No vendor lock-in allows optimal tool selection [docs/index.md:62-66]()
4. **Performance**: No dependency overhead or abstraction layers
5. **Portability**: Easy to port to other languages (TypeScript, Java, C++, etc.) [README.md:27-27]()

### Trade-offs

1. **Initial Setup**: Users must implement their own utility functions (e.g., `call_llm`) [docs/guide.md:58-72]()
2. **Learning Curve**: Requires understanding of the Graph + Shared Store abstraction [docs/index.md:22-26]()
3. **No Batteries Included**: No pre-built integrations with popular services [docs/index.md:52-52]()
4. **Documentation Responsibility**: Users must document their own utility implementations

```mermaid
graph LR
    subgraph "Framework Philosophy Trade-offs"
        Simplicity["100-line Simplicity"]
        Flexibility["User-Defined Utils"]
        NoVendorLock["Zero Vendor Lock-in"]
    end
    
    subgraph "User Benefits"
        FastLearning["Quick Learning<br/>(understand in minutes)"]
        OptimalTools["Optimal Tool Selection<br/>(best-in-class APIs)"]
        LongTermStability["Long-term Stability<br/>(no dependency hell)"]
    end
    
    subgraph "User Responsibilities"
        ImplementUtils["Implement Utilities"]
        MaintainIntegrations["Maintain Integrations"]
        DocumentCode["Document Solutions"]
    end
    
    Simplicity --> FastLearning
    Flexibility --> OptimalTools
    NoVendorLock --> LongTermStability
    
    Flexibility --> ImplementUtils
    NoVendorLock --> MaintainIntegrations
    Simplicity --> DocumentCode
```

This philosophy enables the **Agentic Coding** methodology where humans design high-level flows and AI agents implement the specific code using PocketFlow's simple abstractions.

Sources: [README.md:15-17](), [README.md:29-46](), [docs/index.md:9-13](), [docs/guide.md:6-24]()

---

# Page: Cross-Language Ecosystem

# Cross-Language Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)

</details>



## Purpose and Scope

This document describes PocketFlow's cross-language ecosystem, including ports to TypeScript, Java, C++, Go, Rust, and PHP. It explains how the 100-line Python core's minimalist design enables faithful implementations across diverse language ecosystems, demonstrates design consistency through equivalent abstractions, and provides guidance for using or contributing to language-specific ports.

For information about the core Python implementation, see [Core Abstractions](). For framework philosophy that motivates this portability, see [Framework Philosophy and Positioning]().

## Overview

PocketFlow has been ported to six additional programming languages beyond the original Python implementation. Each port maintains the core philosophy: **minimal lines of code, zero external dependencies, and faithful implementation of the Graph + Shared Store model**.

| Language | Repository | Core Lines | Status |
|----------|------------|------------|--------|
| **Python** (original) | [The-Pocket/PocketFlow](https://github.com/The-Pocket/PocketFlow) | ~100 | ✅ Active |
| **TypeScript** | [The-Pocket/PocketFlow-Typescript](https://github.com/The-Pocket/PocketFlow-Typescript) | ~100-150 | ✅ Active |
| **Java** | [The-Pocket/PocketFlow-Java](https://github.com/The-Pocket/PocketFlow-Java) | ~150-200 | ✅ Active |
| **C++** | [The-Pocket/PocketFlow-CPP](https://github.com/The-Pocket/PocketFlow-CPP) | ~200-250 | ✅ Active |
| **Go** | [The-Pocket/PocketFlow-Go](https://github.com/The-Pocket/PocketFlow-Go) | ~150-200 | ✅ Active |
| **Rust** | [The-Pocket/PocketFlow-Rust](https://github.com/The-Pocket/PocketFlow-Rust) | ~150-200 | ✅ Active |
| **PHP** | [The-Pocket/PocketFlow-PHP](https://github.com/The-Pocket/PocketFlow-PHP) | ~150-200 | ✅ Active |

**Sources:** [README.md:27-27]()

```mermaid
graph TB
    subgraph "Python_Core"
        PyCore["pocketflow/__init__.py<br/>~100 lines"]
    end
    
    subgraph "Statically_Typed_Languages"
        TS["PocketFlow-Typescript<br/>github.com/The-Pocket/PocketFlow-Typescript<br/>~100-150 lines"]
        Java["PocketFlow-Java<br/>github.com/The-Pocket/PocketFlow-Java<br/>~150-200 lines"]
        CPP["PocketFlow-CPP<br/>github.com/The-Pocket/PocketFlow-CPP<br/>~200-250 lines"]
        Go["PocketFlow-Go<br/>github.com/The-Pocket/PocketFlow-Go<br/>~150-200 lines"]
        Rust["PocketFlow-Rust<br/>github.com/The-Pocket/PocketFlow-Rust<br/>~150-200 lines"]
    end
    
    subgraph "Dynamic_Typed_Language"
        PHP["PocketFlow-PHP<br/>github.com/The-Pocket/PocketFlow-PHP<br/>~150-200 lines"]
    end
    
    PyCore -. "ported to" .-> TS
    PyCore -. "ported to" .-> Java
    PyCore -. "ported to" .-> CPP
    PyCore -. "ported to" .-> Go
    PyCore -. "ported to" .-> Rust
    PyCore -. "ported to" .-> PHP
    
    TS -. "shares core abstractions" .-> Java
    Java -. "shares core abstractions" .-> CPP
    CPP -. "shares core abstractions" .-> Go
    Go -. "shares core abstractions" .-> Rust
    Rust -. "shares core abstractions" .-> PHP
```

**Figure 1: PocketFlow Language Port Ecosystem**

**Sources:** [README.md:27-27]()

## Core Abstraction Portability

The success of PocketFlow's cross-language portability demonstrates that the **Graph + Shared Store model** is a universal abstraction independent of language-specific features. Each port implements the same fundamental classes found in the Python core [README.md:50-54]().

### Universal Class Hierarchy

```mermaid
graph TD
    subgraph "Core_Abstractions_Language-Agnostic"
        BaseNode["BaseNode<br/>prep() -> exec() -> post()<br/>Successor management"]
        Node["Node<br/>+ Retry logic<br/>+ exec_fallback()"]
        Flow["Flow<br/>Graph orchestration<br/>Action-based routing"]
        AsyncNode["AsyncNode<br/>+ Async/await support"]
        BatchNode["BatchNode<br/>+ Collection iteration"]
    end
    
    subgraph "Python_Implementation"
        PyBase["class BaseNode"]
        PyNode["class Node(BaseNode)"]
        PyFlow["class Flow"]
        PyAsync["class AsyncNode(Node)"]
        PyBatch["class BatchNode(Node)"]
    end
    
    subgraph "TypeScript_Implementation"
        TSBase["abstract class BaseNode"]
        TSNode["class Node extends BaseNode"]
        TSFlow["class Flow"]
        TSAsync["class AsyncNode extends Node"]
        TSBatch["class BatchNode extends Node"]
    end
    
    subgraph "Java_Implementation"
        JavaBase["abstract class BaseNode"]
        JavaNode["class Node extends BaseNode"]
        JavaFlow["class Flow"]
        JavaAsync["class AsyncNode extends Node"]
        JavaBatch["class BatchNode extends Node"]
    end
    
    BaseNode --> Node
    BaseNode --> Flow
    Node --> AsyncNode
    Node --> BatchNode
    
    BaseNode -. "maps to" .-> PyBase
    Node -. "maps to" .-> PyNode
    Flow -. "maps to" .-> PyFlow
    AsyncNode -. "maps to" .-> PyAsync
    BatchNode -. "maps to" .-> PyBatch
    
    BaseNode -. "maps to" .-> TSBase
    Node -. "maps to" .-> TSNode
    Flow -. "maps to" .-> TSFlow
    AsyncNode -. "maps to" .-> TSAsync
    BatchNode -. "maps to" .-> TSBatch
    
    BaseNode -. "maps to" .-> JavaBase
    Node -. "maps to" .-> JavaNode
    Flow -. "maps to" .-> JavaFlow
    AsyncNode -. "maps to" .-> JavaAsync
    BatchNode -. "maps to" .-> JavaBatch
```

**Figure 2: Core Class Hierarchy Across Languages**

**Sources:** [README.md:50-54](), [cookbook/pocketflow_demo.ipynb:88-130]()

### Node Lifecycle Consistency

All language ports maintain the three-phase node lifecycle described in the framework documentation [cookbook/pocketflow_demo.ipynb:88-130]():

| Phase | Python | TypeScript | Java | C++ | Go | Rust | PHP |
|-------|--------|------------|------|-----|----|----|-----|
| **Preparation** | `prep(shared)` | `prep(shared)` | `prep(shared)` | `prep(shared)` | `Prep(shared)` | `prep(&shared)` | `prep($shared)` |
| **Execution** | `exec(prep_res)` | `exec(prepRes)` | `exec(prepRes)` | `exec(prep_res)` | `Exec(prepRes)` | `exec(prep_res)` | `exec($prepRes)` |
| **Post-processing** | `post(shared, prep_res, exec_res)` | `post(shared, prepRes, execRes)` | `post(shared, prepRes, execRes)` | `post(shared, prep_res, exec_res)` | `Post(shared, prepRes, execRes)` | `post(&shared, prep_res, exec_res)` | `post($shared, $prepRes, $execRes)` |
| **Return Type** | `str \| None` (action) | `string \| null` | `String` (optional) | `std::optional<string>` | `*string` (pointer) | `Option<String>` | `?string` |

**Sources:** [cookbook/pocketflow_demo.ipynb:96-127]()

### Shared Store Implementation

The **shared store** (heap-like global state) is implemented using native dictionary/map types [cookbook/pocketflow_demo.ipynb:101-125]():

| Language | Type | Example Declaration |
|----------|------|---------------------|
| **Python** | `dict` | `shared = {}` |
| **TypeScript** | `Record<string, any>` | `const shared: Record<string, any> = {};` |
| **Java** | `Map<String, Object>` | `Map<String, Object> shared = new HashMap<>();` |
| **C++** | `std::unordered_map<std::string, std::any>` | `std::unordered_map<std::string, std::any> shared;` |
| **Go** | `map[string]interface{}` | `shared := make(map[string]interface{})` |
| **Rust** | `HashMap<String, Box<dyn Any>>` | `let mut shared = HashMap::new();` |
| **PHP** | `array` | `$shared = [];` |

**Sources:** [cookbook/pocketflow_demo.ipynb:101-125]()

## Language-Specific Implementation Details

While maintaining design consistency, each port adapts to language-specific idioms and constraints:

### Type System Adaptations

```mermaid
graph TB
    subgraph "Dynamic_Typing_Languages"
        Py["Python<br/>duck typing<br/>runtime type hints"]
        PHP["PHP<br/>loose typing<br/>optional type declarations"]
    end
    
    subgraph "Static_Typing_-_Nominal"
        Java["Java<br/>explicit interfaces<br/>generics with type erasure"]
        CPP["C++<br/>templates<br/>compile-time polymorphism"]
    end
    
    subgraph "Static_Typing_-_Structural"
        TS["TypeScript<br/>structural interfaces<br/>generics"]
        Go["Go<br/>structural interfaces<br/>no generics (pre-1.18)"]
    end
    
    subgraph "Static_Typing_-_Ownership"
        Rust["Rust<br/>ownership system<br/>lifetime annotations"]
    end
    
    BaseAbs["BaseNode Abstraction<br/>prep/exec/post lifecycle"]
    
    BaseAbs -. "adapts to" .-> Py
    BaseAbs -. "adapts to" .-> PHP
    BaseAbs -. "adapts to" .-> Java
    BaseAbs -. "adapts to" .-> CPP
    BaseAbs -. "adapts to" .-> TS
    BaseAbs -. "adapts to" .-> Go
    BaseAbs -. "adapts to" .-> Rust
```

**Figure 3: Type System Adaptations Across Language Ports**

### Async/Await Support

Languages with native async support implement `AsyncNode` and `AsyncFlow` [README.md:19-19]():

| Language | Async Mechanism | AsyncNode Support |
|----------|----------------|-------------------|
| **Python** | `async`/`await` + `asyncio` | ✅ Full (`AsyncNode`, `AsyncFlow`) |
| **TypeScript** | `async`/`await` + `Promise` | ✅ Full (`AsyncNode`, `AsyncFlow`) |
| **Java** | `CompletableFuture` | ✅ Full (via futures) |
| **C++** | `std::async`, `std::future` | ✅ Partial (C++11/14/17) |
| **Go** | Goroutines + channels | ✅ Native (different paradigm) |
| **Rust** | `async`/`await` + `tokio` | ✅ Full (`AsyncNode`, `AsyncFlow`) |
| **PHP** | Generators, `ReactPHP` | ⚠️ Limited (library-dependent) |

### Memory Management Patterns

Different languages handle the shared store with varying memory semantics:

```mermaid
graph LR
    subgraph "Garbage_Collected"
        GC_Langs["Python<br/>TypeScript<br/>Java<br/>PHP<br/>Go"]
        GC_Pattern["Automatic cleanup<br/>Reference counting<br/>No explicit deallocation"]
        GC_Langs --> GC_Pattern
    end
    
    subgraph "Manual_RAII"
        Manual_Langs["C++"]
        Manual_Pattern["Smart pointers<br/>std::shared_ptr<br/>RAII destructors"]
        Manual_Langs --> Manual_Pattern
    end
    
    subgraph "Ownership_System"
        Ownership_Lang["Rust"]
        Ownership_Pattern["Borrow checker<br/>Lifetime annotations<br/>Arc<Mutex<T>> for shared"]
        Ownership_Lang --> Ownership_Pattern
    end
    
    SharedStore["Shared Store<br/>Dictionary/Map"]
    
    GC_Pattern -. "manages" .-> SharedStore
    Manual_Pattern -. "manages" .-> SharedStore
    Ownership_Pattern -. "manages" .-> SharedStore
```

**Figure 4: Memory Management Strategies for Shared Store**

**Sources:** [cookbook/pocketflow_demo.ipynb:101-125]()

## Design Pattern Consistency

The fundamental design patterns documented in the Python implementation translate directly to all language ports [README.md:19-19]():

### Pattern Availability Matrix

| Pattern | Python | TypeScript | Java | C++ | Go | Rust | PHP |
|---------|--------|------------|------|-----|----|----|-----|
| **Agent** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Workflow** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **RAG** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Map-Reduce** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Multi-Agent** | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ | ⚠️ |
| **Streaming** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ |

**Legend:** ✅ Full support, ⚠️ Partial/Library-dependent

Each port maintains example implementations demonstrating that the same architectural patterns work identically across languages, validating the universality of the Graph + Shared Store abstraction [README.md:57-61]().

**Sources:** [README.md:19-19](), [README.md:57-61]()

## Why Portability Matters

### Minimal Core Enables Cross-Language Adoption

The ability to port PocketFlow to six additional languages demonstrates a key architectural principle:

```mermaid
graph TB
    subgraph "Bloated_Frameworks"
        Heavy["LangChain: 405K lines<br/>CrewAI: 18K lines<br/>LangGraph: 37K lines"]
        Problem["Problem:<br/>- Language-specific idioms<br/>- Vendor integrations<br/>- Complex dependencies"]
        Heavy --> Problem
    end
    
    subgraph "PocketFlow_Approach"
        Minimal["PocketFlow: ~100 lines"]
        Benefit["Benefit:<br/>- Universal abstractions<br/>- No vendor code<br/>- Portable to any language"]
        Minimal --> Benefit
    end
    
    Problem -. "vs." .-> Benefit
    
    Benefit --> TS_Port["TypeScript Port"]
    Benefit --> Java_Port["Java Port"]
    Benefit --> CPP_Port["C++ Port"]
    Benefit --> Go_Port["Go Port"]
    Benefit --> Rust_Port["Rust Port"]
    Benefit --> PHP_Port["PHP Port"]
```

**Figure 5: Portability Enabled by Minimalism**

**Sources:** [README.md:37-44]()

### Ecosystem-Specific Benefits

Each language port enables PocketFlow adoption in different ecosystems:

| Port | Ecosystem Benefit |
|------|------------------|
| **TypeScript** | Frontend/fullstack JavaScript developers, Next.js/React apps, Node.js backends |
| **Java** | Enterprise applications, Spring Boot integration, Android development |
| **C++** | High-performance systems, embedded devices, real-time applications |
| **Go** | Cloud infrastructure, microservices, concurrent systems |
| **Rust** | Systems programming, WebAssembly, safety-critical applications |
| **PHP** | WordPress plugins, Laravel apps, legacy web application modernization |

### Zero Dependencies Across All Ports

A critical design goal maintained across all language ports [README.md:17-17]():

| Port | Core Dependencies | Optional Dependencies |
|------|------------------|----------------------|
| **Python** | None (stdlib only) | LLM clients (user-provided) |
| **TypeScript** | None (Node.js stdlib) | LLM SDKs (user-installed) |
| **Java** | None (JDK stdlib) | HTTP clients (user-choice) |
| **C++** | None (STL only) | HTTP libs (user-integrated) |
| **Go** | None (stdlib) | External APIs (user-implemented) |
| **Rust** | Minimal (serde?) | LLM crates (user-selected) |
| **PHP** | None (PHP stdlib) | Guzzle/cURL (user-added) |

This zero-dependency philosophy ensures that each port remains **56KB-200KB** in size rather than the **26MB-198MB** typical of vendor-integrated frameworks [README.md:37-44]().

**Sources:** [README.md:17-17](), [README.md:37-44]()

## Usage Across Languages

### Installation Comparison

| Language | Installation Method |
|----------|-------------------|
| **Python** | `pip install pocketflow` [README.md:24-24]() or copy `pocketflow/__init__.py` |
| **TypeScript** | `npm install pocketflow-ts` or copy source |
| **Java** | Maven/Gradle dependency or copy classes |
| **C++** | Copy header files (header-only library) |
| **Go** | `go get github.com/The-Pocket/PocketFlow-Go` |
| **Rust** | `cargo add pocketflow` or copy |
| **PHP** | Composer or copy PHP files |

**Sources:** [README.md:24-24]()

### Example: Simple Chat Flow Across Languages

The same conceptual flow in different languages demonstrates design consistency:

**Python:**
```python
# Based on core abstractions
class ChatNode(Node):
    def prep(self, shared): return shared.get("user_input")
    def exec(self, user_input): return call_llm(user_input)
    def post(self, shared, prep_res, exec_res): 
        shared["response"] = exec_res

flow = Flow(start=ChatNode())
```

**TypeScript:**
```typescript
// Equivalent structure
class ChatNode extends Node {
    prep(shared: Record<string, any>): any { return shared.user_input; }
    exec(userInput: string): string { return callLLM(userInput); }
    post(shared: Record<string, any>, prepRes: any, execRes: string) {
        shared.response = execRes;
    }
}

const flow = new Flow({ start: new ChatNode() });
```

The **structural similarity** across languages validates that the abstractions are truly language-agnostic [README.md:50-54]().

**Sources:** [README.md:50-54](), [cookbook/pocketflow_demo.ipynb:88-130]()

## Contributing to Language Ports

### Port Development Guidelines

When contributing to existing ports or creating new ones:

1. **Maintain the 100-200 line core limit** [README.md:15-15]()
2. **Zero external dependencies** in the core [README.md:17-17]()
3. **Implement the core classes**: `BaseNode`, `Node`, `Flow`, `AsyncNode`, `BatchNode`
4. **Preserve the three-phase lifecycle**: `prep()` → `exec()` → `post()` [cookbook/pocketflow_demo.ipynb:88-130]()
5. **Support action-based routing** with string/null returns
6. **Include comprehensive tests** for core functionality

### Example Repository Structure

```
PocketFlow-{Language}/
├── src/
│   ├── BaseNode.{ext}
│   ├── Node.{ext}
│   ├── Flow.{ext}
│   ├── AsyncNode.{ext}
│   └── BatchNode.{ext}
├── examples/
│   ├── agent/
│   ├── workflow/
│   └── rag/
├── tests/
│   └── core_tests.{ext}
└── README.md
```

**Sources:** [README.md:15-17](), [cookbook/pocketflow_demo.ipynb:88-130]()

## Cross-Language Development Benefits

### Polyglot LLM Applications

The cross-language ecosystem enables:

1. **Microservice architectures**: Python for ML pipelines, Go for API gateways, Rust for performance-critical components.
2. **Gradual migration**: Start in Python, migrate performance-critical flows to C++/Rust.
3. **Ecosystem integration**: Use TypeScript for web UIs, Java for enterprise backends.
4. **Skill leverage**: Teams can use familiar languages while sharing architectural patterns.

### Unified Learning Resources

Documentation and design patterns documented for Python apply to all ports:

```mermaid
graph TB
    Docs["PocketFlow Documentation<br/>Design Patterns<br/>Agentic Coding"]
    
    Docs -. "applies to" .-> PyDev["Python Developers"]
    Docs -. "applies to" .-> TSDev["TypeScript Developers"]
    Docs -. "applies to" .-> JavaDev["Java Developers"]
    Docs -. "applies to" .-> CppDev["C++ Developers"]
    Docs -. "applies to" .-> GoDev["Go Developers"]
    Docs -. "applies to" .-> RustDev["Rust Developers"]
    Docs -. "applies to" .-> PHPDev["PHP Developers"]
    
    PyDev --> Apps["LLM Applications"]
    TSDev --> Apps
    JavaDev --> Apps
    CppDev --> Apps
    GoDev --> Apps
    RustDev --> Apps
    PHPDev --> Apps
```

**Figure 6: Unified Documentation Across Language Ecosystems**

**Sources:** [README.md:15-27](), [README.md:57-61]()

---

# Page: Core Abstractions

# Core Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



This document covers the three fundamental building blocks that comprise PocketFlow's 100-line architecture: **Node**, **Flow**, and **Shared Store**. These abstractions provide the foundation for implementing AI workflows including agents, RAG systems, and multi-step processing pipelines.

## The Three Core Abstractions

PocketFlow models AI workflows as a **Graph + Shared Store** architecture where:

- **Node**: Encapsulates individual processing steps with a standardized `prep->exec->post` lifecycle.
- **Flow**: Orchestrates Node execution through action-based transitions.
- **Shared Store**: Enables inter-node communication via a global data structure (typically a Python dictionary).

### Core Architecture Overview

```mermaid
graph TB
    subgraph "Core Architecture"
        Node["Node [pocketflow/__init__.py:26]"]
        Flow["Flow [pocketflow/__init__.py:39]"]
        SharedStore["Shared Store (shared: dict)"]
    end
    
    subgraph "Node Lifecycle [pocketflow/__init__.py:9-11]"
        prep["prep(shared)"]
        exec["exec(prep_res)"]
        post["post(shared, prep_res, exec_res)"]
        
        prep --> exec
        exec --> post
    end
    
    subgraph "Flow Control [pocketflow/__init__.py:42-49]"
        Action["Action strings from post()"]
        Transition["Transitions (>> and - operators)"]
        
        Action --> Transition
    end
    
    Flow --> Node
    Node --> SharedStore
    post --> Action
    Flow --> Transition
```

**Sources:** [pocketflow/__init__.py:3-20](), [pocketflow/__init__.py:26-34](), [pocketflow/__init__.py:39-51]()

## Node: The Basic Processing Unit

The `Node` class implements a three-phase execution model that separates data access, computation, and result storage. This design enforces separation of concerns and enables robust error handling.

### Node Lifecycle

| Phase | Method | Purpose | Access to Shared Store |
|-------|--------|---------|------------------------|
| **Preparation** | `prep(shared)` | Read and preprocess data | ✅ Read access |
| **Execution** | `exec(prep_res)` | Execute compute logic | ❌ No access (idempotent) |
| **Post-processing** | `post(shared, prep_res, exec_res)` | Write results, determine next action | ✅ Write access |

For details, see [Node Lifecycle and Execution](#2.2).

### Error Handling and Retries

The `Node` class includes built-in retry mechanisms for the `exec()` phase:

- `max_retries`: Maximum execution attempts (default: 1) [pocketflow/__init__.py:27]()
- `wait`: Seconds to wait between retries [pocketflow/__init__.py:34]()
- `exec_fallback()`: Graceful error handling after all retries exhausted [pocketflow/__init__.py:28]()

**Sources:** [pocketflow/__init__.py:26-35](), [tests/test_flow_basic.py:15-52]()

## Flow: Node Orchestration Engine

The `Flow` class manages Node execution sequences through action-based transitions. Flows are themselves Nodes, enabling composition and nesting.

### Action-Based Transitions

Flows use string actions returned by Node `post()` methods to determine execution paths:

| Transition Type | Syntax | Description |
|----------------|--------|-------------|
| **Default** | `node_a >> node_b` | Execute `node_b` when `node_a.post()` returns `None` or `"default"` [pocketflow/__init__.py:17]() |
| **Conditional** | `node_a - "action" >> node_b` | Execute `node_b` when `node_a.post()` returns `"action"` [pocketflow/__init__.py:18-24]() |

### Flow Execution Model

The `Flow._orch` method iterates through nodes, calling `_run()` on each and using the return value to look up the next node in the `successors` dictionary [pocketflow/__init__.py:46-49]().

For details, see [Flow Orchestration and Routing](#2.3).

**Sources:** [pocketflow/__init__.py:39-51](), [tests/test_flow_basic.py:63-164]()

## Shared Store: Inter-Node Communication

The Shared Store is the primary communication mechanism between Nodes, implemented as a global dictionary passed to all Node methods during the `_run` sequence [pocketflow/__init__.py:13]().

### Data Access Patterns

- **`prep(shared)`**: Nodes read from `shared` to prepare inputs for `exec`.
- **`post(shared, ...)`**: Nodes write results back to `shared`.

**Sources:** [pocketflow/__init__.py:9-11](), [tests/test_flow_basic.py:67-102]()

## Specialized Processing Models

### Batch Processing
- **BatchNode**: Processes collections where `_exec()` iterates over items [pocketflow/__init__.py:36-37]().
- **BatchFlow**: Runs a Flow multiple times with different parameter sets derived from `prep()` [pocketflow/__init__.py:53-57]().

For details, see [Batch Processing](#2.4).

### Asynchronous Processing
- **AsyncNode**: Implements `prep_async()`, `exec_async()`, and `post_async()` [pocketflow/__init__.py:59-74]().
- **AsyncParallelBatchNode**: Processes collections concurrently using `asyncio.gather()` [pocketflow/__init__.py:79-80]().

For details, see [Async and Parallel Execution](#2.5).

## Code Entity Mapping

The following diagram maps conceptual abstractions to concrete code entities:

```mermaid
graph TB
    subgraph "Core Classes [pocketflow/__init__.py]"
        BaseNode_class["BaseNode [line 3]"]
        Node_class["Node [line 26]"] 
        Flow_class["Flow [line 39]"]
        BatchNode_class["BatchNode [line 36]"]
        AsyncNode_class["AsyncNode [line 59]"]
        BatchFlow_class["BatchFlow [line 53]"]
    end
    
    subgraph "Execution Methods"
        prep_method["prep(shared) [line 9]"]
        exec_method["exec(prep_res) [line 10]"]
        post_method["post(shared, prep_res, exec_res) [line 11]"]
        run_method["run(shared) [line 14]"]
        orch_method["_orch(shared, params) [line 46]"]
    end
    
    subgraph "State & Routing"
        successors_dict["successors: dict [line 4]"]
        params_dict["params: dict [line 4]"]
        rshift_op["__rshift__ (>>) [line 17]"]
        sub_op["__sub__ (-) [line 18]"]
    end
    
    BaseNode_class --> Node_class
    BaseNode_class --> Flow_class
    Node_class --> BatchNode_class
    Node_class --> AsyncNode_class
    Flow_class --> BatchFlow_class
    
    BaseNode_class --> prep_method
    BaseNode_class --> exec_method  
    BaseNode_class --> post_method
    BaseNode_class --> run_method
    Flow_class --> orch_method
    
    BaseNode_class --> successors_dict
    BaseNode_class --> params_dict
    BaseNode_class --> rshift_op
    BaseNode_class --> sub_op
```

**Sources:** [pocketflow/__init__.py:3-100](), [pocketflow/__init__.pyi:14-97]()

---

# Page: Graph and Shared Store Model

# Graph and Shared Store Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [docs/core_abstraction/async.md](docs/core_abstraction/async.md)
- [docs/core_abstraction/communication.md](docs/core_abstraction/communication.md)
- [docs/core_abstraction/flow.md](docs/core_abstraction/flow.md)
- [docs/core_abstraction/parallel.md](docs/core_abstraction/parallel.md)
- [docs/guide.md](docs/guide.md)
- [docs/index.md](docs/index.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)

</details>



## Purpose and Scope

This document explains PocketFlow's fundamental philosophical foundation: the **Graph + Shared Store** model. This mental model underpins all abstractions in the framework and distinguishes PocketFlow from alternative LLM orchestration approaches by separating compute logic from data schema. [docs/index.md:22-26](), [docs/core_abstraction/communication.md:18-19]()

This page covers:
- The **Graph abstraction** for modeling workflows as directed graphs.
- The **Shared Store abstraction** for node communication via shared state.
- The **Params abstraction** for task identification and batching.
- How these concepts interact during execution.

---

## The Graph Abstraction

PocketFlow models LLM workflows as **directed graphs** where:
- **Nodes** represent execution units that perform tasks (LLM calls, data processing, etc.). [docs/index.md:24]()
- **Actions** (labeled edges) determine routing between nodes. [docs/index.md:25]()
- **Flows** orchestrate graph traversal based on returned actions. [docs/core_abstraction/flow.md:10-11]()

### Graph Components

```mermaid
graph LR
    subgraph "Code Entity Space"
        Node1["Node A<br/>(BaseNode)"]
        Node2["Node B<br/>(BaseNode)"]
        Node3["Node C<br/>(BaseNode)"]
        FlowObj["Flow<br/>(orchestrator)"]
    end
    
    subgraph "Action Routing"
        Action1["'default'"]
        Action2["'error'"]
        Action3["'retry'"]
    end
    
    Node1 -->|"post() returns"| Action1
    Node1 -->|"post() returns"| Action2
    Node2 -->|"post() returns"| Action3
    
    Action1 -.->|"routes to"| Node2
    Action2 -.->|"routes to"| Node3
    Action3 -.->|"routes to"| Node2
    
    FlowObj -.->|"flow.run(shared)"| Node1
```
Sources: [docs/index.md:22-26](), [docs/core_abstraction/flow.md:10-25]()

### Actions as Labeled Edges

Actions are string identifiers returned by a Node's `post()` method. [docs/core_abstraction/flow.md:14-16](). The `Flow` uses these to determine the successor. PocketFlow provides a concise syntax for defining these transitions:

| Syntax | Meaning | Source |
|:-------|:--------|:-------|
| `node_a >> node_b` | If `node_a` returns `"default"`, go to `node_b`. | [docs/core_abstraction/flow.md:18-19]() |
| `node_a - "err" >> node_c` | If `node_a` returns `"err"`, go to `node_c`. | [docs/core_abstraction/flow.md:22-23]() |
| `node_a >> node_a` | Self-loop (retry logic). | [docs/core_abstraction/flow.md:25]() |

---

## The Shared Store Abstraction

The **Shared Store** is the primary communication mechanism in PocketFlow. It is typically an in-memory dictionary passed to every node in a flow. [docs/core_abstraction/communication.md:12-16]()

### Heap-like Global State

The Shared Store behaves like a **heap**:
- **Global Scope**: All nodes in a flow (and nested flows) access the same structure. [docs/core_abstraction/communication.md:14]()
- **Persistence**: Data written by `Node A` is available for `Node B` to read. [docs/core_abstraction/communication.md:43-63]()
- **Separation**: It separates the *Data Schema* from the *Compute Logic*. [docs/core_abstraction/communication.md:18-19]()

```mermaid
graph TB
    subgraph "Shared Store Interaction"
        Shared["shared = {<br/>  'data': '...',<br/>  'summary': '...'<br/>}"]
    end

    subgraph "Node: LoadData"
        PostA["post(shared, ...)<br/>shared['data'] = 'text'"]
    end

    subgraph "Node: Summarize"
        PrepB["prep(shared)<br/>return shared['data']"]
        PostB["post(shared, ...)<br/>shared['summary'] = res"]
    end

    PostA -.->|"Write"| Shared
    Shared -.->|"Read"| PrepB
    PostB -.->|"Write"| Shared
```
Sources: [docs/core_abstraction/communication.md:29-78]()

---

## Params: The "Stack" Counterpart

While the Shared Store is global, **Params** are local, ephemeral dictionaries used as task identifiers, primarily in `Batch` operations. [docs/core_abstraction/communication.md:21-25]()

| Feature | Shared Store | Params |
|:---|:---|:---|
| **Metaphor** | Heap (Shared) | Stack (Assigned by caller) |
| **Mutability** | Mutable | Immutable during a Node's run cycle |
| **Primary Use** | Global results, context, state | Identifiers (IDs, filenames) |
| **Scope** | Global to the Flow | Local to the Node/Iteration |

Sources: [docs/core_abstraction/communication.md:25-26](), [docs/core_abstraction/communication.md:80-86]()

---

## Execution Lifecycle

The interaction between the Graph (Flow) and the Store (Data) follows a strict lifecycle within the `flow.run(shared)` call. [docs/core_abstraction/flow.md:29-30]()

```mermaid
flowchart TD
    Start["flow.run(shared)"] --> NodeRun["node.run(shared)"]
    
    subgraph "Node Internal (Code Entity Space)"
        Prep["prep(shared) -> prep_res"]
        Exec["exec(prep_res) -> exec_res"]
        Post["post(shared, prep_res, exec_res) -> action"]
        Prep --> Exec --> Post
    end

    NodeRun --> ActionDecide{"Action?"}
    ActionDecide -->|"Action found in Graph"| NextNode["Set current_node = successor"]
    NextNode --> NodeRun
    ActionDecide -->|"No successor"| End["Return shared"]
```
Sources: [docs/core_abstraction/flow.md:29-44](), [docs/core_abstraction/communication.md:43-63]()

### Key Code Entities and Functions

| Concept | Code Entity | Role |
|:---|:---|:---|
| **Graph Orchestrator** | `Flow` | Manages node transitions and state passing. [docs/core_abstraction/flow.md:10]() |
| **Compute Unit** | `Node` | Implements `prep`, `exec`, and `post`. [docs/index.md:24]() |
| **State Container** | `shared` | A `dict` passed to `flow.run()`. [docs/core_abstraction/communication.md:14]() |
| **Local Config** | `self.params` | Set via `set_params()` before execution. [docs/core_abstraction/communication.md:83-85]() |

---

## Design Rationale: Separation of Concerns

PocketFlow's architecture is built on the belief that hardcoding vendor-specific APIs or complex data-passing schemas into the framework is a "bad practice." [docs/index.md:62-65]()

1. **Decoupled Data**: By using a Shared Store, Nodes do not need to know about the internal structure of other nodes; they only need to agree on a data contract (the keys in the `shared` dict). [docs/guide.md:94-95]()
2. **Control Flow Flexibility**: The Action-based graph allows for complex patterns like **Multi-Agent** coordination or **Map-Reduce** without changing the core Node abstraction. [docs/index.md:35-48]()
3. **Agentic-Coding Friendly**: The separation makes it intuitive for AI agents to implement individual Nodes or Utilities once a human has designed the high-level Flow and Data Schema. [docs/guide.md:11-25]()

Sources: [docs/index.md:62-65](), [docs/guide.md:11-25](), [docs/core_abstraction/communication.md:18-19]()

---

# Page: Node Lifecycle and Execution

# Node Lifecycle and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)
- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_fall_back.py](tests/test_fall_back.py)

</details>



This page documents the Node execution lifecycle, retry mechanisms, fallback handling, and execution patterns in PocketFlow. Every Node follows a standardized three-phase pattern (`prep` → `exec` → `post`) that enforces separation of concerns between data access, computation, and result handling.

For Flow orchestration, see page 2.3. For batch processing execution patterns, see page 2.4. For async execution, see page 2.5. For communication mechanisms (Shared Store and Params), see page 2.1.

## Three-Phase Execution Pattern

Every Node execution follows the lifecycle: `prep(shared)` → `exec(prep_res)` → `post(shared, prep_res, exec_res)`. This pattern enforces separation of concerns by isolating data access from computation logic.

```mermaid
flowchart LR
    start["BaseNode._run(shared)"] --> prep["prep(shared)"]
    prep --> prep_res["prep_res"]
    prep_res --> exec["_exec(prep_res)"]
    exec --> exec_res["exec_res"]
    exec_res --> post["post(shared, prep_res, exec_res)"]
    post --> action["return action"]
```

**Node Execution Flow in `BaseNode._run()`**

Sources: [pocketflow/__init__.py:13-13](), [docs/core_abstraction/node.md:10-37]()

### Lifecycle Phase Details

| Phase | Method Signature | Purpose | Shared Store Access | Returns |
|-------|-----------------|---------|---------------------|---------|
| **Preparation** | `prep(shared)` | Read and preprocess data from shared store | Read-only | `prep_res` (any type) |
| **Execution** | `exec(prep_res)` | Execute core computation logic (LLM calls, APIs) | **None** - No shared access | `exec_res` (any type) |
| **Post-processing** | `post(shared, prep_res, exec_res)` | Write results to shared store, decide next action | Read-write | `action` (str or None) |

**Important**: The `exec()` method should not access the shared store to ensure idempotency for retry logic. All shared store operations must occur in `prep()` or `post()`.

Sources: [docs/core_abstraction/node.md:16-33](), [pocketflow/__init__.py:9-11]()

### Core Node Class Hierarchy

```mermaid
classDiagram
    class BaseNode {
        +params dict
        +successors dict
        +prep(shared)
        +exec(prep_res)
        +post(shared, prep_res, exec_res)
        +_exec(prep_res)
        +_run(shared) action
        +run(shared) action
    }
    
    class Node {
        +max_retries int
        +wait int
        +cur_retry int
        +exec_fallback(prep_res, exc)
        +_exec(prep_res) exec_res
    }
    
    class AsyncNode {
        +prep_async(shared)
        +exec_async(prep_res)
        +exec_fallback_async(prep_res, exc)
        +post_async(shared, prep_res, exec_res)
        +_exec(prep_res) async
        +_run_async(shared) async
        +run_async(shared) async
    }
    
    class BatchNode {
        +_exec(items list) list
    }
    
    class AsyncBatchNode {
        +_exec(items list) async list
    }
    
    class AsyncParallelBatchNode {
        +_exec(items list) async list
    }
    
    BaseNode <|-- Node
    Node <|-- AsyncNode
    Node <|-- BatchNode
    AsyncNode <|-- AsyncBatchNode
    BatchNode <|-- AsyncBatchNode
    AsyncBatchNode <|-- AsyncParallelBatchNode
```

**Node Class Hierarchy in `pocketflow/__init__.py`**

The `BaseNode` class defines the core lifecycle interface. `Node` adds retry logic. `AsyncNode` provides async variants of lifecycle methods. `BatchNode` processes iterables. Multiple inheritance combines capabilities (e.g., `AsyncBatchNode`).

Sources: [pocketflow/__init__.py:3-80](), [pocketflow/__init__.pyi:14-83]()

## Retry Mechanism and Error Handling

The `Node` class implements automatic retry logic for the `exec()` method. When `exec()` raises an exception, the Node retries up to `max_retries` times with an optional `wait` period between attempts.

### Retry Configuration Parameters

```python
# Node instantiation with retry configuration
my_node = SummarizeFile(max_retries=3, wait=10)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_retries` | int | 1 | Maximum number of execution attempts (1 = no retry) |
| `wait` | int/float | 0 | Seconds to wait between retry attempts |
| `cur_retry` | int | 0 | Current retry attempt counter (0-based, read-only) |

Sources: [pocketflow/__init__.py:27-27](), [docs/core_abstraction/node.md:39-50]()

### Retry and Fallback Execution Flow

```mermaid
flowchart TD
    start["Node._exec(prep_res)"] --> loop_start["for self.cur_retry in range(self.max_retries)"]
    loop_start --> try_exec["try: self.exec(prep_res)"]
    try_exec --> success{"Exception?"}
    success -->|"No"| return_result["return exec_res"]
    success -->|"Yes"| check_last{"self.cur_retry == self.max_retries-1?"}
    check_last -->|"Yes"| fallback["return self.exec_fallback(prep_res, e)"]
    check_last -->|"No"| check_wait{"self.wait > 0?"}
    check_wait -->|"Yes"| sleep["time.sleep(self.wait)"]
    check_wait -->|"No"| loop_start
    sleep --> loop_start
```

**Retry Logic in `Node._exec()` Method**

The retry loop is implemented in `Node._exec`. For `AsyncNode`, the same pattern uses `asyncio.sleep()` instead of `time.sleep()`.

Sources: [pocketflow/__init__.py:29-34](), [pocketflow/__init__.py:64-69](), [docs/core_abstraction/node.md:51-63]()

### Graceful Fallback Handling

The `exec_fallback(prep_res, exc)` method is called when all retry attempts fail. By default, it re-raises the exception. Override it to provide graceful degradation:

```python
class SummarizeFile(Node):
    def exec_fallback(self, prep_res, exc):
        # Return fallback value instead of crashing
        return "Error: Could not process request"
```

The fallback result becomes the `exec_res` passed to `post()`. For async nodes, override `exec_fallback_async(prep_res, exc)` instead.

Sources: [pocketflow/__init__.py:28-28](), [pocketflow/__init__.py:62-62](), [docs/core_abstraction/node.md:66-75](), [tests/test_fall_back.py:26-27]()

## Execution Variants

PocketFlow provides specialized Node classes that modify the execution behavior for different use cases.

### AsyncNode: Asynchronous Lifecycle

`AsyncNode` replaces synchronous lifecycle methods with async variants. Calling `run()` on an `AsyncNode` raises `RuntimeError("Use run_async.")`.

```mermaid
flowchart LR
    start["AsyncNode._run_async(shared)"] --> prep["await prep_async(shared)"]
    prep --> exec["await _exec(prep_res)"]
    exec --> post["await post_async(shared, prep_res, exec_res)"]
    post --> action["return action"]
```

**AsyncNode Async Lifecycle Flow**

| Method | Replaces | Purpose |
|--------|----------|---------|
| `prep_async(shared)` | `prep()` | Async file I/O, DB queries, API fetching |
| `exec_async(prep_res)` | `exec()` | Async LLM calls, external service requests |
| `exec_fallback_async(prep_res, exc)` | `exec_fallback()` | Async fallback handling |
| `post_async(shared, prep_res, exec_res)` | `post()` | Async state updates, coordination |

Sources: [pocketflow/__init__.py:59-74](), [pocketflow/__init__.pyi:66-76]()

### BatchNode: Iterable Processing

`BatchNode` modifies `_exec()` to process iterables. The `prep()` method returns an iterable, and `exec()` is invoked once per item. Results are collected into a list passed to `post()`.

```mermaid
flowchart TD
    start["BatchNode._exec(items)"] --> iterate["for i in (items or [])"]
    iterate --> exec_item["super(BatchNode,self)._exec(i)"]
    exec_item --> collect["collect to list"]
    collect --> more{"More items?"}
    more -->|"Yes"| iterate
    more -->|"No"| return_list["return list"]
```

**BatchNode Iterable Processing in `_exec()`**

| Method Signature | Behavior Change |
|-----------------|-----------------|
| `prep(shared)` → iterable | Must return list or iterable |
| `exec(item)` | Called once per item (retry logic applies per item) |
| `post(shared, prep_res, exec_res_list)` | Receives **list** of all `exec()` results |

Sources: [pocketflow/__init__.py:36-37](), [docs/design_pattern/rag.md:28-50](), [docs/design_pattern/mapreduce.md:25-36]()

## Node Execution Context

Nodes access execution context through the shared store (passed as argument) and params (instance attribute).

### Shared Store: Data Pipeline

The shared store is passed to `prep()` and `post()` but **not** to `exec()`. This enforces isolation of side effects from computation.

```mermaid
flowchart LR
    shared["shared (Dict)"] --> prep["prep(shared)"]
    prep --> prep_res["prep_res"]
    prep_res --> exec["exec(prep_res)"]
    exec --> exec_res["exec_res"]
    exec_res --> post["post(shared, prep_res, exec_res)"]
    post --> shared_write["Write to shared"]
```

Sources: [pocketflow/__init__.py:9-11](), [docs/core_abstraction/node.md:16-33]()

### Params: Task Configuration

Nodes access `self.params` dictionary for static or flow-injected parameters. Params are set via `set_params(params)`.

```python
class AgentNode(AsyncNode):
    async def prep_async(self, _):
        message_queue = self.params["messages"] # Access params
        message = await message_queue.get()
        return message
```

Sources: [pocketflow/__init__.py:4-5](), [docs/design_pattern/multi_agent.md:22-27]()

## Action Return Values

The `post()` method returns an action string that determines flow routing. If `post()` returns `None`, the action defaults to `"default"` during flow orchestration.

| Post Return | Resulting Action | Flow Behavior |
|------------|------------------|---------------|
| `None` | `"default"` | Follow `>>` or `"default"` transition |
| `"search"` | `"search"` | Follow `- "search" >>` transition |
| `"answer"` | `"answer"` | Follow `- "answer" >>` transition |

Sources: [pocketflow/__init__.py:11-11](), [docs/design_pattern/agent.md:108-111](), [pocketflow/__init__.py:43-45]()

## Implementation Examples

### Search Agent Node (Dynamic Action)

```python
class DecideAction(Node):
    def prep(self, shared):
        return shared["query"], shared.get("context", "")
        
    def exec(self, inputs):
        # LLM logic to decide search vs answer
        return {"action": "search", "search_term": "PocketFlow wiki"}

    def post(self, shared, prep_res, exec_res):
        if exec_res["action"] == "search":
            shared["search_term"] = exec_res["search_term"]
        return exec_res["action"] # Returns "search" or "answer"
```

Sources: [docs/design_pattern/agent.md:77-111]()

### Batch Document Chunking

```python
class ChunkDocs(BatchNode):
    def prep(self, shared):
        return shared["files"] # List of file paths

    def exec(self, filepath):
        # Read and chunk one file
        return ["chunk1", "chunk2"]
    
    def post(self, shared, prep_res, exec_res_list):
        # exec_res_list is list of lists
        shared["all_chunks"] = [c for sub in exec_res_list for c in sub]
```

Sources: [docs/design_pattern/rag.md:28-50]()

---

# Page: Flow Orchestration and Routing

# Flow Orchestration and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



This page documents how `Flow` classes orchestrate `Node` execution through action-based routing. It covers the orchestration loop, transition operators (`>>` and `-`), routing resolution, and flow composition patterns. For information about the Node lifecycle that Flows orchestrate, see [Node Lifecycle and Execution](2.2). For batch and parallel flow variations, see [Batch Processing](2.4) and [Async and Parallel Execution](2.5).

## Flow Classes Overview

Flow classes inherit from `BaseNode` and orchestrate the execution of connected nodes by managing transitions based on actions returned from node `post()` methods.

### Flow Class Hierarchy

The hierarchy follows a mixin-style architecture where base orchestration logic is extended for async and batch capabilities.

Title: Flow Class Hierarchy
```mermaid
graph TB
    BaseNode["BaseNode<br/>[pocketflow/__init__.py:3-21]"]
    Flow["Flow<br/>[pocketflow/__init__.py:39-52]<br/>Orchestrates node graph execution"]
    AsyncFlow["AsyncFlow<br/>[pocketflow/__init__.py:82-89]<br/>Async orchestration with AsyncNode support"]
    BatchFlow["BatchFlow<br/>[pocketflow/__init__.py:53-57]<br/>Batches parameters across iterations"]
    AsyncBatchFlow["AsyncBatchFlow<br/>[pocketflow/__init__.py:90-94]<br/>= AsyncFlow + BatchFlow"]
    AsyncParallelBatchFlow["AsyncParallelBatchFlow<br/>[pocketflow/__init__.py:96-100]<br/>Parallel batch orchestration"]
    
    BaseNode --> Flow
    Flow --> AsyncFlow
    Flow --> BatchFlow
    BatchFlow --> AsyncBatchFlow
    AsyncFlow --> AsyncBatchFlow
    AsyncBatchFlow --> AsyncParallelBatchFlow
```

**Flow Initialization Methods:**

| Method | Code Reference | Purpose |
|--------|---------------|---------|
| `Flow(start=node)` | [pocketflow/__init__.py:40]() | Constructor with optional start node |
| `Flow().start(node)` | [pocketflow/__init__.py:41]() | Set start node after construction |

Sources: [pocketflow/__init__.py:39-52](), [pocketflow/__init__.py:82-100]()

## Node Connectivity and Routing

Flows connect nodes using two types of transitions: **default transitions** (using `>>`) and **conditional transitions** (using `-`). These operators define the graph structure that the `Flow` traverses.

### Transition Operator Syntax

Title: Transition Operator Implementation
```mermaid
graph LR
    subgraph "Default Transition (>>)"
        A["node_a >> node_b<br/>node_a.__rshift__(node_b)<br/>[pocketflow/__init__.py:17]"]
        A_impl["Equivalent to:<br/>node_a.next(node_b, 'default')"]
    end
    
    subgraph "Conditional Transition (-)"
        B["node_a - 'action' >> node_b<br/>node_a.__sub__('action')<br/>[pocketflow/__init__.py:18-20]"]
        B_impl["Returns _ConditionalTransition<br/>[pocketflow/__init__.py:22-25]"]
        B_final["Then __rshift__ calls:<br/>node_a.next(node_b, 'action')"]
        
        B --> B_impl --> B_final
    end
```

### Default Transitions

Default transitions use the `>>` operator and are taken when a node's `post()` method returns `None` or when the returned action matches `"default"`.

**Example from tests:**

```python
# Linear pipeline with default transitions
start = NumberNode(5)        # post() returns None
add = AddNode(3)             # post() returns None
multiply = MultiplyNode(2)   # post() returns None

flow = Flow()
flow.start(start) >> add >> multiply
```

Sources: [pocketflow/__init__.py:17](), [tests/test_flow_basic.py:88-102]()

### Conditional Transitions

Conditional transitions use the `-` operator to specify which action triggers the transition. The node's `post()` method must return the matching action string.

**Example from tests:**

```python
# Branching based on action
check = CheckPositiveNode()        # post() returns 'positive' or 'negative'
positive_path = AddNode(10)
negative_path = AddNode(-20)

flow = Flow()
flow.start(start) >> check
check - "positive" >> positive_path
check - "negative" >> negative_path
```

**Implementation Details:**

| Operator | Method | Returns | Successor Registration |
|----------|--------|---------|----------------------|
| `node >> other` | `BaseNode.__rshift__()` [pocketflow/__init__.py:17]() | `other` node | `node.successors["default"] = other` |
| `node - "action"` | `BaseNode.__sub__()` [pocketflow/__init__.py:18-20]() | `_ConditionalTransition` | Deferred until `>>` |
| `transition >> other` | `_ConditionalTransition.__rshift__()` [pocketflow/__init__.py:24]() | `other` node | `src.successors["action"] = other` |

Sources: [pocketflow/__init__.py:6-25](), [tests/test_flow_basic.py:104-141]()

## Flow Execution Loop

The Flow orchestration loop is implemented in the `_orch()` method, which iteratively executes nodes and routes based on returned actions.

### Orchestration Flow Diagram

Title: Flow Orchestration Loop Logic
```mermaid
graph TB
    Start["Flow.run(shared)<br/>[pocketflow/__init__.py:14-16]"]
    PrepFlow["prep(shared)<br/>Returns prep_res"]
    OrchStart["_orch(shared, params)<br/>[pocketflow/__init__.py:46-49]"]
    
    InitLoop["Initialize:<br/>curr = copy.copy(start_node)<br/>params = params or self.params<br/>last_action = None"]
    
    LoopCheck{"curr != None?"}
    
    SetParams["curr.set_params(params)<br/>[pocketflow/__init__.py:48]"]
    RunNode["last_action = curr._run(shared)<br/>Executes prep→exec→post"]
    GetNext["curr = copy.copy(<br/>get_next_node(curr, last_action))<br/>[pocketflow/__init__.py:48]"]
    
    PostFlow["post(shared, prep_res, last_action)<br/>Returns final action"]
    End["Return last_action"]
    
    Start --> PrepFlow
    PrepFlow --> OrchStart
    OrchStart --> InitLoop
    InitLoop --> LoopCheck
    LoopCheck -->|Yes| SetParams
    SetParams --> RunNode
    RunNode --> GetNext
    GetNext --> LoopCheck
    LoopCheck -->|No| PostFlow
    PostFlow --> End
```

**Key Implementation Details:**

1. **Node Copying**: Each node is copied via `copy.copy()` before execution to allow the same node instance to be reused safely across different flows or branches [pocketflow/__init__.py:47-48]().
2. **Parameter Injection**: `curr.set_params(p)` injects flow-level parameters (or merged batch parameters) into each node before execution [pocketflow/__init__.py:48]().
3. **Action Propagation**: The action returned from `curr._run(shared)` (which is the result of the node's `post()` method) determines the next node via `get_next_node()` [pocketflow/__init__.py:48]().
4. **Loop Termination**: The loop continues while `curr` is not `None`. It terminates when `get_next_node()` returns `None` (no successor found) [pocketflow/__init__.py:48-49]().

Sources: [pocketflow/__init__.py:46-51](), [tests/test_flow_basic.py:64-102]()

## Action-Based Routing

The `get_next_node()` method implements the routing logic that determines which node to execute next based on the action returned from the current node's `post()` method.

### Routing Resolution Algorithm

Title: Action-to-Node Resolution
```mermaid
graph TB
    Input["get_next_node(curr, action)<br/>[pocketflow/__init__.py:42-45]"]
    
    Normalize{"action is None?"}
    UseDefault["action = 'default'"]
    UseAction["action = action"]
    
    Lookup["nxt = curr.successors.get(action)"]
    
    CheckFound{"nxt found?"}
    ReturnNode["return nxt"]
    
    CheckHasSucc{"curr.successors<br/>is not empty?"}
    Warn["warnings.warn(<br/>'Flow ends: action not found<br/>in list(curr.successors)')<br/>[pocketflow/__init__.py:44]"]
    ReturnNone["return None<br/>(terminates flow)"]
    
    Input --> Normalize
    Normalize -->|Yes| UseDefault
    Normalize -->|No| UseAction
    UseDefault --> Lookup
    UseAction --> Lookup
    
    Lookup --> CheckFound
    CheckFound -->|Yes| ReturnNode
    CheckFound -->|No| CheckHasSucc
    CheckHasSucc -->|Yes| Warn
    CheckHasSucc -->|No| ReturnNone
    Warn --> ReturnNone
```

**Routing Examples:**

| Node Post Returns | Action Used | Successor Lookup | Result |
|-------------------|-------------|------------------|--------|
| `None` | `"default"` | `successors.get("default")` | Default path or warning |
| `"positive"` | `"positive"` | `successors.get("positive")` | Conditional path or warning |
| `"unknown"` | `"unknown"` | `successors.get("unknown")` | `None` + warning if other successors exist |

Sources: [pocketflow/__init__.py:42-45](), [tests/test_flow_basic.py:195-221]()

## Flow Composition

Flows themselves are nodes (inheriting from `BaseNode`), enabling hierarchical composition where flows can contain other flows. The inner flow's final action propagates to the outer flow for routing.

### Flow-as-Node Architecture

Title: Nested Flow Action Propagation
```mermaid
graph TB
    subgraph "Outer Flow [Flow]"
        OuterStart["outer_flow.run(shared)<br/>[tests/test_flow_composition.py:138]"]
        RunInner["inner_flow._run(shared)<br/>[pocketflow/__init__.py:50]"]
        RouteOuter["get_next_node(inner_flow, last_action)<br/>[pocketflow/__init__.py:48]"]
    end
    
    subgraph "Inner Flow [Flow]"
        InnerStart["inner_start_node.run()"]
        InnerEnd["inner_end_node.run()<br/>returns 'inner_done'"]
        InnerReturn["inner_flow returns 'inner_done'<br/>[pocketflow/__init__.py:51]"]
        
        InnerStart --> InnerEnd --> InnerReturn
    end
    
    subgraph "Outer Path Resolution"
        PathA["path_a_node<br/>(if 'other_action')"]
        PathB["path_b_node<br/>(if 'inner_done')"]
    end
    
    OuterStart --> RunInner
    RunInner --> InnerReturn
    InnerReturn --> RouteOuter
    RouteOuter --> PathB
```

**Key Behaviors:**

1. **Action Propagation**: The Flow's `_run()` method returns the result of `post()`, which by default returns the `exec_res` (the last action from `_orch`) [pocketflow/__init__.py:50-51]().
2. **Execution Semantics**: When a `Flow` is used as a node, its entire internal graph executes before returning control to the outer flow's loop [pocketflow/__init__.py:48]().
3. **Successor Definition**: Successors can be defined on `Flow` objects using the same `>>` and `-` operators [tests/test_flow_composition.py:133-134]().

Sources: [pocketflow/__init__.py:39-52](), [tests/test_flow_composition.py:110-149]()

## Async Flow Orchestration

`AsyncFlow` mirrors the synchronous flow orchestration but supports `AsyncNode` and uses `_orch_async()` for asynchronous execution.

### Async vs Sync Orchestration

| Aspect | Flow | AsyncFlow |
|--------|------|-----------|
| Orchestration Method | `_orch(shared, params)` | `_orch_async(shared, params)` |
| Node Execution | `curr._run(shared)` | `await curr._run_async(shared)` or `curr._run(shared)` |
| Entry Point | `run(shared)` | `run_async(shared)` |
| Node Type Check | N/A | `isinstance(curr, AsyncNode)` check at [pocketflow/__init__.py:85]() |

Sources: [pocketflow/__init__.py:82-89](), [tests/test_async_flow.py:106-132]()

## BatchFlow Orchestration

`BatchFlow` modifies the orchestration pattern to execute the entire node graph multiple times, once per parameter set returned from `prep()`.

### Batch Orchestration Pattern

Title: BatchFlow Iteration Logic
```mermaid
graph TB
    Start["BatchFlow.run(shared)"]
    Prep["prep(shared)<br/>Returns list of params:<br/>[p1, p2, ...]<br/>[pocketflow/__init__.py:55]"]
    
    LoopCheck{"For each bp in pr?"}
    Merge["Merge: {**self.params, **bp}<br/>[pocketflow/__init__.py:56]"]
    Orch["_orch(shared, merged_params)<br/>Executes full graph"]
    
    Post["post(shared, pr, None)<br/>[pocketflow/__init__.py:57]"]
    
    Start --> Prep
    Prep --> LoopCheck
    LoopCheck -->|Yes| Merge
    Merge --> Orch
    Orch --> LoopCheck
    LoopCheck -->|No| Post
```

**BatchFlow Execution Characteristics:**

1. **Multiple Iterations**: The node graph executes once per parameter dict returned by `prep()` [pocketflow/__init__.py:56]().
2. **Parameter Injection**: Each batch parameter dict is merged with the flow's base `params` and injected into the graph via `_orch` [pocketflow/__init__.py:56]().
3. **Shared State**: All iterations share the same `shared` storage, allowing accumulation or parallel modification across batches [tests/test_batch_flow.py:29-51]().

Sources: [pocketflow/__init__.py:53-57](), [tests/test_batch_flow.py:29-51]()

## Routing Edge Cases and Warnings

The framework provides warnings when routing cannot be resolved, helping developers debug graph connectivity issues.

### Warning Conditions

| Condition | Warning Message | Code Reference |
|-----------|----------------|----------------|
| Action not found in successors | `"Flow ends: '{action}' not found in {list(successors)}"` | [pocketflow/__init__.py:44]() |
| Node has successors but uses `.run()` | `"Node won't run successors. Use Flow."` | [pocketflow/__init__.py:15]() |
| Overwriting a successor action | `"Overwriting successor for action '{action}'"` | [pocketflow/__init__.py:7]() |

Sources: [pocketflow/__init__.py:6-15](), [pocketflow/__init__.py:42-45](), [tests/test_flow_basic.py:165-221]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/core_abstraction/batch.md](docs/core_abstraction/batch.md)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



Batch processing in PocketFlow allows for the efficient handling of data collections, iterative task execution, and map-reduce patterns. It provides abstractions to either process multiple data items within a single node (`BatchNode`) or replay an entire workflow multiple times with varying parameters (`BatchFlow`).

## Overview

PocketFlow provides two primary batch processing abstractions:

- **BatchNode**: Processes collections of data within a single node execution. Useful for "Map" operations.
- **BatchFlow**: Runs multiple instances of a child Flow, each with unique parameters. Useful for "Batch Job" patterns.

Both abstractions support async variants for concurrent processing: `AsyncBatchFlow` and `AsyncBatchNode`.

## BatchNode

A `BatchNode` extends the standard `Node` but redefines the execution lifecycle to handle iterables. It is designed for scenarios like chunk-based processing or applying an operation to every item in a list [docs/core_abstraction/batch.md:10-13]().

### BatchNode Lifecycle

The `BatchNode` modifies the standard three-phase lifecycle:

1.  **`prep(shared)`**: Must return an **iterable** (e.g., a list or generator) [docs/core_abstraction/batch.md:18]().
2.  **`exec(item)`**: Called **once for each item** returned by `prep`. Each call is independent [docs/core_abstraction/batch.md:19]().
3.  **`post(shared, prep_res, exec_res_list)`**: Receives the original `prep` result and a **list of all results** from the `exec` calls. It returns an Action string to determine the next transition [docs/core_abstraction/batch.md:20]().

### Map-Reduce Pattern with BatchNode

`BatchNode` is the primary tool for implementing the "Map" phase of a map-reduce pattern, while a standard `Node` typically handles the "Reduce" phase.

Title: Map-Reduce Summation Pattern
```mermaid
graph TD
    subgraph "Map Phase (BatchNode)"
        A["ArrayChunkNode.prep()"] -- "Returns [[0-9], [10-19]]" --> B["ArrayChunkNode.exec(chunk)"]
        B -- "Sum: 45" --> C["exec_res_list"]
        B -- "Sum: 145" --> C
    end
    
    C -- "Passed to post()" --> D["ArrayChunkNode.post()"]
    D -- "Store in shared_storage['chunk_results']" --> E["shared_storage"]
    
    subgraph "Reduce Phase (Node)"
        E -- "Read chunk_results" --> F["SumReduceNode.prep()"]
        F -- "Calculate final sum" --> G["shared_storage['total']"]
    end

    style A stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [tests/test_batch_node.py:8-38](), [tests/test_batch_node.py:53-78]()

## BatchFlow

`BatchFlow` executes a child `Flow` (or `Node`) multiple times. Unlike `BatchNode`, which passes data items to `exec`, `BatchFlow` generates **parameter dictionaries** that are injected into the child flow's `self.params` [docs/core_abstraction/batch.md:53-62]().

### Key Characteristics
- **Parameter Injection**: `prep()` returns a list of dicts. These are merged with existing params and passed to the child nodes [docs/core_abstraction/batch.md:118-122]().
- **Independence**: Each iteration runs the child flow from its start node to its end.
- **Shared State**: All iterations share the same `shared_storage` object, allowing for cumulative results [docs/core_abstraction/batch.md:98-104]().

Title: BatchFlow Parameter Distribution
```mermaid
graph TD
    subgraph "BatchFlow: SummarizeAllFiles"
        A["prep(shared)"] -- "Returns [{'filename': 'f1.txt'}, {'filename': 'f2.txt'}]" --> B["Loop over params"]
    end
    
    subgraph "Child Flow Instance"
        B -- "Iteration 1: self.params['filename']='f1.txt'" --> C["LoadFile Node"]
        C --> D["Summarize Node"]
        B -- "Iteration 2: self.params['filename']='f2.txt'" --> E["LoadFile Node"]
        E --> F["Summarize Node"]
    end
    
    D -- "Update shared['summaries']" --> G[("shared_storage")]
    F -- "Update shared['summaries']" --> G
```
Sources: [docs/core_abstraction/batch.md:67-114](), [tests/test_batch_flow.py:158-163]()

## Nested Batching

`BatchFlow` instances can be nested to handle multi-dimensional data (e.g., directories and files). At each level, the `params` dictionary is merged, allowing innermost nodes to access context from all parent batches [docs/core_abstraction/batch.md:127-133]().

Title: Nested Batch Parameter Merging
```mermaid
graph TD
    subgraph "DirectoryBatchFlow (Outer)"
        A["prep() -> {'directory': '/pathA'}"]
    end
    
    subgraph "FileBatchFlow (Inner)"
        A --> B["prep() -> {'filename': 'data.csv'}"]
    end
    
    subgraph "ProcessFile (Node)"
        B --> C["exec()"]
        note["self.params contains:<br/>{'directory': '/pathA',<br/>'filename': 'data.csv'}"]
    end
    C -.-> note
```
Sources: [docs/core_abstraction/batch.md:135-178](), [tests/test_batch_flow.py:184-202]()

## Async Batch Processing

For I/O-bound tasks (like LLM API calls), PocketFlow provides `AsyncBatchFlow` and `AsyncNode` within a batch context.

### AsyncBatchFlow
`AsyncBatchFlow` uses `asyncio.gather` to run all iterations of the child flow concurrently [tests/test_async_batch_flow.py:35-50]().

- **`prep_async(shared)`**: An async version of prep that returns the parameter list [tests/test_async_batch_flow.py:38-39]().
- **Concurrency**: All instances of the sub-flow start simultaneously.

### Implementation Example: Parallel Data Processing
In an `AsyncBatchFlow`, nodes often use `post_async` to perform the actual work after a synchronous `prep` [tests/test_async_batch_flow.py:9-22]().

```python
class AsyncDataProcessNode(AsyncNode):
    async def post_async(self, shared_storage, prep_result, proc_result):
        # Simulate I/O work
        await asyncio.sleep(0.01)
        key = self.params.get('key')
        shared_storage['results'][key] = prep_result * 2
        return "processed"
```
Sources: [tests/test_async_batch_flow.py:9-23](), [tests/test_async_batch_flow.py:93-136]()

## Error Handling in Batches

Batch operations in PocketFlow are "fail-fast" by default. If any single item in a `BatchNode` or any single iteration in a `BatchFlow` raises an exception, the entire batch operation fails and propagates the error [tests/test_batch_flow.py:88-105]().

For async batches, an error in one concurrent task will cause the `asyncio.gather` call within `AsyncBatchFlow` to raise the exception [tests/test_async_batch_flow.py:74-91]().

Sources: [tests/test_batch_flow.py:102-105](), [tests/test_async_batch_flow.py:88-91]()

---

# Page: Async and Parallel Execution

# Async and Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_batch_node.py](tests/test_async_batch_node.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_async_parallel_batch_flow.py](tests/test_async_parallel_batch_flow.py)
- [tests/test_async_parallel_batch_node.py](tests/test_async_parallel_batch_node.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



PocketFlow provides asynchronous and parallel processing through `AsyncNode`, `AsyncFlow`, `AsyncBatchFlow`, and `AsyncParallelBatchNode`. These classes enable non-blocking I/O operations, concurrent API calls, and streaming workflows with significant performance improvements over sequential processing.

The async system supports mixed synchronous and asynchronous node flows, retry logic with async sleep, and both sequential and parallel batch processing patterns.

## AsyncNode Fundamentals

`AsyncNode` extends the base `Node` class with asynchronous lifecycle methods, enabling non-blocking I/O operations and concurrent task execution.

### Async Lifecycle Methods

#### AsyncNode Execution Flow
```mermaid
graph TD
    start["AsyncNode.run_async(shared)"] --> prep["AsyncNode.prep_async(shared)"]
    prep --> exec["AsyncNode._exec(prep_res)"]
    exec --> retry["Retry loop (max_retries)"]
    retry --> success["AsyncNode.exec_async(prep_res)"]
    retry --> failure["AsyncNode.exec_fallback_async(prep_res, exc)"]
    success --> post["AsyncNode.post_async(shared, prep_res, exec_res)"]
    failure --> post
    post --> action["Return action string"]
```

The async lifecycle mirrors the synchronous version but with `async`/`await` support:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `prep_async(shared)` | Async data preparation | Any |
| `exec_async(prep_res)` | Async core logic execution | Any |
| `post_async(shared, prep_res, exec_res)` | Async result processing and action determination | str or None |
| `exec_fallback_async(prep_res, exc)` | Async error handling | Any |

Sources: [pocketflow/__init__.py:59-73](), [tests/test_async_flow.py:9-41]()

### AsyncNode Implementation Details

#### Blocking Prevention
`AsyncNode` prevents accidental blocking calls by overriding the synchronous `_run` method to raise an error:

```python
def _run(self, shared): raise RuntimeError("Use run_async.")
```
Sources: [pocketflow/__init__.py:74-74]()

#### Retry Logic with Async Sleep
The `AsyncNode._exec()` method implements retry logic using `asyncio.sleep()` for non-blocking delays when `wait > 0`:

#### AsyncNode Retry Logic
```mermaid
graph TD
    start["AsyncNode._exec(prep_res)"] --> loop["for self.cur_retry in range(self.max_retries)"]
    loop --> try["try: await exec_async(prep_res)"]
    try --> success["Return exec_res"]
    try --> catch["except Exception as e"]
    catch --> lastretry{"cur_retry == max_retries - 1?"}
    lastretry -->|Yes| fallback["await exec_fallback_async(prep_res, e)"]
    lastretry -->|No| wait{"self.wait > 0?"}
    wait -->|Yes| sleep["await asyncio.sleep(self.wait)"]
    wait -->|No| loop
    sleep --> loop
    fallback --> success
```

Sources: [pocketflow/__init__.py:64-69](), [tests/test_async_flow.py:75-104]()

## AsyncFlow Orchestration

`AsyncFlow` orchestrates both synchronous and asynchronous nodes, automatically detecting node types and calling appropriate execution methods. This enables mixing `Node` and `AsyncNode` instances within the same flow.

### Mixed Node Type Handling

#### AsyncFlow Mixed Node Execution
```mermaid
graph TD
    start["AsyncFlow._run_async(shared)"] --> prep["AsyncFlow.prep_async(shared)"]
    prep --> orch["AsyncFlow._orch_async(shared)"]
    orch --> current["curr = start_node"]
    current --> check{"isinstance(curr, AsyncNode)?"}
    check -->|Yes| asyncrun["await curr._run_async(shared)"]
    check -->|No| syncrun["curr._run(shared)"]
    asyncrun --> transition["last_action = result"]
    syncrun --> transition
    transition --> next["curr = get_next_node(curr, last_action)"]
    next --> hasnext{"curr is not None?"}
    hasnext -->|Yes| current
    hasnext -->|No| post["AsyncFlow.post_async(shared, p, o)"]
    post --> return["Return last_action"]
```

### Flow Composition with Actions

`AsyncFlow` supports conditional transitions based on actions returned from `post_async()` methods, allowing complex branching in async environments:

```python
# From tests/test_async_flow.py
inner_flow - "async_inner_done" >> path_b_node
inner_flow - "other_action" >> path_a_node
```

Sources: [pocketflow/__init__.py:82-88](), [tests/test_async_flow.py:181-226]()

## Batch Async Processing

PocketFlow provides multiple async batch processing patterns through specialized classes for different concurrency needs.

### AsyncBatchFlow vs AsyncParallelBatchNode

#### Batch Processing Architecture
```mermaid
graph TD
    subgraph AsyncBatchFlow["AsyncBatchFlow - Flow-level Batching"]
        flow_prep["prep_async() returns List[Params]"] --> flow_loop["Sequential for-loop"]
        flow_loop --> flow_orch["await _orch_async(shared, merged_params)"]
    end
    
    subgraph AsyncParallelBatchNode["AsyncParallelBatchNode - Node-level Parallelism"]
        node_prep["prep_async() returns items list"] --> node_parallel["await asyncio.gather(*tasks)"]
        node_parallel --> node_exec["super()._exec(item)"]
    end
```

### AsyncBatchFlow - Sequential Flow Processing

`AsyncBatchFlow` processes batch parameters sequentially, running the entire flow orchestration for each parameter set in the list returned by `prep_async`:

#### AsyncBatchFlow Execution
```mermaid
graph TD
    start["AsyncBatchFlow._run_async(shared)"] --> prep["await prep_async(shared)"]
    prep --> batch_params["pr: List[Params]"]
    batch_params --> loop["for bp in pr"]
    loop --> orch["await _orch_async(shared, {**self.params, **bp})"]
    orch --> next["Next batch parameter set"]
    next --> done{"More params?"}
    done -->|Yes| loop
    done -->|No| post["await post_async(shared, pr, None)"]
```

Sources: [pocketflow/__init__.py:90-94](), [tests/test_async_batch_flow.py:35-57]()

### AsyncParallelBatchNode - Concurrent Item Processing

`AsyncParallelBatchNode` uses `asyncio.gather()` for true parallel execution of individual items within a single node's `_exec` phase:

#### AsyncParallelBatchNode Execution
```mermaid
graph TD
    start["AsyncParallelBatchNode._exec(items)"] --> gather["await asyncio.gather(*(super()._exec(i) for i in items))"]
    gather --> concurrent["All items processed concurrently via AsyncNode._exec"]
    concurrent --> result["Return List[exec_results]"]
```

Sources: [pocketflow/__init__.py:79-80](), [tests/test_async_parallel_batch_node.py:9-27]()

## AsyncParallelBatchFlow - Concurrent Flow Processing

`AsyncParallelBatchFlow` uses `asyncio.gather()` to run multiple flow instances concurrently, providing flow-level parallelism for entire sequences of nodes:

#### AsyncParallelBatchFlow Execution
```mermaid
graph TD
    start["AsyncParallelBatchFlow._run_async(shared)"] --> prep["await prep_async(shared)"]
    prep --> batch_params["pr: List[Params]"]
    batch_params --> gather["await asyncio.gather(*(self._orch_async(shared, {**self.params, **bp}) for bp in pr))"]
    gather --> concurrent["All flow instances run concurrently"]
    concurrent --> post["await post_async(shared, pr, None)"]
```

Sources: [pocketflow/__init__.py:96-100](), [tests/test_async_parallel_batch_flow.py:57-93]()

## Class Hierarchy and Usage Patterns

| Class | Concurrency Level | Implementation | Use Case |
|-------|------------------|----------------|----------|
| `AsyncBatchFlow` | Sequential | `for bp in pr: await _orch_async(...)` | Ordered batch processing where order matters |
| `AsyncParallelBatchFlow` | Flow-level | `asyncio.gather(*_orch_async)` | Running independent workflows in parallel |
| `AsyncParallelBatchNode` | Node-level | `asyncio.gather(*super()._exec)` | Parallelizing I/O-bound tasks (e.g., API calls) within a flow |
| `AsyncBatchNode` | Sequential | `[await super()._exec(i) for i in items]` | Sequential processing of items within a single node |

Sources: [pocketflow/__init__.py:76-100](), [pocketflow/__init__.pyi:78-97]()

## Performance Considerations

### Concurrency and Resource Limits

Both `AsyncParallelBatchNode` and `AsyncParallelBatchFlow` utilize `asyncio.gather()` which launches all tasks simultaneously. This can lead to:
1. **Memory Pressure**: All tasks are instantiated at once, consuming memory proportional to the batch size.
2. **API Rate Limiting**: Parallel LLM calls may trigger rate limits if not managed externally.
3. **Connection Exhaustion**: High concurrency can exceed available network sockets.

### Mixed Mode Execution
`AsyncFlow` allows for a transition between sync and async worlds. If a `Node` (sync) is placed in an `AsyncFlow`, it is executed normally via `curr._run(shared)`, which blocks the event loop for the duration of that specific node's execution. It is recommended to keep `Node` logic short or use `AsyncNode` for long-running operations.

Sources: [pocketflow/__init__.py:85-85](), [tests/test_async_parallel_batch_node.py:35-57]()

---

# Page: Design Patterns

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

# Page: Agent Pattern

# Agent Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-agent/README.md](cookbook/pocketflow-agent/README.md)
- [cookbook/pocketflow-agent/demo.ipynb](cookbook/pocketflow-agent/demo.ipynb)
- [cookbook/pocketflow-agent/flow.py](cookbook/pocketflow-agent/flow.py)
- [cookbook/pocketflow-agent/main.py](cookbook/pocketflow-agent/main.py)
- [cookbook/pocketflow-agent/nodes.py](cookbook/pocketflow-agent/nodes.py)
- [cookbook/pocketflow-agent/requirements.txt](cookbook/pocketflow-agent/requirements.txt)
- [cookbook/pocketflow-agent/utils.py](cookbook/pocketflow-agent/utils.py)
- [docs/_config.yml](docs/_config.yml)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)

</details>



## Purpose and Scope

The Agent Pattern enables dynamic decision-making where nodes determine their next actions based on current context, rather than following a predetermined sequence. This pattern implements the core concept of LLM agents: an iterative loop where the LLM observes context, decides on an action, executes that action, and repeats until completion.

This page covers the Agent pattern architecture, implementation strategies, and design principles for building reliable agents. For fixed sequential task chains, see [Workflow Pattern](#3.2). For coordinating multiple agents, see [Multi-Agent Systems](#3.5). For implementing agent tools and external integrations, see [External Tool Integration](#5.2).

---

## Pattern Overview

The Agent Pattern implements autonomous decision-making through a loop structure where an LLM continuously:

1.  **Observes** the current state and available context from the `shared` store.
2.  **Decides** which action to take from a defined action space.
3.  **Executes** the chosen action through specialized nodes (tools).
4.  **Loops** back to observe the updated state and determine if the task is complete.

Unlike the Workflow pattern which follows a fixed sequence, agents dynamically route between nodes based on runtime decisions.

**Agent vs. Workflow Decision Matrix:**

| Characteristic | Use Agent Pattern | Use Workflow Pattern |
| :--- | :--- | :--- |
| Task structure | Unpredictable, dynamic | Fixed, sequential |
| Decision points | Multiple branching points | Few or no branches |
| Action dependencies | Context-dependent | Predetermined order |
| Example use cases | Research, debugging, exploration | Article writing, data pipeline |

Sources: [docs/design_pattern/agent.md:10-19](), [docs/design_pattern/workflow.md:9-19]()

---

## Architecture: Agent Loop with Graph + Shared Store

### High-Level Agent Loop Structure

```mermaid
graph TB
    Start["Flow Start"] --> Agent["Agent Node<br/>(DecideAction)"]
    Agent -->|"action: 'search'"| Tool1["Action Node<br/>(SearchWeb)"]
    Agent -->|"action: 'answer'"| Tool2["Action Node<br/>(AnswerQuestion)"]
    Tool1 -->|"return: 'decide'"| Agent
    Tool2 -->|"return: 'done'"| End["Flow Complete"]
    
    subgraph "Shared Store"
        Context["context: accumulated info"]
        Query["question: user input"]
        SearchTerm["search_query: current query"]
        Answer["answer: final result"]
    end
    
    Agent -.reads.-> Context
    Agent -.reads.-> Query
    Agent -.writes.-> SearchTerm
    Tool1 -.reads.-> SearchTerm
    Tool1 -.writes.-> Context
    Tool2 -.writes.-> Answer
```

The agent operates as a directed graph where:
*   The **Agent Node** reads context from the shared store, calls an LLM to decide the next action, and returns an action string.
*   The **Flow** uses the returned action to route to the appropriate action node.
*   **Action Nodes** execute their task and return either a "continue" action (to loop back) or a "done" action (to terminate).
*   The **Shared Store** maintains all state across iterations.

Sources: [docs/design_pattern/agent.md:16-20](), [cookbook/pocketflow-agent/flow.py:4-33]()

---

## Core Components

### Component 1: Agent Node (Decision Maker)

The agent node implements the three-phase lifecycle (`prep` -> `exec` -> `post`) to make decisions:

```mermaid
graph LR
    Prep["prep(shared)<br/>Extract context + query"] --> Exec["exec(inputs)<br/>LLM decides action"]
    Exec --> Post["post(shared, ...)<br/>Save decision, return action"]
    Post --> Routing["Flow routes to next node<br/>based on action string"]
```

**Implementation Structure:**

The `DecideAction` class demonstrates the standard agent node pattern:

| Phase | Responsibility | Example from DecideAction |
| :--- | :--- | :--- |
| `prep` | Extract relevant context from shared store | Read `context` and `question` [cookbook/pocketflow-agent/nodes.py:7-14]() |
| `exec` | Call LLM with context + action space to get decision | Format prompt with action space, parse YAML response [cookbook/pocketflow-agent/nodes.py:16-95]() |
| `post` | Save decision parameters, return action for routing | Store `search_query` or `answer`, return action string [cookbook/pocketflow-agent/nodes.py:97-108]() |

**Key Decision Pattern:**

The agent node must return an action string in `post()` that matches one of the flow's edge labels. For example:

```python
# From nodes.py:97-108
def post(self, shared, prep_res, exec_res):
    if exec_res["action"] == "search":
        shared["search_query"] = exec_res["search_query"]
        return "search"  # Routes to SearchWeb node
    else:
        return "answer"  # Routes to AnswerQuestion node
```

Sources: [cookbook/pocketflow-agent/nodes.py:6-108](), [docs/design_pattern/agent.md:76-111]()

### Component 2: Action Nodes (Tool Execution)

Action nodes perform specialized tasks and typically loop back to the agent node:

```mermaid
graph TB
    ActionNode["Action Node<br/>(e.g., SearchWeb)"]
    
    subgraph "Three-Phase Execution"
        P["prep(shared)<br/>Get action parameters"]
        E["exec(params)<br/>Execute tool/API call"]
        Po["post(shared, ...)<br/>Update context, return 'decide'"]
    end
    
    ActionNode --> P --> E --> Po
    Po -->|"action: 'decide'"| AgentNode["Agent Node"]
```

**Standard Action Node Pattern:**

| Component | Purpose | SearchWeb Example |
| :--- | :--- | :--- |
| Parameter extraction | Get task-specific inputs | Read `search_query` from shared [cookbook/pocketflow-agent/nodes.py:112-113]() |
| Tool execution | Perform external operation | Call `search_web_duckduckgo()` [cookbook/pocketflow-agent/nodes.py:115-120]() |
| Context update | Append results to shared store | Add search results to `context` [cookbook/pocketflow-agent/nodes.py:122-131]() |
| Loop back | Return action to re-enter agent | Return `"decide"` to trigger DecideAction [cookbook/pocketflow-agent/nodes.py:131]() |

Sources: [cookbook/pocketflow-agent/nodes.py:110-131](), [docs/design_pattern/agent.md:113-126]()

### Component 3: Flow Connections (Action Routing)

The Flow connects nodes using action-based routing via the `-` operator:

```mermaid
graph TB
    subgraph "Flow Construction"
        N1["decide = DecideAction()"]
        N2["search = SearchWeb()"]
        N3["answer = AnswerQuestion()"]
    end
    
    subgraph "Edge Connections"
        E1["decide - 'search' >> search"]
        E2["decide - 'answer' >> answer"]
        E3["search - 'decide' >> decide"]
    end
    
    N1 --> E1
    N2 --> E1
    N3 --> E2
    N1 --> E2
    N2 --> E3
    N1 --> E3
    
    E1 -.when post returns 'search'.-> Route1["Flow routes to SearchWeb"]
    E2 -.when post returns 'answer'.-> Route2["Flow routes to AnswerQuestion"]
    E3 -.when post returns 'decide'.-> Route3["Flow routes back to DecideAction"]
```

**Connection Pattern:**

```python
# From flow.py:23-30
decide - "search" >> search   # If decide.post() returns "search", go to search
decide - "answer" >> answer   # If decide.post() returns "answer", go to answer  
search - "decide" >> decide   # If search.post() returns "decide", loop back
```

The Flow orchestrates execution:
1.  Starts at the agent node (`DecideAction`).
2.  Executes the node's `prep` → `exec` → `post` lifecycle.
3.  Uses the returned action string to look up the next node.
4.  Continues until a node returns an action with no successor.

Sources: [cookbook/pocketflow-agent/flow.py:4-33](), [docs/design_pattern/agent.md:139-148]()

---

## Prompt Engineering for Agent Decisions

### Prompt Structure

A well-structured agent prompt contains three critical sections:

```mermaid
graph TB
    subgraph "Agent Prompt Structure"
        Context["### CONTEXT<br/>- Task description<br/>- Current state<br/>- Previous actions<br/>- Available information"]
        ActionSpace["### ACTION SPACE<br/>- List each action<br/>- Clear descriptions<br/>- Parameter schemas<br/>- Usage examples"]
        NextAction["### NEXT ACTION<br/>- Decision instructions<br/>- Output format (YAML)<br/>- Required fields"]
    end
    
    Context --> ActionSpace --> NextAction
    NextAction --> LLM["LLM generates<br/>structured decision"]
    LLM --> Parse["Parse YAML<br/>Extract action + params"]
```

**Example Prompt Template:**

The research agent uses this structure [cookbook/pocketflow-agent/nodes.py:23-58]():

| Section | Content | Purpose |
| :--- | :--- | :--- |
| CONTEXT | Question, previous research | Provides situational awareness |
| ACTION SPACE | `[1] search`: query parameter, `[2] answer`: answer parameter | Defines available actions explicitly |
| NEXT ACTION | Format specification with YAML example | Constrains output structure |

Sources: [cookbook/pocketflow-agent/nodes.py:23-58](), [docs/design_pattern/agent.md:20-51]()

### Response Parsing and Validation

Structured output uses YAML for reliability (avoiding JSON escaping issues):

```python
# From nodes.py:64-93 - Extraction and validation
def extract_yaml_block(text):
    match = re.search(r"```yaml(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()

yaml_str = extract_yaml_block(response)
decision = parse_yaml_safely(yaml_str)
```

The implementation includes robust error handling with retry logic:
1.  Extract YAML from code fences [cookbook/pocketflow-agent/nodes.py:64-69]().
2.  Parse with `yaml.safe_load()` [cookbook/pocketflow-agent/nodes.py:74]().
3.  Retry with automatic fixes (injecting block scalars `|`) if parsing fails [cookbook/pocketflow-agent/nodes.py:75-90]().
4.  Node's built-in retry mechanism handles persistent failures if `max_retries` is set [docs/core_abstraction/node.md:39-56]().

Sources: [cookbook/pocketflow-agent/nodes.py:64-95](), [docs/core_abstraction/node.md:39-56]()

---

## Complete Implementation: Research Agent

### System Architecture with Code Mappings

```mermaid
graph TB
    Main["main.py:4-24<br/>Entry point + CLI parsing"]
    CreateFlow["flow.py:4-33<br/>create_agent_flow()"]
    
    Main --> CreateFlow
    
    subgraph "Flow Execution"
        FlowRun["Flow.run(shared)"]
        
        subgraph "Node Instances"
            Decide["DecideAction<br/>nodes.py:6-108"]
            Search["SearchWeb<br/>nodes.py:110-131"]
            Answer["AnswerQuestion<br/>nodes.py:133-166"]
        end
        
        FlowRun --> Decide
        Decide -->|"'search'"| Search
        Decide -->|"'answer'"| Answer
        Search -->|"'decide'"| Decide
    end
    
    subgraph "Utilities"
        CallLLM["call_llm()<br/>utils.py:6-12"]
        SearchWeb["search_web_duckduckgo()<br/>utils.py:14-18"]
    end
    
    Decide -.uses.-> CallLLM
    Search -.uses.-> SearchWeb
    Answer -.uses.-> CallLLM
    
    subgraph "Shared Store State"
        Question["question: str"]
        Context["context: str"]
        SearchQuery["search_query: str"]
        FinalAnswer["answer: str"]
    end
    
    Decide -.reads/writes.-> Question
    Decide -.reads/writes.-> Context
    Decide -.writes.-> SearchQuery
    Search -.reads.-> SearchQuery
    Search -.writes.-> Context
    Answer -.writes.-> FinalAnswer
```

### Execution Flow Trace

**Initial State:**
```python
# From main.py:20-21
shared = {"question": "Who won the Nobel Prize in Physics 2024?"}
```

**Iteration 1: First Decision**
1.  `DecideAction.prep()` reads `question`, finds no `context` [cookbook/pocketflow-agent/nodes.py:7-14]().
2.  `DecideAction.exec()` calls LLM with action space prompt [cookbook/pocketflow-agent/nodes.py:16-95]().
3.  LLM decides `action: "search"`, generates `search_query`.
4.  `DecideAction.post()` stores `search_query`, returns `"search"` [cookbook/pocketflow-agent/nodes.py:97-108]().
5.  Flow routes to `SearchWeb` node.

**Iteration 2: Execute Search**
1.  `SearchWeb.prep()` retrieves `search_query` [cookbook/pocketflow-agent/nodes.py:112-113]().
2.  `SearchWeb.exec()` calls `search_web_duckduckgo()` [cookbook/pocketflow-agent/nodes.py:115-120]().
3.  `SearchWeb.post()` appends results to `context`, returns `"decide"` [cookbook/pocketflow-agent/nodes.py:122-131]().
4.  Flow routes back to `DecideAction`.

**Iteration 3: Decision with Context**
1.  `DecideAction.prep()` now has `context` with search results [cookbook/pocketflow-agent/nodes.py:7-14]().
2.  `DecideAction.exec()` evaluates if enough information gathered.
3.  LLM decides `action: "answer"`.
4.  `DecideAction.post()` returns `"answer"` [cookbook/pocketflow-agent/nodes.py:97-108]().
5.  Flow routes to `AnswerQuestion`.

**Final Iteration: Generate Answer**
1.  `AnswerQuestion.prep()` retrieves `question` and `context` [cookbook/pocketflow-agent/nodes.py:134-136]().
2.  `AnswerQuestion.exec()` generates comprehensive answer [cookbook/pocketflow-agent/nodes.py:138-156]().
3.  `AnswerQuestion.post()` stores answer, returns `"done"` [cookbook/pocketflow-agent/nodes.py:158-166]().
4.  Flow terminates (no successor for `"done"`).

Sources: [cookbook/pocketflow-agent/main.py:4-27](), [cookbook/pocketflow-agent/flow.py:4-33](), [cookbook/pocketflow-agent/nodes.py:6-166]()

---

## Design Principles for Reliable Agents

### Principle 1: Context Management

**Problem:** LLMs suffer from "lost in the middle" where they miss information in long prompts, even with large context windows [docs/design_pattern/agent.md:55]().

**Solution:** Provide relevant, minimal context through intelligent selection:

| Strategy | Implementation | Example Use Case |
| :--- | :--- | :--- |
| **Incremental** | Feed content in manageable chunks (500 lines or 1 page) [docs/design_pattern/agent.md:61]() | File reading, document processing |
| **Overview-zoom-in** | Provide high-level structure first (TOC, summary), then details [docs/design_pattern/agent.md:63]() | Codebase exploration, documentation |
| **RAG-based retrieval** | Retrieve most relevant context via embeddings instead of full history [docs/design_pattern/agent.md:55]() | Long conversations, large knowledge bases |

The research agent demonstrates incremental context building - each search adds targeted information rather than including entire web pages [cookbook/pocketflow-agent/nodes.py:122-127]().

Sources: [docs/design_pattern/agent.md:53-67]()

### Principle 2: Action Space Design

**Problem:** Ambiguous or overlapping actions cause the agent to make poor decisions or get stuck in loops.

**Solution:** Design actions that are well-structured and unambiguous [docs/design_pattern/agent.md:57]():

| Principle | Bad Example | Good Example | Rationale |
| :--- | :--- | :--- | :--- |
| **No Overlap** | `read_database()`, `read_csv()` | `query_data(source, query)` | Single unified interface |
| **Parameterized** | Fixed `read_first_page()` | `read_page(page_num)` | Flexible, scalable |
| **Backtracking** | Only forward navigation | `undo_last_action()` | Recover from dead ends [docs/design_pattern/agent.md:67]() |

Sources: [docs/design_pattern/agent.md:57-67]()

### Principle 3: Prompt Clarity

**Best Practices for Agent Prompts:**
1.  **Explicit Format Specification:** Always include example output structure [cookbook/pocketflow-agent/nodes.py:44-53]().
2.  **Field Constraints:** Specify data types and use block scalars (`|`) for multi-line text [cookbook/pocketflow-agent/nodes.py:54-57]().
3.  **Action Descriptions:** Provide clear descriptions and parameter schemas for each action [cookbook/pocketflow-agent/nodes.py:29-38]().
4.  **Context Boundaries:** Clearly separate sections (CONTEXT, ACTION SPACE, NEXT ACTION) [cookbook/pocketflow-agent/nodes.py:24-58]().

Sources: [cookbook/pocketflow-agent/nodes.py:23-58](), [docs/design_pattern/agent.md:20-51]()

---

## Agent Pattern vs. Alternatives

### When to Use Agent Pattern

```mermaid
graph TD
    Start["Need LLM Application?"]
    Start --> Predictable{"Path predictable<br/>at design time?"}
    
    Predictable -->|"Yes"| Workflow["Use Workflow Pattern<br/>Fixed sequential chain"]
    Predictable -->|"No"| Dynamic{"Requires runtime<br/>decision-making?"}
    
    Dynamic -->|"Yes"| Agent["Use Agent Pattern<br/>LLM decides next action"]
    Dynamic -->|"No"| Conditional{"Simple if/else<br/>logic sufficient?"}
    
    Conditional -->|"Yes"| SimpleFlow["Use Flow with<br/>conditional routing"]
    Conditional -->|"No"| Agent
    
    Workflow --> Examples1["Examples:<br/>- Article writing<br/>- Data pipeline"]
    Agent --> Examples2["Examples:<br/>- Research assistant<br/>- Code debugging"]
```

**Decision Criteria:**

| Factor | Use Agent | Use Workflow |
| :--- | :--- | :--- |
| Number of possible paths | Many (unpredictable) | One or few |
| Decision complexity | Requires reasoning | Predetermined |
| Iteration needs | May loop multiple times | Single pass |

Sources: [docs/design_pattern/agent.md:10-19](), [docs/design_pattern/workflow.md:8-19]()

---

## Advanced Agent Patterns

### Multi-Step Reasoning Agents
For complex reasoning tasks, agents can be enhanced with self-reflection loops. See [Chain-of-Thought Reasoning](#3.6) for plan generation and refinement.

### Multi-Agent Coordination
Multiple agents can collaborate through message passing. See [Multi-Agent Systems](#3.5) for `asyncio.Queue`-based communication [docs/design_pattern/multi_agent.md:16-62]().

### Memory-Augmented Agents
Agents can maintain both short-term and long-term memory. See [Memory Management](#3.8) for context window management and vector database integration.

Sources: [docs/design_pattern/multi_agent.md:1-165]()

---

## Integration Examples

### LLM Provider Integration
The agent pattern requires a `call_llm()` utility function. The research agent example uses OpenAI [cookbook/pocketflow-agent/utils.py:6-12]():

```python
# utils.py:6-12
def call_llm(prompt):    
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key"))
    r = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return r.choices[0].message.content
```

### External Tool Integration
The research agent demonstrates web search integration [cookbook/pocketflow-agent/utils.py:14-18]():

```python
# utils.py:14-18
def search_web_duckduckgo(query):
    results = DDGS().text(query, max_results=5)
    results_str = "\n\n".join([f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}" for r in results])
    return results_str
```

Sources: [cookbook/pocketflow-agent/utils.py:1-52]()

---

Sources: [docs/design_pattern/agent.md:1-151](), [cookbook/pocketflow-agent/nodes.py:1-167](), [cookbook/pocketflow-agent/flow.py:1-33](), [cookbook/pocketflow-agent/main.py:1-27](), [cookbook/pocketflow-agent/utils.py:1-52](), [docs/core_abstraction/node.md:1-106](), [docs/design_pattern/workflow.md:1-53](), [docs/design_pattern/multi_agent.md:1-186]()

---

# Page: Workflow Pattern

# Workflow Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-workflow/README.md](cookbook/pocketflow-workflow/README.md)
- [cookbook/pocketflow-workflow/nodes.py](cookbook/pocketflow-workflow/nodes.py)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)

</details>



## Purpose and Scope

The Workflow Pattern is a design pattern for decomposing complex tasks into a **fixed, sequential chain** of processing steps. Each step is implemented as a `Node`, and the sequence is orchestrated by a `Flow`. This pattern is ideal for tasks with **predictable structure** where the execution path is predetermined.

For tasks requiring **dynamic decision-making** where the execution path depends on runtime context, see [Agent Pattern (3.1)](./agent.md). For **parallel processing** of data collections, see [Map-Reduce Pattern (3.4)](./mapreduce.md). For **retrieval-based question answering**, see [RAG Pattern (3.3)](./rag.md).

---

## Pattern Overview

### What is a Workflow?

A Workflow is a directed acyclic graph (DAG) where nodes represent discrete processing steps and edges represent data flow through the shared store. Unlike the Agent pattern where the LLM decides which action to take next, workflows have a **predetermined execution path** established at design time [docs/design_pattern/workflow.md:8-14]().

**Workflow Pattern Characteristics:**

| Characteristic | Description |
|----------------|-------------|
| **Execution Path** | Fixed and predetermined [docs/design_pattern/workflow.md:10-10]() |
| **Decision Making** | Designed by human, not LLM [docs/design_pattern/workflow.md:19-20]() |
| **Routing** | Linear or branching based on simple conditions [docs/design_pattern/workflow.md:10-10]() |
| **Use Case** | Tasks with clear, repeatable structure [docs/design_pattern/workflow.md:9-10]() |
| **Complexity** | Lower cognitive load than Agents [docs/design_pattern/workflow.md:19-20]() |

**Architecture Diagram: Workflow Pattern**

```mermaid
graph LR
    Start["Entry Point"] --> Node1["Node 1<br/>prep → exec → post"]
    Node1 --> Node2["Node 2<br/>prep → exec → post"]
    Node2 --> Node3["Node 3<br/>prep → exec → post"]
    Node3 --> End["Terminal State"]
    
    SharedStore["Shared Store<br/>{...state...}"]
    
    Node1 -.reads/writes.-> SharedStore
    Node2 -.reads/writes.-> SharedStore
    Node3 -.reads/writes.-> SharedStore
```

Sources: [docs/design_pattern/workflow.md:1-15](), [docs/core_abstraction/node.md:10-33]()

---

## Implementation with PocketFlow

### Core Components

Workflows in PocketFlow are built using three core abstractions:

1. **`Node`** - Individual processing step with `prep()`, `exec()`, `post()` lifecycle [docs/core_abstraction/node.md:10-14]().
2. **`Flow`** - Orchestrator that manages node execution sequence [docs/design_pattern/workflow.md:10-10]().
3. **Shared Store** - Dictionary that persists state across nodes [docs/core_abstraction/node.md:16-17]().

**Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "Flow Definition (flow.py)"
        FlowClass["Flow(start=GenerateOutline)"]
    end
    
    subgraph "Node Implementation (nodes.py)"
        Node1["class GenerateOutline(Node)"]
        Node2["class WriteSimpleContent(BatchNode)"]
        Node3["class ApplyStyle(Node)"]
        
        Conn1["outline >> write"]
        Conn2["write >> style"]
    end
    
    subgraph "Execution Entry (main.py)"
        Run["flow.run({'topic': 'AI Safety'})"]
        SharedDict["shared_store (dict)"]
    end
    
    Node1 --> Conn1
    Node2 --> Conn1
    Conn1 --> Conn2
    Node3 --> Conn2
    Conn2 --> FlowClass
    
    FlowClass --> Run
    SharedDict --> Run
```

Sources: [cookbook/pocketflow-workflow/nodes.py:6-135](), [cookbook/pocketflow-workflow/README.md:39-58]()

### Basic Implementation Pattern

```python
class GenerateOutline(Node):
    def prep(self, shared):
        return shared["topic"]
    
    def exec(self, topic):
        # Structured YAML output is recommended for reliability
        return call_llm(f"Create outline for {topic}")
    
    def post(self, shared, prep_res, exec_res):
        shared["outline"] = exec_res
        return "default"

class WriteSection(Node):
    def prep(self, shared):
        return shared["outline"]
    
    def exec(self, outline):
        return call_llm(f"Write content for: {outline}")
    
    def post(self, shared, prep_res, exec_res):
        shared["draft"] = exec_res

# Connect nodes in sequence
outline = GenerateOutline()
write = WriteSection()
outline >> write # The >> operator connects nodes [docs/design_pattern/workflow.md:45-45]

# Create and run workflow
writing_flow = Flow(start=outline)
writing_flow.run({"topic": "AI Safety"})
```

Sources: [docs/design_pattern/workflow.md:24-51](), [cookbook/pocketflow-workflow/nodes.py:6-50]()

---

## Task Decomposition Strategies

### Granularity Guidelines

The effectiveness of a workflow depends heavily on how you decompose the task [docs/design_pattern/workflow.md:10-10]():

**Task Granularity Trade-offs:**

```mermaid
graph TB
    subgraph "Too Coarse"
        Coarse["Single Node<br/>for Complex Task"]
        CoarseProblem1["• LLM overwhelmed<br/>• Low quality output<br/>• Hard to debug"]
    end
    
    subgraph "Optimal"
        Optimal["3-7 Nodes<br/>with Clear Purpose"]
        OptimalBenefit["• Focused LLM calls<br/>• Maintainable<br/>• Debuggable"]
    end
    
    subgraph "Too Granular"
        Granular["10+ Nodes<br/>for Simple Task"]
        GranularProblem["• Insufficient context<br/>• Inconsistent results<br/>• Over-engineering"]
    end
    
    Coarse --> CoarseProblem1
    Optimal --> OptimalBenefit
    Granular --> GranularProblem
```

**Best Practice Guidelines:**

| Guideline | Rationale |
|-----------|-----------|
| **Avoid Coarse Tasks** | May be too complex for one LLM call [docs/design_pattern/workflow.md:16-16]() |
| **Avoid Granular Tasks** | LLM may lose context across nodes [docs/design_pattern/workflow.md:17-17]() |
| **Iterate for "Sweet Spot"** | Usually requires multiple iterations [docs/design_pattern/workflow.md:19-19]() |
| **Use Agents for Edge Cases** | If the task has too many edge cases, switch to Agents [docs/design_pattern/workflow.md:19-19]() |

Sources: [docs/design_pattern/workflow.md:16-20]()

---

## Workflow vs Agent Pattern

### Decision Matrix

**When to Use Workflow vs Agent:**

| Factor | Workflow | Agent |
|--------|----------|-------|
| **Task Structure** | Predictable, repeatable steps [docs/design_pattern/workflow.md:10-10]() | Dynamic, based on context [docs/design_pattern/agent.md:10-10]() |
| **Execution Path** | Known at design time [docs/design_pattern/workflow.md:10-10]() | Determined at runtime [docs/design_pattern/agent.md:19-19]() |
| **Routing** | Fixed sequence (`>>`) [docs/design_pattern/workflow.md:45-45]() | Action-based branching [docs/design_pattern/agent.md:19-19]() |
| **Complexity** | Simple decomposition [docs/design_pattern/workflow.md:10-10]() | High-performance/Reliability focus [docs/design_pattern/agent.md:53-53]() |

**Pattern Comparison Diagram:**

```mermaid
graph TB
    subgraph "Workflow Pattern (Fixed Pipeline)"
        W_Start["Start"] --> W_N1["Node 1<br/>GenerateOutline"]
        W_N1 --> W_N2["Node 2<br/>WriteContent"]
        W_N2 --> W_N3["Node 3<br/>ApplyStyle"]
        W_N3 --> W_End["End"]
    end
    
    subgraph "Agent Pattern (Dynamic Loop)"
        A_Start["Start"] --> A_Decide["DecideAction Node<br/>LLM Decides"]
        A_Decide -->|"action: search"| A_Search["SearchWeb Tool"]
        A_Decide -->|"action: answer"| A_Answer["DirectAnswer Node"]
        A_Search --> A_Decide
        A_Answer --> A_End["End"]
    end
```

Sources: [docs/design_pattern/workflow.md:1-51](), [docs/design_pattern/agent.md:69-150]()

---

## Implementation Best Practices

### Structured Output (YAML)
Workflows benefit significantly from structured outputs to pass data reliably between nodes. YAML is preferred over JSON because LLMs struggle less with escaping quotes and newlines [docs/design_pattern/structure.md:89-91]().

```python
# In GenerateOutline.exec()
prompt = f"""
Create a simple outline for {topic}.
Output the sections in YAML format:
```yaml
sections:
    - Section 1
    - Section 2
```"""
# Parsing in post()
yaml_str = response.split("```yaml")[1].split("```")[0].strip()
structured_result = yaml.safe_load(yaml_str) [cookbook/pocketflow-workflow/nodes.py:27-28]()
```

### Fault Tolerance & Retries
Transient LLM failures should be handled using the `Node` built-in retry mechanism rather than custom loops.

```python
# Configure node with retries and wait time for rate limits
summarize_node = SummarizeFile(max_retries=3, wait=10) [docs/core_abstraction/node.md:48-48]()
```

### Graceful Fallback
If all retries fail, use `exec_fallback` to prevent the entire workflow from crashing.

```python
def exec_fallback(self, prep_res, exc):
    return "There was an error processing your request." [docs/core_abstraction/node.md:90-92]()
```

Sources: [docs/core_abstraction/node.md:39-75](), [docs/design_pattern/structure.md:52-84]()

---

## Advanced Workflow: Map-Reduce Integration

Complex workflows often incorporate a Map-Reduce stage to handle large datasets (e.g., summarizing multiple files) within a fixed pipeline [docs/design_pattern/mapreduce.md:9-20]().

**Map-Reduce Workflow Architecture**

```mermaid
graph LR
    subgraph "Map Phase (BatchNode)"
        B_Prep["prep():<br/>List files"]
        B_Exec["exec():<br/>Summarize one file"]
        B_Post["post():<br/>Aggregate results"]
        B_Prep --> B_Exec
        B_Exec --> B_Post
    end
    
    subgraph "Reduce Phase (Node)"
        R_Exec["exec():<br/>Combine all summaries"]
    end
    
    B_Post --> R_Exec
```

Sources: [docs/design_pattern/mapreduce.md:22-70](), [cookbook/pocketflow-workflow/nodes.py:52-101]()

---

## Summary of Implementation

| Feature | Code Entity | File Reference |
|---------|-------------|----------------|
| **Base Block** | `Node` | [docs/core_abstraction/node.md:10-10]() |
| **Sequential Connection** | `>>` operator | [docs/design_pattern/workflow.md:45-45]() |
| **Batch Processing** | `BatchNode` | [cookbook/pocketflow-workflow/nodes.py:52-52]() |
| **State Storage** | `shared` (dict) | [docs/core_abstraction/node.md:16-16]() |
| **Retry Logic** | `max_retries` | [docs/core_abstraction/node.md:43-43]() |

Sources: [docs/core_abstraction/node.md:1-106](), [docs/design_pattern/workflow.md:1-51]()

---

# Page: RAG Pattern

# RAG Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-rag/README.md](cookbook/pocketflow-rag/README.md)
- [cookbook/pocketflow-rag/flow.py](cookbook/pocketflow-rag/flow.py)
- [cookbook/pocketflow-rag/main.py](cookbook/pocketflow-rag/main.py)
- [cookbook/pocketflow-rag/nodes.py](cookbook/pocketflow-rag/nodes.py)
- [cookbook/pocketflow-rag/utils.py](cookbook/pocketflow-rag/utils.py)
- [docs/_config.yml](docs/_config.yml)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)

</details>



## Purpose and Scope

This document details the RAG (Retrieval Augmented Generation) pattern in PocketFlow—a two-stage pipeline for answering questions by augmenting LLM responses with relevant retrieved context. RAG addresses the problem of LLMs lacking knowledge about specialized domains, recent events, or private data by retrieving relevant documents from a vector database before generating answers.

For general agent decision-making with tool access, see [Agent Pattern](#3.1). For combining sequential processing steps, see [Workflow Pattern](#3.2). For parallel processing of large document collections, see [Map-Reduce Pattern](#3.4).

**Sources:** [docs/design_pattern/rag.md:1-18](), [cookbook/pocketflow-rag/README.md:1-11]()

---

## Architecture Overview

The RAG pattern consists of two independent flows: an **offline indexing flow** that preprocesses documents into searchable vectors, and an **online query flow** that retrieves relevant context and generates answers.

### System Architecture Diagram

```mermaid
graph TB
    subgraph OfflineIndexing["Offline Indexing Flow (offline_flow)"]
        RawDocs["Raw Documents<br/>(shared['texts'] list)"]
        ChunkNode["ChunkDocumentsNode<br/>(BatchNode)"]
        EmbedNode["EmbedDocumentsNode<br/>(BatchNode)"]
        IndexNode["CreateIndexNode<br/>(Node)"]
        FaissIndex["faiss.IndexFlatL2<br/>(Vector Index)"]
        
        RawDocs --> ChunkNode
        ChunkNode --> EmbedNode
        EmbedNode --> IndexNode
        IndexNode --> FaissIndex
    end
    
    subgraph OnlineQuery["Online Query Flow (online_flow)"]
        UserQuery["User Query<br/>(shared['query'] string)"]
        EmbedQueryNode["EmbedQueryNode<br/>(Node)"]
        RetrieveNode["RetrieveDocumentNode<br/>(Node)"]
        GenerateNode["GenerateAnswerNode<br/>(Node)"]
        Answer["Generated Answer<br/>(shared['generated_answer'])"]
        
        UserQuery --> EmbedQueryNode
        EmbedQueryNode --> RetrieveNode
        FaissIndex -.indexes.-> RetrieveNode
        RetrieveNode --> GenerateNode
        GenerateNode --> Answer
    end
    
    SharedStore["Shared Store<br/>{texts, embeddings, index, query, etc}"]
    
    ChunkNode -.writes_chunks.-> SharedStore
    EmbedNode -.writes_embeddings.-> SharedStore
    IndexNode -.writes_index.-> SharedStore
    EmbedQueryNode -.reads_query.-> SharedStore
    RetrieveNode -.reads_index_plus_texts.-> SharedStore
    GenerateNode -.reads_context.-> SharedStore
```

**Two-Stage Pipeline Architecture**

The flows operate independently but share state through the `shared` dictionary. The offline flow runs once (or periodically) to build the index, while the online flow runs for each user query.

**Sources:** [docs/design_pattern/rag.md:10-18](), [cookbook/pocketflow-rag/README.md:38-51](), [cookbook/pocketflow-rag/flow.py:1-27](), [cookbook/pocketflow-rag/main.py:68-76]()

---

## Offline Indexing Stage

The offline stage transforms raw documents into a searchable vector index using three sequential nodes connected via the `>>` operator.

### Node Pipeline and Data Mapping

```mermaid
graph LR
    ChunkDocumentsNode["ChunkDocumentsNode<br/>(BatchNode)"]
    EmbedDocumentsNode["EmbedDocumentsNode<br/>(BatchNode)"]
    CreateIndexNode["CreateIndexNode<br/>(Node)"]
    
    ChunkDocumentsNode -->|">> operator"| EmbedDocumentsNode
    EmbedDocumentsNode -->|">> operator"| CreateIndexNode
    
    SharedTexts["shared['texts']<br/>(input list)"]
    SharedChunks["shared['texts']<br/>(chunked list)"]
    SharedEmbeds["shared['embeddings']<br/>(numpy.array)"]
    SharedIndex["shared['index']<br/>(faiss.IndexFlatL2)"]
    
    SharedTexts -.prep_reads.-> ChunkDocumentsNode
    ChunkDocumentsNode -.post_writes.-> SharedChunks
    SharedChunks -.prep_reads.-> EmbedDocumentsNode
    EmbedDocumentsNode -.post_writes.-> SharedEmbeds
    SharedEmbeds -.prep_reads.-> CreateIndexNode
    CreateIndexNode -.post_writes.-> SharedIndex
```

**Offline Flow Node Connections and Data States**

**Sources:** [cookbook/pocketflow-rag/flow.py:4-14](), [docs/design_pattern/rag.md:20-84](), [cookbook/pocketflow-rag/nodes.py:1-67]()

### ChunkDocumentsNode

Breaks long documents into smaller chunks for better retrieval granularity. Uses `BatchNode` to process multiple documents in parallel.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `prep()` | Extract documents from shared store | `shared["texts"]` | List of text strings |
| `exec()` | Chunk single document | Single text string | List of chunks |
| `post()` | Flatten chunks into shared store | Nested list of chunks | Flat `shared["texts"]` |

The implementation uses `fixed_size_chunk()` with a configurable `chunk_size` parameter (default 2000 characters).

**Sources:** [cookbook/pocketflow-rag/nodes.py:7-27](), [cookbook/pocketflow-rag/utils.py:27-31](), [docs/design_pattern/rag.md:28-50]()

### EmbedDocumentsNode

Converts text chunks into vector representations using an embedding model. Also uses `BatchNode` for parallel embedding generation.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `prep()` | Read chunks from shared store | `shared["texts"]` | List of chunk strings |
| `exec()` | Embed single chunk | Single chunk string | Numpy embedding vector |
| `post()` | Store embeddings as numpy array | List of vectors | `shared["embeddings"]` |

The implementation calls `get_embedding()` which uses OpenAI's `text-embedding-ada-002` model, returning 1536-dimensional vectors.

**Sources:** [cookbook/pocketflow-rag/nodes.py:29-43](), [cookbook/pocketflow-rag/utils.py:13-25](), [docs/design_pattern/rag.md:52-62]()

### CreateIndexNode

Builds a FAISS vector index for efficient similarity search. Uses a standard `Node` since index creation is a single operation.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `prep()` | Read embeddings array | `shared["embeddings"]` | Numpy array of embeddings |
| `exec()` | Create FAISS index | Embeddings array | `faiss.IndexFlatL2` object |
| `post()` | Store index | FAISS index | `shared["index"]` |

The implementation uses `faiss.IndexFlatL2` for L2 distance-based nearest neighbor search. The index dimension is inferred from the embedding shape.

**Sources:** [cookbook/pocketflow-rag/nodes.py:45-67](), [docs/design_pattern/rag.md:64-76]()

---

## Online Query Stage

The online stage processes user queries through embedding, retrieval, and answer generation. This flow runs for each query after the offline index is built.

### Online Flow Sequence

```mermaid
graph LR
    EmbedQueryNode["EmbedQueryNode<br/>(Node)"]
    RetrieveDocumentNode["RetrieveDocumentNode<br/>(Node)"]
    GenerateAnswerNode["GenerateAnswerNode<br/>(Node)"]
    
    EmbedQueryNode -->|">> operator"| RetrieveDocumentNode
    RetrieveDocumentNode -->|">> operator"| GenerateAnswerNode
    
    SharedQuery["shared['query']<br/>(question string)"]
    QueryEmbed["shared['query_embedding']<br/>(numpy.array)"]
    Retrieved["shared['retrieved_document']<br/>(dict)"]
    Answer["shared['generated_answer']<br/>(string)"]
    
    SharedQuery -.prep_reads.-> EmbedQueryNode
    EmbedQueryNode -.post_writes.-> QueryEmbed
    QueryEmbed -.prep_reads.-> RetrieveDocumentNode
    RetrieveDocumentNode -.post_writes.-> Retrieved
    Retrieved -.prep_reads.-> GenerateAnswerNode
    GenerateAnswerNode -.post_writes.-> Answer
```

**Online Flow Node Connections**

**Sources:** [cookbook/pocketflow-rag/flow.py:16-27](), [docs/design_pattern/rag.md:97-160](), [cookbook/pocketflow-rag/nodes.py:70-143]()

### EmbedQueryNode

Embeds the user's question using the same embedding model as document chunks to ensure vector space compatibility.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `prep()` | Read query string | `shared["query"]` | Query string |
| `exec()` | Embed query | Query string | Numpy array (1, 1536) |
| `post()` | Store query embedding | Query embedding | `shared["query_embedding"]` |

**Sources:** [cookbook/pocketflow-rag/nodes.py:70-84](), [docs/design_pattern/rag.md:105-113]()

### RetrieveDocumentNode

Performs similarity search in the FAISS index to find the most relevant document chunk.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `prep()` | Read query embedding, index, texts | `shared["query_embedding"]`, `shared["index"]`, `shared["texts"]` | Tuple of (embedding, index, texts) |
| `exec()` | Search FAISS index | Input tuple | Dict with `text`, `index`, `distance` |
| `post()` | Store retrieved document | Retrieved document dict | `shared["retrieved_document"]` |

The implementation uses `index.search(query_embedding, k=1)` to retrieve the single most similar document chunk.

**Sources:** [cookbook/pocketflow-rag/nodes.py:86-117](), [docs/design_pattern/rag.md:115-130]()

### GenerateAnswerNode

Generates the final answer by prompting an LLM with both the user query and the retrieved context.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `prep()` | Read query and retrieved document | `shared["query"]`, `shared["retrieved_document"]` | Tuple of (query, retrieved_doc) |
| `exec()` | Call LLM with context | Input tuple | Generated answer string |
| `post()` | Store answer | Answer string | `shared["generated_answer"]` |

**Sources:** [cookbook/pocketflow-rag/nodes.py:119-143](), [docs/design_pattern/rag.md:132-142]()

---

## Shared Store Schema

The two flows communicate through a shared dictionary with the following schema:

| Key | Type | Stage | Description |
|-----|------|-------|-------------|
| `texts` | `List[str]` | Offline input → output | Raw documents, then chunks after `ChunkDocumentsNode` |
| `embeddings` | `numpy.ndarray` | Offline | Shape (n_chunks, 1536) embedding vectors |
| `index` | `faiss.IndexFlatL2` | Offline → Online | Vector search index |
| `query` | `str` | Online input | User question |
| `query_embedding` | `numpy.ndarray` | Online | Shape (1, 1536) query vector |
| `retrieved_document` | `dict` | Online | Contains `text`, `index`, `distance` keys |
| `generated_answer` | `str` | Online output | Final LLM response |

**Sources:** [cookbook/pocketflow-rag/main.py:68-76](), [docs/design_pattern/rag.md:1-160]()

---

## Complete Data Flow

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Shared as shared (dict)
    participant Offline as offline_flow (Flow)
    participant ChunkNode as ChunkDocumentsNode
    participant EmbedNode as EmbedDocumentsNode
    participant IndexNode as CreateIndexNode
    participant Online as online_flow (Flow)
    participant EmbedQuery as EmbedQueryNode
    participant Retrieve as RetrieveDocumentNode
    participant Generate as GenerateAnswerNode
    
    Main->>Shared: Initialize {texts: [...], query: "..."}
    Main->>Offline: run(shared)
    
    Offline->>ChunkNode: run(shared)
    ChunkNode->>ChunkNode: exec(text) → fixed_size_chunk()
    ChunkNode->>Shared: post() → shared["texts"] = chunks
    
    Offline->>EmbedNode: run(shared)
    EmbedNode->>EmbedNode: exec(chunk) → get_embedding()
    EmbedNode->>Shared: post() → shared["embeddings"] = array
    
    Offline->>IndexNode: run(shared)
    IndexNode->>IndexNode: exec(embeddings) → faiss.IndexFlatL2
    IndexNode->>Shared: post() → shared["index"] = index
    
    Main->>Online: run(shared)
    
    Online->>EmbedQuery: run(shared)
    EmbedQuery->>EmbedQuery: exec(query) → get_embedding()
    EmbedQuery->>Shared: post() → shared["query_embedding"]
    
    Online->>Retrieve: run(shared)
    Retrieve->>Retrieve: exec() → index.search(k=1)
    Retrieve->>Shared: post() → shared["retrieved_document"]
    
    Online->>Generate: run(shared)
    Generate->>Generate: exec() → call_llm(prompt)
    Generate->>Shared: post() → shared["generated_answer"]
```

**End-to-End RAG Execution Sequence**

**Sources:** [cookbook/pocketflow-rag/main.py:1-86](), [cookbook/pocketflow-rag/nodes.py:1-144](), [cookbook/pocketflow-rag/utils.py:1-32]()

---

## Implementation Considerations

### Chunking and Embeddings
The pattern relies on `fixed_size_chunk` for preprocessing and `get_embedding` for vectorization. These utilities bridge the gap between raw text and the mathematical vector space used for retrieval.

**Sources:** [cookbook/pocketflow-rag/utils.py:13-31](), [cookbook/pocketflow-rag/nodes.py:12-37]()

### Combining with Agent Pattern
RAG and Agent patterns frequently combine for context-aware decision making. As noted in the Agent design documentation, providing relevant minimal context via RAG is a core requirement for building high-performance agents to avoid "lost in the middle" phenomena.

**Sources:** [docs/design_pattern/agent.md:53-58]()

### Comparison with Map-Reduce
While RAG retrieves specific subsets of data based on similarity, the **Map-Reduce Pattern** is used when the entire dataset must be processed (e.g., summarizing all files in a repository). RAG is selective; Map-Reduce is exhaustive.

**Sources:** [docs/design_pattern/mapreduce.md:10-21](), [docs/design_pattern/rag.md:8-18]()

---

# Page: Map-Reduce Pattern

# Map-Reduce Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-chat-guardrail/README.md](cookbook/pocketflow-chat-guardrail/README.md)
- [cookbook/pocketflow-chat-guardrail/main.py](cookbook/pocketflow-chat-guardrail/main.py)
- [cookbook/pocketflow-chat-guardrail/requirements.txt](cookbook/pocketflow-chat-guardrail/requirements.txt)
- [cookbook/pocketflow-chat-guardrail/utils.py](cookbook/pocketflow-chat-guardrail/utils.py)
- [cookbook/pocketflow-map-reduce/README.md](cookbook/pocketflow-map-reduce/README.md)
- [cookbook/pocketflow-map-reduce/data/resume1.txt](cookbook/pocketflow-map-reduce/data/resume1.txt)
- [cookbook/pocketflow-map-reduce/data/resume2.txt](cookbook/pocketflow-map-reduce/data/resume2.txt)
- [cookbook/pocketflow-map-reduce/data/resume3.txt](cookbook/pocketflow-map-reduce/data/resume3.txt)
- [cookbook/pocketflow-map-reduce/data/resume4.txt](cookbook/pocketflow-map-reduce/data/resume4.txt)
- [cookbook/pocketflow-map-reduce/data/resume5.txt](cookbook/pocketflow-map-reduce/data/resume5.txt)
- [cookbook/pocketflow-map-reduce/flow.py](cookbook/pocketflow-map-reduce/flow.py)
- [cookbook/pocketflow-map-reduce/main.py](cookbook/pocketflow-map-reduce/main.py)
- [cookbook/pocketflow-map-reduce/nodes.py](cookbook/pocketflow-map-reduce/nodes.py)
- [cookbook/pocketflow-map-reduce/requirements.txt](cookbook/pocketflow-map-reduce/requirements.txt)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)

</details>



## Purpose and Scope

The Map-Reduce pattern is a data processing design pattern for handling large input datasets or generating large output datasets in PocketFlow applications. This pattern breaks computational tasks into smaller, independent parts that can be processed individually (map phase) and then aggregated into a final result (reduce phase).

For information about sequential task decomposition with fixed steps, see [Workflow Pattern](#3.2). For dynamic decision-making with tools, see [Agent Pattern](#3.1). For parallel execution optimizations, see [Async and Parallel Execution](#2.5).

---

## When to Use Map-Reduce

The Map-Reduce pattern is suitable when you have either large input data (e.g., multiple files to process) or large output data (e.g., multiple forms to fill), and there is a logical way to break the task into smaller, ideally independent parts.

Common scenarios include:
- **Document Processing**: Summarizing a collection of files or resumes [cookbook/pocketflow-map-reduce/nodes.py:6-23]().
- **Data Evaluation**: Running qualification criteria against multiple candidates [cookbook/pocketflow-map-reduce/nodes.py:26-65]().
- **Content Aggregation**: Combining individual summaries into a unified report [docs/design_pattern/mapreduce.md:38-52]().

Sources: [docs/design_pattern/mapreduce.md:10-14](), [cookbook/pocketflow-map-reduce/nodes.py:6-92]()

---

## Two-Phase Architecture

```mermaid
graph TB
    subgraph "Input"
        Input["Large Dataset<br/>(files, records, tasks)"]
    end
    
    subgraph "Map Phase: BatchNode"
        MapNode["BatchNode.exec(item)"]
        Item1["Item 1"]
        Item2["Item 2"]
        Item3["Item N"]
        
        Input --> MapNode
        MapNode --> Item1
        MapNode --> Item2
        MapNode --> Item3
    end
    
    subgraph "Reduce Phase: Node"
        ReduceNode["Node.exec(results)"]
        Item1 --> ReduceNode
        Item2 --> ReduceNode
        Item3 --> ReduceNode
    end
    
    subgraph "Output"
        Output["Final Result<br/>(summary, report, combined)"]
        ReduceNode --> Output
    end
```

**Figure 1: Map-Reduce Two-Phase Data Flow**

The pattern consists of two distinct phases:

| Phase | Node Type | Purpose | Input | Output |
|-------|-----------|---------|-------|--------|
| **Map** | `BatchNode` | Process individual items | List of items | List of results |
| **Reduce** | `Node` | Aggregate all results | List of results | Single combined result |

Sources: [docs/design_pattern/mapreduce.md:8-20](), [cookbook/pocketflow-map-reduce/nodes.py:26-92]()

---

## Core Implementation Components

### BatchNode Map Phase

The map phase uses `BatchNode` to process each item in the input collection. In PocketFlow, `BatchNode` implements a specific lifecycle where `exec()` is called iteratively for every item returned by `prep()`.

```mermaid
graph LR
    subgraph "BatchNode Lifecycle"
        Prep["BatchNode.prep(shared)"]
        Exec["BatchNode.exec(item)"]
        Post["BatchNode.post(shared, prep_res, exec_res_list)"]
        
        Prep -- "returns list" --> Exec
        Exec -- "called N times" --> Post
    end
    
    Shared[("Shared Store")]
    
    Shared -. "reads input" .-> Prep
    Post -. "writes results" .-> Shared
```

**Figure 2: BatchNode Execution Flow for Map Phase**

**Key Characteristics:**
- `prep(shared)`: Reads the dataset from the shared store and returns a list of items [docs/design_pattern/mapreduce.md:26-28]().
- `exec(item)`: Contains the core logic (often an LLM call) to process a single item [docs/design_pattern/mapreduce.md:30-33]().
- `post(shared, prep_res, exec_res_list)`: Receives the full list of results and persists them to the shared store for the next node [docs/design_pattern/mapreduce.md:35-36]().

Sources: [docs/design_pattern/mapreduce.md:25-36](), [cookbook/pocketflow-map-reduce/nodes.py:26-65]()

### Node Reduce Phase

The reduce phase uses a standard `Node` to aggregate results. Unlike the map phase, this node runs exactly once.

```mermaid
graph LR
    subgraph "Node Lifecycle"
        PrepR["Node.prep(shared)"]
        ExecR["Node.exec(results)"]
        PostR["Node.post(shared, prep_res, exec_res)"]
        
        PrepR --> ExecR
        ExecR --> PostR
    end
    
    SharedR[("Shared Store")]
    
    SharedR -. "reads map results" .-> PrepR
    PostR -. "writes final output" .-> SharedR
```

**Figure 3: Node Execution Flow for Reduce Phase**

**Key Characteristics:**
- `prep(shared)`: Retrieves the collection of processed results from the shared store [docs/design_pattern/mapreduce.md:39-40]().
- `exec(results)`: Performs mathematical aggregation, string concatenation, or a final "summary of summaries" LLM call [docs/design_pattern/mapreduce.md:42-49]().
- `post(shared, prep_res, exec_res)`: Finalizes the workflow by saving the consolidated result [docs/design_pattern/mapreduce.md:51-52]().

Sources: [docs/design_pattern/mapreduce.md:38-52](), [cookbook/pocketflow-map-reduce/nodes.py:68-105]()

---

## Implementation Example: Resume Screening

This example from the `pocketflow-map-reduce` cookbook demonstrates evaluating multiple resumes and producing a summary report.

### 1. Map Phase: EvaluateResumesNode
This node takes a list of resumes and evaluates each one against a set of criteria using an LLM.

```python
class EvaluateResumesNode(BatchNode):
    def prep(self, shared):
        # shared["resumes"] is a dict of {filename: content}
        return list(shared["resumes"].items())
    
    def exec(self, resume_item):
        filename, content = resume_item
        prompt = f"Evaluate the following resume... {content}"
        response = call_llm(prompt)
        # Parse YAML result...
        return (filename, result)

    def post(self, shared, prep_res, exec_res_list):
        # Store all individual evaluations
        shared["evaluations"] = {filename: result for filename, result in exec_res_list}
```
Sources: [cookbook/pocketflow-map-reduce/nodes.py:26-65]()

### 2. Reduce Phase: ReduceResultsNode
This node processes the dictionary of evaluations to calculate statistics and print a summary.

```python
class ReduceResultsNode(Node):
    def prep(self, shared):
        return shared["evaluations"]
    
    def exec(self, evaluations):
        qualified_count = 0
        total_count = len(evaluations)
        # Calculate percentages and filter names...
        return summary_dict

    def post(self, shared, prep_res, exec_res):
        shared["summary"] = exec_res
        print(f"Total candidates evaluated: {exec_res['total_candidates']}")
```
Sources: [cookbook/pocketflow-map-reduce/nodes.py:68-105]()

---

## Performance Optimization

By default, `BatchNode` processes items sequentially. For I/O-bound tasks like LLM API calls, performance can be significantly improved by using parallel execution.

| Node Type | Execution Mode | Best Use Case |
|-----------|----------------|---------------|
| `BatchNode` | Sequential | Local compute, order-dependent items |
| `AsyncParallelBatchNode` | Concurrent | LLM API calls, remote web requests |

In the document summarization example, the map phase can be accelerated by switching to a parallel node, allowing multiple LLM calls to happen simultaneously rather than waiting for each one to finish.

Sources: [docs/design_pattern/mapreduce.md:72](), [docs/core_abstraction/batch.md:1-42]()

---

## Implementation Checklist

- [ ] **Data Structure**: Ensure the data in `shared` is in a format (like a list or dict) that can be easily iterated over in the Map phase's `prep()` method.
- [ ] **Independence**: Verify that each item in the Map phase can be processed without knowledge of other items to avoid race conditions.
- [ ] **Result Persistence**: In the Map phase's `post()` method, store results in a way that the Reduce phase can easily access (e.g., a list of dictionaries).
- [ ] **Error Handling**: Use `exec_fallback` in the Map phase to ensure that one failed item doesn't crash the entire batch processing [docs/core_abstraction/node.md:70-71]().
- [ ] **Structured Output**: Use YAML code fences in LLM prompts within the Map phase to ensure results are easy to parse during the Reduce phase [docs/design_pattern/structure.md:52-55]().

Sources: [docs/design_pattern/mapreduce.md:20-70](), [docs/core_abstraction/node.md:70-75](), [docs/design_pattern/structure.md:52-55]()

---

# Page: Multi-Agent Systems

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-multi-agent/README.md](cookbook/pocketflow-multi-agent/README.md)
- [cookbook/pocketflow-multi-agent/main.py](cookbook/pocketflow-multi-agent/main.py)
- [cookbook/pocketflow-multi-agent/utils.py](cookbook/pocketflow-multi-agent/utils.py)
- [docs/_config.yml](docs/_config.yml)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)

</details>



Multi-agent systems in PocketFlow implement concurrent agent coordination through `asyncio.Queue` message passing. Multiple `AsyncFlow` instances run in parallel via `asyncio.gather()`, communicating through queues stored in the `shared` store.

See [Agent Pattern](3.1) for single-agent decision loops. See [Async and Parallel Execution](2.5) for basic async processing without agent coordination.

**Sources:** [docs/design_pattern/multi_agent.md:8-14]()

## Architecture Overview

Multi-agent systems use `AsyncFlow` for each agent, with `asyncio.Queue` objects in `shared` for message passing. `asyncio.gather()` runs all flows concurrently.

### Core Components

**Multi-Agent Runtime Architecture**
```mermaid
graph TB
    subgraph "Concurrent_Execution"
        main["main()"]
        gather["asyncio.gather()"]
        flow1["hinter_flow.run_async(shared)"]
        flow2["guesser_flow.run_async(shared)"]
        
        main --> gather
        gather --> flow1
        gather --> flow2
    end
    
    subgraph "Shared_Store"
        shared["shared = {}"]
        hq["shared['hinter_queue']<br/>asyncio.Queue()"]
        gq["shared['guesser_queue']<br/>asyncio.Queue()"]
        state["shared['target_word']<br/>shared['past_guesses']"]
        
        shared --> hq
        shared --> gq
        shared --> state
    end
    
    subgraph "Agent_Implementation"
        hinter["AsyncHinter(AsyncNode)"]
        guesser["AsyncGuesser(AsyncNode)"]
        
        prep["prep_async(shared)"]
        exec["exec_async(inputs)"]
        post["post_async(shared, prep_res, exec_res)"]
        
        hinter --> prep
        hinter --> exec
        hinter --> post
        
        guesser --> prep
        guesser --> exec
        guesser --> post
    end
    
    flow1 --> hinter
    flow2 --> guesser
    
    hinter -.-> hq
    hinter -.-> gq
    guesser -.-> hq
    guesser -.-> gq
```

**Sources:** [docs/design_pattern/multi_agent.md:22-32](), [docs/design_pattern/multi_agent.md:130-164](), [cookbook/pocketflow-multi-agent/main.py:5-61]()

### Communication Mechanisms

| Mechanism | Implementation | Example |
|-----------|----------------|---------|
| **Message Queue** | `await shared["queue"].get()` in `prep_async()` | `message = await message_queue.get()` |
| **Queue Write** | `await shared["queue"].put()` in `post_async()` | `await shared["guesser_queue"].put(exec_res)` |
| **Shared State** | Read/write `shared` dictionary | `shared["past_guesses"].append(exec_res)` |
| **Termination Signal** | Special message value | `"GAME_OVER"` to exit loop |

**Sources:** [docs/design_pattern/multi_agent.md:16-19](), [docs/design_pattern/multi_agent.md:82-103](), [cookbook/pocketflow-multi-agent/main.py:8-10]()

## Basic Agent Communication

### AgentNode Lifecycle

**Agent Message Processing Flow**
```mermaid
graph TB
    start["agent >> agent<br/>self-connection"]
    prep["prep_async(shared)"]
    get["message = await<br/>self.params['messages'].get()"]
    exec["exec_async(message)"]
    post["post_async(shared, prep_res, exec_res)"]
    action["return action"]
    
    start --> prep
    prep --> get
    get --> exec
    exec --> post
    post --> action
    action -->|"'continue'"| prep
    action -->|"'end'"| terminal["Flow terminates"]
```

### Implementation Pattern

```python
class AgentNode(AsyncNode):
    async def prep_async(self, _):
        # Access queue from params or shared
        message_queue = self.params["messages"]
        message = await message_queue.get()
        return message

    async def exec_async(self, message):
        # Process message via LLM
        return call_llm(f"Process: {message}")
    
    async def post_async(self, shared, prep_res, exec_res):
        # Return "continue" to loop back to self
        return "continue"
```

| Method | Purpose | Queue Operation |
|--------|---------|-----------------|
| `prep_async()` | Retrieve message | `await queue.get()` |
| `exec_async()` | Process message | No queue operations |
| `post_async()` | Send response | `await queue.put()` |

**Sources:** [docs/design_pattern/multi_agent.md:22-32](), [docs/design_pattern/multi_agent.md:154-157](), [cookbook/pocketflow-multi-agent/main.py:5-31]()

### Setup and Execution

**Multi-Agent Initialization**
```mermaid
graph TB
    subgraph "Initialization"
        queue["message_queue = asyncio.Queue()"]
        shared["shared = {}"]
        params["flow.set_params({'messages': message_queue})"]
    end
    
    subgraph "Concurrent_Execution"
        gather["asyncio.gather()"]
        flow_run["flow.run_async(shared)"]
        sender["send_system_messages(message_queue)"]
    end
    
    queue --> params
    shared --> flow_run
    params --> flow_run
    
    flow_run --> gather
    sender --> gather
```

**Sources:** [docs/design_pattern/multi_agent.md:50-62]()

## Taboo Game Example

The Taboo game demonstrates bidirectional communication where two agents (`AsyncHinter` and `AsyncGuesser`) exchange information via two separate queues.

**Taboo Game Data Flow**
```mermaid
graph TB
    subgraph "AsyncHinter_Flow"
        h_prep["AsyncHinter.prep_async"]
        h_get["await shared['hinter_queue'].get()"]
        h_exec["AsyncHinter.exec_async<br/>call_llm(hint_prompt)"]
        h_post["AsyncHinter.post_async"]
        h_put["await shared['guesser_queue'].put(hint)"]
        
        h_prep --> h_get
        h_get --> h_exec
        h_exec --> h_post
        h_post --> h_put
    end
    
    subgraph "AsyncGuesser_Flow"
        g_prep["AsyncGuesser.prep_async"]
        g_get["await shared['guesser_queue'].get()"]
        g_exec["AsyncGuesser.exec_async<br/>call_llm(guess_prompt)"]
        g_post["AsyncGuesser.post_async"]
        g_put["await shared['hinter_queue'].put(guess)"]
        
        g_prep --> g_get
        g_get --> g_exec
        g_exec --> g_post
        g_post --> g_put
    end
    
    subgraph "Shared_State"
        target["shared['target_word']"]
        forbidden["shared['forbidden_words']"]
        past["shared['past_guesses']"]
    end
    
    h_put --> g_get
    g_put --> h_get
    
    h_exec -.reads.-> target
    h_exec -.reads.-> forbidden
    h_exec -.reads.-> past
    
    g_post -.writes.-> past
```

**Sources:** [docs/design_pattern/multi_agent.md:79-128](), [cookbook/pocketflow-multi-agent/main.py:5-61]()

### Agent Implementation

The `AsyncHinter` generates hints based on the target word and forbidden list [cookbook/pocketflow-multi-agent/main.py:5-31](). The `AsyncGuesser` attempts to identify the word based on the hint [cookbook/pocketflow-multi-agent/main.py:33-60]().

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `shared["hinter_queue"]` | Hinter receives guesses | [cookbook/pocketflow-multi-agent/main.py:8]() |
| `shared["guesser_queue"]` | Guesser receives hints | [cookbook/pocketflow-multi-agent/main.py:36]() |
| `shared["target_word"]` | Word to be guessed | [cookbook/pocketflow-multi-agent/main.py:65]() |
| `shared["past_guesses"]` | Tracking history | [cookbook/pocketflow-multi-agent/main.py:56]() |
| `"GAME_OVER"` signal | Termination coordination | [cookbook/pocketflow-multi-agent/main.py:50]() |

## Implementation Patterns

### Self-Connecting Nodes

Agents loop indefinitely by connecting to themselves using action-based routing [docs/design_pattern/multi_agent.md:31]().

**Self-Connection Pattern**
```mermaid
graph LR
    node["AsyncNode instance"]
    continue["post_async() returns<br/>'continue'"]
    end["post_async() returns<br/>'end'"]
    
    node --> continue
    continue -->|"node - 'continue' >> node"| node
    node --> end
    end --> terminal["Flow terminates"]
```

### Action-Based Loop Control

```python
# Setup self-connection
hinter = AsyncHinter()
hinter - "continue" >> hinter  # Loop on "continue" action [cookbook/pocketflow-multi-agent/main.py:88]()

# Control loop from post_async()
async def post_async(self, shared, prep_res, exec_res):
    if exec_res is None:
        return "end"  # Terminate flow [cookbook/pocketflow-multi-agent/main.py:28]()
    return "continue" # Loop back to self [cookbook/pocketflow-multi-agent/main.py:31]()
```

### Concurrent Execution with asyncio.gather()

Multiple `AsyncFlow` instances run in parallel, sharing the same `shared` dictionary [cookbook/pocketflow-multi-agent/main.py:92-95]().

```python
# Create separate flows
hinter_flow = AsyncFlow(start=hinter)
guesser_flow = AsyncFlow(start=guesser)

# Run concurrently
await asyncio.gather(
    hinter_flow.run_async(shared),
    guesser_flow.run_async(shared)
)
```

**Sources:** [docs/design_pattern/multi_agent.md:158-164](), [cookbook/pocketflow-multi-agent/main.py:84-95]()

## Best Practices

### When to Use Multi-Agent Systems

Multi-agent systems add complexity and should be used judiciously:

- **Use**: When tasks require genuine parallelism or specialized roles [docs/design_pattern/multi_agent.md:10]().
- **Use**: When agents need to communicate progress dynamically [docs/design_pattern/multi_agent.md:10]().
- **Avoid**: For simple sequential workflows (use [Workflow Pattern](3.2) instead).
- **Avoid**: When a single agent with decision loops suffices (use [Agent Pattern](3.1) instead) [docs/design_pattern/multi_agent.md:13]().

### Design Considerations

1. **Termination Coordination**: Implement clear shutdown signals (like `"GAME_OVER"`) to ensure all concurrent flows exit [cookbook/pocketflow-multi-agent/main.py:9-10]().
2. **State Synchronization**: Use `asyncio.Queue` for ordered message passing rather than relying solely on shared dictionary mutations to avoid race conditions [docs/design_pattern/multi_agent.md:11]().
3. **Non-blocking I/O**: Use `AsyncNode` to ensure that waiting for a message or an LLM response doesn't block other agents [docs/design_pattern/multi_agent.md:22]().

**Sources:** [docs/design_pattern/multi_agent.md:13-14](), [cookbook/pocketflow-multi-agent/main.py:5-61]()

---

# Page: Chain-of-Thought Reasoning

# Chain-of-Thought Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-thinking/README.md](cookbook/pocketflow-thinking/README.md)
- [cookbook/pocketflow-thinking/design.md](cookbook/pocketflow-thinking/design.md)
- [cookbook/pocketflow-thinking/flow.py](cookbook/pocketflow-thinking/flow.py)
- [cookbook/pocketflow-thinking/main.py](cookbook/pocketflow-thinking/main.py)
- [cookbook/pocketflow-thinking/nodes.py](cookbook/pocketflow-thinking/nodes.py)
- [cookbook/pocketflow-thinking/requirements.txt](cookbook/pocketflow-thinking/requirements.txt)
- [cookbook/pocketflow-thinking/utils.py](cookbook/pocketflow-thinking/utils.py)

</details>



## Purpose

This document describes the **Chain-of-Thought** design pattern in PocketFlow, which enables Large Language Models to solve complex reasoning problems through externally orchestrated, iterative step-by-step thinking. This pattern uses a self-looping node to manage a structured reasoning process where each iteration evaluates previous work, executes the next planned step, and refines the overall plan.

For basic agent patterns with tool calling, see [Agent Pattern](#3.1). For multi-step sequential workflows without iterative refinement, see [Workflow Pattern](#3.2). For structured output techniques used within this pattern, see [Structured Output](#3.7).

Sources: [cookbook/pocketflow-thinking/README.md:1-7](), [cookbook/pocketflow-thinking/design.md:3-12]()

---

## Pattern Overview

Chain-of-Thought reasoning differs from standard prompting techniques by providing **external orchestration** of the LLM's reasoning process. Rather than asking the model to "think step by step" in a single prompt, this pattern implements a deliberate loop where each iteration:

1.  **Evaluates** the correctness of the previous reasoning step [cookbook/pocketflow-thinking/README.md:56]().
2.  **Executes** the next pending step from a maintained plan [cookbook/pocketflow-thinking/README.md:57]().
3.  **Refines** the plan by adding sub-steps or correcting errors [cookbook/pocketflow-thinking/README.md:59]().
4.  **Updates** step statuses and records results [cookbook/pocketflow-thinking/README.md:58]().
5.  **Continues** or terminates based on plan completion (`next_thought_needed`) [cookbook/pocketflow-thinking/README.md:60]().

This approach is particularly valuable for problems that require extended reasoning, error correction, and systematic decomposition.

Sources: [cookbook/pocketflow-thinking/README.md:48-62](), [cookbook/pocketflow-thinking/design.md:4-11]()

---

## Comparison with Alternative Approaches

| Approach | Characteristics | Use Case |
| :--- | :--- | :--- |
| **Standard Prompting** | Single prompt with "think step by step" instruction | Simple problems, when reasoning depth isn't critical |
| **Native Thinking Modes** | Built-in extended reasoning (Claude 3.7, GPT-o1) | When using models with native thinking capabilities |
| **External Orchestration** | Framework-managed iterative loop with plan maintenance | When implementing structured reasoning with any LLM, or when you need control over the reasoning process |

The external orchestration approach provides:
*   **Transparency**: Each reasoning step is visible and traceable [cookbook/pocketflow-thinking/README.md:12]().
*   **Control**: The framework enforces systematic plan execution [cookbook/pocketflow-thinking/README.md:62]().
*   **Flexibility**: Works with any capable instruction-following LLM [cookbook/pocketflow-thinking/README.md:68]().
*   **Debuggability**: Plan evolution can be inspected and modified [cookbook/pocketflow-thinking/README.md:90]().

Sources: [cookbook/pocketflow-thinking/README.md:64-90]()

---

## Implementation Architecture

### Flow Structure

The Chain-of-Thought pattern uses a minimalist flow with a single self-looping node connected via the `continue` action.

**Diagram: Chain-of-Thought Flow Architecture**

```mermaid
graph LR
    Start["Flow Start"] --> ChainOfThoughtNode["ChainOfThoughtNode"]
    ChainOfThoughtNode -->|"action: continue"| ChainOfThoughtNode
    ChainOfThoughtNode -->|"action: end"| Terminal["Flow Terminal"]
```

Sources: [cookbook/pocketflow-thinking/flow.py:9-12](), [cookbook/pocketflow-thinking/design.md:16-19]()

### Code Structure Mapping

**Diagram: File and Component Relationships**

```mermaid
graph TB
    main_py["main.py<br/>Entry point"] --> flow_py["flow.py<br/>create_chain_of_thought_flow()"]
    flow_py --> nodes_py["nodes.py<br/>ChainOfThoughtNode"]
    nodes_py --> utils_py["utils.py<br/>call_llm()"]
    
    nodes_py --> format_plan["format_plan()<br/>Display formatter"]
    nodes_py --> format_plan_for_prompt["format_plan_for_prompt()<br/>Prompt formatter"]
    
    ChainOfThoughtNode_class["ChainOfThoughtNode<br/>(inherits Node)"] --> prep_method["prep(shared)<br/>Extract & format state"]
    ChainOfThoughtNode_class --> exec_method["exec(prep_res)<br/>LLM reasoning call"]
    ChainOfThoughtNode_class --> post_method["post(shared, prep_res, exec_res)<br/>Update state & route"]
    
    nodes_py --> ChainOfThoughtNode_class
```

Sources: [cookbook/pocketflow-thinking/main.py:1-33](), [cookbook/pocketflow-thinking/flow.py:1-13](), [cookbook/pocketflow-thinking/nodes.py:66-262]()

---

## Node Lifecycle and Execution

The `ChainOfThoughtNode` implements the standard PocketFlow node lifecycle with specialized logic for iterative reasoning:

### prep() - State Extraction and Formatting

**Responsibilities:**
*   Retrieves `problem`, `thoughts`, and `current_thought_number` from the `shared` store [cookbook/pocketflow-thinking/nodes.py:68-70]().
*   Increments the thought counter [cookbook/pocketflow-thinking/nodes.py:72]().
*   Formats previous thoughts and plans into readable text for the LLM prompt [cookbook/pocketflow-thinking/nodes.py:75-94]().
*   Extracts the last plan structure for prompt context [cookbook/pocketflow-thinking/nodes.py:105]().

**Key Data Returned to exec():**

```python
{
    "problem": problem,
    "thoughts_text": thoughts_text,
    "last_plan_text": last_plan_text_for_prompt,
    "last_plan_structure": last_plan_structure,
    "current_thought_number": current_thought_number + 1,
    "is_first_thought": not thoughts
}
```

Sources: [cookbook/pocketflow-thinking/nodes.py:67-114](), [cookbook/pocketflow-thinking/design.md:60-64]()

### exec() - LLM Orchestration

**Responsibilities:**
*   Constructs a detailed prompt with instructions for evaluating the previous thought, executing the next step, and maintaining the YAML plan structure [cookbook/pocketflow-thinking/nodes.py:126-193]().
*   Calls `call_llm()` (using `anthropic` client by default) with the constructed prompt [cookbook/pocketflow-thinking/nodes.py:196]().
*   Parses YAML response from the LLM [cookbook/pocketflow-thinking/nodes.py:199]().
*   Validates required fields (`current_thinking`, `planning`, `next_thought_needed`) using assertions [cookbook/pocketflow-thinking/nodes.py:202-209]().

**Diagram: exec() Processing Flow**

```mermaid
flowchart TD
    Start["exec(prep_res)"] --> BuildPrompt["Build prompt with:<br/>- Problem<br/>- Thought history<br/>- Instructions<br/>- YAML Format spec"]
    BuildPrompt --> CallLLM["call_llm(prompt)"]
    CallLLM --> ParseYAML["Extract and parse<br/>YAML block"]
    ParseYAML --> Validate["Validate fields:<br/>- current_thinking<br/>- planning (list)<br/>- next_thought_needed"]
    Validate --> AddMeta["Add thought_number<br/>to result"]
    AddMeta --> Return["Return thought_data"]
```

Sources: [cookbook/pocketflow-thinking/nodes.py:116-213](), [cookbook/pocketflow-thinking/design.md:65-74](), [cookbook/pocketflow-thinking/utils.py:4-13]()

### post() - State Update and Routing

**Responsibilities:**
*   Appends the new thought result to `shared["thoughts"]` [cookbook/pocketflow-thinking/nodes.py:217]().
*   Checks the `next_thought_needed` flag from the LLM response [cookbook/pocketflow-thinking/nodes.py:244]().
*   On termination (`False`): Stores `current_thinking` as `shared["solution"]` and returns `"end"` [cookbook/pocketflow-thinking/nodes.py:245-253]().
*   Otherwise: Returns `"continue"` to trigger the next loop iteration [cookbook/pocketflow-thinking/nodes.py:262]().

Sources: [cookbook/pocketflow-thinking/nodes.py:216-262](), [cookbook/pocketflow-thinking/design.md:75-84]()

---

## Data Structures

### Shared Store Schema

**Diagram: Shared Store Structure**

```mermaid
graph TB
    shared["shared = {}"] --> problem["problem: str"]
    shared --> thoughts["thoughts: list[dict]"]
    shared --> counter["current_thought_number: int"]
    shared --> solution["solution: str or None"]
    
    thoughts --> thought1["Thought 1"]
    
    thought1 --> t1_num["thought_number: int"]
    thought1 --> t1_thinking["current_thinking: str"]
    thought1 --> t1_planning["planning: list[dict]"]
    thought1 --> t1_flag["next_thought_needed: bool"]
```

Sources: [cookbook/pocketflow-thinking/design.md:27-44](), [cookbook/pocketflow-thinking/main.py:21-27]()

### Plan Structure

Each plan is a list of step dictionaries supporting nested sub-steps.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `description` | `str` | Description of the step |
| `status` | `str` | `"Pending"`, `"Done"`, or `"Verification Needed"` |
| `result` | `str` (opt) | Concise summary when status is `"Done"` |
| `sub_steps` | `list[dict]` (opt) | Nested list of sub-step dictionaries |

Sources: [cookbook/pocketflow-thinking/design.md:48-55](), [cookbook/pocketflow-thinking/nodes.py:13-30]()

---

## Practical Example: Jane Street Problem

The implementation solves the Jane Street "odd number of rolls" die problem [cookbook/pocketflow-thinking/README.md:72-74]().

**Diagram: Reasoning Process Evolution**

```mermaid
stateDiagram-v2
    [*] --> Thought1: Initialize Plan
    Thought1 --> Thought2: Execute Markov Step
    Thought2 --> Thought3: Refine Plan
    Thought3 --> Thought4: Pivot Strategy
    Thought4 --> ThoughtN: Solve Equations
    ThoughtN --> Final: Conclusion
    Final --> [*]: End Flow
```

Key Trace Events:
1.  **Thought 1**: Understands problem, identifies Markov chain states [cookbook/pocketflow-thinking/README.md:114]().
2.  **Thought 2**: Defines transition probabilities [cookbook/pocketflow-thinking/README.md:126]().
3.  **Self-Correction**: Models can detect arithmetic errors in Thought evaluation and add "Verification Needed" marks [cookbook/pocketflow-thinking/nodes.py:133]().

Sources: [cookbook/pocketflow-thinking/README.md:92-127](), [cookbook/pocketflow-thinking/nodes.py:130-136]()

---

## Implementation Details

### Prompt Engineering

The `exec` method constructs a prompt that enforces specific logic:
*   **Evaluation**: "Address errors first" from previous thoughts [cookbook/pocketflow-thinking/nodes.py:130]().
*   **Sub-steps**: Break down complex "Pending" steps into nested lists [cookbook/pocketflow-thinking/nodes.py:134]().
*   **Termination**: Progress toward a "Conclusion" step [cookbook/pocketflow-thinking/nodes.py:136]().

### Formatting Helpers

*   `format_plan`: Recursively builds a string for console display, including statuses and marks [cookbook/pocketflow-thinking/nodes.py:8-41]().
*   `format_plan_for_prompt`: Provides a simplified view to save tokens while maintaining structure for the LLM [cookbook/pocketflow-thinking/nodes.py:44-63]().

Sources: [cookbook/pocketflow-thinking/nodes.py:8-63]()

### Validation and Parsing

The node uses `yaml.safe_load` to parse the LLM's structured response [cookbook/pocketflow-thinking/nodes.py:199](). It asserts the presence of the `planning` list to ensure the orchestration logic can continue [cookbook/pocketflow-thinking/nodes.py:208]().

Sources: [cookbook/pocketflow-thinking/nodes.py:199-209]()

---

# Page: Structured Output

# Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-structured-output/README.md](cookbook/pocketflow-structured-output/README.md)
- [cookbook/pocketflow-structured-output/data.txt](cookbook/pocketflow-structured-output/data.txt)
- [cookbook/pocketflow-structured-output/main.py](cookbook/pocketflow-structured-output/main.py)
- [cookbook/pocketflow-structured-output/requirements.txt](cookbook/pocketflow-structured-output/requirements.txt)
- [cookbook/pocketflow-structured-output/utils.py](cookbook/pocketflow-structured-output/utils.py)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)

</details>



## Purpose and Scope

This document covers techniques for enforcing structured output formats (YAML/JSON) from Large Language Models in PocketFlow applications. It details prompt engineering strategies, validation patterns, schema enforcement, and integration with the `Node` retry mechanism to ensure reliable parsing of LLM responses into dictionaries, lists, and typed data structures.

For general LLM integration techniques, see [5.1](). For using structured output in agent decision-making, see [3.1](). For handling errors and retries in node execution, see [2.2]().

---

## Motivation

LLMs generate natural language text by default, but many application workflows require **predictable data structures** for downstream processing. Common requirements include:

- **Decision routing** in agent systems (action names and parameters) [docs/design_pattern/agent.md:19-20]()
- **Data extraction** from unstructured text (resumes, forms, metadata) [cookbook/pocketflow-structured-output/main.py:14-17]()
- **Configuration generation** (settings, API calls, database queries) [docs/design_pattern/structure.md:41-48]()
- **Multi-field validation** (ensuring required keys exist before continuing workflow) [cookbook/pocketflow-structured-output/main.py:77-89]()

Without structured output, parsing LLM responses requires fragile regular expressions. Structured output provides **type safety** and **schema validation** at the LLM response boundary.

**Sources:** [docs/design_pattern/structure.md:1-49](), [cookbook/pocketflow-structured-output/main.py:14-17]()

---

## Use Case Examples

### Resume Data Extraction
Extracting contact info and experience into a machine-readable format from a text file [cookbook/pocketflow-structured-output/data.txt:1-60]().

```yaml
name: JOHN SMTIH
email: johnsmtih1983@gnail.com
experience:
- {title: SALES MANAGER, company: ABC Corportaion}
- {title: ASST. MANAGER, company: XYZ Industries}
skill_indexes: [0, 1, 2, 3, 4]
```

### Agent Action Selection
Directing the [Flow]() between nodes based on reasoning [docs/design_pattern/agent.md:19-20]().

```yaml
thinking: |
    The user asked for the 2024 Nobel Prize winner. I don't have this in my
    training data, so I need to search the web.
action: search
parameters:
    query: "Nobel Prize in Physics 2024 winner"
```

**Sources:** [cookbook/pocketflow-structured-output/main.py:65-71](), [docs/design_pattern/agent.md:44-50](), [docs/design_pattern/structure.md:19-49]()

---

## Structured Output Lifecycle

### Data Flow Diagram

```mermaid
flowchart TB
    Prompt["Prompt Construction<br/>(Include format instructions + examples)"]
    LLM["LLM Generation<br/>(call_llm returns string)"]
    Extract["String Extraction<br/>(response.split('```yaml')[1])"]
    Parse["YAML/JSON Parsing<br/>(yaml.safe_load)"]
    Validate["Schema Validation<br/>(assert statements)"]
    Success["Use Structured Data<br/>(Access dict keys)"]
    Retry["Node Retry<br/>(exec() fails, re-attempts)"]
    
    Prompt --> LLM
    LLM --> Extract
    Extract --> Parse
    Parse --> Validate
    Validate -->|Valid| Success
    Validate -->|AssertionError| Retry
    Parse -->|ParseError| Retry
    Retry --> Prompt
    
    Success -.writes to.-> SharedStore["shared['structured_data']<br/>shared['action']"]
```

**Diagram: Complete flow from prompt to validated structured data, with Node retry integration**

**Sources:** [docs/design_pattern/structure.md:58-84](), [docs/design_pattern/agent.md:96-106](), [cookbook/pocketflow-structured-output/main.py:71-91]()

---

## YAML vs JSON: Why YAML is Preferred

### The Escaping Problem
Modern LLMs struggle with proper escaping in JSON strings. YAML's block literal syntax (`|`) eliminates this issue by allowing natural newlines and quotes without backslashes [docs/design_pattern/structure.md:89-114]().

### Code Entity Mapping

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Text["'Alice said: \"Hello Bob.\"'"]
    end
    
    subgraph CodeEntity["Code Entity Space (Python/YAML)"]
        YAMLParser["yaml.safe_load()"]
        JSONParser["json.loads()"]
        NodeExec["Node.exec()"]
    end
    
    Text -- "Needs escaping \"\\\"\"" --> JSONParser
    Text -- "Uses block literal '|'" --> YAMLParser
    YAMLParser -- "Returns Dict" --> NodeExec
    JSONParser -- "Often Fails" --> NodeExec
```

**Diagram: Associating parsing utilities with data handling strategies**

**Sources:** [docs/design_pattern/structure.md:93-114](), [cookbook/pocketflow-structured-output/main.py:74-91]()

---

## Implementation Pattern

### The ResumeParserNode Pattern
The `ResumeParserNode` in the structured output cookbook demonstrates the complete pattern of preparation, execution with validation, and storage [cookbook/pocketflow-structured-output/main.py:6-102]().

1.  **`prep(shared)`**: Retrieves the raw text and target schemas [cookbook/pocketflow-structured-output/main.py:7-12]().
2.  **`exec(prep_res)`**: 
    - Constructs a prompt with explicit `YAML Output Requirements` [cookbook/pocketflow-structured-output/main.py:38-43]().
    - Calls `call_llm` [cookbook/pocketflow-structured-output/main.py:69]().
    - Extracts the YAML block using string splitting [cookbook/pocketflow-structured-output/main.py:73]().
    - Validates structure using `assert` statements [cookbook/pocketflow-structured-output/main.py:78-88]().
3.  **`post(shared, prep_res, exec_res)`**: Stores the validated dictionary into `shared["structured_data"]` [cookbook/pocketflow-structured-output/main.py:93-95]().

### Node Retry Integration
By using `assert` within `exec()`, developers can trigger the `Node`'s built-in retry mechanism. If an assertion fails, the node will re-run `exec()` up to `max_retries` times [docs/core_abstraction/node.md:41-56]().

```python
# Defined in main.py
parser_node = ResumeParserNode(max_retries=3, wait=10)
```

**Sources:** [cookbook/pocketflow-structured-output/main.py:6-134](), [docs/core_abstraction/node.md:41-56]()

---

## Prompt Engineering for Structure

To ensure high-performance structured output, follow these instructions within the prompt:

| Instruction | Purpose | Code Reference |
| :--- | :--- | :--- |
| **Code Fences** | Clear delimiters for parsing | `split("```yaml")[1]` [cookbook/pocketflow-structured-output/main.py:73]() |
| **Example Format** | Provides a few-shot template | `Example Format: ...` [cookbook/pocketflow-structured-output/main.py:45-65]() |
| **Type Constraints** | Forces specific data types | `Extract experience (list of objects)` [cookbook/pocketflow-structured-output/main.py:41]() |
| **YAML Comments** | Forces LLM to "think" or explain | `# Found name at top` [cookbook/pocketflow-structured-output/main.py:43]() |

**Sources:** [cookbook/pocketflow-structured-output/main.py:25-68](), [docs/design_pattern/agent.md:41-50]()

---

## Validation Strategies

### Basic Assertions
Simple checks to ensure keys exist and types are correct.
```python
assert "name" in structured_result, "Missing 'name'"
assert isinstance(structured_result.get("experience"), list)
```
**Sources:** [cookbook/pocketflow-structured-output/main.py:78-85]()

### Schema Enforcement (Pydantic)
While not in the core, Pydantic is recommended for complex validation [docs/design_pattern/structure.md:86-87]().

### Graceful Fallback
If retries fail, `exec_fallback` can provide a default structure to prevent the entire flow from crashing [docs/core_abstraction/node.md:65-75]().

**Sources:** [docs/core_abstraction/node.md:65-75](), [docs/design_pattern/structure.md:86-87]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-chat-memory/README.md](cookbook/pocketflow-chat-memory/README.md)
- [cookbook/pocketflow-chat-memory/flow.py](cookbook/pocketflow-chat-memory/flow.py)
- [cookbook/pocketflow-chat-memory/main.py](cookbook/pocketflow-chat-memory/main.py)
- [cookbook/pocketflow-chat-memory/nodes.py](cookbook/pocketflow-chat-memory/nodes.py)
- [cookbook/pocketflow-chat-memory/requirements.txt](cookbook/pocketflow-chat-memory/requirements.txt)
- [cookbook/pocketflow-chat-memory/utils/__init__.py](cookbook/pocketflow-chat-memory/utils/__init__.py)
- [cookbook/pocketflow-chat-memory/utils/call_llm.py](cookbook/pocketflow-chat-memory/utils/call_llm.py)
- [cookbook/pocketflow-chat-memory/utils/get_embedding.py](cookbook/pocketflow-chat-memory/utils/get_embedding.py)
- [cookbook/pocketflow-chat-memory/utils/vector_index.py](cookbook/pocketflow-chat-memory/utils/vector_index.py)
- [cookbook/pocketflow-chat/README.md](cookbook/pocketflow-chat/README.md)
- [cookbook/pocketflow-chat/main.py](cookbook/pocketflow-chat/main.py)
- [cookbook/pocketflow-chat/requirements.txt](cookbook/pocketflow-chat/requirements.txt)
- [cookbook/pocketflow-chat/utils.py](cookbook/pocketflow-chat/utils.py)
- [docs/_config.yml](docs/_config.yml)

</details>



Memory management enables stateful LLM applications by maintaining context across interactions. This document covers **short-term memory** (conversation history within a session) and **long-term memory** (persistent storage and vector retrieval), along with strategies for managing LLM context windows using PocketFlow's Shared Store.

---

## Memory Types and Architecture

PocketFlow implements memory through the **Shared Store** pattern. Since the `shared` dictionary is passed to every node, it serves as the central repository for session state, conversation history, and references to external storage like vector indexes.

### Code Entity Space: Memory Flow

The following diagram maps the logical flow of memory to specific code entities within the `pocketflow-chat-memory` implementation.

```mermaid
graph TB
    subgraph "In-Memory (Short-Term)"
        Shared["shared dict"]
        Messages["shared['messages']<br/>List of dicts"]
        Recent["Sliding Window<br/>shared['messages'][-6:]"]
    end
    
    subgraph "Persistent/Vector (Long-Term)"
        FAISS["faiss.IndexFlatL2<br/>shared['vector_index']"]
        Items["shared['vector_items']<br/>Archive of past pairs"]
    end

    subgraph "Node Operations"
        GetUser["GetUserQuestionNode<br/>Input -> shared['messages']"]
        Retrieve["RetrieveNode<br/>Query FAISS -> Context"]
        Answer["AnswerNode<br/>LLM(Recent + Context)"]
        Embed["EmbedNode<br/>Archive -> FAISS"]
    end

    GetUser -- "append" --> Messages
    Messages -- "slice" --> Recent
    Recent -- "input to" --> Answer
    Messages -- "pop oldest" --> Embed
    Embed -- "add_vector()" --> FAISS
    Embed -- "append" --> Items
    Retrieve -- "search_vectors()" --> FAISS
    Retrieve -- "get item" --> Items
    Items -- "context" --> Answer
```

**Sources:** [cookbook/pocketflow-chat-memory/nodes.py:6-35](), [cookbook/pocketflow-chat-memory/nodes.py:131-143](), [cookbook/pocketflow-chat-memory/utils/vector_index.py:4-15]()

---

## Short-term Memory: Conversation History

Short-term memory maintains immediate context. In a simple chat, this is often a self-looping node that appends to a list.

### Simple History Pattern
In the basic chat example, a single `ChatNode` manages the entire lifecycle of short-term memory within its `prep` and `post` methods.

*   **Initialization**: Done in `prep` if the key is missing [cookbook/pocketflow-chat/main.py:7-9]().
*   **Update**: User input is appended in `prep` [cookbook/pocketflow-chat/main.py:19](), and assistant responses are appended in `post` [cookbook/pocketflow-chat/main.py:41]().
*   **Looping**: The flow uses the `- "continue" >>` operator to return to the same node [cookbook/pocketflow-chat/main.py:48]().

### Sliding Window Implementation
To prevent context window overflow, the `AnswerNode` in the memory-enhanced example limits the "active" history to the 3 most recent conversation pairs (6 messages).

```python
# From AnswerNode.prep
recent_messages = shared["messages"][-6:] if len(shared["messages"]) > 6 else shared["messages"]
```
**Sources:** [cookbook/pocketflow-chat-memory/nodes.py:43-44](), [cookbook/pocketflow-chat/main.py:4-44]()

---

## Long-term Memory: Vector Retrieval

When conversations grow long, older messages are moved from the active `shared["messages"]` list to a long-term vector store.

### The Archiving Process (EmbedNode)
The `EmbedNode` handles the transition from short-term to long-term memory.
1.  **Extract**: It pops the oldest pair from `shared["messages"]` [cookbook/pocketflow-chat-memory/nodes.py:100-102]().
2.  **Embed**: It converts the text to a vector using `get_embedding` [cookbook/pocketflow-chat-memory/nodes.py:117]().
3.  **Index**: It adds the vector to a FAISS index stored in `shared["vector_index"]` [cookbook/pocketflow-chat-memory/nodes.py:136]().

### The Retrieval Process (RetrieveNode)
Before generating an answer, the `RetrieveNode` looks for relevant past context:
1.  **Query**: It takes the latest user message [cookbook/pocketflow-chat-memory/nodes.py:152-153]().
2.  **Search**: It performs a similarity search against the FAISS index [cookbook/pocketflow-chat-memory/nodes.py:182]().
3.  **Inject**: The result is placed back into `shared["retrieved_conversation"]` for the `AnswerNode` to consume [cookbook/pocketflow-chat-memory/nodes.py:198]().

**Sources:** [cookbook/pocketflow-chat-memory/nodes.py:93-143](), [cookbook/pocketflow-chat-memory/nodes.py:145-200](), [cookbook/pocketflow-chat-memory/utils/vector_index.py:17-41]()

---

## Data Flow: Memory Management Loop

This diagram illustrates how data moves between the Shared Store and external utilities during a single turn of a memory-enabled chat.

```mermaid
sequenceDiagram
    participant S as Shared Store (dict)
    participant N as Nodes (prep/exec/post)
    participant V as Vector Utilities (FAISS/OpenAI)

    Note over N: GetUserQuestionNode
    N->>S: Append User Message to ["messages"]
    
    Note over N: RetrieveNode
    S->>N: Provide latest message
    N->>V: get_embedding(query)
    V-->>N: Vector
    N->>V: search_vectors(shared["vector_index"], Vector)
    V-->>N: Closest Index
    N->>S: Set ["retrieved_conversation"]
    
    Note over N: AnswerNode
    S->>N: Get ["messages"][-6:] + ["retrieved_conversation"]
    N->>V: call_llm(context)
    V-->>N: Response
    N->>S: Append Assistant Message to ["messages"]
    
    Note over N: EmbedNode (Conditional)
    S->>N: Pop oldest pair if len > 6
    N->>V: get_embedding(pair)
    N->>V: add_vector(shared["vector_index"], Vector)
    N->>S: Update ["vector_items"] archive
```

**Sources:** [cookbook/pocketflow-chat-memory/flow.py:19-27](), [cookbook/pocketflow-chat-memory/nodes.py:37-91](), [cookbook/pocketflow-chat-memory/utils/get_embedding.py:5-17]()

---

## Implementation Reference

### Key Memory Functions
The following utility functions facilitate the connection between the PocketFlow nodes and the underlying storage/embedding logic.

| Function | File | Purpose |
| :--- | :--- | :--- |
| `create_index` | [cookbook/pocketflow-chat-memory/utils/vector_index.py:4]() | Initializes a `faiss.IndexFlatL2` for vector storage. |
| `add_vector` | [cookbook/pocketflow-chat-memory/utils/vector_index.py:7]() | Reshapes a list/array and inserts it into the FAISS index. |
| `search_vectors` | [cookbook/pocketflow-chat-memory/utils/vector_index.py:17]() | Performs a k-nearest neighbor search on the index. |
| `get_embedding` | [cookbook/pocketflow-chat-memory/utils/get_embedding.py:5]() | Calls OpenAI API to generate a 1536-dimension vector. |
| `call_llm` | [cookbook/pocketflow-chat-memory/utils/call_llm.py:4]() | Standard wrapper for chat completion with context. |

### Context Window Strategy
The framework encourages a "Total Context" approach where the LLM prompt is constructed from multiple sources within the `AnswerNode.prep` method:
1.  **System Prompt**: Instructions for using retrieved data [cookbook/pocketflow-chat-memory/nodes.py:51-53]().
2.  **Retrieved Context**: 1 relevant past pair from the vector store [cookbook/pocketflow-chat-memory/nodes.py:54]().
3.  **Recent History**: The last 3 conversation pairs [cookbook/pocketflow-chat-memory/nodes.py:61]().

**Sources:** [cookbook/pocketflow-chat-memory/nodes.py:38-63](), [cookbook/pocketflow-chat-memory/utils/vector_index.py:1-41]()

---

# Page: Agentic Coding Methodology

# Agentic Coding Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/core_abstraction/async.mdc](.cursor/rules/core_abstraction/async.mdc)
- [.cursor/rules/core_abstraction/batch.mdc](.cursor/rules/core_abstraction/batch.mdc)
- [.cursor/rules/core_abstraction/communication.mdc](.cursor/rules/core_abstraction/communication.mdc)
- [.cursor/rules/core_abstraction/flow.mdc](.cursor/rules/core_abstraction/flow.mdc)
- [.cursor/rules/core_abstraction/node.mdc](.cursor/rules/core_abstraction/node.mdc)
- [.cursor/rules/core_abstraction/parallel.mdc](.cursor/rules/core_abstraction/parallel.mdc)
- [.cursor/rules/design_pattern/agent.mdc](.cursor/rules/design_pattern/agent.mdc)
- [.cursor/rules/design_pattern/mapreduce.mdc](.cursor/rules/design_pattern/mapreduce.mdc)
- [.cursor/rules/design_pattern/multi_agent.mdc](.cursor/rules/design_pattern/multi_agent.mdc)
- [.cursor/rules/design_pattern/rag.mdc](.cursor/rules/design_pattern/rag.mdc)
- [.cursor/rules/design_pattern/structure.mdc](.cursor/rules/design_pattern/structure.mdc)
- [.cursor/rules/design_pattern/workflow.mdc](.cursor/rules/design_pattern/workflow.mdc)
- [.cursor/rules/guide_for_pocketflow.mdc](.cursor/rules/guide_for_pocketflow.mdc)
- [.cursor/rules/utility_function/llm.mdc](.cursor/rules/utility_function/llm.mdc)
- [.cursor/rules/utility_function/viz.mdc](.cursor/rules/utility_function/viz.mdc)
- [.cursorrules](.cursorrules)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [utils/update_pocketflow_mdc.py](utils/update_pocketflow_mdc.py)

</details>



**Purpose**: This page documents PocketFlow's human-AI collaborative development paradigm for building LLM applications. It explains the eight-step workflow where humans focus on high-level design decisions while AI agents handle implementation details, achieving the framework's core value proposition of a "10x productivity boost."

**Scope**: This methodology applies when using AI agents (e.g., Cursor AI, GitHub Copilot) to implement PocketFlow applications. For core framework abstractions, see [Core Abstractions](#2). For design pattern selection, see [Design Patterns](#3). For implementation details of specific components, see [Implementation Guide](#5).

---

## Overview

Agentic Coding is a development paradigm that divides LLM application development into two distinct roles based on the principle that **"If Humans can't specify the flow, AI Agents can't automate it!"** [[docs/guide.md:55-56]]().

| Role | Responsibilities | Primary Artifact |
|------|-----------------|----------|
| **Human** | Requirements definition, flow design, external API selection | `docs/design.md` |
| **AI Agent** | Data schema design, node implementation, code generation, testing | `main.py`, `flow.py`, `nodes.py`, `utils/` |

The methodology succeeds with PocketFlow because:
1. **Minimal abstractions**: The core framework is simple enough for AI agents to understand completely.
2. **Separation of concerns**: The `prep` -> `exec` -> `post` pattern [[.cursor/rules/core_abstraction/node.mdc:8-30]]() cleanly separates data access from compute logic.
3. **High-level specification**: The Graph + Shared Store model can be specified in natural language and Mermaid diagrams [[docs/guide.md:41-54]]().

**Workflow Diagram: Agentic Coding Process**

```mermaid
flowchart TB
    subgraph human["Human Design Phase"]
        req["1. Requirements<br/>Problem definition<br/>User stories"]
        flow["2. Flow Design<br/>Pattern selection<br/>Mermaid diagrams"]
        util["3. Utilities<br/>External APIs<br/>Integration points"]
    end
    
    subgraph ai["AI Implementation Phase"]
        data["4. Data Design<br/>Shared store schema<br/>State management"]
        node["5. Node Design<br/>prep/exec/post logic<br/>Action routing"]
        impl["6. Implementation<br/>Code generation<br/>flow.py, nodes.py"]
    end
    
    subgraph collab["Collaborative Phase"]
        opt["7. Optimization<br/>Prompt engineering<br/>Flow redesign"]
        rel["8. Reliability<br/>Test cases<br/>Error handling"]
    end
    
    req --> flow
    flow --> util
    util --> data
    data --> node
    node --> impl
    impl --> opt
    opt --> rel
    
    opt -.iterate 100s of times.-> util
    opt -.redesign.-> flow
```

**Sources**: [[docs/guide.md:11-24]](), [[.cursorrules:11-24]]()

---

## The Eight-Step Development Process

For a detailed breakdown of each step, see **[Eight-Step Development Process](#4.1)**.

### Responsibility Matrix

The following table defines human and AI involvement at each step:

| Step | Human Involvement | AI Involvement | Primary Artifact |
|------|------------------|----------------|------------------|
| 1. Requirements | ★★★ High | ★☆☆ Low | `docs/design.md` (Requirements) |
| 2. Flow Design | ★★☆ Medium | ★★☆ Medium | `docs/design.md` (Flow Design) |
| 3. Utilities | ★★☆ Medium | ★★☆ Medium | `utils/*.py` |
| 4. Data Design | ★☆☆ Low | ★★★ High | `docs/design.md` (Shared Store) |
| 5. Node Design | ★☆☆ Low | ★★★ High | `docs/design.md` (Node Steps) |
| 6. Implementation | ★☆☆ Low | ★★★ High | `flow.py`, `nodes.py`, `main.py` |
| 7. Optimization | ★★☆ Medium | ★★☆ Medium | Prompt refinement, flow redesign |
| 8. Reliability | ★☆☆ Low | ★★★ High | Test cases, retry configuration |

**Sources**: [[docs/guide.md:15-24]](), [[.cursorrules:15-24]]()

---

## Human-AI Collaboration

For details on the division of labor, see **[Human-AI Collaboration](#4.2)**.

### Human Focus: Design and Strategy
Humans define the "Brain's Body" by identifying external utility functions [[docs/guide.md:59-60]](). They understand context and constraints that AI agents may miss, such as business strategy or complex decision-making [[docs/guide.md:30-31]]().

### AI Agent Focus: Implementation and Execution
AI agents are "Documentation First" [[.cursor/rules/guide_for_pocketflow.mdc:6-15]](). They excel at designing data schemas [[docs/guide.md:94-95]](), implementing the three-step Node lifecycle [[.cursor/rules/core_abstraction/node.mdc:8-29]](), and writing comprehensive test cases [[docs/guide.md:138-141]]().

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph NL["Natural Language Space (Human)"]
        N1["'Search the web for news'"]
        N2["'Summarize these documents'"]
        N3["'If error, try again'"]
    end

    subgraph CE["Code Entity Space (AI)"]
        C1["utils/search_web.py"]
        C2["class SummarizeAllFiles(BatchNode)"]
        C3["Node(max_retries=3, wait=10)"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
```

**Sources**: [[docs/guide.md:26-92]](), [[.cursor/rules/core_abstraction/node.mdc:35-50]]()

---

## Project Structure and Conventions

For documentation on the standard file layout, see **[Project Structure and Conventions](#4.3)**.

PocketFlow projects follow a strict convention to ensure AI agents can easily navigate and modify the codebase.

### Standard Directory Layout
```
my_project/
├── main.py              # Entry point, initializes shared store [[docs/guide.md:320]]()
├── nodes.py             # All Node class definitions [[docs/guide.md:272]]()
├── flow.py              # Flow creation and orchestration [[docs/guide.md:302]]()
├── utils/               # External utility functions (LLM, APIs) [[docs/guide.md:72]]()
└── docs/
    └── design.md        # The 'Source of Truth' design document [[docs/guide.md:165]]()
```

### The Shared Store Contract
A core principle is using a well-designed **Shared Store**—a data contract that all nodes agree upon [[docs/guide.md:95]]().

```python
# Example Shared Store structure in main.py
shared = {
    "user": {"id": "user123", "query": "Hello"},
    "results": {},
    "history": []
}
```

**Entity Association Diagram**

```mermaid
graph LR
    subgraph DesignDoc["docs/design.md"]
        DS["'Shared Store Section'"]
        NS["'Node Steps Section'"]
    end

    subgraph CodeFiles["Python Implementation"]
        SS["shared = {} in main.py"]
        PC["class MyNode(Node) in nodes.py"]
    end

    DS -- defines structure for --> SS
    NS -- defines logic for --> PC
```

**Sources**: [[docs/guide.md:143-245]](), [[.cursor/rules/core_abstraction/communication.mdc:27-75]]()

---

## Summary of Best Practices

*   **Documentation First**: Always request and review MDC files before writing code [[.cursor/rules/guide_for_pocketflow.mdc:8-15]]().
*   **Separation of Concerns**: Keep compute logic in `exec()` and data access in `prep()`/`post()` [[.cursor/rules/core_abstraction/node.mdc:30]]().
*   **Avoid Utility Exceptions**: Let the Node's built-in retry mechanism handle failures rather than using `try...except` in utilities [[docs/guide.md:91-92]]().
*   **Iterate Frequently**: Expect to repeat the implementation and optimization steps hundreds of times [[docs/guide.md:133-136]]().

**Sources**: [[docs/guide.md:8-10]](), [[.cursor/rules/core_abstraction/node.mdc:20-22]]()

---

# Page: Eight-Step Development Process

# Eight-Step Development Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/core_abstraction/async.mdc](.cursor/rules/core_abstraction/async.mdc)
- [.cursor/rules/core_abstraction/flow.mdc](.cursor/rules/core_abstraction/flow.mdc)
- [.cursor/rules/core_abstraction/node.mdc](.cursor/rules/core_abstraction/node.mdc)
- [.cursor/rules/core_abstraction/parallel.mdc](.cursor/rules/core_abstraction/parallel.mdc)
- [.cursor/rules/guide_for_pocketflow.mdc](.cursor/rules/guide_for_pocketflow.mdc)
- [.cursor/rules/utility_function/llm.mdc](.cursor/rules/utility_function/llm.mdc)
- [.cursor/rules/utility_function/viz.mdc](.cursor/rules/utility_function/viz.mdc)
- [.cursorrules](.cursorrules)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)

</details>



## Purpose and Scope

This document details the eight-step workflow for developing LLM applications using PocketFlow's Agentic Coding methodology. Each step defines specific responsibilities, deliverables, and the division of labor between human developers and AI agents. This process is designed to achieve systematic project development from requirements through production.

For information about the philosophical underpinnings and human-AI collaboration principles, see [Human-AI Collaboration](#4.2). For standard project file organization and conventions, see [Project Structure and Conventions](#4.3).

---

## Process Overview

The eight steps form a sequential workflow with iterative optimization cycles. The table below shows the responsibility distribution at each stage:

| Step | Name | Human Involvement | AI Involvement | Primary Output |
|------|------|-------------------|----------------|----------------|
| 1 | Requirements | ★★★ High | ★☆☆ Low | Problem definition |
| 2 | Flow Design | ★★☆ Medium | ★★☆ Medium | Mermaid diagrams, design patterns |
| 3 | Utilities | ★★☆ Medium | ★★☆ Medium | `utils/*.py` implementations |
| 4 | Data Design | ★☆☆ Low | ★★★ High | Shared store schema |
| 5 | Node Design | ★☆☆ Low | ★★★ High | Node specifications |
| 6 | Implementation | ★☆☆ Low | ★★★ High | `flow.py`, `nodes.py`, `main.py` |
| 7 | Optimization | ★★☆ Medium | ★★☆ Medium | Improved prompts, refined flows |
| 8 | Reliability | ★☆☆ Low | ★★★ High | Test cases, error handling |

**Sources:** [docs/guide.md:15-24](), [.cursorrules:15-24]()

### Development Flow Diagram

```mermaid
graph TB
    Step1["1. Requirements<br/>Human defines problem"]
    Step2["2. Flow Design<br/>High-level architecture"]
    Step3["3. Utilities<br/>External API wrappers"]
    Step4["4. Data Design<br/>Shared store schema"]
    Step5["5. Node Design<br/>prep/exec/post specs"]
    Step6["6. Implementation<br/>Code generation"]
    Step7["7. Optimization<br/>Prompt tuning"]
    Step8["8. Reliability<br/>Testing & validation"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
    
    Step7 -.->|"Iterate 100s of times"| Step3
    Step7 -.->|"Redesign"| Step2
    
    DesignDoc["docs/design.md<br/>Design documentation"]
    Code["Code artifacts<br/>flow.py, nodes.py, utils/"]
    
    Step2 --> DesignDoc
    Step3 --> DesignDoc
    Step4 --> DesignDoc
    Step5 --> DesignDoc
    Step6 --> Code
```

**Sources:** [docs/guide.md:11-24](), [docs/guide.md:126-136]()

---

## Step 1: Requirements

### Objective

Define the problem from the user's perspective and evaluate whether an AI system provides appropriate value. This step establishes project scope and success criteria.

### Human Responsibilities

- Understand user needs and pain points [docs/guide.md:17]()
- Evaluate AI system fit based on task characteristics [docs/guide.md:26]()
- Document requirements in user-centric language [docs/guide.md:31]()
- Define success metrics and constraints [docs/guide.md:32]()

### AI Responsibilities

- Suggest clarifying questions [docs/guide.md:8]()
- Identify potential edge cases [docs/guide.md:24]()
- Propose similar solved problems [docs/guide.md:35]()

### Suitability Assessment

The framework defines clear criteria for when AI systems are appropriate:

| Task Type | Suitability | Examples |
|-----------|-------------|----------|
| Routine tasks with common sense | ✓ Good | Form filling, email replies |
| Creative tasks with defined inputs | ✓ Good | Slide generation, writing SQL |
| Ambiguous complex decision-making | ✗ Not Good | Business strategy, startup planning |

**Sources:** [docs/guide.md:26-32](), [.cursorrules:26-32]()

---

## Step 2: Flow Design

### Objective

Outline the high-level system architecture using graph-based thinking. Identify applicable design patterns and specify node responsibilities without implementation details.

### Design Pattern Selection

The framework recommends specific patterns:

| Pattern | Use Case | Key Nodes |
|---------|----------|-----------|
| Agent | Dynamic decision-making | DecideAction, ToolExecution |
| Workflow | Sequential task chain | Step1, Step2, Step3 |
| RAG | Context retrieval + generation | ChunkDocs, EmbedDocs, RetrieveDocs |
| Map-Reduce | Parallel data processing | BatchNode (map), AggregateNode (reduce) |

**Sources:** [docs/guide.md:35-39](), [.cursorrules:35-39]()

### Mermaid Diagram Format

The flow must be documented as a mermaid flowchart in `docs/design.md`.

```mermaid
flowchart LR
    start["Start"] --> batch["Batch"]
    batch --> check["Check"]
    check -->|"OK"| process["Process"]
    check -->|"Error"| fix["Fix"]
    fix --> check
    
    subgraph process["Process"]
        step1["Step 1"] --> step2["Step 2"]
    end
    
    process --> endNode["End"]
```

**Sources:** [docs/guide.md:41-54](), [.cursor/rules/utility_function/viz.mdc:71-88]()

### Critical Design Principle

> **If Humans can't specify the flow, AI Agents can't automate it!** [docs/guide.md:55]()

Before implementing any LLM system, manually solve example inputs to develop solution intuition.

---

## Step 3: Utilities

### Objective

Implement external interface functions that enable the AI system to interact with the real world. These are the "body" of the AI brain [docs/guide.md:59]().

### Utility Function Categories

| Category | Purpose | Examples |
|----------|---------|----------|
| Reading Inputs | Acquire external data | `get_slack_messages()`, `read_email()` |
| Writing Outputs | Persist results | `generate_report()`, `send_email()` |
| Using External Tools | Call external services | `call_llm()`, `search_web()`, `get_embedding()` |

**Sources:** [docs/guide.md:62-64](), [.cursorrules:62-64]()

### Important Constraint: No Exception Handling

Utilities called from a Node's `exec()` method should **avoid using `try...except` blocks** [docs/guide.md:91](). Let the Node's built-in retry mechanism handle failures [docs/guide.md:92]().

### Example Utility Implementation

```python
# utils/call_llm.py
def call_llm(prompt):    
    from openai import OpenAI
    client = OpenAI(api_key="...")
    r = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content
```

**Sources:** [docs/guide.md:74-83](), [docs/utility_function/llm.md:13-26]()

---

## Step 4: Data Design

### Objective

Design the shared store that nodes will use to communicate [docs/guide.md:94](). This is a data contract all nodes agree upon [docs/guide.md:95]().

### Schema Design Principles

1. **Don't Repeat Yourself (DRY):** Use in-memory references or foreign keys [docs/guide.md:98]().
2. **Simple vs. Complex:** For simple systems, use a dictionary; for complex persistence, use a database [docs/guide.md:96-97]().

### Example Shared Store

```python
shared = {
    "user": {
        "id": "user123",
        "context": {"weather": "sunny"}
    },
    "results": {}
}
```

**Sources:** [docs/guide.md:100-111](), [.cursorrules:100-111]()

---

## Step 5: Node Design

### Objective

Plan how each node will read/write data and use utility functions [docs/guide.md:113]().

### Node Specification Requirements

For each [Node], describe:
- **Type:** Regular, `BatchNode`, `AsyncNode`, or `AsyncParallelBatchNode` [docs/guide.md:115]().
- **Prep:** What to read from `shared` [docs/guide.md:116]().
- **Exec:** Which utility function to call (Avoid `shared` access here) [docs/guide.md:117]().
- **Post:** What to write back to `shared` and which action to return [docs/guide.md:118]().

**Sources:** [docs/guide.md:113-119](), [.cursor/rules/core_abstraction/node.mdc:8-29]()

---

## Step 6: Implementation

### Objective

Translate the design into code. AI agents typically implement the flow based on the human's design [docs/guide.md:22]().

### Implementation Principles

- **Keep it simple:** Start with a small solution [docs/guide.md:8]().
- **Separation of Concerns:** Enforce the `prep -> exec -> post` lifecycle [.cursor/rules/core_abstraction/node.mdc:30]().
- **Action Routing:** Use `>>` or `- "action" >>` syntax to define transitions [.cursor/rules/core_abstraction/flow.mdc:16-21]().

### Code Mapping: Design to Entity

| Design Concept | Code Entity | File Location |
|----------------|-------------|---------------|
| High-level Flow | `class MyFlow(Flow)` | `flow.py` |
| Atomic Step | `class MyNode(Node)` | `nodes.py` |
| Data Contract | `shared = {}` | `main.py` |
| External Tool | `def call_api()` | `utils/*.py` |

**Sources:** [docs/guide.md:143-157](), [.cursor/rules/core_abstraction/flow.mdc:129-153]()

---

## Step 7: Optimization

### Objective

Evaluate results and optimize prompts or flow architecture [docs/guide.md:23]().

### Optimization Levels

1. **Macro-Optimization:** Redesign the flow (e.g., add verification loops) [docs/guide.md:131]().
2. **Micro-Optimization:** Refine LLM prompts or utility function parameters [docs/guide.md:133]().

**Sources:** [docs/guide.md:126-136](), [.cursorrules:126-136]()

---

## Step 8: Reliability

### Objective

Ensure the system handles corner cases and failures gracefully [docs/guide.md:24]().

### Reliability Tools

- **Retries:** Configure `max_retries` and `wait` in Node definitions [.cursor/rules/core_abstraction/node.mdc:39-41]().
- **Fallbacks:** Override `exec_fallback()` to provide default values instead of crashing [.cursor/rules/core_abstraction/node.mdc:63-70]().
- **Logging:** Implement logging in utility wrappers to trace prompts and responses [docs/utility_function/llm.md:150-156]().

**Sources:** [docs/guide.md:138-142](), [.cursor/rules/core_abstraction/node.mdc:35-70]()

---

## Artifact Relationship Diagram

This diagram bridges the "Natural Language Space" of requirements to the "Code Entity Space" of the PocketFlow framework.

```mermaid
graph TD
    subgraph "Natural Language Space (docs/design.md)"
        Req["Requirements"]
        FDesign["Flow Diagram"]
        DSchema["Data Schema"]
    end

    subgraph "Code Entity Space (Implementation)"
        Store["shared: dict<br/>(main.py)"]
        NClass["class Node<br/>(nodes.py)"]
        FClass["class Flow<br/>(flow.py)"]
        Util["def call_llm<br/>(utils/llm.py)"]
    end

    Req -.->|Informs| FDesign
    FDesign -->|Instantiates| FClass
    FDesign -->|Defines| NClass
    DSchema -->|Defines structure of| Store
    NClass -->|Calls| Util
    NClass -->|Reads/Writes| Store
```

**Sources:** [docs/guide.md:15-157](), [.cursor/rules/core_abstraction/node.mdc:8-29](), [.cursor/rules/core_abstraction/flow.mdc:25-28]()

---

# Page: Human-AI Collaboration

# Human-AI Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)

</details>



This document explains the division of labor between humans and AI agents when building PocketFlow applications, focusing on how design decisions translate into code and how both parties collaborate through the `docs/design.md` contract.

The collaboration model claims a "10x productivity boost" by having humans focus on high-level architecture while AI agents handle implementation details. Humans make design decisions (pattern selection, flow logic), while AI agents generate code (`nodes.py`, `flow.py`, `main.py`).

For the complete 8-step methodology, see [4.1 Eight-Step Development Process](). For file organization conventions, see [4.3 Project Structure and Conventions]().

Sources: [README.md:21-21](), [docs/guide.md:6-8](), [docs/guide.md:121]()

## Responsibility Division by Development Phase

The 8-step process assigns specific deliverables to humans or AI based on their comparative advantages. Humans excel at understanding requirements and evaluating outcomes. AI agents excel at schema design and code generation.

### Responsibility Matrix with Deliverables

| Step | Human (★★★ High / ★☆☆ Low) | AI (★★★ High / ★☆☆ Low) | Primary Artifact | Code Output |
|:-----|:---------------------------|:------------------------|:-----------------|:------------|
| 1. Requirements | ★★★ Problem definition | ★☆☆ Structuring | `docs/design.md` Requirements | None |
| 2. Flow Design | ★★☆ Pattern selection | ★★☆ Mermaid diagrams | `docs/design.md` Flow section | None |
| 3. Utilities | ★★☆ API selection | ★★☆ Implementation | `docs/design.md` Utilities | `utils/call_llm.py` |
| 4. Data Design | ★☆☆ Schema review | ★★★ Schema design | `docs/design.md` Shared Store | None |
| 5. Node Design | ★☆☆ Logic review | ★★★ prep/exec/post specs | `docs/design.md` Node Steps | None |
| 6. Implementation | ★☆☆ Code review | ★★★ Code generation | None | `nodes.py`, `flow.py`, `main.py` |
| 7. Optimization | ★★☆ Evaluation | ★★☆ Improvements | Updated `design.md` | Updated code files |
| 8. Reliability | ★☆☆ Testing | ★★★ Error handling | Test cases | `max_retries` configs |

Sources: [docs/guide.md:15-24](), [docs/guide.md:143-157]()

### Phase 1: Human-Led Design (Steps 1-3)

Humans make architectural decisions that require domain knowledge and understanding of user needs. AI agents assist by structuring these decisions into the `docs/design.md` template.

**Human Design Decisions with Code Outputs**

```mermaid
flowchart TD
    subgraph HumanDecisions["Human Design Decisions"]
        ReqDef["Define Requirements<br/>User stories, constraints"]
        PatternSelect["Select Design Pattern<br/>Agent/Workflow/RAG/MapReduce"]
        APISelect["Select External APIs<br/>OpenAI, Anthropic, search APIs"]
    end
    
    subgraph AIStructuring["AI Structuring"]
        WriteReq["Write ## Requirements<br/>in docs/design.md"]
        WriteMermaid["Generate flowchart TD<br/>in ## Flow Design"]
        ImplUtils["Implement utils/call_llm.py<br/>with if __name__ == '__main__'"]
    end
    
    subgraph Outputs["Design Phase Outputs"]
        DesignMd["docs/design.md<br/>Requirements + Flow + Utilities"]
        UtilsDir["utils/call_llm.py<br/>utils/search_web.py<br/>utils/get_embedding.py"]
    end
    
    ReqDef --> WriteReq
    PatternSelect --> WriteMermaid
    APISelect --> ImplUtils
    
    WriteReq --> DesignMd
    WriteMermaid --> DesignMd
    ImplUtils --> UtilsDir
```

Sources: [docs/guide.md:26-92](), [docs/guide.md:165-245]()

### Phase 2: AI-Led Implementation (Steps 4-6)

AI agents design the shared store schema and implement all node classes based on the `docs/design.md` specifications. Humans review but typically don't modify these implementations directly.

**AI Implementation with Class Generation**

```mermaid
flowchart TD
    subgraph AIImplementation["AI Implementation Tasks"]
        DesignSchema["Design shared = {}<br/>Dictionary structure"]
        SpecNodes["Specify Node.prep()<br/>Node.exec()<br/>Node.post()"]
        GenerateCode["Generate class definitions<br/>Flow connections<br/>main() function"]
    end
    
    subgraph CodeGeneration["Generated Code Files"]
        NodesFile["nodes.py<br/>class GetQuestionNode(Node)<br/>class AnswerNode(Node)"]
        FlowFile["flow.py<br/>def create_qa_flow()<br/>node1 >> node2"]
        MainFile["main.py<br/>def main()<br/>shared = {}<br/>flow.run(shared)"]
    end
    
    subgraph HumanValidation["Human Validation"]
        TestShared["Verify shared dict<br/>contains all keys"]
        TestFlow["Run flow.run(shared)<br/>Check outputs"]
    end
    
    DesignSchema --> NodesFile
    SpecNodes --> NodesFile
    GenerateCode --> FlowFile
    GenerateCode --> MainFile
    
    NodesFile --> TestShared
    FlowFile --> TestFlow
    MainFile --> TestFlow
```

Sources: [docs/guide.md:94-124](), [docs/guide.md:272-341]()

## The `docs/design.md` Contract

The `docs/design.md` file is the explicit interface between human design decisions and AI code generation. AI agents (particularly Cursor AI) read this file to generate all implementation files. The template structure enforces a clean separation between design and implementation.

### Template Structure to Code Mapping

**Design Document Template to Generated Code Files**

```mermaid
flowchart LR
    subgraph DesignTemplate["docs/design.md Template"]
        ReqSection["## Requirements<br/>Problem definition<br/>User stories"]
        FlowSection["## Flow Design<br/>### Applicable Design Pattern<br/>### Flow high-level Design<br/>```mermaid flowchart```"]
        UtilSection["## Utility Functions<br/>1. Call LLM (utils/call_llm.py)<br/>2. Search Web (utils/search_web.py)"]
        DataSection["## Node Design<br/>### Shared Store<br/>shared = {}<br/>### Node Steps"]
    end
    
    subgraph CodeFiles["Generated Implementation"]
        MainPy["main.py<br/>---------<br/>def main():<br/>  shared = {<br/>    'question': None,<br/>    'answer': None<br/>  }"]
        FlowPy["flow.py<br/>---------<br/>def create_qa_flow():<br/>  get_q = GetQuestionNode()<br/>  answer = AnswerNode()<br/>  get_q >> answer<br/>  return Flow(start=get_q)"]
        NodesPy["nodes.py<br/>---------<br/>class GetQuestionNode(Node):<br/>  def prep(self, shared)<br/>  def exec(self, prep_res)<br/>  def post(self, shared, ...)"]
        UtilsPy["utils/call_llm.py<br/>---------<br/>def call_llm(prompt):<br/>  client = OpenAI()<br/>  return response<br/><br/>if __name__ == '__main__':<br/>  test()"]
    end
    
    ReqSection -.->|"Defines shared dict keys"| MainPy
    FlowSection -.->|"Defines node connections"| FlowPy
    UtilSection -.->|"Specifies function signatures"| UtilsPy
    DataSection -.->|"Specifies class methods"| NodesPy
    DataSection -.->|"Initializes shared dict"| MainPy
```

Sources: [docs/guide.md:165-245](), [docs/guide.md:272-341]()

### Concrete Translation Examples

AI agents read the `docs/design.md` sections and translate them into specific code constructs. Each section has a deterministic mapping to code structure.

**From Shared Store Specification to Initialization**

Design specification in `docs/design.md`:
```python
## Node Design
### Shared Store
shared = {
    "user": {
        "id": "user123",
        "context": {
            "weather": {"temp": 72, "condition": "sunny"},
            "location": "San Francisco"
        }
    },
    "results": {}
}
```

Generated code in `main.py`:
```python
def main():
    shared = {
        "user": {
            "id": "user123",
            "context": {
                "weather": {"temp": 72, "condition": "sunny"},
                "location": "San Francisco"
            }
        },
        "results": {}
    }
    flow = create_flow()
    flow.run(shared)
```

Sources: [docs/guide.md:99-111](), [docs/guide.md:327-337]()

**From Node Specification to Class Implementation**

Design specification in `docs/design.md`:
```markdown
1. First Node
   - *Purpose*: Get user question from input
   - *Type*: Regular
   - *Steps*:
     - *prep*: No preparation needed
     - *exec*: Call input() to get user question
     - *post*: Write "question" to the shared store
```

Generated code in `nodes.py`:
```python
class GetQuestionNode(Node):
    def exec(self, _):
        user_question = input("Enter your question: ")
        return user_question
    
    def post(self, shared, prep_res, exec_res):
        shared["question"] = exec_res
        return "default"
```

Sources: [docs/guide.md:235-242](), [docs/guide.md:278-287]()

**From Flow Diagram to Node Connections**

Design specification in `docs/design.md`:
```mermaid
flowchart TD
    firstNode[First Node] --> secondNode[Second Node]
    secondNode --> thirdNode[Third Node]
```

Generated code in `flow.py`:
```python
def create_qa_flow():
    get_question_node = GetQuestionNode()
    answer_node = AnswerNode()
    
    get_question_node >> answer_node
    
    return Flow(start=get_question_node)
```

Sources: [docs/guide.md:196-200](), [docs/guide.md:303-318]()

**From Utility Specification to Function Implementation**

Design specification in `docs/design.md`:
```markdown
1. **Call LLM** (`utils/call_llm.py`)
   - *Input*: prompt (str)
   - *Output*: response (str)
   - Generally used by most nodes for LLM tasks
```

Generated code in `utils/call_llm.py`:
```python
from openai import OpenAI

def call_llm(prompt):    
    client = OpenAI(api_key="YOUR_API_KEY_HERE")
    r = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return r.choices[0].message.content
    
if __name__ == "__main__":
    prompt = "What is the meaning of life?"
    print(call_llm(prompt))
```

Sources: [docs/guide.md:207-210](), [docs/guide.md:74-88]()

### Template Sections with AI Instructions

The `docs/design.md` template includes "Notes for AI" comments that guide AI agents during code generation. These notes are not removed during implementation.

**Requirements Section Format**

```markdown
## Requirements

> Notes for AI: Keep it simple and clear.
> If the requirements are abstract, write concrete user stories

[User story 1]
[User story 2]
[Constraints and assumptions]
```

AI agents use this section to:
- Determine shared store keys needed
- Understand edge cases for error handling
- Identify which utility functions are required

Sources: [docs/guide.md:171-174]()

**Flow Design Section Format**

```markdown
## Flow Design

> Notes for AI:
> 1. Consider the design patterns of agent, map-reduce, rag, and workflow. Apply them if they fit.
> 2. Present a concise, high-level description of the workflow.

### Applicable Design Pattern:
1. Map the file summary into chunks, then reduce these chunks into a final summary.
2. Agentic file finder
   - *Context*: The entire summary of the file
   - *Action*: Find the file

### Flow high-level Design:
1. **First Node**: This node is for ...
2. **Second Node**: This node is for ...

```mermaid
flowchart TD
    firstNode["First Node"] --> secondNode["Second Node"]
    secondNode --> thirdNode["Third Node"]
```
```

AI agents use this section to:
- Generate `Flow(start=...)` instantiation
- Create `node1 >> node2` or `node1 - "action" >> node2` connections
- Determine node execution order

Sources: [docs/guide.md:177-200]()

**Utility Functions Section Format**

```markdown
## Utility Functions

> Notes for AI:
> 1. Understand the utility function definition thoroughly by reviewing the doc.
> 2. Include only the necessary utility functions, based on nodes in the flow.

1. **Call LLM** (`utils/call_llm.py`)
   - *Input*: prompt (str)
   - *Output*: response (str)
   - Generally used by most nodes for LLM tasks

2. **Embedding** (`utils/get_embedding.py`)
   - *Input*: str
   - *Output*: a vector of 3072 floats
   - Used by the second node to embed text
```

AI agents use this section to:
- Create utility files with correct function signatures
- Add `if __name__ == "__main__"` test blocks
- Import utilities in `nodes.py` as needed

Sources: [docs/guide.md:201-216]()

**Node Design Section Format**

```markdown
## Node Design

### Shared Store

> Notes for AI: Try to minimize data redundancy

shared = {
    "key": "value"
}

### Node Steps

> Notes for AI: Carefully decide whether to use Batch/Async Node/Flow.

1. First Node
   - *Purpose*: Provide a short explanation of the node's function
   - *Type*: Decide between Regular, Batch, or Async
   - *Steps*:
     - *prep*: Read "key" from the shared store
     - *exec*: Call the utility function
     - *post*: Write "key" to the shared store
```

AI agents use this section to:
- Initialize `shared = {}` in `main.py`
- Generate `class NodeName(Node):` with appropriate base class
- Implement `prep()`, `exec()`, `post()` method bodies
- Add `return "action_name"` statements in `post()`

Sources: [docs/guide.md:217-245]()

## Iterative Collaboration Patterns

The collaboration is explicitly iterative, with humans evaluating outputs and AI agents implementing improvements. The guide notes: "You'll likely iterate a lot! Expect to repeat Steps 3–6 hundreds of times."

### Iteration Loops with File Modifications

**Standard Iteration Flow**

```mermaid
flowchart TD
    subgraph InitialDevelopment["Initial Development (Steps 1-6)"]
        Design["Human: Write docs/design.md<br/>Requirements + Flow + Utilities"]
        AIImpl["AI: Generate<br/>utils/*.py<br/>nodes.py<br/>flow.py<br/>main.py"]
    end
    
    subgraph Optimization["Optimization Loop (Step 7)"]
        HumanTest["Human: Run main.py<br/>Evaluate outputs"]
        Decision{"Performance<br/>Adequate?"}
        MicroOpt["AI: Modify nodes.py<br/>Prompt engineering<br/>Add logging"]
        MacroOpt["Human: Redesign docs/design.md<br/>Change flow structure<br/>Add nodes"]
    end
    
    subgraph Reliability["Reliability Improvements (Step 8)"]
        AIReliability["AI: Add to nodes.py<br/>max_retries=3<br/>wait=10<br/>exec_fallback()"]
    end
    
    Design --> AIImpl
    AIImpl --> HumanTest
    HumanTest --> Decision
    
    Decision -->|"Minor issues"| MicroOpt
    Decision -->|"Flow problems"| MacroOpt
    Decision -->|"Works well"| AIReliability
    
    MicroOpt --> HumanTest
    MacroOpt --> AIImpl
    
    AIReliability --> Production["Production Deployment"]
```

Sources: [docs/guide.md:126-136]()

### Specific Iteration Triggers

**Micro-Optimization: Prompt Engineering**

When the flow structure is correct but outputs are suboptimal, humans request AI to modify prompts in `nodes.py` without changing `docs/design.md`.

- **Trigger**: LLM outputs are vague or inconsistent  
- **Action**: AI modifies `prompt = f"..."` strings in `Node.exec()` methods  
- **Files modified**: `nodes.py` only

Sources: [docs/guide.md:130-131]()

**Macro-Optimization: Flow Redesign**

When the fundamental flow logic doesn't solve the problem, humans redesign the flow in `docs/design.md` and AI regenerates all implementation files.

- **Trigger**: Task decomposition doesn't match problem structure  
- **Action**: Human rewrites `## Flow Design` section, AI regenerates `flow.py` and `nodes.py`  
- **Files modified**: `docs/design.md`, `flow.py`, `nodes.py`

Sources: [docs/guide.md:128-129]()

**Utility Replacement**

When external APIs fail or are unavailable, humans specify alternative utilities in `docs/design.md` and AI reimplements them.

- **Trigger**: `utils/search_web.py` raises exceptions  
- **Action**: Human specifies different search API (DuckDuckGo → Brave), AI reimplements utility  
- **Files modified**: `docs/design.md` Utilities section, `utils/search_web.py`

Sources: [docs/guide.md:89-92]()

## Communication Patterns Between Human and AI

The collaboration uses specific communication channels and conventions to coordinate work. AI agents read structured files and respond with structured code.

### File-Based Communication

**Human → AI: Design Specifications**

Humans communicate requirements through `docs/design.md` with explicit "Notes for AI" directives. AI agents are instructed to "read this guide **VERY, VERY** carefully" and never remove these notes.

Sources: [docs/guide.md:8-9](), [docs/guide.md:171-174]()

**AI → Human: Code Implementations**

AI agents communicate implementation decisions through code comments and logging statements. For example, AI adds logging based on Step 6 guidance to help humans evaluate the flow.

Sources: [docs/guide.md:124](), [docs/utility_function/llm.md:149-156]()

### Validation Checkpoints

**Checkpoint 1: Utility Testing**

After Step 3, humans run utility tests to validate external integrations. AI agents include test blocks in utilities using the `if __name__ == "__main__":` pattern.

Sources: [docs/guide.md:85-88](), [docs/utility_function/llm.md:24-26]()

**Checkpoint 2: Flow Integration**

After Step 6, humans run the complete flow to verify end-to-end behavior. This involves initializing the shared store and calling `flow.run(shared)`.

Sources: [docs/guide.md:327-340]()

## Quality Assurance Patterns

Quality assurance in human-AI collaboration requires specific patterns that account for the different strengths and blind spots of each collaborator.

### Human Quality Assurance Responsibilities

1. **Requirements Validation**: Humans must verify that AI-generated implementations actually solve the stated user problems.
2. **Flow Logic Review**: Humans evaluate whether the implemented flow makes intuitive sense.
3. **Integration Testing**: Humans test utility functions with real external services to ensure reliability beyond AI's theoretical implementations.

### AI Quality Assurance Responsibilities

1. **Code Consistency**: AI systems ensure consistent implementation patterns across all nodes and flows.
2. **Error Handling**: AI implements comprehensive retry mechanisms and fallback strategies.
3. **Schema Validation**: AI ensures that shared store schemas remain consistent across all node implementations.

Sources: [docs/guide.md:138-141](), [.cursorrules:138-141]()

### Validation Flow

```mermaid
graph LR
    subgraph HumanValidationPoints["Human Validation Points"]
        RequirementsCheck["Requirements<br/>User story validation"]
        FlowCheck["Flow Design<br/>Logic verification"]
        ResultsCheck["Results<br/>Outcome evaluation"]
    end
    
    subgraph AIValidationPoints["AI Validation Points"] 
        UtilityTest["Utility Functions<br/>Integration testing"]
        NodeTest["Node Implementation<br/>Schema compliance"]
        ReliabilityTest["Reliability<br/>Error handling"]
    end
    
    subgraph ValidationOutputs["Validation Outputs"]
        DesignApproval["docs/design.md<br/>Approved"]
        UtilityApproval["utils/*.py<br/>Tested"]
        CodeApproval["nodes.py, flow.py<br/>Validated"]
    end
    
    RequirementsCheck --> DesignApproval
    FlowCheck --> DesignApproval
    UtilityTest --> UtilityApproval
    NodeTest --> CodeApproval
    ReliabilityTest --> CodeApproval
    ResultsCheck --> CodeApproval
```

Sources: [docs/guide.md:138-141](), [.cursorrules:138-141]()

---

# Page: Project Structure and Conventions

# Project Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/core_abstraction/batch.mdc](.cursor/rules/core_abstraction/batch.mdc)
- [.cursor/rules/core_abstraction/communication.mdc](.cursor/rules/core_abstraction/communication.mdc)
- [.cursor/rules/design_pattern/agent.mdc](.cursor/rules/design_pattern/agent.mdc)
- [.cursor/rules/design_pattern/mapreduce.mdc](.cursor/rules/design_pattern/mapreduce.mdc)
- [.cursor/rules/design_pattern/multi_agent.mdc](.cursor/rules/design_pattern/multi_agent.mdc)
- [.cursor/rules/design_pattern/rag.mdc](.cursor/rules/design_pattern/rag.mdc)
- [.cursor/rules/design_pattern/structure.mdc](.cursor/rules/design_pattern/structure.mdc)
- [.cursor/rules/design_pattern/workflow.mdc](.cursor/rules/design_pattern/workflow.mdc)
- [.cursorrules](.cursorrules)
- [.gitignore](.gitignore)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [setup.py](setup.py)
- [utils/update_pocketflow_mdc.py](utils/update_pocketflow_mdc.py)

</details>



This document describes the recommended file organization, naming conventions, and best practices for structuring PocketFlow projects when using the Agentic Coding methodology. It provides concrete guidance for organizing code to support the 8-step human-AI collaborative development process.

For information about the Agentic Coding methodology itself, see [Eight-Step Development Process](#4.1). For details about human-AI collaboration roles, see [Human-AI Collaboration](#4.2).

## Recommended Project Layout

The standard PocketFlow project follows a clear separation of concerns, with distinct locations for application logic, utility functions, and documentation:

**Standard Project Structure**
```mermaid
graph TD
    Project["my_project/"] --> Main["main.py"]
    Project --> Nodes["nodes.py"] 
    Project --> Flow["flow.py"]
    Project --> Utils["utils/"]
    Project --> Req["requirements.txt"]
    Project --> Docs["docs/"]
    
    Utils --> UtilsInit["__init__.py"]
    Utils --> CallLLM["call_llm.py"]
    Utils --> SearchWeb["search_web.py"]
    Utils --> MoreUtils["...more utils"]
    
    Docs --> DesignMD["design.md"]
    
    Main --> "Entry point & shared store"
    Nodes --> "Node class definitions"
    Flow --> "Flow creation functions"
    Utils --> "External API integrations"
    Req --> "Python dependencies"
    Docs --> "High-level design documentation"
```

Sources: [docs/guide.md:143-157](), [.cursorrules:143-157]()

## Core Application Files

### main.py - Application Entry Point

The `main.py` file serves as the project's entry point and typically contains:
- Shared store initialization
- Flow execution logic
- Main application orchestration

```python
# main.py structure
def main():
    # Step 4: Data Design implementation
    shared = {
        "question": None,  # Will be populated by GetQuestionNode
        "answer": None     # Will be populated by AnswerNode
    }
    
    qa_flow = create_qa_flow()
    qa_flow.run(shared)
    print(f"Question: {shared['question']}")
    print(f"Answer: {shared['answer']}")
```

Sources: [docs/guide.md:94-111](), [docs/guide.md:320-341](), [.cursorrules:320-341]()

### nodes.py - Node Definitions

The `nodes.py` file contains all Node class implementations following the `prep->exec->post` pattern. Each node is responsible for a specific unit of logic.

```python
# Example node structure in nodes.py
class GetQuestionNode(Node):
    def prep(self, shared):
        # Read from shared store
        return None
        
    def exec(self, prep_res):
        # Perform core logic (often calling a utility)
        user_question = input("Enter your question: ")
        return user_question
    
    def post(self, shared, prep_res, exec_res):
        # Write results back to shared store and return Action
        shared["question"] = exec_res
        return "default"
```

Each node class typically:
- Inherits from `Node`, `BatchNode`, or `AsyncNode` [docs/guide.md:115-119]()
- Implements required lifecycle methods (`prep`, `exec`, `post`) [docs/guide.md:120-130]()
- Imports utility functions from the `utils/` directory as needed [docs/guide.md:131-133]()
- Handles data flow through the `shared` store [docs/guide.md:94-96]()

Sources: [docs/guide.md:272-301](), [.cursorrules:272-301]()

### flow.py - Flow Orchestration

The `flow.py` file implements functions that create flows by connecting nodes using the `>>` operator.

```python
# flow.py structure
def create_qa_flow():
    """Create and return a question-answering flow."""
    get_question_node = GetQuestionNode()
    answer_node = AnswerNode()
    
    # Use >> operator for sequential connection
    get_question_node >> answer_node
    
    return Flow(start=get_question_node)
```

Flow creation functions:
- Import node definitions from `nodes.py` [docs/guide.md:304-306]()
- Define node connections using `>>` and `- "action" >>` syntax [docs/guide.md:308-312]()
- Return configured `Flow` objects [docs/guide.md:314-316]()
- Enable reusable flow composition

Sources: [docs/guide.md:302-319](), [.cursorrules:302-319]()

## Utility Functions Directory

### utils/ Directory Structure

The `utils/` directory contains external integrations and helper functions. These are the "body" of the AI system, allowing it to interact with the real world [docs/guide.md:58-60]().

**Utility Organization Pattern**
```mermaid
graph TD
    UtilsDir["utils/"] --> InitFile["__init__.py"]
    UtilsDir --> CallLLM["call_llm.py"]
    UtilsDir --> SearchWeb["search_web.py"]
    UtilsDir --> GetEmbedding["get_embedding.py"]
    UtilsDir --> Other["other_apis.py"]
    
    CallLLM --> "LLM API calls"
    SearchWeb --> "Web search integration"
    GetEmbedding --> "Embedding generation"
    Other --> "Database, file I/O, etc."
    
    InitFile --> "Package initialization"
```

### Individual Utility Files

Each utility file follows a consistent pattern:
- **One Concern**: One API or service per file [docs/guide.md:67-71]()
- **Testable**: Main function for standalone testing [docs/guide.md:85-88]()
- **Clean Interface**: Documented input/output [docs/guide.md:67-70]()
- **No Exception Handling**: Avoid `try...except` blocks within utilities; let the Node's built-in retry mechanism handle failures [docs/guide.md:91-92]().

Example utility structure from `call_llm.py`:

```python
# utils/call_llm.py
from openai import OpenAI

def call_llm(prompt: str) -> str:
    client = OpenAI(api_key="YOUR_API_KEY_HERE")
    r = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return r.choices[0].message.content

if __name__ == "__main__":
    # Test block for local verification
    prompt = "What is the meaning of life?"
    print(call_llm(prompt))
```

Sources: [docs/guide.md:74-88](), [docs/guide.md:248-270](), [.cursorrules:248-270]()

## Documentation and Design Files

### docs/design.md - High-Level Design

The `docs/design.md` file is the most critical document in the Agentic Coding process. It contains the blueprint that the AI implementation follows [docs/guide.md:8]().

**Design Document Structure**
```mermaid
graph TD
    DesignDoc["docs/design.md"] --> Requirements["1. Requirements"]
    DesignDoc --> FlowDesign["2. Flow Design"]
    DesignDoc --> Utilities["3. Utilities"]
    DesignDoc --> DataDesign["4. Data Design"]
    DesignDoc --> NodeDesign["5. Node Design"]
    
    Requirements --> "User-centric problem definition"
    FlowDesign --> "Mermaid diagram & pattern selection"
    Utilities --> "External API necessity & I/O"
    DataDesign --> "Shared store schema"
    NodeDesign --> "Node-by-node logic plan"
```

Key sections include:
- **Requirements**: Clarify whether AI is a good fit and explain the problem from the user's perspective [docs/guide.md:26-32]().
- **Flow Design**: Outline orchestration using patterns like Map-Reduce or RAG, illustrated with a mermaid diagram [docs/guide.md:34-54]().
- **Utility Functions**: Identify external body parts (Reading inputs, writing outputs, using tools) [docs/guide.md:58-65]().
- **Data Design**: Define the `shared` store data contract [docs/guide.md:94-111]().
- **Node Design**: Plan how each node reads/writes data and which utilities it invokes [docs/guide.md:113-134]().

Sources: [docs/guide.md:165-245](), [.cursorrules:165-245]()

## Mapping to Agentic Coding Steps

The project structure directly supports the 8-step Agentic Coding methodology, ensuring a smooth transition from human design to AI implementation.

**Structure to Methodology Mapping**
```mermaid
graph LR
    subgraph "Human-Led Design (docs/design.md)"
        Step1["1. Requirements"]
        Step2["2. Flow Design"]
        Step3["3. Utilities (utils/)"]
    end
    
    subgraph "AI-Led Implementation (nodes.py, flow.py, main.py)"
        Step4["4. Data Design"]
        Step5["5. Node Design"]
        Step6["6. Implementation"]
    end
    
    subgraph "Collaborative Optimization"
        Step7["7. Optimization"]
        Step8["8. Reliability"]
    end
    
    Step3 --> Step4
    Step6 --> Step7
```

| Agentic Coding Step | Primary Files | Purpose |
|---------------------|---------------|---------|
| 1. Requirements | `docs/design.md` | Document user stories and problem context |
| 2. Flow Design | `docs/design.md` | High-level workflow and mermaid diagrams |
| 3. Utilities | `utils/*.py` | External API implementations |
| 4. Data Design | `docs/design.md`, `main.py` | Shared store schema specification |
| 5. Node Design | `docs/design.md` | Node specifications and data flow |
| 6. Implementation | `nodes.py`, `flow.py`, `main.py` | Code generation and flow creation |
| 7. Optimization | All files | Performance tuning and refinement |
| 8. Reliability | All files | Testing and error handling |

Sources: [docs/guide.md:15-24](), [.cursorrules:15-24]()

## Best Practices and Conventions

### File Naming Conventions
- **Utility files**: Verb-based names reflecting the action (e.g., `call_llm.py`, `get_embedding.py`) [docs/guide.md:68]().
- **Node classes**: Descriptive names ending in `Node` (e.g., `SummarizeNode`, `RetrieveDocs`) [docs/utility_function/llm.md:142]().
- **Flow functions**: Start with `create_` prefix (e.g., `create_qa_flow()`).

### Code Organization Principles
1. **Separation of Concerns**: Use the `Shared Store` for almost all communication to separate *Data Schema* from *Compute Logic* [.cursor/rules/core_abstraction/communication.mdc:16]().
2. **Immutable Params**: When using `params` (primarily for `BatchNode`), treat keys and values as immutable [.cursor/rules/core_abstraction/communication.mdc:20]().
3. **Avoid Utility Exceptions**: Let the framework's retry logic in `BaseNode` handle transient failures from utility calls [docs/guide.md:91-92]().
4. **YAML over JSON**: For structured outputs, prefer YAML to avoid complex escaping issues common with LLMs [.cursor/rules/design_pattern/structure.mdc:87-112]().

Sources: [docs/guide.md:89-92](), [.cursor/rules/core_abstraction/communication.mdc:16-23](), [.cursor/rules/design_pattern/structure.mdc:87-90]()

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/chunking.md](docs/utility_function/chunking.md)
- [docs/utility_function/embedding.md](docs/utility_function/embedding.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [docs/utility_function/text_to_speech.md](docs/utility_function/text_to_speech.md)
- [docs/utility_function/vector.md](docs/utility_function/vector.md)
- [docs/utility_function/websearch.md](docs/utility_function/websearch.md)

</details>



This page provides practical implementation guidance for the utility functions and integration components that PocketFlow applications rely on. These are the building blocks that nodes call during their `exec()` phase to interact with external services, LLMs, databases, and APIs.

**Scope**: This page covers implementation patterns for individual utility functions and integration components. For the overall development methodology, see [Agentic Coding Methodology](#4). For complete application examples, see [Cookbook Examples](#6). For specific integration topics, see the child pages on [LLM Integration](#5.1), [External Tool Integration](#5.2), [Model Context Protocol (MCP)](#5.3), [Vector Operations and Embeddings](#5.4), and [Real-Time Streaming](#5.5).

---

## Utility Functions in PocketFlow Architecture

PocketFlow deliberately excludes built-in utility functions. Instead, applications implement their own utilities tailored to their specific needs. This design principle enables vendor neutrality, flexibility, and optimization control.

### Architecture Overview

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Node1["Node.exec()"]
        Node2["Node.exec()"]
        Node3["Node.exec()"]
    end
    
    subgraph Utilities["Utility Layer (User-Implemented)"]
        LLM["call_llm()"]
        Search["search_web()"]
        Embed["get_embedding()"]
        Chunk["text_chunking()"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Brave["Brave Search"]
        FAISS["FAISS Index"]
        NLTK["NLTK Library"]
    end
    
    Node1 --> LLM
    Node2 --> Search
    Node3 --> Embed
    Node3 --> Chunk
    
    LLM --> OpenAI
    LLM --> Anthropic
    Search --> Brave
    Embed --> OpenAI
    Chunk --> NLTK
```

**Diagram: Utility Function Architecture**

Sources: [docs/guide.md:58-90](), [docs/utility_function/llm.md:13-94](), [docs/utility_function/websearch.md:9-19]()

### Characteristics of Utility Functions

| Characteristic | Description | Example |
|---|---|---|
| **External Interface** | Interact with services outside the PocketFlow graph | `call_llm()`, `search_web()`, `get_embedding()` |
| **No Graph State** | Do not access the shared store directly | Parameters passed from `Node.exec()` |
| **Idempotent** | Safe to retry on failure | LLM calls, API requests |
| **Testable** | Include standalone test via `if __name__ == "__main__"` | [docs/guide.md:85-88]() |
| **Single Responsibility** | One file per API/service | `utils/call_llm.py`, `utils/websearch.py` |

Sources: [docs/guide.md:58-92](), [.cursorrules:58-92]()

---

## Basic LLM Wrapper Pattern

The most common utility function is `call_llm()`, which wraps LLM API calls. The basic pattern separates client initialization from the call interface.

### Minimal Implementation

```mermaid
graph LR
    Prompt["prompt: str"] --> CallLLM["call_llm()"]
    CallLLM --> Client["OpenAI Client"]
    Client --> API["GPT-4o API"]
    API --> Response["response: str"]
    Response --> CallLLM
    CallLLM --> Return["return response"]
```

**Diagram: Basic LLM Wrapper Flow**

**Pattern Structure:**

| Component | Purpose | Example |
|---|---|---|
| **API Key Management** | Secure credential storage | `api_key="YOUR_API_KEY_HERE"` |
| **Client Initialization** | Create API client | `OpenAI(api_key=...)` |
| **Request Construction** | Format messages | `[{"role": "user", "content": prompt}]` |
| **Response Extraction** | Extract text from response | `r.choices[0].message.content` |
| **Test Harness** | Verify functionality | `if __name__ == "__main__"` block |

Sources: [docs/utility_function/llm.md:13-26](), [docs/guide.md:74-88]()

### Multi-Provider Support Pattern

PocketFlow supports any provider through simple wrappers. For details, see [LLM Integration](#5.1).

| Provider | Implementation Snippet | Source |
|---|---|---|
| **OpenAI** | `client.chat.completions.create(model="gpt-4o", ...)` | [docs/utility_function/llm.md:15-22]() |
| **Anthropic** | `client.messages.create(model="claude-sonnet-4-0", ...)` | [docs/utility_function/llm.md:32-42]() |
| **Google** | `client.models.generate_content(model='gemini-2.5-pro', ...)` | [docs/utility_function/llm.md:46-54]() |
| **Ollama** | `ollama.chat(model="llama2", ...)` | [docs/utility_function/llm.md:74-81]() |
| **DeepSeek** | `OpenAI(base_url="https://api.deepseek.com", ...)` | [docs/utility_function/llm.md:85-93]() |

Sources: [docs/utility_function/llm.md:13-94]()

---

## Error Handling Strategy

PocketFlow's built-in retry mechanism works best when utilities **do not** catch exceptions. Let exceptions propagate to the Node, which will retry according to `max_retries` and `wait` parameters.

### Exception Propagation Pattern

```mermaid
graph TB
    NodeExec["Node.exec()"]
    Utility["Utility Function"]
    API["External API"]
    
    NodeExec -->|"call utility"| Utility
    Utility -->|"no try/except"| API
    API -->|"exception"| Utility
    Utility -->|"propagate"| NodeExec
    
    NodeExec --> Retry{retry < max_retries}
    Retry -->|"yes"| Wait["time.sleep(wait)"]
    Wait --> NodeExec
```

**Diagram: Error Handling and Propagation**

**Anti-pattern** (avoid this):
```python
# ❌ Don't do this in utilities
def call_llm(prompt):
    try:
        return client.chat.completions.create(...)
    except Exception:
        return "Error occurred"  # Prevents PocketFlow's retry mechanism
```

**Correct pattern**:
```python
# ✅ Let exceptions propagate
def call_llm(prompt):
    # No try/except - let Node handle retries
    return client.chat.completions.create(...)
```

Sources: [docs/guide.md:91-92](), [.cursorrules:91-92]()

---

## Vector and Embedding Operations

RAG systems require embedding generation and vector search. For details, see [Vector Operations and Embeddings](#5.4).

### Embedding Integration

PocketFlow recommends implementing `get_embedding` as a utility. Common providers include OpenAI (`text-embedding-ada-002`), Google Vertex AI, and AWS Bedrock.

| Provider | Client / Library | Output | Source |
|---|---|---|---|
| **OpenAI** | `openai.OpenAI` | `np.array` (float32) | [docs/utility_function/embedding.md:31-44]() |
| **Vertex AI** | `vertexai.preview.language_models` | `emb[0]` | [docs/utility_function/embedding.md:61-70]() |
| **Hugging Face** | `requests.post(API_URL, ...)` | `res.json()[0]` | [docs/utility_function/embedding.md:95-104]() |

### Vector Search Tools

Popular solutions for indexing and retrieval include:
- **FAISS**: Local, high-performance L2/Inner Product search [docs/utility_function/vector.md:29-49]()
- **Chroma**: Open-source, persistent vector database [docs/utility_function/vector.md:173-191]()
- **Pinecone/Qdrant**: Managed cloud vector databases [docs/utility_function/vector.md:52-107]()

Sources: [docs/utility_function/embedding.md:1-116](), [docs/utility_function/vector.md:1-219]()

---

## Text Chunking Strategies

Chunking is a critical utility for RAG and long-context processing. For details, see [Vector Operations and Embeddings](#5.4).

| Strategy | Implementation | Pros/Cons | Source |
|---|---|---|---|
| **Naive (Fixed-Size)** | `text[i : i + size]` | Simple, but breaks sentences | [docs/utility_function/chunking.md:22-31]() |
| **Sentence-Based** | `nltk.sent_tokenize(text)` | Maintains coherence | [docs/utility_function/chunking.md:35-46]() |
| **Paragraph-Based** | Split by `\n\n` | Preserves structure | [docs/utility_function/chunking.md:52]() |

Sources: [docs/utility_function/chunking.md:1-54]()

---

## Caching Strategies

Caching LLM responses improves performance and reduces costs, but conflicts with Node retry mechanisms if not handled carefully.

### Cache-Aware Pattern

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_call(prompt):
    # Actual implementation
    pass

def call_llm(prompt, use_cache):
    if use_cache:
        return cached_call(prompt)
    # Bypass cache for retries
    return cached_call.__wrapped__(prompt)

class SummarizeNode(Node):
    def exec(self, text):
        # Use cache only if it's the first attempt (cur_retry == 0)
        return call_llm(f"Summarize: {text}", self.cur_retry == 0)
```

Sources: [docs/utility_function/llm.md:115-145]()

---

## External Tool Integration

PocketFlow agents interact with the world through utility functions like web search and TTS. For details, see [External Tool Integration](#5.2).

### Web Search Providers
- **Google Custom Search**: Paid, high quality [docs/utility_function/websearch.md:23-40]()
- **Brave Search**: Developer-friendly API [docs/utility_function/websearch.md:75-92]()
- **DuckDuckGo**: Free, limited data [docs/utility_function/websearch.md:59-72]()

### Text-to-Speech (TTS)
- **ElevenLabs**: High-quality neural voices [docs/utility_function/text_to_speech.md:89-106]()
- **Amazon Polly**: Scalable, reliable [docs/utility_function/text_to_speech.md:21-36]()
- **Google Cloud TTS**: Extensive language support [docs/utility_function/text_to_speech.md:39-51]()

Sources: [docs/utility_function/websearch.md:1-112](), [docs/utility_function/text_to_speech.md:1-106]()

---

## Implementation Roadmap

For more detailed information on specific implementation topics, visit the following child pages:

- **[LLM Integration](#5.1)**: Multi-provider support, chat history, and caching.
- **[External Tool Integration](#5.2)**: Web search, API wrappers, and custom toolkits.
- **[Model Context Protocol (MCP)](#5.3)**: Standardized tool interfaces and MCP servers.
- **[Vector Operations and Embeddings](#5.4)**: RAG pipelines, chunking, and indexing.
- **[Real-Time Streaming](#5.5)**: WebSocket, SSE, and interactive response handling.
- **[Visualization and Debugging](#5.6)**: Observability, Mermaid diagrams, and tracing.
- **[Agent-to-Agent (A2A) Protocol](#5.7)**: JSON-RPC communication and task management.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [cookbook/pocketflow-voice-chat/utils/call_llm.py](cookbook/pocketflow-voice-chat/utils/call_llm.py)
- [cookbook/pocketflow-voice-chat/utils/speech_to_text.py](cookbook/pocketflow-voice-chat/utils/speech_to_text.py)
- [cookbook/pocketflow-voice-chat/utils/text_to_speech.py](cookbook/pocketflow-voice-chat/utils/text_to_speech.py)
- [cookbook/pocketflow-voice-chat/utils/tts_output.mp3](cookbook/pocketflow-voice-chat/utils/tts_output.mp3)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)

</details>



This document covers integration with Large Language Model (LLM) providers within the PocketFlow framework. It focuses on establishing connections to various LLM APIs, handling chat history, prompt caching, and multi-provider support. Following PocketFlow's minimalist philosophy, these integrations are typically implemented as **Utility Functions** [docs/guide.md:58-65]() that are then called by **Nodes** [docs/guide.md:113-118]().

## Provider Landscape

PocketFlow's zero-dependency core means LLM integrations are decoupled from the graph logic. The framework supports any provider through standard client libraries or HTTP requests.

### Major LLM Providers and Wrappers

| **Provider** | **Implementation Pattern** | **Key Code Reference** |
|--------------|---------------------------|-------------------------|
| **OpenAI** | Standard `chat.completions` | [docs/utility_function/llm.md:13-26]() |
| **Anthropic** | `messages.create` | [docs/utility_function/llm.md:30-42]() |
| **Google** | `genai.Client` | [docs/utility_function/llm.md:44-54]() |
| **Ollama** | Local `chat` | [docs/utility_function/llm.md:72-81]() |
| **DeepSeek** | OpenAI-compatible base URL | [docs/utility_function/llm.md:83-93]() |

## Basic Integration Pattern

The following diagram bridges the **Natural Language Space** (prompts/messages) to the **Code Entity Space** (Nodes and Utility functions).

### LLM Execution Data Flow
```mermaid
graph TB
    subgraph "Shared State [shared_store]"
        Context["'messages': list[dict]"]
        Output["'llm_response': str"]
    end
    
    subgraph "PocketFlow Node [BaseNode]"
        NodeExec["Node.exec()"]
        NodeRetry["Node.cur_retry"]
    end
    
    subgraph "Utility Layer [utils/call_llm.py]"
        Wrapper["call_llm(messages)"]
        Cache["@lru_cache"]
    end
    
    subgraph "External API"
        OpenAI["OpenAI/Anthropic API"]
    end
    
    Context --> NodeExec
    NodeExec --> Wrapper
    NodeRetry -.->|Informs cache bypass| Wrapper
    Wrapper --> Cache
    Cache --> OpenAI
    OpenAI --> Output
    Output --> Context
```
Sources: [docs/utility_function/llm.md:115-145](), [cookbook/pocketflow-voice-chat/utils/call_llm.py:4-13]()

## Implementation Patterns

### 1. Handling Chat History
Instead of passing a single string prompt, robust implementations pass a list of message objects to maintain conversation context [docs/utility_function/llm.md:99-110]().

```python
# cookbook/pocketflow-voice-chat/utils/call_llm.py:4-13
def call_llm(messages):
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key"))
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        temperature=0.7
    )
    
    return response.choices[0].message.content
```

### 2. Prompt Caching and Node Retries
PocketFlow Nodes include a built-in retry mechanism. When using `lru_cache` for LLM calls, a conflict arises: retries would return the same cached failure or stale result. The recommended pattern is to bypass the cache if `cur_retry > 0` [docs/utility_function/llm.md:123-145]().

```python
# Pattern for cache-aware LLM calls
@lru_cache(maxsize=1000)
def cached_call(prompt):
    # Actual API call here
    pass

def call_llm(prompt, use_cache):
    if use_cache:
        return cached_call(prompt)
    return cached_call.__wrapped__(prompt) # Bypass cache

class SummarizeNode(Node):
    def exec(self, text):
        # Only use cache on the first attempt
        return call_llm(f"Summarize: {text}", self.cur_retry == 0)
```
Sources: [docs/utility_function/llm.md:130-145]()

## Multi-Provider Support

PocketFlow encourages wrapping different providers in a unified `call_llm` interface.

### Provider Integration Table
| Provider | Library | Implementation Detail |
| :--- | :--- | :--- |
| **Azure** | `openai.AzureOpenAI` | Requires `api_version` and `azure_endpoint` [docs/utility_function/llm.md:58-70]() |
| **Anthropic** | `anthropic.Anthropic` | Uses `messages.create` with `max_tokens` [docs/utility_function/llm.md:32-41]() |
| **DeepSeek** | `openai.OpenAI` | Uses `base_url="https://api.deepseek.com"` [docs/utility_function/llm.md:86-87]() |

### Multi-Modal and Specialized APIs
Beyond text generation, PocketFlow utilities often include specialized LLM endpoints for audio and vision.

```mermaid
graph LR
    subgraph "Audio Utilities"
        STT["speech_to_text_api()"]
        TTS["text_to_speech_api()"]
    end
    
    subgraph "OpenAI Models"
        Whisper["gpt-4o-transcribe"]
        TTSModel["gpt-4o-mini-tts"]
    end
    
    STT -->|audio_data| Whisper
    TTS -->|text| TTSModel
```
Sources: [cookbook/pocketflow-voice-chat/utils/speech_to_text.py:5-19](), [cookbook/pocketflow-voice-chat/utils/text_to_speech.py:4-18]()

## Best Practices for LLM Nodes

1.  **Avoid Exception Handling in Utilities**: Let the `Node`'s built-in retry mechanism handle API timeouts or transient failures [docs/guide.md:91-92]().
2.  **Environment Variables**: Always store API keys in environment variables (e.g., `OPENAI_API_KEY`) rather than hardcoding [docs/utility_function/llm.md:27-28]().
3.  **Logging**: Implement logging within the `call_llm` wrapper to track prompts and responses for debugging [docs/utility_function/llm.md:150-155]().
4.  **Structured Data**: Use the `shared_store` to pass `messages` lists between nodes to maintain state without global variables [docs/guide.md:94-100]().

### LLM Node Structure
```python
class LLMNode(Node):
    def prep(self, shared):
        # Extract messages from shared store
        return shared.get("history", [])

    def exec(self, messages):
        # Call the utility function
        return call_llm(messages)

    def post(self, shared, response):
        # Update store and route
        shared["history"].append({"role": "assistant", "content": response})
        return "continue"
```
Sources: [docs/guide.md:113-118](), [cookbook/pocketflow-voice-chat/utils/call_llm.py:4-13]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [cookbook/pocketflow-text2sql/README.md](cookbook/pocketflow-text2sql/README.md)
- [cookbook/pocketflow-text2sql/docs/design.md](cookbook/pocketflow-text2sql/docs/design.md)
- [cookbook/pocketflow-text2sql/ecommerce.db](cookbook/pocketflow-text2sql/ecommerce.db)
- [cookbook/pocketflow-text2sql/flow.py](cookbook/pocketflow-text2sql/flow.py)
- [cookbook/pocketflow-text2sql/main.py](cookbook/pocketflow-text2sql/main.py)
- [cookbook/pocketflow-text2sql/nodes.py](cookbook/pocketflow-text2sql/nodes.py)
- [cookbook/pocketflow-text2sql/populate_db.py](cookbook/pocketflow-text2sql/populate_db.py)
- [cookbook/pocketflow-text2sql/requirements.txt](cookbook/pocketflow-text2sql/requirements.txt)
- [cookbook/pocketflow-text2sql/utils/call_llm.py](cookbook/pocketflow-text2sql/utils/call_llm.py)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/chunking.md](docs/utility_function/chunking.md)
- [docs/utility_function/embedding.md](docs/utility_function/embedding.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [docs/utility_function/text_to_speech.md](docs/utility_function/text_to_speech.md)
- [docs/utility_function/vector.md](docs/utility_function/vector.md)
- [docs/utility_function/websearch.md](docs/utility_function/websearch.md)

</details>



This page explains how to implement external tool wrappers for PocketFlow applications. These utilities enable your nodes to interact with web search engines, databases, APIs, and other external services.

**Key Philosophy**: PocketFlow provides **zero built-in utilities**. You implement wrappers for the tools you need.

## Why No Built-in Utilities?

PocketFlow deliberately avoids providing built-in tool wrappers for several reasons:

1.  **API Volatility**: Vendor APIs change frequently, requiring constant maintenance.
2.  **Vendor Lock-in**: Hard-coded integrations force dependency on specific providers.
3.  **Flexibility**: You may want to switch vendors, use fine-tuned models, or run services locally.
4.  **Optimization**: Custom implementations enable prompt caching, batching, and streaming without framework constraints.

Instead, PocketFlow provides the **Graph abstraction** and expects you to implement your own utilities based on your needs. This trades convenience for simplicity, control, and vendor neutrality.

Sources: [docs/guide.md:58-92](), [docs/utility_function/llm.md:10-11]()

## The Utility Function Pattern

Think of your LLM system as a brain that needs a body to interact with the world. Utility functions are this body:

**Diagram: Utility Functions as the System "Body"**
```mermaid
graph TB
    subgraph "LLM System (Brain)"
        Nodes["Node Graph<br/>Decision Making<br/>Task Orchestration"]
    end
    
    subgraph "Utility Functions (Body)"
        Input["Reading Inputs<br/>get_slack_messages()<br/>read_email()<br/>query_database()"]
        Output["Writing Outputs<br/>send_email()<br/>save_to_db()<br/>generate_report()"]
        Tools["Using External Tools<br/>call_llm()<br/>search_web()<br/>embed_text()"]
    end
    
    Nodes --> Input
    Nodes --> Output
    Nodes --> Tools
```

Sources: [docs/guide.md:58-65]()

### What Are Utility Functions?

Utility functions are **external** to your AI system logic. They handle:

*   **Reading inputs**: Retrieving Slack messages, reading emails, querying databases.
*   **Writing outputs**: Generating reports, sending emails, updating records.
*   **Using external tools**: Calling LLMs, searching the web, generating embeddings.

**Important**: LLM-based tasks (summarizing, analyzing sentiment) are **NOT** utility functions. They are core logic internal to your AI system, implemented in node `exec()` methods.

Sources: [docs/guide.md:58-66]()

## Implementing Tool Wrappers

### File Structure

Organize utilities in a dedicated directory with one file per integration. This is a standard convention in PocketFlow projects:

```
my_project/
├── utils/
│   ├── __init__.py
│   ├── call_llm.py       # LLM provider wrapper
│   ├── search_web.py     # Web search wrapper
│   ├── get_embedding.py  # Embedding service wrapper
│   └── query_db.py       # Database wrapper
├── nodes.py
├── flow.py
└── main.py
```

Sources: [docs/guide.md:58-73](), [cookbook/pocketflow-text2sql/README.md:80-89]()

### Documentation and Testing Pattern

Document each utility function with its name, input/output types, and necessity. Each utility file should include a `if __name__ == "__main__":` block for isolated testing.

**Diagram: Testing Utility Functions**
```mermaid
graph LR
    subgraph "utils/call_llm.py"
        FunctionDef["def call_llm(prompt):<br/>OpenAI/Anthropic API call"]
        MainBlock["if __name__ == '__main__':<br/>print(call_llm('Hello'))"]
    end
    
    subgraph "Execution"
        DirectRun["python utils/call_llm.py"]
        Result["Verify API connectivity<br/>Check response format"]
    end
    
    FunctionDef --> MainBlock
    DirectRun --> Result
```

Sources: [docs/guide.md:67-88](), [cookbook/pocketflow-text2sql/utils/call_llm.py:4-14]()

## Web Search Integration

PocketFlow recommends wrapping established search APIs. Common choices include Google, Bing, DuckDuckGo, Brave, and SerpApi.

### Example: DuckDuckGo Instant Answer
DuckDuckGo is often used for simple, free lookups without API keys.

```python
import requests

def search_ddg(query):
    url = "https://api.duckduckgo.com/"
    params = {"q": query, "format": "json"}
    response = requests.get(url, params=params)
    return response.json()
```

Sources: [docs/utility_function/websearch.md:58-72]()

### Search Provider Comparison

| API | Free Tier | Pricing |
| :--- | :--- | :--- |
| **Google Custom Search** | 100 queries/day | $5 per 1000 |
| **Bing Web Search** | 1,000 queries/month | $15–$25 per 1,000 |
| **Brave Search** | 2,000 queries/month | $3 per 1k (Base) |
| **SerpApi** | 100 searches/month | Starts at $75/month |

Sources: [docs/utility_function/websearch.md:11-18]()

## Database Integration

Database interactions are typically handled directly within Nodes or via small utility wrappers. The `pocketflow-text2sql` cookbook demonstrates direct integration with SQLite.

**Diagram: Data Flow in Text-to-SQL Tooling**
```mermaid
graph LR
    subgraph "Node Space"
        GS["GetSchema (Node)"]
        ES["ExecuteSQL (Node)"]
    end

    subgraph "Code Entity Space"
        SQL["sqlite3.connect()"]
        CUR["cursor.execute()"]
        DB["ecommerce.db"]
    end

    GS -.-> SQL
    ES -.-> CUR
    SQL --> DB
    CUR --> DB
```

### Implementation Example (SQLite)
In the `GetSchema` node, the database is treated as an external tool to extract metadata:

```python
class GetSchema(Node):
    def exec(self, db_path):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        # ... logic to format schema string
        conn.close()
        return schema_string
```

Sources: [cookbook/pocketflow-text2sql/nodes.py:7-26](), [cookbook/pocketflow-text2sql/nodes.py:68-100]()

## Vector Operations and Embeddings

For RAG (Retrieval-Augmented Generation), utilities are required to interface with embedding providers and vector databases.

### Embedding Utilities
Wrappers for OpenAI, Azure, Google Vertex, and others are implemented as simple functions:

```python
def get_embedding(text):
    from openai import OpenAI
    client = OpenAI()
    response = client.embeddings.create(model="text-embedding-3-small", input=text)
    return response.data[0].embedding
```

Sources: [docs/utility_function/embedding.md:30-44]()

### Vector Database Integration
PocketFlow supports any vector store (FAISS, Pinecone, Qdrant, etc.) by wrapping their client libraries.

| Tool | Type | Pricing |
| :--- | :--- | :--- |
| **FAISS** | Self-hosted | Open-source |
| **Pinecone** | Cloud | 2GB Free |
| **Chroma** | Self-hosted | Apache 2.0 |
| **Qdrant** | Cloud/Self | 1GB Free Cloud |

Sources: [docs/utility_function/vector.md:11-21]()

## Error Handling in Tools

A critical design principle in PocketFlow is the separation of concerns regarding errors.

### Avoid Exception Handling in Utilities
Utility functions should **not** catch exceptions internally. Instead, they should let the exception bubble up to the calling Node.

> **Avoid Exception Handling in Utilities**: If a utility function is called from a Node's `exec()` method, avoid using `try...except` blocks within the utility. Let the Node's built-in retry mechanism handle failures.

Sources: [docs/guide.md:91-92]()

### Leveraging Node Retries
Because utilities raise exceptions, the `Node` class can manage retries, backoff, and fallbacks centrally.

```python
class SearchNode(Node):
    def exec(self, query):
        # If search_web fails, Node will retry automatically
        return search_web(query)

# Configuration with retries
node = SearchNode(max_retries=3, wait=5)
```

Sources: [docs/guide.md:91-92](), [cookbook/pocketflow-text2sql/nodes.py:117-133]()

## Best Practices

1.  **Start Naive**: Use simple implementations (e.g., Fixed-size chunking) before optimizing for performance. [docs/utility_function/chunking.md:13-16]()
2.  **Environment Variables**: Always store API keys in environment variables (e.g., `OPENAI_API_KEY`) rather than hardcoding. [docs/utility_function/llm.md:27-28]()
3.  **Utility before Flow**: If the system's bottleneck is a legacy interface, design and test the utility functions before architecting the flow. [docs/guide.md:89-90]()
4.  **YAML for Structure**: When tools require structured output from LLMs (like SQL queries), use YAML for reliability. [cookbook/pocketflow-text2sql/nodes.py:47-55]()

Sources: [docs/guide.md:89-92](), [docs/utility_function/chunking.md:13-16](), [cookbook/pocketflow-text2sql/nodes.py:47-55]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-mcp/README.md](cookbook/pocketflow-mcp/README.md)
- [cookbook/pocketflow-mcp/main.py](cookbook/pocketflow-mcp/main.py)
- [cookbook/pocketflow-mcp/requirements.txt](cookbook/pocketflow-mcp/requirements.txt)
- [cookbook/pocketflow-mcp/simple_server.py](cookbook/pocketflow-mcp/simple_server.py)
- [cookbook/pocketflow-mcp/utils.py](cookbook/pocketflow-mcp/utils.py)

</details>



## Purpose and Scope

This document explains how to integrate Model Context Protocol (MCP) servers with PocketFlow applications. MCP provides a standardized interface for AI agents to discover and invoke tools hosted in external processes. This page covers MCP architecture, client-server communication patterns, and the three-node agent pattern for MCP-based workflows.

For general tool integration patterns without MCP, see [External Tool Integration](5.2). For basic agent patterns using direct function calling, see [Agent Pattern](3.1).

---

## What is Model Context Protocol

Model Context Protocol (MCP) is a standardized protocol for exposing tools and resources to LLM applications. Unlike direct function calling where tools are embedded in application code, MCP tools are hosted in separate server processes that communicate with clients via a standard interface.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Communication** | Stdio-based JSON-RPC protocol between client and server processes |
| **Tool Discovery** | Dynamic tool listing via `list_tools()` API |
| **Tool Invocation** | Standardized `call_tool(name, arguments)` interface |
| **Process Isolation** | Tools run in separate server processes from the agent |
| **Standardization** | Consistent protocol across different tool providers |

The PocketFlow MCP example uses the `fastmcp` library for server implementation and the official `mcp` Python SDK for client integration.

**Sources:** [cookbook/pocketflow-mcp/README.md:1-68](), [cookbook/pocketflow-mcp/requirements.txt:1-5]()

---

## MCP vs Direct Function Calling

The cookbook example provides a configurable comparison between MCP and direct function calling using a simple toggle flag.

### Comparison Table

| Feature | Direct Function Calling | MCP Approach |
|---------|------------------------|--------------|
| **Location** | Functions embedded in `local_call_tool()` | Tools in separate `simple_server.py` process |
| **Discovery** | Hardcoded in `local_get_tools()` | Dynamic via `session.list_tools()` |
| **Invocation** | Direct Python function call | JSON-RPC via `session.call_tool()` |
| **Modification** | Requires changing `utils.py` | Add tools to server without client changes |
| **Process Model** | Single process | Client-server with stdio communication |
| **Standardization** | Application-specific | Protocol-based standard interface |

### Toggle Implementation

The implementation uses a global `MCP` flag in `cookbook/pocketflow-mcp/utils.py` [cookbook/pocketflow-mcp/utils.py:8-9]() to switch between approaches:

```python
# Global flag to control whether to use MCP or local implementation
MCP = False
```

Both `get_tools()` and `call_tool()` functions dispatch to either MCP or local implementations based on this flag, demonstrating equivalent functionality with different architectures [cookbook/pocketflow-mcp/utils.py:18-23](), [cookbook/pocketflow-mcp/utils.py:109-114]().

**Sources:** [cookbook/pocketflow-mcp/README.md:28-49](), [cookbook/pocketflow-mcp/utils.py:7-23](), [cookbook/pocketflow-mcp/utils.py:109-114]()

---

## MCP Integration Architecture

### System Components

```mermaid
flowchart TB
    subgraph "Agent Process (PocketFlow)"
        GetToolsNode["GetToolsNode"]
        DecideToolNode["DecideToolNode"]
        ExecuteToolNode["ExecuteToolNode"]
        get_tools["get_tools()"]
        call_tool["call_tool()"]
        GetToolsNode --> get_tools
        ExecuteToolNode --> call_tool
    end
    
    subgraph "MCP Client SDK (mcp library)"
        ClientSession["ClientSession"]
        stdio_client["stdio_client()"]
        list_tools["session.list_tools()"]
        call_tool_api["session.call_tool()"]
    end
    
    subgraph "Server Process (External)"
        simple_server["simple_server.py"]
        FastMCP["FastMCP('Math Operations Server')"]
        add_tool["@mcp.tool() add()"]
        subtract_tool["@mcp.tool() subtract()"]
        multiply_tool["@mcp.tool() multiply()"]
        divide_tool["@mcp.tool() divide()"]
        FastMCP --> add_tool
        FastMCP --> subtract_tool
        FastMCP --> multiply_tool
        FastMCP --> divide_tool
    end
    
    get_tools --> stdio_client
    stdio_client --> ClientSession
    ClientSession --> list_tools
    list_tools -. "stdio JSON-RPC" .-> simple_server
    
    call_tool --> stdio_client
    ClientSession --> call_tool_api
    call_tool_api -. "stdio JSON-RPC" .-> simple_server
```

### Communication Flow

1. **Server Initialization**: `simple_server.py` defines tools using the `@mcp.tool()` decorator [cookbook/pocketflow-mcp/simple_server.py:7-27]().
2. **Client Connection**: `mcp_get_tools` establishes a stdio-based connection to the server subprocess using `StdioServerParameters` [cookbook/pocketflow-mcp/utils.py:29-34]().
3. **Tool Discovery**: The client initializes a `ClientSession` and calls `session.list_tools()` to retrieve available tool definitions [cookbook/pocketflow-mcp/utils.py:35-38]().
4. **Tool Execution**: The client calls `session.call_tool(tool_name, arguments)` with JSON-serializable parameters [cookbook/pocketflow-mcp/utils.py:128-129]().
5. **Result Return**: The server executes the logic (e.g., `add(a, b)`) and returns the result via stdio [cookbook/pocketflow-mcp/simple_server.py:8-10]().

**Sources:** [cookbook/pocketflow-mcp/utils.py:25-40](), [cookbook/pocketflow-mcp/utils.py:116-131](), [cookbook/pocketflow-mcp/simple_server.py:1-31]()

---

## Tool Discovery Process

### Discovery Implementation

```mermaid
sequenceDiagram
    participant GN as GetToolsNode
    participant GT as get_tools()
    participant MGT as mcp_get_tools()
    participant SP as StdioServerParameters
    participant SS as ClientSession
    participant Server as simple_server.py
    
    GN->>GT: get_tools("simple_server.py")
    GT->>MGT: if MCP == True
    MGT->>SP: command="python", args=["simple_server.py"]
    MGT->>SS: stdio_client(server_params)
    SS->>SS: await session.initialize()
    SS->>Server: session.list_tools()
    Server-->>SS: tools_response.tools
    SS-->>MGT: List of tool objects
    MGT-->>GT: Return tools
    GT-->>GN: Tools with schemas
```

### Tool Schema Structure

Each tool object returned by `list_tools()` contains a name, description, and an `inputSchema` following JSON Schema standards [cookbook/pocketflow-mcp/utils.py:44-55]().

The `GetToolsNode` formats this information into a string (`tool_info`) for LLM consumption in its `post` method [cookbook/pocketflow-mcp/main.py:23-38]():

```
[1] add
  Description: Add two numbers together
  Parameters:
    - a (integer): (Required)
    - b (integer): (Required)
```

**Sources:** [cookbook/pocketflow-mcp/utils.py:25-40](), [cookbook/pocketflow-mcp/main.py:6-38]()

---

## Tool Execution Process

### Execution Flow

```mermaid
flowchart LR
    subgraph "DecideToolNode (Code Space)"
        LLM["call_llm()"]
        YAML["yaml.safe_load()"]
        Extract["Extract tool_name & parameters"]
    end
    
    subgraph "ExecuteToolNode (Code Space)"
        CT["call_tool()"]
        MCT["mcp_call_tool()"]
    end
    
    subgraph "MCP Session (Protocol Space)"
        Init["session.initialize()"]
        Call["session.call_tool(tool_name, arguments)"]
        Result["result.content[0].text"]
    end
    
    LLM --> YAML
    YAML --> Extract
    Extract --> CT
    CT --> MCT
    MCT --> Init
    Init --> Call
    Call --> Result
```

### Parameter Extraction

The `DecideToolNode` uses structured output to extract tool selection and parameters. It prompts the LLM to return a YAML block [cookbook/pocketflow-mcp/main.py:57-68](), which is then parsed in the `post` method [cookbook/pocketflow-mcp/main.py:82-99]():

```yaml
thinking: |
    <LLM reasoning about numbers to extract>
tool: add
reason: <why this tool>
parameters:
    a: 982713504867129384651
    b: 73916582047365810293746529
```

### Tool Invocation

The `ExecuteToolNode` performs the actual call [cookbook/pocketflow-mcp/main.py:101-115]():

1. **Prep**: Retrieves `tool_name` and `parameters` from the `shared` store [cookbook/pocketflow-mcp/main.py:104]().
2. **Exec**: Calls the wrapper `call_tool("simple_server.py", tool_name, parameters)` [cookbook/pocketflow-mcp/main.py:110]().
3. **MCP Path**: If `MCP` is True, `mcp_call_tool` starts the server, initializes a session, and executes `session.call_tool` [cookbook/pocketflow-mcp/utils.py:116-131]().

**Sources:** [cookbook/pocketflow-mcp/utils.py:116-131](), [cookbook/pocketflow-mcp/main.py:40-115]()

---

## PocketFlow MCP Agent Pattern

### Three-Node Workflow

The standard MCP agent pattern in PocketFlow uses three sequential nodes [cookbook/pocketflow-mcp/main.py:131-139]():

```mermaid
graph LR
    GetToolsNode["GetToolsNode<br/>Discover tools"]
    DecideToolNode["DecideToolNode<br/>LLM selects tool"]
    ExecuteToolNode["ExecuteToolNode<br/>Call tool"]
    
    GetToolsNode -->|"decide"| DecideToolNode
    DecideToolNode -->|"execute"| ExecuteToolNode
    ExecuteToolNode -->|"done"| Terminal["Terminal"]
```

### Node Responsibilities

| Node | Prep Phase | Exec Phase | Post Phase |
|------|-----------|-----------|-----------|
| **GetToolsNode** | Returns server script path [cookbook/pocketflow-mcp/main.py:11]() | Calls `get_tools(server_path)` [cookbook/pocketflow-mcp/main.py:15]() | Stores tools/info, returns "decide" [cookbook/pocketflow-mcp/main.py:21-38]() |
| **DecideToolNode** | Builds prompt with `tool_info` [cookbook/pocketflow-mcp/main.py:43-74]() | Calls `call_llm(prompt)` [cookbook/pocketflow-mcp/main.py:79-80]() | Parses YAML, extracts `tool_name`, returns "execute" [cookbook/pocketflow-mcp/main.py:84-99]() |
| **ExecuteToolNode** | Extracts `tool_name` & `parameters` [cookbook/pocketflow-mcp/main.py:104]() | Calls `call_tool()` [cookbook/pocketflow-mcp/main.py:110]() | Prints final result, returns "done" [cookbook/pocketflow-mcp/main.py:113-115]() |

### Shared Store Schema

The workflow communicates via the `shared` store:

```python
shared = {
    "question": str,           # Input from user [main.py:142]
    "tools": List[Tool],       # Tool objects from MCP server [main.py:21]
    "tool_info": str,          # Formatted tool descriptions [main.py:37]
    "tool_name": str,          # Selected tool name [main.py:88]
    "parameters": Dict,        # Extracted tool parameters [main.py:89]
    "thinking": str            # LLM reasoning (optional) [main.py:90]
}
```

**Sources:** [cookbook/pocketflow-mcp/main.py:6-143](), [cookbook/pocketflow-mcp/README.md:50-62]()

---

## Implementation Details

### Server Implementation

The MCP server uses the `fastmcp` library to define tools with standard Python types [cookbook/pocketflow-mcp/simple_server.py:1-31]():

```python
from fastmcp import FastMCP

mcp = FastMCP("Math Operations Server")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers together"""
    return a + b
```

### Client Session Management

The MCP client uses async context managers for resource cleanup. Because PocketFlow's standard `Node` is synchronous, the utility functions use `asyncio.run()` to bridge to the async MCP SDK [cookbook/pocketflow-mcp/utils.py:28-40](), [cookbook/pocketflow-mcp/utils.py:119-131]():

```python
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        # ... perform list_tools or call_tool
```

### Local Implementation Comparison

The local implementation directly executes tools in-process, bypassing the protocol entirely [cookbook/pocketflow-mcp/utils.py:133-159]():

```python
def local_call_tool(server_script_path=None, tool_name=None, arguments=None):
    if tool_name == "add":
        return arguments["a"] + arguments["b"]
    # ...
```

This demonstrates that MCP provides protocol standardization rather than new logic—the same logic can be implemented either way by toggling the `MCP` flag.

**Sources:** [cookbook/pocketflow-mcp/simple_server.py:1-31](), [cookbook/pocketflow-mcp/utils.py:25-40](), [cookbook/pocketflow-mcp/utils.py:133-159]()

---

## Usage and Configuration

### Running the Example

```bash
# Install dependencies
pip install -r requirements.txt

# Set API key
export OPENAI_API_KEY="your-api-key"

# Run with default question
python main.py

# Run with custom question
python main.py --"What is 5 times 7?"
```

### Toggle Configuration

Switch between MCP and local implementations in `cookbook/pocketflow-mcp/utils.py` [cookbook/pocketflow-mcp/utils.py:8]():

```python
MCP = True   # Use MCP server
MCP = False  # Use local implementation
```

### Adding New Tools

**MCP Approach**: Add tools to `simple_server.py` using the `@mcp.tool()` decorator [cookbook/pocketflow-mcp/simple_server.py:7](). The agent will automatically discover them via `GetToolsNode` without code changes.

**Local Approach**: Update the hardcoded list in `local_get_tools()` [cookbook/pocketflow-mcp/utils.py:44-89]() and the switch-case logic in `local_call_tool()` [cookbook/pocketflow-mcp/utils.py:136-159]().

**Sources:** [cookbook/pocketflow-mcp/README.md:14-27](), [cookbook/pocketflow-mcp/main.py:118-143](), [cookbook/pocketflow-mcp/utils.py:8]()

---

## MCP Design Considerations

### When to Use MCP

| Use MCP When | Use Direct Functions When |
|--------------|--------------------------|
| Tools maintained by external teams | Tools tightly coupled to application logic |
| Reusable tools across multiple agents | Application-specific utilities |
| Tool isolation/sandboxing required | Performance-critical tight loops |
| Standardized tool marketplace desired | Minimizing dependencies preferred |

### Trade-offs

**MCP Benefits:**
- Protocol standardization enables tool sharing.
- Tools can be updated without redeploying agents.
- Process isolation improves security.
- Dynamic tool discovery at runtime.

**MCP Overhead:**
- Additional process spawn for each tool operation.
- Stdio communication latency.
- Async/await complexity (requires bridging to sync nodes).
- Additional dependency (`fastmcp`, `mcp` SDK).

**Sources:** [cookbook/pocketflow-mcp/README.md:28-49](), [cookbook/pocketflow-mcp/utils.py:1-160]()

---

# Page: Vector Operations and Embeddings

# Vector Operations and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-rag/README.md](cookbook/pocketflow-rag/README.md)
- [cookbook/pocketflow-rag/flow.py](cookbook/pocketflow-rag/flow.py)
- [cookbook/pocketflow-rag/main.py](cookbook/pocketflow-rag/main.py)
- [cookbook/pocketflow-rag/nodes.py](cookbook/pocketflow-rag/nodes.py)
- [cookbook/pocketflow-rag/utils.py](cookbook/pocketflow-rag/utils.py)
- [docs/utility_function/chunking.md](docs/utility_function/chunking.md)
- [docs/utility_function/embedding.md](docs/utility_function/embedding.md)
- [docs/utility_function/text_to_speech.md](docs/utility_function/text_to_speech.md)
- [docs/utility_function/vector.md](docs/utility_function/vector.md)
- [docs/utility_function/websearch.md](docs/utility_function/websearch.md)

</details>



This page covers vector operations, text embeddings, and similarity search capabilities for PocketFlow applications. These utilities enable retrieval-augmented generation (RAG), semantic search, and content similarity matching within your flows.

For LLM provider integrations, see [5.1 LLM Integration](). For RAG design patterns, see [3.3 RAG Pattern]().

## Overview

Vector operations in PocketFlow are implemented as user-defined utility functions that integrate with external embedding providers and vector databases. These utilities follow PocketFlow's minimalist philosophy—the framework provides the orchestration structure (Nodes and Flows), while you choose the specific tools for chunking, embedding, and indexing.

### Vector Operations Architecture

The following diagram bridges the Natural Language space (Queries/Docs) to the Code Entity space by mapping the RAG pipeline to specific PocketFlow classes used in the `pocketflow-rag` cookbook.

```mermaid
graph TD
    subgraph "Offline Flow (Indexing)"
        Docs["Raw Documents"] --> ChunkNode["ChunkDocumentsNode<br/>(BatchNode)"]
        ChunkNode -- "fixed_size_chunk()" --> EmbedNode["EmbedDocumentsNode<br/>(BatchNode)"]
        EmbedNode -- "get_embedding()" --> IndexNode["CreateIndexNode<br/>(Node)"]
        IndexNode -- "faiss.IndexFlatL2" --> FAISS["FAISS Index"]
    end
    
    subgraph "Online Flow (Retrieval)"
        Query["User Query"] --> QEmbedNode["EmbedQueryNode<br/>(Node)"]
        QEmbedNode -- "get_embedding()" --> RetrieveNode["RetrieveDocumentNode<br/>(Node)"]
        FAISS -.-> RetrieveNode
        RetrieveNode -- "index.search()" --> GenNode["GenerateAnswerNode<br/>(Node)"]
        GenNode -- "call_llm()" --> Answer["Final Answer"]
    end

    subgraph "Shared Store (State)"
        Store["shared['texts']<br/>shared['embeddings']<br/>shared['index']<br/>shared['query_embedding']"]
    end

    ChunkNode -.-> Store
    EmbedNode -.-> Store
    IndexNode -.-> Store
    QEmbedNode -.-> Store
    RetrieveNode -.-> Store
```
Sources: [cookbook/pocketflow-rag/nodes.py:7-143](), [cookbook/pocketflow-rag/flow.py:4-30](), [cookbook/pocketflow-rag/README.md:42-60]()

## Text Chunking Strategies

Text chunking prepares documents for embedding by splitting them into manageable pieces. In PocketFlow, this is typically handled by a `BatchNode` to process multiple documents efficiently.

### Chunking Implementation

The `ChunkDocumentsNode` uses a utility function to break down text. While simple fixed-size chunking is often the starting point, more advanced strategies can be swapped in.

| Strategy | Function Example | Pros/Cons |
| :--- | :--- | :--- |
| **Fixed-Size** | `fixed_size_chunk` | Simple, but may cut sentences mid-word. [docs/utility_function/chunking.md:26-31]() |
| **Sentence-Based** | `sentence_based_chunk` | Preserves coherence using `nltk.sent_tokenize`. [docs/utility_function/chunking.md:40-46]() |
| **Paragraph-Based** | Split by `\n\n` | Maintains context but results in uneven sizes. [docs/utility_function/chunking.md:52-52]() |

In the RAG cookbook, the `ChunkDocumentsNode` implementation flattens the results from `fixed_size_chunk` into a single list of chunks in its `post` method [cookbook/pocketflow-rag/nodes.py:16-27]().

Sources: [cookbook/pocketflow-rag/utils.py:27-31](), [docs/utility_function/chunking.md:8-54]()

## Embedding Services Integration

PocketFlow applications integrate with embedding providers through utility functions like `get_embedding`. These functions typically convert API responses into `numpy` arrays for compatibility with vector libraries like FAISS.

### Standard Embedding Function Pattern

A typical implementation using OpenAI's `text-embedding-ada-002` model:

```python
def get_embedding(text):
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    embedding = response.data[0].embedding
    return np.array(embedding, dtype=np.float32)
```
Sources: [cookbook/pocketflow-rag/utils.py:13-25](), [docs/utility_function/embedding.md:31-44]()

### Provider Comparison

| Provider | API Reference | Model Example |
| :--- | :--- | :--- |
| **OpenAI** | [Link](https://platform.openai.com/docs/api-reference/embeddings) | `text-embedding-ada-002` |
| **Google Vertex** | [Link](https://cloud.google.com/vertex-ai/docs/generative-ai/embeddings/get-text-embeddings) | `textembedding-gecko@001` |
| **AWS Bedrock** | [Link](https://docs.aws.amazon.com/bedrock/) | `amazon.titan-embed-text-v2:0` |
| **Jina** | [Link](https://jina.ai/embeddings/) | `jina-embeddings-v3` |

Sources: [docs/utility_function/embedding.md:18-117]()

## Vector Indexing and Search

Once embeddings are generated, they must be stored in a searchable index. PocketFlow nodes manage the lifecycle of these indices within the `shared` store.

### FAISS Integration (Local Search)

The `CreateIndexNode` utilizes `faiss.IndexFlatL2` to create a local, high-performance search index [cookbook/pocketflow-rag/nodes.py:53-61]().

```mermaid
graph LR
    subgraph "Vector Search Logic"
        Embeds["shared['embeddings']"] --> Create["faiss.IndexFlatL2(dimension)"]
        Create --> Add["index.add(embeddings)"]
        Add --> Search["index.search(query_vec, k=1)"]
    end
    
    subgraph "PocketFlow Nodes"
        IndexNode["CreateIndexNode<br/>exec(embeddings)"]
        SearchNode["RetrieveDocumentNode<br/>exec(inputs)"]
    end

    IndexNode --> Create
    IndexNode --> Add
    SearchNode --> Search
```
Sources: [cookbook/pocketflow-rag/nodes.py:45-67](), [cookbook/pocketflow-rag/nodes.py:86-117]()

### Vector Database Options

For production systems requiring persistence or cloud scaling, PocketFlow can integrate with external vector databases:

*   **FAISS**: Open-source, self-hosted, local [docs/utility_function/vector.md:29-49]().
*   **Pinecone**: Managed cloud service, 2GB free tier [docs/utility_function/vector.md:52-76]().
*   **Qdrant**: Cloud + self-host, supports payload filtering [docs/utility_function/vector.md:79-107]().
*   **Chroma**: Lightweight, embeddable, Apache 2.0 [docs/utility_function/vector.md:173-191]().

Sources: [docs/utility_function/vector.md:13-22]()

## Implementation Guide: RAG Pipeline

A complete RAG system in PocketFlow is composed of two distinct flows that interact via the `shared` store.

1.  **Offline Flow**: Triggered once or periodically to prepare data.
    *   `ChunkDocumentsNode`: Splits raw `texts` into chunks [cookbook/pocketflow-rag/nodes.py:7-27]().
    *   `EmbedDocumentsNode`: Converts chunks to vectors using `BatchNode` for efficiency [cookbook/pocketflow-rag/nodes.py:29-43]().
    *   `CreateIndexNode`: Builds the `faiss` index [cookbook/pocketflow-rag/nodes.py:45-67]().

2.  **Online Flow**: Triggered by user queries.
    *   `EmbedQueryNode`: Converts the user `query` into a vector [cookbook/pocketflow-rag/nodes.py:70-84]().
    *   `RetrieveDocumentNode`: Performs the similarity search against the index [cookbook/pocketflow-rag/nodes.py:86-117]().
    *   `GenerateAnswerNode`: Passes the retrieved text and original query to `call_llm` [cookbook/pocketflow-rag/nodes.py:119-143]().

The flows are connected using the `>>` operator in `flow.py` [cookbook/pocketflow-rag/flow.py:11-23]().

Sources: [cookbook/pocketflow-rag/main.py:68-82](), [cookbook/pocketflow-rag/README.md:42-60]()

---

# Page: Real-Time Streaming

# Real-Time Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-fastapi-websocket/README.md](cookbook/pocketflow-fastapi-websocket/README.md)
- [cookbook/pocketflow-fastapi-websocket/docs/design.md](cookbook/pocketflow-fastapi-websocket/docs/design.md)
- [cookbook/pocketflow-fastapi-websocket/flow.py](cookbook/pocketflow-fastapi-websocket/flow.py)
- [cookbook/pocketflow-fastapi-websocket/main.py](cookbook/pocketflow-fastapi-websocket/main.py)
- [cookbook/pocketflow-fastapi-websocket/nodes.py](cookbook/pocketflow-fastapi-websocket/nodes.py)
- [cookbook/pocketflow-fastapi-websocket/requirements.txt](cookbook/pocketflow-fastapi-websocket/requirements.txt)
- [cookbook/pocketflow-fastapi-websocket/static/index.html](cookbook/pocketflow-fastapi-websocket/static/index.html)
- [cookbook/pocketflow-fastapi-websocket/utils/__init__.py](cookbook/pocketflow-fastapi-websocket/utils/__init__.py)
- [cookbook/pocketflow-fastapi-websocket/utils/stream_llm.py](cookbook/pocketflow-fastapi-websocket/utils/stream_llm.py)
- [cookbook/pocketflow-llm-streaming/README.md](cookbook/pocketflow-llm-streaming/README.md)
- [cookbook/pocketflow-llm-streaming/main.py](cookbook/pocketflow-llm-streaming/main.py)
- [cookbook/pocketflow-llm-streaming/utils.py](cookbook/pocketflow-llm-streaming/utils.py)
- [cookbook/pocketflow-parallel-batch/main.py](cookbook/pocketflow-parallel-batch/main.py)
- [cookbook/pocketflow-parallel-batch/requirements.txt](cookbook/pocketflow-parallel-batch/requirements.txt)
- [cookbook/pocketflow-supervisor/README.md](cookbook/pocketflow-supervisor/README.md)
- [cookbook/pocketflow-supervisor/flow.py](cookbook/pocketflow-supervisor/flow.py)
- [cookbook/pocketflow-supervisor/main.py](cookbook/pocketflow-supervisor/main.py)
- [cookbook/pocketflow-supervisor/nodes.py](cookbook/pocketflow-supervisor/nodes.py)
- [cookbook/pocketflow-supervisor/requirements.txt](cookbook/pocketflow-supervisor/requirements.txt)
- [cookbook/pocketflow-supervisor/utils.py](cookbook/pocketflow-supervisor/utils.py)

</details>



This page documents patterns for implementing real-time streaming of LLM responses in PocketFlow applications. Real-time streaming delivers LLM-generated text incrementally as it is produced, rather than buffering the complete response before delivery. This improves perceived latency and enables user interaction or interruption during long-running generations.

**Scope**: This page covers LLM response streaming via WebSocket, integration with `AsyncNode` and `AsyncFlow`, and handling user interruptions using threading events.

---

## Streaming Architecture Overview

Real-time streaming in PocketFlow involves three layers: the LLM provider's streaming API, PocketFlow's async execution model, and the transport mechanism (WebSocket or CLI) to the user.

**Diagram: End-to-End Streaming Architecture (Web-based)**

```mermaid
graph TB
    subgraph "Client_Layer" ["Client Layer"]
        Browser["Browser WebSocket Client"]
    end
    
    subgraph "FastAPI_Server" ["FastAPI Server (main.py)"]
        WSEndpoint["websocket_endpoint()"]
        SharedStore["shared_store {websocket, user_message, conversation_history}"]
    end
    
    subgraph "PocketFlow_Layer" ["PocketFlow Layer (flow.py & nodes.py)"]
        AsyncFlow["AsyncFlow"]
        StreamingChatNode["StreamingChatNode (AsyncNode)"]
        PrepAsync["prep_async()"]
        ExecAsync["exec_async()"]
        PostAsync["post_async()"]
    end
    
    subgraph "LLM_Provider" ["LLM Provider (utils/stream_llm.py)"]
        StreamLLM["stream_llm() generator"]
        OpenAIAPI["OpenAI API (stream=True)"]
    end
    
    Browser -->|"JSON message"| WSEndpoint
    WSEndpoint -->|"update shared"| SharedStore
    WSEndpoint -->|"flow.run_async(shared)"| AsyncFlow
    AsyncFlow -->|"execute"| StreamingChatNode
    StreamingChatNode -->|"1"| PrepAsync
    PrepAsync -->|"2"| ExecAsync
    ExecAsync -->|"async for chunk"| StreamLLM
    StreamLLM -->|"API call"| OpenAIAPI
    OpenAIAPI -->|"yield chunk"| StreamLLM
    StreamLLM -->|"yield content"| ExecAsync
    ExecAsync -->|"websocket.send_text()"| WSEndpoint
    WSEndpoint -->|"stream to UI"| Browser
    ExecAsync -->|"3"| PostAsync
    PostAsync -->|"update history"| SharedStore
```

**Sources**: 
- [cookbook/pocketflow-fastapi-websocket/main.py:14-36]()
- [cookbook/pocketflow-fastapi-websocket/nodes.py:6-38]()
- [cookbook/pocketflow-fastapi-websocket/flow.py:1-6]()
- [cookbook/pocketflow-fastapi-websocket/docs/design.md:40-50]()

---

## AsyncNode Streaming Pattern

PocketFlow's `AsyncNode` enables streaming by allowing asynchronous iteration within the `exec_async` method. By storing the `websocket` object in the `shared` store, the node can transmit chunks directly to the client as they arrive from the LLM.

### StreamingChatNode Implementation

The implementation follows the standard three-phase lifecycle adapted for async streaming:
1. **prep_async**: Retrieves the `user_message` and `websocket` from `shared`. It also appends the user message to the `conversation_history` [cookbook/pocketflow-fastapi-websocket/nodes.py:7-14]().
2. **exec_async**: Sends a "start" signal to the UI, then iterates over the `stream_llm` generator. Each chunk is accumulated into `full_response` and sent immediately via the WebSocket [cookbook/pocketflow-fastapi-websocket/nodes.py:16-31]().
3. **post_async**: Updates the `conversation_history` in the `shared` store with the final complete assistant response [cookbook/pocketflow-fastapi-websocket/nodes.py:33-38]().

**Sources**:
- [cookbook/pocketflow-fastapi-websocket/nodes.py:6-38]()
- [cookbook/pocketflow-fastapi-websocket/docs/design.md:83-91]()

---

## LLM Provider Integration

Streaming requires an async generator that yields text fragments. PocketFlow utilities typically wrap provider SDKs (like OpenAI) to provide a clean interface for nodes.

**Diagram: LLM Streaming Utility Flow**

```mermaid
graph LR
    Node["StreamingChatNode.exec_async()"]
    StreamFunc["stream_llm(messages)"]
    AsyncClient["AsyncOpenAI Client"]
    APIStream["OpenAI Stream (AsyncIterator)"]
    
    Node -->|"await for chunk in"| StreamFunc
    StreamFunc -->|"create"| AsyncClient
    AsyncClient -->|"chat.completions.create(stream=True)"| APIStream
    APIStream -->|"yield chunk.choices[0].delta.content"| StreamFunc
    StreamFunc -->|"yield text"| Node
```

### OpenAI Async Streaming

The `stream_llm` utility handles the complexities of the OpenAI async iterator:

```python
async def stream_llm(messages):
    client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    stream = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        stream=True
    )
    async for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            yield chunk.choices[0].delta.content
```

**Sources**:
- [cookbook/pocketflow-fastapi-websocket/utils/stream_llm.py:4-16]()

---

## WebSocket Transport Layer

FastAPI's `WebSocket` support allows for persistent connections where the `shared_store` can be maintained for the duration of the session.

### WebSocket Lifecycle

1. **Connection**: The server accepts the connection and initializes a `shared_store` containing the `websocket` object and an empty `conversation_history` [cookbook/pocketflow-fastapi-websocket/main.py:15-22]().
2. **Message Loop**: The server enters a `while True` loop, waiting for user text. Upon receiving a message, it updates `shared_store["user_message"]` and runs the `AsyncFlow` [cookbook/pocketflow-fastapi-websocket/main.py:25-33]().
3. **Flow Execution**: The `StreamingChatNode` uses the `websocket` reference to send JSON-encoded events (`start`, `chunk`, `end`) back to the client [cookbook/pocketflow-fastapi-websocket/nodes.py:19-29]().

**Sources**:
- [cookbook/pocketflow-fastapi-websocket/main.py:14-36]()
- [cookbook/pocketflow-fastapi-websocket/nodes.py:16-31]()

---

## Handling User Interruption

In CLI or synchronous environments, streaming can be combined with multi-threading to allow users to interrupt the LLM generation (e.g., by pressing ENTER).

### StreamNode Interruption Pattern

This pattern uses a `threading.Event` to signal the `exec` loop to stop processing chunks.

| Component | Role | Implementation |
|-----------|------|----------------|
| **Listener Thread** | Monitor User Input | Created in `prep()` to wait for ENTER key [cookbook/pocketflow-llm-streaming/main.py:12-16](). |
| **Interrupt Event** | Signal Mechanism | A `threading.Event()` passed from `prep` to `exec` [cookbook/pocketflow-llm-streaming/main.py:9-22](). |
| **Exec Loop** | Chunk Processing | Checks `interrupt_event.is_set()` before printing each chunk [cookbook/pocketflow-llm-streaming/main.py:26-34](). |
| **Cleanup** | Thread Joining | The `post()` method sets the event (to release the listener) and joins the thread [cookbook/pocketflow-llm-streaming/main.py:37-42](). |

**Sources**:
- [cookbook/pocketflow-llm-streaming/main.py:6-42]()
- [cookbook/pocketflow-llm-streaming/README.md:19-26]()

---

## Client-Side Implementation

The frontend must be capable of parsing the streaming protocol (JSON events) and updating the DOM incrementally.

### Message Protocol

The `StreamingChatNode` sends messages in the following format:
- **Start**: `{"type": "start", "content": ""}` [cookbook/pocketflow-fastapi-websocket/nodes.py:19]()
- **Chunk**: `{"type": "chunk", "content": "..."}` [cookbook/pocketflow-fastapi-websocket/nodes.py:24-27]()
- **End**: `{"type": "end", "content": ""}` [cookbook/pocketflow-fastapi-websocket/nodes.py:29]()

### JavaScript Handler

The client uses `ws.onmessage` to handle these types:
- On `start`: Create a new message `div` and disable the send button [cookbook/pocketflow-fastapi-websocket/static/index.html:180-187]().
- On `chunk`: Append the `content` to the `textContent` of the active message `div` [cookbook/pocketflow-fastapi-websocket/static/index.html:189-194]().
- On `end`: Re-enable the UI and reset the streaming state [cookbook/pocketflow-fastapi-websocket/static/index.html:196-201]().

**Sources**:
- [cookbook/pocketflow-fastapi-websocket/static/index.html:160-202]()
- [cookbook/pocketflow-fastapi-websocket/nodes.py:16-31]()

---

# Page: Visualization and Debugging

# Visualization and Debugging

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
- [cookbook/pocketflow-tracing/tracing/core.py](cookbook/pocketflow-tracing/tracing/core.py)
- [cookbook/pocketflow-visualization/README.md](cookbook/pocketflow-visualization/README.md)
- [cookbook/pocketflow-visualization/async_flow.py](cookbook/pocketflow-visualization/async_flow.py)
- [cookbook/pocketflow-visualization/async_loop_flow.py](cookbook/pocketflow-visualization/async_loop_flow.py)
- [cookbook/pocketflow-visualization/visualize.py](cookbook/pocketflow-visualization/visualize.py)
- [cookbook/pocketflow-visualization/viz/flow_visualization.html](cookbook/pocketflow-visualization/viz/flow_visualization.html)
- [cookbook/pocketflow-visualization/viz/flow_visualization.json](cookbook/pocketflow-visualization/viz/flow_visualization.json)
- [docs/utility_function/viz.md](docs/utility_function/viz.md)

</details>



PocketFlow adheres to a minimalist philosophy and does not bundle heavy visualization or debugging suites in its 100-line core. Instead, it provides a set of utility patterns and cookbook implementations that leverage standard formats like Mermaid, D3.js, and OpenTelemetry-compatible tracing via Langfuse.

## 1. Flow Visualization

Visualizing the graph structure is essential for verifying complex routing logic and nested flows. PocketFlow supports two primary visualization strategies: Mermaid for documentation and D3.js for interactive web-based exploration.

### 1.1 Mermaid Integration
The `build_mermaid` utility recursively traverses a flow's graph, treating `Flow` instances as subgraphs and standard nodes as terminal points. It maps node transitions (actions) to labeled edges.

**Code Entity to Graph Mapping:**
The following diagram illustrates how the `build_mermaid` function maps Python class structures to Mermaid graph entities.

| Mermaid Entity | Code Mapping | Source |
| :--- | :--- | :--- |
| `graph LR` | Start of the Mermaid string | [docs/utility_function/viz.md:19-19]() |
| `subgraph` | Instances of `Flow` or `AsyncFlow` | [docs/utility_function/viz.md:30-32]() |
| `node_id['Name']` | Node class name (e.g., `type(node).__name__`) | [docs/utility_function/viz.md:38-38]() |
| `-->` | Successor links via `node.successors` | [docs/utility_function/viz.md:34-35]() |

**Example Implementation:**
```python
def build_mermaid(start):
    ids, visited, lines = {}, set(), ["graph LR"]
    # ... recursion logic ...
    # See [docs/utility_function/viz.md:18-43] for full implementation
```

**Resulting Diagram Example:**
This diagram represents the structure generated for a multi-stage pipeline where `DataScienceFlow` contains a nested `ModelFlow`.

```mermaid
graph LR
    subgraph sub_flow_N1["DataScienceFlow"]
    N2["DataPrepBatchNode"]
    N3["ValidateDataNode"]
    N2 --> N3
    N3 --> N4

    subgraph sub_flow_N5["ModelFlow"]
    N4["FeatureExtractionNode"]
    N6["TrainModelNode"]
    N4 --> N6
    N7["EvaluateModelNode"]
    N6 --> N7
    end

    end
```
Sources: [docs/utility_function/viz.md:18-90](), [cookbook/pocketflow-visualization/visualize.py:21-58]()

### 1.2 D3.js Interactive Visualization
For complex agents like the **Coding Agent** [cookbook/README.md:34-34](), a static diagram may be insufficient. The `flow_to_json` utility converts the graph into a JSON schema suitable for D3.js force-directed graphs.

*   **Nodes**: Captured with their `group` membership (Flow ID) [cookbook/pocketflow-visualization/visualize.py:108-114]().
*   **Links**: Captured with `action` labels (e.g., "success", "retry") [cookbook/pocketflow-visualization/visualize.py:117-120]().
*   **Inter-flow Links**: Specifically handles connections between different subgraphs [cookbook/pocketflow-visualization/visualize.py:183-195]().

Sources: [cookbook/pocketflow-visualization/visualize.py:61-195]()

## 2. Call Stack Debugging

In nested flows, standard Python tracebacks can be difficult to read. The `get_node_call_stack` utility uses the `inspect` module to filter the current execution frame for `BaseNode` instances.

```python
import inspect

def get_node_call_stack():
    stack = inspect.stack()
    node_names = []
    # ... filters stack for instances of BaseNode ...
    # See [docs/utility_function/viz.md:101-112]
```

When called inside a node's `prep`, `exec`, or `post` method, it returns a list of active nodes. For instance, an `EvaluateModelNode` inside a nested flow would return:
`['EvaluateModelNode', 'ModelFlow', 'DataScienceFlow']` [docs/utility_function/viz.md:142-142]().

Sources: [docs/utility_function/viz.md:96-142]()

## 3. Langfuse Tracing Integration

For production observability, PocketFlow integrates with **Langfuse** via a decorator-based approach. This allows developers to track execution time, token usage (if integrated with LLM wrappers), and data flow without modifying the internal logic of nodes.

### 3.1 The `@trace_flow` Decorator
The `trace_flow` decorator can be applied to any `Flow` or `AsyncFlow` class. It automatically initializes a `LangfuseTracer` and wraps the lifecycle of every node within the flow [cookbook/pocketflow-tracing/tracing/decorator.py:59-63]().

**Traced Lifecycle Phases:**
1.  **Flow Level**: Captures initial `shared` state and final output [cookbook/pocketflow-tracing/README.md:74-78]().
2.  **Node Level**:
    *   **prep()**: Traces input `shared` and output `prep_res` [cookbook/pocketflow-tracing/README.md:83-86]().
    *   **exec()**: Traces core logic, including retry attempts and errors [cookbook/pocketflow-tracing/README.md:88-92]().
    *   **post()**: Traces the resulting `action` string [cookbook/pocketflow-tracing/README.md:94-97]().

### 3.2 System Architecture: Tracing Data Flow
The following diagram shows how the `LangfuseTracer` intercepts `Node` execution within a `Flow`.

```mermaid
sequenceDiagram
    participant F as "Flow.run()"
    participant T as "LangfuseTracer"
    participant N as "Node (prep/exec/post)"
    participant L as "Langfuse API"

    F->>T: "start_trace(flow_name)"
    T->>L: "Create Trace"
    
    loop For Each Node
        F->>T: "start_span(node_name, phase)"
        T->>L: "Open Span"
        F->>N: "Execute Phase"
        N-->>F: "Result"
        F->>T: "end_span(result)"
        T->>L: "Close Span"
    end
    
    F->>T: "end_trace(final_shared)"
    T->>L: "Close Trace"
```
Sources: [cookbook/pocketflow-tracing/README.md:70-98](), [cookbook/pocketflow-tracing/test_tracing.py:62-76](), [cookbook/pocketflow-tracing/tracing/__init__.py:1-13]()

### 3.3 Configuration
Tracing behavior is managed via `TracingConfig`, which can be loaded from environment variables or passed directly to the decorator.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `LANGFUSE_PUBLIC_KEY` | Public API key for Langfuse | [cookbook/pocketflow-tracing/README.md:35-35]() |
| `POCKETFLOW_TRACE_INPUTS` | Boolean to toggle data logging | [cookbook/pocketflow-tracing/README.md:207-207]() |
| `POCKETFLOW_TRACING_DEBUG` | Enables verbose console logging | [cookbook/pocketflow-tracing/README.md:206-206]() |

Sources: [cookbook/pocketflow-tracing/README.md:185-217](), [cookbook/pocketflow-tracing/tracing/config.py:1-50]()

---

# Page: Agent-to-Agent (A2A) Protocol

# Agent-to-Agent (A2A) Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-a2a/README.md](cookbook/pocketflow-a2a/README.md)
- [cookbook/pocketflow-a2a/a2a_client.py](cookbook/pocketflow-a2a/a2a_client.py)
- [cookbook/pocketflow-a2a/a2a_server.py](cookbook/pocketflow-a2a/a2a_server.py)
- [cookbook/pocketflow-a2a/common/__init__.py](cookbook/pocketflow-a2a/common/__init__.py)
- [cookbook/pocketflow-a2a/common/client/__init__.py](cookbook/pocketflow-a2a/common/client/__init__.py)
- [cookbook/pocketflow-a2a/common/client/card_resolver.py](cookbook/pocketflow-a2a/common/client/card_resolver.py)
- [cookbook/pocketflow-a2a/common/client/client.py](cookbook/pocketflow-a2a/common/client/client.py)
- [cookbook/pocketflow-a2a/common/server/__init__.py](cookbook/pocketflow-a2a/common/server/__init__.py)
- [cookbook/pocketflow-a2a/common/server/server.py](cookbook/pocketflow-a2a/common/server/server.py)
- [cookbook/pocketflow-a2a/common/server/task_manager.py](cookbook/pocketflow-a2a/common/server/task_manager.py)
- [cookbook/pocketflow-a2a/common/server/utils.py](cookbook/pocketflow-a2a/common/server/utils.py)

</details>



The Agent-to-Agent (A2A) Protocol implementation in PocketFlow allows agents to be exposed as compliant servers that can communicate with other agents using a standardized JSON-RPC interface. This enables cross-framework interoperability, where a PocketFlow agent can serve requests from any A2A-compliant client, regardless of the client's underlying architecture.

## Overview of A2A Integration

PocketFlow implements the A2A protocol by wrapping standard `Flow` logic within a specialized server infrastructure. The integration consists of three primary layers:
1.  **PocketFlow Agent Logic**: The internal workflow defined using `Node` and `Flow` objects [cookbook/pocketflow-a2a/README.md:11-11]().
2.  **A2A Server Wrapper**: A Starlette-based server that handles JSON-RPC 2.0 requests over HTTP [cookbook/pocketflow-a2a/common/server/server.py:1-47]().
3.  **The Bridge (`PocketFlowTaskManager`)**: A custom manager that translates A2A `tasks/send` requests into PocketFlow execution and packages the results back into A2A `Artifact` objects [cookbook/pocketflow-a2a/README.md:13-13]().

### Data Flow Architecture

The following diagram illustrates how an external JSON-RPC request is routed through the A2A server into the PocketFlow graph execution.

**A2A Request to PocketFlow Execution Flow**
```mermaid
graph TD
    subgraph "A2A Client Space"
        A2AC["A2AClient"] -- "POST (JSON-RPC)" --> S_Route["A2AServer._process_request"]
    end

    subgraph "A2A Server Entity Space"
        S_Route -- "Method: tasks/send" --> TM_Send["PocketFlowTaskManager.on_send_task"]
        TM_Send -- "Extract Message" --> PF_Bridge["PocketFlow Bridge Logic"]
    end

    subgraph "PocketFlow Code Entity Space"
        PF_Bridge -- "Init Store" --> AG_Flow["agent_flow.run()"]
        AG_Flow -- "State Update" --> Final_Node["AnswerNode"]
    end

    Final_Node -- "Final Answer" --> PF_Bridge
    PF_Bridge -- "Wrap as Artifact" --> TM_Send
    TM_Send -- "JSONRPCResponse" --> A2AC
```
Sources: [cookbook/pocketflow-a2a/common/server/server.py:68-103](), [cookbook/pocketflow-a2a/README.md:19-29](), [cookbook/pocketflow-a2a/a2a_server.py:71-77]()

## The TaskManager Bridge Pattern

The `TaskManager` is the core abstraction for handling agent state and task lifecycles. In the PocketFlow implementation, `PocketFlowTaskManager` (inheriting from `InMemoryTaskManager`) serves as the bridge between the asynchronous A2A protocol and the synchronous or asynchronous PocketFlow graph execution [cookbook/pocketflow-a2a/common/server/task_manager.py:40-78]().

### Key Responsibilities
*   **Request Validation**: Ensuring incoming `SendTaskRequest` parameters match supported content types [cookbook/pocketflow-a2a/a2a_server.py:53-54]().
*   **State Mapping**: Converting the A2A `message` (role/parts) into the PocketFlow `SharedStore` [cookbook/pocketflow-a2a/README.md:13-13]().
*   **Execution**: Invoking the `agent_flow` and waiting for completion [cookbook/pocketflow-a2a/README.md:109-122]().
*   **Artifact Generation**: Extracting the final result from the `SharedStore` and creating A2A `Artifact` objects containing `TextPart` data [cookbook/pocketflow-a2a/a2a_client.py:117-147]().

## Server Implementation

The `A2AServer` class provides the network interface, exposing two primary endpoints:
1.  **JSON-RPC Endpoint (`/`)**: Handles all task-related operations (`tasks/send`, `tasks/get`, etc.) via `POST` [cookbook/pocketflow-a2a/common/server/server.py:47-47]().
2.  **Agent Card Endpoint (`/.well-known/agent.json`)**: Provides metadata about the agent's skills and capabilities via `GET` [cookbook/pocketflow-a2a/common/server/server.py:48-50]().

### Agent Metadata (AgentCard)
The `AgentCard` defines the agent's identity in the A2A ecosystem. It includes:
*   **Capabilities**: Defines if the agent supports streaming, push notifications, or state history [cookbook/pocketflow-a2a/a2a_server.py:37-41]().
*   **Skills**: A list of `AgentSkill` objects describing specific tasks the agent can perform, including example queries and supported I/O modes [cookbook/pocketflow-a2a/a2a_server.py:42-55]().

**Server-Client Interaction Components**
```mermaid
classDiagram
    class A2AServer {
        +app: Starlette
        +task_manager: TaskManager
        +agent_card: AgentCard
        +_process_request(request)
        +start()
    }
    class TaskManager {
        <<abstract>>
        +on_send_task(request)
        +on_get_task(request)
    }
    class PocketFlowTaskManager {
        +on_send_task(request)
    }
    class A2AClient {
        +url: str
        +send_task(payload)
        +get_task(payload)
    }
    A2AServer *-- TaskManager : uses
    PocketFlowTaskManager --|> TaskManager : implements
    A2AClient ..> A2AServer : communicates via HTTP
```
Sources: [cookbook/pocketflow-a2a/common/server/server.py:32-50](), [cookbook/pocketflow-a2a/common/server/task_manager.py:40-78](), [cookbook/pocketflow-a2a/common/client/client.py:48-56]()

## Communication Protocol Details

### JSON-RPC Interface
Inter-agent communication follows the JSON-RPC 2.0 specification. A typical `tasks/send` request includes a unique `id`, a `sessionId` for context tracking, and a `message` containing the prompt [cookbook/pocketflow-a2a/README.md:84-106]().

| Method | Purpose | PocketFlow Implementation |
| :--- | :--- | :--- |
| `tasks/send` | Submit a new task | Triggers `agent_flow.run()` |
| `tasks/get` | Retrieve task status/result | Queries `InMemoryTaskManager.tasks` |
| `tasks/cancel` | Stop task execution | Returns `TaskNotCancelableError` (default) |

Sources: [cookbook/pocketflow-a2a/common/server/server.py:81-98](), [cookbook/pocketflow-a2a/common/server/task_manager.py:86-110]()

### Error Handling
The protocol uses standard JSON-RPC error codes. If the PocketFlow execution fails or an API key is missing, the server returns a `JSONRPCResponse` with an `error` object instead of a `result` [cookbook/pocketflow-a2a/common/server/server.py:115-129]().

Common error types include:
*   `InvalidRequestError`: Malformed JSON or missing required fields [cookbook/pocketflow-a2a/common/server/server.py:119-119]().
*   `InternalError`: Unhandled exceptions during node execution [cookbook/pocketflow-a2a/common/server/server.py:123-123]().
*   `TaskNotFoundError`: Requesting a task ID that does not exist in the manager [cookbook/pocketflow-a2a/common/server/task_manager.py:93-93]().

## Client Usage

The `A2AClient` provides a high-level interface for interacting with A2A-compliant agents. It handles request ID generation, serialization, and HTTP communication [cookbook/pocketflow-a2a/common/client/client.py:48-62]().

To interact with a PocketFlow A2A agent:
1.  Initialize the `A2AClient` with the agent's base URL [cookbook/pocketflow-a2a/a2a_client.py:59-59]().
2.  Construct a payload with `sessionId`, `taskId`, and the user `message` [cookbook/pocketflow-a2a/a2a_client.py:86-100]().
3.  Call `send_task(payload)` and await the `SendTaskResponse` [cookbook/pocketflow-a2a/a2a_client.py:106-106]().
4.  Extract results from the `artifacts` field in the response [cookbook/pocketflow-a2a/a2a_client.py:119-128]().

Sources: [cookbook/pocketflow-a2a/common/client/client.py:106-109](), [cookbook/pocketflow-a2a/a2a_client.py:85-147]()

---

# Page: Cookbook Examples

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

# Page: Learning Path Overview

# Learning Path Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/README.md](cookbook/README.md)
- [cookbook/pocketflow-flow/README.md](cookbook/pocketflow-flow/README.md)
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



This document provides a structured guide to PocketFlow's cookbook examples, organized by progressive difficulty levels. The learning path is designed to build proficiency from basic patterns to complex multi-pattern integrations, enabling developers to incrementally master LLM application development.

For information about specific design patterns, see [3. Design Patterns](). For the Agentic Coding development methodology, see [4. Agentic Coding Methodology](). For detailed implementation walkthroughs, see [6.2 Research Agent with Tools]() through [6.8 Advanced Applications]().

---

## Difficulty Level Structure

PocketFlow organizes examples into four difficulty tiers, each targeting specific learning objectives and requiring different levels of prerequisite knowledge.

### Difficulty Level Definitions

| Level | Symbol | Prerequisites | Learning Focus | Example Count |
|-------|--------|---------------|----------------|---------------|
| **Dummy** | ☆☆☆ | None | Single pattern implementation | 8 |
| **Beginner** | ★☆☆ | Dummy level complete | Pattern integration, async execution, observability | 13 |
| **Intermediate** | ★★☆ | Beginner level complete | Multi-pattern systems, real-world apps | 5 |
| **Advanced** | ★★★ | Intermediate level complete | Complex orchestration, production systems | 1 |

**Sources:** [cookbook/README.md:6-36]()

---

## Complete Example Catalog

### Dummy Level Examples (☆☆☆)

These examples introduce fundamental PocketFlow patterns in isolation. Each demonstrates a single core concept with minimal complexity.

```mermaid
graph TB
    subgraph "Basic Patterns"
        Chat["pocketflow-chat<br/>Chat<br/>Conversation history"]
        Structured["pocketflow-structured-output<br/>Structured Output<br/>YAML extraction"]
        Workflow["pocketflow-workflow<br/>Workflow<br/>Sequential pipeline"]
    end
    
    subgraph "Core Patterns"
        Agent["pocketflow-agent<br/>Agent<br/>Tool calling + decisions"]
        RAG["pocketflow-rag<br/>RAG<br/>Retrieve + generate"]
        MapReduce["pocketflow-map-reduce<br/>Map-Reduce<br/>Batch processing"]
    end
    
    subgraph "Execution Models"
        Streaming["pocketflow-llm-streaming<br/>Streaming<br/>Real-time output"]
        Guardrail["pocketflow-chat-guardrail<br/>Guardrail<br/>Topic constraints"]
    end
    
    Chat -.Foundation.-> Agent
    Workflow -.Foundation.-> Agent
    Structured -.Required by.-> Agent
```

**Dummy Level Example Descriptions**

| Example | Primary Class | Key Concept |
|---------|--------------|-------------|
| `pocketflow-chat` | `Node` | Basic `prep`/`exec`/`post` lifecycle with shared state |
| `pocketflow-structured-output` | `Node` | YAML parsing and schema validation |
| `pocketflow-workflow` | `Flow` | Sequential node chaining with `>>` operator |
| `pocketflow-agent` | `Node` | Dynamic action selection based on LLM decisions |
| `pocketflow-rag` | `Flow` | Two-stage pipeline: retrieval → generation |
| `pocketflow-map-reduce` | `BatchNode` + `Node` | Parallel processing with aggregation |
| `pocketflow-llm-streaming` | `Node` | Generator-based streaming from LLM APIs with user interrupt |
| `pocketflow-chat-guardrail` | `Node` | Conditional routing based on topic classification |

**Sources:** [cookbook/README.md:8-15]()

---

### Beginner Level Examples (★☆☆)

These examples introduce advanced execution models, external integrations, and pattern composition. They assume familiarity with Dummy level concepts.

```mermaid
graph TB
    subgraph "Multi-Agent & Supervision"
        MultiAgent["pocketflow-multi-agent<br/>Multi-Agent<br/>asyncio.Queue messaging"]
        Supervisor["pocketflow-supervisor<br/>Supervisor<br/>Agent monitoring"]
        Debate["pocketflow-debate<br/>Debate<br/>Adversarial reasoning"]
        Judge["pocketflow-judge<br/>Judge<br/>Evaluator-optimizer loop"]
    end
    
    subgraph "Performance & Scale"
        Parallel["pocketflow-parallel-batch<br/>Parallel<br/>AsyncParallelBatchNode"]
        ParallelFlow["pocketflow-parallel-batch-flow<br/>Parallel Flow<br/>AsyncParallelBatchFlow"]
    end
    
    subgraph "Reasoning & Memory"
        Thinking["pocketflow-thinking<br/>Thinking<br/>Chain-of-Thought loops"]
        Memory["pocketflow-chat-memory<br/>Memory<br/>Short/Long-term context"]
        AgenticRAG["pocketflow-agentic-rag<br/>Agentic RAG<br/>LLM-driven retrieval"]
    end
    
    subgraph "Observability & Protocols"
        Tracing["pocketflow-tracing<br/>Tracing<br/>Langfuse integration"]
        MCP["pocketflow-mcp<br/>MCP<br/>Model Context Protocol"]
        Heartbeat["pocketflow-heartbeat<br/>Heartbeat<br/>Periodic monitoring"]
        Mermaid["pocketflow-self-healing-mermaid<br/>Self-Healing<br/>Error recovery loop"]
    end
```

**Beginner Level Example Descriptions**

| Example | Primary Classes | Key Concept |
|---------|----------------|-------------|
| `pocketflow-multi-agent` | `AsyncNode` + `asyncio.Queue` | Message passing between concurrent agents |
| `pocketflow-supervisor` | `Node` + retry logic | Monitoring agent behavior with fallback handling |
| `pocketflow-parallel-batch` | `AsyncParallelBatchNode` | Concurrent execution with 3x speedup demonstration |
| `pocketflow-parallel-batch-flow` | `AsyncParallelBatchFlow` | Parallel flow orchestration with 8x speedup |
| `pocketflow-thinking` | `Node` with self-loops | External orchestration of reasoning steps |
| `pocketflow-chat-memory` | `Node` + persistent storage | Short-term history + long-term retrieval |
| `pocketflow-tracing` | `@trace_flow` decorator | Observability via Langfuse tracing backend |
| `pocketflow-mcp` | `Node` + MCP client | Using Model Context Protocol for tool access |
| `pocketflow-judge` | `Flow` + optimization loop | LLM-as-Judge for iterative content refinement |
| `pocketflow-debate` | `AsyncFlow` | Adversarial reasoning with advocates and a judge |
| `pocketflow-agentic-rag` | `Agent` + `RAG` | Agent decides which documents to read/retrieve |
| `pocketflow-self-healing-mermaid` | `Node` + retry loop | Automatic error recovery for code/diagram generation |
| `pocketflow-heartbeat` | `Nested Flows` | Always-on periodic monitoring patterns |

**Sources:** [cookbook/README.md:16-28](), [cookbook/pocketflow-tracing/tracing/decorator.py:1-20]()

---

## Tracing and Observability

A key addition to the Beginner path is `pocketflow-tracing`, which demonstrates how to monitor complex flows using Langfuse.

### Tracing Implementation Bridge

This diagram shows how the `pocketflow-tracing` module wraps standard PocketFlow entities to provide observability.

```mermaid
graph TD
    subgraph "Code Entity Space"
        FlowClass["TestSyncFlow (Flow)"]
        NodeClass["TestNode (Node)"]
        Decorator["@trace_flow()"]
        Config["TracingConfig"]
    end

    subgraph "Observability Space (Langfuse)"
        Trace["Trace (Flow Execution)"]
        PrepSpan["Span: prep()"]
        ExecSpan["Span: exec()"]
        PostSpan["Span: post()"]
    end

    Decorator -->|"wraps"| FlowClass
    FlowClass -->|"contains"| NodeClass
    Decorator -->|"initializes"| Config
    
    FlowClass -->|"generates"| Trace
    NodeClass -->|"generates"| PrepSpan
    NodeClass -->|"generates"| ExecSpan
    NodeClass -->|"generates"| PostSpan
```

**Sources:** [cookbook/pocketflow-tracing/tracing/decorator.py:59-68](), [cookbook/pocketflow-tracing/README.md:72-98]()

---

## Intermediate and Advanced Applications

These examples demonstrate production-ready systems combining multiple patterns. They follow the Agentic Coding methodology with formal design documents.

### Intermediate Level Examples (★★☆)

| Example | Patterns | Code Structure |
|---------|----------|----------------|
| **Lead Generation** | Scrape + Score + Personalize | `main.py`, `flow.py`, `nodes.py`, `utils/` |
| **Newsletter** | Curate + Filter + Summarize | `main.py`, `flow.py`, `nodes.py`, `utils/` |
| **Invoice Processing** | Vision + Extract + Validate | `main.py`, `flow.py`, `nodes.py`, `utils/` |
| **NotebookLM** | Document-to-Podcast | `main.py`, `flow.py`, `nodes.py`, `utils/` |
| **Deep Research** | Recursive Map-Reduce | `main.py`, `flow.py`, `nodes.py`, `utils/` |

### Advanced Level Examples (★★★)

| Example | Patterns | Code Structure |
|---------|----------|----------------|
| **Coding Agent** | 6 Tools + Memory + Subflows | `main.py`, `flow.py`, `nodes.py`, `utils/` |

**Sources:** [cookbook/README.md:29-34]()

---

## Recommended Learning Paths

### Path 1: Agent Developer (Reasoning & Tools)

1. `pocketflow-chat` (☆☆☆): Basic state management.
2. `pocketflow-agent` (☆☆☆): Dynamic tool calling.
3. `pocketflow-mcp` (★☆☆): Standardized tool protocols.
4. `pocketflow-thinking` (★☆☆): Chain-of-Thought loops.
5. `pocketflow-coding-agent` (★★★): Complex tool use and subflows.

### Path 2: Performance & Data (Batch & RAG)

1. `pocketflow-map-reduce` (☆☆☆): Parallel concepts.
2. `pocketflow-rag` (☆☆☆): Retrieval basics.
3. `pocketflow-parallel-batch` (★☆☆): Async optimization.
4. `pocketflow-agentic-rag` (★☆☆): Smart retrieval.
5. `pocketflow-deep-research` (★★☆): High-scale recursive research.

### Path 3: Production & Reliability (Full Stack)

1. `pocketflow-workflow` (☆☆☆): Sequential logic.
2. `pocketflow-tracing` (★☆☆): Observability.
3. `pocketflow-judge` (★☆☆): Quality control loops.
4. `pocketflow-lead-generation` (★★☆): Real-world data pipeline.
5. `pocketflow-invoice` (★★☆): Vision and validation.

**Sources:** [cookbook/README.md:6-36]()

---

## Example Complexity Metrics

| Metric | Dummy | Beginner | Intermediate | Advanced |
|--------|-------|----------|--------------|----------|
| **Primary Patterns** | 1 | 1-2 | 2-3 | 3+ |
| **Concurrency** | Synchronous | Async/Parallel | Mixed | High-Concurrency |
| **External Integrations**| Minimal | 1-2 APIs | 3+ APIs | Full Toolset |
| **Observability** | Console | Basic Tracing | Advanced Tracing | Production Monitoring |

---

## Next Steps

1. **Start Small**: Clone a Dummy example like `pocketflow-chat`.
2. **Add Tracing**: Use the `@trace_flow` decorator from `pocketflow-tracing` to see what's happening under the hood.
3. **Follow the Pattern**: Use the `main.py`, `flow.py`, `nodes.py` structure as seen in the `pocketflow-flow` example [cookbook/pocketflow-flow/README.md:68-73]().

**Sources:** [cookbook/pocketflow-tracing/README.md:42-68](), [cookbook/pocketflow-flow/README.md:32-38]()

---

# Page: Research Agent with Tools

# Research Agent with Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-agent-skills/README.md](cookbook/pocketflow-agent-skills/README.md)
- [cookbook/pocketflow-agent-skills/flow.py](cookbook/pocketflow-agent-skills/flow.py)
- [cookbook/pocketflow-agent-skills/main.py](cookbook/pocketflow-agent-skills/main.py)
- [cookbook/pocketflow-agent-skills/nodes.py](cookbook/pocketflow-agent-skills/nodes.py)
- [cookbook/pocketflow-agent-skills/requirements.txt](cookbook/pocketflow-agent-skills/requirements.txt)
- [cookbook/pocketflow-agent-skills/skills/checklist_writer.md](cookbook/pocketflow-agent-skills/skills/checklist_writer.md)
- [cookbook/pocketflow-agent-skills/skills/executive_brief.md](cookbook/pocketflow-agent-skills/skills/executive_brief.md)
- [cookbook/pocketflow-agent-skills/utils.py](cookbook/pocketflow-agent-skills/utils.py)
- [cookbook/pocketflow-agent/README.md](cookbook/pocketflow-agent/README.md)
- [cookbook/pocketflow-agent/demo.ipynb](cookbook/pocketflow-agent/demo.ipynb)
- [cookbook/pocketflow-agent/flow.py](cookbook/pocketflow-agent/flow.py)
- [cookbook/pocketflow-agent/main.py](cookbook/pocketflow-agent/main.py)
- [cookbook/pocketflow-agent/nodes.py](cookbook/pocketflow-agent/nodes.py)
- [cookbook/pocketflow-agent/requirements.txt](cookbook/pocketflow-agent/requirements.txt)
- [cookbook/pocketflow-agent/utils.py](cookbook/pocketflow-agent/utils.py)

</details>



## Purpose and Scope

This document provides a detailed technical walkthrough of the Research Agent example, demonstrating how to implement a tool-using LLM agent in PocketFlow. The example shows a complete implementation of the Agent Pattern where an LLM decides between web search and answer generation based on accumulated research context.

For general agent architecture principles, see [3.1](). For multi-agent coordination, see [3.5](). For LLM integration patterns, see [5.1](). For external tool integration philosophy, see [5.2]().

## System Architecture

The research agent implements a three-node graph with a decision loop. The agent autonomously determines when to search for information versus when to provide an answer based on gathered context.

### Component Graph

```mermaid
graph TD
    DecideAction["DecideAction<br/>(nodes.py:6-108)"]
    SearchWeb["SearchWeb<br/>(nodes.py:110-131)"]
    AnswerQuestion["AnswerQuestion<br/>(nodes.py:133-166)"]
    
    DecideAction -- "action: search" --> SearchWeb
    DecideAction -- "action: answer" --> AnswerQuestion
    SearchWeb -- "action: decide" --> DecideAction
    
    SharedStore[("Shared Store<br/>question<br/>context<br/>search_query<br/>answer")]
    
    DecideAction -. "reads/writes" .-> SharedStore
    SearchWeb -. "reads/writes" .-> SharedStore
    AnswerQuestion -. "reads/writes" .-> SharedStore
```

**Sources:** [cookbook/pocketflow-agent/flow.py:1-33](), [cookbook/pocketflow-agent/nodes.py:1-167]()

## Node Implementations

### DecideAction Node

The `DecideAction` class implements the agent's decision-making logic using LLM reasoning. It evaluates the current research context and decides whether more information is needed.

**Key Implementation Details:**

| Method | Responsibility | Input/Output |
|--------|---------------|--------------|
| `prep(shared)` | Extract question and context from shared store [cookbook/pocketflow-agent/nodes.py:7-14]() | Returns `(question, context)` tuple |
| `exec(inputs)` | Call LLM to decide action, parse YAML response [cookbook/pocketflow-agent/nodes.py:16-95]() | Returns parsed decision dict |
| `post(shared, prep_res, exec_res)` | Update shared store, return routing action [cookbook/pocketflow-agent/nodes.py:97-108]() | Returns `"search"` or `"answer"` |

The `exec()` method constructs a structured prompt defining an action space with two options:
1. **search** - Look up more information with a query parameter [cookbook/pocketflow-agent/nodes.py:30-33]()
2. **answer** - Provide final answer with current knowledge [cookbook/pocketflow-agent/nodes.py:35-38]()

The LLM response is expected in YAML format with fields: `thinking`, `action`, `reason`, `answer`, and `search_query`. The implementation includes robust YAML parsing with fallback error handling to fix common LLM formatting issues [cookbook/pocketflow-agent/nodes.py:64-93]().

**Sources:** [cookbook/pocketflow-agent/nodes.py:6-108]()

### SearchWeb Node

The `SearchWeb` class executes web searches using DuckDuckGo and accumulates results in the shared store context.

```mermaid
sequenceDiagram
    participant prep as "SearchWeb.prep(shared)"
    participant ss as "Shared Store"
    participant exec as "SearchWeb.exec(search_query)"
    participant ddgs as "search_web_duckduckgo()"
    participant post as "SearchWeb.post(shared, prep_res, exec_res)"
    
    prep->>ss: Read "search_query" [nodes.py:113]
    prep-->>exec: Return query string
    exec->>ddgs: search_web_duckduckgo(search_query) [nodes.py:119]
    ddgs-->>exec: Return search results
    exec-->>post: Return formatted results
    post->>ss: Append to "context" [nodes.py:126]
    post->>ss: Format: "SEARCH: {query}\nRESULTS: {results}"
    post-->>Flow: Return "decide" action [nodes.py:131]
```

The node formats search results as a structured string containing title, URL, and snippet for each result [cookbook/pocketflow-agent/utils.py:14-18](). Results are appended to the existing context to maintain search history across multiple iterations [cookbook/pocketflow-agent/nodes.py:125-126]().

**Sources:** [cookbook/pocketflow-agent/nodes.py:110-131](), [cookbook/pocketflow-agent/utils.py:14-18]()

### AnswerQuestion Node

The `AnswerQuestion` class generates the final answer by synthesizing all accumulated research context.

**Implementation Pattern:**
1. **prep()**: Extract question and accumulated context [cookbook/pocketflow-agent/nodes.py:134-136]()
2. **exec()**: Call LLM with a comprehensive synthesis prompt [cookbook/pocketflow-agent/nodes.py:138-156]()
3. **post()**: Save the final answer and return `"done"` to terminate the flow [cookbook/pocketflow-agent/nodes.py:158-166]()

The prompt explicitly instructs the LLM to use the research results to answer the question [cookbook/pocketflow-agent/nodes.py:145-153]().

**Sources:** [cookbook/pocketflow-agent/nodes.py:133-166]()

## Flow Construction

The flow is constructed in the agent example using PocketFlow's action-based routing syntax. This creates a graph where `DecideAction` acts as the central router.

```python
# Conceptual wiring in flow.py
decide = DecideAction()
search = SearchWeb()
answer = AnswerQuestion()

decide - "search" >> search
decide - "answer" >> answer
search - "decide" >> decide
```

This configuration ensures that after every search, the agent re-evaluates its knowledge state to decide if it has enough information to stop [cookbook/pocketflow-agent/nodes.py:131]().

**Sources:** [cookbook/pocketflow-agent/README.md:51-56](), [cookbook/pocketflow-agent/nodes.py:108]()

## Tool Integration

### Web Search Utilities

The example provides multiple web search implementations in `utils.py`:

| Function | Provider | Implementation |
|----------|----------|----------------|
| `search_web_duckduckgo()` | DuckDuckGo | Uses `DDGS().text()` [cookbook/pocketflow-agent/utils.py:14-18]() |
| `search_web_brave()` | Brave Search | REST API call via `requests` [cookbook/pocketflow-agent/utils.py:20-39]() |

The DuckDuckGo implementation is the default, providing title, URL, and snippet for up to 5 results [cookbook/pocketflow-agent/utils.py:15-17]().

**Sources:** [cookbook/pocketflow-agent/utils.py:14-39]()

### LLM Integration

The `call_llm()` utility provides a thin wrapper around OpenAI's chat completion API [cookbook/pocketflow-agent/utils.py:6-12]():

```python
def call_llm(prompt):    
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key"))
    r = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return r.choices[0].message.content
```

This implementation uses `gpt-4o` as the default reasoning model [cookbook/pocketflow-agent/utils.py:9]().

**Sources:** [cookbook/pocketflow-agent/utils.py:6-12]()

## Execution Flow

### Complete Agent Loop

```mermaid
sequenceDiagram
    participant User
    participant Flow as "Flow.run()"
    participant Decide as "DecideAction"
    participant Search as "SearchWeb"
    participant Answer as "AnswerQuestion"
    participant LLM as "GPT-4o API"
    participant DDGS as "DuckDuckGo"
    
    User->>Flow: run({"question": "Who won Nobel 2024?"})
    Flow->>Decide: Execute node
    Decide->>LLM: Prompt with action space [nodes.py:61]
    LLM-->>Decide: YAML response {"action": "search", ...}
    Decide-->>Flow: Return "search" [nodes.py:108]
    
    Flow->>Search: Execute node
    Search->>DDGS: search_web_duckduckgo() [nodes.py:119]
    DDGS-->>Search: Results string
    Search-->>Flow: Return "decide" [nodes.py:131]
    
    Flow->>Decide: Execute node (iteration 2)
    Decide->>LLM: Prompt with accumulated context [nodes.py:61]
    LLM-->>Decide: YAML response {"action": "answer", ...}
    Decide-->>Flow: Return "answer" [nodes.py:108]
    
    Flow->>Answer: Execute node
    Answer->>LLM: Generate final answer [nodes.py:155]
    LLM-->>Answer: Answer text
    Answer-->>Flow: Return "done" [nodes.py:166]
    Flow-->>User: Final result in shared["answer"]
```

**Sources:** [cookbook/pocketflow-agent/nodes.py:6-166](), [cookbook/pocketflow-agent/README.md:51-62]()

## YAML Response Parsing

The `DecideAction` node includes a robust parsing mechanism to handle LLM output variability [cookbook/pocketflow-agent/nodes.py:64-93]().

### Parsing Strategy

1. **Extraction**: `extract_yaml_block()` uses regex to find ` ```yaml ` fences [cookbook/pocketflow-agent/nodes.py:64-69]().
2. **Safe Loading**: `yaml.safe_load()` is attempted first [cookbook/pocketflow-agent/nodes.py:74]().
3. **Auto-Fixing**: If parsing fails, `parse_yaml_safely()` attempts to inject YAML block scalars (`|`) for multi-line fields like `thinking`, `reason`, and `answer` to prevent syntax errors from special characters [cookbook/pocketflow-agent/nodes.py:76-86]().

**Sources:** [cookbook/pocketflow-agent/nodes.py:64-93]()

## Shared Store Schema

The agent uses the shared store to maintain state across the decision loop.

| Key | Type | Purpose | Written By | Read By |
|-----|------|---------|------------|---------|
| `question` | str | User's initial query | Initial State | `DecideAction`, `AnswerQuestion` |
| `context` | str | Accumulated search results | `SearchWeb`, `DecideAction` | `DecideAction`, `AnswerQuestion` |
| `search_query`| str | Query for the search engine | `DecideAction` | `SearchWeb` |
| `answer` | str | Final synthesized response | `AnswerQuestion` | User |

**Sources:** [cookbook/pocketflow-agent/nodes.py:10-12](), [cookbook/pocketflow-agent/nodes.py:101-104](), [cookbook/pocketflow-agent/nodes.py:113](), [cookbook/pocketflow-agent/nodes.py:126](), [cookbook/pocketflow-agent/nodes.py:161]()

---

# Page: RAG System Implementation

# RAG System Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-agentic-rag/README.md](cookbook/pocketflow-agentic-rag/README.md)
- [cookbook/pocketflow-agentic-rag/flow.py](cookbook/pocketflow-agentic-rag/flow.py)
- [cookbook/pocketflow-agentic-rag/main.py](cookbook/pocketflow-agentic-rag/main.py)
- [cookbook/pocketflow-agentic-rag/nodes.py](cookbook/pocketflow-agentic-rag/nodes.py)
- [cookbook/pocketflow-agentic-rag/requirements.txt](cookbook/pocketflow-agentic-rag/requirements.txt)
- [cookbook/pocketflow-agentic-rag/utils.py](cookbook/pocketflow-agentic-rag/utils.py)
- [cookbook/pocketflow-coding-agent/README.md](cookbook/pocketflow-coding-agent/README.md)
- [cookbook/pocketflow-coding-agent/flow.py](cookbook/pocketflow-coding-agent/flow.py)
- [cookbook/pocketflow-coding-agent/main.py](cookbook/pocketflow-coding-agent/main.py)
- [cookbook/pocketflow-rag/README.md](cookbook/pocketflow-rag/README.md)
- [cookbook/pocketflow-rag/flow.py](cookbook/pocketflow-rag/flow.py)
- [cookbook/pocketflow-rag/main.py](cookbook/pocketflow-rag/main.py)
- [cookbook/pocketflow-rag/nodes.py](cookbook/pocketflow-rag/nodes.py)
- [cookbook/pocketflow-rag/utils.py](cookbook/pocketflow-rag/utils.py)

</details>



## Purpose and Scope

This document provides a step-by-step walkthrough of the RAG (Retrieval Augmented Generation) implementation located in `cookbook/pocketflow-rag/`. The example demonstrates how to build a complete RAG system using PocketFlow's core abstractions: document chunking, vector embeddings, FAISS indexing, similarity search, and LLM-based answer generation.

For conceptual understanding of the RAG pattern, see [RAG Pattern](#3.3). For detailed technical information about vector operations and embedding strategies, see [Vector Operations and Embeddings](#5.4). For LLM integration patterns, see [LLM Integration](#5.1).

**Sources:** [cookbook/pocketflow-rag/README.md:1-80]()

---

## System Architecture

The RAG system implements a two-phase pipeline architecture: **offline document indexing** and **online query processing**. Both phases share a single dictionary-based state store that persists embeddings, the FAISS index, and intermediate results.

### Two-Phase Pipeline Architecture

```mermaid
graph TB
    subgraph OfflinePhase["Offline Indexing Phase"]
        ChunkDocumentsNode["ChunkDocumentsNode<br/>(BatchNode)"]
        EmbedDocumentsNode["EmbedDocumentsNode<br/>(BatchNode)"]
        CreateIndexNode["CreateIndexNode<br/>(Node)"]
        
        ChunkDocumentsNode --> EmbedDocumentsNode
        EmbedDocumentsNode --> CreateIndexNode
    end
    
    subgraph OnlinePhase["Online Query Phase"]
        EmbedQueryNode["EmbedQueryNode<br/>(Node)"]
        RetrieveDocumentNode["RetrieveDocumentNode<br/>(Node)"]
        GenerateAnswerNode["GenerateAnswerNode<br/>(Node)"]
        
        EmbedQueryNode --> RetrieveDocumentNode
        RetrieveDocumentNode --> GenerateAnswerNode
    end
    
    subgraph SharedStore["Shared State Dictionary"]
        TextsKey["'texts': List[str]"]
        EmbeddingsKey["'embeddings': np.ndarray"]
        IndexKey["'index': faiss.Index"]
        QueryKey["'query': str"]
        QueryEmbKey["'query_embedding': np.ndarray"]
        RetrievedKey["'retrieved_document': dict"]
        AnswerKey["'generated_answer': str"]
    end
    
    ChunkDocumentsNode -.reads/writes.-> TextsKey
    EmbedDocumentsNode -.reads.-> TextsKey
    EmbedDocumentsNode -.writes.-> EmbeddingsKey
    CreateIndexNode -.reads.-> EmbeddingsKey
    CreateIndexNode -.writes.-> IndexKey
    
    EmbedQueryNode -.reads.-> QueryKey
    EmbedQueryNode -.writes.-> QueryEmbKey
    RetrieveDocumentNode -.reads.-> QueryEmbKey
    RetrieveDocumentNode -.reads.-> IndexKey
    RetrieveDocumentNode -.reads.-> TextsKey
    RetrieveDocumentNode -.writes.-> RetrievedKey
    GenerateAnswerNode -.reads.-> QueryKey
    GenerateAnswerNode -.reads.-> RetrievedKey
    GenerateAnswerNode -.writes.-> AnswerKey
    
    OfflineFlow["offline_flow = Flow(start=chunk_docs_node)"]
    OnlineFlow["online_flow = Flow(start=embed_query_node)"]
    
    OfflineFlow -.orchestrates.-> OfflinePhase
    OnlineFlow -.orchestrates.-> OnlinePhase
```

**Sources:** [cookbook/pocketflow-rag/README.md:42-60](), [cookbook/pocketflow-rag/nodes.py:1-144](), [cookbook/pocketflow-rag/flow.py:1-30]()

---

## Shared Store Schema

The shared store is a single dictionary passed through both flows. All nodes read from and write to this shared state, enabling communication without direct coupling.

| Key | Type | Phase | Description |
|-----|------|-------|-------------|
| `texts` | `List[str]` | Both | Initial documents, then flattened chunks after `ChunkDocumentsNode` |
| `embeddings` | `np.ndarray` | Offline | Document embeddings (shape: `[n_chunks, embedding_dim]`) |
| `index` | `faiss.Index` | Both | FAISS index for similarity search |
| `query` | `str` | Online | User's question |
| `query_embedding` | `np.ndarray` | Online | Query vector (shape: `[1, embedding_dim]`) |
| `retrieved_document` | `dict` | Online | Contains `text`, `index`, and `distance` keys |
| `generated_answer` | `str` | Online | Final LLM-generated response |

**Sources:** [cookbook/pocketflow-rag/main.py:68-76]()

---

## Offline Flow: Document Indexing

The offline flow processes documents once during initialization to create a searchable index. It uses `BatchNode` for parallel-friendly operations on collections.

### ChunkDocumentsNode

Breaks documents into fixed-size chunks to improve retrieval granularity.

**Class:** `ChunkDocumentsNode(BatchNode)` in [cookbook/pocketflow-rag/nodes.py:7-27]()

**Node Lifecycle:**
- **prep:** Reads `shared["texts"]` (list of documents) [cookbook/pocketflow-rag/nodes.py:8-10]()
- **exec:** Calls `fixed_size_chunk(text)` on each document individually [cookbook/pocketflow-rag/nodes.py:12-14]()
- **post:** Flattens list-of-lists into single list, writes to `shared["texts"]`, returns `"default"` [cookbook/pocketflow-rag/nodes.py:16-27]()

The `fixed_size_chunk` utility function splits text into 2000-character chunks [cookbook/pocketflow-rag/utils.py:27-31]():

```python
def fixed_size_chunk(text, chunk_size=2000):
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i : i + chunk_size])
    return chunks
```

**Sources:** [cookbook/pocketflow-rag/nodes.py:7-27](), [cookbook/pocketflow-rag/utils.py:27-31]()

### EmbedDocumentsNode

Converts text chunks into vector embeddings using OpenAI's embedding model.

**Class:** `EmbedDocumentsNode(BatchNode)` in [cookbook/pocketflow-rag/nodes.py:29-43]()

**Node Lifecycle:**
- **prep:** Reads `shared["texts"]` (now the chunked documents) [cookbook/pocketflow-rag/nodes.py:30-32]()
- **exec:** Calls `get_embedding(text)` on each chunk [cookbook/pocketflow-rag/nodes.py:34-36]()
- **post:** Stacks vectors into `np.ndarray`, writes to `shared["embeddings"]`, returns `"default"` [cookbook/pocketflow-rag/nodes.py:38-43]()

The `get_embedding` function wraps OpenAI's API [cookbook/pocketflow-rag/utils.py:13-25]():

```python
def get_embedding(text):
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key"))
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    embedding = response.data[0].embedding
    return np.array(embedding, dtype=np.float32)
```

**Sources:** [cookbook/pocketflow-rag/nodes.py:29-43](), [cookbook/pocketflow-rag/utils.py:13-25]()

### CreateIndexNode

Builds a FAISS index for efficient similarity search.

**Class:** `CreateIndexNode(Node)` in [cookbook/pocketflow-rag/nodes.py:45-67]()

**Node Lifecycle:**
- **prep:** Reads `shared["embeddings"]` [cookbook/pocketflow-rag/nodes.py:46-48]()
- **exec:** Creates `faiss.IndexFlatL2(dimension)`, adds embeddings via `index.add(embeddings)` [cookbook/pocketflow-rag/nodes.py:50-61]()
- **post:** Writes index to `shared["index"]`, returns `"default"` [cookbook/pocketflow-rag/nodes.py:63-67]()

FAISS's `IndexFlatL2` performs exhaustive L2 distance search. For large datasets, approximate methods like `IndexIVFFlat` would be more efficient.

**Sources:** [cookbook/pocketflow-rag/nodes.py:45-67]()

---

## Online Flow: Query Processing

The online flow executes for each user query, retrieving relevant documents and generating answers.

### EmbedQueryNode

Converts the user's question into the same vector space as documents.

**Class:** `EmbedQueryNode(Node)` in [cookbook/pocketflow-rag/nodes.py:70-84]()

**Node Lifecycle:**
- **prep:** Reads `shared["query"]` [cookbook/pocketflow-rag/nodes.py:71-73]()
- **exec:** Calls `get_embedding(query)`, wraps result in shape `[1, embedding_dim]` for FAISS [cookbook/pocketflow-rag/nodes.py:75-79]()
- **post:** Writes to `shared["query_embedding"]`, returns `"default"` [cookbook/pocketflow-rag/nodes.py:81-84]()

The query embedding must use the same model (`text-embedding-ada-002`) as document embeddings to ensure vector space compatibility.

**Sources:** [cookbook/pocketflow-rag/nodes.py:70-84]()

### RetrieveDocumentNode

Searches the FAISS index for the most similar document chunk.

**Class:** `RetrieveDocumentNode(Node)` in [cookbook/pocketflow-rag/nodes.py:86-117]()

**Node Lifecycle:**
- **prep:** Reads `shared["query_embedding"]`, `shared["index"]`, `shared["texts"]` (returns tuple) [cookbook/pocketflow-rag/nodes.py:87-89]()
- **exec:** Calls `index.search(query_embedding, k=1)`, extracts best match index and distance [cookbook/pocketflow-rag/nodes.py:91-110]()
- **post:** Writes result dictionary to `shared["retrieved_document"]`, returns `"default"` [cookbook/pocketflow-rag/nodes.py:112-117]()

The `exec` method unpacks the tuple and performs FAISS search:

```python
distances, indices = index.search(query_embedding, k=1)
best_idx = indices[0][0]
distance = distances[0][0]
most_relevant_text = texts[best_idx]
```

The returned dictionary contains:
- `text`: The retrieved chunk
- `index`: Position in the original chunks list
- `distance`: L2 distance (lower = more similar)

**Sources:** [cookbook/pocketflow-rag/nodes.py:86-117]()

### GenerateAnswerNode

Uses an LLM to synthesize an answer from the retrieved context.

**Class:** `GenerateAnswerNode(Node)` in [cookbook/pocketflow-rag/nodes.py:119-143]()

**Node Lifecycle:**
- **prep:** Reads `shared["query"]` and `shared["retrieved_document"]` (returns tuple) [cookbook/pocketflow-rag/nodes.py:120-122]()
- **exec:** Constructs prompt with question and context, calls `call_llm(prompt)` [cookbook/pocketflow-rag/nodes.py:124-136]()
- **post:** Writes answer to `shared["generated_answer"]`, returns `"default"` [cookbook/pocketflow-rag/nodes.py:138-143]()

The prompt template is structured as [cookbook/pocketflow-rag/nodes.py:128-133]():

```
Briefly answer the following question based on the context provided:
Question: {query}
Context: {retrieved_doc['text']}
Answer:
```

**Sources:** [cookbook/pocketflow-rag/nodes.py:119-143](), [cookbook/pocketflow-rag/utils.py:5-11]()

---

## Flow Orchestration

The two flows are defined independently and share a single `shared` dictionary.

### Flow Definitions

**Offline Flow:** [cookbook/pocketflow-rag/flow.py:4-14]()

```python
chunk_docs_node = ChunkDocumentsNode()
embed_docs_node = EmbedDocumentsNode()
create_index_node = CreateIndexNode()

chunk_docs_node >> embed_docs_node >> create_index_node
offline_flow = Flow(start=chunk_docs_node)
```

**Online Flow:** [cookbook/pocketflow-rag/flow.py:16-26]()

```python
embed_query_node = EmbedQueryNode()
retrieve_doc_node = RetrieveDocumentNode()
generate_answer_node = GenerateAnswerNode()

embed_query_node >> retrieve_doc_node >> generate_answer_node
online_flow = Flow(start=embed_query_node)
```

The `>>` operator registers successors. Each node returns `"default"`, causing linear execution through the chain.

**Sources:** [cookbook/pocketflow-rag/flow.py:1-30]()

### Execution Sequence

**Main execution:** [cookbook/pocketflow-rag/main.py:68-82]()

```python
shared = {
    "texts": texts,
    "embeddings": None,
    "index": None,
    "query": query,
    "query_embedding": None,
    "retrieved_document": None,
    "generated_answer": None
}

offline_flow.run(shared)  # Populates embeddings and index
online_flow.run(shared)   # Uses populated index to answer query
```

Both flows mutate the same `shared` dictionary. The offline flow must complete before the online flow, as it depends on `shared["index"]`.

**Sources:** [cookbook/pocketflow-rag/main.py:68-82]()

---

## Complete Data Flow Diagram

This diagram shows the complete lifecycle from initialization to answer generation, mapping each operation to specific code entities.

```mermaid
flowchart TD
    subgraph Initialization["Initialization (main.py)"]
        MainEntry["main.py:run_rag_demo()"]
        LoadDocs["texts = [doc1, doc2, ...]<br/>(main.py:16-51)"]
        InitShared["shared = {}<br/>(main.py:68-76)"]
        
        MainEntry --> LoadDocs
        LoadDocs --> InitShared
    end
    
    subgraph OfflineExecution["Offline Flow Execution"]
        RunOffline["offline_flow.run(shared)<br/>(main.py:79)"]
        
        Chunk1["ChunkDocumentsNode.prep()<br/>returns shared['texts']"]
        Chunk2["ChunkDocumentsNode.exec()<br/>calls fixed_size_chunk()"]
        Chunk3["ChunkDocumentsNode.post()<br/>flattens chunks → shared['texts']"]
        
        Embed1["EmbedDocumentsNode.prep()<br/>returns shared['texts']"]
        Embed2["EmbedDocumentsNode.exec()<br/>calls get_embedding()"]
        Embed3["EmbedDocumentsNode.post()<br/>stacks → shared['embeddings']"]
        
        Index1["CreateIndexNode.prep()<br/>returns shared['embeddings']"]
        Index2["CreateIndexNode.exec()<br/>faiss.IndexFlatL2().add()"]
        Index3["CreateIndexNode.post()<br/>writes shared['index']"]
        
        RunOffline --> Chunk1 --> Chunk2 --> Chunk3
        Chunk3 --> Embed1 --> Embed2 --> Embed3
        Embed3 --> Index1 --> Index2 --> Index3
    end
    
    subgraph OnlineExecution["Online Flow Execution"]
        RunOnline["online_flow.run(shared)<br/>(main.py:82)"]
        
        QueryEmbed1["EmbedQueryNode.prep()<br/>returns shared['query']"]
        QueryEmbed2["EmbedQueryNode.exec()<br/>calls get_embedding()"]
        QueryEmbed3["EmbedQueryNode.post()<br/>writes shared['query_embedding']"]
        
        Retrieve1["RetrieveDocumentNode.prep()<br/>returns (query_emb, index, texts)"]
        Retrieve2["RetrieveDocumentNode.exec()<br/>index.search(query_emb, k=1)"]
        Retrieve3["RetrieveDocumentNode.post()<br/>writes shared['retrieved_document']"]
        
        Generate1["GenerateAnswerNode.prep()<br/>returns (query, retrieved_doc)"]
        Generate2["GenerateAnswerNode.exec()<br/>calls call_llm(prompt)"]
        Generate3["GenerateAnswerNode.post()<br/>writes shared['generated_answer']"]
        
        RunOnline --> QueryEmbed1 --> QueryEmbed2 --> QueryEmbed3
        QueryEmbed3 --> Retrieve1 --> Retrieve2 --> Retrieve3
        Retrieve3 --> Generate1 --> Generate2 --> Generate3
    end
    
    InitShared --> RunOffline
    Index3 --> RunOnline
    
    subgraph ExternalAPIs["External Services"]
        OpenAIEmbed["OpenAI Embeddings API<br/>text-embedding-ada-002"]
        OpenAIChat["OpenAI Chat API<br/>gpt-4o"]
        
        Chunk2 -.utils.fixed_size_chunk.-> Chunk2
        Embed2 -.utils.get_embedding.-> OpenAIEmbed
        QueryEmbed2 -.utils.get_embedding.-> OpenAIEmbed
        Generate2 -.utils.call_llm.-> OpenAIChat
    end
```

**Sources:** [cookbook/pocketflow-rag/main.py:1-86](), [cookbook/pocketflow-rag/nodes.py:1-144](), [cookbook/pocketflow-rag/flow.py:1-30]()

---

## Node Type Selection Rationale

| Node Class | Base Type | Justification |
|------------|-----------|---------------|
| `ChunkDocumentsNode` | `BatchNode` | Processes each document independently; can parallelize with `AsyncBatchNode` |
| `EmbedDocumentsNode` | `BatchNode` | Each embedding call is independent; batch processing reduces code complexity |
| `CreateIndexNode` | `Node` | Single aggregation operation on all embeddings; no iteration needed |
| `EmbedQueryNode` | `Node` | Single query embedding per request; no collection processing |
| `RetrieveDocumentNode` | `Node` | Single FAISS search operation; returns one result |
| `GenerateAnswerNode` | `Node` | Single LLM call synthesizing one answer |

The offline flow could be optimized using `AsyncBatchNode` for parallel embedding calls, potentially achieving 5-10x speedup for large document sets. See [Parallel Batch Processing](#6.6) for implementation patterns.

**Sources:** [cookbook/pocketflow-rag/nodes.py:1-144]()

---

## Usage Example

The system is invoked via command-line interface:

```bash
python main.py --"How does the Q-Mesh protocol achieve high transaction speeds?"
```

**Sample Output:**

```
✅ Created 5 chunks from 5 documents
✅ Created 5 document embeddings
🔍 Creating search index...
✅ Index created with 5 vectors
🔍 Embedding query: How does the Q-Mesh protocol achieve high transaction speeds?
🔎 Searching for relevant documents...
📄 Retrieved document (index: 3, distance: 0.2891)
📄 Most relevant text: "Q-Mesh is QuantumLeap Technologies' instantaneous data synchronization protocol..."

🤖 Generated Answer:
Q-Mesh achieves high transaction speeds through its directed acyclic graph consensus mechanism, which enables 500,000 transactions per second.
```

**Sources:** [cookbook/pocketflow-rag/README.md:62-79](), [cookbook/pocketflow-rag/main.py:57-86]()

---

## Extension Points

This implementation can be extended in several ways:

1. **Chunking Strategy:** Replace `fixed_size_chunk` with semantic chunking (sentence boundaries, paragraph breaks) in [cookbook/pocketflow-rag/utils.py:27-31]()

2. **Multiple Retrievals:** Modify [cookbook/pocketflow-rag/nodes.py:97]() to use `k=3` instead of `k=1`, enabling multi-document context

3. **Reranking:** Add a `RerankNode` between `RetrieveDocumentNode` and `GenerateAnswerNode` for cross-encoder scoring

4. **Async Embeddings:** Convert `EmbedDocumentsNode` to `AsyncBatchNode` for parallel API calls

5. **Persistent Index:** Serialize `faiss.Index` to disk in [cookbook/pocketflow-rag/nodes.py:64-66]() and load from file in subsequent runs

6. **Approximate Search:** Replace `IndexFlatL2` with `IndexIVFFlat` for large-scale deployments (10K+ documents)

**Sources:** [cookbook/pocketflow-rag/nodes.py:1-144](), [cookbook/pocketflow-rag/utils.py:1-49]()

---

# Page: Chain-of-Thought Reasoning

# Chain-of-Thought Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-thinking/README.md](cookbook/pocketflow-thinking/README.md)
- [cookbook/pocketflow-thinking/design.md](cookbook/pocketflow-thinking/design.md)
- [cookbook/pocketflow-thinking/flow.py](cookbook/pocketflow-thinking/flow.py)
- [cookbook/pocketflow-thinking/main.py](cookbook/pocketflow-thinking/main.py)
- [cookbook/pocketflow-thinking/nodes.py](cookbook/pocketflow-thinking/nodes.py)
- [cookbook/pocketflow-thinking/requirements.txt](cookbook/pocketflow-thinking/requirements.txt)
- [cookbook/pocketflow-thinking/utils.py](cookbook/pocketflow-thinking/utils.py)

</details>



## Purpose

This document describes the **Chain-of-Thought** design pattern in PocketFlow, which enables Large Language Models to solve complex reasoning problems through externally orchestrated, iterative step-by-step thinking. This pattern uses a self-looping node to manage a structured reasoning process where each iteration evaluates previous work, executes the next planned step, and refines the overall plan.

For basic agent patterns with tool calling, see [Agent Pattern](#3.1). For multi-step sequential workflows without iterative refinement, see [Workflow Pattern](#3.2). For structured output techniques used within this pattern, see [Structured Output](#3.7).

---

## Pattern Overview

Chain-of-Thought reasoning differs from standard prompting techniques by providing **external orchestration** of the LLM's reasoning process. Rather than asking the model to "think step by step" in a single prompt, this pattern implements a deliberate loop where each iteration:

1.  **Evaluates** the correctness of the previous reasoning step [cookbook/pocketflow-thinking/nodes.py:130-130]()
2.  **Executes** the next pending step from a maintained plan [cookbook/pocketflow-thinking/nodes.py:131-131]()
3.  **Refines** the plan by adding sub-steps or correcting errors [cookbook/pocketflow-thinking/nodes.py:134-135]()
4.  **Updates** step statuses and records results [cookbook/pocketflow-thinking/nodes.py:132-133]()
5.  **Continues** or terminates based on plan completion [cookbook/pocketflow-thinking/nodes.py:137-138]()

This approach is particularly valuable for problems that require extended reasoning, error correction, and systematic decomposition.

**Sources:** [cookbook/pocketflow-thinking/README.md:1-62](), [cookbook/pocketflow-thinking/design.md:1-12]()

---

## Comparison with Alternative Approaches

| Approach | Characteristics | Use Case |
| :--- | :--- | :--- |
| **Standard Prompting** | Single prompt with "think step by step" instruction | Simple problems, when reasoning depth isn't critical |
| **Native Thinking Modes** | Built-in extended reasoning (Claude 3.7, GPT-o1) | When using models with native thinking capabilities |
| **External Orchestration** | Framework-managed iterative loop with plan maintenance | When implementing structured reasoning with any LLM, or when you need control over the reasoning process |

The external orchestration approach provides:
- **Transparency**: Each reasoning step is visible and traceable [cookbook/pocketflow-thinking/README.md:12-12]()
- **Control**: The framework enforces systematic plan execution [cookbook/pocketflow-thinking/README.md:62-62]()
- **Flexibility**: Works with any capable instruction-following LLM [cookbook/pocketflow-thinking/README.md:68-68]()
- **Debuggability**: Plan evolution can be inspected and modified [cookbook/pocketflow-thinking/README.md:90-90]()

**Sources:** [cookbook/pocketflow-thinking/README.md:64-90]()

---

## Implementation Architecture

### Flow Structure

The Chain-of-Thought pattern uses a minimalist flow with a single self-looping node:

**Diagram: Chain-of-Thought Flow Architecture**

```mermaid
graph LR
    Start["Flow Start"] --> ChainOfThoughtNode["ChainOfThoughtNode"]
    ChainOfThoughtNode -->|"action: continue"| ChainOfThoughtNode
    ChainOfThoughtNode -->|"action: end"| Terminal["Flow Terminal"]
```

**Sources:** [cookbook/pocketflow-thinking/flow.py:9-12](), [cookbook/pocketflow-thinking/design.md:14-19]()

### Code Structure Mapping

**Diagram: File and Component Relationships**

```mermaid
graph TB
    main.py["main.py<br/>Entry point"] --> flow.py["flow.py<br/>create_chain_of_thought_flow()"]
    flow.py --> nodes.py["nodes.py<br/>ChainOfThoughtNode"]
    nodes.py --> utils.py["utils.py<br/>call_llm()"]
    
    nodes.py --> format_plan["format_plan()<br/>Display formatter"]
    nodes.py --> format_plan_for_prompt["format_plan_for_prompt()<br/>Prompt formatter"]
    
    subgraph "ChainOfThoughtNode Methods"
    prep_method["prep(shared)<br/>Extract & format state"]
    exec_method["exec(prep_res)<br/>LLM reasoning call"]
    post_method["post(shared, prep_res, exec_res)<br/>Update state & route"]
    end
    
    nodes.py --> ChainOfThoughtNode_class["ChainOfThoughtNode Class"]
    ChainOfThoughtNode_class --> prep_method
    ChainOfThoughtNode_class --> exec_method
    ChainOfThoughtNode_class --> post_method
```

**Sources:** [cookbook/pocketflow-thinking/main.py:2-30](), [cookbook/pocketflow-thinking/flow.py:4-13](), [cookbook/pocketflow-thinking/nodes.py:66-262]()

---

## Node Lifecycle and Execution

The `ChainOfThoughtNode` implements the standard PocketFlow node lifecycle with specialized logic for iterative reasoning:

### prep() - State Extraction and Formatting

**Responsibilities:**
- Retrieves `problem`, `thoughts`, and `current_thought_number` from shared store [cookbook/pocketflow-thinking/nodes.py:68-70]()
- Increments thought counter [cookbook/pocketflow-thinking/nodes.py:72-72]()
- Formats previous thoughts into readable text [cookbook/pocketflow-thinking/nodes.py:78-94]()
- Extracts the last plan structure for prompt context [cookbook/pocketflow-thinking/nodes.py:105-105]()
- Determines if this is the first thought to adjust prompt instructions [cookbook/pocketflow-thinking/nodes.py:113-113]()

**Key Data Extracted:**

```python
{
    "problem": problem,
    "thoughts_text": thoughts_text,
    "last_plan_text": last_plan_text_for_prompt,
    "last_plan_structure": last_plan_structure,
    "current_thought_number": current_thought_number + 1,
    "is_first_thought": not thoughts
}
```

**Sources:** [cookbook/pocketflow-thinking/nodes.py:67-114](), [cookbook/pocketflow-thinking/design.md:60-64]()

### exec() - LLM Orchestration

**Responsibilities:**
- Constructs a detailed prompt with instructions for evaluating the previous thought, executing steps, and maintaining the plan [cookbook/pocketflow-thinking/nodes.py:126-150]()
- Calls `call_llm()` with the constructed prompt [cookbook/pocketflow-thinking/nodes.py:195-195]()
- Parses YAML response from the LLM [cookbook/pocketflow-thinking/nodes.py:198-199]()
- Validates required fields using assertions [cookbook/pocketflow-thinking/nodes.py:202-209]()

**Diagram: exec() Processing Flow**

```mermaid
flowchart TD
    Start["exec(prep_res)"] --> BuildPrompt["Build prompt with:<br/>- Problem<br/>- Thought history<br/>- Instructions<br/>- Format spec"]
    BuildPrompt --> CallLLM["call_llm(prompt)"]
    CallLLM --> ParseYAML["Extract and parse<br/>YAML block"]
    ParseYAML --> Validate["Validate fields:<br/>- current_thinking<br/>- planning (list)<br/>- next_thought_needed"]
    Validate --> AddMeta["Add thought_number<br/>to result"]
    AddMeta --> Return["Return thought_data"]
```

**Expected LLM Response Structure:**

```yaml
current_thinking: |
  Evaluation of Thought N: [Assessment]
  [Detailed reasoning for current step]

planning:
  - description: "Step 1"
    status: "Done"
    result: "Concise result summary"
  - description: "Step 2 Complex Task"
    status: "Pending"
    sub_steps:
      - description: "Sub-task 2a"
        status: "Pending"
  - description: "Conclusion"
    status: "Pending"

next_thought_needed: true
```

**Sources:** [cookbook/pocketflow-thinking/nodes.py:116-213](), [cookbook/pocketflow-thinking/design.md:65-74]()

### post() - State Update and Routing

**Responsibilities:**
- Appends the new thought to `shared["thoughts"]` [cookbook/pocketflow-thinking/nodes.py:217-217]()
- Formats and prints the current thought and plan status [cookbook/pocketflow-thinking/nodes.py:219-231]()
- Checks `next_thought_needed` flag [cookbook/pocketflow-thinking/nodes.py:233-233]()
- On termination (`next_thought_needed: false`):
    - Stores final thinking as `shared["solution"]` [cookbook/pocketflow-thinking/nodes.py:246-246]()
    - Returns `"end"` action [cookbook/pocketflow-thinking/nodes.py:253-253]()
- Otherwise:
    - Returns `"continue"` action [cookbook/pocketflow-thinking/nodes.py:262-262]()

**Sources:** [cookbook/pocketflow-thinking/nodes.py:216-262](), [cookbook/pocketflow-thinking/design.md:75-84]()

---

## Data Structures

### Shared Store Schema

**Diagram: Shared Store Structure**

```mermaid
graph TB
    shared["shared = {}"] --> problem["problem: str<br/>Problem statement"]
    shared --> thoughts["thoughts: list[dict]<br/>History of all thoughts"]
    shared --> counter["current_thought_number: int<br/>Iteration counter"]
    shared --> solution["solution: str or None<br/>Final answer"]
    
    thoughts --> thought1["Thought 1"]
    thoughts --> thought2["Thought 2"]
    
    thought1 --> t1_num["thought_number: int"]
    thought1 --> t1_thinking["current_thinking: str"]
    thought1 --> t1_planning["planning: list[dict]"]
    thought1 --> t1_flag["next_thought_needed: bool"]
```

**Sources:** [cookbook/pocketflow-thinking/design.md:26-44](), [cookbook/pocketflow-thinking/main.py:20-27]()

### Plan Structure

Each plan is a list of step dictionaries supporting nested sub-steps:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `description` | `str` | Step description [cookbook/pocketflow-thinking/nodes.py:15-15]() |
| `status` | `str` | `"Pending"`, `"Done"`, or `"Verification Needed"` [cookbook/pocketflow-thinking/nodes.py:14-14]() |
| `result` | `str` | Concise summary when status is `"Done"` [cookbook/pocketflow-thinking/nodes.py:16-16]() |
| `sub_steps` | `list[dict]` | Nested list of sub-step dictionaries [cookbook/pocketflow-thinking/nodes.py:28-28]() |

**Sources:** [cookbook/pocketflow-thinking/design.md:46-56](), [cookbook/pocketflow-thinking/nodes.py:8-41]()

---

## Practical Example: Jane Street Problem

The cookbook implementation demonstrates the pattern with a challenging probability problem involving a die roll sequence ("3,4,5") [cookbook/pocketflow-thinking/README.md:74-74]().

### Execution Trace Summary

**Diagram: Reasoning Process Evolution**

```mermaid
stateDiagram-v2
    [*] --> Thought1: Initialize
    Thought1 --> Thought2: continue
    Thought2 --> Thought3: continue
    Thought3 --> Thought4: continue (pivot strategy)
    Thought4 --> Thought5: continue
    Thought5 --> Thought6: continue (verify)
    Thought6 --> Thought7: continue
    Thought7 --> [*]: end (solution found)
    
    note right of Thought1
        Plan: Markov chain approach
        Status: Initial setup
    end note
    
    note right of Thought4
        Plan: First-step analysis with parity
        Status: New approach
    end note
```

**Sources:** [cookbook/pocketflow-thinking/README.md:72-124]()

---

## Implementation Details

### Prompt Engineering

The prompt construction in `exec()` includes several critical components:
- **Evaluation**: Instructions to assess Thought N-1 [cookbook/pocketflow-thinking/nodes.py:130-130]().
- **Maintenance**: Generating an updated `planning` list [cookbook/pocketflow-thinking/nodes.py:132-132]().
- **Refinement**: Adding `sub_steps` to complex tasks [cookbook/pocketflow-thinking/nodes.py:134-134]().

**Sources:** [cookbook/pocketflow-thinking/nodes.py:124-193]()

### Plan Formatting Functions

Two helper functions manage plan representation:

| Function | Purpose | Usage |
| :--- | :--- | :--- |
| `format_plan()` | Recursive formatter for display output | Printing to console with full details [cookbook/pocketflow-thinking/nodes.py:8-41]() |
| `format_plan_for_prompt()` | Simplified formatter for LLM context | Including in prompt (reduced token usage) [cookbook/pocketflow-thinking/nodes.py:44-63]() |

**Sources:** [cookbook/pocketflow-thinking/nodes.py:8-63]()

### Validation Strategy

The implementation uses assertions for validation:
- Checks if YAML parsing succeeded [cookbook/pocketflow-thinking/nodes.py:202-202]().
- Validates presence of `current_thinking`, `planning`, and `next_thought_needed` [cookbook/pocketflow-thinking/nodes.py:203-205]().

**Sources:** [cookbook/pocketflow-thinking/nodes.py:202-209]()

### Integration with PocketFlow Core

The pattern leverages standard PocketFlow abstractions:
- **Node Type**: `ChainOfThoughtNode` inherits from `Node` [cookbook/pocketflow-thinking/nodes.py:66-66]().
- **Flow Type**: `Flow` orchestrates the single-node self-loop [cookbook/pocketflow-thinking/flow.py:12-12]().
- **Connection Syntax**: `cot_node - "continue" >> cot_node` [cookbook/pocketflow-thinking/flow.py:9-9]().

**Sources:** [cookbook/pocketflow-thinking/flow.py:1-13](), [cookbook/pocketflow-thinking/nodes.py:66-66]()

---

# Page: FastAPI Web Integration

# FastAPI Web Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-fastapi-background/README.md](cookbook/pocketflow-fastapi-background/README.md)
- [cookbook/pocketflow-fastapi-background/assets/banner.png](cookbook/pocketflow-fastapi-background/assets/banner.png)
- [cookbook/pocketflow-fastapi-background/main.py](cookbook/pocketflow-fastapi-background/main.py)
- [cookbook/pocketflow-fastapi-background/static/index.html](cookbook/pocketflow-fastapi-background/static/index.html)
- [cookbook/pocketflow-fastapi-background/static/progress.html](cookbook/pocketflow-fastapi-background/static/progress.html)
- [cookbook/pocketflow-fastapi-background/utils/__init__.py](cookbook/pocketflow-fastapi-background/utils/__init__.py)
- [cookbook/pocketflow-fastapi-hitl/README.md](cookbook/pocketflow-fastapi-hitl/README.md)
- [cookbook/pocketflow-fastapi-hitl/assets/banner.png](cookbook/pocketflow-fastapi-hitl/assets/banner.png)
- [cookbook/pocketflow-fastapi-hitl/docs/design.md](cookbook/pocketflow-fastapi-hitl/docs/design.md)
- [cookbook/pocketflow-fastapi-hitl/flow.py](cookbook/pocketflow-fastapi-hitl/flow.py)
- [cookbook/pocketflow-fastapi-hitl/nodes.py](cookbook/pocketflow-fastapi-hitl/nodes.py)
- [cookbook/pocketflow-fastapi-hitl/requirements.txt](cookbook/pocketflow-fastapi-hitl/requirements.txt)
- [cookbook/pocketflow-fastapi-hitl/server.py](cookbook/pocketflow-fastapi-hitl/server.py)
- [cookbook/pocketflow-fastapi-hitl/static/style.css](cookbook/pocketflow-fastapi-hitl/static/style.css)
- [cookbook/pocketflow-fastapi-hitl/templates/index.html](cookbook/pocketflow-fastapi-hitl/templates/index.html)
- [cookbook/pocketflow-fastapi-websocket/README.md](cookbook/pocketflow-fastapi-websocket/README.md)
- [cookbook/pocketflow-fastapi-websocket/docs/design.md](cookbook/pocketflow-fastapi-websocket/docs/design.md)
- [cookbook/pocketflow-fastapi-websocket/flow.py](cookbook/pocketflow-fastapi-websocket/flow.py)
- [cookbook/pocketflow-fastapi-websocket/main.py](cookbook/pocketflow-fastapi-websocket/main.py)
- [cookbook/pocketflow-fastapi-websocket/nodes.py](cookbook/pocketflow-fastapi-websocket/nodes.py)
- [cookbook/pocketflow-fastapi-websocket/requirements.txt](cookbook/pocketflow-fastapi-websocket/requirements.txt)
- [cookbook/pocketflow-fastapi-websocket/static/index.html](cookbook/pocketflow-fastapi-websocket/static/index.html)
- [cookbook/pocketflow-fastapi-websocket/utils/__init__.py](cookbook/pocketflow-fastapi-websocket/utils/__init__.py)
- [cookbook/pocketflow-fastapi-websocket/utils/stream_llm.py](cookbook/pocketflow-fastapi-websocket/utils/stream_llm.py)
- [cookbook/pocketflow-streamlit-fsm/README.md](cookbook/pocketflow-streamlit-fsm/README.md)
- [cookbook/pocketflow-streamlit-fsm/app.py](cookbook/pocketflow-streamlit-fsm/app.py)
- [cookbook/pocketflow-streamlit-fsm/assets/banner.png](cookbook/pocketflow-streamlit-fsm/assets/banner.png)
- [cookbook/pocketflow-streamlit-fsm/docs/design.md](cookbook/pocketflow-streamlit-fsm/docs/design.md)

</details>



This document details the implementation of real-time web applications using PocketFlow with FastAPI. It covers two primary patterns: real-time chat via **WebSockets** for token-by-token streaming, and **Background Tasks** with **Server-Sent Events (SSE)** for long-running workflows with progress tracking.

## 1. Real-Time Chat with WebSocket Streaming

This pattern uses PocketFlow's `AsyncNode` and `AsyncFlow` to stream LLM responses directly to a web client. The `shared_store` is persistent for the duration of the WebSocket connection, enabling conversation memory.

### System Architecture: WebSocket Flow

```mermaid
graph TB
    subgraph "Client Space (Browser)"
        UI["index.html<br/>JS WebSocket Client"]
    end

    subgraph "FastAPI Space (main.py)"
        WSEndpoint["@app.websocket('/ws')<br/>websocket_endpoint"]
        Shared["shared_store dict<br/>(History + Socket)"]
    end

    subgraph "PocketFlow Space (flow.py / nodes.py)"
        Flow["AsyncFlow<br/>create_streaming_chat_flow()"]
        Node["StreamingChatNode<br/>(AsyncNode)"]
    end

    subgraph "LLM Space (utils/stream_llm.py)"
        LLM["stream_llm()<br/>AsyncOpenAI Generator"]
    end

    UI -->|"1. send JSON"| WSEndpoint
    WSEndpoint -->|"2. update"| Shared
    WSEndpoint -->|"3. run_async"| Flow
    Flow --> Node
    Node -->|"4. prep_async"| Shared
    Node -->|"5. exec_async"| LLM
    LLM -->|"6. yield chunk"| Node
    Node -->|"7. send_text(chunk)"| WSEndpoint
    WSEndpoint -->|"8. JSON chunk"| UI
    Node -->|"9. post_async"| Shared
```
**Figure 1: Data flow between FastAPI WebSockets and PocketFlow Async Entities.**

Sources: [cookbook/pocketflow-fastapi-websocket/main.py:14-34](), [cookbook/pocketflow-fastapi-websocket/nodes.py:6-38](), [cookbook/pocketflow-fastapi-websocket/docs/design.md:40-50]()

### Implementation Details

#### The Streaming Node
The `StreamingChatNode` leverages the three-phase async lifecycle to manage the socket and state:
1.  **`prep_async`**: Retrieves the `websocket` and `conversation_history` from the `shared` store and appends the new user message. [cookbook/pocketflow-fastapi-websocket/nodes.py:7-14]()
2.  **`exec_async`**: Iterates over the `stream_llm` generator. For every chunk received from the LLM, it immediately calls `websocket.send_text()` to push the data to the client. [cookbook/pocketflow-fastapi-websocket/nodes.py:16-31]()
3.  **`post_async`**: Once the stream is exhausted, it saves the `full_response` back into the `conversation_history` within the `shared` store. [cookbook/pocketflow-fastapi-websocket/nodes.py:33-38]()

#### The FastAPI Endpoint
The `/ws` endpoint maintains the `shared_store` for the life of the connection.
- It initializes `shared_store` with the `websocket` object and an empty `conversation_history` list. [cookbook/pocketflow-fastapi-websocket/main.py:18-22]()
- Inside a `while True` loop, it receives text, updates the `user_message` in the store, and executes the flow. [cookbook/pocketflow-fastapi-websocket/main.py:25-33]()

Sources: [cookbook/pocketflow-fastapi-websocket/main.py:14-36](), [cookbook/pocketflow-fastapi-websocket/nodes.py:6-38]()

---

## 2. Background Tasks with SSE Progress

For complex workflows (e.g., article generation) that take significant time, PocketFlow integrates with FastAPI's `BackgroundTasks` and `StreamingResponse` (SSE).

### System Architecture: Background Job Flow

```mermaid
graph TD
    subgraph "FastAPI Routes (main.py)"
        Start["POST /start-job"]
        Progress["GET /progress/{job_id}"]
    end

    subgraph "State Management"
        ActiveJobs["active_jobs dict<br/>{job_id: asyncio.Queue}"]
    end

    subgraph "PocketFlow Execution"
        Worker["run_article_workflow()"]
        ArtFlow["create_article_flow()"]
        ArtNodes["Nodes: Outline, Content, Style"]
    end

    Start -->|"1. Create Job ID"| ActiveJobs
    Start -->|"2. add_task"| Worker
    Worker --> ArtFlow
    ArtFlow --> ArtNodes
    ArtNodes -->|"3. put_nowait(update)"| ActiveJobs
    Progress -->|"4. get() from Queue"| ActiveJobs
    ActiveJobs -->|"5. yield SSE"| Progress
```
**Figure 2: Integration of FastAPI BackgroundTasks and SSE with PocketFlow Nodes.**

Sources: [cookbook/pocketflow-fastapi-background/main.py:15-53](), [cookbook/pocketflow-fastapi-background/README.md:61-73]()

### Implementation Details

#### Job Lifecycle
1.  **Job Initiation**: The `/start-job` endpoint generates a `uuid`, creates an `asyncio.Queue` (stored in `active_jobs`), and triggers the workflow via `background_tasks.add_task`. [cookbook/pocketflow-fastapi-background/main.py:41-53]()
2.  **Progress Streaming**: The `/progress/{job_id}` endpoint returns a `StreamingResponse`. It continuously polls the `asyncio.Queue` for the specific `job_id` and yields SSE formatted data. [cookbook/pocketflow-fastapi-background/main.py:55-97]()
3.  **Workflow Updates**: Within the PocketFlow nodes, progress updates (e.g., "Outline complete", "Section 1 written") are sent to the `sse_queue` provided in the `shared` store. [cookbook/pocketflow-fastapi-background/main.py:23-33]()

#### Multi-Node Background Workflow
The article generation example uses a multi-node sequence:
- **`GenerateOutline`**: Creates the structure. [cookbook/pocketflow-fastapi-background/README.md:57]()
- **`WriteContent`**: A `BatchNode` that processes sections and sends granular updates (e.g., 33% to 66% progress). [cookbook/pocketflow-fastapi-background/README.md:58](), [cookbook/pocketflow-fastapi-background/README.md:70]()
- **`ApplyStyle`**: Final polish and completion signal. [cookbook/pocketflow-fastapi-background/README.md:59]()

Sources: [cookbook/pocketflow-fastapi-background/main.py:18-97](), [cookbook/pocketflow-fastapi-background/README.md:45-73]()

---

## 3. Comparison of Integration Patterns

| Feature | WebSocket Integration | Background Job (SSE) Integration |
| :--- | :--- | :--- |
| **PocketFlow Entity** | `AsyncNode` / `AsyncFlow` | `Flow` (Standard) or `BatchNode` |
| **Communication** | Bidirectional (Full Duplex) | Unidirectional (Server -> Client) |
| **State Persistence** | Connection-bound `shared_store` | `active_jobs` global dictionary |
| **Typical Use Case** | Chatbots, interactive agents | Document generation, data processing |
| **Client Tech** | `new WebSocket()` | `new EventSource()` |

Sources: [cookbook/pocketflow-fastapi-websocket/docs/design.md:29-39](), [cookbook/pocketflow-fastapi-background/README.md:61-73]()

## 4. Key Components Summary

### FastAPI Web Server (`main.py`)
Responsible for route handling, mounting static assets (HTML/JS), and bridging the web request to the PocketFlow execution environment.
Sources: [cookbook/pocketflow-fastapi-websocket/main.py:7-12](), [cookbook/pocketflow-fastapi-background/main.py:10-14]()

### Shared Store (`shared`)
In both patterns, the `shared` dictionary is the primary bridge. It carries the communication handle (either a `WebSocket` object or an `asyncio.Queue`) into the nodes so they can communicate with the frontend during execution.
Sources: [cookbook/pocketflow-fastapi-websocket/nodes.py:9](), [cookbook/pocketflow-fastapi-background/main.py:25]()

### LLM Streaming Utility (`utils/stream_llm.py`)
An asynchronous generator that wraps the OpenAI client with `stream=True`. It is called within `AsyncNode.exec_async` to provide the raw tokens for real-time delivery.
Sources: [cookbook/pocketflow-fastapi-websocket/utils/stream_llm.py:4-16]()

---

# Page: Parallel Batch Processing

# Parallel Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-batch/translations/README_CHINESE.md](cookbook/pocketflow-batch/translations/README_CHINESE.md)
- [cookbook/pocketflow-batch/translations/README_FRENCH.md](cookbook/pocketflow-batch/translations/README_FRENCH.md)
- [cookbook/pocketflow-batch/translations/README_GERMAN.md](cookbook/pocketflow-batch/translations/README_GERMAN.md)
- [cookbook/pocketflow-batch/translations/README_JAPANESE.md](cookbook/pocketflow-batch/translations/README_JAPANESE.md)
- [cookbook/pocketflow-batch/translations/README_KOREAN.md](cookbook/pocketflow-batch/translations/README_KOREAN.md)
- [cookbook/pocketflow-batch/translations/README_PORTUGUESE.md](cookbook/pocketflow-batch/translations/README_PORTUGUESE.md)
- [cookbook/pocketflow-batch/translations/README_RUSSIAN.md](cookbook/pocketflow-batch/translations/README_RUSSIAN.md)
- [cookbook/pocketflow-batch/translations/README_SPANISH.md](cookbook/pocketflow-batch/translations/README_SPANISH.md)
- [cookbook/pocketflow-parallel-batch-flow/README.md](cookbook/pocketflow-parallel-batch-flow/README.md)
- [cookbook/pocketflow-parallel-batch-flow/flow.py](cookbook/pocketflow-parallel-batch-flow/flow.py)
- [cookbook/pocketflow-parallel-batch-flow/main.py](cookbook/pocketflow-parallel-batch-flow/main.py)
- [cookbook/pocketflow-parallel-batch-flow/nodes.py](cookbook/pocketflow-parallel-batch-flow/nodes.py)
- [cookbook/pocketflow-parallel-batch/README.md](cookbook/pocketflow-parallel-batch/README.md)
- [cookbook/pocketflow-parallel-batch/translations/README_CHINESE.md](cookbook/pocketflow-parallel-batch/translations/README_CHINESE.md)

</details>



This document covers PocketFlow's parallel batch processing capabilities, specifically the `AsyncParallelBatchNode`, `AsyncBatchFlow`, and `AsyncParallelBatchFlow` abstractions that enable concurrent execution of batch operations. This page focuses on high-performance parallel operations that process collections of data or multiple flow instances concurrently.

## Overview

Parallel batch processing in PocketFlow combines the batch processing pattern with asynchronous execution to achieve significant performance improvements for I/O-bound operations. The framework provides specialized abstractions that leverage Python's `asyncio` to execute multiple operations concurrently rather than sequentially.

## Core Architecture

The parallel batch processing system builds upon PocketFlow's core abstractions with specialized async-enabled components:

Title: Parallel Processing Hierarchy
```mermaid
graph TB
    subgraph "Core Abstractions"
        Node["Node<br/>Basic execution unit"]
        Flow["Flow<br/>Sequential orchestration"]
    end
    
    subgraph "Batch Extensions"
        BatchNode["BatchNode<br/>Collection processing"]
        BatchFlow["BatchFlow<br/>Multiple instances"]
    end
    
    subgraph "Async Extensions"
        AsyncNode["AsyncNode<br/>Non-blocking execution"]
        AsyncFlow["AsyncFlow<br/>Async orchestration"]
    end
    
    subgraph "Parallel Batch"
        AsyncParallelBatchNode["AsyncParallelBatchNode<br/>Concurrent collection processing"]
        AsyncParallelBatchFlow["AsyncParallelBatchFlow<br/>Concurrent flow instances"]
        AsyncBatchFlow["AsyncBatchFlow<br/>Sequential async flow instances"]
    end
    
    Node --> BatchNode
    Node --> AsyncNode
    BatchNode --> AsyncParallelBatchNode
    AsyncNode --> AsyncParallelBatchNode
    Flow --> BatchFlow
    Flow --> AsyncFlow
    BatchFlow --> AsyncParallelBatchFlow
    BatchFlow --> AsyncBatchFlow
    AsyncFlow --> AsyncParallelBatchFlow
    AsyncFlow --> AsyncBatchFlow
```
Sources: [cookbook/pocketflow-parallel-batch/README.md:3-4](), [cookbook/pocketflow-parallel-batch-flow/flow.py:3-4](), [cookbook/pocketflow-parallel-batch-flow/flow.py:20-20](), [cookbook/pocketflow-parallel-batch-flow/flow.py:42-42]()

## Performance Characteristics

Parallel batch processing provides substantial performance improvements for I/O-bound operations (like LLM API calls or image filtering) by executing tasks concurrently.

### LLM Translation Speedup
In a document translation task (8 target languages), the parallel approach showed a **5.4x speedup** over sequential processing.

| Processing Type | Execution Pattern | Total Time (approx) |
|-----------------|------------------|-------------------|
| Sequential | One task at a time | ~1136 seconds |
| Parallel | Multiple concurrent tasks | ~209 seconds |

Sources: [cookbook/pocketflow-parallel-batch/README.md:50-86]()

### Image Processing Speedup
In a multi-filter image processing task (3 images x 3 filters), the parallel flow showed an **8x speedup**.

| Processing Type | Execution Pattern | Total Time (approx) |
|-----------------|------------------|-------------------|
| `AsyncBatchFlow` | Sequential async instances | 13.76 seconds |
| `AsyncParallelBatchFlow` | Concurrent async instances | 1.71 seconds |

Sources: [cookbook/pocketflow-parallel-batch-flow/README.md:47-50]()

## Implementation Patterns

### 1. Parallel Node Execution (Map Pattern)
The `AsyncParallelBatchNode` processes a collection of items within a single node. The `prep()` method defines the batch, and `exec()` runs them concurrently.

Title: AsyncParallelBatchNode Data Flow
```mermaid
flowchart TD
    Input["Input Collection<br/>(e.g., languages to translate)"]
    
    subgraph "AsyncParallelBatchNode (e.g. TranslateTextNodeParallel)"
        Prep["prep_async()<br/>Prepare batch pairs"]
        Exec["exec_async()<br/>Concurrent async operations"]
        Post["post_async()<br/>Save results"]
    end
    
    subgraph "Concurrent Execution (Natural Language Space)"
        Task1["async call_llm(text, 'Chinese')"]
        Task2["async call_llm(text, 'Spanish')"]
        TaskN["async call_llm(text, 'Korean')"]
    end
    
    Input --> Prep
    Prep --> Exec
    Exec --> Task1
    Exec --> Task2  
    Exec --> TaskN
    Task1 --> Post
    Task2 --> Post
    TaskN --> Post
    
    Post --> Output["Output Files<br/>(translations/*.md)"]
```
Sources: [cookbook/pocketflow-parallel-batch/README.md:40-48](), [cookbook/pocketflow-parallel-batch/main.py:91-91]()

### 2. Parallel Flow Execution (Orchestration Pattern)
`AsyncParallelBatchFlow` allows running multiple entire sub-flows in parallel. This is useful when each item in a batch requires a complex multi-step process.

Title: Parallel Flow Orchestration
```mermaid
graph TD
    subgraph "ImageParallelBatchFlow"
        direction TB
        Prep["prep_async()<br/>Generate image/filter pairs"]
        
        subgraph "Concurrent Sub-Flow Instances"
            Flow1["Instance 1: Load -> Filter -> Save"]
            Flow2["Instance 2: Load -> Filter -> Save"]
            FlowN["Instance N: Load -> Filter -> Save"]
        end
        
        Prep --> Flow1
        Prep --> Flow2
        Prep --> FlowN
    end
```
Sources: [cookbook/pocketflow-parallel-batch-flow/flow.py:42-62](), [cookbook/pocketflow-parallel-batch-flow/README.md:7-15]()

## Key Components and Classes

### AsyncParallelBatchNode
A node that processes a list of parameters concurrently.
- **`prep_async(shared)`**: Returns a list of parameter dictionaries.
- **`exec_async(params)`**: Executed for each item in the list concurrently.
- **`post_async(shared, results)`**: Aggregates results back into the shared store.

### AsyncParallelBatchFlow
A flow that instantiates and runs multiple copies of a sub-flow concurrently.
- **`prep_async(shared)`**: Returns a list of dictionaries, where each dictionary serves as the initial `shared` state for one sub-flow instance.
- **Implementation**: Inherits from `AsyncParallelBatchFlow` [cookbook/pocketflow-parallel-batch-flow/flow.py:42-42]().

### Async Utilities
Parallel processing often requires specialized async drivers:
- **`utils.py`**: Contains async wrappers for LLM providers (e.g., using `anthropic` async client) [cookbook/pocketflow-parallel-batch/utils.py:1-92]().
- **`aiofiles`**: Used for non-blocking file system operations [cookbook/pocketflow-parallel-batch/requirements.txt:1-1]().
- **Semaphores**: Used in complex flows to manage system resources and prevent overwhelming APIs [cookbook/pocketflow-parallel-batch-flow/README.md:20-20]().

## Comparison of Batch Flow Types

| Class | Concurrency | Best For |
|-------|-------------|----------|
| `BatchFlow` | Sequential | Rate-limited APIs, maintaining strict order [cookbook/pocketflow-parallel-batch-flow/README.md:57-58]() |
| `AsyncBatchFlow` | Sequential (Async) | I/O tasks that must run one after another [cookbook/pocketflow-parallel-batch-flow/flow.py:20-20]() |
| `AsyncParallelBatchFlow` | Concurrent | Independent I/O-bound operations, maximum throughput [cookbook/pocketflow-parallel-batch-flow/README.md:60-61]() |

Sources: [cookbook/pocketflow-parallel-batch-flow/flow.py:20-62](), [cookbook/pocketflow-parallel-batch-flow/README.md:55-61]()

---

# Page: Human-in-the-Loop (HITL) Patterns

# Human-in-the-Loop (HITL) Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-cli-hitl/README.md](cookbook/pocketflow-cli-hitl/README.md)
- [cookbook/pocketflow-cli-hitl/docs/design.md](cookbook/pocketflow-cli-hitl/docs/design.md)
- [cookbook/pocketflow-cli-hitl/flow.py](cookbook/pocketflow-cli-hitl/flow.py)
- [cookbook/pocketflow-cli-hitl/main.py](cookbook/pocketflow-cli-hitl/main.py)
- [cookbook/pocketflow-cli-hitl/nodes.py](cookbook/pocketflow-cli-hitl/nodes.py)
- [cookbook/pocketflow-cli-hitl/requirements.txt](cookbook/pocketflow-cli-hitl/requirements.txt)
- [cookbook/pocketflow-cli-hitl/utils/__init__.py](cookbook/pocketflow-cli-hitl/utils/__init__.py)
- [cookbook/pocketflow-cli-hitl/utils/call_llm.py](cookbook/pocketflow-cli-hitl/utils/call_llm.py)
- [cookbook/pocketflow-gradio-hitl/README.md](cookbook/pocketflow-gradio-hitl/README.md)
- [cookbook/pocketflow-gradio-hitl/assets/book_hotel.png](cookbook/pocketflow-gradio-hitl/assets/book_hotel.png)
- [cookbook/pocketflow-gradio-hitl/assets/change_intention.png](cookbook/pocketflow-gradio-hitl/assets/change_intention.png)
- [cookbook/pocketflow-gradio-hitl/assets/flow_visualization.png](cookbook/pocketflow-gradio-hitl/assets/flow_visualization.png)
- [cookbook/pocketflow-gradio-hitl/flow.py](cookbook/pocketflow-gradio-hitl/flow.py)
- [cookbook/pocketflow-gradio-hitl/main.py](cookbook/pocketflow-gradio-hitl/main.py)
- [cookbook/pocketflow-gradio-hitl/nodes.py](cookbook/pocketflow-gradio-hitl/nodes.py)
- [cookbook/pocketflow-gradio-hitl/requirements.txt](cookbook/pocketflow-gradio-hitl/requirements.txt)
- [cookbook/pocketflow-gradio-hitl/utils/call_llm.py](cookbook/pocketflow-gradio-hitl/utils/call_llm.py)
- [cookbook/pocketflow-gradio-hitl/utils/call_mock_api.py](cookbook/pocketflow-gradio-hitl/utils/call_mock_api.py)
- [cookbook/pocketflow-gradio-hitl/utils/conversation.py](cookbook/pocketflow-gradio-hitl/utils/conversation.py)
- [cookbook/pocketflow-rag/requirements.txt](cookbook/pocketflow-rag/requirements.txt)

</details>



Human-in-the-Loop (HITL) patterns in PocketFlow facilitate workflows where an LLM agent's decisions or outputs are paused for human intervention, approval, or refinement. These patterns are essential for high-stakes operations, iterative content generation, and resolving ambiguity in user intent.

## Core Concepts

In PocketFlow, HITL is implemented by treating the human as a functional component within the graph. This is typically achieved through specialized `Node` implementations that block execution until input is received via a standard interface (CLI) or an asynchronous event (Web/Gradio).

### Key HITL Mechanisms
1.  **Blocking Input**: The `exec` method of a `Node` calls a blocking function like `input()` for CLI interactions [cookbook/pocketflow-cli-hitl/nodes.py:7-7]().
2.  **Action-Based Routing**: The `post` method evaluates human feedback and returns a specific action string (e.g., `"Approve"`, `"Disapprove"`) to determine the next node in the `Flow` [cookbook/pocketflow-cli-hitl/nodes.py:41-53]().
3.  **State Persistence**: Feedback and rejected outputs are stored in the `shared` store to provide context for subsequent LLM retries [cookbook/pocketflow-cli-hitl/nodes.py:49-51]().

---

## CLI-Based Approval Pattern

The simplest HITL pattern uses the command line for synchronous feedback. This is ideal for development and simple interactive agents.

### Implementation Example: Joke Generator
This pattern uses a loop where the LLM generates content, and the human provides "yes/no" feedback. If rejected, the feedback is fed back into the LLM prompt to ensure the next iteration is different.

**Code Entity to Logic Mapping**
| Code Entity | Role | File Reference |
| :--- | :--- | :--- |
| `GetTopicNode` | Collects initial user intent | [cookbook/pocketflow-cli-hitl/nodes.py:4-11]() |
| `GenerateJokeNode` | LLM-driven content generation | [cookbook/pocketflow-cli-hitl/nodes.py:12-30]() |
| `GetFeedbackNode` | Human approval gate | [cookbook/pocketflow-cli-hitl/nodes.py:31-53]() |
| `create_joke_flow` | Orchestrates the retry loop | [cookbook/pocketflow-cli-hitl/flow.py:4-15]() |

**Data Flow Diagram**
The following diagram illustrates how the `shared` store bridges the gap between the Human (Natural Language) and the Node Logic (Code Space).

```mermaid
graph TD
    subgraph "Natural Language Space (Human)"
        H_Topic["User Input: 'Topic'"]
        H_Feedback["User Input: 'yes/no'"]
    end

    subgraph "Code Entity Space (PocketFlow)"
        N1["GetTopicNode.exec()"]
        N2["GenerateJokeNode.prep()"]
        N3["GetFeedbackNode.exec()"]
        Store[("shared dict")]
    end

    H_Topic --> N1
    N1 -->|topic| Store
    Store -->|topic + disliked_jokes| N2
    N2 -->|current_joke| Store
    Store -->|current_joke| N3
    N3 --> H_Feedback
    H_Feedback -->|Approve/Disapprove| N3
    N3 -.->|Update disliked_jokes| Store
```
**Sources:** [cookbook/pocketflow-cli-hitl/nodes.py:1-53](), [cookbook/pocketflow-cli-hitl/flow.py:1-15](), [cookbook/pocketflow-cli-hitl/docs/design.md:62-69]()

---

## UI-Driven HITL (Gradio/Web)

For more complex applications, HITL patterns integrate with UI frameworks like Gradio or FastAPI. In these environments, the "loop" often spans multiple requests, and state is managed via a `conversation_id`.

### The Decision-Action Pattern
In the Gradio implementation, the agent (`DecideAction` node) determines if it needs to call a tool or ask the user for more information.

1.  **Tool Execution**: If the LLM has enough data, it routes to `CheckWeather` or `BookHotel` [cookbook/pocketflow-gradio-hitl/nodes.py:124-136]().
2.  **Clarification (Follow-up)**: If data is missing, the agent routes to a `FollowUp` node which presents a question to the user [cookbook/pocketflow-gradio-hitl/nodes.py:137-139]().
3.  **Result Notification**: Once a task is complete, the agent routes to `ResultNotification` to confirm with the user [cookbook/pocketflow-gradio-hitl/nodes.py:140-142]().

**Agent Decision Flow**
This diagram shows how the `DecideAction` class maps LLM reasoning to flow transitions.

```mermaid
flowchart TD
    subgraph "Logic Controller"
        DA["DecideAction Node"]
    end

    subgraph "External Tools"
        CW["CheckWeather Node"]
        BH["BookHotel Node"]
    end

    subgraph "Human Interface"
        FU["FollowUp Node"]
        RN["ResultNotification Node"]
    end

    DA -- "action: check-weather" --> CW
    DA -- "action: book-hotel" --> BH
    DA -- "action: follow-up" --> FU
    DA -- "action: result-notification" --> RN

    CW --> DA
    BH --> DA
```
**Sources:** [cookbook/pocketflow-gradio-hitl/nodes.py:13-145](), [cookbook/pocketflow-gradio-hitl/flow.py:12-29]()

---

## Implementation Details

### Handling Rejection Context
When a human disapproves of an output, it is critical to append that output to a "disliked" list in the `shared` store. The `GenerateJokeNode.prep` method demonstrates how to inject this context into the next prompt:

```python
# From cookbook/pocketflow-cli-hitl/nodes.py
def prep(self, shared):
    topic = shared.get("topic", "anything")
    disliked_jokes = shared.get("disliked_jokes", [])
    
    prompt = f"Please generate an one-liner joke about: {topic}."
    if disliked_jokes:
        disliked_str = "; ".join(disliked_jokes)
        prompt += f" The user did not like: [{disliked_str}]. Generate something different."
    return prompt
```
**Sources:** [cookbook/pocketflow-cli-hitl/nodes.py:14-22]()

### State Management in HITL
In interactive sessions, the `shared` store must track:
*   `current_joke` / `current_output`: The item currently under review [cookbook/pocketflow-cli-hitl/nodes.py:28-28]().
*   `disliked_jokes` / `history`: A log of previous iterations to prevent repetition [cookbook/pocketflow-cli-hitl/nodes.py:49-51]().
*   `user_feedback`: The explicit signal from the human interface [cookbook/pocketflow-cli-hitl/nodes.py:42-46]().

### Flow Connectivity
The `>>` and `-` operators are used to create the feedback loop. A negative feedback action triggers a transition back to a previous node:

```python
# From cookbook/pocketflow-cli-hitl/flow.py
get_topic_node >> generate_joke_node
generate_joke_node >> get_feedback_node
get_feedback_node - "Disapprove" >> generate_joke_node # Loop back on rejection
```
**Sources:** [cookbook/pocketflow-cli-hitl/flow.py:10-12]()

---

## Best Practices for HITL
1.  **Validation**: Always validate human input within the `exec` method before passing it to `post` to ensure the action string matches the flow definition [cookbook/pocketflow-cli-hitl/nodes.py:34-38]().
2.  **Granularity**: Break HITL tasks into small nodes. For example, separate "Getting Input" from "Processing Input" to allow for easier retries [cookbook/pocketflow-cli-hitl/docs/design.md:75-105]().
3.  **Observability**: Use a logging queue (like `flow_queue`) to stream agent "thinking" to the user while waiting for feedback in UI-based systems [cookbook/pocketflow-gradio-hitl/nodes.py:117-123]().

**Sources:** [cookbook/pocketflow-cli-hitl/nodes.py:31-53](), [cookbook/pocketflow-gradio-hitl/nodes.py:111-145]()

---

# Page: Advanced Applications

# Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/pocketflow-coding-agent/nodes.py](cookbook/pocketflow-coding-agent/nodes.py)
- [cookbook/pocketflow-llm-streaming/main.py](cookbook/pocketflow-llm-streaming/main.py)
- [cookbook/pocketflow-multi-agent/README.md](cookbook/pocketflow-multi-agent/README.md)
- [cookbook/pocketflow-multi-agent/main.py](cookbook/pocketflow-multi-agent/main.py)
- [cookbook/pocketflow-multi-agent/utils.py](cookbook/pocketflow-multi-agent/utils.py)
- [cookbook/pocketflow-supervisor/README.md](cookbook/pocketflow-supervisor/README.md)
- [cookbook/pocketflow-supervisor/flow.py](cookbook/pocketflow-supervisor/flow.py)
- [cookbook/pocketflow-supervisor/main.py](cookbook/pocketflow-supervisor/main.py)
- [cookbook/pocketflow-supervisor/nodes.py](cookbook/pocketflow-supervisor/nodes.py)
- [cookbook/pocketflow-supervisor/requirements.txt](cookbook/pocketflow-supervisor/requirements.txt)
- [cookbook/pocketflow-supervisor/utils.py](cookbook/pocketflow-supervisor/utils.py)
- [cookbook/pocketflow-text2sql/README.md](cookbook/pocketflow-text2sql/README.md)
- [cookbook/pocketflow-text2sql/docs/design.md](cookbook/pocketflow-text2sql/docs/design.md)
- [cookbook/pocketflow-text2sql/ecommerce.db](cookbook/pocketflow-text2sql/ecommerce.db)
- [cookbook/pocketflow-text2sql/flow.py](cookbook/pocketflow-text2sql/flow.py)
- [cookbook/pocketflow-text2sql/main.py](cookbook/pocketflow-text2sql/main.py)
- [cookbook/pocketflow-text2sql/nodes.py](cookbook/pocketflow-text2sql/nodes.py)
- [cookbook/pocketflow-text2sql/populate_db.py](cookbook/pocketflow-text2sql/populate_db.py)
- [cookbook/pocketflow-text2sql/requirements.txt](cookbook/pocketflow-text2sql/requirements.txt)
- [cookbook/pocketflow-text2sql/utils/call_llm.py](cookbook/pocketflow-text2sql/utils/call_llm.py)
- [cookbook/pocketflow-voice-chat/README.md](cookbook/pocketflow-voice-chat/README.md)
- [cookbook/pocketflow-voice-chat/docs/design.md](cookbook/pocketflow-voice-chat/docs/design.md)
- [cookbook/pocketflow-voice-chat/flow.py](cookbook/pocketflow-voice-chat/flow.py)
- [cookbook/pocketflow-voice-chat/main.py](cookbook/pocketflow-voice-chat/main.py)
- [cookbook/pocketflow-voice-chat/nodes.py](cookbook/pocketflow-voice-chat/nodes.py)
- [cookbook/pocketflow-voice-chat/requirements.txt](cookbook/pocketflow-voice-chat/requirements.txt)
- [cookbook/pocketflow-voice-chat/utils/__init__.py](cookbook/pocketflow-voice-chat/utils/__init__.py)
- [cookbook/pocketflow-voice-chat/utils/audio_utils.py](cookbook/pocketflow-voice-chat/utils/audio_utils.py)

</details>



This page documents PocketFlow's advanced applications that demonstrate complex multi-pattern integrations. These applications combine multiple design patterns (Agent, Workflow, RAG, Map-Reduce) into sophisticated LLM systems. They showcase real-world implementations at Medium (★★☆) and Advanced (★★★) difficulty levels.

For foundational single-pattern examples, see [Learning Path Overview](#6.1). For specific pattern implementations, see [Design Patterns](#3). For the development methodology used to build these applications, see [Agentic Coding Methodology](#4).

---

## What Defines an Advanced Application

Advanced applications in PocketFlow are characterized by:

| Characteristic | Description | Example |
|---|---|---|
| **Multi-Pattern Integration** | Combines 2+ design patterns in a single flow | Website Chatbot: Agent + RAG |
| **Complex State Management** | Shared store contains nested data structures, multiple context types | Text-to-SQL: Schema, SQL attempts, execution errors |
| **Dynamic Routing** | Decisions affect subsequent flow paths in non-trivial ways | Research Supervisor: Approval vs. Retry loops |
| **External System Integration** | Multiple APIs, databases, or hardware I/O | Voice Chat: Microphone VAD + STT + LLM + TTS |
| **Production-Ready Features** | Error handling, logging, human-in-the-loop, streaming | LLM Streaming: Interruptible threads for user control |

These applications typically span 300-1000+ lines across `flow.py`, `nodes.py`, and utility modules, compared to 50-150 lines for basic examples.

**Sources:** [cookbook/pocketflow-text2sql/README.md:51-79](), [cookbook/pocketflow-voice-chat/README.md:43-61](), [cookbook/pocketflow-supervisor/README.md:44-65]()

---

## Advanced Applications Overview

### Application Catalog

```mermaid
graph TB
    subgraph "Medium Complexity (★★☆)"
        VC["Voice Chat<br/>Workflow + VAD<br/>STT/TTS + Audio I/O"]
        T2S["Text-to-SQL<br/>Workflow + Debug Agent<br/>SQLite + Error Feedback"]
        RS["Research Supervisor<br/>Multi-Agent Debate<br/>Quality Control Loop"]
    end
    
    subgraph "Advanced Complexity (★★★)"
        STR["Streaming Agent<br/>Async + Threading<br/>Interruptible LLM Streams"]
        CA["Coding Agent<br/>Advanced Agent<br/>File operations + Analysis"]
    end
    
    subgraph "Core Patterns"
        Agent[Agent Pattern]
        Workflow[Workflow Pattern]
        RAG[RAG Pattern]
    end
    
    VC -.uses.-> Workflow
    T2S -.uses.-> Workflow
    T2S -.uses.-> Agent
    RS -.uses.-> Agent
    STR -.uses.-> Workflow
    CA -.uses.-> Agent
```

**Sources:** [cookbook/pocketflow-voice-chat/docs/design.md:29-41](), [cookbook/pocketflow-text2sql/docs/design.md:23-35](), [cookbook/pocketflow-supervisor/README.md:48-58]()

---

## Case Study: Text-to-SQL with Automated Debugging

The Text-to-SQL application demonstrates a robust workflow that converts natural language to executable SQL with an LLM-powered self-correction loop.

### System Architecture

```mermaid
graph TD
    subgraph "SQL Generation Flow"
        GS["GetSchema (Node)<br/>Extracts DB Metadata"]
        GSQL["GenerateSQL (Node)<br/>Natural Language -> SQL"]
        ESQL["ExecuteSQL (Node)<br/>Runs query on SQLite"]
        DSQL["DebugSQL (Node)<br/>Corrects SQL via Error Msg"]
    end

    subgraph "Data Entities"
        DB[("ecommerce.db")]
        SS["shared_store = {<br/>'schema': str,<br/>'generated_sql': str,<br/>'debug_attempts': int,<br/>'execution_error': str<br/>}"]
    end

    GS -- "sqlite3.connect" --> DB
    GSQL -- "call_llm" --> GSQL
    ESQL -- "cursor.execute" --> DB
    
    GS --> GSQL
    GSQL --> ESQL
    ESQL -- "Success" --> End["End"]
    ESQL -- "sqlite3.Error" --> DSQL
    DSQL -- "Revised SQL" --> ESQL
    
    ESQL -. "update debug_attempts" .-> SS
    DSQL -. "read error_message" .-> SS
```

### Pattern Integration

| Component | Pattern | Implementation Details |
|---|---|---|
| **Main Pipeline** | Workflow | Sequential: Schema Extraction → Generation → Execution [cookbook/pocketflow-text2sql/nodes.py:7-116]() |
| **Self-Correction** | Agentic Loop | `ExecuteSQL` returns `"error_retry"` action to trigger `DebugSQL` [cookbook/pocketflow-text2sql/nodes.py:133-134]() |
| **Context Management** | Shared Store | `DebugSQL` uses `natural_query`, `schema`, and `execution_error` for correction [cookbook/pocketflow-text2sql/nodes.py:136-142]() |

### Key Implementation Features

1. **Schema Awareness**: `GetSchema` uses `PRAGMA table_info` to build a text representation of the database for the LLM prompt [cookbook/pocketflow-text2sql/nodes.py:20-26]().
2. **Structured Output**: `GenerateSQL` enforces YAML format using the `call_llm` utility to ensure the SQL is easily parsable [cookbook/pocketflow-text2sql/nodes.py:47-55]().
3. **Retry Logic**: The system allows up to 3 debug attempts (configurable via `max_debug_attempts`) before failing gracefully [cookbook/pocketflow-text2sql/nodes.py:127-130]().

**Sources:** [cookbook/pocketflow-text2sql/nodes.py:7-177](), [cookbook/pocketflow-text2sql/docs/design.md:60-118]()

---

## Case Study: Voice Chat with VAD

The Voice Chat application integrates hardware-level audio processing with LLM workflows, enabling a hands-free interactive experience.

### System Architecture

```mermaid
graph TD
    subgraph "Audio Processing"
        REC["record_audio (Util)<br/>VAD Logic"]
        PLAY["play_audio_data (Util)<br/>SoundDevice Playback"]
    end

    subgraph "Voice Flow"
        CAN["CaptureAudioNode<br/>Wait for Speech"]
        STTN["SpeechToTextNode<br/>Whisper/GPT-4o API"]
        QLLM["QueryLLMNode<br/>Brain Processing"]
        TTSN["TextToSpeechNode<br/>Synthesis & Playback"]
    end

    subgraph "Shared State"
        VSS["shared = {<br/>'user_audio_data': ndarray,<br/>'chat_history': list,<br/>'continue_conversation': bool<br/>}"]
    end

    CAN -- "sd.InputStream" --> REC
    REC --> VSS
    STTN -- "OpenAI STT" --> QLLM
    QLLM -- "GPT-4o" --> TTSN
    TTSN -- "OpenAI TTS" --> PLAY
    TTSN -- "next_turn" --> CAN
```

### Advanced Features

1. **Voice Activity Detection (VAD)**: The `record_audio` utility calculates RMS values of audio chunks to detect speech start/stop, preventing the capture of long silences [cookbook/pocketflow-voice-chat/utils/audio_utils.py:44-53]().
2. **Pre-roll Buffering**: The system maintains a buffer of `pre_roll_chunks_count` to ensure the beginning of a sentence isn't clipped when recording starts [cookbook/pocketflow-voice-chat/utils/audio_utils.py:57-67]().
3. **Continuous Conversation**: The `TextToSpeechNode` returns a `"next_turn"` action that loops the flow back to `CaptureAudioNode`, creating a persistent chat loop [cookbook/pocketflow-voice-chat/main.py:21-23]().

**Sources:** [cookbook/pocketflow-voice-chat/utils/audio_utils.py:12-82](), [cookbook/pocketflow-voice-chat/nodes.py:1-125](), [cookbook/pocketflow-voice-chat/docs/design.md:31-48]()

---

## Case Study: Research Supervisor (Multi-Agent Debate)

This application demonstrates a supervisor-agent architecture where a high-level "Supervisor" node evaluates the output of an "Inner Agent".

### System Architecture

```mermaid
graph TD
    subgraph "Inner Research Agent"
        DA["DecideAction<br/>Search vs Answer"]
        SW["SearchWeb<br/>Tavily/Google API"]
        UA["UnreliableAnswerNode<br/>Drafting Response"]
    end

    subgraph "Supervision Layer"
        SV["SupervisorNode<br/>Quality Gate"]
    end

    DA --> SW
    SW --> DA
    DA --> UA
    UA --> SV
    SV -- "rejected" --> DA
    SV -- "approved" --> Final["Final Answer"]
```

### Quality Control Implementation

The `SupervisorNode` acts as a critic, analyzing the draft answer against the retrieved research context. If the answer is nonsensical or unhelpful, it triggers a "retry" action, forcing the inner agent to re-evaluate its search results or generate a better answer [cookbook/pocketflow-supervisor/README.md:48-65]().

**Sources:** [cookbook/pocketflow-supervisor/README.md:1-97](), [cookbook/pocketflow-supervisor/nodes.py:1-50]()

---

## Real-Time Streaming and Interruption

The `StreamNode` implementation showcases how PocketFlow handles asynchronous LLM streaming combined with multi-threaded user interruption.

### Implementation Logic

1. **Threaded Listener**: In `prep`, a `threading.Thread` is spawned to listen for a keyboard interrupt (ENTER key) [cookbook/pocketflow-llm-streaming/main.py:11-16]().
2. **Chunk Processing**: The `exec` method iterates over LLM chunks. Before printing each chunk, it checks the `interrupt_event`. If the user has pressed ENTER, the stream breaks immediately [cookbook/pocketflow-llm-streaming/main.py:26-29]().
3. **Cleanup**: The `post` method ensures the listener thread is joined and resources are cleaned up [cookbook/pocketflow-llm-streaming/main.py:37-42]().

```python
# cookbook/pocketflow-llm-streaming/main.py:26-34
for chunk in chunks:
    if interrupt_event.is_set():
        print("User interrupted streaming.")
        break
    
    if hasattr(chunk.choices[0].delta, 'content') and chunk.choices[0].delta.content is not None:
        chunk_content = chunk.choices[0].delta.content
        print(chunk_content, end="", flush=True)
```

**Sources:** [cookbook/pocketflow-llm-streaming/main.py:1-50]()

---

## Summary of Advanced Patterns

| Application | Primary Challenge | PocketFlow Solution |
|---|---|---|
| **Text-to-SQL** | Fragile SQL generation | Recursive `DebugSQL` node loop |
| **Voice Chat** | Real-time I/O latency | Decoupled STT/TTS utility functions |
| **Supervisor** | LLM hallucinations | Critic-based routing with `SupervisorNode` |
| **Streaming** | UI Responsiveness | `threading.Event` + chunked `exec` iteration |

**Sources:** [cookbook/pocketflow-text2sql/README.md:69-79](), [cookbook/pocketflow-voice-chat/README.md:48-53](), [cookbook/pocketflow-supervisor/README.md:60-65](), [cookbook/pocketflow-llm-streaming/main.py:6-43]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



This document provides a complete technical reference for all classes, methods, and parameters in the PocketFlow core. It covers the public API surface defined in the minimalist 100-line core implementation.

For deep dives into specific components, refer to the following child pages:
- [BaseNode and Node Classes](#7.1) — Detailed documentation of the Node lifecycle and retry logic.
- [Flow Classes](#7.2) — Reference for orchestration, branching, and batch flow execution.
- [Operators and Syntax](#7.3) — Guide to the `>>` and `-` operators and action-based routing.

## Core Class Hierarchy

### Class Inheritance Diagram

The following diagram maps the relationships between the core classes in the codebase.

```mermaid
classDiagram
    class BaseNode["BaseNode"] {
        +params: dict
        +successors: dict
        +prep(shared)
        +exec(prep_res)
        +post(shared, prep_res, exec_res)
        +run(shared)
        +next(node, action)
        +__rshift__(other)
        +__sub__(action)
    }
    
    class Node["Node"] {
        +max_retries: int
        +wait: float
        +cur_retry: int
        +exec_fallback(prep_res, exc)
    }
    
    class BatchNode["BatchNode"] {
        +_exec(items)
    }
    
    class Flow["Flow"] {
        +start_node: BaseNode
        +start(node)
        +get_next_node(curr, action)
        +_orch(shared, params)
    }
    
    class BatchFlow["BatchFlow"] {
        +_run(shared)
    }
    
    class AsyncNode["AsyncNode"] {
        +prep_async(shared)
        +exec_async(prep_res)
        +post_async(shared, prep_res, exec_res)
        +run_async(shared)
        +exec_fallback_async(prep_res, exc)
    }
    
    class AsyncBatchNode["AsyncBatchNode"] {
        +_exec(items)
    }
    
    class AsyncParallelBatchNode["AsyncParallelBatchNode"] {
        +_exec(items)
    }
    
    class AsyncFlow["AsyncFlow"] {
        +_orch_async(shared, params)
        +_run_async(shared)
        +post_async(shared, prep_res, exec_res)
    }
    
    class AsyncBatchFlow["AsyncBatchFlow"] {
        +_run_async(shared)
    }
    
    class AsyncParallelBatchFlow["AsyncParallelBatchFlow"] {
        +_run_async(shared)
    }
    
    BaseNode <|-- Node
    BaseNode <|-- Flow
    Node <|-- BatchNode
    Flow <|-- BatchFlow
    Node <|-- AsyncNode
    AsyncNode <|-- AsyncBatchNode
    AsyncNode <|-- AsyncParallelBatchNode
    AsyncBatchNode --|> BatchNode
    AsyncParallelBatchNode --|> BatchNode
    Flow <|-- AsyncFlow
    AsyncFlow --|> AsyncNode
    AsyncFlow <|-- AsyncBatchFlow
    AsyncBatchFlow --|> BatchFlow
    AsyncFlow <|-- AsyncParallelBatchFlow
    AsyncParallelBatchFlow --|> BatchFlow
```

Sources: [pocketflow/__init__.py:3-100](), [pocketflow/__init__.pyi:14-97]()

### Node Lifecycle and Method Execution

The execution of a node follows a strict three-phase lifecycle: `prep` -> `exec` -> `post`.

```mermaid
sequenceDiagram
    participant Client
    participant Node as "BaseNode / Node"
    participant SharedStore as "shared (dict)"
    
    Client->>Node: run(shared)
    Node->>Node: _run(shared)
    Node->>Node: prep(shared)
    Note over Node, SharedStore: Node reads/writes to shared dict
    Node->>Node: _exec(prep_res)
    loop max_retries
        Node->>Node: exec(prep_res)
        alt success
            break
        else exception
            Note over Node: time.sleep(wait)
        end
    end
    alt final retry failed
        Node->>Node: exec_fallback(prep_res, exc)
    end
    Node->>Node: post(shared, prep_res, exec_res)
    Node-->>Client: return action (str)
```

Sources: [pocketflow/__init__.py:9-16](), [pocketflow/__init__.py:26-35]()

## BaseNode Class

The foundation of all PocketFlow entities. It manages parameters and the transition table.

- **`prep(shared)`**: Prepares data for execution. [pocketflow/__init__.py:9]()
- **`exec(prep_res)`**: Performs the core logic. [pocketflow/__init__.py:10]()
- **`post(shared, prep_res, exec_res)`**: Updates state and returns an action string for the next transition. [pocketflow/__init__.py:11]()
- **`next(node, action)`**: Manually adds a successor to the `successors` dictionary. [pocketflow/__init__.py:6-8]()

For details, see [BaseNode and Node Classes](#7.1).

## Node and BatchNode Classes

`Node` adds reliability features to the base interface.

- **Retry Logic**: Configurable via `max_retries` and `wait`. [pocketflow/__init__.py:27-35]()
- **`exec_fallback`**: Handles terminal failures. [pocketflow/__init__.py:28]()
- **`BatchNode`**: Overrides `_exec` to process a list of items sequentially. [pocketflow/__init__.py:36-37]()

For details, see [BaseNode and Node Classes](#7.1).

## Flow and Orchestration Classes

`Flow` manages the traversal of a graph of nodes.

- **`_orch(shared, params)`**: The main loop that copies nodes, sets params, and follows actions. [pocketflow/__init__.py:46-49]()
- **`BatchFlow`**: Iterates through a list of parameter sets, running the flow for each. [pocketflow/__init__.py:53-57]()
- **`AsyncFlow`**: Asynchronously orchestrates both `Node` and `AsyncNode` instances. [pocketflow/__init__.py:82-89]()

For details, see [Flow Classes](#7.2).

## Async and Parallel Processing

PocketFlow provides specialized classes for I/O-bound parallel operations.

- **`AsyncParallelBatchNode`**: Uses `asyncio.gather` to run batch items concurrently. [pocketflow/__init__.py:79-80]()
- **`AsyncParallelBatchFlow`**: Executes multiple flow instances in parallel. [pocketflow/__init__.py:96-100]()

For details, see [Async and Parallel Execution](#2.5).

## Operators and Syntax

PocketFlow uses Python operator overloading to provide a domain-specific language (DSL) for graph construction.

| Operator | Method | Description |
| :--- | :--- | :--- |
| `node1 >> node2` | `__rshift__` | Sets `node2` as the "default" successor to `node1`. |
| `node1 - "action" >> node2` | `__sub__` | Sets `node2` as the successor for a specific action string. |

Sources: [pocketflow/__init__.py:17-20](), [pocketflow/__init__.py:22-24]()

For details, see [Operators and Syntax](#7.3).

## Type System

PocketFlow includes a complete type stub file (`.pyi`) for static analysis and IDE support. It defines:
- **`SharedData`**: A dictionary representing the shared state. [pocketflow/__init__.pyi:11]()
- **`Params`**: A dictionary for node-specific configuration. [pocketflow/__init__.pyi:12]()
- **Generics**: Nodes are generic over `_PrepResult`, `_ExecResult`, and `_PostResult`. [pocketflow/__init__.pyi:14]()

Sources: [pocketflow/__init__.pyi:1-97]()

---

# Page: BaseNode and Node Classes

# BaseNode and Node Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)
- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)

</details>



## Purpose and Scope

This document provides a complete technical reference for the node classes in PocketFlow's core architecture. It covers `BaseNode` (the foundation class), `Node` (with retry logic), and all specialized variants including `BatchNode`, `AsyncNode`, `AsyncBatchNode`, and `AsyncParallelBatchNode`. These classes implement the "prep → exec → post" lifecycle pattern that forms the basis of all PocketFlow workflows.

For information about orchestrating nodes into workflows, see [7.2 Flow Classes](). For conceptual understanding of the node lifecycle and execution patterns, see [2.2 Node Lifecycle and Execution]().

---

## Class Hierarchy

The node class hierarchy uses multiple inheritance to compose functionality. The following diagram shows the inheritance relationships and key responsibilities:

### Node Inheritance and Responsibilities
```mermaid
graph TB
    BaseNode["BaseNode<br/>Lines 3-20"]
    Node["Node<br/>Lines 26-34"]
    BatchNode["BatchNode<br/>Lines 36-37"]
    AsyncNode["AsyncNode<br/>Lines 59-74"]
    AsyncBatchNode["AsyncBatchNode<br/>Lines 76-77"]
    AsyncParallelBatchNode["AsyncParallelBatchNode<br/>Lines 79-80"]
    
    BaseNode -->|"adds retry logic"| Node
    Node -->|"adds batch processing"| BatchNode
    Node -->|"adds async execution"| AsyncNode
    BatchNode -->|"combines with AsyncNode"| AsyncBatchNode
    AsyncNode -->|"combines with BatchNode"| AsyncBatchNode
    AsyncBatchNode -->|"adds parallel execution"| AsyncParallelBatchNode
    
    BaseNode -.defines.-> prep["prep(shared)"]
    BaseNode -.defines.-> exec["exec(prep_res)"]
    BaseNode -.defines.-> post["post(shared, prep_res, exec_res)"]
    
    Node -.adds.-> exec_fallback["exec_fallback(prep_res, exc)"]
    Node -.adds.-> retry["max_retries, wait"]
    
    AsyncNode -.adds.-> async_methods["prep_async, exec_async,<br/>post_async, exec_fallback_async"]
    
    BatchNode -.overrides.-> batch_exec["_exec processes lists"]
    AsyncParallelBatchNode -.overrides.-> parallel["asyncio.gather execution"]
```

**Sources:** [pocketflow/__init__.py:3-80]()

---

## BaseNode

`BaseNode` is the foundational class that defines the three-phase node lifecycle and successor management. All node types inherit from this class.

### Constructor

```python
def __init__(self)
```

Initializes empty dictionaries for `params` and `successors`. [pocketflow/__init__.py:4]()

**Sources:** [pocketflow/__init__.py:4]()

### Core Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `prep` | `prep(self, shared) -> Any` | Read from shared store, prepare inputs for `exec` |
| `exec` | `exec(self, prep_res) -> Any` | Execute core logic using prepared inputs |
| `post` | `post(self, shared, prep_res, exec_res) -> Optional[str]` | Write results to shared store, return action string |

The `post` method's return value determines which successor node executes next. Return `None` or a string matching a registered action. [pocketflow/__init__.py:9-11]()

**Sources:** [pocketflow/__init__.py:9-11]()

### Parameter Management

```python
def set_params(self, params: Dict[str, Any]) -> None
```

Sets the `params` dictionary that nodes can access during execution. This is typically called by Flow orchestration logic to pass configuration. [pocketflow/__init__.py:5]()

**Sources:** [pocketflow/__init__.py:5]()

### Successor Registration

```python
def next(self, node: BaseNode, action: str = "default") -> BaseNode
```

Registers `node` as the successor for the given `action` string. Returns `node` to enable chaining. Warns if overwriting an existing action. [pocketflow/__init__.py:6-8]()

**Sources:** [pocketflow/__init__.py:6-8]()

### Execution Methods

The following diagram shows the internal execution flow:

### Internal Lifecycle Flow
```mermaid
flowchart TB
    run["run(shared)"]
    _run["_run(shared)"]
    prep_call["prep(shared)"]
    _exec["_exec(prep_res)"]
    exec_call["exec(prep_res)"]
    post_call["post(shared, prep_res, exec_res)"]
    
    run -->|"checks successors"| _run
    _run -->|"1. calls"| prep_call
    prep_call -->|"returns prep_res"| _exec
    _exec -->|"2. calls"| exec_call
    exec_call -->|"returns exec_res"| post_call
    post_call -->|"3. returns action"| _run
    
    run -.warns if successors exist.-> warning["Warning: Node won't run<br/>successors. Use Flow."]
```

| Method | Signature | Purpose |
|--------|-----------|---------|
| `_exec` | `_exec(self, prep_res) -> Any` | Wrapper around `exec`, can be overridden for custom behavior |
| `_run` | `_run(self, shared) -> Any` | Internal orchestration: calls prep → _exec → post |
| `run` | `run(self, shared) -> Any` | Public entry point, warns if node has successors |

**Important:** If a node has registered successors, `run()` will execute only that node and emit a warning. To execute the full successor chain, use a `Flow` object. [pocketflow/__init__.py:12-16]()

**Sources:** [pocketflow/__init__.py:12-16]()

### Operators

```python
def __rshift__(self, other: BaseNode) -> BaseNode  # Implements node >> other
def __sub__(self, action: str) -> _ConditionalTransition  # Implements node - "action"
```

The `>>` operator is syntactic sugar for `next(other, "default")`. [pocketflow/__init__.py:17]() The `-` operator creates a conditional transition for non-default actions: [pocketflow/__init__.py:18-20]()

```python
# Equivalent ways to register successors
node_a.next(node_b, "default")
node_a >> node_b

# Conditional transition
node_a.next(node_c, "error")
node_a - "error" >> node_c
```

**Sources:** [pocketflow/__init__.py:17-20]()

---

## _ConditionalTransition

Internal helper class that enables the `node - "action" >> target` syntax. [pocketflow/__init__.py:22-24]()

### Structure

```python
class _ConditionalTransition:
    src: BaseNode      # Source node
    action: str        # Action string
    
    def __rshift__(self, tgt: BaseNode) -> BaseNode:
        return self.src.next(tgt, self.action)
```

This class is not meant to be instantiated directly by users. It exists solely to support the conditional routing operator pattern. [pocketflow/__init__.py:24]()

**Sources:** [pocketflow/__init__.py:22-24]()

---

## Node

`Node` extends `BaseNode` with retry logic and fallback handling. [pocketflow/__init__.py:26-35]()

### Constructor

```python
def __init__(self, max_retries: int = 1, wait: Union[int, float] = 0)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_retries` | `int` | `1` | Maximum number of execution attempts |
| `wait` | `int` or `float` | `0` | Seconds to wait between retries |

**Sources:** [pocketflow/__init__.py:27]()

### Retry Logic

The following diagram illustrates the retry execution flow:

### Retry and Fallback Logic
```mermaid
flowchart TB
    _exec_start["_exec(prep_res)"]
    loop_start["for cur_retry in<br/>range(max_retries)"]
    try_exec["try: exec(prep_res)"]
    success["return result"]
    catch["except Exception as e"]
    check_last["cur_retry ==<br/>max_retries - 1?"]
    fallback["exec_fallback(prep_res, e)"]
    wait_check["wait > 0?"]
    sleep["time.sleep(wait)"]
    retry["continue loop"]
    
    _exec_start --> loop_start
    loop_start --> try_exec
    try_exec -->|"success"| success
    try_exec -->|"exception"| catch
    catch --> check_last
    check_last -->|"yes"| fallback
    check_last -->|"no"| wait_check
    wait_check -->|"yes"| sleep
    wait_check -->|"no"| retry
    sleep --> retry
    retry --> try_exec
```

**Sources:** [pocketflow/__init__.py:29-34]()

### Fallback Method

```python
def exec_fallback(self, prep_res: Any, exc: Exception) -> Any
```

Called when all retries are exhausted. Default implementation re-raises the exception. [pocketflow/__init__.py:28]() Override to provide custom error handling:

```python
class RobustNode(Node):
    def exec_fallback(self, prep_res, exc):
        print(f"All retries failed: {exc}")
        return {"error": str(exc)}
```

**Sources:** [pocketflow/__init__.py:28]()

### Instance Variables

| Variable | Type | Description |
|----------|------|-------------|
| `cur_retry` | `int` | Current retry attempt (0-indexed), set during execution |
| `max_retries` | `int` | Maximum attempts configured in constructor |
| `wait` | `float` | Wait time between retries |

**Sources:** [pocketflow/__init__.py:27-34]()

---

## BatchNode

`BatchNode` extends `Node` to process lists of items, executing the node logic once per item. [pocketflow/__init__.py:36-37]()

### Execution Model

```python
def _exec(self, items: Optional[List[Any]]) -> List[Any]
```

Overrides `_exec` to iterate through `items`, calling `super()._exec(i)` for each. [pocketflow/__init__.py:37]() Returns a list of results in the same order.

If `items` is `None` or empty, returns an empty list. [pocketflow/__init__.py:37]()

**Sources:** [pocketflow/__init__.py:36-37]()

---

## AsyncNode

`AsyncNode` extends `Node` to support asynchronous execution using `asyncio`. [pocketflow/__init__.py:59-75]()

### Async Method Variants

`AsyncNode` provides async equivalents of all lifecycle methods:

| Sync Method | Async Equivalent | Purpose |
|-------------|------------------|---------|
| `prep` | `prep_async(self, shared)` | Async preparation |
| `exec` | `exec_async(self, prep_res)` | Async core logic |
| `post` | `post_async(self, shared, prep_res, exec_res)` | Async result handling |
| `exec_fallback` | `exec_fallback_async(self, prep_res, exc)` | Async fallback |

**Sources:** [pocketflow/__init__.py:60-63]()

### Async Execution Flow

```python
async def _exec(self, prep_res) -> Any
```

Implements async retry logic using `await asyncio.sleep(self.wait)` instead of `time.sleep()`. [pocketflow/__init__.py:64-69]()

```python
async def _run_async(self, shared) -> Any
```

Async version of `_run`: calls `prep_async` → `_exec` → `post_async`. [pocketflow/__init__.py:73]()

```python
async def run_async(self, shared) -> Any
```

Public async entry point. [pocketflow/__init__.py:70-72]() The synchronous `_run()` raises `RuntimeError("Use run_async.")`. [pocketflow/__init__.py:74]()

**Sources:** [pocketflow/__init__.py:64-74]()

---

## AsyncBatchNode

`AsyncBatchNode` combines `AsyncNode` and `BatchNode` functionality through multiple inheritance. [pocketflow/__init__.py:76-77]()

### Execution Model

```python
async def _exec(self, items: Optional[List[Any]]) -> List[Any]
```

Processes items sequentially in async context. Each item goes through the async retry logic of `AsyncNode`. [pocketflow/__init__.py:77]()

**Sources:** [pocketflow/__init__.py:76-77]()

---

## AsyncParallelBatchNode

`AsyncParallelBatchNode` extends `AsyncBatchNode` to process items concurrently using `asyncio.gather()`. [pocketflow/__init__.py:79-80]()

### Execution Model

```python
async def _exec(self, items: Optional[List[Any]]) -> List[Any]
```

Wraps all item executions in `asyncio.gather()` for concurrent processing. [pocketflow/__init__.py:80]()

### Implementation

```python
class AsyncParallelBatchNode(AsyncNode, BatchNode):
    async def _exec(self, items):
        return await asyncio.gather(*(super(AsyncParallelBatchNode,self)._exec(i) for i in items))
```

The `*` unpacks the generator into separate coroutines that `gather()` executes concurrently. [pocketflow/__init__.py:80]()

**Sources:** [pocketflow/__init__.py:79-80]()

---

## Method Resolution Order

The following table shows which methods are called for each class when using the standard execution flow:

| Class | prep | exec | post | Retry | List Processing | Parallel |
|-------|------|------|------|-------|-----------------|----------|
| `BaseNode` | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ |
| `Node` | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ |
| `BatchNode` | ✓ | ✓ (per item) | ✓ | ✓ (per item) | ✓ | ✗ |
| `AsyncNode` | `prep_async` | `exec_async` | `post_async` | ✓ (async) | ✗ | ✗ |
| `AsyncBatchNode` | `prep_async` | `exec_async` (per item) | `post_async` | ✓ (per item) | ✓ | ✗ |
| `AsyncParallelBatchNode` | `prep_async` | `exec_async` (all items) | `post_async` | ✓ (per item) | ✓ | ✓ |

**Sources:** [pocketflow/__init__.py:3-80]()

---

## Type Information

PocketFlow includes type stubs for enhanced IDE support and type checking. The key type definitions:

```python
# From pocketflow/__init__.pyi
SharedData = Dict[str, Any]                    # Shared store type
Params = Dict[str, ParamValue]                 # Node parameters
ParamValue = Union[str, int, float, bool, None, List[Any], Dict[str, Any]]

class BaseNode(Generic[_PrepResult, _ExecResult, _PostResult]):
    params: Params
    successors: Dict[str, BaseNode[Any, Any, Any]]
```

The generic type parameters allow type checkers to track data flow through the prep → exec → post pipeline. [pocketflow/__init__.pyi:14-23]()

**Sources:** [pocketflow/__init__.pyi:1-23]()

---

# Page: Flow Classes

# Flow Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/core_abstraction/async.md](docs/core_abstraction/async.md)
- [docs/core_abstraction/communication.md](docs/core_abstraction/communication.md)
- [docs/core_abstraction/flow.md](docs/core_abstraction/flow.md)
- [docs/core_abstraction/parallel.md](docs/core_abstraction/parallel.md)
- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



## Purpose and Scope

This document provides a complete technical reference for all Flow classes in PocketFlow's core. Flow classes orchestrate the execution of Node graphs, managing state transitions via action-based routing and the shared store. This page covers `Flow`, `BatchFlow`, `AsyncFlow`, `AsyncBatchFlow`, and `AsyncParallelBatchFlow`.

For information about Node classes that Flow orchestrates, see [BaseNode and Node Classes](7.1). For details on routing operators (`>>`, `-`), see [Operators and Syntax](7.3). For conceptual understanding of flow orchestration patterns, see [Flow Orchestration and Routing](2.3).

---

## Flow Class Hierarchy

PocketFlow implements five Flow classes through systematic composition using multiple inheritance. All Flow classes inherit from `BaseNode`, enabling them to be nested as sub-flows within larger workflows.

### Inheritance Diagram

```mermaid
graph TB
    BaseNode["BaseNode<br/>[pocketflow/__init__.py:3-20]"]
    Node["Node<br/>[pocketflow/__init__.py:26-34]"]
    AsyncNode["AsyncNode<br/>[pocketflow/__init__.py:59-74]"]
    
    Flow["Flow<br/>[pocketflow/__init__.py:39-51]<br/>+ start_node<br/>+ _orch(shared, params)"]
    BatchFlow["BatchFlow<br/>[pocketflow/__init__.py:53-57]<br/>+ _run() iterates params"]
    AsyncFlow["AsyncFlow<br/>[pocketflow/__init__.py:82-88]<br/>+ _orch_async(shared, params)"]
    AsyncBatchFlow["AsyncBatchFlow<br/>[pocketflow/__init__.py:90-94]<br/>= AsyncFlow + BatchFlow"]
    AsyncParallelBatchFlow["AsyncParallelBatchFlow<br/>[pocketflow/__init__.py:96-100]<br/>+ asyncio.gather()"]
    
    BaseNode --> Flow
    BaseNode --> Node
    Node --> AsyncNode
    
    Flow --> BatchFlow
    Flow --> AsyncFlow
    AsyncFlow --> AsyncBatchFlow
    BatchFlow --> AsyncBatchFlow
    AsyncBatchFlow --> AsyncParallelBatchFlow
```

**Sources:** [pocketflow/__init__.py:3-100]()

### Class Summary Table

| Class | Line Range | Inheritance | Execution Model | Primary Use Case |
|-------|------------|-------------|-----------------|------------------|
| `Flow` | [pocketflow/__init__.py:39-51]() | `BaseNode` | Synchronous sequential | Basic workflow orchestration |
| `BatchFlow` | [pocketflow/__init__.py:53-57]() | `Flow` | Synchronous batched | Multiple parameter sets sequentially |
| `AsyncFlow` | [pocketflow/__init__.py:82-88]() | `Flow`, `AsyncNode` | Async sequential | Workflows with async nodes |
| `AsyncBatchFlow` | [pocketflow/__init__.py:90-94]() | `AsyncFlow`, `BatchFlow` | Async batched sequential | Multiple async workflows sequentially |
| `AsyncParallelBatchFlow` | [pocketflow/__init__.py:96-100]() | `AsyncFlow`, `BatchFlow` | Async batched parallel | Multiple async workflows concurrently |

**Sources:** [pocketflow/__init__.py:39-100]()

---

## Flow Class

The base `Flow` class orchestrates synchronous Node graphs through action-based routing.

### Initialization and Configuration

```python
Flow.__init__(start=None)
```

**Parameters:**
- `start` (optional): Initial node to execute. Can also be set via `flow.start(node)` method [[pocketflow/__init__.py:40-41]]().

**Attributes:**
- `start_node`: Reference to the first node in the graph [[pocketflow/__init__.py:40]]().
- `params`: Dictionary of parameters inherited by all nodes in the flow [[pocketflow/__init__.py:4]]().
- `successors`: Dictionary mapping actions to successor flows [[pocketflow/__init__.py:4]]().

**Sources:** [pocketflow/__init__.py:4-41]()

### Core Methods

#### `start(start: BaseNode) -> BaseNode`

Sets the starting node and returns it for chaining with `>>` operator [[pocketflow/__init__.py:41]]().

```python
flow = Flow()
flow.start(node_a) >> node_b >> node_c
```

**Sources:** [pocketflow/__init__.py:41]()

#### `get_next_node(curr: BaseNode, action: Optional[str]) -> Optional[BaseNode]`

Resolves the next node based on the action returned by the current node's `post()` method [[pocketflow/__init__.py:42-45]]().

**Algorithm:**
1. Look up `action` (or `"default"` if None) in `curr.successors` [[pocketflow/__init__.py:43]]().
2. If not found and successors exist, warn and return `None` to terminate flow [[pocketflow/__init__.py:44]]().
3. Return the successor node or `None` if flow should end [[pocketflow/__init__.py:45]]().

**Sources:** [pocketflow/__init__.py:42-45]()

#### `_orch(shared: dict, params: Optional[dict] = None) -> Any`

The core orchestration loop that executes the node graph [[pocketflow/__init__.py:46-49]]().

**Algorithm:**
1. Copy `start_node` to prevent state pollution [[pocketflow/__init__.py:47]]().
2. Initialize parameters from `params` or `self.params` [[pocketflow/__init__.py:47]]().
3. Loop while current node exists:
   - Set node parameters via `curr.set_params(p)` [[pocketflow/__init__.py:48]]().
   - Execute node via `curr._run(shared)` [[pocketflow/__init__.py:48]]().
   - Get next node via `get_next_node(curr, last_action)` [[pocketflow/__init__.py:48]]().
   - **Copy next node** to prevent shared state between flow executions [[pocketflow/__init__.py:48]]().
4. Return the last action [[pocketflow/__init__.py:49]]().

**Important:** Nodes are copied at two points: when starting (`copy.copy(self.start_node)`) and when transitioning (`copy.copy(self.get_next_node(...))`) [[pocketflow/__init__.py:47-48]]().

**Sources:** [pocketflow/__init__.py:46-49]()

### Flow Lifecycle Diagram

```mermaid
flowchart TB
    Start["flow.run(shared)<br/>[pocketflow/__init__.py:14]"]
    Prep["prep(shared)<br/>[pocketflow/__init__.py:9]"]
    Orch["_orch(shared, params)<br/>[pocketflow/__init__.py:46]"]
    Post["post(shared, prep_res, last_action)<br/>[pocketflow/__init__.py:51]"]
    Return["Return last_action"]
    
    LoopStart["Copy start_node<br/>[pocketflow/__init__.py:47]"]
    SetParams["curr.set_params(params)<br/>[pocketflow/__init__.py:48]"]
    NodeRun["last_action = curr._run(shared)<br/>[pocketflow/__init__.py:48]"]
    GetNext["next = get_next_node(curr, last_action)<br/>[pocketflow/__init__.py:48]"]
    CopyNext["curr = copy.copy(next)<br/>[pocketflow/__init__.py:48]"]
    CheckNext{"next exists?"}
    
    Start --> Prep
    Prep --> Orch
    Orch --> LoopStart
    LoopStart --> SetParams
    SetParams --> NodeRun
    NodeRun --> GetNext
    GetNext --> CheckNext
    CheckNext -->|Yes| CopyNext
    CopyNext --> SetParams
    CheckNext -->|No| Post
    Post --> Return
```

**Sources:** [pocketflow/__init__.py:14-51]()

### Default `post()` Behavior

```python
def post(self, shared: dict, prep_res: Any, exec_res: Any) -> Any:
    return exec_res  # Returns last action from orchestration
```

The base `Flow.post()` passes through the last action returned by the orchestration loop [[pocketflow/__init__.py:51]]().

**Sources:** [pocketflow/__init__.py:51]()

---

## BatchFlow Class

`BatchFlow` processes multiple parameter sets sequentially through the same node graph [[pocketflow/__init__.py:53-57]]().

### Execution Model

Instead of a single orchestration, `BatchFlow` iterates through a list of parameter dictionaries returned by `prep()`, running the flow once for each parameter set [[pocketflow/__init__.py:56]]().

### Implementation Details

```python
def _run(self, shared):
    pr = self.prep(shared) or []
    for bp in pr: 
        self._orch(shared, {**self.params, **bp})
    return self.post(shared, pr, None)
```

**Key Behaviors:**
- `prep()` must return a list of dictionaries [[pocketflow/__init__.py:55]]().
- Each dictionary becomes a parameter set for one flow execution [[pocketflow/__init__.py:56]]().
- Parameters are merged: batch-specific params override flow-level params [[pocketflow/__init__.py:56]]().
- `post()` receives `None` as `exec_res` [[pocketflow/__init__.py:57]]().

**Sources:** [pocketflow/__init__.py:53-57]()

---

## AsyncFlow Class

`AsyncFlow` extends `Flow` to support asynchronous node execution [[pocketflow/__init__.py:82-88]]().

### Async Orchestration Loop

#### `_orch_async(shared: dict, params: Optional[dict] = None) -> Any`

Async version of `_orch()` that handles both synchronous and asynchronous nodes [[pocketflow/__init__.py:83-86]]().

**Algorithm:**
1. Copy `start_node` and initialize parameters [[pocketflow/__init__.py:84]]().
2. Loop while current node exists [[pocketflow/__init__.py:85]]():
   - Set node parameters [[pocketflow/__init__.py:85]]().
   - **Detect node type**: if `isinstance(curr, AsyncNode)`, await `curr._run_async(shared)`, else call `curr._run(shared)` [[pocketflow/__init__.py:85]]().
   - Get next node and copy [[pocketflow/__init__.py:85]]().
3. Return last action [[pocketflow/__init__.py:86]]().

**Sources:** [pocketflow/__init__.py:82-86]()

### Async Lifecycle

```mermaid
flowchart TB
    Start["await flow.run_async(shared)<br/>[pocketflow/__init__.py:70]"]
    PrepAsync["prep_res = await prep_async(shared)<br/>[pocketflow/__init__.py:87]"]
    OrchAsync["last_action = await _orch_async(shared)<br/>[pocketflow/__init__.py:87]"]
    PostAsync["result = await post_async(shared, prep_res, last_action)<br/>[pocketflow/__init__.py:87]"]
    Return["Return result"]
    
    Start --> PrepAsync
    PrepAsync --> OrchAsync
    OrchAsync --> PostAsync
    PostAsync --> Return
```

**Sources:** [pocketflow/__init__.py:70-88]()

---

## AsyncBatchFlow Class

`AsyncBatchFlow` combines async execution with batch parameter processing [[pocketflow/__init__.py:90-94]]().

### Implementation

```python
async def _run_async(self, shared):
    pr = await self.prep_async(shared) or []
    for bp in pr: 
        await self._orch_async(shared, {**self.params, **bp})
    return await self.post_async(shared, pr, None)
```

**Behavior:**
- `prep_async()` returns list of parameter dictionaries [[pocketflow/__init__.py:92]]().
- Flows execute **sequentially** (awaited in order) [[pocketflow/__init__.py:93]]().

**Sources:** [pocketflow/__init__.py:90-94]()

---

## AsyncParallelBatchFlow Class

`AsyncParallelBatchFlow` executes multiple async flows **concurrently** using `asyncio.gather()` [[pocketflow/__init__.py:96-100]]().

### Implementation

```python
async def _run_async(self, shared): 
    pr = await self.prep_async(shared) or []
    await asyncio.gather(*(self._orch_async(shared, {**self.params, **bp}) for bp in pr))
    return await self.post_async(shared, pr, None)
```

**Key Characteristics:**
- Uses `asyncio.gather()` to launch all flows concurrently [[pocketflow/__init__.py:99]]().
- Generator expression unpacks coroutines for parallel execution [[pocketflow/__init__.py:99]]().

**Sources:** [pocketflow/__init__.py:96-100]()

---

## Method Reference Table

| Method | Signature | Class | Description |
|--------|-----------|-------|-------------|
| `start` | `(start) -> BaseNode` | `Flow` | Sets the start node of the flow [[pocketflow/__init__.py:41]](). |
| `get_next_node` | `(curr, action)` | `Flow` | Resolves the successor node by action string [[pocketflow/__init__.py:42]](). |
| `_orch` | `(shared, params)` | `Flow` | Synchronous orchestration loop [[pocketflow/__init__.py:46]](). |
| `_orch_async` | `(shared, params)` | `AsyncFlow` | Asynchronous orchestration loop [[pocketflow/__init__.py:83]](). |
| `run_async` | `(shared)` | `AsyncNode` | Entry point for async execution [[pocketflow/__init__.py:70]](). |

**Sources:** [pocketflow/__init__.py:39-100]()

---

## Usage Patterns

### Basic Sequential Flow
Linear chaining using the `>>` operator [[pocketflow/__init__.py:17]]().

```python
flow = Flow(start=node_a)
node_a >> node_b >> node_c
flow.run(shared)
```

### Conditional Routing
Branching using the `-` operator for specific actions [[pocketflow/__init__.py:18]]().

```python
flow = Flow(start=check_node)
check_node - "positive" >> success_node
check_node - "negative" >> failure_node
flow.run(shared)
```

**Sources:** [pocketflow/__init__.py:17-24](), [tests/test_flow_basic.py:112-116]()

### Node Copying and State Isolation
Flow orchestration uses `copy.copy()` to prevent state leakage between transitions [[pocketflow/__init__.py:47-48]]().

```mermaid
sequenceDiagram
    participant F as Flow._orch
    participant N1 as Node A
    participant N2 as Node B
    F->>N1: copy.copy(start_node)
    F->>N1: _run(shared)
    N1-->>F: action
    F->>F: get_next_node(N1, action)
    F->>N2: copy.copy(next_node)
    F->>N2: _run(shared)
```

**Sources:** [pocketflow/__init__.py:47-48]()

---

# Page: Operators and Syntax

# Operators and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



This page documents the special operators and syntax for connecting nodes and defining transitions in PocketFlow. These operators enable fluent, readable pipeline construction and conditional branching.

For detailed information about the node classes that use these operators, see [BaseNode and Node Classes](#7.1). For information about how flows orchestrate nodes using these operators, see [Flow Orchestration and Routing](#2.3).

---

## Overview of Connection Operators

PocketFlow provides three mechanisms for defining successor relationships between nodes:

| Mechanism | Syntax | Action Key | Use Case |
|-----------|--------|------------|----------|
| Default transition | `node1 >> node2` | `"default"` | Sequential execution without branching |
| Conditional transition | `node1 - "action" >> node2` | Custom string | Branching based on node output |
| Programmatic | `node1.next(node2, "action")` | Custom string or `"default"` | Dynamic flow construction |

All three mechanisms ultimately populate the `successors` dictionary on each node, which maps action strings to successor nodes.

**Diagram: Operator Syntax Mapping to Internal Data Structures**

```mermaid
graph TB
    subgraph "User Syntax (Code Space)"
        DefaultOp["node1 >> node2"]
        ConditionalOp["node1 - 'action' >> node2"]
        NextMethod["node1.next(node2, 'action')"]
    end
    
    subgraph "Internal Representation (Code Entity Space)"
        Successors["BaseNode.successors = {<br/>'default': node2,<br/>'action': node3<br/>}"]
    end
    
    subgraph "Runtime Routing"
        GetNext["Flow.get_next_node(curr, action)<br/>returns curr.successors.get(action)"]
        Orchestration["Flow._orch() loop:<br/>curr._run(shared) -> last_action -> get_next_node"]
    end
    
    DefaultOp --> Successors
    ConditionalOp --> Successors
    NextMethod --> Successors
    
    Successors --> GetNext
    GetNext --> Orchestration
```

Sources: [pocketflow/__init__.py:4-8](), [pocketflow/__init__.py:17-24](), [pocketflow/__init__.py:42-44]()

---

## The `>>` Operator (Default Transitions)

The right-shift operator `>>` creates a default transition between nodes. When a node's `post()` method returns `None` (the default behavior), the flow looks up the `"default"` action in the node's successors.

### Implementation

The `>>` operator is implemented via Python's `__rshift__` method in `BaseNode`:

```python
def __rshift__(self, other): return self.next(other)
```

This internally calls `next(other, "default")`, adding the target node to `self.successors["default"]`.

**Diagram: Default Transition Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant node1 as BaseNode(node1)
    participant node2 as BaseNode(node2)
    participant Flow as Flow._orch()
    
    User->>node1: node1 >> node2
    node1->>node1: __rshift__(node2)
    node1->>node1: next(node2, "default")
    node1->>node1: successors["default"] = node2
    
    Note over User,Flow: Runtime execution in Flow._orch
    
    Flow->>node1: _run(shared)
    node1->>node1: post() returns None
    Flow->>Flow: get_next_node(node1, None)
    Flow->>Flow: action = None or "default"
    Flow->>node1: successors.get("default")
    node1-->>Flow: node2
    Flow->>node2: _run(shared)
```

Sources: [pocketflow/__init__.py:17](), [pocketflow/__init__.py:6-8](), [pocketflow/__init__.py:42-44]()

### Usage Examples

The `>>` operator enables chaining multiple nodes in sequence:

```python
# Single chain
start >> middle >> end

# Fluent with Flow.start()
flow.start(node1) >> node2 >> node3
```

Nodes in a default transition chain typically have `post()` methods that return `None`.

Sources: [tests/test_flow_basic.py:88-98](), [tests/test_flow_composition.py:69]()

---

## The `-` Operator (Conditional Transitions)

The subtraction operator `-` creates a conditional transition by specifying an action string. When combined with `>>`, it connects a node to a successor that will only execute if that specific action is returned by `post()`.

### Implementation

The `-` operator in `BaseNode` returns a `_ConditionalTransition` helper object:

```python
def __sub__(self, action):
    if isinstance(action, str): return _ConditionalTransition(self, action)
    raise TypeError("Action must be a string")

class _ConditionalTransition:
    def __init__(self, src, action): self.src, self.action = src, action
    def __rshift__(self, tgt): return self.src.next(tgt, self.action)
```

This design allows the syntax `node - "action" >> target` to register `target` under the key `"action"` in `node.successors`.

**Diagram: Conditional Transition Mechanism**

```mermaid
graph TB
    subgraph "Compile Time: Syntax to Entity"
        SubOp["node - 'positive'"]
        RShiftOp[">> success_node"]
        SubOp --> Temp["_ConditionalTransition(src=node, action='positive')"]
        Temp --> RShiftOp
        RShiftOp --> Result["node.successors['positive'] = success_node"]
    end
    
    subgraph "Runtime: Flow Orchestration"
        NodePost["BaseNode.post() returns 'positive'"]
        FlowLookup["Flow.get_next_node(node, 'positive')"]
        GetSuccessor["node.successors.get('positive')"]
        Execute["_orch() continues with success_node"]
        
        NodePost --> FlowLookup
        FlowLookup --> GetSuccessor
        GetSuccessor --> Execute
    end
    
    Result -.defines.-> GetSuccessor
```

Sources: [pocketflow/__init__.py:18-24](), [pocketflow/__init__.py:42-44]()

### Branching Patterns

Conditional transitions enable multi-branch decision logic:

```python
# Binary branching
check_node - "positive" >> positive_path
check_node - "negative" >> negative_path

# Multi-way branching
classifier_node - "cat_a" >> handler_a
classifier_node - "cat_b" >> handler_b

# Loops
process_node - "continue" >> process_node  # Self-loop
```

Sources: [tests/test_flow_basic.py:104-141](), [tests/test_flow_basic.py:143-163]()

---

## The `next()` Method

The `next()` method is the underlying mechanism for both operators. It provides programmatic control over successor definition and returns the target node for chaining.

### Method Signature

```python
def next(self, node, action="default"):
    if action in self.successors: warnings.warn(f"Overwriting successor for action '{action}'")
    self.successors[action]=node; return node
```

### Key Behaviors

| Aspect | Behavior |
|--------|----------|
| Return value | Returns the `node` parameter (target), enabling chaining |
| Default action | If `action` is omitted, uses `"default"` |
| Overwriting | Warns if an action key already exists in `successors` |

Sources: [pocketflow/__init__.py:6-8]()

---

## Action-Based Routing

Actions are strings returned by a node's `post()` method that determine which successor to execute next. The routing mechanism is implemented in `Flow.get_next_node()`.

### Routing Logic

**Diagram: Action Resolution Algorithm**

```mermaid
flowchart TD
    Start["Flow._orch() executes node._run(shared)"]
    PostReturn["last_action = node.post(...)"]
    CheckAction{"last_action is None?"}
    UseDefault["lookup_key = 'default'"]
    UseAction["lookup_key = last_action"]
    Lookup["nxt = node.successors.get(lookup_key)"]
    CheckNext{"nxt is None?"}
    CheckHasSucc{"node.successors empty?"}
    Warn["warnings.warn('Flow ends: action not found')"]
    Return["Return None (flow ends)"]
    Execute["curr = nxt<br/>Continue _orch() loop"]
    
    Start --> PostReturn
    PostReturn --> CheckAction
    CheckAction -->|Yes| UseDefault
    CheckAction -->|No| UseAction
    UseDefault --> Lookup
    UseAction --> Lookup
    Lookup --> CheckNext
    CheckNext -->|No| Execute
    CheckNext -->|Yes| CheckHasSucc
    CheckHasSucc -->|Yes| Return
    CheckHasSucc -->|No| Warn
    Warn --> Return
    Execute --> Start
```

Sources: [pocketflow/__init__.py:42-49]()

### Implementation Details

The routing implementation in `Flow.get_next_node()`:

```python
def get_next_node(self, curr, action):
    nxt=curr.successors.get(action or "default")
    if not nxt and curr.successors: warnings.warn(f"Flow ends: '{action}' not found in {list(curr.successors)}")
    return nxt
```

Sources: [pocketflow/__init__.py:42-44](), [tests/test_flow_basic.py:165-221]()

---

## Flow Composition with Operators

Flows inherit from `BaseNode` and can be used as nodes in other flows. The composed flow's last action (returned by its final node) propagates up to the outer flow.

**Diagram: Nested Flow Action Propagation**

```mermaid
sequenceDiagram
    participant Outer as Flow(Outer)
    participant Inner as Flow(Inner)
    participant InnerEnd as BaseNode(InnerEnd)
    participant OuterNext as BaseNode(OuterNext)
    
    Outer->>Inner: _run(shared)
    Inner->>Inner: _orch(shared)
    Note over Inner,InnerEnd: Inner flow executes its nodes...
    Inner->>InnerEnd: _run(shared)
    InnerEnd-->>Inner: returns "inner_done"
    Inner-->>Outer: returns "inner_done"
    Outer->>Outer: get_next_node(Inner, "inner_done")
    Outer->>OuterNext: _run(shared)
```

Sources: [tests/test_flow_composition.py:110-148](), [pocketflow/__init__.py:39-51]()

### Composition Example

```python
# Inner flow returns "inner_done" from its final node
inner_flow = Flow(start=inner_start_node)
inner_start_node >> inner_end_node # inner_end_node.post returns "inner_done"

# Outer flow branches on inner flow's return value
outer_flow = Flow(start=inner_flow)
inner_flow - "inner_done" >> path_b_node
```

Sources: [tests/test_flow_composition.py:110-148]()

---

## Operator Precedence and Chaining

Python's operator precedence affects how expressions are parsed:

| Expression | Parsed As | Result |
|------------|-----------|--------|
| `a >> b >> c` | `(a >> b) >> c` | `a` defaults to `b`, `b` defaults to `c` |
| `a - "x" >> b >> c` | `((a - "x") >> b) >> c` | `a` on `"x"` goes to `b`, `b` defaults to `c` |
| `a >> b - "x" >> c` | `a >> ((b - "x") >> c)` | `a` defaults to `b`, `b` on `"x"` goes to `c` |

### Chaining Rules

1. **`>>` returns the right operand**: `BaseNode.__rshift__` returns the result of `next()`, which is the target node.
2. **`- "action"` returns `_ConditionalTransition`**: An intermediate object that captures the source and action string.
3. **`next()` returns the target node**: Allows fluent chaining like `node.next(a).next(b)`.

Sources: [pocketflow/__init__.py:17-24](), [pocketflow/__init__.py:8]()

---

## Type Hints and IDE Support

The type stub file provides definitions for operators to ensure IDE support:

```python
# pocketflow/__init__.pyi
class BaseNode(Generic[_PrepResult, _ExecResult, _PostResult]):
    def __rshift__(self, other: BaseNode[Any, Any, Any]) -> BaseNode[Any, Any, Any]: ...
    def __sub__(self, action: str) -> _ConditionalTransition: ...

class _ConditionalTransition:
    def __rshift__(self, tgt: BaseNode[Any, Any, Any]) -> BaseNode[Any, Any, Any]: ...
```

Sources: [pocketflow/__init__.pyi:27-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)
- [docs/guide.md](docs/guide.md)
- [docs/index.md](docs/index.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)

</details>



This page defines the core terminology, technical jargon, and domain-specific concepts used throughout the PocketFlow framework. PocketFlow is built on a minimalist [100-line core](https://github.com/The-Pocket/PocketFlow/blob/main/pocketflow/__init__.py), making these definitions critical for understanding the underlying architecture.

## Core Framework Terms

### Shared Store
The **Shared Store** is the central state management mechanism in PocketFlow. It is typically a dictionary passed between nodes that allows them to communicate without direct data piping [docs/index.md:22-26](). In the implementation, it is referred to as `shared` and is passed to the `prep`, `post`, and `_run` methods [pocketflow/__init__.py:9-14]().

### Action
An **Action** is a string label returned by a Node's `post()` method [docs/core_abstraction/node.md:29-32](). It serves as the routing key that the `Flow` uses to determine which successor node to execute next [pocketflow/__init__.py:42-45](). If no action is returned, it defaults to `"default"` [pocketflow/__init__.py:43]().

### Successor
A **Successor** is a Node that is linked to another Node via a specific **Action** [pocketflow/__init__.py:6-8](). Successors are stored in the `successors` dictionary of a `BaseNode` [pocketflow/__init__.py:4]().

### Node Lifecycle (Prep-Exec-Post)
The fundamental execution pattern for every unit of work in PocketFlow.
*   **Prep**: Reading and serializing data from the **Shared Store** [docs/core_abstraction/node.md:16-19]().
*   **Exec**: Performing the actual computation (e.g., LLM call). This step is isolated from the `shared` store to ensure portability and easier retries [docs/core_abstraction/node.md:21-27]().
*   **Post**: Writing results back to the **Shared Store** and returning an **Action** for routing [docs/core_abstraction/node.md:29-33]().

### Flow Orchestration
The process where a `Flow` class manages the transition between nodes [pocketflow/__init__.py:39-41](). It uses an internal `_orch` (orchestrator) method to loop through nodes, calling their `_run` methods and looking up the next node based on the returned action [pocketflow/__init__.py:46-49]().

### Diagram: Core Entity Mapping
The following diagram maps the conceptual framework components to their specific Python class implementations.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Workflow Logic"]
        B["Task Unit"]
        C["State / Memory"]
        D["Conditional Routing"]
    end

    subgraph "Code Entity Space (pocketflow/__init__.py)"
        A_C["Flow / AsyncFlow"]
        B_C["Node / AsyncNode"]
        C_C["shared (dict)"]
        D_C["_ConditionalTransition"]
    end

    A --- A_C
    B --- B_C
    C --- C_C
    D --- D_C

    style A_C stroke-width:2px
    style B_C stroke-width:2px
```
**Sources:** [pocketflow/__init__.py:3-100](), [docs/index.md:20-30]()

---

## Technical Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation. A pattern using retrieval nodes to provide context to generation nodes. | [docs/design_pattern/rag.md:8-10]() |
| **CoT** | Chain-of-Thought. Orchestrating LLM reasoning via self-looping nodes. | [README.md:19-21]() |
| **HITL** | Human-in-the-Loop. Patterns where a flow pauses for human approval/input. | [README.md:76-78]() |
| **Map-Reduce** | A pattern where a `BatchNode` (Map) processes items in parallel/sequence, followed by a `Node` (Reduce) that aggregates them. | [docs/design_pattern/mapreduce.md:8-20]() |
| **Idempotency** | The property where `exec()` can be called multiple times with the same input without side effects, required for safe retries. | [docs/core_abstraction/node.md:25-25]() |

---

## Specialized Node Types

### BatchNode
A node designed to process a list of items. Its `_exec` method iterates over the input list and runs the standard `exec` logic for each element [pocketflow/__init__.py:36-37]().

### AsyncParallelBatchNode
A specialized node that uses `asyncio.gather` to execute multiple `exec_async` calls concurrently [pocketflow/__init__.py:79-80](). This is the primary tool for optimizing I/O-bound tasks like multiple simultaneous LLM requests [docs/index.md:28-29]().

### Diagram: Node Hierarchy and Data Flow
This diagram illustrates how data flows through the different types of nodes and how they relate to the `BaseNode` interface.

```mermaid
classDiagram
    class BaseNode {
        +prep(shared)
        +exec(prep_res)
        +post(shared, prep_res, exec_res)
        +run(shared)
    }
    class Node {
        +max_retries: int
        +exec_fallback(prep_res, exc)
    }
    class BatchNode {
        +exec(item)
    }
    class AsyncNode {
        +exec_async(prep_res)
    }

    BaseNode <|-- Node
    Node <|-- BatchNode
    Node <|-- AsyncNode
    AsyncNode <|-- AsyncParallelBatchNode
    BatchNode <|-- AsyncParallelBatchNode

    note for BaseNode "prep() reads from shared\npost() writes to shared"
    note for Node "Implements retry logic\nin _exec()"
```
**Sources:** [pocketflow/__init__.py:3-81](), [pocketflow/__init__.pyi:14-83]()

---

## Domain Concepts

### Agentic Coding
A methodology where the developer designs the high-level **Flow** (often via Mermaid) and the **Shared Store** schema, while an AI agent (like Cursor) implements the specific **Node** logic and **Utility Functions** [docs/guide.md:6-13]().

### Utility Functions
External functions (e.g., `call_llm`, `search_web`, `get_embedding`) that provide the "body" for the AI "brain." These are kept outside the core framework to avoid vendor lock-in [docs/index.md:50-65]().

### Action Space
In the **Agent Pattern**, this refers to the set of available nodes and the parameters they accept, which the LLM must choose from [docs/design_pattern/agent.md:29-41]().

### Context Management
The strategy of selecting and formatting the data in the `shared` store before passing it to an LLM, often involving RAG to avoid "lost in the middle" issues [docs/design_pattern/agent.md:53-56]().

**Sources:**
*   [pocketflow/__init__.py:1-100]()
*   [docs/index.md:1-70]()
*   [docs/core_abstraction/node.md:1-106]()
*   [docs/guide.md:1-112]()
*   [docs/design_pattern/agent.md:1-150]()
*   [docs/design_pattern/rag.md:1-161]()
*   [docs/design_pattern/mapreduce.md:1-73]()