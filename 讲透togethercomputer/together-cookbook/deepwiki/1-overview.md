<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/together-cookbook · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [RAG_with_Reasoning_Models.ipynb](RAG_with_Reasoning_Models.ipynb)
- [README.md](README.md)
- [images/together-color.jpg](images/together-color.jpg)
- [images/together.gif](images/together.gif)

</details>



The Together Cookbook is a comprehensive collection of code examples and guides designed to help developers build applications with open-source models using the Together AI platform. This page provides an introduction to the cookbook repository structure, its purpose, and how to use the provided examples effectively.

The cookbook serves as a practical reference for implementing common AI workflows and techniques, with each example designed to be modular and adaptable for integration into your own projects.

Sources: [README.md:11-13]()

## Repository Structure and Organization

The Together Cookbook is organized into several main categories of examples, each focusing on a different aspect of working with large language models and AI systems:

```mermaid
graph TD
    A["Together Cookbook Repository"] --> B["RAG Systems"]
    A --> C["Fine-tuning"]
    A --> D["Agent Workflows"]
    A --> E["Search & Embeddings"]
    A --> F["Applications"]

    B --> B1["Basic RAG with Reasoning Models"]
    B --> B2["Contextual RAG"]
    B --> B3["Open Contextual RAG"]
    B --> B4["Text RAG"]

    C --> C1["Standard Fine-tuning"]
    C --> C2["Continual Fine-tuning"]
    C --> C3["DPO Fine-tuning"]
    C --> C4["Long Context Fine-tuning"]
    C --> C5["LoRA Fine-tuning"]
    C --> C6["Multiturn Conversation Fine-tuning"]

    D --> D1["Serial Chain Agent"]
    D --> D2["Parallel Agent"]
    D --> D3["Conditional Router Agent"]
    D --> D4["Parallel Subtask Agent"]
    D --> D5["Looping Agent"]
    D --> D6["Open Deep Research"]
    D --> D7["DSPy Agents"]

    E --> E1["Semantic Search"]
    E --> E2["Search with Reranking"]
    E --> E3["Embedding Visualization"]
    E --> E4["Multimodal Search"]

    F --> F1["PDF to Podcast"]
    F --> F2["Text Extraction from Images"]
    F --> F3["Knowledge Graph Generation"]
    F --> F4["Summarization Evaluation"]
    F --> F5["Thinking-Augmented Generation"]
    F --> F6["Flux LoRA Inference"]

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

### Repository Content Details

Each category in the cookbook contains practical examples implemented as Jupyter notebooks that demonstrate specific techniques:

- **RAG Systems**: Implements various approaches to retrieval-augmented generation, from basic implementations to advanced contextual techniques.
- **Fine-tuning**: Demonstrates different methods for customizing foundation models for specific tasks.
- **Agent Workflows**: Shows patterns for orchestrating LLMs to solve complex, multi-step problems.
- **Search & Embeddings**: Covers semantic search techniques and embedding visualization.
- **Applications**: Provides end-to-end examples of practical AI applications.

Sources: [README.md:26-60]()

## Prerequisites and Getting Started

To make the most of the Together Cookbook examples, you need:

1. A **Together AI API key** (sign up at [api.together.ai/signin](https://api.together.ai/signin))
2. Familiarity with **Python** or **JavaScript** (though concepts can be adapted to other languages)

```mermaid
flowchart LR
    A["Get Together AI API Key"] --> B["Install Required Libraries"]
    B --> C["Explore Cookbook Examples"]
    C --> D["Copy & Adapt Code to Your Project"]
    
    subgraph "Environment Setup"
        B1["pip install together"]
        B2["pip install other dependencies"]
    end
    
    B --> B1
    B --> B2
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Most examples are provided as Jupyter notebooks and can be run directly in Google Colab or in your local environment after installing the required dependencies.

Sources: [README.md:19-24](), [RAG_with_Reasoning_Models.ipynb:57-58]()

## Integration with Together AI Platform

The Together Cookbook examples demonstrate how to integrate with the Together AI platform, which provides access to a variety of open-source models. The integration typically follows this pattern:

