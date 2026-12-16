<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 2 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapegraphai/graphs/abstract_graph.py](scrapegraphai/graphs/abstract_graph.py)
- [scrapegraphai/graphs/base_graph.py](scrapegraphai/graphs/base_graph.py)
- [scrapegraphai/helpers/models_tokens.py](scrapegraphai/helpers/models_tokens.py)
- [scrapegraphai/models/__init__.py](scrapegraphai/models/__init__.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/conditional_node.py](scrapegraphai/nodes/conditional_node.py)
- [scrapegraphai/nodes/graph_iterator_node.py](scrapegraphai/nodes/graph_iterator_node.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



This document explains the core architectural patterns and design principles of ScrapeGraphAI. It covers the graph-based orchestration system, node execution model, state management, and LLM integration layer. For specific implementations of graphs and nodes, see [Core Components](#3). For guidance on creating custom components, see [Customization & Extension](#5).

## Overview

ScrapeGraphAI is built on three foundational patterns:

1.  **Graph-Based Orchestration**: Workflows are defined as directed acyclic graphs (DAGs) where each vertex represents a processing step.
2.  **Node-Based Processing**: Each processing step is an independent, reusable node that reads from and writes to a shared state.
3.  **Provider-Agnostic LLM Integration**: A unified interface abstracts differences between 20+ LLM providers.

The architecture follows a layered design with clear separation of concerns:

| Layer | Responsibility | Key Components |
| :--- | :--- | :--- |
| **User Interface** | Graph instantiation and result handling | `SmartScraperGraph`, `SearchGraph`, example scripts |
| **Graph Orchestration** | Workflow definition and execution | `AbstractGraph`, `BaseGraph` |
| **Node Execution** | Individual processing operations | `BaseNode`, 30+ specialized node implementations |
| **LLM Integration** | Model initialization and callback management | `_create_llm()`, `CustomLLMCallbackManager` |
| **Utility Services** | Supporting functions | HTML processing (`convert_to_md`), schema transformation, output parsing |

Sources: [scrapegraphai/graphs/abstract_graph.py:27-106](), [scrapegraphai/graphs/base_graph.py:18-63](), [scrapegraphai/nodes/base_node.py:12-30](), [scrapegraphai/utils/convert_to_md.py:8-32]()

## The Graph System

For deep technical details on graph construction and Burr integration, see [Graph System](#2.1).

### AbstractGraph Base Class

The `AbstractGraph` class [scrapegraphai/graphs/abstract_graph.py:27-334]() serves as the abstract base for all graph implementations. It defines the contract that all specialized graphs must fulfill.

**Key responsibilities:**
*   **LLM Initialization**: The `_create_llm()` method [scrapegraphai/graphs/abstract_graph.py:121-272]() instantiates the appropriate LLM client based on the configuration, handling provider resolution and rate limiting via `InMemoryRateLimiter` [scrapegraphai/graphs/abstract_graph.py:145-147]().
*   **Graph Construction**: Subclasses implement `_create_graph()` [scrapegraphai/graphs/abstract_graph.py:80-80]() to define the node composition and edges.
*   **Common Parameters**: The `set_common_params()` method [scrapegraphai/graphs/abstract_graph.py:110-120]() distributes configuration (e.g., `headless`, `verbose`, `timeout`) to all nodes in the graph.
*   **Execution Tracking**: The `execution_info` attribute [scrapegraphai/graphs/abstract_graph.py:82-82]() contains token usage, timing, and cost data aggregated during the run.

### BaseGraph Execution Engine

The `BaseGraph` class [scrapegraphai/graphs/base_graph.py:18-396]() manages the execution flow of interconnected nodes.

**Execution Flow:**
1.  **Initialization**: Accepts a list of `BaseNode` instances and edge tuples [scrapegraphai/graphs/base_graph.py:56-64]().
2.  **Edge Creation**: The `_create_edges()` method [scrapegraphai/graphs/base_graph.py:83-98]() builds a dictionary mapping node names to their successors.
3.  **Conditional Edge Handling**: The `_set_conditional_node_edges()` method [scrapegraphai/graphs/base_graph.py:100-125]() configures `true_node_name` and `false_node_name` for branching logic.
4.  **Sequential Execution**: The engine traverses nodes from the `entry_point`, updating the global state dictionary at each step.

Sources: [scrapegraphai/graphs/abstract_graph.py:27-334](), [scrapegraphai/graphs/base_graph.py:18-396]()

## The Node System

For details on node metadata, input/output handling, and the full taxonomy of nodes, see [Node System](#2.2).

### BaseNode Abstract Interface

All nodes inherit from `BaseNode` [scrapegraphai/nodes/base_node.py:12-235](), which defines the common interface and complex boolean input logic.

**Key methods:**
*   **`execute(state: dict) -> dict`**: The abstract method that subclasses must implement to perform their processing logic [scrapegraphai/nodes/base_node.py:71-82]().
*   **`get_input_keys(state: dict) -> List[str]`**: Uses `_parse_input_keys` to resolve boolean expressions (e.g., `user_input & (chunks | doc)`) into a list of required state keys [scrapegraphai/nodes/base_node.py:98-118]().
*   **`update_config(params: dict, overwrite: bool)`**: Updates node configuration [scrapegraphai/nodes/base_node.py:84-96](), allowing graphs to propagate settings dynamically.

### Control Flow and Iteration

The system includes specialized nodes for complex logic:
*   **`ConditionalNode`**: Implements branching logic [scrapegraphai/nodes/conditional_node.py:12-112](). It evaluates a `condition` string using `simple_eval` [scrapegraphai/nodes/conditional_node.py:102-108]() to decide the next execution path.
*   **`GraphIteratorNode`**: Enables parallel execution of sub-graphs [scrapegraphai/nodes/graph_iterator_node.py:16-147](). It uses an `asyncio.Semaphore` [scrapegraphai/nodes/graph_iterator_node.py:127-131]() to manage concurrency for tasks like scraping a list of URLs simultaneously.

Sources: [scrapegraphai/nodes/base_node.py:12-235](), [scrapegraphai/nodes/conditional_node.py:12-112](), [scrapegraphai/nodes/graph_iterator_node.py:16-147](), [scrapegraphai/utils/parse_state_keys.py:8-103]()

## LLM Integration

For a comprehensive guide on multi-provider support, model registries, and cost estimation, see [LLM Integration](#2.3).

### Multi-Provider Support

ScrapeGraphAI supports a vast array of providers including OpenAI, Azure OpenAI, Google (GenAI/VertexAI), Groq, Anthropic, and local models via Ollama [scrapegraphai/graphs/abstract_graph.py:158-178]().

The system uses custom wrappers to normalize specialized models:
*   **DeepSeek**: [scrapegraphai/models/deepseek.py]()
*   **Nvidia**: [scrapegraphai/models/nvidia.py]()
*   **XAI**: [scrapegraphai/models/xai.py]()
*   **Multi-modal**: `OpenAIImageToText` [scrapegraphai/models/openai_itt.py]() and `OpenAITextToSpeech` [scrapegraphai/models/openai_tts.py]().

### Token Tracking and Cost Estimation

The `models_tokens` registry [scrapegraphai/helpers/models_tokens.py:5-338]() maps model names (e.g., `gpt-4o`, `llama3.1`) to their context window limits. The `BaseGraph` utilizes a `CustomLLMCallbackManager` [scrapegraphai/graphs/base_graph.py:71-71]() to capture telemetry during LLM calls, which is later logged via `log_graph_execution` [scrapegraphai/graphs/base_graph.py:9-9]().

Sources: [scrapegraphai/graphs/abstract_graph.py:121-272](), [scrapegraphai/helpers/models_tokens.py:5-338](), [scrapegraphai/models/__init__.py:1-15]()

## Architecture Diagrams

### System Entity Mapping

This diagram bridges high-level architectural concepts with specific code entities.

Title: System Entity Relationship Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (str)"]
        Config["Graph Config (dict)"]
    end

    subgraph "Graph Orchestration Space"
        AbstractGraph["AbstractGraph class<br/>[abstract_graph.py]"]
        BaseGraph["BaseGraph class<br/>[base_graph.py]"]
        StateDict["State (dict)<br/>'Communication Bus'"]
    end

    subgraph "Execution Space"
        FetchNode["FetchNode class<br/>[fetch_node.py]"]
        ParseNode["ParseNode class<br/>[parse_node.py]"]
        GenNode["GenerateAnswerNode class<br/>[generate_answer_node.py]"]
        CondNode["ConditionalNode class<br/>[conditional_node.py]"]
    end

    UserPrompt --> AbstractGraph
    Config --> AbstractGraph
    AbstractGraph --> BaseGraph
    BaseGraph --> StateDict
    
    StateDict -.-> FetchNode
    FetchNode -.-> StateDict
    StateDict -.-> ParseNode
    ParseNode -.-> StateDict
    StateDict -.-> GenNode
    GenNode -.-> StateDict
    
    BaseGraph --> CondNode
    CondNode -- "true_node_name" --> BaseGraph
    CondNode -- "false_node_name" --> BaseGraph
```
Sources: [scrapegraphai/graphs/abstract_graph.py:27-106](), [scrapegraphai/graphs/base_graph.py:18-100](), [scrapegraphai/nodes/conditional_node.py:55-56]()

### LLM Initialization and Provider Mapping

Title: LLM Provider Resolution Architecture
```mermaid
graph TD
    subgraph "Input Configuration"
        LLMConfig["llm_config dict<br/>'model': 'provider/name'"]
    end

    subgraph "Resolution Logic"
        CreateLLM["_create_llm function<br/>[abstract_graph.py]"]
        TokenRegistry["models_tokens registry<br/>[models_tokens.py]"]
    end

    subgraph "Code Entities (Wrappers)"
        InitChat["init_chat_model<br/>(LangChain Native)"]
        DeepSeekWrapper["DeepSeek class<br/>[deepseek.py]"]
        NvidiaWrapper["Nvidia class<br/>[nvidia.py]"]
        XAIWrapper["XAI class<br/>[xai.py]"]
    end

    LLMConfig --> CreateLLM
    CreateLLM --> TokenRegistry
    CreateLLM -->|"Standard Providers"| InitChat
    CreateLLM -->|"deepseek"| DeepSeekWrapper
    CreateLLM -->|"nvidia"| NvidiaWrapper
    CreateLLM -->|"xai"| XAIWrapper
```
Sources: [scrapegraphai/graphs/abstract_graph.py:121-272](), [scrapegraphai/helpers/models_tokens.py:5-338](), [scrapegraphai/models/__init__.py:1-15]()

---

