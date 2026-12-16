<!-- source: DeepWiki mcp.deepwiki.com · repo ScrapeGraphAI/Scrapegraph-ai · page 5 Customization & Extension · fetched 2026-11-19 -->

# Customization & Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scrapegraphai/builders/graph_builder.py](scrapegraphai/builders/graph_builder.py)
- [scrapegraphai/nodes/base_node.py](scrapegraphai/nodes/base_node.py)
- [scrapegraphai/nodes/search_node_with_context.py](scrapegraphai/nodes/search_node_with_context.py)
- [scrapegraphai/prompts/__init__.py](scrapegraphai/prompts/__init__.py)
- [scrapegraphai/prompts/robots_node_prompts.py](scrapegraphai/prompts/robots_node_prompts.py)
- [scrapegraphai/prompts/search_internet_node_prompts.py](scrapegraphai/prompts/search_internet_node_prompts.py)
- [scrapegraphai/prompts/search_link_node_prompts.py](scrapegraphai/prompts/search_link_node_prompts.py)
- [scrapegraphai/prompts/search_node_with_context_prompts.py](scrapegraphai/prompts/search_node_with_context_prompts.py)
- [scrapegraphai/utils/convert_to_md.py](scrapegraphai/utils/convert_to_md.py)
- [scrapegraphai/utils/parse_state_keys.py](scrapegraphai/utils/parse_state_keys.py)
- [scrapegraphai/utils/save_audio_from_bytes.py](scrapegraphai/utils/save_audio_from_bytes.py)
- [tests/utils/convert_to_md_test.py](tests/utils/convert_to_md_test.py)
- [tests/utils/parse_state_keys_test.py](tests/utils/parse_state_keys_test.py)

</details>



## Purpose and Scope

This page documents the extension points and customization mechanisms available in ScrapeGraphAI. The framework is designed to be highly extensible, allowing developers to create custom graph pipelines, implement specialized nodes, integrate new LLM providers, and modify system behavior through configuration.