```mermaid
sequenceDiagram
    participant D as "Developer Code"
    participant TC as "Together Client"
    participant TA as "Together API"
    participant M as "LLM/Embedding Models"
    
    D->>TC: "Initialize client with API key"
    TC->>TA: "Authenticate"
    D->>TC: "Request completion/embedding"
    TC->>TA: "Send API request"
    TA->>M: "Process with appropriate model"
    M->>TA: "Return results"
    TA->>TC: "Return response"
    TC->>D: "Process and utilize results"
    
    Note over D,M: "Examples show this workflow for different use cases"
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Common integration points include:

- **Model Access**: Running inference with various foundation models
- **Embedding Generation**: Creating vector representations for text and other data
- **Fine-tuning**: Customizing models for specific use cases
- **Deployment**: Utilizing fine-tuned models in applications

Sources: [README.md:62-68](), [RAG_with_Reasoning_Models.ipynb:66-71]()

## Core Example Categories

### Retrieval-Augmented Generation (RAG)
The cookbook provides multiple RAG implementations with varying levels of complexity. For detailed information about these techniques, see the dedicated [RAG page](#2).

Key examples include:
- **RAG with Reasoning Models**: Demonstrates using models like DeepSeek R1 to answer questions with source citations
- **Open Contextual RAG**: Enhanced RAG approach that adds LLM-generated context to retrieval chunks

```python
# Standard pattern for Together API usage in RAG examples
import os
from together import Together

# Initialize client with API key
client = Together(api_key=os.environ.get("TOGETHER_API_KEY"))

# Generate embeddings, perform retrieval, then run inference
```

Sources: [RAG_with_Reasoning_Models.ipynb:66-71](), [README.md:44-48]()

### Fine-tuning
The cookbook contains examples for customizing models through various fine-tuning approaches. For more details, see the [Fine-tuning page](#3).

Key examples include:
- **End-to-end Fine-tuning Guide**: Comprehensive guide covering fine-tuning basics
- **LoRA Fine-tuning**: Parameter-efficient fine-tuning with Low-Rank Adaptation
- **DPO Fine-tuning**: Alignment through Direct Preference Optimization

Sources: [README.md:36-43]()

### Agent Workflows
The cookbook demonstrates different patterns for orchestrating LLMs to solve complex tasks. For more details, see the [Agent Workflows page](#4).

Key examples include:
- **Serial Chain Agent**: Sequential LLM calls to process complex tasks
- **Parallel Agent Workflow**: Running multiple LLMs concurrently
- **Conditional Router Agent**: Routing tasks to specialized models

Sources: [README.md:29-35]()

### Search & Embeddings
The cookbook includes examples for leveraging embeddings for semantic search and other applications. For more details, see the [Search and Embeddings page](#5).

Key examples include:
- **Semantic Search**: Vector search with embedding models
- **Search with Reranking**: Improved search with reranking techniques
- **Embedding Visualization**: Tools for visualizing vector embeddings

Sources: [README.md:49-53]()

### Applications
The cookbook features complete application examples that combine multiple techniques. These demonstrate end-to-end solutions for practical use cases.

Key examples include:
- **PDF to Podcast**: Convert PDF documents to podcast-style audio
- **Knowledge Graphs**: Generate knowledge graphs with structured outputs
- **Text Extraction from Images**: Extract structured text from images

Sources: [README.md:54-60]()

## Example Usage Pattern

Most cookbook examples follow a similar pattern, making them easy to adapt for your own projects:

```mermaid
graph LR
    A["Import Libraries"] --> B["Initialize Together Client"]
    B --> C["Prepare Input Data"]
    C --> D["Call Together API"]
    D --> E["Process Results"]
    E --> F["Generate Output"]
    
    subgraph "Common API Patterns"
        D1["Completion/Chat"]
        D2["Embedding Generation"]
        D3["Fine-tuning"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

This modular design allows you to:
1. Copy relevant code snippets
2. Modify inputs and parameters
3. Integrate the code into your own applications
4. Build more complex workflows by combining examples

Sources: [RAG_with_Reasoning_Models.ipynb:20-36](), [README.md:13]()

## Additional Resources

To enhance your experience with the Together Cookbook, you can access these additional resources:

- **Developer Documentation**: [Together AI docs](https://docs.together.ai/docs/introduction)
- **API Reference**: [Together AI API docs](https://docs.together.ai/reference/chat-completions-1)
- **Community Support**: [Together AI Discord](https://discord.gg/9Rk6sSeWEG)
- **Research Publications**: [Together AI Research](https://www.together.ai/research)
- **Technical Blog**: [Together AI Blog](https://www.together.ai/blog)

Sources: [README.md:64-73]()

## Licensing

The Together Cookbook repository is released under the MIT License, which allows for unrestricted use, modification, and distribution of the code examples, subject to the license conditions.

Sources: [LICENSE:1-21]()

---

