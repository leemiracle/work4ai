<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 3 Model System · fetched 2026-11-19 -->

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/models.py](llm/models.py)

</details>



The Model System provides the core abstraction layer for interacting with Large Language Models in LLM. Defined primarily in `llm/models.py`, it establishes consistent base classes, execution pipelines, data structures, and plugin interfaces across diverse local runtimes and remote API providers.

Sources: [llm/models.py:1-213]()

## 3.1. Model Classes and Abstractions

LLM abstracts model interaction through a class hierarchy comprising synchronous and asynchronous base classes (`Model`, `AsyncModel`, `KeyModel`, `AsyncKeyModel`) alongside input/output containers like `Prompt`, `Response`, `AsyncResponse`, `Conversation`, and `ChainResponse` [llm/models.py:327-612, 1003-2002](). These classes manage the complete lifecycle of a prompt execution, streaming, tool dispatch, and conversation history.

For deep technical details on these abstractions and their lifecycle, see [Model Classes and Abstractions](#3.1).

Diagram: "Model Abstraction Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SyncModel["SyncModelWithoutKey"]
        AsyncKeyModelConcept["AsyncModelWithAPIKey"]
    end
    subgraph "CodeEntitySpace"
        ModelClass["Model [llm/models.py:1783-1876]"]
        AsyncKeyModelClass["AsyncKeyModel [llm/models.py:1989-2002]"]
    end
    SyncModel --> ModelClass
    AsyncKeyModelConcept --> AsyncKeyModelClass
```
Sources: [llm/models.py:1783-2002]()

## 3.2. OpenAI Integration

The default OpenAI plugin integrates OpenAI's capabilities into LLM, registering popular chat and embedding models. It handles Chat Completions, streaming, server-side tools (`ServerSideTool` [llm/models.py:191-204]()), multi-modal attachments (`Attachment` [llm/models.py:66-143]()), and embeddings, while also powering the `llm openai` command group for provider-specific management.

For comprehensive documentation on the default OpenAI plugin and its features, see [OpenAI Integration](#3.2).

Sources: [llm/models.py:66-204]()

## 3.3. Model Configuration and Aliases

Model configuration allows users to customize model identifiers via aliases, define default options using configuration commands like `llm models options`, and register custom OpenAI-compatible models using configuration files such as `extra-openai-models.yaml`.

For detailed configuration workflows, aliases, and custom model definitions, see [Model Configuration and Aliases](#3.3).

Sources: [llm/models.py:1-213]()

## 3.4. Messages, Parts and Serialization

Recent versions introduce a structured message model defined in `llm/parts.py` and `llm/serialization.py`. This model supports distinct message roles and specialized `Part` subclasses—including text, reasoning, tool calls, tool results, and attachments—along with stream events and robust serialization methods (`to_dict` and `from_dict`).

For detailed documentation on structured messaging, part types, and serialization schemas, see [Messages, Parts and Serialization](#3.4).

Sources: [llm/models.py:1-213]()

---