For detailed implementation guides, see:
- Creating custom graph classes: [Creating Custom Graphs](#5.1)
- Implementing custom nodes: [Creating Custom Nodes](#5.2)
- Customizing prompts: [Prompt Engineering](#5.3)
- Using and extending utilities: [Utility Functions](#5.4)

This page provides an architectural overview of extension mechanisms and integration patterns.

---

## Extension Points Architecture

The framework provides four primary extension points, each operating at different abstraction levels:

```mermaid
graph TB
    User["Developer/User"]
    
    subgraph "Extension Layer"
        CustomGraph["Custom Graph Classes<br/>Extend AbstractGraph"]
        CustomNode["Custom Node Classes<br/>Extend BaseNode"]
        CustomLLM["Custom LLM Wrappers<br/>Provider Integration"]
        CustomPrompt["Custom Prompts<br/>Template Modification"]
    end
    
    subgraph "Core Framework"
        AbstractGraph["AbstractGraph<br/>scrapegraphai/graphs/abstract_graph.py"]
        BaseNode["BaseNode<br/>scrapegraphai/nodes/base_node.py"]
        LLMRegistry["models_tokens.py<br/>LLM Model Registry"]
        BaseGraph["BaseGraph<br/>Execution Engine"]
    end
    
    subgraph "Configuration Layer"
        GraphConfig["graph_config dict<br/>llm, verbose, headless, etc"]
        NodeConfig["node_config dict<br/>Per-node parameters"]
    end
    
    User --> CustomGraph
    User --> CustomNode
    User --> CustomLLM
    User --> CustomPrompt
    User --> GraphConfig
    User --> NodeConfig
    
    CustomGraph --> AbstractGraph
    CustomNode --> BaseNode
    CustomLLM --> LLMRegistry
    CustomPrompt -.-> CustomNode
    
    AbstractGraph --> BaseGraph
    AbstractGraph --> LLMRegistry
    BaseGraph --> BaseNode
```

**Primary Extension Mechanisms:**

| Extension Point | Abstraction Level | Key Method/Attribute | Use Case |
|----------------|-------------------|---------------------|----------|
| Custom Graphs | High | `_create_graph()` | Define new workflow patterns |
| Custom Nodes | Medium | `execute(state)` | Implement processing logic |
| Custom LLM Providers | Low | `_create_llm()` | Integrate new APIs |
| Prompt Templates | Low | String templates | Modify LLM instructions |
| Configuration | Runtime | `config` dict | Adjust behavior parameters |

**Sources:** [scrapegraphai/nodes/base_node.py:12-82](), [scrapegraphai/builders/graph_builder.py:54-81]()

---

## Custom Graph Development Overview

Graphs define the high-level workflow structure by composing nodes into directed acyclic graphs (DAGs). Custom graphs typically extend `AbstractGraph` to leverage built-in LLM configuration and parameter distribution.

### Dynamic Graph Construction

The `GraphBuilder` tool allows for dynamic construction of graphs from natural language prompts. It interprets a user's intent and maps it to available nodes described in `nodes_metadata` [scrapegraphai/builders/graph_builder.py:13-17]().

**GraphBuilder Workflow:**

```mermaid
graph LR
    UserPrompt["User Prompt<br/>'Scrape prices from X'"] --> GB["GraphBuilder<br/>scrapegraphai/builders/graph_builder.py"]
    NodesMeta["nodes_metadata<br/>scrapegraphai/helpers/nodes_metadata.py"] --> GB
    GB --> LLMChain["create_extraction_chain<br/>langchain_classic.chains"]
    LLMChain --> JSONConfig["JSON Graph Config<br/>Nodes & Edges"]
    JSONConfig --> Graphviz["Graphviz Visualization<br/>convert_json_to_graphviz"]
```

The `GraphBuilder` utilizes an extraction chain [scrapegraphai/builders/graph_builder.py:99-124]() to process the `prompt` and generate a schema-compliant graph configuration.

**Sources:** [scrapegraphai/builders/graph_builder.py:13-181](), [scrapegraphai/builders/graph_builder.py:99-124]()

---

## Custom Node Development Overview

Nodes are the atomic processing units that execute specific tasks within a graph. All nodes extend `BaseNode` and implement the `execute()` method.

### BaseNode Interface

```mermaid
classDiagram
    class BaseNode {
        <<abstract>>
        +str node_name
        +str node_type
        +str input
        +List~str~ output
        +int min_input_len
        +dict node_config
        +Logger logger
        +__init__(node_name, node_type, input, output, min_input_len, node_config)
        +execute(state)* dict
        +update_config(params, overwrite)
        +get_input_keys(state) List~str~
        #_validate_input_keys(input_keys)
        #_parse_input_keys(state, expression) List~str~
    }
    
    class SearchLinksWithContext {
        +execute(state) dict
    }
    
    BaseNode <|-- SearchLinksWithContext
```

### Node Implementation Pattern

Every custom node must:

1. **Inherit from BaseNode** - `class YourNode(BaseNode)` [scrapegraphai/nodes/base_node.py:12]().
2. **Call super().__init__()** - Initialize base attributes, ensuring `node_type` is either 'node' or 'conditional_node' [scrapegraphai/nodes/base_node.py:48-68]().
3. **Implement execute(state)** - Process data and return updated state [scrapegraphai/nodes/base_node.py:71-82]().
4. **Read from state** - Use `get_input_keys(state)` to retrieve required data based on the boolean input expression [scrapegraphai/nodes/base_node.py:98-117]().

The `input` parameter supports boolean expressions (e.g., `"user_input & (relevant_chunks | document)"`) handled by `_parse_input_keys` [scrapegraphai/nodes/base_node.py:136-235]().

**Sources:** [scrapegraphai/nodes/base_node.py:12-235](), [scrapegraphai/nodes/search_node_with_context.py:18-44]()

---

## Prompt Engineering & Templates

The framework uses a modular prompt system. Templates are stored as string constants and injected with context at runtime.

### Template Categories
- **Answer Generation**: Templates like `TEMPLATE_CHUNKS` and `TEMPLATE_MERGE` [scrapegraphai/prompts/__init__.py:20-28]().
- **Code Generation**: Specialized templates for syntax and semantic analysis [scrapegraphai/prompts/__init__.py:29-40]().
- **Search & Navigation**: Templates for generating queries and finding links [scrapegraphai/prompts/search_internet_node_prompts.py:5-16]().

For example, `SearchLinksWithContext` dynamically selects between `TEMPLATE_SEARCH_WITH_CONTEXT_CHUNKS` and `TEMPLATE_SEARCH_WITH_CONTEXT_NO_CHUNKS` based on the input document size [scrapegraphai/nodes/search_node_with_context.py:80-101]().

**Sources:** [scrapegraphai/prompts/__init__.py:1-109](), [scrapegraphai/nodes/search_node_with_context.py:80-103]()

---

## Utility Functions

ScrapeGraphAI provides a suite of utilities to assist in data transformation and cleanup:

| Utility | Purpose | File Path |
|---------|---------|-----------|
| `convert_to_md` | Converts HTML content to Markdown for LLM consumption | [scrapegraphai/utils/convert_to_md.py:8-32]() |
| `parse_expression` | Evaluates complex boolean logic for state key selection | [scrapegraphai/utils/parse_state_keys.py:8-103]() |
| `save_audio_from_bytes` | Saves raw audio data from TTS nodes to disk | [scrapegraphai/utils/save_audio_from_bytes.py:9-28]() |

**Sources:** [scrapegraphai/utils/convert_to_md.py:8-32](), [scrapegraphai/utils/parse_state_keys.py:8-103]()

---

## Next Steps

For detailed implementation guides:
- **[Creating Custom Graphs](#5.1)** - Step-by-step graph creation with examples.
- **[Creating Custom Nodes](#5.2)** - Complete node implementation patterns.
- **[Prompt Engineering](#5.3)** - Optimizing LLM prompts for better results.
- **[Utility Functions](#5.4)** - Using and extending helper utilities.

---

