<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 6 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/contributing/contributing.md](docs/contributing/contributing.md)
- [docs/contributing/documentation.md](docs/contributing/documentation.md)
- [docs/index.md](docs/index.md)
- [fast_start/README.md](fast_start/README.md)

</details>



## Purpose and Scope

This page provides a step-by-step guide for installing llmware, understanding platform requirements, and choosing the right learning path for your use case. It covers essential setup steps and introduces the main learning resources.

For detailed installation instructions and platform-specific configurations, see [Installation](#6.1). For hands-on tutorials without complex setup requirements, see [Fast Start Examples](#6.2). For a comprehensive collection of examples and notebooks, see [Example Gallery](#6.3).

## Installation Overview

The simplest way to get started with llmware is through pip installation:

```bash
pip3 install llmware
```

For users who want additional dependencies for transformer models:

```bash
pip3 install 'llmware[full]'
```

Alternatively, clone the repository and use the automated setup scripts:

```bash
git clone git@github.com:llmware-ai/llmware.git
# For Mac/Linux:
sh ./welcome_to_llmware.sh
# For Windows:
.\welcome_to_llmware_windows.sh
```

**Sources:** [docs/index.md:62-104](), [fast_start/README.md:17-28]()

## Platform Requirements

llmware supports the following platforms and requirements:

| Component | Requirement |
|-----------|-------------|
| Operating Systems | Mac M1/M2/M3, Windows, Linux (Ubuntu 20/22 preferred) |
| RAM | 16 GB minimum |
| Python Versions | 3.9, 3.10, 3.11, 3.12 |
| Current Version | llmware >= 0.3.0 |

**Sources:** [fast_start/README.md:24-28]()

## Learning Paths

llmware provides two distinct learning paths depending on your objectives:

### Learning Path Decision Flow

```mermaid
flowchart TD
    Start["Getting Started with llmware"] --> Choice{"What is your primary goal?"}
    
    Choice -->|"Build agent workflows with function calling"| AgentPath["Agent Fast Start"]
    Choice -->|"Build RAG applications with knowledge bases"| RAGPath["RAG Fast Start"]
    Choice -->|"Explore comprehensive examples"| ExamplePath["Example Gallery"]
    
    AgentPath --> AgentComponents["Learn: LLMfx, SLIM models, function calls"]
    RAGPath --> RAGComponents["Learn: Library, embeddings, Prompt, retrieval"]
    ExamplePath --> ExampleComponents["Browse: Use cases, integrations, advanced patterns"]
    
    AgentComponents --> NextSteps["Advanced Development"]
    RAGComponents --> NextSteps
    ExampleComponents --> NextSteps
    
    NextSteps --> Architecture["Core Architecture"]
    NextSteps --> Models["Model Integration"]
    NextSteps --> Deployment["Production Deployment"]
```

**Sources:** [fast_start/README.md:8-13]()

### Agent Fast Start Path

The Agent fast start introduces you to small specialized language models and agent-based workflows. This path focuses on:

- Deploying models locally on your laptop
- Executing function calls with SLIM models
- Building multi-step agent workflows using `LLMfx`

Key classes you'll work with:
- `LLMfx` - Agent orchestration and workflow management
- `ModelCatalog` - Model discovery and loading
- SLIM models - Specialized function-calling models

### RAG Fast Start Path

The RAG fast start builds a foundation for Retrieval Augmented Generation applications. This path covers:

- Document parsing and text chunking with `Library`
- Creating embeddings and vector storage with `EmbeddingHandler`
- Integrating knowledge retrieval with `Prompt`
- Semantic search capabilities with `Query`

Key classes you'll work with:
- `Library` - Document collection management
- `EmbeddingHandler` - Vector database integration
- `Prompt` - Context integration and knowledge retrieval
- `Query` - Text and semantic search

**Sources:** [fast_start/README.md:38-65]()

## Core Component Integration

This diagram shows how the main components work together in typical getting started workflows:

### Component Interaction in Getting Started Workflows

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant ModelCatalog
    participant EmbeddingHandler
    participant Prompt
    participant LLMfx
    
    Note over User,LLMfx: RAG Workflow
    User->>Library: "create_new_library('my_collection')"
    User->>Library: "add_files('/path/to/docs/')"
    User->>EmbeddingHandler: "install_new_embedding(library, model_name)"
    User->>ModelCatalog: "load_model('llmware/bling-phi-3')"
    User->>Prompt: "add_source_query_results()"
    User->>Prompt: "prompt_with_source()"
    
    Note over User,LLMfx: Agent Workflow
    User->>ModelCatalog: "load_model('llmware/slim-sentiment-tool')"
    User->>LLMfx: "load_work(documents)"
    User->>LLMfx: "load_tool('sentiment')"
    User->>LLMfx: "sentiment()"
```

**Sources:** [docs/index.md:34-48]()

## Database Configuration for Getting Started

llmware provides flexible database options optimized for different learning scenarios:

| Use Case | Text Database | Vector Database | Setup Complexity |
|----------|---------------|-----------------|------------------|
| Fast Start | SQLite | ChromaDB | Zero installation |
| Development | SQLite | FAISS/LanceDB | Minimal setup |
| Production | MongoDB/PostgreSQL | Milvus/PGVector | Full installation |

### No-Install Database Stack

```mermaid
graph LR
    Documents["Document Files"] --> Library["Library class"]
    Library --> SQLiteDB[("SQLite DB<br/>(embedded)")]
    Library --> EmbeddingHandler["EmbeddingHandler"]
    EmbeddingHandler --> ChromaDB[("ChromaDB<br/>(no-install)")]
    
    Query["Query operations"] --> SQLiteDB
    Query --> ChromaDB
```

For immediate getting started without database installations, the default configuration uses SQLite and ChromaDB. Additional no-install vector database options require pip installation:

- `pip3 install chromadb`
- `pip3 install pymilvus` (Milvus Lite - Mac/Linux only)
- `pip3 install faiss` (FAISS)
- `pip3 install lancedb` (LanceDB)

**Sources:** [fast_start/README.md:73-91]()

## Example Structure and Organization

The examples are organized in a structured progression:

### RAG Course Structure (9 Examples)

**Section I - Main Components (Examples 1-3)**
1. `Library` - Document parsing, chunking, indexing
2. `EmbeddingHandler` - Vector creation and storage
3. `Prompt` & `ModelCatalog` - Model integration and prompting

**Section II - Knowledge Integration (Examples 4-6)**
4. RAG with text query
5. RAG with semantic query
6. RAG with complex retrieval patterns

**Section III - Function Calls & Agents (Examples 7-9)**
7. Function calling with SLIM models
8. `LLMfx` agent orchestration
9. Function calls with web services integration

**Sources:** [fast_start/README.md:38-65]()

## Model Categories for Getting Started

### Model Type Selection Guide

```mermaid
graph TD
    ModelChoice["Choose Model Type"] --> LocalCPU{"Want local CPU inference?"}
    ModelChoice --> LocalGPU{"Want local GPU acceleration?"}
    ModelChoice --> APIService{"Want cloud API models?"}
    ModelChoice --> Specialized{"Want function calling?"}
    
    LocalCPU -->|"Yes"| BLING["BLING Models<br/>CPU-optimized RAG"]
    LocalCPU -->|"Yes"| GGUF["GGUF Models<br/>Quantized inference"]
    
    LocalGPU -->|"Yes"| DRAGON["DRAGON Models<br/>GPU-accelerated analysis"]
    LocalGPU -->|"Yes"| HF["HuggingFace Models<br/>Transformer integration"]
    
    APIService -->|"Yes"| OpenAI["OpenAI/Anthropic<br/>API integration"]
    
    Specialized -->|"Yes"| SLIM["SLIM Models<br/>Function calling tools"]
```

All models are accessed through the `ModelCatalog` class, which provides a unified interface regardless of the underlying model type or deployment method.

**Sources:** [fast_start/README.md:67-71]()

## Sample Files and Validation

llmware provides extensive sample files integrated into examples for immediate validation:

- Copy-paste-run examples with extensive comments
- Integrated sample documents for testing parsing and indexing
- Validation scripts to verify installation setup
- Starting point for inserting your own documents, models, and workflows

The examples are designed to work "out of the box" first, then serve as launching points for your specific use cases.

**Sources:** [docs/index.md:44-46]()

## Next Steps

After completing the getting started materials:

1. **Deep Dive into Core Architecture** - See [Core Architecture](#2) for detailed understanding of the RAG Pipeline and Agent Framework
2. **Explore Specific Components** - See [Core Components](#3) for detailed documentation of `Library`, `ModelCatalog`, `Prompt`, etc.
3. **Model Integration** - See [Models](#4) for comprehensive guides to BLING, DRAGON, SLIM, and GGUF models
4. **Production Deployment** - See [Use Cases](#7) for deployment patterns and scaling considerations

For immediate hands-on learning:
- Start with [Fast Start Examples](#6.2) for guided tutorials
- Browse [Example Gallery](#6.3) for comprehensive use case examples
- Check the [LLMWare YouTube channel](https://www.youtube.com/@llmware) for video walkthroughs

**Sources:** [docs/index.md:44-51]()

---

